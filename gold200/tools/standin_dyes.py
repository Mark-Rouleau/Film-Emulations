#!/usr/bin/env python3
"""standin_dyes.py VISION3_250D.pdf ISO_TABLE.csv [OUT_DIR] - stand-in dye spectra for the Gold 200 negative (Gold 200 0.12.0).

Kodak's still-film data sheets, Gold 200's included (E-7022), give the processed film's spectral density only as a
midscale neutral and the minimum density. Kodak's motion-picture sheets give each dye separately. This tool:

1. Reads the cyan, magenta and yellow dye curves (peak-normalized), the midscale neutral and the minimum density from
   the vector paths of Kodak's KODAK VISION3 250D Color Negative Film 5207/7207 brochure (page 3, "Spectral Dye
   Density Curves"; Mark's copy, PDF dated 2025-09-23). The chart is calibrated from its own grid lines (400-800 nm,
   -0.2 to 1.8 density). The PDF is not part of this repository; download it from Kodak.
   -> data/vision3_250d_dyes.csv
2. Fits Gold 200's own midscale neutral minus its minimum density (data/gold200_dye_*.csv, 400-700 nm) with the three
   VISION3 dyes, each scaled and shifted in wavelength. Control: VISION3's own neutral minus its minimum density is
   the sum of its dyes within 0.002 density rms (Kodak's dye curves are the processed film's net per-layer densities).
   -> data/gold200_standin_dyes.csv (the shifted, peak-normalized dyes on model.py's wavelength grid)
3. For each point of Gold 200's characteristic curves (held non-decreasing, as model.py 1.2+), solves the three dye
   amounts for which the negative's spectrum (Gold's minimum density + amounts x stand-in dyes) reads Kodak's curve in
   Status M. Status M uses the spectral products of ANSI/ISO 5-3-1995 (ANSI/NAPM IT2.18-1996) Table 4, read from a
   local copy of the table (same format as tools/statusa_map.py); the table is not part of this repository.
   -> data/gold200_layer_dye_amounts.csv
Requires: numpy, scipy, pymupdf.

Revision history
  1.0  2026-11-28  first version (Gold 200 0.12.0).
"""
import hashlib, os, sys
import numpy as np
import pymupdf
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import model as M
from statusa_map import status_weights

WL = M.WL
COLORS = {"yellow": (0.23, 0.35, 0.66), "magenta": (0.41, 0.74, 0.27), "cyan": (0.88, 0.16, 0.15)}


def _pts(d):
    out = []
    for it in d["items"]:
        if it[0] == "l":
            out += [(it[1].x, it[1].y), (it[2].x, it[2].y)]
        elif it[0] == "c":
            out += [(it[1].x, it[1].y), (it[4].x, it[4].y)]
    return np.array(out)


