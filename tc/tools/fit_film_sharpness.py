#!/usr/bin/env python3
"""fit_film_sharpness.py - fit a Lightroom film-sharpness setting to a three-strip dye-transfer print's definition.

Development tool (build.py does not use it). Prints the fit; writes nothing.

  Data:   data/technicolor_1949_definition.csv - Technicolor's 1949 resolving powers (Isham to Dearing, April 30, 1949,
          Table II): the IB transfer and the matrix it was made from, per dye record, at object contrasts 1000/1, 8/1, 2/1.
          These are threshold readings, not an MTF. The memo gives no MTF.
  MTF:    resolving power at contrast C is where  MTF(f) x m_C = m_t  (m_C = (C-1)/(C+1), m_t a threshold modulation).
          m_t = Kodak's criterion: Kodachrome 25's measured MTF (kodachrome/data/kodachrome_e55.json) read at Kodak's
          own K25 resolving powers (100 lines/mm at 1000:1, 63 at 1.6:1, E-55) gives 0.042 at both - the model holds for
          K25. --all-thresholds also runs m_t x2 and /2. One scale parameter per record, three shapes:
            k25    K25's MTF shape, its development bump capped at 1 (a dye transfer has no development edge effect),
                   frequency axis scaled by s;
            gauss  exp(-(f/f0)^2);
            expo   exp(-f/fc).
          The readings judge the shapes (rms log residual over the three contrasts, magenta / all records):
          k25 0.24 / 0.31, expo 0.23 / 0.31, gauss 0.94 / 0.64 - the Gaussian cannot reproduce them and is dropped
          from the choice. All shapes under-predict the 1000:1 reading (the print resolved less at full contrast),
          as Dearing (April 22, 1952) said of heavy densities.
          Luminance MTF = record MTFs weighted by the luminance each dye controls (cyan -> red 0.2126, magenta -> green
          0.7152, yellow -> blue 0.0722; Rec. 709).
  Negative: optional. Technicolor's April 1952 blue-record test negatives were specified at "70 lines per mm or better";
          modeled as the same shape with 70 lines/mm at 1000:1 (an upper bound on its sharpness: the red bipack record
          was softer, per Conant, June 24, 1952). Print only = the lower bound on softness.
  Frame:  the 35 mm projection-print frame width, 0.825 in = 20.96 mm, across the file's width.
  Target: print MTF / modeled sensor (pixel aperture sinc x demosaic Gaussian sigma 0.35 px, x |cos(pi f)| with an AA
          filter), as Gold 200 / Kodachrome / T-MAX; periods 3.3-200 px. Both sides floored at 0.05 before the log
          ratio (below about 5 % nothing is visible and the log is meaningless).
  Lightroom: mask Sharpness below -50 blurs by a fixed number of pixels (Kodachrome rounds 1-2, Mark's exports,
          claude/kodachrome-depth-check.md): Gaussian sigma per setting fitted here to those readings (-51 0.645,
          -52 0.85, -54 1.33, -56 1.80, -60 2.30, -70 3.0, -75 3.5, -100 4.9 px), interpolated between; -50 = no
          sharpening. Texture: T-MAX's measured +50 response, linear in amount, multiplied (checked at -51 / -56).
          Negative Texture is the same line extended (not measured).
  Cases:  12 / 14.6 / 24 / 42 MP, with and without AA. Error = rms log ratio as a factor.

Results (0.1, K25 threshold; best mask / Texture per file size, rms log error as a factor):
  - k25 shape: 24 MP mask -84 / Texture -16 (print only) to -100 / +2 (x negative); best over both -91 / -8, x1.13.
  - expo shape: 24 MP mask -74 / -74 to -94 / -90; best over both -80 / -86, x1.23.
  - Over k25 and expo together: 12 MP -73 / -40, 14.6 MP -78 / -40, 24 MP -89 / -58, 42 MP -99 / -82, worst x1.37-1.38.
  - The shapes agree on a heavy fine-detail blur (Gaussian sigma about 3.5-4.5 px at 24 MP; Lightroom's default
    sharpening is x5-7 off) and disagree on coarse detail (Texture -8 vs -86). 42 MP needs more than mask -100.
  - Lightroom's blur is fixed in pixels, so a shipped preset needs file-size versions (as KC Grain's Amounts).

Seat (0.2): a theater audience saw the print smaller than a full-screen view, so the print's detail per degree of view is
  matched at Mark's reference view (Fit, 19 in. wide at 25 in. = 41.6 degrees): the frame width is scaled by 41.6 / seat
  angle. Classic seating: front row no closer than 2 screen widths, back row no farther than 6 (BKSTS Illustrated
  Dictionary, Appendix F); modern guidelines give 30 (SMPTE EG 18) / 36 (THX) degrees for the back row. Best over the K25 and
  exponential shapes x print / x negative, 24 MP (mask / Texture): 41.6 deg -89 / -58; 36 deg -85 / -42; 30 deg -71 / -52;
  2 widths (28 deg) -70 / -46; 3 widths (19 deg) -58 / -38; 4 widths (14 deg) -55 / -30; 5-6 widths -53 / -16.
  Mark chose 4 widths (TC 2.2, TC Film Sharpness): "4 widths ... gives it that slightly soft film glow". At 4 widths with
  Texture -30: 12 MP -53, 14.6 MP -53, 24 MP -55, 42 MP -59 (python fit_film_sharpness.py --seat 4; 0.2 / 0.3, on the
  uncorrected K25 curve). 0.4, corrected curve: -52, -53, -54, -57 (TC 2.3).

Revision history
  0.4  2026-12-19  K25's MTF read from kodachrome/data/kodachrome_e55.json again, now corrected (Kodachrome 2.6); TC 2.3
                   ships this fit: at 4 widths, Texture -30: 12 / 14.6 / 24 / 42 MP -52 / -53 / -54 / -57 (2.2: -53 / -53 /
                   -55 / -59). data/k25_mtf_as_fitted_2.2.csv kept as the record of what 2.2 was fitted on (read by
                   old/fit_film_sharpness_0.3.py). 0.3 kept as old/fit_film_sharpness_0.3.py.
  0.3  2026-12-19  K25's MTF read from data/k25_mtf_as_fitted_2.2.csv - the curve TC 2.2 was fitted on - instead of
                   kodachrome/data/kodachrome_e55.json, which Kodachrome 2.6 corrects (its MTF was about 20 % low). Results
                   unchanged. On the corrected curve the 4-width fit at Texture -30 would be -52 / -53 / -54 / -57 (12 /
                   14.6 / 24 / 42 MP; shipped -53 / -53 / -55 / -59): refit pending, Mark's call (2026-12-19: "start with
                   kc 2.6"). 0.2 kept as old/fit_film_sharpness_0.2.py.
  0.2  2026-12-15  --seat N (screen widths) prints the best mask per file size at Texture -30 and free; 0.1's printed
                   results unchanged without --seat (0.1 kept as old/fit_film_sharpness_0.1.py).
  0.1  2026-12-15  first version (TC Film Sharpness candidate; Mark: "yes" to fitting from the 1949 table). The
                   draft let m_t float in the gauss / expo fits (two parameters from three readings; yellow 15/15/15
                   gave a rising MTF) - replaced by the fixed threshold before any result was used.
"""
import csv, json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TC = os.path.join(HERE, "..")
REPO = os.path.join(TC, "..")
WIDTH = {12: 4240, 14.6: 4672, 24: 6000, 42: 7952}
CASES = [(mp, aa) for mp in (12, 14.6, 24, 42) for aa in (False, True)]
FRAME_MM = 20.96
LUMA = {"cyan": 0.2126, "magenta": 0.7152, "yellow": 0.0722}
MOD = {"c1000": 999 / 1001, "c8": 7 / 9, "c2": 1 / 3}
FLOOR = 0.05

