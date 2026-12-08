#!/usr/bin/env python3
"""make_k2_tables.py 1.2 - RETIRED in Kodachrome 2.1.1 (2026-12-08): the 1962-1973 KC Slide was withdrawn before release
and merged back into 1955-1973 KC Slide, so this script no longer runs (build.py and check.py do not call it). 1.1, the
version that built the unreleased 2.2 tables, is kept as make_k2_tables_v1.1.py, 1.0 as make_k2_tables_v1.0.py; the
history below is 1.1's.

1.1: [--check] - writes the 1962-1973 KC Slide tables (Kodachrome II / X) from the 1955-1961 KC Slide
tables:
  tables/1962-1973_KC_Slide_P3.npy   profile table (Display P3, 33 points), from tables/1955-1961_KC_Slide_P3.npy
  tables/1962-1973_KC_Slide.npy      sRGB table (sRGB / Rec.709 LUT), from tables/1955-1961_KC_Slide.npy
With --check nothing is written: the tables are recomputed and compared with the committed ones (max difference under
1e-6), as check.py does.

Why: Kodachrome II (1961, ASA 25) and Kodachrome-X (1962, ASA 64) replaced the original ASA 10 Kodachrome; the 1962
reviews (Modern Photography, "35mm Daylight Kodachrome-X"; P. Leonian, "Introducing Kodachrome X") describe lighter,
"more normal" skies, pinker faces, neutral shade and blacks. Inside Indiana University's Cushman slides (one
photographer, one scanning), 1955-61 -> 1962-69: blues C/L x0.731 [0.682, 0.779], hue -4.7 deg; skies x0.740,
-4.5 deg; reds hue -8.6 [-12.4, -4.5]; skin / warm midtones C/L x0.905 [0.823, 0.982] - each also in his California
slides alone. The 1955-1961 KC Slide matches his 1955-61 slides (its step from 1939-1954 equals the archive's), so this
profile = 1955-1961 + those changes, as Oklab bands on the table nodes (private research, 2026-12-06):
  blues  (hue 220-300, cosine tapers to 0 at 200 / 320): chroma x BLUE_F, hue + BLUE_DH (1.1: see below)
  reds   (hue 345-25, tapers to 330 / 40):               hue + RED_DH
  skin   (hue 25-60, tapers to 5 / 80; chroma .03-.12, none above .18 - kodak_model's skin band): chroma x SKIN_F
each with a chroma ramp from .01 to .03, so grays are untouched; colors past the table's color space are moved to its
edge at the same Oklab lightness and hue (kodak_model.to_gamut). The four numbers were fitted so Mark's 53 test photos,
measured the archive's way, reach the archive's changes (blue C/L x0.730, blue hue -4.73, red hue -8.57, warm C/L
x0.905); the band parameters differ from the targets because the tapers and the measure's own pixel selection (C > .05
after desaturation) shift the medians. Not carried: lighter scans and lighter blacks in 1962-69 (black stays black -
Mark's printing decision, 2026-12-02); old Kodachrome's bluish shadows (about half a just-noticeable step in the scans).

Blues and skies, 1.1: lighter, truer - not faded. Split into chroma and lightness, Cushman's 1962 sky step is chroma
x0.82 [0.76, 0.89] with the sky's lightness relative to the frame unchanged (x1.00); the whole scan got lighter (K-II's
"milky" blacks), which lowers C/L without changing the color, so the film's step lies between x0.74 and x0.82. And the
1955-1961 KC Slide's skies and blues sit at the camera's saturation (x1.04 / x1.02 of Lightroom's default on the test
photos), not at the "deep, darker" sky the 1962 reviews describe for old Kodachrome - so applying the archive's ratio
to it put Kodachrome II a quarter BELOW the camera (x0.74 / x0.76): faded, not "lighter, truer". Mark (2026-12-08):
"there's a difference between lighter, truer and just faded" - option 1: skies and blues at the camera's saturation,
the hue shift kept. BLUE_F / BLUE_DH refitted on the test photos: sky C/L x1.005 and blue C/L x0.992 of the default,
blue hue -4.73 deg from 1955-1961 (the archive's step). Reds and skin unchanged.

Revision history
  1.0  2026-12-06  first version (Kodachrome 2.2; Mark on the test profile: "I very much like the new profile").
  1.1  2026-12-08  blues and skies at the camera's saturation, hue shift kept (BLUE_F 0.617263 -> 0.950923,
                   BLUE_DH +1.128073 -> -4.914871); Kodachrome 2.2 before release. 1.0 kept as make_k2_tables_v1.0.py.
"""
import sys
sys.exit("make_k2_tables.py 1.2: retired in Kodachrome 2.1.1 (1962-1973 KC Slide merged into 1955-1973 KC Slide). "
         "See make_k2_tables_v1.1.py.")