def read_vision3(pdf):
    page = pymupdf.open(pdf)[2]
    D = page.get_drawings()
    # the chart: a 1 pt rectangle ~120 pt wide whose grid (12 hairlines) lies inside it
    frame = [d for d in D if d["items"] and d["items"][0][0] == "re" and 110 < d["rect"].width < 130 and (d.get("width") or 0) >= 0.9]
    assert len(frame) == 1, "chart frame not found"
    F = frame[0]["rect"]
    F = pymupdf.Rect(F.x0 - 1, F.y0 - 1, F.x1 + 1, F.y1 + 1)                    # grid lines overshoot the frame by < 0.3 pt
    F0 = frame[0]["rect"]
    grid = [d for d in D if len(d["items"]) == 12 and abs((d.get("width") or 0) - 0.33) < 0.05 and F.contains(d["rect"])]
    assert len(grid) == 1, "grid not found"
    lines = [(it[1], it[2]) for it in grid[0]["items"]]
    vx = sorted(a.x for a, b in lines if abs(a.x - b.x) < 0.01)               # 500, 600, 700 nm
    hy = sorted((a.y for a, b in lines if abs(a.y - b.y) < 0.01), reverse=True)   # 0.0 ... 1.6
    assert len(vx) == 3 and len(hy) == 9
    xs = np.r_[F0.x0, vx, F0.x1]; nm = np.array([400, 500, 600, 700, 800.0])
    ys = np.r_[F0.y1, hy, F0.y0]; dens = np.arange(-0.2, 1.81, 0.2)
    ax, bx = np.polyfit(xs, nm, 1); ay, by = np.polyfit(ys, dens, 1)
    calib = (np.abs(np.polyval([ax, bx], xs) - nm).max(), np.abs(np.polyval([ay, by], ys) - dens).max())
    inside = lambda d: F.contains(d["rect"]) and d["rect"].width > 5
    curves, black = {}, []
    for d in D:
        if not (d["color"] and inside(d)) or len(d["items"]) < 20:
            continue
        c = tuple(round(v, 2) for v in d["color"])
        for name, col in COLORS.items():
            if c == col:
                curves[name] = _pts(d)
        if c == (0.0, 0.0, 0.0) and d is not grid[0] and d is not frame[0]:
            black.append(_pts(d))
    dashes = [_pts(d) for d in D if d["color"] and tuple(round(v, 2) for v in d["color"]) == (0.0, 0.0, 0.0)
              and d.get("dashes") not in (None, "[] 0") and F.contains(d["rect"])]
    black.sort(key=lambda p: -len(p))
    assert len(curves) == 3 and len(black) == 2, (sorted(curves), len(black))
    hi = black[0] if np.polyval([ay, by], black[0][:, 1]).max() > np.polyval([ay, by], black[1][:, 1]).max() else black[1]
    lo = black[1] if hi is black[0] else black[0]
    curves["midscale_neutral"] = hi
    curves["minimum_density"] = np.vstack([lo] + dashes)
    out = {}
    for k, p in curves.items():
        x = np.polyval([ax, bx], p[:, 0]); y = np.polyval([ay, by], p[:, 1])
        o = np.argsort(x, kind="stable"); x, y = x[o], y[o]
        x, i = np.unique(x.round(3), return_index=True); out[k] = (x, y[i])
    return out, calib


