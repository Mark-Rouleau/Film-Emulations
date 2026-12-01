"""statusa_map.py ISO_TABLE.csv [OUT_DIR] - fit, per paper, the map from Status A print densities to dye amounts.

Kodak's paper curves (E-4070, E-7020) are ISO Status A reflection densities. A densitometer reads a print through the
Status A spectral products (ANSI/ISO 5-3-1995 = ANSI/NAPM IT2.18-1996, Table 3): for channel X,
    D_X = -log10( sum_l P_X(l) * 10 ** -D(l) / sum_l P_X(l) ),   D(l) = c * cyan(l) + m * magenta(l) + y * yellow(l)
with the paper's dye spectra from Kodak (data/<paper>_dye_*.csv). For each paper this tool solves, on 20,000 random
density triples inside the paper's range, the dye amounts (c, m, y) that reproduce the Status A densities exactly
(Newton), checks on 20,000 more, and fits a degree-3 polynomial in (D_R, D_G, D_B) per dye. Only the polynomial's
coefficients are written (data/<paper>_statusA_map.csv); the standard's table is not part of this repository.

ISO_TABLE.csv: a local transcription of Tables 3 and 4 (log10 spectral products normalized to a 5.000 peak), lines
    status,channel,first_nm,slope_below_per_nm,slope_above_per_nm,v1 v2 ... (10 nm steps)
e.g. "A,red,600,0.270,-0.040,2.568 4.638 5.000 ...". Values beyond the table follow the slopes the standard gives.

Revision history
  1.0  2026-11-28  first version (Gold 200 0.9.0).
"""
import hashlib, itertools, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
WL = np.arange(380, 731, 5, dtype=float)          # model.py's grid
DEGREE = 3


def read_csv(name):
    rows = [l for l in open(os.path.join(DATA, name), encoding="utf-8") if not l.startswith("#")]
    cols = rows[0].strip().split(",")
    a = np.array([[float(x) for x in r.split(",")] for r in rows[1:]])
    return {c: a[:, i] for i, c in enumerate(cols)}


def status_weights(path, status="A"):
    tab = {}
    for line in open(path, encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        st, ch, f0, sb, sa, vals = line.strip().split(",", 5)
        v = np.array(vals.split(), float); x = float(f0) + 10 * np.arange(len(v))
        tab[(st, ch)] = (x, v, float(sb), float(sa))
    W = []
    for ch in ("red", "green", "blue"):
        x, v, sb, sa = tab[(status, ch)]
        lg = np.interp(WL, x, v)
        lg = np.where(WL < x[0], v[0] - sb * (x[0] - WL), lg)
        lg = np.where(WL > x[-1], v[-1] + sa * (WL - x[-1]), lg)
        w = 10 ** (lg - 5); W.append(w / w.sum())
    return np.array(W)


def terms(deg=DEGREE):
    return [c for d in range(deg + 1) for c in itertools.combinations_with_replacement(range(3), d)]


def features(D, deg=DEGREE):
    return np.stack([np.prod(D[:, list(t)], axis=1) if t else np.ones(len(D)) for t in terms(deg)], 1)


def status_density(conc, dyes, W):
    return -np.log10((10 ** -(conc @ dyes)) @ W.T)


def solve(Dp, dyes, W, c0, iters=30):
    c = c0.copy()
    for _ in range(iters):
        refl = 10 ** -(c @ dyes); S = refl @ W.T
        f = -np.log10(S) - Dp
        J = np.einsum("xw,nw,kw->nxk", W, refl, dyes) / S[..., None]
        c = c - np.linalg.solve(J, f[..., None])[..., 0]
    return c, float(np.abs(f).max())


def main(table, out=DATA):
    W = status_weights(table)
    sha = hashlib.sha256(open(table, "rb").read()).hexdigest()[:16]
    rng = np.random.default_rng(0)
    for paper in ("endura", "edge"):
        dyes = np.stack([np.interp(WL, *(lambda d: (d["wavelength_nm"], d["diffuse_density"]))(read_csv(f"{paper}_dye_{n}.csv")))
                         for n in ("cyan", "magenta", "yellow")])
        p = read_csv(f"{paper}_characteristic.csv")
        D = np.stack([p[f"density_{l}"] for l in ("red", "green", "blue")])
        lo, hi = D.min(1), D.max(1)
        peaks = [WL[np.argmax(d)] for d in dyes]
        A = np.stack([[np.interp(pk, WL, dyes[k]) for k in range(3)] for pk in peaks])
        tr = lo + rng.random((20000, 3)) * (hi - lo); te = lo + rng.random((20000, 3)) * (hi - lo)
        ctr, r1 = solve(tr, dyes, W, tr @ np.linalg.inv(A).T); cte, r2 = solve(te, dyes, W, te @ np.linalg.inv(A).T)
        coef, *_ = np.linalg.lstsq(features(tr), ctr, rcond=None)
        err = np.abs(status_density(features(te) @ coef, dyes, W) - te)
        old = np.abs(status_density(te @ np.linalg.inv(A).T, dyes, W) - te)
        lines = [f"# Map from Status A print densities (R, G, B) to dye amounts (cyan, magenta, yellow) for {paper} paper:",
                 "# dye amount = sum over terms of coefficient x D_R^a D_G^b D_B^c (exponents a b c). Fitted by tools/statusa_map.py",
                 "# from ANSI/ISO 5-3-1995 (ANSI/NAPM IT2.18-1996) Table 3, Status A spectral products, and Kodak's dye spectra",
                 f"# (data/{paper}_dye_*.csv); densities {lo.round(3).tolist()} to {hi.round(3).tolist()}. The table itself is not",
                 f"# included. Check on 20,000 held-out triples: Status A error max {err.max():.4f}, p99 {np.percentile(err, 99):.4f}",
                 f"# (exact solve residual {max(r1, r2):.0e}; reading the dyes at their peaks instead: max {old.max():.3f}).",
                 f"# Local table file sha256 {sha}.",
                 "a,b,c,cyan,magenta,yellow"]
        for t, row in zip(terms(), coef):
            e = [t.count(0), t.count(1), t.count(2)]
            lines.append(",".join(str(x) for x in e) + "," + ",".join(f"{v:.10g}" for v in row))
        with open(os.path.join(out, f"{paper}_statusA_map.csv"), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
        print(f"{paper}: held-out Status A error max {err.max():.4f} p99 {np.percentile(err, 99):.4f}; peak-reading max {old.max():.3f}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else DATA)
