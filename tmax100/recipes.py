#!/usr/bin/env python3
"""recipes.py 1.0 (2026-12-13, T-MAX 100 1.3) - one-click recipes: profile + grain + film sharpness.

Mark, 2026-12-13: recipes "as a one-click convenience" for T-MAX ("let's just do tmax, pushed, and soft, no filters"):
three looks (D76 Normal, Pushed, Soft; no filter) x two negative formats (35mm, 120) x two camera types (with an
anti-aliasing filter, "AA", and without, "No-AA") = 12 recipes, group "TMax 100 Recipes", file names after the names.
Naming (project note claude/preset-normalization.md): "TMax100 [Look] <format> <camera>", Normal unnamed; the camera
type is always spelled out because a recipe is picked by its name alone.

Each recipe is built from the shipped files themselves, so it always equals its parts:
  - the grain preset for its format (presets/TMax100_Grain_<format>.xmp), text kept: global grain settings and both
    "Grain ..." masks with the same correction and mask IDs, so applying the grain preset on top uses the same IDs
    (Kodachrome 2.3 found that a recipe and a preset sharing a mask's IDs do not stack; still to be confirmed in
    Lightroom for grain masks);
  - the film sharpness settings for its camera type (presets/TMax100_Film_Sharpness.xmp or ..._No-AA.xmp: Texture and
    Sharpening Amount / Radius / Detail);
  - the profile, embedded as a Look the way Lightroom saves one: the profile's UUID, name, group, and its settings
    (Version, ProcessVersion, ConvertToGrayscale, RGBTable and the table itself) copied unchanged.
No edge burn or fill flash (a matter of taste, per photo), no filter (switch the profile after applying; grain and
sharpness do not depend on it). No Amount slider: a partial recipe would scale the profile, the grain and the
sharpening together, which matches nothing measured. verify() checks every recipe against its parts.
"""
import hashlib, os, re, uuid
from xml.etree import ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "recipes")
GROUP = "TMax 100 Recipes"
LABEL = "tmax100 recipes.py 1.0"
LOOKS = [("", "tmax100_d76-ei100_none.xmp"), ("Pushed ", "tmax100_d76-ei400_none.xmp"), ("Soft ", "tmax100_d76-soft_none.xmp")]
FORMATS = ["35mm", "120"]
CAMERAS = [("AA", "TMax100_Film_Sharpness.xmp", "with an anti-aliasing filter"),
           ("No-AA", "TMax100_Film_Sharpness_No-AA.xmp", "without an anti-aliasing filter")]
META = {"PresetType", "Cluster", "UUID", "SupportsAmount2", "SupportsAmount", "SupportsColor", "SupportsMonochrome",
        "SupportsHighDynamicRange", "SupportsNormalDynamicRange", "SupportsSceneReferred", "SupportsOutputReferred",
        "RequiresRGBTables", "ShowInPresets", "ShowInQuickActions", "CameraModelRestriction", "Copyright", "ContactInfo",
        "Version", "CompatibleVersion", "ProcessVersion", "HasSettings"}
END = "\n  </rdf:Description>\n </rdf:RDF>"


def head(t):
    """The top-level rdf:Description's attributes, in order (everything before <crs:Name>)."""
    return re.findall(r'\n   crs:(\w+)="([^"]*)"', t.split("<crs:Name>", 1)[0])


def alt(t, tag):
    return re.search(rf"<crs:{tag}>\s*<rdf:Alt>\s*<rdf:li xml:lang=\"x-default\">([^<]*)<", t).group(1)


def look_xml(profile_text):
    """The profile as Lightroom embeds it in a preset: <crs:Look> with the profile's UUID, name, group and settings."""
    h = dict(head(profile_text))
    params = [(k, v) for k, v in head(profile_text) if k not in META or k in ("Version", "ProcessVersion")]
    p = "\n".join(f'       crs:{k}="{v}"' for k, v in params)
    return f'''
   <crs:Look>
    <rdf:Description
     crs:Name="{alt(profile_text, "Name")}"
     crs:Amount="1"
     crs:UUID="{h["UUID"]}"
     crs:SupportsAmount="{h["SupportsAmount"].lower()}"
     crs:SupportsMonochrome="{h["SupportsMonochrome"].lower()}"
     crs:SupportsOutputReferred="{h["SupportsOutputReferred"].lower()}"
     crs:Copyright="{h["Copyright"]}">
     <crs:Group>
      <rdf:Alt>
       <rdf:li xml:lang="x-default">{alt(profile_text, "Group")}</rdf:li>
      </rdf:Alt>
     </crs:Group>
     <crs:Parameters>
      <rdf:Description
{p}/>
     </crs:Parameters>
    </rdf:Description>
   </crs:Look>'''


