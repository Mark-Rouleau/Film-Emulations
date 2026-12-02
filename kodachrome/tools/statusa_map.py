"""statusa_map.py ISO_TABLE.csv [OUT_DIR] - fit, per film (Kodachrome 25 and 64), the map from Status A slide densities
to dye amounts, for src/kodak_model.py.

Kodak's E-55 characteristic curves are ISO Status A transmission densities. A densitometer reads a slide through the
Status A spectral products (ANSI/ISO 5-3-1995 = ANSI/NAPM IT2.18-1996, Table 3): for channel X,
    D_X = -log10( sum_l P_X(l) * 10 ** -D(l) / sum_l P_X(l) ),   D(l) = c * cyan(l) + m * magenta(l) + y * yellow(l)
with the film's dye spectra from Kodak (data/kodachrome_e55.json, our own traces). For each film this tool solves, on
20,000 random density triples inside the film's Status A range, the dye amounts (c, m, y) that reproduce the densities
exactly (Newton), checks on 20,000 more, and fits a polynomial in (D_R, D_G, D_B) per dye (degree DEGREE). Only the
polynomial's coefficients are written (data/kodachrome<film>_statusA_map.csv); the standard's table is not part of
this repository. Same method as gold200/tools/statusa_map.py 1.0 (there for paper by reflection).

ISO_TABLE.csv: a local transcription of Table 3 (log10 spectral products normalized to a 5.000 peak), lines
    status,channel,first_nm,slope_below_per_nm,slope_above_per_nm,v1 v2 ... (10 nm steps)
as gold200/tools/statusa_map.py reads it.

Revision history
  1.0  2026-12-02  first version (Kodachrome 2.0 work: K25 / K64 profiles from Kodak's data).
"""
import hashlib, itertools, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
WL = np.arange(380, 731, 5, dtype=float)          # gold200/model.py's grid, used by src/kodak_model.py
DEGREE = 4
DYES = ("cyan", "magenta", "yellow")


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


def solve(Dp, dyes, W, c0, iters=40):
    c = c0.copy()
    for _ in range(iters):
        tr = 10 ** -(c @ dyes); S = tr @ W.T
        f = -np.log10(S) - Dp
        J = np.einsum("xw,nw,kw->nxk", W, tr, dyes) / S[..., None]
        c = c - np.linalg.solve(J, f[..., None])[..., 0]
    return c, float(np.abs(f).max())


def film_data(film):
    f = json.load(open(os.path.join(DATA, "kodachrome_e55.json"), encoding="utf-8"))["films"][film]
    arr = lambda v: np.array([np.nan if x is None else x for x in v], float)
    wl = np.array(f["wavelength_nm"], float); dyes = []
    for k in DYES:
        y = arr(f["dye_density"][k]); ok = ~np.isnan(y); dyes.append(np.interp(WL, wl[ok], y[ok]))
    D = np.stack([arr(f["statusA"][c]) for c in "RGB"]); D = D[:, ~np.isnan(D).any(0)]
    return np.array(dyes), D.min(1), D.max(1)


def main(table, out=DATA):
    W = status_weights(table)
    sha = hashlib.sha256(open(table, "rb").read()).hexdigest()[:16]
    rng = np.random.default_rng(0)
    for film in ("25", "64"):
        dyes, lo, hi = film_data(film)
        peaks = [WL[np.argmax(d)] for d in dyes]
        A = np.stack([[np.interp(pk, WL, dyes[k]) for k in range(3)] for pk in peaks])
        tr = lo + rng.random((20000, 3)) * (hi - lo); te = lo + rng.random((20000, 3)) * (hi - lo)
        ctr, r1 = solve(tr, dyes, W, tr @ np.linalg.inv(A).T); cte, r2 = solve(te, dyes, W, te @ np.linalg.inv(A).T)
        coef, *_ = np.linalg.lstsq(features(tr), ctr, rcond=None)
        err = np.abs(status_density(features(te) @ coef, dyes, W) - te)
        print(f"K{film}: Newton residual {max(r1, r2):.1e}; fitted map on held-out densities: max {err.max():.4f}, "
              f"p99 {np.percentile(err, 99):.4f}, median {np.median(err):.5f} (density); range R/G/B {lo.round(2)}-{hi.round(2)}")
        names = ["1" if not t else "*".join("RGB"[i] for i in t) for t in terms()]
        with open(os.path.join(out, f"kodachrome{film}_statusA_map.csv"), "w", encoding="utf-8") as fh:
            fh.write(f"# Kodachrome {film}: Status A transmission densities (D_R, D_G, D_B) -> dye amounts (cyan, magenta, yellow)\n"
                     f"# for Kodak's E-55 dye spectra (data/kodachrome_e55.json). Polynomial of degree {DEGREE} fitted by\n"
                     f"# tools/statusa_map.py 1.0 to exact solutions through ANSI/ISO 5-3-1995 Table 3 Status A spectral products\n"
                     f"# (local table sha256 {sha}..., not included). Held-out error: max {err.max():.4f}, median {np.median(err):.5f} density.\n"
                     "term,cyan,magenta,yellow\n")
            for n, row in zip(names, coef):
                fh.write(f"{n},{row[0]:.10g},{row[1]:.10g},{row[2]:.10g}\n")


if __name__ == "__main__":
    main(sys.argv[1], *(sys.argv[2:3]))