# ---- data
ROWS = [r for r in csv.DictReader(l for l in open(os.path.join(TC, "data", "technicolor_1949_definition.csv"))
                                  if not l.startswith("#"))]
RP = {(r["material"], r["record"]): {k: float(r[k]) for k in MOD} for r in ROWS}

k25 = json.load(open(os.path.join(REPO, "kodachrome", "data", "kodachrome_e55.json")))["films"]["25"]   # 0.4: corrected (Kodachrome 2.6)
KF = np.array([f for f, m in zip(k25["mtf_cycles_mm"], k25["mtf_percent"]) if m is not None], float)
KM = np.array([m for m in k25["mtf_percent"] if m is not None], float) / 100

def k25_shape(f):
    """K25 MTF, bump capped at 1, log-log extrapolation past 70 c/mm from the last two points."""
    f = np.asarray(f, float)
    lf, lm = np.log(KF), np.log(np.minimum(KM, 1.0))
    slope = (lm[-1] - lm[-2]) / (lf[-1] - lf[-2])
    out = np.where(f <= KF[-1], np.exp(np.interp(np.log(np.maximum(f, KF[0])), lf, lm)),
                   np.exp(lm[-1] + slope * (np.log(np.maximum(f, 1e-9)) - lf[-1])))
    return np.where(f < KF[0], 1.0, out)

