#!/usr/bin/env python3
"""fit_film_sharpness.py 0.1 (2026-12-20) - the fit behind E64 Film Sharpness (mask Sharpness -51, Texture -7).

  python3 -I tools/fit_film_sharpness.py [--check]

Development tool (build.py does not use it); check.py runs it with --check. The model is Kodachrome's, unchanged: it is
imported from ../kodachrome/tools/fit_film_sharpness.py (sensor, Lightroom's measured mask and Texture responses, rms log
error shown as a factor, 1.000 = exact) - only the film curve differs.
  Film: data/ektachrome64_1977_mtf.csv (Kodak E-77 DS-14, traced by tools/trace_e77_mtf.py), put on the footing of Kodak's
        later E-55 curves that Kodachrome's presets were fitted to: multiplied at each frequency by Kodachrome 64's
        E-55 (corrected, vector-read) / E-77 1977 (data/kodachrome64_1977_mtf.csv, same tracing tool) ratio, interpolated on
        log frequency and held at the ends (ratios 1.01-1.07 from 3 to 50 c/mm). Mark, 2026-12-20: "lets do -7" - this
        footing, so E64 and K64 are compared on one scale. On the 1977 trace as it stands the best Texture is -10.
  Shipped and checked (--check), values read from release/Presets/E64_Film_Sharpness.xmp:
        mask -51 is the best of -50 / -51 / -52 at 24 MP without an AA filter; -52 best at 42 MP; -50 at 12 MP with an AA
        filter and within 2 % of the best at 14.6 MP with one (near tie -50 / -51) - the description's per-size advice;
        Texture within 2 of the best with the mask at 24 MP; Lightroom's default sharpening clearly worse (log error at
        least 1.5 x the mask's).
"""
import csv, importlib.util, os, re, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
_spec = importlib.util.spec_from_file_location("kc_fit_film_sharpness", os.path.join(ROOT, "..", "kodachrome", "tools", "fit_film_sharpness.py"))
KS = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(KS)


def _csv(name):
    rows = [r for r in csv.reader(open(os.path.join(ROOT, "data", name), encoding="utf-8")) if r and r[0][:1].isdigit()]
    return np.array([float(r[0]) for r in rows]), np.array([float(r[1]) for r in rows])


def e64_curve(footing=True):
    f, r = _csv("ektachrome64_1977_mtf.csv")
    if not footing:
        return f, r
    kf, kr = _csv("kodachrome64_1977_mtf.csv")
    e55 = dict(zip(KS.E55["64"]["mtf_cycles_mm"], KS.E55["64"]["mtf_percent"]))
    pairs = [(x, e55[x] / y) for x, y in zip(kf, kr) if e55.get(x) is not None]
    pf, pr = np.array(pairs).T
    return f, r * np.interp(np.log(f), np.log(pf), pr)


def _shipped():
    t = open(os.path.join(ROOT, "release", "Presets", "E64_Film_Sharpness.xmp"), encoding="utf-8").read()
    m = [round(float(v) * 100) for v in re.findall(r'crs:LocalSharpness="([-0-9.]+)"', t) if float(v) != 0]
    return (m[0] if len(m) == 1 else m), int(re.search(r'crs:Texture="([-+0-9]+)"', t).group(1))


def results(footing=True):
    f, r = e64_curve(footing)
    KS.E55["E64"] = {"mtf_cycles_mm": list(f), "mtf_percent": list(r)}
    e = lambda mp, aa, m, T=0: KS.err(*KS.target("E64", mp, aa), KS.mask(KS.target("E64", mp, aa)[0], m, T))
    best = lambda mp, aa: min((-50, -51, -52), key=lambda m: e(mp, aa, m))
    P, tg = KS.target("E64", 24)
    return dict(best24=best(24, False), best42=best(42, False), best12=best(12, True), e146={m: e(14.6, True, m) for m in (-50, -51, -52)},
                mask51=e(24, False, -51), default=KS.err(P, tg, KS.default(P)),
                texture=min(range(-60, 61), key=lambda T: e(24, False, -51, T)))


if __name__ == "__main__":
    r = results(); raw = results(footing=False)
    print(f"E64 (E-55 footing) 24 MP no AA: mask -51 x{r['mask51']:.3f}, Lightroom default x{r['default']:.3f}; best mask 12 AA / 24 / 42 MP: "
          f"{r['best12']} / {r['best24']} / {r['best42']}; 14.6 MP AA {', '.join(f'{m} x{v:.3f}' for m, v in r['e146'].items())}; "
          f"best Texture with -51: {r['texture']:+d} (1977 trace as it stands: {raw['texture']:+d})")
    if "--check" in sys.argv:
        mask, tex = _shipped(); bad = []
        if mask != -51 or r["best24"] != -51: bad.append(f"mask shipped {mask}, best at 24 MP {r['best24']}")
        if r["best42"] != -52 or r["best12"] != -50 or r["e146"][-50] > 1.02 * min(r["e146"].values()): bad.append("per-size advice -50 / -52 not the best")
        if abs(tex - r["texture"]) > 2: bad.append(f"Texture shipped {tex:+d}, best {r['texture']:+d}")
        if np.log(r["default"]) < 1.5 * np.log(r["mask51"]): bad.append("default sharpening not clearly worse")
        print("film sharpness fit reproduces the shipped settings:", "OK" if not bad else f"FAILED {bad}"); sys.exit(1 if bad else 0)
