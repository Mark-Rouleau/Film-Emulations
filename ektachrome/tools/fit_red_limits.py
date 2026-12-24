#!/usr/bin/env python3
"""fit_red_limits.py 1.0 (2026-12-24, Ektachrome 1.2) - where the dye-bleach prints' red-detail step begins (src/dye_bleach.py, step 6).

  python tools/fit_red_limits.py SKIN.json [--check]

Prints, for EKTACHROME 64 and for Kodachrome 64 / 25, the 75th percentile of redness over 100 measured skin reflectances; RED_LO in
ektachrome/src/dye_bleach.py and kodachrome/src/dye_bleach_print.py are these numbers. --check fails if they differ by over 0.002.
Data (not in this repository): NIST Reference Data Set of Human Skin Reflectance (Cooksey, Allen, Tsai 2017, doi 10.6028/jres.122.026),
as packed in github.com/OwlMightyCh/film-scan-calibration (data/standards/reflectance/nist_skin.json).
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); TOP = os.path.dirname(ROOT)
sys.path[:0] = [os.path.join(ROOT, "src"), os.path.join(TOP, "kodachrome", "src"), os.path.join(TOP, "gold200"), os.path.join(TOP, "gold200", "tools")]
import model as M, ekta_model as EM, dye_bleach as DB, dye_bleach_print as KP, fit_red_map as FR

if __name__ == "__main__":
    skin = M.spectra_to_prophoto(FR.munsell(sys.argv[1])); bad = False
    e64 = EM.EktaSlide("ektachrome64_1977", keep_cast="relative", cast_scale=EM.CC05_SCALE, blues=True, film_maps=True)
    for name, slide, used in [("EKTACHROME 64", e64, DB.RED_LO)] + [(f"Kodachrome {f}", KP.film_slide(f), KP.RED_LO[f]) for f in ("64", "25")]:
        v = float(np.percentile(DB.redness(slide, skin), 75)); ok = abs(v - used) <= 0.002; bad |= not ok
        print(f"{name}: skin redness, 75th percentile {v:.4f}; used {used} {'OK' if ok else 'DIFFERS'}")
    sys.exit(bad and "--check" in sys.argv)