# Kodak's K25 resolving powers -> threshold modulation under this model
K25_MT = float(np.exp(np.mean([np.log(k25_shape(100) * 999 / 1001), np.log(k25_shape(63) * 0.6 / 2.6)])))

def fit_record(rp, shape, mt=None):
    """One scale parameter per record, threshold mt fixed (default: Kodak's K25 criterion under this model).
    0.1 also let mt float; three readings cannot fix two parameters (yellow 15/15/15 gave a rising MTF) - dropped."""
    mt = K25_MT if mt is None else mt
    f = np.array([rp[k] for k in MOD]); m = np.array([MOD[k] for k in MOD])
    if shape == "k25":
        ss = np.exp(np.linspace(np.log(0.05), np.log(2), 4000))
        e = [np.sum(np.log(k25_shape(f / s) * m / mt) ** 2) for s in ss]
        s = ss[int(np.argmin(e))]
        mtf = lambda x, s=s: k25_shape(np.asarray(x) / s)
        par = {"s": s}
    else:
        p = 2 if shape == "gauss" else 1
        # MTF(f_C) = mt / m_C  ->  (f_C / f0)^p = ln(m_C / mt); log-mean of the three f0
        f0 = float(np.exp(np.mean(np.log(f / np.log(m / mt) ** (1 / p)))))
        mtf = lambda x, f0=f0, p=p: np.exp(-(np.asarray(x) / f0) ** p)
        par = {"f0": f0}
    resid = [float(np.log(mtf(fi) * mi / mt)) for fi, mi in zip(f, m)]   # 0 = reading reproduced
    return {**par, "mt": mt, "mtf": mtf, "resid": resid}

def luminance_mtf(material, shape, mt=None):
    fits = {rec: fit_record(RP[(material, rec)], shape, mt) for rec in LUMA}
    return (lambda f: sum(LUMA[r] * fits[r]["mtf"](f) for r in LUMA)), fits

def negative_mtf(shape, mt=None, rp=70.0):
    """Camera negative + lens: same shape and threshold, rp lines/mm at 1000:1."""
    mt = K25_MT if mt is None else mt
    m = MOD["c1000"]
    if shape == "k25":
        ss = np.exp(np.linspace(np.log(0.05), np.log(2), 4000))
        s = ss[int(np.argmin([abs(np.log(k25_shape(rp / x) * m / mt)) for x in ss]))]
        return lambda f, s=s: k25_shape(np.asarray(f) / s)
    p = 2 if shape == "gauss" else 1
    f0 = rp / np.log(m / mt) ** (1 / p)
    return lambda f, f0=f0, p=p: np.exp(-(np.asarray(f) / f0) ** p)

# ---- sensor and Lightroom
G = os.path.join(REPO, "tmax100", "grain")
A = np.load(os.path.join(G, "acutance_measured.npy"), allow_pickle=True).item()
CPP = np.array(json.load(open(os.path.join(G, "acutance_target.json")))["cycles_per_px"])
TEX50 = np.asarray(A["acutance_target-2.tif"]) / np.asarray(A["orig"])
PM = 1 / CPP
MASK_SIGMA = {-50: 0.0, -51: 0.645, -52: 0.85, -54: 1.33, -56: 1.80, -60: 2.30, -70: 3.0, -75: 3.5, -100: 4.9}
MK = np.array(sorted(MASK_SIGMA)); MS = np.array([MASK_SIGMA[k] for k in MK])

def sigma_of(mask):
    return float(np.interp(mask, MK, MS))

