"""make_recipes.py OUT_DIR - writes the thirteen "Kodachrome Recipes (KC)" presets (Release 2.7 = make_recipes 1.34; 1.33 kept as make_recipes_v1.33.py, 1.32 kept as make_recipes_v1.32.py, 1.31 kept as make_recipes_v1.31.py, 1.30 as make_recipes_v1.30.py, 1.29 kept as make_recipes_v1.29.py, 1.28 as make_recipes_v1.28.py.
1.34 (2026-12-24): three recipes on the new dye-bleach print profiles (named after their slides) - KC 1960s-70s Dye-Bleach Print, KC 1970s Dye-Bleach Print K25 and
K64: the profile + KC Grain 35mm, and for K25 / K64 the film's KC Film Sharpness with its Texture (as Ektachrome's E64 Dye-Bleach Print 35mm).
No print preset: the profile is the print. The ten earlier recipes are unchanged.
1.33 (2026-12-19): FS_TEXTURE K25 +35, K64 +7 (were +8 / -10). Kodak's E-55 MTF in data/kodachrome_e55.json was about 20 %
low (tools/trace_e55_mtf.py 1.0); refitted with the same method (tools/fit_film_sharpness.py 1.1): K25 +35 over the 12-32 px
band (x1.024; +8 x1.274; searched -60 to +60 - fit_film_sharpness 1.1 widened the search, which stopped at +30), K64 +7 over the whole curve (x1.133; -10 x1.282). Kodak's 1977 data sheets give +29 / +5. Mark
(2026-12-19): "yes". Internal IDs unchanged (pinned). The descriptions name the film's preset, KC Film Sharpness K25 / K64
(make_presets 1.44 split KC Film Sharpness; same mask, same Texture as the recipe).
1.32 (2026-12-16): the K25 / K64 slide recipes set Texture with KC Film Sharpness (FS_TEXTURE): KC 1974-2010 K25 Slide +8,
KC 1974-2010 K64 Slide -10. Fitted to Kodak's E-55 MTF over Mark's chart exports (mask -51 measured; Texture on top of the mask
measured at +10 = 1.62 x the round-1 Texture model, two exports agree): K25's edge-effect lift at 16-25 px (film 1.08-1.09) -
Texture +8 matches it best (12-32 px rms x1.024, whole curve x1.117; Texture 0: x1.093 / x1.074); K64 has no lift and is a little
below a digital file there - Texture -10 (whole curve x1.087, best -12 x1.085; Texture 0: x1.148). Mark (2026-12-16): "+8/10 ok".
The descriptions name it. Internal IDs pinned (make_presets PIN_UUID). Private record: claude/kodachrome-depth-check.md.
1.31 (2026-12-13): KC Grain renamed KC Grain 35mm (make_presets 1.41): the recipes read its settings and name it in their
descriptions ("Includes KC Grain 35mm"); settings and internal IDs unchanged.
1.30 (2026-12-12): KC 1974-2010 K25 Slide and KC 1974-2010 K64 Slide include KC Film Sharpness (make_presets 1.40) - its
"Film sharpness" mask inserted as the exact text of the preset's correction, same sync IDs, so applying the preset on top does not
add a second mask (Mark: "add it to the k25/k64 recipes only for now"; the sharpness data are Kodachrome 25 / 64's). Other recipes
unchanged; their descriptions unchanged.
1.29 (2026-12-11): generator label only - the recipes follow make_presets 1.39 (KC Classic Slide without Texture / Clarity, KC
Old Lens Texture -5) and the 1955-1973 KC Slide darks (make_middle_tables 1.3). 1.27 kept as
make_recipes_v1.27.py. 1.28 (2026-12-08): the 1.27 split withdrawn - back to the ten recipes of 1.26 (KC 1955-1973 Slide
restored, KC 1962-1973 Slide removed, KC 1960s-70s Lab Print on 1955-1973 KC Slide again); 2.2 was not released. 1.26 kept as
make_recipes_v1.26.py, 1.25 as
make_recipes_v1.25.py. 1.26 (2026-12-05): descriptions end "Version <RELEASE>." (make_presets 1.35's loop) and the generator label
says make_recipes.py 1.26 (it said 1.15). Settings unchanged. 2.0 work = make_recipes 1.25; 1.24 kept as
make_recipes_v1.24.py, 1.23 as make_recipes_v1.23.py). 1.25 (2026-12-03): every recipe includes KC Grain (its grain
settings and highlight mask, as the preset; Mark: "let's add grain to all the recipes"). 1.24 (2026-12-02, Kodachrome 2.0 work): 1956-2010 KC Slide dropped (Mark: "2" - drop it), so its three
recipes move to the new profiles, split by era with K25 and K64 versions (Mark: "split by era, add K25 and K64 recipes"):
KC 1960s-2000s Slide -> KC 1955-1973 Slide, KC 1974-2010 K25 Slide, KC 1974-2010 K64 Slide; KC 1960s-70s Lab Print -> 1955-1973;
KC 1970s Gallery Print -> KC 1970s Gallery Print K25 / K64; 1939-1955 KC Slide renamed 1939-1954 (same table). 1.23 (2026-11-27): KC 1974-2010 K25 dropped - with K25 grain merged into the shared KC Grain presets it would only
be KC 1960s-2000s Slide + 24 MP grain (Mark: "Drop it"). Earlier:
each recipe = one KC profile (embedded as a Look, read from $KC_PROFILES) + the named KC presets, built from
make_presets.py's own layer definitions, so a recipe always equals profile + the named presets. History: CHANGELOG.md."""
import sys, re, hashlib, xml.etree.ElementTree as ET
from pathlib import Path
HERE = Path(__file__).parent
src = (HERE / "make_presets.py").read_text()
pre, loop = src.split("for name, (grp, desc, s) in P.items():", 1)
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
ns = {"__name__": "recipes"}; sys_argv = sys.argv; sys.argv = ["x", str(out / "_tmp")]
exec(pre, ns); sys.argv = sys_argv
P0, SLIDE, PRINT, OPTIC, GRAIN, GLOW = ns["P"], ns["SLIDE"], ns["PRINT"], ns["OPTIC"], ns["GRAIN"], ns["GLOW"]
import os
assert os.environ.get("KC_PROFILES"), "set KC_PROFILES to the folder with the three profile .xmp files"
_PD = Path(os.environ["KC_PROFILES"])
PROF = {"Std": _PD / "1939-1954_KC_Slide.xmp", "Dense": _PD / "1938-1951_KC_Sheet.xmp", "Mid": _PD / "1955-1973_KC_Slide.xmp",
        "K25": _PD / "1974-2010_KC_Slide_K25.xmp", "K64": _PD / "1974-2010_KC_Slide_K64.xmp",   # 1.24
        "MidP": _PD / "1955-1973_KC_Slide_Dye_Bleach_Print.xmp", "K25P": _PD / "1974-2010_KC_Slide_K25_Dye_Bleach_Print.xmp", "K64P": _PD / "1974-2010_KC_Slide_K64_Dye_Bleach_Print.xmp"}   # 1.34
