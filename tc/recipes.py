#!/usr/bin/env python3
"""recipes.py 1.1 (2026-12-19, TC 2.3: the per-size Sharpness in the descriptions follows TC Film Sharpness 2.3; 1.0 kept as
old/recipes_1_0.py). 1.0 (2026-12-15, TC 2.2) - one-click recipes: profile + TC Film Sharpness + TC Grain 35mm.

Mark, 2026-12-15: "we can now add recipes for a one-click change" (the 2026-12-13 recipe decision left TC out because it had
only TC Fill Flash, which is per photo; project note claude/preset-normalization.md section 9). Two recipes, group "TC
Recipes", one per profile:
  TC Print 35mm    TC-Print   + TC Film Sharpness + TC Grain 35mm
  TC Theater 35mm  TC-Theater + TC Film Sharpness + TC Grain 35mm
Naming as Gold 200's recipes ("G200 35mm"): <Prefix> <Look> <Format>; the format is the 35 mm release print the sharpness
and grain describe (and keeps the recipe file names apart from the profiles' TC_Print.xmp / TC_Theater.xmp). No camera type:
TC Film Sharpness is one setting for every camera (the fit's best over cameras with and without an anti-aliasing filter).

Built from the shipped files (release/Presets, release/Profiles), so a recipe always equals its parts - the builder of
gold200/recipes.py 1.0, with one difference: TC Film Sharpness is a mask, not global settings, so its correction (the exact
text of the preset's <rdf:li>, same correction and mask IDs) is added after the grain mask, as Kodachrome's make_recipes 1.30
adds KC Film Sharpness to its K25 / K64 recipes. Same IDs as the presets, so applying a preset on top does not add a second
mask (Kodachrome 2.3 found shared IDs do not stack). The profile is embedded as a Look the way Lightroom saves one (UUID,
name, group, settings and table unchanged). No fill flash (per photo). No Amount slider (it would scale profile, grain and
softness together). verify() checks every recipe against its parts.
"""
import hashlib, os, re
from xml.etree import ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
REL = os.path.join(HERE, "release")
GROUP = "TC Recipes"
LABEL = "tc recipes.py 1.0"
GRAIN, SHARP = "TC_Grain_35mm.xmp", "TC_Film_Sharpness.xmp"
# name -> (profile file, words for the description)
RECIPES = {"TC Print 35mm": ("TC_Print.xmp", "the print itself"),
           "TC Theater 35mm": ("TC_Theater.xmp", "the print as it looked from a theater seat, shown for a monitor")}
META = {"PresetType", "Cluster", "UUID", "SupportsAmount2", "SupportsAmount", "SupportsColor", "SupportsMonochrome",
        "SupportsHighDynamicRange", "SupportsNormalDynamicRange", "SupportsSceneReferred", "SupportsOutputReferred",
        "RequiresRGBTables", "ShowInPresets", "ShowInQuickActions", "CameraModelRestriction", "Copyright", "ContactInfo",
        "Version", "CompatibleVersion", "ProcessVersion", "HasSettings"}
END = "\n  </rdf:Description>\n </rdf:RDF>"
SEQ_END = "\n    </rdf:Seq>\n   </crs:MaskGroupBasedCorrections>"


def head(t):
    """The top-level rdf:Description's attributes, in order (everything before <crs:Name>)."""
    return re.findall(r'\n   crs:(\w+)="([^"]*)"', t.split("<crs:Name>", 1)[0])


def alt(t, tag):
    return re.search(rf"<crs:{tag}>\s*<rdf:Alt>\s*<rdf:li xml:lang=\"x-default\">([^<]*)<", t).group(1)


