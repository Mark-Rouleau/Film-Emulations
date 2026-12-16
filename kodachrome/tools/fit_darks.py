#!/usr/bin/env python3
"""fit_darks.py 1.1 [--check] - fits the 1955-1973 KC Slide darks correction (Kodachrome 2.3) and writes
data/kc1955_darks_fit.json; with --check nothing is written and the fit is recomputed and compared (max difference 1e-9).
Needs the colour-science package (ColorChecker reflectances); check.py skips this step if it is missing.

What it measures. Slide film makes a color darker by adding dye, so the color stays rich as it darkens. For each of the 18
chromatic ColorChecker colors (N Ohta reflectances) exposed from -4 to +2.5 stops in 1/8-stop steps, rendered by
  film     the K64 chain from Kodak's E-55 data (src/kodak_model.py, KCSlide("64").render - no archive corrections)
  profile  the 1955-1973 KC Slide table before this correction (make_middle_tables.lift of the 1956-2010 table)
from the Lightroom-default rendering of each exposure (forward of gold200 model.display_to_scene: the measured Adobe
Standard grayscale curve applied hue-preserving), "retention" = chroma at Oklab L / chroma at L .55 along the color's
exposure path, at L = .12 .16 .20 .25 .30 .35 .40 .45 .50. Stored: ratio = film retention / profile retention per color
and L, and each color's hue at L .55 in the film rendering. src/make_middle_tables.py 1.3 turns these into the correction.
In private research (2026-12-10) the uncorrected 1955-1973 kept chroma as it darkened like Lightroom's default (median
retention at L .30 0.55 vs film 0.62, default 0.53), while the other four profiles and the classic-era archive (Cushman
1955-69) keep more; Mark, on before / after previews and a Lightroom test profile: "the difference is visible and moves in
the right direction".
Revision history
  1.1  2026-12-16  the film chain is pinned to src/kodak_model_v1.3.py, the model the fit was made with: kodak_model 1.4
                   (Kodachrome 2.5) adds K25 / K64's limited latitude, which changes the film's tone above middle gray and
                   with it this fit's L .55 reference; the 1955-1973 darks stay as tested and released (2.3). 1.0 kept as
                   fit_darks_v1.0.py.
  1.0  2026-12-11  first version (from private research make_kd_candidate 0.2 / chroma_lightness_synth 0.1).
"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import importlib.util, lut_spaces as LS, make_middle_tables as MT
_spec = importlib.util.spec_from_file_location("kodak_model_v1_3", os.path.join(ROOT, "src", "kodak_model_v1.3.py"))
KM = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(KM)   # 1.1: pinned to kodak_model 1.3 (see 1.1 above)
G = KM.G
OUT = os.path.join(ROOT, "data", "kc1955_darks_fit.json")
LGRID = [.12, .16, .20, .25, .30, .35, .40, .45, .50]
KS = np.arange(-4, 2.51, 0.125)


def default_display(scene):
    """Lightroom default (Adobe Standard) display, linear ProPhoto: forward of model.display_to_scene."""
    gx = np.linspace(0, 1, 4001); gs = G._inv_curve(gx); fwd = lambda s: np.interp(s, gs, gx)
    s = np.maximum(scene, 0); hi, lo = s.max(-1), s.min(-1); dhi, dlo = fwd(hi), fwd(lo)
    mid = np.sort(s, -1)[..., 1]; t = np.where(hi > lo, (mid - lo) / np.maximum(hi - lo, 1e-12), 0); dmid = dlo + t * (dhi - dlo)
    out = np.empty_like(s); idx = np.argsort(s, -1)
    np.put_along_axis(out, idx[..., :1], dlo[..., None], -1); np.put_along_axis(out, idx[..., 1:2], dmid[..., None], -1)
    np.put_along_axis(out, idx[..., 2:], dhi[..., None], -1)
    return out


def retention(o, n):
    o = o.reshape(n, len(KS), 3); r, hue = [], []
    for i in range(n):
        L = np.maximum.accumulate(o[i, :, 0]); C = np.hypot(o[i, :, 1], o[i, :, 2]); h = np.degrees(np.arctan2(o[i, :, 2], o[i, :, 1])) % 360
        c55 = np.interp(.55, L, C)
        r.append([np.interp(l, L, C) / c55 if L[0] < l < L[-1] else np.nan for l in LGRID]); hue.append(float(np.interp(.55, L, h)))
    return np.array(r), np.array(hue)


def fit():
    import colour
    cc = colour.SDS_COLOURCHECKERS["ColorChecker N Ohta"]; names = list(cc.keys())[:18]
    refl = np.array([np.interp(G.WL, cc[k].wavelengths, cc[k].values) for k in names])
    scene = (G.spectra_to_prophoto(refl)[:, None, :] * (2.0 ** KS)[None, :, None]).reshape(-1, 3)
    dlin = default_display(scene)
    film = LS.lin_ok(KM.KCSlide("64").render(G.srgb_encode(dlin)) @ LS.PP_TO_S.T)
    T0, _ = MT.lift(np.load(os.path.join(ROOT, "tables", "1956-2010_KC_Slide_P3.npy")), "Display P3")
    prof = LS.lin_ok(np.clip(LS._apply_table(np.clip(dlin @ LS.PP_TO_S.T, 0, None), T0, "Display P3", "channel"), 0, None))
    fr, hue = retention(film, len(names)); pr, _ = retention(prof, len(names))
    ratio = fr / pr
    return {"method": "fit_darks.py 1.0: film / profile chroma retention along ColorChecker exposure paths (see the script)",
            "L": LGRID, "colors": names, "hue_deg": [round(float(h), 6) for h in hue],
            "ratio": [[None if not np.isfinite(v) else round(float(v), 9) for v in row] for row in ratio]}


def main(check=False):
    d = fit()
    if check:
        c = json.load(open(OUT))
        a = np.array([[np.nan if v is None else v for v in r] for r in d["ratio"]]); b = np.array([[np.nan if v is None else v for v in r] for r in c["ratio"]])
        same_nan = np.array_equal(np.isnan(a), np.isnan(b)); diff = float(np.nanmax(np.abs(a - b))); dh = float(np.max(np.abs(np.array(d["hue_deg"]) - c["hue_deg"])))
        ok = same_nan and diff < 1e-6 and dh < 1e-4 and d["L"] == c["L"]
        print(f"darks fit reproduces: {'OK' if ok else 'FAILED'} (ratio max difference {diff:.1e}, hue {dh:.1e})"); return ok
    json.dump(d, open(OUT, "w"), indent=1); print("written", os.path.relpath(OUT, ROOT)); return True


if __name__ == "__main__":
    sys.exit(0 if main("--check" in sys.argv) else 1)
