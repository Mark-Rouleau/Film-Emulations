#!/usr/bin/env python3
"""build.py [OUT_DIR] - builds the Gold 200 Scan release folder (default: release/): one color profile, its .cube LUTs in three color
spaces, the guide and the license files. The model is scan_model.py; the table format, profile writer and LUT code are gold200's.

Revision history
  1.0  2026-12-27  first release build. Table identical to the private test 2.0D that was tried in Lightroom.
"""
import os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import scan_model as SM
sys.path.insert(1, SM.GOLD)              # gold200/build.py imports its neighbors by name
GB = SM.load("gold200_build", os.path.join(SM.GOLD, "build.py")); AT = GB.AT; load = SM.load

VERSION = "1.0"
INSPIRED = "Inspired by Kodak Gold 200 film"
TM_NOTICE = ("Kodak, Gold, Ektacolor and Edge are trademarks of their respective owners. This independent project is not affiliated "
             "with, sponsored or endorsed by Eastman Kodak Company or Kodak Alaris.")
COPYRIGHT = ("(c) 2026 Mark Rouleau. CC BY-SA 4.0. Film color fitted to measurements by Paulo Cunha Martins - Alchemy Color (Athanor 2027), "
             "CC BY-SA 4.0; reds fitted with paint-chip measurements from OwlMightyCh/film-scan-calibration, CC BY 4.0")
GROUP = "Gold 200"
STEM, NAME = "Gold200_Scan", "Gold 200 Scan"
TEXT = ("The negative scanned and inverted, without paper. Color from measurements of real Gold 200 negatives: strong reds, golden yellows, "
        "redder skin, slightly darker greens, soft cyans. Contrast from Kodak's film curve (E-7022), with black set at the clear film base. "
        "Grays neutral throughout. For the brighter look of many lab scans, raise Exposure to about +0.5.")
GB.VERSION, GB.INSPIRED, GB.TM_NOTICE, GB.COPYRIGHT, GB.GROUP = VERSION, INSPIRED, TM_NOTICE, COPYRIGHT, GROUP      # our own copy of the module
CUBE_SPACES, CURVE, TO_PROPHOTO = GB.CUBE_SPACES, GB.CURVE, GB.TO_PROPHOTO

def cube_name(space, sub): return f"{STEM}.cube" if not sub else f"{STEM}_{space.replace(' ', '')}.cube"

def main():
    out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "release"))
    for sub in ("Profiles", "LUTs (cube)"):
        shutil.rmtree(os.path.join(out, sub), ignore_errors=True); os.makedirs(os.path.join(out, sub))
    model = SM.Scan(); samples, _ = GB.table_samples(model)
    GB.write_xmp(os.path.join(out, "Profiles", f"{STEM}.xmp"), NAME, f"{INSPIRED}. {TEXT} Version {VERSION}.",
                 AT.build_binary(samples, GB.DIV, GB.PRIMARIES_PROPHOTO, GB.GAMMA_SRGB, GB.GAMUT_CLIP, 0.0, 2.0), STEM)
    for space, n, sub in CUBE_SPACES:
        d = os.path.join(out, "LUTs (cube)", sub); os.makedirs(d, exist_ok=True)
        GB.write_cube(os.path.join(d, cube_name(space, sub)), NAME if not sub else f"{NAME} ({space})", GB.cube_values(model, space, n), n, GB.SPACE_NOTE[space])
    for f in ("LICENSE", "LICENSE-CONTENT", "LICENSING.md", "CHANGELOG.md"): shutil.copy(os.path.join(HERE, f), os.path.join(out, f))
    txt = open(os.path.join(HERE, "release_README.txt"), encoding="utf-8").read().replace("{VERSION}", VERSION)
    with open(os.path.join(out, "README.txt"), "w", newline="\n", encoding="utf-8") as f: f.write(txt)
    MG = load("scan_guide", os.path.join(HERE, "make_guide.py")); MG.main(os.path.join(out, MG.OUT_NAME)); print("built:", out)

if __name__ == "__main__": main()