def li(P, Pk, vk):
    o = np.argsort(Pk)
    return np.interp(np.log(P), np.log(Pk[o]), vk[o])

def lightroom(P, mask, T):
    s = sigma_of(mask)
    blur = np.exp(-2 * np.pi ** 2 * s ** 2 / P ** 2)
    return blur * np.maximum(1 + T / 50 * (li(P, PM, TEX50) - 1), 1e-3)

def sensor(P, aa):
    f = 1 / P
    s = np.sinc(f) * np.exp(-2 * np.pi ** 2 * 0.35 ** 2 * f ** 2)
    return s * np.abs(np.cos(np.pi * f)) if aa else s

P = np.exp(np.linspace(np.log(3.3), np.log(200), 60))

def target(mtf, mp, aa):
    f = WIDTH[mp] / FRAME_MM / P
    return np.maximum(mtf(f), 1e-6) / np.maximum(sensor(P, aa), 1e-6)

def err(tg, mp, aa, mask, T):
    lr = lightroom(P, mask, T)
    # the file's own capture (sensor) times Lightroom is what is seen; target is relative to the unsharpened file
    a, b = np.maximum(lr * sensor(P, aa), FLOOR), np.maximum(tg * sensor(P, aa), FLOOR)
    return float(np.exp(np.sqrt(np.mean(np.log(a / b) ** 2))))

GRID = [(m, t) for m in range(-100, -49) for t in range(-100, 51, 2)]

def best(tg_by_case, cases):
    return min(GRID, key=lambda mt: max(err(tg_by_case[c], *c, *mt) for c in cases))

def main():
    print(f"K25 threshold modulation under the model: {K25_MT:.3f} (Kodak: 100 lines/mm at 1000:1, 63 at 1.6:1)")
    mts = {"K25 threshold": None, "threshold x2": 2 * K25_MT, "threshold /2": K25_MT / 2}
    if "--all-thresholds" not in sys.argv:
        mts = {"K25 threshold": None}
    results = {}
    for mlabel, mt in mts.items():
      for shape in ("k25", "gauss", "expo"):
        mtf_p, fits = luminance_mtf("1516_ib_transfer", shape, mt)
        mtf_x, _ = luminance_mtf("1516_matrix_green_dyed", shape, mt)
        desc = "; ".join(f"{r} " + (f"s {v['s']:.3f}" if 's' in v else f"f0 {v['f0']:.1f}") +
                         " resid " + "/".join(f"{x:+.2f}" for x in v["resid"]) for r, v in fits.items())
        print(f"\n== {mlabel}, shape {shape}: {desc}")
        print("   print luminance MTF at 5/10/15/20/30/40 c/mm: " +
              " ".join(f"{mtf_p(f):.2f}" for f in (5, 10, 15, 20, 30, 40)) +
              f"   (matrix: {' '.join(f'{mtf_x(f):.2f}' for f in (5, 10, 15, 20, 30, 40))})")
        neg = negative_mtf(shape, mt)
        for label, mtf in (("print only", mtf_p), ("print x negative (70 l/mm)", lambda f: mtf_p(f) * neg(f))):
            TG = {c: target(mtf, *c) for c in CASES}
            print(f"  -- {label}; 24 MP no AA target at 4/6/10/16/25/40/64 px: " +
                  " ".join(f"{np.interp(np.log(p), np.log(P), TG[(24, False)]):.2f}" for p in (4, 6, 10, 16, 25, 40, 64)))
            per = {}
            for mp in (12, 14.6, 24, 42):
                cs = [(mp, False), (mp, True)]
                b = best(TG, cs)
                per[mp] = b
                e = [err(TG[c], *c, *b) for c in cs]
                d = [err(TG[c], *c, -50, 0) for c in cs]
                k = [err(TG[c], *c, -51, 0) for c in cs]
                print(f"     {mp:>4} MP best mask {b[0]}, Texture {b[1]:+d}: no-AA x{e[0]:.3f} AA x{e[1]:.3f}"
                      f"   (no sharpening x{d[0]:.2f}/{d[1]:.2f}; mask -51 x{k[0]:.2f}/{k[1]:.2f})")
            results[(mlabel, shape, label)] = per
    for mlabel in mts:
        print(f"\nBest (mask/Texture) by shape k25 / gauss / expo, {mlabel} (print only | print x negative):")
        for mp in (12, 14.6, 24, 42):
            a = [results[(mlabel, s, "print only")][mp] for s in ("k25", "gauss", "expo")]
            b = [results[(mlabel, s, "print x negative (70 l/mm)")][mp] for s in ("k25", "gauss", "expo")]
            print(f"  {mp:>4} MP  " + "  ".join(f"{m}/{t:+d}" for m, t in a) + "  |  " + "  ".join(f"{m}/{t:+d}" for m, t in b))
    # 0.1: one setting per file size, best by worst case over four hypotheses (k25 / expo x print / print x negative)
    print("\nRobust choice (K25 threshold): best by worst case over k25 / expo x print only / x negative (gauss dropped: misfits the readings):")
    hyp = []
    for shape in ("k25", "expo"):
        mtf_p, _ = luminance_mtf("1516_ib_transfer", shape)
        neg = negative_mtf(shape)
        hyp += [{c: target(mtf_p, *c) for c in CASES},
                {c: target(lambda f, mtf_p=mtf_p, neg=neg: mtf_p(f) * neg(f), *c) for c in CASES}]
    ROBUST = {}
    for mp in (12, 14.6, 24, 42):
        cs = [(mp, False), (mp, True)]
        wc = lambda mt: max(err(h[c], *c, *mt) for h in hyp for c in cs)
        b = min(GRID, key=wc)
        t0 = min(((m, 0) for m in range(-100, -49)), key=wc)
        ROBUST[mp] = b
        print(f"  {mp:>4} MP  mask {b[0]}, Texture {b[1]:+d}: worst x{wc(b):.3f}   | Texture 0: mask {t0[0]}, worst x{wc(t0):.3f}"
              f"   | no sharpening x{wc((-50, 0)):.2f}")
    print("  readings rms residual (log, magenta / all records), K25 threshold: " + "  ".join(
        f"{sh} {np.sqrt(np.mean(np.square(fit_record(RP[('1516_ib_transfer','magenta')], sh)['resid']))):.2f}/"
        f"{np.sqrt(np.mean([x*x for r in LUMA for x in fit_record(RP[('1516_ib_transfer', r)], sh)['resid']])):.2f}"
        for sh in ("k25", "gauss", "expo")))
    return results

