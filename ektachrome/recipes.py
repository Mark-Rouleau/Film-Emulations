#!/usr/bin/env python3
"""recipes.py 0.2 (2026-12-23, Ektachrome 1.1; 0.1 of 1.0 in old/) - one-click recipes: the profile plus presets.

Mark, 2026-12-21: "we'll want to ship this with both presets and recipes like we do for the other films". Three recipes, group
"Ektachrome Recipes" (as "TC Recipes"; naming <Prefix> <Look> <Format>, as Gold 200's and TC's):
  E64 Slide 35mm           E64 Slide + E64 Film Sharpness + E64 Grain 35mm
  E64 Magazine Print 35mm  E64 Slide + E64 Film Sharpness + E64 Grain 35mm + E64 Magazine Print
  E64 Dye-Bleach Print 35mm  E64 Dye-Bleach Print + E64 Film Sharpness + E64 Grain 35mm (0.2)
Built from the shipped files (release/Presets, release/Profiles) by TC's method (tc/recipes.py 1.1: helpers copied
unchanged), so a recipe always equals its parts. Differences from TC: E64 Film Sharpness also sets Texture (a global
setting, added to the recipe's settings), and E64 Magazine Print's tone curve and red / orange saturation are added to the
magazine recipe. Same mask and correction IDs as the presets, so applying a preset on top does not add a second mask. The
profile is embedded as a Look the way Lightroom saves one. No fill flash (per photo). No Amount slider. verify() checks every
recipe against its parts.
"""
import hashlib, os, re
from xml.etree import ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
REL = os.path.join(HERE, "release")
GROUP = "Ektachrome Recipes"
LABEL = "ektachrome recipes.py 0.2"
PROFILE, PRINT = "E64_Slide.xmp", "E64_Dye_Bleach_Print.xmp"
GRAIN, SHARP, MAG = "E64_Grain_35mm.xmp", "E64_Film_Sharpness.xmp", "E64_Magazine_Print.xmp"
# name -> (extra global presets, words for the description, profile)
RECIPES = {"E64 Slide 35mm": ((), "the slide itself", PROFILE),
           "E64 Magazine Print 35mm": ((MAG,), "the slide as a magazine printed it, offset on coated paper", PROFILE),
           "E64 Dye-Bleach Print 35mm": ((), "the slide printed directly on a silver-dye bleach material", PRINT)}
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


HS = '\n   crs:HasSettings="True">'


def curve(t):
    m = re.search(r"\n   <crs:ToneCurvePV2012>.*?</crs:ToneCurvePV2012>", t, re.S)
    return m.group(0) if m else ""


def recipe_xmp(name, desc, rid, parts, profile_text):
    """parts: [grain, sharpness, *extra presets] texts. Settings merged, masks of grain then sharpness, curve, profile."""
    t = parts[0]
    extra = "".join(f'\n   crs:{k}="{v}"' for p in parts[1:] for k, v in head(p) if k not in META)
    curves = "".join(curve(p) for p in parts[2:])
    for a, b in [(re.search(r'crs:UUID="[^"]*"', t).group(0), f'crs:UUID="{rid}"'),
                 ('crs:SupportsAmount2="True"', 'crs:SupportsAmount2="False"'),
                 ('crs:SupportsAmount="True"', 'crs:SupportsAmount="False"'),
                 ('\n   crs:RequiresRGBTables="False"', ''),
                 (HS, extra + HS),
                 (SEQ_END, "\n" + corrections(parts[1]) + SEQ_END),
                 (END, curves + look_xml(profile_text) + END)]:
        assert t.count(a) == 1, (name, a[:60])
        t = t.replace(a, b)
    t = re.sub(r'x:xmptk="[^"]*"', f'x:xmptk="{LABEL}"', t, count=1)
    for tag, val in (("Name", name), ("Group", GROUP), ("Description", desc)):
        t = re.sub(rf"(<crs:{tag}>\s*<rdf:Alt>\s*<rdf:li xml:lang=\"x-default\">)[^<]*(<)",
                   lambda m: m.group(1) + val + m.group(2), t, count=1)
    ET.fromstring(t)
    return t


