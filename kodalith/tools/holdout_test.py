#!/usr/bin/env python3
"""holdout_test.py 1.0 FOLDER - how well the shipped weights predict the film's true exposure on measured reflectances never used to
fit them: Munsell chips and NIST skin (FOLDER: data/standards/reflectance of github.com/OwlMightyCh/film-scan-calibration, CC BY 4.0;
not included here). Prints the exposure error in stops, and in 8-bit levels of the two profiles, per group of colors.
It tests scene color; Adobe Standard's own color rendering is not in it."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import kodalith_model as K
def read(p):
    d = json.load(open(p, encoding="utf-8"))
    a = np.array([np.interp(K.TB.WL, v["wl_start"] + v["wl_step"] * np.arange(len(v["values"])), np.array(v["values"], float)) for v in d.values()])
    return np.clip(a / 100 if a.max() > 2 else a, .001, 1.2)
def main(d):
    m = K.Kodalith(); s = K.sensitivity(); c2 = K.sensitivity("camera2000_sensitivity.csv")
    for fn in ("nist_skin.json", "munsell_matt.json", "munsell_glossy_all.json"):
        X = read(os.path.join(d, fn)); rgb = K.TB.spectra_to_prophoto(X); t = K.true_exposure(X, s); p = np.maximum(rgb @ m.w, K.FLOOR)
        e = np.log2(p / t); tl, pl = np.log10(t / .18), np.log10(p / .18); ds, dp = (np.abs(f(pl) - f(tl)) * 255 for f in (m.scan, m.print_))
        o = np.log2(np.maximum(K.true_exposure(X, c2), K.FLOOR) / t)
        r, g, b = rgb.T; mx, mn = rgb.max(1), rgb.min(1); sat = (mx - mn) / mx; red = (r == mx) & (sat > .6) & (g < b * 2.2)
        for n, q in (("all", np.ones(len(X), bool)),) + ((("strong reds", red), ("the rest", ~red)) if "munsell" in fn else ()):
            if q.sum(): print(f"{fn[:-5]:20s} {n:12s} n {q.sum():5d} | error stops median {np.median(e[q]):+.2f}, |e| median {np.median(abs(e[q])):.2f} p90 {np.percentile(abs(e[q]), 90):.2f} | scan levels {np.median(ds[q]):.0f} / {np.percentile(ds[q], 90):.0f}, print {np.median(dp[q]):.0f} / {np.percentile(dp[q], 90):.0f} | other sister film: median {np.median(o[q]):+.2f} stop")
if __name__ == "__main__": main(sys.argv[1])
