#!/usr/bin/env python3
"""fit_red_map.py 1.0 (2026-12-23, Gold 200 1.4) - the camera -> film step with reds fitted to measured paint chips.

  python tools/fit_red_map.py MUNSELL_GLOSSY.json [MUNSELL_MATT.json]     writes data/film_exposure_map_reds.csv

Why: model.local_film_map (1.5-1.9) learned reds only from idealized spectra (a long-pass edge, model.natural_spectra), and
tools/compare_film_maps.py tested reds on the same kind of spectra. Real red pigments reflect more light in the blue and green,
so the map gave them 0.2-0.5 stop too much exposure on the film's red-sensitive layer: dark reds printed too strong and too orange.
Fit: the same local linear fit as model.local_film_map on the same spectra, with the idealized reds' weight 7 -> 2 and 649 warm
Munsell chips (glossy; Oklab hue below 100 or above 340) added at weight 20. Used only for reds: a smooth window by Oklab hue,
full from hue 345 to 25, gone at 305 and 50, so that every other color keeps the old map.
How the window's end was picked: of 25-50, 35-60, 45-75, 55-95 and 70-115 it is the one that makes oranges (hue 45-75) no worse
on sets not used in the fit. Median print error (Oklab x100), reds / oranges / all: Academy RAW-to-ACES 190 2.46 / 1.41 / 1.36 ->
1.72 / 1.43 / 1.34; Munsell matt chips 2.71 / 1.58 / 0.93 -> 1.64 / 1.58 / 0.84; leaves and skies unchanged.
Data: reflectances of Munsell chips as published in github.com/OwlMightyCh/film-scan-calibration (data CC BY 4.0;
data/standards/reflectance/munsell_glossy_all.json, munsell_matt.json). Not copied into this repository; the map is.
Needs numpy, scipy and gold200/model.py.
"""
import json, os, sys
import numpy as np
from scipy.spatial import ConvexHull
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import model as MD

N, R = MD.LOCAL_GRID, MD.LOCAL_RADIUS
AX = np.linspace(-0.1, 1.0, N)
WINDOW = (305, 345, 25, 50)                                                # Oklab hue: zero, full, full, zero
_BR = np.array([[1.0478112, .0228866, -.0501270], [.0295424, .9904844, -.0170491], [-.0092345, .0150436, .7521316]])
_M1 = np.array([[0.8189330101, 0.3618667424, -0.1288597137], [0.0329845436, 0.9293118715, 0.0361456387], [0.0482003018, 0.2643662691, 0.6338517070]])
_M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]])
_PP = np.array([[0.7976749, 0.1351917, 0.0313534], [0.2880402, 0.7118741, 0.0000857], [0, 0, 0.8252100]])


def oklab(lin_prophoto): return np.cbrt(np.maximum(lin_prophoto @ (_M1 @ np.linalg.inv(_BR) @ _PP).T, 0)) @ _M2.T * 100
def hue(q): return np.degrees(np.arctan2(q[..., 2], q[..., 1])) % 360


def munsell(path):
    d = json.load(open(path, encoding="utf-8"))
    a = np.array([np.interp(MD.WL, v["wl_start"] + v["wl_step"] * np.arange(len(v["values"])), np.array(v["values"], float)) for v in d.values()])
    return np.clip(a / 100 if a.max() > 2 else a, .001, 1.2)


