#!/usr/bin/env python3
"""make_print_tables.py 1.1 (2026-12-30; 1.0: 2026-12-24, Kodachrome 2.7) [--check] - the tables of the three dye-bleach prints (src/dye_bleach_print.py):
  tables/1974-2010_KC_Slide_K64_Dye_Bleach_Print_PP.npy, and the same for K25    profile tables, ProPhoto primaries with the sRGB curve, 33 points
  tables/1967-1973_KC_Slide_Dye_Bleach_Print_P3.npy                       profile table, Display P3 (as its slide profile)
  the same names without _PP / _P3                                  sRGB tables (sRGB / Rec.709 LUTs)
In a Display P3 or sRGB table, colors past its space are moved to the edge at the same Oklab lightness and hue (kodak_model.to_gamut).
With --check nothing is written: recomputed and compared with the committed tables (largest difference under 1e-6).
  1.1: at the edge of a table's color space a rounding difference in the 16th digit decides which way the search for the edge goes, and
  processors round differently. So up to EDGE_N nodes of a table may differ by up to EDGE_TOL (0.05 of an 8-bit level), but only nodes
  that lie on that edge in both tables. Seen: 20 of 35,937 nodes, 0.03 of a level, one Display P3 table. Written tables: as 1.0's.
Order of the axes: [blue][green][red], as every table here.
"""
import os, sys
import numpy as np
SRC = os.path.dirname(os.path.abspath(__file__)); TABLES = os.path.join(os.path.dirname(SRC), "tables"); sys.path.insert(0, SRC)
import lut_spaces as LS, kodak_model as KM, dye_bleach_print as KP
G = KP.G; TOL = 1e-6; EDGE_N, EDGE_TOL = 36, 2e-4
TO_S = {"sRGB": np.eye(3), "Display P3": LS.P3_TO_S, "ProPhoto": LS.PP_TO_S}
PRINTS = (("1974-2010_KC_Slide_K64_Dye_Bleach_Print", "ProPhoto", "_PP", lambda: KP.FilmPrint("64")),
          ("1974-2010_KC_Slide_K25_Dye_Bleach_Print", "ProPhoto", "_PP", lambda: KP.FilmPrint("25")),
          ("1967-1973_KC_Slide_Dye_Bleach_Print", "Display P3", "_P3", KP.EarlyPrint))


def table(model, space):
    x = LS.grid(33); d = x if space == "ProPhoto" else G.srgb_encode(np.clip(LS.s_dec(x) @ TO_S[space].T @ KP.PP_FROM_S, 0, 1))
    pp = np.concatenate([model.render(d[i:i + 4000]) for i in range(0, len(d), 4000)])
    if space == "ProPhoto": out = G.srgb_encode(np.clip(pp, 0, 1))
    else: out, _ = KM.to_gamut(LS.lin_ok(np.maximum(pp, 0) @ KP.S_FROM_PP), space)
    out[0], out[-1] = 0.0, 1.0
    return out.reshape(33, 33, 33, 3).astype(np.float32)


def compare(old, new):
    """(passes, largest difference, nodes over TOL)."""
    d = np.abs(old - new).max(-1); far = d > TOL; edge = lambda t: ((t <= 1e-5) | (t >= 1 - 1e-5)).any(-1)
    return bool(np.isfinite(d).all() and (not far.any() or (far.sum() <= EDGE_N and d.max() <= EDGE_TOL and edge(old)[far].all() and edge(new)[far].all()))), float(d.max()), int(far.sum())


def main(check=False):
    good = True
    for stem, space, suffix, make in PRINTS:
        m = make()
        for sp, sx in ((space, suffix), ("sRGB", "")):
            T = table(m, sp); p = os.path.join(TABLES, stem + sx + ".npy")
            if check: ok, d, n = compare(np.load(p), T); good &= ok; print(f"{stem} {sp}: max difference from committed table {d:.2e}" + (f", {n} nodes at the color space's edge" if n and ok else ""))
            else: np.save(p, T); print("written", os.path.basename(p))
    if check: print("dye-bleach print tables reproduce:", "OK" if good else "FAILED"); return good
    return True


if __name__ == "__main__":
    sys.exit(0 if main("--check" in sys.argv) else 1)
