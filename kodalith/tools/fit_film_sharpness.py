#!/usr/bin/env python3
"""fit_film_sharpness.py 1.0 [--check] - Kodalith Film Sharpness from data/kodalith_mtf.csv, by the method of T-MAX 1.1 and Gold 200 1.1:
target = the film's MTF / a modeled sensor (pixel aperture x demosaic blur, with or without an anti-aliasing filter), against
Lightroom's measured responses to Sharpening 50 / 1.0 / 25 and Texture +50 (tmax100/grain/acutance_measured.npy). Periods of 3.3-40 px,
files of 12, 14.6, 24 and 42 MP. Score: the worst file's rms log error, as a factor. Texture is held at 0 or above: Lightroom's response
to negative Texture has not been measured."""
import csv, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.dirname(HERE)
with open(os.path.join(FILM, "data", "kodalith_mtf.csv"), encoding="utf-8") as f: R = list(csv.DictReader(l for l in f if not l.startswith("#")))
F = np.array([float(a["cycles_per_mm"]) for a in R]).reshape(8, -1); M = np.array([float(a["mtf"]) for a in R]).reshape(8, -1)
f0, m0 = np.r_[0, F.mean(0)], np.r_[1, M.mean(0)]
a = np.load(os.path.join(FILM, "..", "tmax100", "grain", "acutance_measured.npy"), allow_pickle=True).item()
C = np.array([30, 60, 120, 180, 270, 360, 480, 600, 750, 900, 1200, 1500, 1800, 2100, 2400, 2700]) / 6000
rT, rS = a["acutance_target-2.tif"] / .08 - 1, a["acutance_target-3.tif"] / .08 - 1
q = np.geomspace(1 / 40, 1 / 3.3, 60)
lr = lambda S, T: (1 + np.interp(q, C, rS) * S / 50) * (1 + np.interp(q, C, rT) * T / 50)
sensor = lambda aa: np.sinc(q) * np.exp(-2 * (np.pi * .35 * q) ** 2) * (np.cos(np.pi * q) if aa else 1)
def score(mm, aa, S, T): return max(np.exp(np.sqrt(np.mean(np.log(lr(S, T) / (np.interp(q * w / mm, f0, m0, right=.13) / sensor(aa))) ** 2))) for w in (4240, 4672, 6000, 7952))
def best(mm, aa): return min((score(mm, aa, S, T), S, T) for S in range(0, 81, 2) for T in range(0, 41))
SHIPPED = {"35mm": (0, 0), "4x5": (10, 40)}      # Sharpening Amount (no AA filter, AA filter); check.py compares presets.py with this
def results(): return {(n, aa): (best(mm, aa), score(mm, aa, ship, 0), score(mm, aa, 40, 0)) for n, mm, ships in (("35mm", 36, SHIPPED["35mm"]), ("4x5", 120, SHIPPED["4x5"])) for aa, ship in enumerate(ships)}
if __name__ == "__main__":
    r = results(); good = True
    for (n, aa), (b, s, d) in r.items():
        good &= s <= b[0] * 1.02 and s <= d + 1e-9
        print(f"{n} {'AA' if aa else 'No-AA'}: best Sharpening {b[1]} Texture {b[2]:+d} x{b[0]:.3f}; shipped x{s:.3f}; Lightroom default x{d:.3f}")
    print("film sharpness presets reproduce: within 2 % of the best, no worse than Lightroom's default" if good else "film sharpness presets DO NOT reproduce")
    sys.exit(0 if good or "--check" not in sys.argv else 1)
