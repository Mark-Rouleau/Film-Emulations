#!/usr/bin/env python3
"""real_negatives.py 1.0 (2026-12-27) - Gold 200 Scan against real Gold 200 negatives, and the fit of the layer effect.

  python3 real_negatives.py ATHANOR_FOLDER            the scan of the real negatives against accurate color, and the model's error
  python3 real_negatives.py ATHANOR_FOLDER --holdout  the same error with the layer effect fitted on the other two sets
ATHANOR_FOLDER: a clone of github.com/alchemy-color/athanor (measurements: Paulo Cunha Martins - Alchemy Color, CC BY-SA 4.0; used at
826272b, not included here). Needs scipy and colour-science.

Method: camera densities of two charts (HR-1, ColorChecker SG) on two rolls -> amounts of stand-in Gold dyes (gold200/data) -> density as
Kodak EDGE paper sees it -> layer exposures through that roll's own grays. A frame is kept only if its densities rank with the predicted
exposures (0.95 or higher in every channel; some frames in the source are misregistered). Scored at -1 to +2 stops, without Adobe
Standard's step. The layer effect is fitted on colors printed by gold200's paper model, then limited (smoothly) to 0.7 x the 1st and
99th percentile of the shifts it makes on the charts. Colors in Oklab x100; 2 is about a visible step."""
import json, os, re, sys, warnings
import numpy as np
warnings.filterwarnings("ignore")
from scipy.interpolate import PchipInterpolator
from scipy.optimize import least_squares
from scipy.stats import spearmanr
import colour
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import negative_model as SM
MD = SM.MD; W = np.arange(380, 731., 5); LG = np.log10(2); OFF = [(i, j) for i in range(3) for j in range(3) if i != j]
_X = np.linalg.inv(SM._BR) @ SM._PP
_A = np.array([[0.8189330101, 0.3618667424, -0.1288597137], [0.0329845436, 0.9293118715, 0.0361456387], [0.0482003018, 0.2643662691, 0.6338517070]])
_B = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]])
lab = lambda l: np.cbrt(np.maximum(l @ _X.T @ _A.T, 0)) @ _B.T * 100
C = lambda q: np.hypot(q[..., 1], q[..., 2]); H = lambda q: np.degrees(np.arctan2(q[..., 2], q[..., 1])) % 360
FAMILIES = {"reds": (0, 40), "skin, oranges": (40, 70), "yellows": (70, 105), "greens": (105, 165), "cyans": (165, 230), "blues": (230, 290), "purples": (290, 360)}

def cgats(path):
    t = open(path, encoding="utf-8", errors="replace").read(); part = lambda a, b: t.split(a)[1].split(b)[0].split("\n")
    h = [c for l in part("BEGIN_DATA_FORMAT", "END_DATA_FORMAT") for c in l.strip().split("\t") if c]; r = [l.strip("\r").split("\t") for l in part("BEGIN_DATA\n", "END_DATA") if l.strip()]
    i = [k for k, c in enumerate(h) if re.search(r"(SPECTRAL_NM|^nm)\d+", c)]; w = np.array([int(re.findall(r"\d+", h[k])[-1]) for k in i], float); n = h.index("SAMPLE_NAME")
    L = np.array([[float(x[h.index(q)]) for q in ("LAB_L", "LAB_A", "LAB_B")] for x in r]) if "LAB_L" in h else None
    return [x[n].strip().strip('"') for x in r], np.array([np.interp(W, w, [float(x[k]) for k in i]) for x in r]), L

