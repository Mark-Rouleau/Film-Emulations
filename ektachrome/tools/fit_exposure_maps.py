#!/usr/bin/env python3
"""fit_exposure_maps.py 1.0 (2026-12-23, Ektachrome 1.1) - the camera -> film step of EKTACHROME 64: real reds, and Adobe Standard's own color.

  python tools/fit_exposure_maps.py --munsell GLOSSY.json MATT.json --academy RAWTOACES_DATA/data --profiles FOLDER_OF_DCP [--write]

Writes data/film_exposure_map_accurate.csv and data/film_exposure_map_adobe.csv (--write); without it, only the held-out test is printed.
ekta_model.py exposes the film with the geometric mean of the two maps.

Map "accurate": scene color -> layer exposure, as gold200 model.local_film_map with this film's sensitivities (the step of 1.0), with
  reds refitted to measured paint chips instead of idealized spectra (gold200/tools/fit_red_map.py, Gold 200 1.4: same weights and
  hue window). New here: the refit is used only where chips were measured. It is full up to ProPhoto chromaticity r 0.690, the
  reddest chip, and gone at 0.760; past the chips the fit extrapolated and added exposure (step off black 5.04, ceiling 4.6).
Map "adobe": the same fit with each spectrum entered as Adobe Standard renders it (daylight, exposures .25, .5, .9), pooled over 46
  cameras whose sensor responses are published. A profile receives Adobe Standard's color, which is not the scene's: leaves and reds
  come in duller. Half strength (the mean of both maps) was chosen on Gold 200: full strength made 13 cameras worse.
Test: each camera's error with the map fitted on the other cameras (8 folds), on spectra not used in the fit.
Data: Munsell reflectances, github.com/OwlMightyCh/film-scan-calibration, CC BY 4.0. Camera sensor responses and the 190 Academy
  spectra, github.com/ampas/rawtoaces-data. Adobe Standard camera profiles are read to measure their rendering; neither they nor the
  spectra are in this repository, only the two fitted maps.
"""
import argparse, glob, json, os, re, sys
import numpy as np
from scipy.spatial import ConvexHull
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); GOLD = os.path.join(ROOT, "..", "gold200")
sys.path[:0] = [os.path.join(ROOT, "src"), GOLD, os.path.join(GOLD, "tools")]
import model as M, dcp_read, fit_red_map as FR, ekta_model as EM
WL = M.WL; FILM = "ektachrome64_1977"; CHIP_R = (0.690, 0.760); AX = FR.AX; N = FR.N
WEIGHTS = {"old": (1, M.SATURATED_WEIGHT, M.LOCAL_NATURAL_WEIGHT, M.LOCAL_NATURAL_WEIGHT, 0),      # training, saturated, leaves+skies, idealized reds, chips
           "new": (1, M.SATURATED_WEIGHT, M.LOCAL_NATURAL_WEIGHT, 2, 20)}


def spec(p):
    d = json.load(open(p, encoding="utf-8"))["spectral_data"]["data"]["main"]
    return np.array([float(x) for x in d]), np.array(list(d.values()), float)


