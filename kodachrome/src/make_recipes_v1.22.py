"""make_recipes.py OUT_DIR - writes the eight "Kodachrome Recipes (KC)" presets (Release 1.29 = make_recipes 1.22):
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
GK25 = {k: v for k, v in P0["KC Grain K25 24MP"][2].items() if k in GRAIN}
import os
assert os.environ.get("KC_PROFILES"), "set KC_PROFILES to the folder with the three profile .xmp files"
_PD = Path(os.environ["KC_PROFILES"])
PROF = {"Std": _PD / "1939-1955_KC_Slide.xmp", "Dense": _PD / "1938-1951_KC_Sheet.xmp", "Slide": _PD / "1956-2010_KC_Slide.xmp"}
PROF["K25"] = PROF["Slide"]   # 1.12: Kodak Data extras removed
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
CLASSIC = S("KC Classic Slide"); EARLY_SLIDE = {**CLASSIC, "Exposure2012": "0.00"}
G = "Kodachrome Recipes (KC)"
R = [  # name, profile, slide layer, print layer, old lens?, description
 ("KC 1940s Slide", "Std", CLASSIC, dict(PRINT), True, "1939-1955 KC Slide + KC Old Lens (uncoated lenses, 1939 to ~1946; its glow needs Lightroom Classic 16) + KC Classic Slide."),
 ("KC 1940s Sheet Film", "Dense", dict(SLIDE), dict(PRINT), False, "1938-1951 KC Sheet: 4x5 Kodachrome Professional sheet film (1938-51). No slide or lens presets."),
 ("KC 1950s Slide", "Std", CLASSIC, dict(PRINT), False, "1939-1955 KC Slide + KC Classic Slide (coated lenses). For slides from 1956 on use KC 1960s-2000s Slide."),
 ("KC 1950s-60s Album Print", "Std", dict(SLIDE), PR("KC Internegative Print"), False, "1939-1955 KC Slide + KC Internegative Print: the drugstore print from a slide."),
 ("KC 1960s-2000s Slide", "Slide", CLASSIC, dict(PRINT), False, "1956-2010 KC Slide + KC Classic Slide. Also for late-1950s slides (from 1956: richer greens)."),
 ("KC 1960s-70s Lab Print", "Slide", dict(SLIDE), PR("KC Type R Print"), False, "1956-2010 KC Slide + KC Type R Print: the lab print made straight from the slide."),
 ("KC 1970s Gallery Print", "Slide", dict(SLIDE), PR("KC Gallery Print"), False, "1956-2010 KC Slide + KC Gallery Print: an exhibition print from the slide."),
 ("KC 1974-2010 K25", "K25", CLASSIC, dict(PRINT), False, "1956-2010 KC Slide + KC Classic Slide + KC Grain K25 24MP (Kodachrome 25's finer grain)."),
]
P = {}; LOOK = {}
for name, prof, sl, pr, old, desc in R:
    assert len(name) <= 30, name
    s = {**SLIDE, **sl, **PRINT, **pr, **(OLD if old else {**OPTIC, **GLOW}), **(GK25 if prof == "K25" else GRAIN)}   # 1.2: grain layer
    if prof == "K25": s["_rangemask"] = P0["KC Grain K25 24MP"][2]["_rangemask"]   # 1.4: K25 grain highlight mask
    pn, lx = look_xml(PROF[prof]); LOOK[name] = lx
    P[name] = (G, f"Recipe: {desc} Profile: {pn}.", s)
ns2 = dict(ns); ns2["P"] = P; ns2["out"] = out
exec("for name, (grp, desc, s) in P.items():" + loop, ns2)
for name, lx in LOOK.items():
    f = out / f"{name.replace(' ', '_')}.xmp"; x = re.sub(r"make_presets\.py [0-9.]+", "make_recipes.py 1.15", f.read_text(encoding="utf-8"), count=1)
    x = x.replace("\n  </rdf:Description>\n </rdf:RDF>", lx + "\n  </rdf:Description>\n </rdf:RDF>", 1); ET.fromstring(x)
    f.write_text(x, encoding="utf-8", newline="\n")
import shutil; shutil.rmtree(out / "_tmp", ignore_errors=True)
print("recipes:", len(LOOK))