def look_xml(p):
    t = p.read_text(encoding="utf-8"); g = lambda k: re.search(rf'crs:{k}="([^"]*)"', t).group(1)
    name = re.search(r'<crs:Name>.*?x-default">([^<]*)<', t, re.S).group(1); grp = re.search(r'<crs:Group>.*?x-default">([^<]*)<', t, re.S).group(1)
    u = g("UUID"); tab = re.search(rf'crs:Table_{u}="([^"]*)"', t).group(1)
    return name, f'''
   <crs:Look>
    <rdf:Description
     crs:Name="{name}"
     crs:Amount="1"
     crs:UUID="{u}"
     crs:SupportsAmount="true"
     crs:SupportsMonochrome="true"
     crs:SupportsOutputReferred="true"
     crs:Copyright="">
     <crs:Group>
      <rdf:Alt>
       <rdf:li xml:lang="x-default">{grp}</rdf:li>
      </rdf:Alt>
     </crs:Group>
     <crs:Parameters>
      <rdf:Description
       crs:Version="{g('Version')}"
       crs:ProcessVersion="{g('ProcessVersion')}"
       crs:ConvertToGrayscale="False"
       crs:RGBTable="{u}"
       crs:Table_{u}="{tab}"/>
     </crs:Parameters>
    </rdf:Description>
   </crs:Look>'''
