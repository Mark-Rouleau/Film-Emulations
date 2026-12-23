"""magazine_page.py 1.0 (2026-12-23, Ektachrome 1.1) - E64 Slide reproduced in a magazine: offset on coated paper (FOGRA39, ISO 12647-2).

  1. the slide (ekta_model.EktaSlide), its own slight cool cast included: a page reproduces the slide as it looks;
  2. tone: black point compensation, as color-managed separations do (linear in XYZ): the slide's black goes to the darkest the page
     prints (Y 0.0111 of paper white, density 1.96; the slide's is 2.98), clear slide to paper white;
  3. color: what the inks cannot reach (data/magazine_page_gamut.csv, tools/magazine_page_gamut.py) loses chroma at constant Oklab
     lightness and hue. Colors the page can print are not touched.
The reader is adapted to the paper, so paper white is white. Not one magazine or year: the separation craft of the period varied and is
not in the data.
In 1.0 this look was a preset (a tone curve and red / orange saturation). Lightroom applies those BEFORE the profile, and they had been
fitted as if after it: blacks came out at about 3 % instead of the page's 11 %. A profile is applied exactly as computed.
"""
import os
import numpy as np
import ekta_model as EM
G = EM.G
HERE = os.path.dirname(os.path.abspath(__file__))
BR = np.array([[0.8951, 0.2664, -0.1614], [-0.7502, 1.7135, 0.0367], [0.0389, -0.0685, 1.0296]])
D50 = np.array([0.9642, 1.0, 0.8249]); D65 = np.array([0.95047, 1.0, 1.08883])
OK1 = np.array([[0.8189330101, 0.3618667424, -0.1288597137], [0.0329845436, 0.9293118715, 0.0361456387], [0.0482003018, 0.2643662691, 0.6338517070]])
OK2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]])


def brad(src, dst): return np.linalg.inv(BR) @ np.diag((BR @ dst) / (BR @ src)) @ BR


M65 = brad(D50, D65).T


def xyz_to_oklab(X): return np.cbrt(np.maximum(X @ M65, 0) @ OK1.T) @ OK2.T           # XYZ relative to D50 white
def oklab_to_xyz(o): return ((o @ np.linalg.inv(OK2).T) ** 3) @ np.linalg.inv(OK1).T @ np.linalg.inv(M65)


def load_gamut():
    t = open(os.path.join(HERE, "..", "data", "magazine_page_gamut.csv"), encoding="utf-8").read().splitlines()
    yb = float([l for l in t if l.startswith("# darkest")][0].split(":")[1]); a = [l.split(",") for l in t if l and l[0] != "#"]
    return yb, np.array([float(r[0]) for r in a[1:]]), np.array([float(h) for h in a[0][1:]]), np.array([[float(v) for v in r[1:]] for r in a[1:]])


class MagazinePage:
    def __init__(self, slide):
        self.slide = slide; self.black, self.L, self.H, C = load_gamut(); self.C = np.c_[C, C[:, :1]]
        self.white = np.ones(3); self.white = self.render(np.ones((1, 3)))[0]      # rounding of the matrices only (0.1 %)

    def limit(self, o):
        """Largest chroma (Oklab, 0-1 scale) the page prints at each color's lightness and hue."""
        l = np.clip((100 * o[:, 0] - self.L[0]) / (self.L[1] - self.L[0]), 0, len(self.L) - 1 - 1e-9); h = (np.degrees(np.arctan2(o[:, 2], o[:, 1])) % 360) / self.H[1]
        i, j = l.astype(int), np.minimum(h.astype(int), len(self.H) - 1); u, v = l - i, h - j; C = self.C
        return ((1 - u) * ((1 - v) * C[i, j] + v * C[i, j + 1]) + u * ((1 - v) * C[i + 1, j] + v * C[i + 1, j + 1])) / 100

    def render(self, display_pp):
        X = np.clip(self.slide.render(display_pp), 0, 1) @ G.PROPHOTO_TO_XYZ.T
        o = xyz_to_oklab(self.black * D50 + (1 - self.black) * X); c = np.hypot(o[:, 1], o[:, 2])
        o[:, 1:] *= np.minimum(1, self.limit(o) / np.maximum(c, 1e-12))[:, None]
        return np.maximum(oklab_to_xyz(o) @ G.XYZ_TO_PROPHOTO.T, 0) / self.white
