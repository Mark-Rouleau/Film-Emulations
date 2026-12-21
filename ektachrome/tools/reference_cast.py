#!/usr/bin/env python3
"""reference_cast.py 0.1 (2026-12-20) - the gray cast that Kodak's published curves give films known not to be cool, through
this project's slide chain; written to data/reference_gray_cast.csv and divided out of E64's own cast (src/ekta_model.py 0.3).

  python3 -I tools/reference_cast.py [--check]      (--check: recompute and compare with the committed file, within 1e-6)

Why (Mark, 2026-12-20, on test 0.2: "even properly white balancing the final image is very cool - far beyond what other
emulations predict and stronger than the flickr images"): the raw 18 % gray of every film read through the same chain comes
out cool, relative to its clear film (Oklab x100, chroma / hue at 0 EV): EKTACHROME 64 (E-77) 3.45 / 220, E100 (E-4000; Kodak:
"neutral color balance") 1.98 / 261, Kodachrome 25 (E-55) 1.20 / 195, Kodachrome 64 (E-55) 1.57 / 224. The part shared by
films Kodak rated neutral, or that nobody remembers as blue, is taken as a property of Kodak's curves or of the chain, not of
E64. Reference = the mean of those three films' casts (Mark: "the first option" - mean, not E100 alone).
Each film's cast per display gray level v is computed as in ekta_model.EktaSlide._cast before the white fade: the raw slide
color (linear ProPhoto) Bradford-adapted from the film's clear film to D50, scaled to luminance 1. The three are averaged per
channel and scaled to luminance 1 again.
"""
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(ROOT, "src"), os.path.join(ROOT, "..", "kodachrome", "src"), os.path.join(ROOT, "..", "gold200")]
import ekta_model as EM, kodak_model as KM, model as G

OUT = os.path.join(ROOT, "data", "reference_gray_cast.csv")
V = np.linspace(0, 1, 257)
FILMS = (("E100 (Kodak E-4000)", lambda: EM.EktaSlide("e100").raw),
         ("Kodachrome 25 (Kodak E-55)", lambda: KM.KCSlide("25").raw),
         ("Kodachrome 64 (Kodak E-55)", lambda: KM.KCSlide("64").raw))


def film_cast(raw, v=V):
    """Per gray level, the film's own neutral color (linear ProPhoto, luminance 1), adapted from its clear film to D50."""
    W = raw(np.full((1, 3), 1e3))[0] @ G.PROPHOTO_TO_XYZ.T
    D50 = np.array([0.9642, 1.0, 0.8251])
    B = np.array([[0.8951, 0.2664, -0.1614], [-0.7502, 1.7135, 0.0367], [0.0389, -0.0685, 1.0296]])
    M = np.linalg.inv(B) @ np.diag((B @ D50) / (B @ (W / W[1]))) @ B
    r = raw(G.display_to_scene(np.repeat(G.srgb_decode(v)[:, None], 3, 1)))
    pp = (r @ G.PROPHOTO_TO_XYZ.T) @ M.T @ np.linalg.inv(G.PROPHOTO_TO_XYZ).T
    return pp / np.maximum(pp @ EM.YW, 1e-12)[:, None]


def reference():
    c = np.mean([film_cast(make()) for _, make in FILMS], axis=0)
    return c / (c @ EM.YW)[:, None]


def write():
    c = reference()
    with open(OUT, "w", newline="\n") as fh:
        fh.write("# Reference gray cast (tools/reference_cast.py 0.1): mean of E100 (Kodak E-4000), Kodachrome 25 and Kodachrome 64 "
                 "(Kodak E-55) raw neutral colors through this project's slide chain, relative to each film's clear film, adapted to D50; "
                 "linear ProPhoto, luminance 1. Divided out of EKTACHROME 64's own cast (src/ekta_model.py 0.3).\n")
        fh.write("display_v,r,g,b\n")
        for v, (r, g, b) in zip(V, c):
            fh.write(f"{v:.6f},{r:.6f},{g:.6f},{b:.6f}\n")
    return c


if __name__ == "__main__":
    if "--check" in sys.argv:
        f = np.loadtxt(OUT, delimiter=",", comments="#", skiprows=2)
        d = float(np.abs(f[:, 1:] - reference()).max())
        print(f"reference gray cast reproduces data/reference_gray_cast.csv: {'OK' if d <= 2e-6 else 'FAILED'} (max difference {d:.1e})")
        sys.exit(0 if d <= 2e-6 else 1)
    write(); print("wrote", OUT)
