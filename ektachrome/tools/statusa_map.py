#!/usr/bin/env python3
"""statusa_map.py ISO_TABLE.csv [OUT_DIR] - fit, per film (EKTACHROME 64 of 1977 and EKTACHROME E100), the map from
Status A slide densities to dye amounts, for src/model.py.

Same method as kodachrome/tools/statusa_map.py 1.0 (whose status_weights / solve / features this imports): Kodak's
characteristic curves are ISO Status A transmission densities; for each film this solves, on 20,000 random density
triples inside the film's Status A range, the dye amounts (cyan, magenta, yellow) that reproduce them exactly through
the ANSI/ISO 5-3-1995 Table 3 Status A spectral products with the film's dye spectra (data/<film>_dyes.csv, our own
traces), checks on 20,000 more, and fits a degree-4 polynomial per dye. Only the coefficients are written
(data/<film>_statusA_map.csv); the standard's table is not part of this repository.

Revision history
  0.1  2026-12-20  first version.
"""
import hashlib, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "..", "data")
sys.path.insert(0, os.path.join(HERE, "..", "..", "kodachrome", "tools"))
import statusa_map as K                                  # kodachrome/tools/statusa_map.py 1.0
WL = K.WL
FILMS = {"ektachrome64_1977": "EKTACHROME 64 Professional (1977, E-77 DS-14)", "e100": "EKTACHROME E100 (E-4000, 2018)"}


def csv(path):
    rows = [l.strip().split(",") for l in open(path, encoding="utf-8") if not l.startswith("#")]
    return rows[0], np.array(rows[1:], float)


def film_data(film):
    h, a = csv(os.path.join(DATA, f"{film}_dyes.csv"))
    dyes = np.array([np.interp(WL, a[:, 0], a[:, h.index(k)]) for k in K.DYES])
    h, c = csv(os.path.join(DATA, f"{film}_characteristic.csv"))
    D = c[:, 1:4].T
    return dyes, D.min(1), D.max(1)


def main(table, out=DATA):
    W = K.status_weights(table)
    sha = hashlib.sha256(open(table, "rb").read()).hexdigest()[:16]
    rng = np.random.default_rng(0)
    for film, title in FILMS.items():
        dyes, lo, hi = film_data(film)
        peaks = [WL[np.argmax(d)] for d in dyes]
        A = np.stack([[np.interp(pk, WL, dyes[k]) for k in range(3)] for pk in peaks])
        tr = lo + rng.random((20000, 3)) * (hi - lo); te = lo + rng.random((20000, 3)) * (hi - lo)
        ctr, r1 = K.solve(tr, dyes, W, tr @ np.linalg.inv(A).T); cte, r2 = K.solve(te, dyes, W, te @ np.linalg.inv(A).T)
        coef, *_ = np.linalg.lstsq(K.features(tr), ctr, rcond=None)
        err = np.abs(K.status_density(K.features(te) @ coef, dyes, W) - te)
        print(f"{film}: Newton residual {max(r1, r2):.1e}; fitted map on held-out densities: max {err.max():.4f}, "
              f"p99 {np.percentile(err, 99):.4f}, median {np.median(err):.5f}; range R/G/B {lo.round(2)}-{hi.round(2)}")
        names = ["1" if not t else "*".join("RGB"[i] for i in t) for t in K.terms()]
        with open(os.path.join(out, f"{film}_statusA_map.csv"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(f"# {title}: Status A transmission densities (D_R, D_G, D_B) -> dye amounts (cyan, magenta, yellow)\n"
                     f"# for data/{film}_dyes.csv. Polynomial of degree {K.DEGREE} fitted by tools/statusa_map.py 0.1 to exact\n"
                     f"# solutions through ANSI/ISO 5-3-1995 Table 3 Status A spectral products (local table sha256 {sha}...,\n"
                     f"# not included). Held-out error: max {err.max():.4f}, median {np.median(err):.5f} density.\n"
                     "term,cyan,magenta,yellow\n")
            for n, row in zip(names, coef):
                fh.write(f"{n},{row[0]:.10g},{row[1]:.10g},{row[2]:.10g}\n")


if __name__ == "__main__":
    main(sys.argv[1], *(sys.argv[2:3]))