def main(pdf, iso, out=os.path.join(HERE, "..", "data")):
    v3, calib = read_vision3(pdf)
    sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
    grid = np.arange(400, 801, 5.0)
    tab = {k: np.interp(grid, *v3[k]) for k in ("cyan", "magenta", "yellow", "midscale_neutral", "minimum_density")}
    # control: VISION3 neutral - D-min as a sum of its own dyes
    A = np.stack([tab["cyan"], tab["magenta"], tab["yellow"]], 1)
    t = tab["midscale_neutral"] - tab["minimum_density"]
    c = np.linalg.lstsq(A, t, rcond=None)[0]; ctrl = float(np.sqrt(np.mean((A @ c - t) ** 2)))
    hdr = ("# Kodak, KODAK VISION3 250D Color Negative Film 5207/7207 brochure (PDF dated 2025-09-23, sha256 %s), page 3,\n"
           "# Spectral Dye Density Curves; read from the PDF's vector paths by tools/standin_dyes.py 1.0 (chart calibrated from its\n"
           "# grid lines, worst calibration residual %.3f nm / %.4f density). Cyan, magenta, yellow dyes peak-normalized by Kodak.\n"
           "# Control: midscale neutral - minimum density = %.3f C + %.3f M + %.3f Y dyes, rms %.4f.\n" % (sha(pdf), *calib, *c, ctrl))
    with open(os.path.join(out, "vision3_250d_dyes.csv"), "w", newline="\n") as f:
        f.write(hdr + "wavelength_nm,cyan,magenta,yellow,midscale_neutral,minimum_density\n")
        for i, w in enumerate(grid):
            f.write("%.1f,%.4f,%.4f,%.4f,%.4f,%.4f\n" % (w, *(tab[k][i] for k in ("cyan", "magenta", "yellow", "midscale_neutral", "minimum_density"))))
    # fit to Gold 200
    wl = np.arange(400, 701, 5.0)
    g = lambda n: (lambda r: np.interp(wl, r["wavelength_nm"], r["diffuse_density"]))(M.read_csv(n))
    tg = g("gold200_dye_midscale_neutral.csv") - g("gold200_dye_minimum_density.csv")
    dye = lambda k, s, x: np.interp(x - s, grid, tab[k])
    f = lambda p: p[0] * dye("cyan", p[3], wl) + p[1] * dye("magenta", p[4], wl) + p[2] * dye("yellow", p[5], wl) - tg
    r = least_squares(f, [0.75, 0.74, 0.81, 0, 0, 0], bounds=([0, 0, 0, -40, -40, -40], [3, 3, 3, 40, 40, 40]))
    rms, mx = float(np.sqrt(np.mean(r.fun ** 2))), float(np.abs(r.fun).max())
    shifts = r.x[3:]
    S = np.stack([dye(k, s, WL) for k, s in zip(("cyan", "magenta", "yellow"), shifts)])   # flat beyond the data
    with open(os.path.join(out, "gold200_standin_dyes.csv"), "w", newline="\n") as fo:
        fo.write("# Stand-in dye spectra for the KODAK GOLD 200 negative: data/vision3_250d_dyes.csv (Kodak's VISION3 250D dyes) shifted\n"
                 "# in wavelength by cyan %+.1f, magenta %+.1f, yellow %+.1f nm, fitted by tools/standin_dyes.py 1.0 to Gold 200's\n"
                 "# midscale neutral minus minimum density (Kodak E-7022, 400-700 nm): rms %.4f, max %.4f density (fitted amounts\n"
                 "# %.3f / %.3f / %.3f). Peak-normalized; values outside 400-800 nm held at the end values.\n"
                 % (*shifts, rms, mx, *r.x[:3]))
        fo.write("wavelength_nm,cyan,magenta,yellow\n")
        for i, w in enumerate(WL):
            fo.write("%.1f,%.4f,%.4f,%.4f\n" % (w, *S[:, i]))
    # layer dye amounts along Kodak's neutral curves (Status M)
    WM = status_weights(iso, "M")
    sm = lambda Ds: -np.log10(np.maximum((10 ** -Ds) @ WM.T, 1e-12))
    dmin = (lambda r: np.interp(WL, r["wavelength_nm"], r["diffuse_density"]))(M.read_csv("gold200_dye_minimum_density.csv"))
    cc = M.read_csv("gold200_characteristic.csv"); logH = cc["log_exposure_lux_s"]
    fD = np.maximum.accumulate(np.stack([cc[f"density_{l}"] for l in M.LAYERS]), axis=1)
    sm0 = sm(dmin); a = np.zeros(3); amts, err = [], 0.0
    for j in range(fD.shape[1]):
        tgt = fD[:, j] - fD[:, 0] + sm0
        for _ in range(40):
            base = sm(dmin + a @ S); J = np.empty((3, 3))
            for k in range(3):
                da = a.copy(); da[k] += 1e-5; J[:, k] = (sm(dmin + da @ S) - base) / 1e-5
            a = a - np.linalg.solve(J, base - tgt)
        err = max(err, float(np.abs(sm(dmin + a @ S) - tgt).max())); amts.append(a.copy())
    amts = np.maximum.accumulate(np.array(amts), axis=0)
    with open(os.path.join(out, "gold200_layer_dye_amounts.csv"), "w", newline="\n") as fo:
        fo.write("# Dye amounts (x data/gold200_standin_dyes.csv) of each KODAK GOLD 200 layer along Kodak's characteristic curves (E-7022,\n"
                 "# held non-decreasing): amounts for which Gold's minimum density + amounts x stand-in dyes reads Kodak's curve in\n"
                 "# Status M (ANSI/ISO 5-3-1995 Table 4 spectral products; local table sha256 %s, not included), measured from\n"
                 "# the toe: curve - curve at its first point + Status M of Gold's minimum density (%.3f / %.3f / %.3f; Kodak's toe\n"
                 "# %.3f / %.3f / %.3f). Worst Status M error %.4f. tools/standin_dyes.py 1.0.\n"
                 % (sha(iso), *sm0, *fD[:, 0], err))
        fo.write("log_exposure_lux_s,cyan,magenta,yellow\n")
        for j, x in enumerate(logH):
            fo.write("%.4f,%.5f,%.5f,%.5f\n" % (x, *amts[j]))
    print("calibration residual %.4f nm / %.5f density; control rms %.4f" % (*calib, ctrl))
    print("Gold fit: shifts C %+.2f M %+.2f Y %+.2f nm, rms %.4f max %.4f; Status M error %.5f" % (*shifts, rms, mx, err))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
