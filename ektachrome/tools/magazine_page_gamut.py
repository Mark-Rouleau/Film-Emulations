#!/usr/bin/env python3
"""magazine_page_gamut.py 1.0 (2026-12-23, Ektachrome 1.1) - what a magazine page can print, for src/magazine_page.py.

  python3 -I tools/magazine_page_gamut.py FOGRA39L.txt [--check]

Data: FOGRA39L (Fogra, December 2006; ISO 12647-2:2004/Amd 1, offset on coated paper, 1617 patches, CMYK -> XYZ, D50 2 deg). Free from
the ICC characterization data registry (registry.color.org/cmyk-registry/fogra39); not in the repository (redistribution not stated).
Only numbers computed from it are: data/magazine_page_gamut.csv, the largest Oklab chroma (x100) the page prints at each lightness and
hue, seen by a reader adapted to the paper (Bradford from paper white to D50, Y / Y paper), and the darkest the page prints
(C100 M100 Y100 K100: Y 0.0111 of paper white, density 1.96). The gamut is the convex hull of the patches in Oklab, as in
fit_magazine_print.py 0.1 (old/tools/), plus its own black and white points on the neutral axis.
--check recomputes the table and compares it with the file.
"""
import os, sys
import numpy as np
from scipy.spatial import Delaunay

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); OUT = os.path.join(ROOT, "data", "magazine_page_gamut.csv")
sys.path[:0] = [os.path.join(ROOT, "src"), os.path.join(ROOT, "..", "gold200")]
import magazine_page as MP
LS, HS = np.arange(22.0, 100.5, 1.0), np.arange(0.0, 360.0, 5.0)


def load(path):
    L = open(path, encoding="utf-8", errors="replace").read().splitlines()
    D = np.array([[float(x) for x in l.split()] for l in L[L.index("BEGIN_DATA") + 1:L.index("END_DATA")]])
    assert len(D) == 1617, "expected FOGRA39L (1617 patches)"
    return D[:, 1:5], D[:, 5:8]


def compute(path):
    cmyk, XYZ = load(path); find = lambda c: np.flatnonzero((cmyk == c).all(1))[0]
    pw = XYZ[find([0, 0, 0, 0])]; X = (XYZ / pw[1]) @ MP.brad(pw / pw[1], MP.D50).T; yb = round(float(X[find([100] * 4), 1]), 4)
    hull = Delaunay(np.vstack([MP.xyz_to_oklab(X), MP.xyz_to_oklab(np.array([[yb] * 3, [1.0] * 3]) * MP.D50)]))
    L, H = np.meshgrid(LS, np.radians(HS), indexing="ij"); lo, hi = np.zeros(L.size), np.full(L.size, 0.4)
    for _ in range(40):
        mid = (lo + hi) / 2; p = np.stack([L.ravel() / 100, mid * np.cos(H.ravel()), mid * np.sin(H.ravel())], 1)
        k = hull.find_simplex(p, tol=1e-9) >= 0; lo, hi = np.where(k, mid, lo), np.where(k, hi, mid)
    return yb, np.round(100 * lo.reshape(L.shape), 3)


if __name__ == "__main__":
    if len(sys.argv) < 2 or not os.path.isfile(sys.argv[1]):
        print("usage: magazine_page_gamut.py FOGRA39L.txt [--check]"); sys.exit(2)
    yb, C = compute(sys.argv[1])
    if "--check" in sys.argv:
        y0, L0, H0, C0 = MP.load_gamut(); d = float(np.abs(C - C0).max()) if C.shape == C0.shape else 9e9
        good = y0 == yb and d < 0.0015
        print(f"magazine page gamut reproduces from FOGRA39L: {'OK' if good else 'FAILED'} (black Y {yb}, largest chroma difference {d:.4f})"); sys.exit(0 if good else 1)
    with open(OUT, "w", newline="\n") as f:
        f.write("# The largest Oklab chroma (x100) an offset page on coated paper prints, by Oklab lightness (rows) and hue in degrees (columns).\n"
                "# Computed by tools/magazine_page_gamut.py 1.0 from FOGRA39L (Fogra, December 2006, ISO 12647-2:2004/Amd 1), relative to paper white.\n"
                "# Fogra's data file is not included.\n"
                f"# darkest page Y relative to paper white: {yb}\n")
        f.write("L," + ",".join(f"{h:g}" for h in HS) + "\n")
        for l, r in zip(LS, C): f.write(f"{l:g}," + ",".join(f"{v:.3f}" for v in r) + "\n")
    print("wrote", OUT, C.shape, "black Y", yb)
