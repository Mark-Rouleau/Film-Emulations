#!/usr/bin/env python3
"""build.py [OUT_DIR] - rebuilds every Lightroom file from the committed sources (default OUT_DIR: build/).
  tables/*.npy + tables/profiles.json -> Profiles/*.xmp (33x33x33 look tables) and LUTs (cube)/*.cube   (src/hald_cube.py)
  (1.30: a profile can use its own table and color space - profiles.json profile_table / primaries / gamma)
  src/lut_spaces.py                -> LUTs (cube)/Display P3/*_DisplayP3.cube (33 points) and LUTs (cube)/ProPhoto/*_ProPhoto.cube (65 points)
                                      (1.31; the top-level LUTs (cube)/*.cube are sRGB / Rec.709)
  src/make_presets.py                -> Presets/*.xmp
  src/make_recipes.py                -> Recipes/*.xmp (reads the rebuilt Profiles/)
  src/make_guide.py                  -> Kodachrome_for_Lightroom_Guide.pdf (needs reportlab)
Requires Python 3.9+ and numpy. Run check.py afterwards to compare the result with release/."""
import sys, os, json, shutil, subprocess
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent; SRC = ROOT / "src"; sys.path.insert(0, str(SRC))
import hald_cube as h, lut_spaces as ls   # 1.31: lut_spaces
from notice import INSPIRED, COPYRIGHT, TM_NOTICE   # 1.29.1
out = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "build").resolve(); shutil.rmtree(out, ignore_errors=True)
(out / "Profiles").mkdir(parents=True); (out / "LUTs (cube)").mkdir()
meta = json.load(open(ROOT / "tables/profiles.json", encoding="utf-8"))
for stem, m in meta.items():
    T = np.load(ROOT / "tables" / f"{stem}.npy"); assert T.shape == (33, 33, 33, 3), stem   # sRGB table: the LUT (and the profile unless profile_table)
    TP = np.load(ROOT / "tables" / m.get("profile_table", f"{stem}.npy")); assert TP.shape == (33, 33, 33, 3), stem   # 1.30: profile table, may be Display P3
    h.write_xmp(out / "Profiles" / f"{stem}.xmp", TP, m["name"], m["group"], f'{INSPIRED}. {m["description"]}', gamut=m["gamut"],
                copyright=COPYRIGHT, primaries=m.get("primaries", 0), gamma=m.get("gamma", 1))   # 1.30: RGB-table color space (3 = Display P3, 2 = ProPhoto)
    h.write_cube(out / "LUTs (cube)" / f"{stem}.cube", T, m["name"], comments=(f"{INSPIRED}. {COPYRIGHT}.", TM_NOTICE))
    tspace = {2: "ProPhoto", 3: "Display P3"}.get(m.get("primaries", 0), "sRGB")                       # 1.31: wide-gamut LUTs; 2.7: ProPhoto tables (dye-bleach prints)
    for sp, fn, n in (("Display P3", ls.display_p3_lut, 33), ("ProPhoto", ls.prophoto_lut, 65)):
        (out / "LUTs (cube)" / sp).mkdir(exist_ok=True)
        h.write_cube(out / "LUTs (cube)" / sp / f"{stem}_{sp.replace(' ', '')}.cube", fn(TP, tspace, n), f"{m['name']} ({sp})",
                     comments=(f"{INSPIRED}. {COPYRIGHT}.", TM_NOTICE, ls.SPACE_NOTE[sp]))
run = lambda *a, **k: subprocess.run([sys.executable, *map(str, a)], check=True, capture_output=True, text=True, **k)
run(SRC / "make_presets.py", out / "Presets")
run(SRC / "make_recipes.py", out / "Recipes", env={**os.environ, "KC_PROFILES": str(out / "Profiles")})
try:
    run(SRC / "make_guide.py", cwd=out)
except subprocess.CalledProcessError as e:
    print("guide not built (is reportlab installed?):", e.stderr[-300:])
for lf in ("LICENSE", "LICENSE-CONTENT", "LICENSING.md"):   # 1.29.1: license files ship with the release
    shutil.copy(ROOT / lf, out / lf)
print("built:", out)
