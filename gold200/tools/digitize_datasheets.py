#!/usr/bin/env python3
"""digitize_datasheets.py E7022.pdf E4070.pdf [E7020.pdf] [OUT_DIR] - turn the curves in Kodak's own data sheets into CSV traces.

The PDFs are not part of this repository (they are Kodak's publications); download them from Kodak:
  E-7022  KODAK GOLD 200 Film, technical data, revised 06-23 (Kodak Alaris)
  E-4070  KODAK PROFESSIONAL ENDURA Premier Paper, technical data, revised 3-13 (Eastman Kodak Company)
  E-7020  KODAK EKTACOLOR EDGE Paper, technical data, revised 12-17 (Kodak Alaris) - optional (1.1)
All draw their curves as vector paths, so the traces are read from the path coordinates themselves (no
pixel tracing). Each chart is calibrated from its own tick marks; the tick coordinates are listed below.
Output: data/*.csv (wavelength or log exposure, value), with the source in each file's header.
Requires: numpy, pymupdf.

Revision history
  1.0  2026-11-26  first version (Gold 200 0.1.0). Kept as old/tools/digitize_datasheets_1.0.py.
  1.1  2026-11-27  optional third PDF, E-7020 (EDGE paper) -> data/edge_*.csv (Gold 200 0.7.0). Gold 200 and Endura
                   traces unchanged (byte-identical to 1.0's).
"""
import sys, os
import numpy as np
import pymupdf

def polylines(page):
    """{drawing index: (N,2) points}, Bezier segments sampled at 8 steps."""
    out = {}
    for i, d in enumerate(page.get_drawings()):
        pts = []
        for it in d["items"]:
            if it[0] == "l":
                a, b = it[1], it[2]
                if not pts: pts.append((a.x, a.y))
                pts.append((b.x, b.y))
            elif it[0] == "c":
                p0, c1, c2, p3 = it[1:5]
                if not pts: pts.append((p0.x, p0.y))
                for t in np.linspace(0, 1, 9)[1:]:
                    m = 1 - t
                    pts.append((m**3*p0.x + 3*m*m*t*c1.x + 3*m*t*t*c2.x + t**3*p3.x,
                                m**3*p0.y + 3*m*m*t*c1.y + 3*m*t*t*c2.y + t**3*p3.y))
            else:
                pts = []; break
        if len(pts) >= 2: out[i] = np.array(pts)
    return out

def chained(P, ids):
    """Join drawing paths that continue one another (the sensitivity curves are drawn in pieces)."""
    return np.vstack([P[ids[0]]] + [P[i][1:] for i in ids[1:]])

def axis(p0, v0, p1, v1):
    """page coordinate -> value, from two ticks."""
    return lambda p: v0 + (np.asarray(p) - p0) * (v1 - v0) / (p1 - p0)

def resample(x, y, step, lo=None, hi=None):
    o = np.argsort(x); x, y = x[o], y[o]
    keep = np.r_[True, np.diff(x) > 1e-6]; x, y = x[keep], y[keep]
    lo = np.ceil((x[0] if lo is None else lo) / step - 1e-9) * step
    hi = np.floor((x[-1] if hi is None else hi) / step + 1e-9) * step
    g = np.round(np.arange(lo, hi + step / 2, step), 4)
    return g, np.interp(g, x, y)

def save(path, header, cols, rows):
    with open(path, "w", newline="\n") as f:
        for h in header: f.write(f"# {h}\n")
        f.write(",".join(cols) + "\n")
        for r in zip(*rows): f.write(",".join(f"{v:.4f}" for v in r) + "\n")

GOLD = "Kodak publication E-7022, KODAK GOLD 200 Film, revised 06-23; read from the PDF's vector paths by tools/digitize_datasheets.py"
EDGE = "Kodak publication E-7020, KODAK EKTACOLOR EDGE Paper, revised 12-17; read from the PDF's vector paths by tools/digitize_datasheets.py"
ENDURA = "Kodak publication E-4070, KODAK PROFESSIONAL ENDURA Premier Paper, revised 3-13; read from the PDF's vector paths by tools/digitize_datasheets.py"