class Reader:
    def __init__(s, folder):
        s.A = os.path.join(folder, "data", ""); g = s.g = MD.GoldPrint("edge"); s.H0 = g.href - np.log10(.18)
        s.led = cgats(s.A + "illuminants/Yujiled_D50_LED.cgats.txt")[1][0]; d = colour.SDS_ILLUMINANTS["D55"]; s.d55 = np.interp(W, d.wavelengths, d.values)
        j = json.load(open(s.A + "camera/Sony_ILCE-7M4_380_780_5.json")); j = j.get("spectral_data", j)["data"]["main"]; k = {float(a): v for a, v in j.items()}; w = np.array(sorted(k))
        s.cam = np.array([np.interp(W, w, [k[x][c] for x in w]) for c in range(3)]) * s.led; s.paper = np.array([np.interp(W, MD.WL, p) for p in g.print_sens]); s.film = np.array([np.interp(W, MD.WL, q) for q in g.film_sens])
        col = lambda f, *c: (lambda z: np.array([np.interp(W, z["wavelength_nm"], z[q]) for q in c]))(MD.read_csv(f))
        s.dyes = col("gold200_standin_dyes.csv", "cyan", "magenta", "yellow"); s.base = col("gold200_dye_minimum_density.csv", "diffuse_density")[0]
        s.charts = {"SG": cgats(s.A + "charts/ColorChecker_SG_i1Pro3_M0.cgats.txt"), "HR1": cgats(s.A + "charts/HR-1_i1Pro3_M0.cgats.txt")}
    def dens(s, a, r): return -np.log10((10 ** -(s.base + a @ s.dyes) @ r.T) / (10 ** -s.base @ r.T))
    def to_paper(s, dn):
        sh = dn.shape; dn = dn.reshape(-1, 3).astype(float); a = np.maximum(dn, 0); r = s.cam
        for _ in range(40):
            t = 10 ** -(s.base + a @ s.dyes); q = t @ r.T; f = -np.log10(q / (10 ** -s.base @ r.T)) - dn
            a = a - np.clip(np.linalg.solve(np.einsum("pw,cw,dw->pcd", t, r, s.dyes) / q[:, :, None] + 1e-7 * np.eye(3), f[:, :, None])[:, :, 0], -.5, .5)
        return s.dens(a, s.paper).reshape(sh)
    def printed(s, e):                   # layer exposure (log, 0.18 = log10 .18) -> the paper print, Oklab
        m = s.g; raw = (m.print_rgb(m.film_density(e + s.H0), m.printer) - m.black) / (m.white - m.black); en = SM.E(raw)
        return lab(np.clip(SM.D(np.stack([np.interp(en[:, i], *m.balance[i]) for i in range(3)], 1)), 0, 1))
    def scan(s, e): return lab(np.clip(SM.tone(10 ** e @ SM.SRGB_TO_PP.T), 0, 1))      # as Gold 200 Scan, before its gray curve

KN = np.linspace(-3.8, 1.8, 15); N = len(KN)
def read_set(R, chart, light, files):
    dn, fr = [], []
    for f in files: z = np.load(R.A + f"film_patches/{f}.npz"); dn += list(z["D"]); fr += [str(x) for x in z["frames"]]; nm = [str(x) for x in z["names"]]
    ev = np.array([float(re.search(r"([+-]?\d+\.?\d*)EV", x)[1]) for x in fr]); names, refl, lb = R.charts[chart]; ix = [names.index(x) for x in nm]; lb, refl, dn = lb[ix], refl[ix], np.array(dn)
    X0 = (refl * light) @ R.film.T / (light @ R.film.T); keep, seen = [], set()
    for k in range(len(ev)):
        if min(spearmanr(X0[:, i], dn[k][:, i]).statistic for i in range(3)) >= .95 and fr[k] not in seen: keep.append(k); seen.add(fr[k])
    dn, ev = R.to_paper(dn[keep]), ev[keep]; c = np.hypot(*lb[:, 1:].T); gray, col = c < (2.5 if chart == "SG" else 3), c >= 6; n = len(keep)
    G = lambda P: [PchipInterpolator(KN, np.r_[P[k * N], P[k * N] + np.cumsum(np.abs(P[k * N + 1:k * N + N]))]) for k in range(3)]
    def X(fl, de): return np.stack([np.log10(np.maximum((X0 + abs(fl) * X0.mean(0)) / (1 + abs(fl)), 1e-5)) + (ev[k] + de[k]) * LG for k in range(n)])
    def f(t):                            # the roll's own gray curves, with a little flare and small exposure errors
        q, x = G(t), X(t[3 * N], t[3 * N + 1:])
        return np.r_[np.concatenate([(q[i](np.clip(x[:, gray, i], KN[0], KN[-1])) - dn[:, gray, i]).ravel() / .015 for i in range(3)]), t[3 * N + 1:] / .15, t[3 * N] / .02,
                     np.concatenate([np.diff(t[k * N + 1:k * N + N]) * 20 for k in range(3)])]
    t = least_squares(f, np.r_[np.tile(np.r_[0., np.full(N - 1, .14)], 3), .005, np.zeros(n)], loss="soft_l1").x; q, x, de = G(t), X(t[3 * N], t[3 * N + 1:]), t[3 * N + 1:]; gx = np.linspace(KN[0], KN[-1], 1121)
    ref = lab(np.clip(SM.tone(MD.spectra_to_prophoto(np.array([np.interp(MD.WL, W, r) for r in refl[col]]))), 0, 1)); o = dict(model=[], real=[], ref=[], off=[])
    for k in np.flatnonzero((ev >= -1) & (ev <= 2)):
        z = (ev[k] + de[k]) * LG; o["model"].append(x[k][col]); o["off"].append(np.full((col.sum(), 1), z)); o["ref"].append(ref)
        o["real"].append(np.stack([np.interp(dn[k][col][:, i], q[i](gx) + np.arange(1121) * 1e-9, gx) for i in range(3)], -1) - z)
    return {k: np.vstack(v) for k, v in o.items()}