def recipe_xmp(name, desc, rid, grain_text, sharp_text, profile_text):
    t = grain_text
    sharp = [(k, v) for k, v in head(sharp_text) if k not in META]
    for a, b in [(re.search(r'crs:UUID="[^"]*"', t).group(0), f'crs:UUID="{rid}"'),
                 ('crs:SupportsAmount2="True"', 'crs:SupportsAmount2="False"'),
                 ('crs:SupportsAmount="True"', 'crs:SupportsAmount="False"'),
                 ('\n   crs:RequiresRGBTables="False"', ''),          # the recipe carries a profile table
                 ('\n   crs:HasSettings="True">', "".join(f'\n   crs:{k}="{v}"' for k, v in sharp) + '\n   crs:HasSettings="True">'),
                 (END, look_xml(profile_text) + END)]:
        assert t.count(a) == 1, (name, a[:60])
        t = t.replace(a, b)
    t = re.sub(r'x:xmptk="[^"]*"', f'x:xmptk="{LABEL}"', t, count=1)
    for tag, val in (("Name", name), ("Group", GROUP), ("Description", desc)):
        t = re.sub(rf"(<crs:{tag}>\s*<rdf:Alt>\s*<rdf:li xml:lang=\"x-default\">)[^<]*(<)",
                   lambda m: m.group(1) + val + m.group(2), t, count=1)
    ET.fromstring(t)
    return t


def recipes(version):
    """name -> (file, grain preset file, sharpness preset file, profile file, description)."""
    out = {}
    for look, prof in LOOKS:
        pname = alt(open(os.path.join(HERE, "profiles", prof), encoding="utf-8").read(), "Name")
        for fmt in FORMATS:
            for cam, sfile, cam_words in CAMERAS:
                name = f"TMax100 {look}{fmt} {cam}"
                gname = f"TMax100 Grain {fmt}"
                sname = "TMax100 Film Sharpness" + (" No-AA" if cam == "No-AA" else "")
                desc = (f"Recipe: {pname} + {gname} + {sname}, in one click - for a {fmt} negative and a camera {cam_words}. "
                        f"For a filter, switch the profile afterwards (grain and sharpness stay right). Replaces your Grain, Texture "
                        f"and Sharpening Amount, Radius and Detail and adds the two grain masks (the same masks as {gname}). No edge "
                        f"burn or fill flash: add them if wanted. TMax100 Reset undoes the settings; delete the grain masks in the "
                        f"Masking panel. Version {version}.")
                out[name] = (name.replace(" ", "_") + ".xmp", f"TMax100_Grain_{fmt}.xmp", sfile, prof, desc)
    return out


def rid(name):
    return uuid.uuid5(uuid.NAMESPACE_URL, "tmax-recipe:" + name).hex.upper()


def read(*p):
    return open(os.path.join(HERE, *p), encoding="utf-8").read()


def write(version):
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith(".xmp"):
            os.remove(os.path.join(OUT, f))
    for name, (fn, g, s, p, desc) in recipes(version).items():
        x = recipe_xmp(name, desc, rid(name), read("presets", g), read("presets", s), read("profiles", p))
        with open(os.path.join(OUT, fn), "w", newline="\n", encoding="utf-8") as f:
            f.write(x)
    return len(os.listdir(OUT))


def verify(version):
    """Every recipe = its grain preset (settings, masks and IDs) + its sharpness settings + its profile; returns errors."""
    errs = []
    want = recipes(version)
    have = sorted(f for f in os.listdir(OUT) if f.endswith(".xmp"))
    if have != sorted(v[0] for v in want.values()):
        errs.append(f"recipe files {have}")
    for name, (fn, g, s, p, desc) in want.items():
        if not os.path.exists(os.path.join(OUT, fn)):
            continue
        x = read("recipes", fn)
        gt, st, pt = read("presets", g), read("presets", s), read("profiles", p)
        if x != recipe_xmp(name, desc, rid(name), gt, st, pt):
            errs.append(f"{name}: not what recipes.py writes from its parts")
        mask = lambda t: re.search(r"<crs:MaskGroupBasedCorrections>.*</crs:MaskGroupBasedCorrections>", t, re.S).group(0)
        if mask(x) != mask(gt):
            errs.append(f"{name}: grain masks differ from {g}")
        hx = dict(head(x))
        for k, v in head(gt) + head(st):
            if k not in META and hx.get(k) != v:
                errs.append(f"{name}: {k}={hx.get(k)} vs {v}")
        if set(hx) - META != {k for k, _ in head(gt) + head(st)} - META:
            errs.append(f"{name}: extra settings {sorted(set(hx) - META - {k for k, _ in head(gt) + head(st)})}")
        hp = dict(head(pt))
        lk = re.search(r"<crs:Look>.*</crs:Look>", x, re.S).group(0)
        if f'crs:UUID="{hp["UUID"]}"' not in lk or f'crs:Table_{hp["RGBTable"]}="{hp["Table_" + hp["RGBTable"]]}"' not in lk \
                or f'crs:ConvertToGrayscale="{hp["ConvertToGrayscale"]}"' not in lk:
            errs.append(f"{name}: embedded profile differs from {p}")
        if hx.get("SupportsAmount") != "False" or alt(x, "Group") != GROUP or f"Version {version}." not in desc:
            errs.append(f"{name}: Amount slider, group or version")
    return errs


if __name__ == "__main__":
    import build
    n = write(build.VERSION)
    e = verify(build.VERSION)
    print(f"recipes: {n} written to recipes/; verify: {'OK' if not e else e}")