def S(n): return {k: v for k, v in P0[n][2].items() if k in SLIDE}
def PR(n): return {k: v for k, v in P0[n][2].items() if k in PRINT}
OLD = {k: v for k, v in P0["KC Old Lens"][2].items() if k in OPTIC or k in GLOW or k in ("Texture", "Clarity2012")}   # glow cand 1.1: mask-free
KCG = {k: v for k, v in P0["KC Grain 35mm"][2].items() if k in GRAIN}; KCG_MASK = P0["KC Grain 35mm"][2]["_rangemask"]   # 1.25; 1.31: renamed
CLASSIC = S("KC Classic Slide"); EARLY_SLIDE = {**CLASSIC, "Exposure2012": "0.00"}
G = "Kodachrome Recipes (KC)"
FS_RECIPES = ("KC 1974-2010 K25 Slide", "KC 1974-2010 K64 Slide", "KC 1970s Dye-Bleach Print K25", "KC 1970s Dye-Bleach Print K64")   # 1.30
FS_TEXTURE = {"KC 1974-2010 K25 Slide": "+35", "KC 1974-2010 K64 Slide": "+7", "KC 1970s Dye-Bleach Print K25": "+35", "KC 1970s Dye-Bleach Print K64": "+7"}
FS_PRESET = {"KC 1974-2010 K25 Slide": "KC Film Sharpness K25", "KC 1974-2010 K64 Slide": "KC Film Sharpness K64",
             "KC 1970s Dye-Bleach Print K25": "KC Film Sharpness K25", "KC 1970s Dye-Bleach Print K64": "KC Film Sharpness K64"}   # 1.33   # 1.32: Texture with the sharpness mask (1.33: corrected MTF)