import os, sys
import numpy as np
SRC = os.path.dirname(os.path.abspath(__file__)); TABLES = os.path.join(os.path.dirname(SRC), "tables")
sys.path.insert(0, SRC)
import lut_spaces as LS
import kodak_model as KM

BLUE_F, BLUE_DH, RED_DH, SKIN_F = 0.950923, -4.914871, -11.956654, 0.866001     # 1.1: BLUE_F, BLUE_DH (1.0: 0.617263, 1.128073)
TOL = 1e-6


def band(h, a0, a1, b1, b0):
    """0 below a0, cosine ramp to 1 at a1, 1 to b1, ramp to 0 at b0 (degrees; may wrap through 0)."""
    hh = (h - a0) % 360; w1, w2, w3 = (a1 - a0) % 360, (b1 - a0) % 360, (b0 - a0) % 360
    return np.where(hh < w1, KM._taper(hh, 0, w1), np.where(hh <= w2, 1.0, np.where(hh < w3, KM._taper(hh, w3, w2), 0.0)))


def k2(T, space):
    M = LS.P3_TO_S if space == "Display P3" else np.eye(3)
    o = LS.lin_ok(LS.s_dec(T.reshape(-1, 3)) @ M.T)
    h = np.degrees(np.arctan2(o[:, 2], o[:, 1])) % 360; Cc = np.hypot(o[:, 1], o[:, 2]); ramp = KM._taper(Cc, .01, .03)
    wb = band(h, 200, 220, 300, 320) * ramp; wr = band(h, 330, 345, 25, 40) * ramp
    ws = band(h, 5, 25, 60, 80) * KM._taper(Cc, .01, .03) * KM._taper(Cc, .18, .12)
    hr = np.arctan2(o[:, 2], o[:, 1]) + np.radians(BLUE_DH * wb + RED_DH * wr)
    C2 = Cc * (1 + (BLUE_F - 1) * wb) * (1 + (SKIN_F - 1) * ws)
    t, moved = KM.to_gamut(np.c_[o[:, 0], C2 * np.cos(hr), C2 * np.sin(hr)], space)
    return t.reshape(T.shape), moved


def main(check=False):
    worst = 0.0
    for space, suffix in (("Display P3", "_P3"), ("sRGB", "")):
        T, moved = k2(np.load(os.path.join(TABLES, f"1955-1961_KC_Slide{suffix}.npy")), space)
        p = os.path.join(TABLES, f"1962-1973_KC_Slide{suffix}.npy")
        if check:
            d = float(np.abs(np.load(p) - T).max()); worst = max(worst, d)
            print(f"1962-1973 {space:10s}: max difference from committed table {d:.2e}")
        else:
            np.save(p, T); print(f"1962-1973 {space:10s}: written {os.path.basename(p)}; nodes moved to the gamut edge {moved}")
    if check:
        print("Kodachrome II / X tables reproduce:", "OK" if worst < TOL else "FAILED"); return worst < TOL
    return True


if __name__ == "__main__":
    sys.exit(0 if main("--check" in sys.argv) else 1)
