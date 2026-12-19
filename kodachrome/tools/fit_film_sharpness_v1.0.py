#!/usr/bin/env python3
"""fit_film_sharpness.py 1.0 - the fit behind KC Film Sharpness (mask Sharpness -51) and the K25 / K64 recipes' Texture.

Development tool (build.py does not use it); check.py 7 runs it with --check. Rebuilt 2026-12-16 from the record of the
original fits (CHANGELOG 2.3 and 2.5; the 2.3 / 2.5 scripts were in session workspaces only).
  Film:   Kodak E-55 MTF for Kodachrome 25 / 64 (data/kodachrome_e55.json, traced from the PDF's vector paths).
  Target: film MTF / modeled sensor, a 35 mm frame (36 mm) across the file width; sensor = pixel aperture sinc x demosaic
          Gaussian (sigma 0.35 px), x |cos(pi f)| with an anti-aliasing (AA) filter; periods 3.3-200 px inside the chart.
  Lightroom, all measured from Mark's exports (no Adobe data):
          - default raw sharpening (Sharpening 40 / 1.0 / 25) = 0.8 x the boost of Sharpening 50, T-MAX's measured response
            (../tmax100/grain/acutance_measured.npy) - it reproduces Kodachrome's own reading x1.85 / 1.24 / 1.07 at
            2.5 / 8 / 16 px as 1.82 / 1.23 / 1.07;
          - mask Sharpness 0 to -50 scales that boost to zero; below -50 the mask blurs by a fixed number of pixels
            (Kodachrome sharpness chart, rounds 1-2, 2026-12-11/12; -51 = 0.40 / 0.60 / 0.80 / 0.88 / 0.92 at
            3 / 4 / 6 / 8 / 10 / 16 px; -52 0.33 / 0.67 / 0.81 / 0.87 / 0.95 at 4-16 px, its 3 px reading noise-level),
            used as measured (MASK_MEASURED, interpolated on log period, 1.0 from 60 px; both sides floored at 0.05 as in
            tc/tools/fit_film_sharpness.py); other masks as the Gaussians fitted there (MASK_SIGMA);
          - Texture: T-MAX's measured Texture +50 response, linear in amount; on top of the -51 mask it acts 1.62 x as
            strongly (two exports agree, 2026-12-15/16).
  Error:  rms of the log ratio Lightroom / target, shown as a factor (1.000 = exact).
Shipped and checked (--check):
  KC Film Sharpness = mask -51 (2.3): the best of masks -50 / -51 / -52 for K25 and K64 at 24 MP without an AA filter;
          its description advises -50 for 12-16 MP files and -52 for 42 MP. -52 is the best mask at 42 MP for both films;
          -50 is the best at 12 and 14.6 MP with an AA filter (Mark's camera, as scored in 2.3). Known exception, kept by
          Mark (2026-12-13: keep the description as is): without an AA filter at 12-14.6 MP, K64 fits -51 better
          (12 MP x1.095 vs -50 x1.201) and K25 at 14.6 MP slightly (x1.149 vs 1.166).
  KC 1974-2010 K25 Slide: Texture +8 with the mask (2.5) - best Texture over the K25 edge-effect band (12-32 px).
  KC 1974-2010 K64 Slide: Texture -10 with the mask (2.5) - best Texture over the whole curve.
  Lightroom's default sharpening is far off for both films (2.3: x2.02 / x2.16).
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
WIDTH = {12: 4240, 14.6: 4672, 24: 6000, 42: 7952}
E55 = json.load(open(os.path.join(ROOT, "data", "kodachrome_e55.json")))["films"]
G = os.path.join(ROOT, "..", "tmax100", "grain")
A = np.load(os.path.join(G, "acutance_measured.npy"), allow_pickle=True).item()
PM = 1 / np.array(json.load(open(os.path.join(G, "acutance_target.json")))["cycles_per_px"])
O = np.asarray(A["orig"]); TEX50 = np.asarray(A["acutance_target-2.tif"]) / O; SH50 = np.asarray(A["acutance_target-3.tif"]) / O
MASK_SIGMA = {-50: 0.0, -51: 0.645, -52: 0.85, -54: 1.33, -56: 1.80, -60: 2.30, -70: 3.0, -75: 3.5, -100: 4.9}
MASK_MEASURED = {-51: ([3, 4, 6, 8, 10, 16, 60], [0.40, 0.60, 0.80, 0.88, 0.92, 0.97, 1.0]),
                 -52: ([4, 6, 8, 10, 16, 60], [0.33, 0.67, 0.81, 0.87, 0.95, 1.0])}
TEX_ON_MASK = 1.62
import re as _re
_REL = os.path.join(ROOT, "release")
def _shipped():
    """The shipped values, read from release/: the KC Film Sharpness mask and each K25 / K64 recipe's global Texture."""
    fs = open(os.path.join(_REL, "Presets", "KC_Film_Sharpness.xmp"), encoding="utf-8").read()
    m = sorted(set(round(float(v) * 100) for v in _re.findall(r'crs:LocalSharpness="([-0-9.]+)"', fs) if float(v) != 0))
    tex = {f: int(_re.search(r'crs:Texture="([-+0-9]+)"', open(os.path.join(_REL, "Recipes", f"KC_1974-2010_K{f}_Slide.xmp"),
                                                                  encoding="utf-8").read()).group(1)) for f in ("25", "64")}
    return (m[0] if len(m) == 1 else m), tex