def recipes(version, rel=REL):
    read = lambda *p: open(os.path.join(rel, *p), encoding="utf-8").read()
    names = {f: alt(read("Presets", f), "Name") for f in (GRAIN, SHARP, MAG)}
    out = {}
    for name, (extra, words, prof) in RECIPES.items():
        pname = alt(read("Profiles", prof), "Name")
        parts = " + ".join([pname, names[SHARP], names[GRAIN]] + [names[f] for f in extra])
        mag = (" Also sets the tone curve and red / orange saturation of E64 Magazine Print (the page's lighter black and the "
               "colors its inks cannot reach); to undo that part, set the tone curve to Linear and those two sliders to 0.") if MAG in extra else ""
        desc = (f"Recipe: {parts}, in one click - {words}, with the sharpness and grain of a 35 mm EKTACHROME 64 frame. The "
                f"sharpness preset takes away Lightroom's digital sharpening and some fine detail the film did not hold (made for "
                f"files of about 24 MP: set the Film sharpness mask's Sharpness to -50 up to about 16 MP, -52 for about 42 MP), "
                f"and sets Texture -7.{mag} Replaces your Grain Amount, Size and Frequency and Texture, and adds two masks, Grain "
                f"highlights and Film sharpness (the same masks as the presets, so applying them again does not add more). Add "
                f"E64 Fill Flash per photo if wanted. To undo: delete the two masks in the Masking panel and set Grain Amount and "
                f"Texture to 0. Version {version}.")
        out[name] = (name.replace(" ", "_").replace("-", "_") + ".xmp", (GRAIN, SHARP) + extra, desc)
    return out


def rid(name):
    return hashlib.md5(("ektachrome-recipe:" + name).encode()).hexdigest().upper()


def write(version, rel=REL):
    read = lambda *p: open(os.path.join(rel, *p), encoding="utf-8").read()
    out = os.path.join(rel, "Recipes"); os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.endswith(".xmp"):
            os.remove(os.path.join(out, f))
    for name, (fn, parts, desc) in recipes(version, rel).items():
        x = recipe_xmp(name, desc, rid(name), [read("Presets", p) for p in parts], read("Profiles", RECIPES[name][2]))
        with open(os.path.join(out, fn), "w", newline="\n", encoding="utf-8") as f:
            f.write(x)
    return len(os.listdir(out))


def verify(version, rel=REL):
    """Every recipe = its presets' settings, masks and curve + its profile; returns errors."""
    errs = []
    read = lambda *p: open(os.path.join(rel, *p), encoding="utf-8").read()
    OUT = os.path.join(rel, "Recipes"); want = recipes(version, rel)
    have = sorted(f for f in os.listdir(OUT) if f.endswith(".xmp")) if os.path.isdir(OUT) else []
    if have != sorted(v[0] for v in want.values()):
        errs.append(f"recipe files {have}")
    for name, (fn, parts, desc) in want.items():
        pt = read("Profiles", RECIPES[name][2]); hp = dict(head(pt))
        if not os.path.exists(os.path.join(OUT, fn)):
            continue
        x = open(os.path.join(OUT, fn), encoding="utf-8").read(); texts = [read("Presets", p) for p in parts]
        if x != recipe_xmp(name, desc, rid(name), texts, pt):
            errs.append(f"{name}: not what recipes.py writes from its parts")
        if corrections(x) != corrections(texts[0]) + "\n" + corrections(texts[1]):
            errs.append(f"{name}: masks differ from {GRAIN} + {SHARP}")
        hx = dict(head(x)); want_set = {k: v for p in texts for k, v in head(p) if k not in META}
        if {k: v for k, v in hx.items() if k not in META} != want_set:
            errs.append(f"{name}: settings differ from its presets")
        if curve(x) != "".join(curve(p) for p in texts[2:]):
            errs.append(f"{name}: tone curve differs from its presets")
        lk = re.search(r"<crs:Look>.*</crs:Look>", x, re.S).group(0)
        if f'crs:UUID="{hp["UUID"]}"' not in lk or f'crs:Table_{hp["RGBTable"]}="{hp["Table_" + hp["RGBTable"]]}"' not in lk:
            errs.append(f"{name}: embedded profile differs from {RECIPES[name][2]}")
        if hx.get("SupportsAmount") != "False" or alt(x, "Group") != GROUP or f"Version {version}." not in desc:
            errs.append(f"{name}: Amount slider, group or version")
    return errs


if __name__ == "__main__":
    import build
    print(f"recipes: {write(build.VERSION)} written to release/Recipes/; verify: {verify(build.VERSION) or 'OK'}")