def fit(families, film_sens):
    """[(spectra, weight), ...] -> grid values and neutral correction; the fit of model.local_film_map."""
    sp = np.vstack([f for f, _ in families]); w = np.concatenate([np.full(len(f), x, float) for f, x in families])
    rgb = MD.spectra_to_prophoto(sp); s = rgb.sum(1, keepdims=True); c = (rgb / s)[:, :2]
    y = (sp * MD.ILLUM) @ film_sens.T / (MD.ILLUM @ film_sens.T) / s
    e, h = (np.exp(-.5 * (AX[:, None] - c[None, :, i]) ** 2 / R ** 2) for i in (0, 1))
    F = np.c_[np.ones(len(c)), c, c[:, 0] ** 2, c[:, 0] * c[:, 1], c[:, 1] ** 2, y, y * c[:, :1], y * c[:, 1:]] * w[:, None]
    S = np.stack([(e * F[:, q]) @ h.T for q in range(15)], -1).reshape(-1, 15)
    px, py = np.stack(np.meshgrid(AX, AX, indexing="ij"), -1).reshape(-1, 2).T
    s0, sx, sy, sxx, sxy, syy = S[:, :6].T; X, Y = sx - px * s0, sy - py * s0
    XX = sxx - 2 * px * sx + px ** 2 * s0; XY = sxy - px * sy - py * sx + px * py * s0; YY = syy - 2 * py * sy + py ** 2 * s0
    A = np.stack([s0, X, Y, X, XX, XY, Y, XY, YY], -1).reshape(-1, 3, 3); y0 = S[:, 6:9]
    B = np.stack([y0, S[:, 9:12] - px[:, None] * y0, S[:, 12:15] - py[:, None] * y0], 1)
    T = np.linalg.solve(A + 1e-12 * np.eye(3), B)[:, 0].reshape(N, N, 3)
    return T * ((1 / 3) / MD.bilinear(AX, T, np.full((1, 2), 1 / 3))[0])


def red_window():
    G = np.stack(np.meshgrid(AX, AX, indexing="ij"), -1).reshape(-1, 2)
    h = (hue(oklab(np.maximum(np.c_[G, 1 - G.sum(1)], 0))) + 180) % 360 - 180          # -180..180
    z0, f0, f1, z1 = WINDOW[0] - 360, WINDOW[1] - 360, WINDOW[2], WINDOW[3]
    t = np.minimum(np.clip((h - z0) / (f0 - z0), 0, 1), np.clip((z1 - h) / (z1 - f1), 0, 1))
    return (t * t * (3 - 2 * t)).reshape(N, N, 1)


def red_map(glossy, film_sens):
    tr, sa, na = MD.training_spectra(), MD.saturated_spectra(), MD.natural_spectra()
    h = hue(oklab(np.clip(MD.spectra_to_prophoto(glossy) * .9, 0, 1))); warm = glossy[(h > 340) | (h < 100)]
    old = fit([(tr, 1), (sa, MD.SATURATED_WEIGHT), (na, MD.LOCAL_NATURAL_WEIGHT)], film_sens)
    new = fit([(tr, 1), (sa, MD.SATURATED_WEIGHT), (na[:800], MD.LOCAL_NATURAL_WEIGHT), (na[800:], 2), (warm, 20)], film_sens)
    W = red_window(); T = old * (1 - W) + new * W
    return T * ((1 / 3) / MD.bilinear(AX, T, np.full((1, 2), 1 / 3))[0]), len(warm)


HEAD = """# Camera color -> Gold 200 layer exposures (red, green, blue layer / (R + G + B)) on a grid of ProPhoto chromaticity r, g; Gold 200 1.4.
# model.local_film_map (Kodak publication E-7022 sensitivities) with reds refitted to measured Munsell chips: tools/fit_red_map.py.
# Munsell reflectances: github.com/OwlMightyCh/film-scan-calibration, CC BY 4.0 (not included). Rows: r outer, g inner.
# grid = {n}
# axis = -0.1, 1.0
red,green,blue
"""
if __name__ == "__main__":
    m = MD.GoldPrint("edge"); T, n = red_map(munsell(sys.argv[1]), m.film_sens)
    out = os.path.join(MD.DATA, "film_exposure_map_reds.csv")
    with open(out, "w", newline="\n", encoding="utf-8") as f:
        f.write(HEAD.format(n=N)); f.writelines(",".join(f"{v:.9g}" for v in r) + "\n" for r in T.reshape(-1, 3))
    print(f"{n} warm chips; wrote {out}")