def seat_angle(widths):
    return 2 * math.degrees(math.atan(0.5 / widths))

FIT_VIEW_DEG = 2 * math.degrees(math.atan(9.5 / 25))   # Mark's reference view: 19 in. wide at 25 in.

def seat_fit(widths, texture=-30):
    """Best mask (Texture fixed and free) per file size for a seat `widths` screen widths back (0.2)."""
    global FRAME_MM
    keep = FRAME_MM
    FRAME_MM = 20.96 * FIT_VIEW_DEG / seat_angle(widths)
    try:
        hyp = []
        for shape in ("k25", "expo"):
            mtf_p, _ = luminance_mtf("1516_ib_transfer", shape)
            neg = negative_mtf(shape)
            hyp += [{c: target(mtf_p, *c) for c in CASES},
                    {c: target(lambda f, mtf_p=mtf_p, neg=neg: mtf_p(f) * neg(f), *c) for c in CASES}]
        out = {}
        for mp in (12, 14.6, 24, 42):
            cs = [(mp, False), (mp, True)]
            wc = lambda mt: max(err(h[c], *c, *mt) for h in hyp for c in cs)
            free = min(GRID, key=wc)
            fixed = min(((m, texture) for m in range(-100, -49)), key=wc)
            out[mp] = (free, wc(free), fixed, wc(fixed))
        return out
    finally:
        FRAME_MM = keep

if __name__ == "__main__" and "--seat" in sys.argv:
    w = float(sys.argv[sys.argv.index("--seat") + 1])
    print(f"seat {w:g} screen widths = {seat_angle(w):.1f} deg (reference view {FIT_VIEW_DEG:.1f} deg)")
    for mp, (free, ef, fixed, ex) in seat_fit(w).items():
        print(f"  {mp:>4} MP  free mask {free[0]} / Texture {free[1]:+d} worst x{ef:.3f}   Texture -30: mask {fixed[0]} worst x{ex:.3f}")
elif __name__ == "__main__":
    main()
