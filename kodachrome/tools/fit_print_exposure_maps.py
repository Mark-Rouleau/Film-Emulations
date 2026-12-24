#!/usr/bin/env python3
"""fit_print_exposure_maps.py 1.0 (2026-12-24, Kodachrome 2.7) - the camera -> film step of the dye-bleach prints of Kodachrome 64 and 25.

  python tools/fit_print_exposure_maps.py --munsell GLOSSY.json MATT.json --academy RAWTOACES_DATA/data --profiles FOLDER_OF_DCP [--write]

Ektachrome 1.1's method and code (ektachrome/tools/fit_exposure_maps.py: weights, red window, where chips were measured), with Kodachrome's
sensitivities. Writes data/print_exposure_map_k<film>_accurate.csv and _adobe.csv; dye_bleach_print.py exposes the film with their geometric
mean. Prints the held-out test: every camera with maps fitted without it (4 folds), as colors on the finished print, against the print of the
measured spectrum itself. 2026-12-24, old map -> new (median over 46 cameras, Oklab x100; cameras better / worse):
  K64: Academy spectra 2.37 -> 2.04 (37 / 9), Munsell matt reds 2.30 -> 1.82 (46 / 0), leaves 2.03 -> 1.39 (44 / 2), skies 0.74 -> 0.53 (39 / 7)
  K25: Academy spectra 2.31 -> 2.05 (36 / 10), Munsell matt reds 2.12 -> 1.59 (42 / 4), leaves 1.99 -> 1.43 (46 / 0), skies 0.53 -> 0.51 (24 / 22)
Not used by the slide profiles: their archive corrections were fitted on the old map.
Data, none of it in this repository: see ektachrome/tools/fit_exposure_maps.py.
"""
import argparse, importlib.util, os, sys
import numpy as np
from scipy.spatial import ConvexHull
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); TOP = os.path.dirname(ROOT); sys.path.insert(0, os.path.join(ROOT, "src"))
_s = importlib.util.spec_from_file_location("fit_exposure_maps", os.path.join(TOP, "ektachrome", "tools", "fit_exposure_maps.py")); FE = importlib.util.module_from_spec(_s); _s.loader.exec_module(FE)
import kodak_model as KM
M, FR = FE.M, FE.FR


def fit(film, glossy, K):
    fs = KM.KCSlide(film).film_sens; S = (M.ILLUM[None] * fs) / (M.ILLUM @ fs.T)[:, None]; h = FR.hue(FR.oklab(np.clip(M.spectra_to_prophoto(glossy) * .9, 0, 1))); warm = glossy[(h > 340) | (h < 100)]
    tr, sa, na = M.training_spectra(), M.saturated_spectra(), M.natural_spectra(); L = M.local_film_map(fs)
    acc = FE.join(L["T"] * L["corr"], FR.fit([(tr, 1), (sa, M.SATURATED_WEIGHT), (na[:800], M.LOCAL_NATURAL_WEIGHT), (na[800:], 2), (warm, 20)], fs))
    fam = (tr, sa, na[:800], na[800:], warm); sp = np.vstack(fam); w = {k: np.concatenate([np.full(len(f), float(q)) for f, q in zip(fam, v)]) for k, v in FE.WEIGHTS.items()}
    mom = {(k, n): FE.moments(sp, w[n], K[k], S) for k in K for n in w}

    def adobe(use): return FE.join(*(FE.solve(sum(mom[k, n][0] for k in use)) for n in ("old", "new"))), ConvexHull(np.vstack([mom[k, "old"][1][::7] for k in use])).equations
    return (acc, L["hull"]), adobe, S