def main():
    gold_pdf, endura_pdf = sys.argv[1], sys.argv[2]
    rest = sys.argv[3:]
    edge_pdf = rest.pop(0) if rest and rest[0].lower().endswith(".pdf") else None
    out = rest[0] if rest else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
    os.makedirs(out, exist_ok=True)

    # ---------------- Gold 200, page 4
    P = polylines(pymupdf.open(gold_pdf)[3])
    # characteristic curves: ticks logH -2 @ x127.8, 0 @ x220.1; density 1.0 @ y210.3, 3.0 @ y118.1
    lx, dy = axis(127.8, -2.0, 220.1, 0.0), axis(210.3, 1.0, 118.1, 3.0)
    cols, rows = ["log_exposure_lux_s"], []
    for ch, pid in (("blue", 36), ("green", 37), ("red", 38)):
        g, v = resample(lx(P[pid][:, 0]), dy(P[pid][:, 1]), 0.05)
        rows.append(v); cols.append(f"density_{ch}")
    save(os.path.join(out, "gold200_characteristic.csv"),
         [GOLD, "Characteristic curves: daylight exposure, Process C-41, Status M densitometry, Log H Ref -1.14.",
          "Densities include the film's minimum density (base + fog + orange mask)."], cols, [g] + rows)
    # spectral sensitivity: wavelength 250 @ x74.9, 750 @ x275.4; log sensitivity 0 @ y469.4, 4 @ y317.9
    wx, sy = axis(74.9, 250, 275.4, 750), axis(469.4, 0.0, 317.9, 4.0)
    layers = {"yellow_forming": [range(68, 82)], "magenta_forming": [range(82, 104)],
              "cyan_forming": [range(104, 112), range(112, 133)]}
    for name, parts in layers.items():
        xs, ys = [], []
        for r in parts:
            s = chained(P, list(r)); xs.append(wx(s[:, 0])); ys.append(sy(s[:, 1]))
        x, y = np.concatenate(xs), np.concatenate(ys)
        g, v = resample(x, y, 5.0)
        save(os.path.join(out, f"gold200_sensitivity_{name}.csv"),
             [GOLD, f"Spectral sensitivity, {name.replace('_', '-')} layer: log10 of 1 / exposure (erg/cm2) for density 0.2 above D-min;",
              "daylight, effective exposure 1/50 s, Status M. The chart's floor is 0.0: values at 0.0 are 'below the chart', not measured zeros."],
             ["wavelength_nm", "log_sensitivity"], [g, np.maximum(v, 0.0)])
    # spectral dye density: wavelength 500 @ x418.5, 600 @ x480.0; density 0.5 @ y202.9, 2.0 @ y92.3
    wx, dy = axis(418.5, 500, 480.0, 600), axis(202.9, 0.5, 92.3, 2.0)
    for name, pid in (("midscale_neutral", 138), ("minimum_density", 139)):
        g, v = resample(wx(P[pid][:, 0]), dy(P[pid][:, 1]), 5.0, 400, 700)
        save(os.path.join(out, f"gold200_dye_{name}.csv"),
             [GOLD, f"Spectral dye density: {name.replace('_', ' ')} (diffuse spectral density, typical midscale neutral subject and D-min)."],
             ["wavelength_nm", "diffuse_density"], [g, v])

    # ---------------- Endura Premier, pages 4 and 5
    pg = pymupdf.open(endura_pdf)
    P = polylines(pg[3])
    lx, dy = axis(426.2, -2.0, 487.7, -1.0), axis(195.7, 1.0, 134.1, 2.0)
    cols, rows = ["log_exposure_lux_s"], []
    for ch, pid in (("blue", 10), ("green", 9), ("red", 8)):
        g, v = resample(lx(P[pid][:, 0]), dy(P[pid][:, 1]), 0.025)
        rows.append(v); cols.append(f"density_{ch}")
    save(os.path.join(out, "endura_characteristic.csv"),
         [ENDURA, "Characteristic curves: exposure 0.5 s, Process RA-4 35 C 45 s, Status A densitometry (reflection)."], cols, [g] + rows)
    wx, sy = axis(350.6, 250, 551.1, 750), axis(391.5, 0.0, 353.6, 1.0)
    for name, pid in (("yellow_forming", 15), ("magenta_forming", 16), ("cyan_forming", 17)):
        g, v = resample(wx(P[pid][:, 0]), sy(P[pid][:, 1]), 5.0)
        save(os.path.join(out, f"endura_sensitivity_{name}.csv"),
             [ENDURA, f"Spectral sensitivity, {name.replace('_', '-')} layer: log10 of 1 / exposure (erg/cm2); effective exposure 0.5 s, RA-4.",
              "Kodak gives no density criterion on this chart; only relative values between wavelengths are used."],
             ["wavelength_nm", "log_sensitivity"], [g, v])
    P = polylines(pg[4])
    wx, dy = axis(138.4, 500, 199.8, 600), axis(234.0, 0.5, 123.5, 2.0)
    dyes = {}
    for pid in (26, 27, 28):
        g, v = resample(wx(P[pid][:, 0]), dy(P[pid][:, 1]), 5.0, 400, 700)
        dyes[float(g[np.argmax(v)])] = v
    for (pk, v), name in zip(sorted(dyes.items()), ("yellow", "magenta", "cyan")):
        save(os.path.join(out, f"endura_dye_{name}.csv"),
             [ENDURA, f"Spectral dye density, {name} dye, normalized by Kodak to a peak of 1.0 (peak at {pk:.0f} nm), Process RA-4."],
             ["wavelength_nm", "diffuse_density"], [g, v])
    if edge_pdf:
        edge(edge_pdf, out)
    print("traces written to", os.path.abspath(out))


