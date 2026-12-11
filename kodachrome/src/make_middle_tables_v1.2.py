#!/usr/bin/env python3
"""make_middle_tables.py [--check] - writes the 1955-1973 KC Slide tables from the 1956-2010 KC Slide tables:
  tables/1955-1973_KC_Slide_P3.npy   profile table (Display P3, 33 points), from tables/1956-2010_KC_Slide_P3.npy
  tables/1955-1973_KC_Slide.npy      sRGB table (sRGB / Rec.709 LUT), from tables/1956-2010_KC_Slide.npy
With --check nothing is written: the tables are recomputed and compared with the committed ones (max difference under
1e-6), as check.py does.

Why 1956-2010 is the base: inside one archive (Indiana University's Cushman slides: same photographer, same scanning),
1955-61 and 1962-69 differ from 1946-54 by greens -2.0 / -2.7 degrees of hue and x1.02 / x1.09 saturation, skies x1.20 /
x0.95; the shipped 1956-2010 differs from 1939-1955 on test photos by greens -2.1 degrees, x1.05, skies x1.02 - within
those intervals.
The one change, foliage lightness: in every slide archive measured (openly licensed Flickr scans, Cushman 1955-69,
Library of Congress Margolies) foliage is at least as light relative to the rest of the frame as Lightroom's default
leaves it (share of the frame darker than the foliage .30-.46 vs .31), while 1956-2010 darkens it (.27). Greens'
lightness is lifted with a power curve, L' = L ** (1 / (1 + (K - 1) w)), K = 1.248 - fitted in private research
(2026-12-02) so the test photos' foliage reaches Lightroom's relative lightness, the least lift any archive supports -
so dark foliage lifts most and black and white stay; chroma scaled by L' / L, so saturation (C/L) and hue are kept.
w = greens band in Oklab hue (1 from 110 to 160 degrees, cosine tapers to 0 at 90 and 180) x a chroma ramp from .01 to
.03 (grays untouched). Colors pushed past the table's color space are moved to its edge at the same Oklab lightness and
hue (kodak_model.to_gamut).

Revision history
  1.0  2026-12-02  first version (Kodachrome 2.0 work; the "1955-1973 KC Slide (test)" Mark compared on 2026-12-02:
                   "very similar but distinct enough for their own profiles").
  1.1  2026-12-06  renamed 1955-1973 -> 1955-1961 KC Slide (file and output names only; tables identical, so the
                   profile keeps its internal ID). Inside Cushman this profile matches the 1955-61 slides (old
                   Kodachrome, K-11 process), not 1962-69; Kodachrome II / X got their own profile, 1962-1973 KC Slide
                   (src/make_k2_tables.py). 1.0 kept as make_middle_tables_v1.0.py.
  1.2  2026-12-08  back to 1955-1973 KC Slide (file and output names as 1.0; tables identical, internal ID unchanged).
                   The 1962-1973 profile built in 2.2 was withdrawn before release: once its skies were set to camera
                   saturation and its red shift dropped, it differed from this profile less than K25 differs from K64
                   (0.0 % / 7.2 % of pixels past the visibility gate). Released as 2.1.1. 1.1 kept as make_middle_tables_v1.1.py.
"""
import os, sys
import numpy as np
SRC = os.path.dirname(os.path.abspath(__file__)); TABLES = os.path.join(os.path.dirname(SRC), "tables")
sys.path.insert(0, SRC)
import lut_spaces as LS
import kodak_model as KM

K_LIFT = 1.248
TOL = 1e-6


def lift(T, space):
    M = LS.P3_TO_S if space == "Display P3" else np.eye(3)
    o = LS.lin_ok(LS.s_dec(T.reshape(-1, 3)) @ M.T)
    h = np.degrees(np.arctan2(o[:, 2], o[:, 1])) % 360; Cc = np.hypot(o[:, 1], o[:, 2])
    w = np.where(h < 110, KM._taper(h, 90, 110), np.where(h > 160, KM._taper(h, 180, 160), 1.0)) * KM._taper(Cc, .01, .03)
    L = np.clip(o[:, 0], 0, 1); L2 = L ** (1 / (1 + (K_LIFT - 1) * w))
    f = np.where(L > 1e-6, L2 / np.maximum(L, 1e-6), 1.0)
    t, moved = KM.to_gamut(np.c_[L2, o[:, 1:] * f[:, None]], space)
    return t.reshape(T.shape), moved


def main(check=False):
    worst = 0.0
    for space, suffix in (("Display P3", "_P3"), ("sRGB", "")):
        T, moved = lift(np.load(os.path.join(TABLES, f"1956-2010_KC_Slide{suffix}.npy")), space)
        p = os.path.join(TABLES, f"1955-1973_KC_Slide{suffix}.npy")
        if check:
            d = float(np.abs(np.load(p) - T).max()); worst = max(worst, d)
            print(f"1955-1973 {space:10s}: max difference from committed table {d:.2e}")
        else:
            np.save(p, T); print(f"1955-1973 {space:10s}: written {os.path.basename(p)}; nodes moved to the gamut edge {moved}")
    if check:
        print("middle tables reproduce:", "OK" if worst < TOL else "FAILED"); return worst < TOL
    return True


if __name__ == "__main__":
    sys.exit(0 if main("--check" in sys.argv) else 1)