def write(film, kind, T, hull):
    note = {"accurate": "Scene color; reds refitted to Munsell chips (CC BY 4.0, github.com/OwlMightyCh/film-scan-calibration).",
            "adobe": "Adobe Standard's rendering of the scene, pooled over 46 cameras (sensor data: github.com/ampas/rawtoaces-data); reds as in the other map."}[kind]
    with open(os.path.join(ROOT, "data", f"print_exposure_map_k{film}_{kind}.csv"), "w", newline="\n") as g:
        g.write(f"# Camera color -> Kodachrome {film} layer exposure (red, green, blue layer / (R + G + B)) on a grid of ProPhoto chromaticity, for the dye-bleach print; Kodachrome 2.7, tools/fit_print_exposure_maps.py.\n# {note}\n"
                f"# Film sensitivities: Kodak E-55. Grid: r and g each -0.1 to 1.0 in {FE.N} steps; rows r outer, g inner. Neutral = 1/3 each.\n# hull " + ";".join(",".join(f"{v:.7f}" for v in r) for r in hull) + "\n")
        np.savetxt(g, T.reshape(-1, 3), fmt="%.6f", delimiter=",")


def main():
    a = argparse.ArgumentParser(); a.add_argument("--munsell", nargs=2, required=True); a.add_argument("--academy", required=True); a.add_argument("--profiles", required=True); a.add_argument("--write", action="store_true"); a = a.parse_args()
    glossy, matt = (FR.munsell(p) for p in a.munsell); K = FE.cameras(a.academy, a.profiles); ks = sorted(K); maps = {f: fit(f, glossy, K) for f in ("64", "25")}
    if a.write:
        for f, (acc, adobe, _) in maps.items(): write(f, "accurate", *acc); write(f, "adobe", *adobe(ks))
        print("written")
    import dye_bleach_print as KP, dye_bleach as DB, ekta_model as EM      # after --write: the module reads the maps
    G = KP.G; wl, V = FE.spec(os.path.join(a.academy, "training", "training_spectral.json")); held = M.natural_spectra(101)
    sets = {"Academy 190": np.stack([np.interp(M.WL, wl, V[:, i]) for i in range(V.shape[1])]), "Munsell matt": matt, "leaves": held[:400], "skies": held[400:800]}
    for film, (acc, adobe, S) in maps.items():
        p = KP.FilmPrint(film); sl = p.slide; old = KM.KCSlide(film)

        def printed(e):
            e = np.maximum(e, 1e-9); T = 10 ** -(sl.dye_amounts(sl.density(sl.href + np.log10(e / .18))) @ sl.dyes)
            return 100 * EM.pp_to_oklab(np.maximum(KP._through_grays(*p.gray, p.color(p.amounts(np.log10(T @ p.S.T) + p.printer))), 0))

        def mapped(m, x): s = np.maximum(x.sum(1, keepdims=True), 1e-12); return s * np.maximum(G.bilinear(FE.AX, m[0], G.hull_project((x / s)[:, :2], m[1])), 1e-9)
        true = {q: printed(r @ S.T * .9) for q, r in sets.items()}; R = {}
        for group in (ks[i::4] for i in range(4)):
            m = adobe([k for k in ks if k not in group])
            for k in group:
                for q, r in sets.items():
                    x = K[k](r * .9); R[k, q] = [np.linalg.norm(printed(e) - true[q], axis=1) for e in (old.exposure(x), np.sqrt(mapped(acc, x) * mapped(m, x)))]
        for q, t in true.items():
            reds = (np.hypot(t[:, 1], t[:, 2]) > 5) & ((FR.hue(t) < 45) | (FR.hue(t) > 345))
            for n, sel in (("all", slice(None)), ("reds", reds)):
                if n == "reds" and reds.sum() < 8: continue
                z = np.array([[np.median(R[k, q][j][sel]) for j in (0, 1)] for k in ks]); print(f"K{film} {q:13s} {n:4s} {np.median(z[:, 0]):.2f} -> {np.median(z[:, 1]):.2f}; cameras better / worse {int((z[:, 1] < z[:, 0]).sum())} / {int((z[:, 1] > z[:, 0]).sum())}")


if __name__ == "__main__":
    main()