mat = lambda v: np.array([[0 if i == j else v[OFF.index((i, j))] for j in range(3)] for i in range(3)])
def fit(R, sets):
    """The six numbers and their limits on these sets."""
    S = SM.Scan(limit=None); P = [R.printed(q["real"]) for q in sets]
    def shifted(q, v): S.layer = mat(v); return S.layers(q["model"] + R.H0) - R.H0 - q["off"]
    v = least_squares(lambda v: np.r_[np.concatenate([((R.printed(shifted(q, v)) - p) / 2 / np.sqrt(len(p))).ravel() for q, p in zip(sets, P)]), .05 * v], np.zeros(6), diff_step=1e-3).x
    S.layer = mat(v); d = np.vstack([S.layers(q["model"] + R.H0) - q["model"] - R.H0 for q in sets])
    return mat(v), .7 * np.stack([np.maximum(-np.percentile(d, 1, 0), 1e-6), np.maximum(np.percentile(d, 99, 0), 1e-6)])
def error(R, q, layer, limit):
    S = SM.Scan(layer, limit); return np.linalg.norm(R.scan(S.layers(q["model"] + R.H0) - R.H0 - q["off"]) - R.scan(q["real"]), axis=1)

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    R = Reader(sys.argv[1]); Q = {"HR-1, LED light": read_set(R, "HR1", R.led, ["gold_hr1"]), "ColorChecker SG, LED light": read_set(R, "SG", R.led, ["gold_led_sg", "gold_led_sg07"]),
                                  "ColorChecker SG, sunlight, other roll": read_set(R, "SG", R.d55, ["gold_day_sg", "gs_306_303", "gs_322_321", "gold323"])}
    s = lambda e: f"{np.median(e):.2f} / {100 * (e > 2).mean():.0f} %"; zero = np.zeros((3, 3))
    for n, q in Q.items():
        r, f = R.scan(q["real"]), q["ref"]; h = H(f); d = (H(r) - h + 180) % 360 - 180
        print(f"{n}: real negative against accurate color: overall chroma x{np.median(C(r) / C(f)):.2f}; " + "; ".join(f"{a} x{np.median(C(r)[k] / C(f)[k]):.2f} {np.median(d[k]):+.0f} deg" for a, (u, v) in FAMILIES.items() for k in [(h >= u) & (h < v) & (C(f) > 3)]))
        print(f"   model error, median / past 2: without layer effect {s(error(R, q, zero, None))}; as shipped {s(error(R, q, SM.LAYER, SM.LIMIT))}")
    layer, limit = fit(R, list(Q.values())); print("fitted on all three:", np.round(layer, 3).tolist(), "limits", np.round(limit, 5).tolist()); print("shipped:            ", SM.LAYER.tolist(), "limits", SM.LIMIT.tolist())
    if "--holdout" in sys.argv:
        for n in Q: l, m = fit(R, [Q[k] for k in Q if k != n]); print(f"left out: {n}: {s(error(R, Q[n], zero, None))} -> {s(error(R, Q[n], l, m))}")