def corrections(t):
    """The <rdf:li> entries of a preset's MaskGroupBasedCorrections, as text."""
    seq = re.search(r"<crs:MaskGroupBasedCorrections>\s*<rdf:Seq>\n(.*)" + re.escape(SEQ_END), t, re.S).group(1)
    return seq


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
    assert not sharp, sharp                       # TC Film Sharpness sets nothing outside its mask
    for a, b in [(re.search(r'crs:UUID="[^"]*"', t).group(0), f'crs:UUID="{rid}"'),
                 ('crs:SupportsAmount2="True"', 'crs:SupportsAmount2="False"'),
                 ('crs:SupportsAmount="True"', 'crs:SupportsAmount="False"'),
                 ('\n   crs:RequiresRGBTables="False"', ''),          # the recipe carries a profile table
                 (SEQ_END, "\n" + corrections(sharp_text) + SEQ_END),  # the Film sharpness mask after the grain mask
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
    """name -> (file, profile file, description); rel = the release folder read."""
    read = lambda *p: open(os.path.join(rel, *p), encoding="utf-8").read()
    gname, sname = alt(read("Presets", GRAIN), "Name"), alt(read("Presets", SHARP), "Name")
    out = {}
    for name, (prof, words) in RECIPES.items():
        pname = alt(read("Profiles", prof), "Name")
        desc = (f"Recipe: {pname} + {sname} + {gname}, in one click - {words}, with the softness and grain of a 35 mm "
                f"dye-transfer print. The softness takes away fine detail a print did not hold (made for files of about 24 MP: "
                f"set the Film sharpness mask's Sharpness to -52 for about 12 MP, -53 for about 16 MP, -57 for about 42 MP). Replaces your Grain "
                f"Amount, Size and Frequency and adds two masks, Grain light tones and Film sharpness (the same masks as the "
                f"presets, so applying them again does not add more). Add TC Fill Flash per photo if wanted. To undo: delete the "
                f"two masks in the Masking panel and set Grain Amount to 0. Version {version}.")
        out[name] = (name.replace(" ", "_") + ".xmp", prof, desc)
    return out


def rid(name):
    return hashlib.md5(("tc-recipe:" + name).encode()).hexdigest().upper()


def write(version, rel=REL):
    """Write rel/Recipes from rel/Presets and rel/Profiles (build.py passes its output folder)."""
    read = lambda *p: open(os.path.join(rel, *p), encoding="utf-8").read()
    out = os.path.join(rel, "Recipes")
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.endswith(".xmp"):
            os.remove(os.path.join(out, f))
    for name, (fn, p, desc) in recipes(version, rel).items():
        x = recipe_xmp(name, desc, rid(name), read("Presets", GRAIN), read("Presets", SHARP), read("Profiles", p))
        with open(os.path.join(out, fn), "w", newline="\n", encoding="utf-8") as f:
            f.write(x)
    return len(os.listdir(out))


def verify(version, rel=REL):
    """Every recipe = TC Grain 35mm (settings, mask, IDs) + TC Film Sharpness's mask + its profile; returns errors."""
    errs = []
    read = lambda *p: open(os.path.join(rel, *p), encoding="utf-8").read()
    OUT = os.path.join(rel, "Recipes")
    want = recipes(version, rel)
    have = sorted(f for f in os.listdir(OUT) if f.endswith(".xmp")) if os.path.isdir(OUT) else []
    if have != sorted(v[0] for v in want.values()):
        errs.append(f"recipe files {have}")
    gt, st = read("Presets", GRAIN), read("Presets", SHARP)
    for name, (fn, p, desc) in want.items():
        if not os.path.exists(os.path.join(OUT, fn)):
            continue
        x = open(os.path.join(OUT, fn), encoding="utf-8").read()
        pt = read("Profiles", p)
        if x != recipe_xmp(name, desc, rid(name), gt, st, pt):
            errs.append(f"{name}: not what recipes.py writes from its parts")
        if corrections(x) != corrections(gt) + "\n" + corrections(st):
            errs.append(f"{name}: masks differ from {GRAIN} + {SHARP}")
        hx = dict(head(x))
        for k, v in head(gt):
            if k not in META and hx.get(k) != v:
                errs.append(f"{name}: {k}={hx.get(k)} vs {v}")
        if set(hx) - META != {k for k, _ in head(gt)} - META:
            errs.append(f"{name}: extra settings {sorted(set(hx) - META - {k for k, _ in head(gt)})}")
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
