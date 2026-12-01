#!/usr/bin/env python3
"""compare_film_maps.py - how well ways of predicting Gold 200's layer exposures from camera RGB reproduce the film's
true exposure, judged by the print color they lead to (development tool; needs the colour-science package for its
copy of the Academy RAW-to-ACES 190 training reflectances, Dyer et al. 2017; build.py does not use it).

For each test reflectance, the film's true layer exposures (Kodak's sensitivities x the 5003 K illuminant) and each
candidate's prediction from the reflectance's ProPhoto RGB go through the same film + print model; the difference in
print color (Oklab x100) is the error that matters. Test sets are never used in a fit: the 190 open reflectances,
fresh draws (other seeds) of model.py's leaf / sky / red families, and narrow-band greens and cyans.

Result (2026-11-27, median / p90):           3x3 (model 1.0)   model.py 1.1
  Academy RAW-to-ACES 190                    1.67 / 6.10       1.71 / 4.75
  leaves (held out)                          1.64 / 3.43       1.09 / 2.17
  skies (held out)                           1.06 / 2.19       1.31 / 2.22
  reds (held out)                            3.20 / 7.79       1.08 / 3.21
  greens + cyans                             5.03 / 9.15       4.71 / 8.55
Also tried (none better on every set): chromaticity polynomials of degree 3-4, a 3rd-order root polynomial, smooth
spectral reconstruction, different weights for the saturated and natural families, a blend of two fits by distance
from the training colors. Degree 2 with saturated spectra at weight 0.5 and natural families at 1.0 was the only
candidate that beats or matches the matrix on every set (skies: median +0.25, p90 +0.03).

Re-run 2026-11-28 with model.py 1.3 (Status A print stage, more saturated; the camera->film step itself unchanged,
so both columns move): Academy 1.73 / 6.40 vs 1.82 / 4.95; leaves 1.67 / 3.70 vs 1.14 / 2.39; skies 1.10 / 2.28 vs
1.36 / 2.24; reds 3.51 / 8.58 vs 1.19 / 3.41; greens + cyans 4.59 / 9.39 vs 4.50 / 9.34. The interlayer effect is not
part of this comparison (it acts after the camera->film step).

Revision history
  1.0  2026-11-27  first version (Gold 200 0.6.0). Kept as old/tools/compare_film_maps_1.0.py.
  1.0.1 2026-11-28 docstring only: results re-run with model.py 1.3 (Gold 200 0.9.0).
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import model as M
from colour.characterisation import read_training_data_rawtoaces_v1

BR = np.array([[1.0478112, 0.0228866, -0.0501270], [0.0295424, 0.9904844, -0.0170491], [-0.0092345, 0.0150436, 0.7521316]])
P2XYZ65 = np.linalg.inv(BR) @ M.PROPHOTO_TO_XYZ
def oklab(xyz):
    M1 = np.array([[0.8189330101, 0.3618667424, -0.1288597137], [0.0329845436, 0.9293118715, 0.0361456387], [0.0482003018, 0.2643662691, 0.6338517070]])
    M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]])
    return np.cbrt(np.maximum(xyz @ M1.T, 0)) @ M2.T

m = M.GoldEndura(); WL = M.WL
S = (M.ILLUM[None, :] * m.film_sens) / (M.ILLUM @ m.film_sens.T)[:, None]
t = read_training_data_rawtoaces_v1(); wl = np.array(t.wavelengths); V = np.array(t.values)
held = M.natural_spectra(seed=101)          # fresh draws: 400 leaves, 400 skies, 400 reds
gc = [np.clip(base + 0.75 * np.exp(-0.5 * ((WL - c) / w) ** 2), 0, 1)
      for c in range(480, 571, 10) for w in (15, 25, 40) for base in (0.02, 0.06)]
gc += [0.03 + 0.75 / (1 + np.exp((WL - e) / w)) for e in (520, 540, 560, 580) for w in (8, 15)]
sets = {"Academy RAW-to-ACES 190": np.stack([np.interp(WL, wl, V[:, i]) for i in range(V.shape[1])]),
        "leaves (held out)": held[:400], "skies (held out)": held[400:800], "reds (held out)": held[800:],
        "greens + cyans": np.array(gc)}
cands = {"3x3 (model 1.0)": lambda rgb: rgb @ m.M.T, "model.py (current)": m.film_exposure}

def print_of(e):
    neg = m.film_density(M.LOGH_REF + np.log10(np.maximum(e, 1e-7) / 0.18))
    return np.clip((m.print_rgb(neg, m.printer) - m.black) / (m.white - m.black), 0, None)
print(f"{'test set':26s}" + "".join(f"{c:>22s}" for c in cands))
for name, refl in sets.items():
    rgb = M.spectra_to_prophoto(refl) * 0.9; true = (refl @ S.T) * 0.9
    ref = oklab(print_of(true) @ P2XYZ65.T); row = []
    for f in cands.values():
        dE = np.linalg.norm(oklab(print_of(f(rgb)) @ P2XYZ65.T) - ref, axis=1) * 100
        row.append(f"{np.median(dE):5.2f} / {np.percentile(dE, 90):5.2f}")
    print(f"{name:26s}" + "".join(f"{r:>22s}" for r in row))