def table(x, dims, data):
    """DNG hue / saturation / value table."""
    H, Sd, Vd = [int(q) for q in dims]; T = np.asarray(data).reshape(Vd, H, Sd, 3); mx, mn = x.max(1), x.min(1); c = mx - mn
    s = np.where(mx > 0, c / np.maximum(mx, 1e-12), 0); i = x.argmax(1); r, g, b = x.T; cc = np.maximum(c, 1e-12)
    h = np.where(c <= 0, 0, np.where(i == 0, ((g - b) / cc) % 6, np.where(i == 1, (b - r) / cc + 2, (r - g) / cc + 4)))
    hp = h * H / 6; h0 = np.floor(hp).astype(int) % H; fh = hp - np.floor(hp); q = np.clip(s, 0, 1) * (Sd - 1); s0 = np.minimum(q.astype(int), Sd - 2); fs = q - s0
    vp = np.clip(mx, 0, 1) * (Vd - 1); v0 = np.minimum(vp.astype(int), max(Vd - 2, 0)); fv = vp - v0; o = 0
    for a in ((0, 1) if Vd > 1 else (0,)):
        wv = (fv if a else 1 - fv) if Vd > 1 else 1.0
        for bb in (0, 1):
            for d in (0, 1):
                o = o + (wv * (fh if bb else 1 - fh) * (fs if d else 1 - fs))[:, None] * T[(v0 + a) if Vd > 1 else 0, (h0 + bb) % H, s0 + d]
    h = (h + o[:, 0] / 60) % 6; s = np.clip(s * o[:, 1], 0, 1); v = mx * o[:, 2]; k = np.floor(h).astype(int) % 6; f = h - np.floor(h)
    p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
    return np.stack([np.choose(k, [v, q, p, p, t, v]), np.choose(k, [t, v, v, q, p, p]), np.choose(k, [p, p, t, v, v, q])], 1)


P2 = np.linalg.inv(M.PROPHOTO_TO_XYZ).T; CCT = {17: 2856, 21: 6504, 23: 5003, 20: 5503}
class Cam:
    """reflectance -> linear ProPhoto as Adobe Standard renders it from this camera, before the tone curve."""
    def __init__(s, sensor, dcp):
        P = s.P = dcp_read.read(dcp); cw, cs = spec(sensor)
        C = np.stack([np.interp(WL, cw, cs[:, i]) for i in range(3)]) * M.ILLUM; s.C = C / C.sum(1, keepdims=True)
        t1, t2 = (CCT[int(P[f"CalibrationIlluminant{i}"][0])] for i in (1, 2)); a = np.clip((1 / 5003 - 1 / t2) / (1 / t1 - 1 / t2), 0, 1)
        s.FM = a * P["ForwardMatrix1"].reshape(3, 3) + (1 - a) * P["ForwardMatrix2"].reshape(3, 3)
        s.HS = a * np.asarray(P["ProfileHueSatMapData1"]) + (1 - a) * np.asarray(P["ProfileHueSatMapData2"]) if "ProfileHueSatMapData1" in P else None
    def __call__(s, refl, ev=1.0):
        x = np.maximum(refl @ s.C.T @ s.FM.T @ P2 / (np.ones(3) @ s.FM.T @ P2), 0) * ev
        if s.HS is not None: x = table(x, s.P["ProfileHueSatMapDims"], s.HS)
        if "ProfileLookTableData" in s.P: x = table(x, s.P["ProfileLookTableDims"], s.P["ProfileLookTableData"])
        return x / ev


def cameras(academy, profiles):
    def norm(n):
        n = n.lower(); n = n.replace("mark ii", "m2") if "r5" in n or "r6" in n else n
        return re.sub(r"[^a-z0-9]", "", n)
    ssf = {norm(os.path.basename(p)[:-15].replace("_", " ")): p for p in glob.glob(os.path.join(academy, "camera", "*.json"))}; prof = {}
    for f in sorted(q for q in os.listdir(profiles) if q.lower().endswith(".dcp") and not q.startswith("._")):
        b, v = re.match(r"(.*) Adobe Standard(.*)\.dcp", f).groups(); k = norm(b)
        if k in prof and not v: continue
        prof[k] = f
    key = lambda k: k if k in ssf else ("canondigitalrebelxti" if "rebelxti" in k else None)
    return {key(k): Cam(ssf[key(k)], os.path.join(profiles, f)) for k, f in prof.items() if key(k)}


NB, LO, STEP = 121, -.1, .01
G1 = np.exp(-.5 * ((AX[:, None] - (LO + STEP * np.arange(NB))[None]) ** 2) / M.LOCAL_RADIUS ** 2)
def moments(sp, w, cam, S):
    out = np.zeros((NB * NB, 15)); pts = []; Y = sp @ S.T
    for ev in (.25, .5, .9):
        x = cam(sp, ev); s = x.sum(1, keepdims=True); c = (x / s)[:, :2]; y = Y / s; pts.append(c)
        j = np.round((c - LO) / STEP).astype(int) @ [NB, 1]
        F = np.c_[np.ones(len(c)), c, c[:, 0] ** 2, c[:, 0] * c[:, 1], c[:, 1] ** 2, y, y * c[:, :1], y * c[:, 1:]] * w[:, None]
        for q in range(15): out[:, q] += np.bincount(j, F[:, q], NB * NB)
    return out, np.vstack(pts)


