#!/usr/bin/env python3
"""recipes.py 1.2 (2026-12-28, Gold 200 2.0; 1.1 2026-12-23, 1.0 2026-12-13) - one-click recipes: profile + grain + film sharpness.

Mark, 2026-12-13: recipes "as a one-click convenience" (T-MAX and Gold 200; TC has nothing to bundle). Three recipes,
group "Gold 200 Recipes", one per negative format and camera type where the presets differ:
  G200 35mm       Gold 200 Print + G200 Grain 35mm + G200 Film Sharpness (any camera)
  G200 120 No-AA  Gold 200 Print + G200 Grain 120  + G200 Film Sharpness (camera without an anti-aliasing filter)
  G200 120 AA     Gold 200 Print + G200 Grain 120  + G200 Film Sharpness 120 AA (camera with one)
Naming (project note claude/preset-normalization.md): the camera type is spelled out where it changes the recipe.

Each recipe is built from the shipped files (release/Presets, release/Profiles), so it always equals its parts - the
same builder as tmax100/recipes.py 1.0: the grain preset's text kept (grain settings and both "Grain ..." masks with the
same correction and mask IDs, so applying the grain preset on top uses the same IDs; Kodachrome 2.3 found that shared IDs
do not stack, still to be confirmed in Lightroom for grain masks), the film sharpness settings (Texture, Sharpening
Amount / Radius / Detail), and the profile embedded as a Look the way Lightroom saves one (UUID, name, group, settings and
table unchanged). 1.1: the description no longer mentions the warm and bright
prints (dropped in 1.4); 1.0 kept as old/recipes_1.0.py. 1.2: the profile is Gold 200 Print (was Gold 200 Lab Print);
names, IDs and presets unchanged; 1.1 kept as old/recipes_1.1.py. No edge burn or fill flash (taste, per photo). No Amount slider (it would scale profile, grain and sharpening
together). verify() checks every recipe against its parts.
"""
import hashlib, os, re
from xml.etree import ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
REL = os.path.join(HERE, "release")
OUT = os.path.join(REL, "Recipes")
GROUP = "Gold 200 Recipes"
LABEL = "gold200 recipes.py 1.2"
PROFILE = "Gold200_Print.xmp"
# name -> (grain preset, sharpness preset, words for the description)
RECIPES = {"G200 35mm": ("G200_Grain_35mm.xmp", "G200_Film_Sharpness.xmp", "a 35 mm negative, any camera"),
           "G200 120 No-AA": ("G200_Grain_120.xmp", "G200_Film_Sharpness.xmp", "a 120 negative and a camera without an anti-aliasing filter"),
           "G200 120 AA": ("G200_Grain_120.xmp", "G200_Film_Sharpness_120_AA.xmp", "a 120 negative and a camera with an anti-aliasing filter")}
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


def recipes(version, rel=REL):
    """name -> (file, grain preset file, sharpness preset file, profile file, description); rel = the release folder read."""
    read = lambda *p: open(os.path.join(rel, *p), encoding="utf-8").read()
    pname = alt(read("Profiles", PROFILE), "Name")
    out = {}
    for name, (g, s, words) in RECIPES.items():
        gname = alt(read("Presets", g), "Name")
        sname = alt(read("Presets", s), "Name")
        desc = (f"Recipe: {pname} + {gname} + {sname}, in one click - for {words}. Replaces your Grain, Texture and Sharpening Amount, Radius "
                f"and Detail and adds the two grain masks (the same masks as {gname}). No edge burn or fill flash: add them if "
                f"wanted. G200 Reset undoes the settings; delete the grain masks in the Masking panel. Version {version}.")
        out[name] = (name.replace(" ", "_") + ".xmp", g, s, PROFILE, desc)
    return out


def rid(name):
    return hashlib.md5(("gold200-recipe:" + name).encode()).hexdigest().upper()


def write(version, rel=REL):
    """Write rel/Recipes from rel/Presets and rel/Profiles (build.py passes its output folder)."""
    read = lambda *p: open(os.path.join(rel, *p), encoding="utf-8").read()
    out = os.path.join(rel, "Recipes")
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.endswith(".xmp"):
            os.remove(os.path.join(out, f))
    for name, (fn, g, s, p, desc) in recipes(version, rel).items():
        x = recipe_xmp(name, desc, rid(name), read("Presets", g), read("Presets", s), read("Profiles", p))
        with open(os.path.join(out, fn), "w", newline="\n", encoding="utf-8") as f:
            f.write(x)
    return len(os.listdir(out))


def verify(version, rel=REL):
    """Every recipe = its grain preset (settings, masks and IDs) + its sharpness settings + its profile; returns errors."""
    errs = []
    read = lambda *p: open(os.path.join(rel, *p), encoding="utf-8").read()
    OUT = os.path.join(rel, "Recipes")
    want = recipes(version, rel)
    have = sorted(f for f in os.listdir(OUT) if f.endswith(".xmp")) if os.path.isdir(OUT) else []
    if have != sorted(v[0] for v in want.values()):
        errs.append(f"recipe files {have}")
    for name, (fn, g, s, p, desc) in want.items():
        if not os.path.exists(os.path.join(OUT, fn)):
            continue
        x = open(os.path.join(OUT, fn), encoding="utf-8").read()
        gt, st, pt = read("Presets", g), read("Presets", s), read("Profiles", p)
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
    print(f"recipes: {write(build.VERSION)} written to release/Recipes/; verify: {verify(build.VERSION) or 'OK'}")
