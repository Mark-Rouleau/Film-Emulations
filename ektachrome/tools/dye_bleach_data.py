#!/usr/bin/env python3
"""dye_bleach_data.py 1.0 (2026-12-23, Ektachrome 1.1) - writes the dye-bleach print material's data files.

  IMG=FOLDER python tools/dye_bleach_data.py STATUS_A_TABLE.csv

From the traces of tools/tracing/trace_dye_bleach.py: data/dye_bleach_characteristic.csv, _sensitivity.csv, _dyes.csv; and, by
kodachrome/tools/statusa_map.py's method, data/dye_bleach_statusA_map.csv (the ISO table itself is not in the repository).
"""
import hashlib, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "..", "data")
sys.path[:0] = [os.path.join(HERE, "tracing"), os.path.join(HERE, "..", "..", "kodachrome", "tools")]
import statusa_map as K
SRC = ('# Ilford, "Technical Information ILFOCHROME MICROGRAPHIC" (undated), high-resolution silver-dye bleach film; our own traces of its charts\n'
       "# (300 dpi images), checked by overlay; tools/dye_bleach_data.py, tools/tracing/trace_dye_bleach.py. The sheet is not included.\n")


def main(table):
    from trace_dye_bleach import trace
    T = trace(); WL = K.WL; at = lambda k, n, l, r: np.interp(WL, T[k][n][2], T[k][n][3], left=l, right=r)
    dyes = np.maximum([at("dyes", "cyan", T["dyes"]["cyan"][3][0], .27), at("dyes", "magenta", .28, 0), at("dyes", "yellow", .82, 0)], 0)
    sens = np.array([at("sensitivity", n, 1.17 if n == "blue" else -3., -3.) for n in ("red", "green", "blue")])
    def write(name, note, head, cols, fmt): 
        with open(os.path.join(DATA, f"dye_bleach_{name}.csv"), "w", encoding="utf-8", newline="\n") as f:
            f.write(SRC + "# " + note + "\n" + head + "\n"); np.savetxt(f, np.stack(cols, 1), fmt=fmt, delimiter=",")
    write("dyes", "Dye density by wavelength, one unit of each dye; held at the chart's edge values outside 400-700 nm.", "nm,cyan,magenta,yellow", [WL, *dyes], ["%.0f"] + ["%.4f"] * 3)
    write("sensitivity", "Relative log sensitivity of the three layers; -3 outside the chart.", "nm,red,green,blue", [WL, *sens], ["%.0f"] + ["%.4f"] * 3)
    x = np.arange(0, 3.0001, .01); D = []
    for n in "RGB":
        u, v = T["typeP_statusA"][n][2:]; d = np.minimum.accumulate(v); D.append(np.interp(x, u, d - d.min()))
    D = np.array(D)
    write("characteristic", "Type P (for transparent originals), Status A densities above the clear base against relative log exposure.", "logH,R,G,B", [x, *D], ["%.2f"] + ["%.4f"] * 3)
    W = K.status_weights(table); sha = hashlib.sha256(open(table, "rb").read()).hexdigest()[:16]; rng = np.random.default_rng(0); hi = D.max(1)
    A = np.stack([[np.interp(WL[np.argmax(d)], WL, dyes[k]) for k in range(3)] for d in dyes]); inv = np.linalg.inv(A).T
    lo = -.05; c, r = [], []                       # random triples a print can hold: amounts not negative
    for n in (20000, 20000):
        q = lo + rng.random((n, 3)) * (hi * 1.02 - lo); s, e = K.solve(q, dyes, W, q @ inv); c.append((q, s)); r.append(e)
    coef = np.linalg.lstsq(K.features(c[0][0]), c[0][1], rcond=None)[0]; err = np.abs(K.status_density(K.features(c[1][0]) @ coef, dyes, W) - c[1][0])
    print(f"Newton residual {max(r):.1e}; fitted map on held-out densities: max {err.max():.4f}, median {np.median(err):.5f}; top densities {hi.round(2)}")
    names = ["1" if not t else "*".join("RGB"[i] for i in t) for t in K.terms()]
    with open(os.path.join(DATA, "dye_bleach_statusA_map.csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# Dye-bleach print material: Status A transmission densities (D_R, D_G, D_B) -> dye amounts (cyan, magenta, yellow) for data/dye_bleach_dyes.csv.\n"
                f"# Polynomial of degree {K.DEGREE} fitted by tools/dye_bleach_data.py through ANSI/ISO 5-3-1995 Table 3 (local table sha256 {sha}..., not included).\n"
                f"# Held-out error: max {err.max():.4f}, median {np.median(err):.5f} density.\nterm,cyan,magenta,yellow\n")
        for n, row in zip(names, coef): f.write(f"{n},{row[0]:.10g},{row[1]:.10g},{row[2]:.10g}\n")


if __name__ == "__main__":
    main(sys.argv[1])