def solve(mm):
    s = np.einsum("ai,bj,ijq->abq", G1, G1, mm.reshape(NB, NB, 15), optimize=True).reshape(-1, 15)
    px, py = np.stack(np.meshgrid(AX, AX, indexing="ij"), -1).reshape(-1, 2).T; s0, sx, sy, sxx, sxy, syy = s[:, :6].T; X, Y = sx - px * s0, sy - py * s0
    XX = sxx - 2 * px * sx + px ** 2 * s0; XY = sxy - px * sy - py * sx + px * py * s0; YY = syy - 2 * py * sy + py ** 2 * s0
    A = np.stack([s0, X, Y, X, XX, XY, Y, XY, YY], -1).reshape(-1, 3, 3); y0 = s[:, 6:9]
    B = np.stack([y0, s[:, 9:12] - px[:, None] * y0, s[:, 12:15] - py[:, None] * y0], 1)
    return neutral(np.linalg.solve(A + 1e-12 * np.eye(3), B)[:, 0].reshape(N, N, 3))


def neutral(T): return T * ((1 / 3) / M.bilinear(AX, T, np.full((1, 2), 1 / 3))[0])
def window():
    t = np.clip((CHIP_R[1] - AX) / (CHIP_R[1] - CHIP_R[0]), 0, 1); return FR.red_window() * (t * t * (3 - 2 * t))[:, None, None]
def join(old, new): W = window(); return neutral(old * (1 - W) + new * W)


