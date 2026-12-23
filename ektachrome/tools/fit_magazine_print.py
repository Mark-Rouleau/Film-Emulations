#!/usr/bin/env python3
"""fit_magazine_print.py 0.1 (2026-12-21) - the fit behind E64 Magazine Print: an E64 slide reproduced in a magazine,
offset on coated paper, from the published characterization of that printing condition.

  python3 -I tools/fit_magazine_print.py FOGRA39L.txt [--check]

Data: FOGRA39L (Fogra, December 2006; ISO 12647-2:2004/Amd 1, offset on coated art paper, 1617 patches, CMYK -> XYZ / Lab,
D50 2 deg, 45/0). Free from Fogra and the ICC characterization data registry (registry.color.org/cmyk-registry/fogra39); not
in the repository (redistribution not stated) - only the numbers below are. Checked 2026-12-21 against Fogra's colorimetric
tone value increase table (Mark): magenta 13.7, yellow 14.4, black 17.2 % at 50 % reproduced exactly.
Method (Mark, 2026-12-21, asked for a magazine-print preset - named generically, per the names decision):
  - the reader adapts to the paper: page colors relative to paper white (Bradford from paper white to D50, Y / Y paper);
  - tone: black point compensation, as color-managed separations do (linear in XYZ): black goes to the darkest the page
    can print (C100 M100 Y100 K100: Y 0.0111 of paper white, density 1.96 - the slide's is 2.98), paper white stays white;
    it is exact as a curve on each RGB channel, so it is the preset's point curve (Lightroom's curve values taken on the sRGB
    curve, as Kodachrome's print presets);
  - gamut: E64 Slide's output for natural colors (gold200 natural spectra through Lightroom's default tone, scene
    luminance 0.05-0.6) put on the page, then each color pulled at constant Oklab lightness and hue inside the page's gamut
    (Delaunay hull of the 1617 patches in Oklab); red and orange lose color (78 / 70 % of natural reds / oranges outside),
    other hues keep their medians. The preset's red / orange saturation factors are the ones that minimize the 90th
    percentile Oklab error to that page rendering; written as Lightroom HSL Saturation = round(100 x (factor - 1)) - an
    assumption (that HSL Saturation scales chroma about linearly) to check on exports.
Ektachrome 1.1 (2026-12-23): fitted on, and checked against, the 1.0 slide. On the 1.1 slide the same fit moves to about -9 / -12 (measured
with a color profile made from the same FOGRA39L data), below anything visible, so the preset keeps -8 / -11.
"""
import os, sys
import numpy as np
from scipy.spatial import Delaunay

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(ROOT, "src"), os.path.join(ROOT, "..", "gold200")]
import ekta_model as EM, model as G

SHIPPED = dict(black_Y=0.0111, red=-8, orange=-11)        # presets.py MP_* (check.py compares)
BR = np.array([[0.8951, 0.2664, -0.1614], [-0.7502, 1.7135, 0.0367], [0.0389, -0.0685, 1.0296]])
D50 = np.array([0.9642, 1.0, 0.8249]); D65 = np.array([0.95047, 1.0, 1.08883])
OK1 = np.array([[0.8189330101, 0.3618667424, -0.1288597137], [0.0329845436, 0.9293118715, 0.0361456387], [0.0482003018, 0.2643662691, 0.6338517070]])
OK2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]])
HUES = {"red": 25.0, "orange": 55.0}


def brad(src, dst):
    return np.linalg.inv(BR) @ np.diag((BR @ dst) / (BR @ src)) @ BR


def okx(X65):
    return np.cbrt(np.maximum(X65, 0) @ OK1.T) @ OK2.T


def load(path):
    L = open(path, encoding="utf-8", errors="replace").read().splitlines()
    D = np.array([[float(x) for x in l.split()] for l in L[L.index("BEGIN_DATA") + 1:L.index("END_DATA")]])
    assert len(D) == 1617, "expected FOGRA39L (1617 patches)"
    return D[:, 1:5], D[:, 5:8]


def fit(path):
    cmyk, XYZ = load(path)
    find = lambda c: np.flatnonzero((cmyk == c).all(1))[0]
    pw = XYZ[find([0, 0, 0, 0])]
    Xrel = (XYZ / pw[1]) @ brad(pw / pw[1], D50).T
    hull = Delaunay(okx(Xrel @ brad(D50, D65).T))
    yb = float(Xrel[find([100, 100, 100, 100]), 1])
    m = EM.EktaSlide("ektachrome64_1977", keep_cast="relative", cast_scale=EM.CC05_SCALE, blues=True)
    vv = np.linspace(0, 1, 4097); sv = G.display_to_scene(np.repeat(G.srgb_decode(vv)[:, None], 3, 1))[:, 0]
    f1 = lambda s: np.interp(s, sv, G.srgb_decode(vv))
    sc = G.spectra_to_prophoto(G.natural_spectra(1)); sc = sc * (np.random.default_rng(2).uniform(0.05, 0.6, len(sc)) / (sc @ EM.YW))[:, None]
    hi, lo = sc.max(1), sc.min(1)
    disp = G.srgb_encode(np.stack([f1(lo) + (f1(hi) - f1(lo)) * np.where(hi > lo, (sc[:, c] - lo) / np.maximum(hi - lo, 1e-12), 0) for c in range(3)], 1))
    X = np.maximum(m.render(disp), 0) @ G.PROPHOTO_TO_XYZ.T
    page = okx((yb * D50[None, :] + (1 - yb) * X) @ brad(D50, D65).T)
    out = hull.find_simplex(page) < 0; s = np.ones(len(page)); lo_, hi_ = np.zeros(out.sum()), np.ones(out.sum())
    for _ in range(25):
        mid = (lo_ + hi_) / 2; t = page[out].copy(); t[:, 1:] *= mid[:, None]; ok = hull.find_simplex(t) >= 0
        lo_, hi_ = np.where(ok, mid, lo_), np.where(ok, hi_, mid)
    s[out] = lo_; target = page.copy(); target[:, 1:] *= s[:, None]
    h = np.degrees(np.arctan2(page[:, 2], page[:, 1])) % 360
    w = lambda c: np.clip(1 - np.abs(((h - c) + 180) % 360 - 180) / 30, 0, 1)
    def err(r, o):
        a = page.copy(); a[:, 1:] *= (1 - (1 - r) * w(HUES["red"]) - (1 - o) * w(HUES["orange"]))[:, None]
        return np.percentile(np.linalg.norm((a - target) * 100, axis=1), 90)
    grid = np.arange(0.80, 1.001, 0.01)
    r, o = min(((r, o) for r in grid for o in grid), key=lambda t: err(*t))
    return dict(black_Y=round(yb, 4), red=int(round(100 * (r - 1))), orange=int(round(100 * (o - 1))),
                p90_curve_only=float(err(1, 1)), p90=float(err(r, o)))


if __name__ == "__main__":
    if len(sys.argv) < 2 or not os.path.isfile(sys.argv[1]):
        print("usage: fit_magazine_print.py FOGRA39L.txt [--check]"); sys.exit(2)
    f = fit(sys.argv[1])
    print(f"black point Y {f['black_Y']}; red {f['red']:+d}, orange {f['orange']:+d}; p90 Oklab x100 to the page: curve only "
          f"{f['p90_curve_only']:.2f}, with HSL {f['p90']:.2f}")
    if "--check" in sys.argv:
        ok = all(f[k] == v for k, v in SHIPPED.items())
        print("magazine print fit reproduces the shipped settings:", "OK" if ok else f"FAILED (shipped {SHIPPED})"); sys.exit(0 if ok else 1)
