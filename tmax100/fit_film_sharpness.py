#!/usr/bin/env python3
"""fit_film_sharpness.py 1.0 (2026-12-16) - the fit behind TMax100 Film Sharpness (cameras with an anti-aliasing filter)
and TMax100 Film Sharpness No-AA. Development tool; test_grain.py does not need it, test_repo.py runs it with --check.

Rebuilt from the record of the 1.1 / 1.2 fits (the original fit_tmax_sharp.py 0.2 / fit_single.py 0.1 were in a session
workspace only); the same method as gold200/tools/fit_film_sharpness.py and kodachrome/tools/fit_film_sharpness.py.
  Film:   Kodak F-4016 MTF (data/tmax100_mtf.csv, traced from the PDF's vector path).
  Target: film MTF / modeled sensor, the negative's long side (35 mm: 36 mm; 120: 56 mm) across the file width; sensor =
          pixel aperture sinc x demosaic Gaussian (sigma 0.35 px), x |cos(pi f)| with an AA filter; periods 3.3-200 px
          inside the chart's range.
  Lightroom: measured on this film's own exports (grain/acutance_measured.npy): Texture +50 and Sharpening 50 / 1.0 / 25;
          Sharpening S = S / 50 of Sharpening 50's boost; Texture linear in amount and multiplied with the sharpening.
  Error:  rms of the log ratio Lightroom / target, as a factor (1.000 = exact).
Shipped and checked (--check), values read from presets/:
  TMax100 Film Sharpness (AA): Sharpening 40 / 1.0 / 25 + Texture +15 - within 2 % of the best setting (Sharpening 0-60,
          Texture 0-40) at 12 / 14.6 / 24 / 42 MP with an AA filter, and better than Lightroom's default (S40, T0)
          everywhere (1.1: best or within 1 %: 24 MP x1.079 best, 14.6 MP x1.102 vs 1.101, 42 MP x1.056 vs 1.050).
  TMax100 Film Sharpness No-AA: Sharpening 12 / 1.0 / 25 + the same Texture +15 - with Texture held at the AA preset's
          value (Mark: one Texture for both), the best Sharpening by worst case over the four sizes without an AA filter,
          within 3 (1.1: S 12 gives x1.047 / 1.041 / 1.017 / 1.036); and better than the AA preset on those cameras.
  120 (1.2): both presets also fit a 6x6 negative: AA x1.078-1.115, No-AA x1.029-1.055 (recorded; not a pass / fail).
"""
import json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
WIDTH = {12: 4240, 14.6: 4672, 24: 6000, 42: 7952}; SIZES = (12, 14.6, 24, 42); FRAME = {"35mm": 36.0, "120": 56.0}
film = np.loadtxt(os.path.join(HERE, "data", "tmax100_mtf.csv"), delimiter=",", comments="#"); FC, FM = film[:, 0], film[:, 1] / 100
A = np.load(os.path.join(HERE, "grain", "acutance_measured.npy"), allow_pickle=True).item()
PM = 1 / np.array(json.load(open(os.path.join(HERE, "grain", "acutance_target.json")))["cycles_per_px"])
O = np.asarray(A["orig"]); TEX50 = np.asarray(A["acutance_target-2.tif"]) / O; SH50 = np.asarray(A["acutance_target-3.tif"]) / O

def li(P, Pk, vk):
    o = np.argsort(Pk); return np.interp(np.log(P), np.log(Pk[o]), vk[o])
def lightroom(P, S, T): return (1 + (li(P, PM, SH50) - 1) * S / 50) * (1 + T / 50 * (li(P, PM, TEX50) - 1))
def sensor(P, aa):
    f = 1 / P; s = np.sinc(f) * np.exp(-2 * np.pi ** 2 * 0.35 ** 2 * f ** 2)
    return s * np.abs(np.cos(np.pi * f)) if aa else s
def target(mp, aa, fmt="35mm"):
    P = np.exp(np.linspace(np.log(3.3), np.log(200), 60)); f = WIDTH[mp] / FRAME[fmt] / P; ok = (f >= FC.min()) & (f <= FC.max())
    P, f = P[ok], f[ok]; return P, np.exp(np.interp(np.log(f), np.log(FC), np.log(FM))) / sensor(P, aa)
def err(mp, aa, S, T, fmt="35mm"):
    P, tg = target(mp, aa, fmt); return float(np.exp(np.sqrt(np.mean(np.log(lightroom(P, S, T) / tg) ** 2))))

def shipped(name):
    x = open(os.path.join(HERE, "presets", name), encoding="utf-8").read()
    return int(re.search(r'crs:Sharpness="([-+0-9]+)"', x).group(1)), int(re.search(r'crs:Texture="([-+0-9]+)"', x).group(1))
AA, NOAA = shipped("TMax100_Film_Sharpness.xmp"), shipped("TMax100_Film_Sharpness_No-AA.xmp")

if __name__ == "__main__":
    bad = []
    grid = [(S, T) for S in range(0, 61, 2) for T in range(0, 41)]
    for mp in SIZES:
        e = err(mp, True, *AA); best = min(grid, key=lambda st: err(mp, True, *st)); eb = err(mp, True, *best); ed = err(mp, True, 40, 0)
        print(f"AA {mp:>4} MP: shipped S{AA[0]} T{AA[1]:+d} x{e:.3f}; best S{best[0]} T{best[1]:+d} x{eb:.3f}; Lightroom default x{ed:.3f}")
        if e > eb * 1.02: bad.append(f"AA {mp} MP: shipped x{e:.3f} more than 2 % from best x{eb:.3f}")
        if e >= ed: bad.append(f"AA {mp} MP: not better than Lightroom's default")
    bestS = min(range(0, 41), key=lambda S: max(err(mp, False, S, NOAA[1]) for mp in SIZES))
    eno = [err(mp, False, *NOAA) for mp in SIZES]; eaa = [err(mp, False, *AA) for mp in SIZES]
    print(f"No-AA, Texture {NOAA[1]:+d}: best Sharpening by worst case S{bestS}; shipped S{NOAA[0]}: " + " / ".join(f"x{v:.3f}" for v in eno)
          + "; the AA preset on these cameras: " + " / ".join(f"x{v:.3f}" for v in eaa))
    if abs(bestS - NOAA[0]) > 3: bad.append(f"No-AA: best Sharpening {bestS}, shipped {NOAA[0]}")
    if NOAA[1] != AA[1]: bad.append("the two presets no longer share one Texture")
    if not all(a < b for a, b in zip(eno, eaa)): bad.append("No-AA preset not better than the AA preset without an AA filter")
    for nm, st, aa in (("AA", AA, True), ("No-AA", NOAA, False)):
        v = [err(mp, aa, *st, "120") for mp in SIZES]; print(f"120, {nm}: x{min(v):.3f}-{max(v):.3f}")
    if "--check" in sys.argv:
        print("film sharpness fit reproduces the shipped settings:", "OK" if not bad else f"FAILED {bad}"); sys.exit(1 if bad else 0)