def main():
    a = argparse.ArgumentParser(); a.add_argument("--munsell", nargs=2, required=True); a.add_argument("--academy", required=True)
    a.add_argument("--profiles", required=True); a.add_argument("--write", action="store_true"); a = a.parse_args()
    m = EM.EktaSlide(FILM, keep_cast="relative", cast_scale=EM.CC05_SCALE, blues=False, film_maps=None); fs = m.film_sens; S = (M.ILLUM[None] * fs) / (M.ILLUM @ fs.T)[:, None]
    glo, mat = (FR.munsell(p) for p in a.munsell); h = FR.hue(FR.oklab(np.clip(M.spectra_to_prophoto(glo) * .9, 0, 1))); warm = glo[(h > 340) | (h < 100)]
    tr, sa, na = M.training_spectra(), M.saturated_spectra(), M.natural_spectra()
    L = M.local_film_map(fs); acc = join(L["T"] * L["corr"], FR.fit([(tr, 1), (sa, M.SATURATED_WEIGHT), (na[:800], M.LOCAL_NATURAL_WEIGHT), (na[800:], 2), (warm, 20)], fs))
    fam = (tr, sa, na[:800], na[800:], warm); sp = np.vstack(fam); w = {k: np.concatenate([np.full(len(f), float(q)) for f, q in zip(fam, v)]) for k, v in WEIGHTS.items()}
    K = cameras(a.academy, a.profiles); ks = sorted(K); print(len(ks), "cameras,", len(warm), "warm chips")
    mom = {(k, n): moments(sp, w[n], K[k], S) for k in ks for n in w}
    def adobe(use): return join(*(solve(sum(mom[k, n][0] for k in use)) for n in ("old", "new"))), ConvexHull(np.vstack([mom[k, "old"][1][::7] for k in use])).equations
    def e_map(T, hull, x): s = np.maximum(x.sum(1, keepdims=True), 1e-12); return np.maximum(s * M.bilinear(AX, T, M.hull_project((x / s)[:, :2], hull)), 1e-9)
    wl, V = spec(os.path.join(a.academy, "training", "training_spectral.json")); held = M.natural_spectra(101)
    sets = {"Academy 190": np.stack([np.interp(WL, wl, V[:, i]) for i in range(V.shape[1])]), "Munsell matt": mat, "leaves": held[:400], "skies": held[400:800]}
    ref = {q: 100 * EM.pp_to_oklab(np.maximum(m.finish(m.color(r @ S.T * .9)), 0)) for q, r in sets.items()}; red = {q: (np.hypot(o[:, 1], o[:, 2]) > 5) & ((FR.hue(o) < 45) | (FR.hue(o) > 345)) for q, o in ref.items()}
    err = lambda e, q: np.linalg.norm(100 * EM.pp_to_oklab(np.maximum(m.finish(m.color(e)), 0)) - ref[q], axis=1); R = {}
    for f in (ks[i::8] for i in range(8)):
        T, hull = adobe([k for k in ks if k not in f])
        for k in f:
            for q, r in sets.items():
                x = K[k](r * .9); old = np.maximum(m.exposure(x), 1e-9); R[k, q] = err(old, q), err(np.sqrt(e_map(acc, L["hull"], x) * e_map(T, hull, x)), q)
    for q in sets:
        for n, sel in (("all", slice(None)), ("reds", red[q])):
            if n == "reds" and red[q].sum() < 8: continue
            x = np.array([[np.median(R[k, q][j][sel]) for j in (0, 1)] for k in ks]); print(f"{q:13s} {n:4s} median error over cameras, 1.0 -> 1.1: {np.median(x[:,0]):.2f} -> {np.median(x[:,1]):.2f}; cameras better / worse {int((x[:,1]<x[:,0]).sum())} / {int((x[:,1]>x[:,0]).sum())}, worst loss {(x[:,1]-x[:,0]).max():+.2f}")
    t = np.array([[np.mean([np.median(R[k, q][j]) for q in sets]) for j in (0, 1)] for k in ks]); print(f"mean of the sets: {int((t[:,1]<t[:,0]).sum())} of {len(ks)} cameras better, worst {(t[:,1]-t[:,0]).max():+.2f}")
    if a.write:
        T, hull = adobe(ks)
        for n, t, hu, note in (("accurate", acc, L["hull"], "Scene color; reds refitted to Munsell chips (CC BY 4.0, github.com/OwlMightyCh/film-scan-calibration)."), ("adobe", T, hull, "Adobe Standard's rendering of the scene, pooled over 46 cameras (sensor data: github.com/ampas/rawtoaces-data); reds as in the other map.")):
            with open(os.path.join(ROOT, "data", f"film_exposure_map_{n}.csv"), "w", newline="\n") as g:
                g.write(f"# Camera color -> EKTACHROME 64 layer exposure (red, green, blue layer / (R + G + B)) on a grid of ProPhoto chromaticity; Ektachrome 1.1, tools/fit_exposure_maps.py.\n# {note}\n"
                        f"# Film sensitivities: Kodak E-77, DS-14. Grid: r and g each -0.1 to 1.0 in {N} steps; rows r outer, g inner. Neutral = 1/3 each.\n# hull " + ";".join(",".join(f"{v:.7f}" for v in r) for r in hu) + "\n")
                np.savetxt(g, t.reshape(-1, 3), fmt="%.6f", delimiter=",")
        sky = M.natural_spectra(1)[400:800]; x = np.mean([K[k](sky * .5) for k in ks], 0)
        with open(os.path.join(ROOT, "data", "adobe_sky_colors.csv"), "w", newline="\n") as g:
            g.write("# The 400 daylight-sky spectra of gold200 model.natural_spectra(1) as Adobe Standard renders them: linear ProPhoto, mean of 46 cameras.\n"
                    "# For check.py's sky check (1.0 used scene color there, which Lightroom does not hand to a profile). tools/fit_exposure_maps.py.\n")
            np.savetxt(g, x, fmt="%.6f", delimiter=",")
        print("written")


if __name__ == "__main__":
    main()