R = [  # name, profile, slide layer, print layer, old lens?, description
 ("KC 1940s Slide", "Std", CLASSIC, dict(PRINT), True, "1939-1954 KC Slide + KC Old Lens (uncoated lenses, 1939 to ~1946; its glow needs Lightroom Classic 16) + KC Classic Slide."),
 ("KC 1940s Sheet Film", "Dense", dict(SLIDE), dict(PRINT), False, "1938-1951 KC Sheet: 4x5 Kodachrome Professional sheet film (1938-51). No slide or lens presets."),
 ("KC 1950s Slide", "Std", CLASSIC, dict(PRINT), False, "1939-1954 KC Slide + KC Classic Slide (coated lenses). For slides from 1955 on use KC 1955-1973 Slide."),
 ("KC 1950s-60s Album Print", "Std", dict(SLIDE), PR("KC Internegative Print"), False, "1939-1954 KC Slide + KC Internegative Print: the drugstore print from a slide."),
 ("KC 1955-1973 Slide", "Mid", CLASSIC, dict(PRINT), False, "1955-1973 KC Slide + KC Classic Slide: Kodachrome, Kodachrome II and X, 1955 to 1973."),
 ("KC 1974-2010 K25 Slide", "K25", CLASSIC, dict(PRINT), False, "1974-2010 KC Slide K25 + KC Classic Slide: Kodachrome 25, 1974 to 2010."),
 ("KC 1974-2010 K64 Slide", "K64", CLASSIC, dict(PRINT), False, "1974-2010 KC Slide K64 + KC Classic Slide: Kodachrome 64, 1974 to 2010."),
 ("KC 1960s-70s Lab Print", "Mid", dict(SLIDE), PR("KC Type R Print"), False, "1955-1973 KC Slide + KC Type R Print: the lab print made straight from the slide."),
 ("KC 1970s Gallery Print K25", "K25", dict(SLIDE), PR("KC Gallery Print"), False, "1974-2010 KC Slide K25 + KC Gallery Print: an exhibition print from a Kodachrome 25 slide."),
 ("KC 1970s Gallery Print K64", "K64", dict(SLIDE), PR("KC Gallery Print"), False, "1974-2010 KC Slide K64 + KC Gallery Print: an exhibition print from a Kodachrome 64 slide."),
 ("KC 1960s-70s Dye-Bleach Print", "MidP", dict(SLIDE), dict(PRINT), False, "1955-1973 KC Slide Dye-Bleach Print: the slide printed directly on a silver-dye bleach material (sold from 1967). No print preset needed."),   # 1.34
 ("KC 1970s Dye-Bleach Print K25", "K25P", dict(SLIDE), dict(PRINT), False, "1974-2010 KC Slide K25 Dye-Bleach Print: a Kodachrome 25 slide printed directly on a silver-dye bleach material. No print preset needed."),
 ("KC 1970s Dye-Bleach Print K64", "K64P", dict(SLIDE), dict(PRINT), False, "1974-2010 KC Slide K64 Dye-Bleach Print: a Kodachrome 64 slide printed directly on a silver-dye bleach material. No print preset needed."),
]
P = {}; LOOK = {}
for name, prof, sl, pr, old, desc in R:
    assert len(name) <= 30, name
    s = {**SLIDE, **sl, **PRINT, **pr, **(OLD if old else {**OPTIC, **GLOW}), **KCG, "_rangemask": KCG_MASK}   # 1.2: grain layer (1.23: K25 grain gone; 1.25: KC Grain in every recipe)
    if name in FS_TEXTURE: s["Texture"] = FS_TEXTURE[name]   # 1.32
    pn, lx = look_xml(PROF[prof]); LOOK[name] = lx
    tx = f" (with Texture {FS_TEXTURE[name]}: Kodak's sharpness data for this film)" if name in FS_TEXTURE else ""
    P[name] = (G, f"Recipe: {desc} Includes KC Grain 35mm{' and ' + FS_PRESET[name] + tx if name in FS_RECIPES else ''}. Profile: {pn}.", s)   # 1.25: names the grain; 1.30: and the sharpness mask
ns2 = dict(ns); ns2["P"] = P; ns2["out"] = out; ns2["__file__"] = str(HERE / "make_presets.py")   # 1.30: the template path
exec("for name, (grp, desc, s) in P.items():" + loop, ns2)
FS_LI = ns2["film_sharpness_correction"]()   # 1.30
for name, lx in LOOK.items():
    f = out / f"{name.replace(' ', '_')}.xmp"; x = re.sub(r"make_presets\.py [0-9.]+", "make_recipes.py 1.34", f.read_text(encoding="utf-8"), count=1)
    x = x.replace("\n  </rdf:Description>\n </rdf:RDF>", lx + "\n  </rdf:Description>\n </rdf:RDF>", 1)
    if name in FS_RECIPES:   # 1.30: the Film sharpness correction after the grain mask's
        end = "\n    </rdf:Seq>\n   </crs:MaskGroupBasedCorrections>"; assert x.count(end) == 1, name
        x = x.replace(end, "\n" + FS_LI + end, 1)
    ET.fromstring(x)
    f.write_text(x, encoding="utf-8", newline="\n")
import shutil; shutil.rmtree(out / "_tmp", ignore_errors=True)
print("recipes:", len(LOOK))