SHIPPED_MASK, SHIPPED_TEXTURE = _shipped()     # -51, {"25": 8, "64": -10} in 2.5

def li(P, Pk, vk):
    o = np.argsort(Pk); return np.interp(np.log(P), np.log(Pk[o]), vk[o])
def default(P): return 1 + (li(P, PM, SH50) - 1) * 40 / 50
def mask(P, m, T=0):
    if m in MASK_MEASURED:
        pk, vk = MASK_MEASURED[m]; blur = np.interp(np.log(P), np.log(pk), vk)   # below the first reading: held at it
        if m == -52: blur = np.where(P < 4, np.exp(np.interp(np.log(P), np.log([3, 4]), np.log([0.05, 0.33]))), blur)
    else:
        blur = np.exp(-2 * np.pi ** 2 * MASK_SIGMA[m] ** 2 / P ** 2)
    return blur * (1 + TEX_ON_MASK * T / 50 * (li(P, PM, TEX50) - 1))
def sensor(P, aa):
    f = 1 / P; s = np.sinc(f) * np.exp(-2 * np.pi ** 2 * 0.35 ** 2 * f ** 2)
    return s * np.abs(np.cos(np.pi * f)) if aa else s
def target(film, mp, aa=False):
    c = np.array(E55[film]["mtf_cycles_mm"], float); m = np.array([np.nan if v is None else v for v in E55[film]["mtf_percent"]]) / 100
    k = np.isfinite(m); c, m = c[k], m[k]
    P = np.exp(np.linspace(np.log(3.3), np.log(200), 60)); f = WIDTH[mp] / 36.0 / P; ok = (f >= c.min()) & (f <= c.max())
    P, f = P[ok], f[ok]
    return P, np.exp(np.interp(np.log(f), np.log(c), np.log(m))) / sensor(P, aa)
def err(P, tg, resp, band=None):
    k = np.ones_like(P, bool) if band is None else (P >= band[0]) & (P <= band[1])
    return float(np.exp(np.sqrt(np.mean(np.log(np.maximum(resp[k], .05) / np.maximum(tg[k], .05)) ** 2))))
def best_mask(film, mp, aa=False, masks=(-50, -51, -52)):
    P, tg = target(film, mp, aa); return min(masks, key=lambda m: err(P, tg, mask(P, m)))
def best_texture(film, band=None):
    P, tg = target(film, 24); return min(range(-30, 31), key=lambda T: err(P, tg, mask(P, SHIPPED_MASK, T), band))

def results():
    r = {}
    for film in ("25", "64"):
        P, tg = target(film, 24)
        r[film] = dict(mask51=err(P, tg, mask(P, -51)), default=err(P, tg, default(P)),
                       best24=best_mask(film, 24), best_small=[best_mask(film, 12, aa=True), best_mask(film, 14.6, aa=True)], best42=best_mask(film, 42),
                       texture=best_texture(film, (12, 32) if film == "25" else None))
    return r

if __name__ == "__main__":
    r = results(); bad = []
    for film, x in r.items():
        print(f"K{film} 24 MP no AA: mask -51 x{x['mask51']:.3f}, Lightroom default x{x['default']:.3f}; best mask 12 AA / 14.6 AA / 24 / 42 MP: "
              f"{x['best_small'][0]} / {x['best_small'][1]} / {x['best24']} / {x['best42']}; best Texture with -51: {x['texture']:+d} (shipped {SHIPPED_TEXTURE[film]:+d})")
        if x["best24"] != SHIPPED_MASK: bad.append(f"K{film}: best 24 MP mask {x['best24']}, shipped {SHIPPED_MASK}")
        if x["best_small"] != [-50, -50] or x["best42"] != -52: bad.append(f"K{film}: per-size advice -50 / -52 not the best")
        if abs(x["texture"] - SHIPPED_TEXTURE[film]) > 2: bad.append(f"K{film}: best Texture {x['texture']:+d}, shipped {SHIPPED_TEXTURE[film]:+d}")
        if x["default"] < 1.5 * x["mask51"]: bad.append(f"K{film}: default sharpening not clearly worse")
    if "--check" in sys.argv:
        print("film sharpness fit reproduces the shipped settings:", "OK" if not bad else f"FAILED {bad}"); sys.exit(1 if bad else 0)