def edge(pdf, out):
    """EDGE paper (1.1): characteristic and dye curves on page 3, spectral sensitivity on page 4."""
    pg = pymupdf.open(pdf)
    P = polylines(pg[2])
    # characteristic curves: ticks logE -3 @ x405.6, 0 @ x518.0; density 0 @ y269.3, 4 @ y87.0 (chart frame; the
    # 1.0 / 2.0 / 3.0 labels sit at 45.6 pt spacing, as the frame gives). Each curve is drawn in pieces: drawings
    # 3-17 red, 30-42 blue, 43-54 green (end densities 2.27 / 2.15 / 2.36 next to Kodak's R / B / G labels).
    lx, dy = axis(405.6, -3.0, 518.0, 0.0), axis(269.3, 0.0, 87.0, 4.0)
    pieces = {"blue": range(30, 43), "green": range(43, 55), "red": range(3, 18)}
    cols, rows = ["log_exposure_lux_s"], []
    for ch in ("blue", "green", "red"):
        s = chained(P, [i for i in pieces[ch] if i in P])
        g, v = resample(lx(s[:, 0]), dy(s[:, 1]), 0.025, -3.1, 0.0)
        rows.append(v); cols.append(f"density_{ch}")
    save(os.path.join(out, "edge_characteristic.csv"),
         [EDGE, "Characteristic curves: Process RA-4 38 C 45 s, Status A densitometry (reflection)."], cols, [g] + rows)
    # spectral dye density: wavelength 400 @ x367.3, 600 @ x490.3; density 0 @ y515.0, 2.0 @ y367.5
    wx, dd = axis(367.3, 400, 490.3, 600), axis(515.0, 0.0, 367.5, 2.0)
    dyes = {}
    for pid in (70, 71, 72):
        g, v = resample(wx(P[pid][:, 0]), dd(P[pid][:, 1]), 5.0, 400, 700)
        dyes[float(g[np.argmax(v)])] = v
    for (pk, v), name in zip(sorted(dyes.items()), ("yellow", "magenta", "cyan")):
        save(os.path.join(out, f"edge_dye_{name}.csv"),
             [EDGE, f"Spectral dye density, {name} dye, drawn by Kodak to a peak of about 1.0 (peak at {pk:.0f} nm), Process RA-4."],
             ["wavelength_nm", "diffuse_density"], [g, v])
    # spectral sensitivity, page 4: wavelength 250 @ x73.6, 750 @ x274.1; log sensitivity 0 @ y176.8, 2 @ y101.1
    P = polylines(pg[3])
    wx, sy = axis(73.6, 250, 274.1, 750), axis(176.8, 0.0, 101.1, 2.0)
    for name, pid in (("yellow_forming", 26), ("magenta_forming", 27), ("cyan_forming", 28)):
        g, v = resample(wx(P[pid][:, 0]), sy(P[pid][:, 1]), 5.0)
        save(os.path.join(out, f"edge_sensitivity_{name}.csv"),
             [EDGE, f"Spectral sensitivity, {name.replace('_', '-')} layer: log10 of 1 / exposure (erg/cm2), Process RA-4.",
              "Kodak gives no density criterion on this chart; only relative values between wavelengths are used (not used by model.py)."],
             ["wavelength_nm", "log_sensitivity"], [g, v])

if __name__ == "__main__":
    main()
