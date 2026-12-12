#!/usr/bin/env python3
"""digitize_farbwelt.py FARBWELT.pdf [OUT_CSV] - Gold 200's MTF curve from Kodak publication 0087/00 "Farbwelt Film".

Kodak 0087/00 (Technische Information, KODAK GmbH Stuttgart, May 2000) covers the KODAK FARBWELT films sold in Germany
and Austria; FARBWELT 200 Klassik is Gold 200 for that market (T-Grain, DIR / DIAR couplers; edge print KODAK FB 200-6).
Its MTF chart (PDF page 6) is the only Gold 200 MTF Kodak published: E-7022 has none. The PDF is Kodak's and is not in
the repository.
The curve is one cubic Bezier in the PDF's vector paths, evaluated directly (2,001 points). Axes from the chart's own
gridlines: frequency 2 / 3 / 4 / 5 / 10 / 20 / 50 / 100 / 200 and the box edges 1 / 600 (labels checked), modulation
100 / 70 / 50 / 30 / 20 / 10 / 7 / 5 / 3 and the bottom edge 1; above the 100 % line the 10-100 decade's scale continues
(the box top is 200 %). The axis reads "Linien/mm", taken as cycles/mm: the chart is the one in Kodak's English data
sheets (1-200 c/mm, same layout), which say cycles/mm. Output: 40 points, log-spaced over the curve's range.
Requires numpy, pymupdf.

Revision history
  1.0  2026-12-12  first version (Gold 200 1.1, G200 Film Sharpness).
"""
import os, sys
import numpy as np
import pymupdf

PAGE = 5                                    # 0-based: the FARBWELT 200 Klassik page
X_TICKS = [1, 2, 3, 4, 5, 10, 20, 50, 100, 200, 600]
Y_TICKS = [100, 70, 50, 30, 20, 10, 7, 5, 3, 1]

def chart(page):
    words = page.get_text("words"); dr = page.get_drawings()
    fz = [w for w in words if w[4].startswith("FREQUENZ")][0]
    grid = [g for g in dr if g["type"] == "s" and g.get("color") == (1.0, 1.0, 1.0) and len(g["items"]) >= 10
            and g["rect"].y1 < fz[1] and fz[1] - g["rect"].y1 < 40][0]
    r = grid["rect"]
    curve = [g for g in dr if g["type"] == "s" and g.get("color") and g["color"][0] > 0.9 and g["color"][1] < 0.2
             and g["rect"].intersects(r)]
    assert len(curve) == 1 and [it[0] for it in curve[0]["items"]] == ["c"], "expected one red cubic Bezier"
    vx = sorted({round(it[1].x, 2) for it in grid["items"] if it[0] == "l" and abs(it[1].x - it[2].x) < 0.01})
    hy = sorted({round(it[1].y, 2) for it in grid["items"] if it[0] == "l" and abs(it[1].y - it[2].y) < 0.01})
    xp = [r.x0] + vx + [r.x1]; yp = hy + [r.y1]
    assert len(xp) == len(X_TICKS) and len(yp) == len(Y_TICKS), (len(xp), len(yp))
    # tick labels sit at the gridlines they name
    lab = {w[4]: (w[0] + w[2]) / 2 for w in words if w[1] > r.y1 - 2 and w[3] < fz[1] + 1 and w[4].isdigit()}
    assert all(abs(lab[str(v)] - x) < 1.5 for v, x in zip(X_TICKS[1:-1], vx)), "x labels off their gridlines"
    return curve[0]["items"][0], xp, yp

def trace(pdf):
    (_, *pts), xp, yp = chart(pymupdf.open(pdf)[PAGE])
    P = [np.array([p.x, p.y]) for p in pts]
    t = np.linspace(0, 1, 2001)[:, None]
    B = (1 - t) ** 3 * P[0] + 3 * (1 - t) ** 2 * t * P[1] + 3 * (1 - t) * t ** 2 * P[2] + t ** 3 * P[3]
    f = 10 ** np.interp(B[:, 0], xp, np.log10(X_TICKS))
    dec = yp[5] - yp[0]                       # points per decade, 100 % to 10 %
    m = np.where(B[:, 1] >= yp[0], np.interp(B[:, 1], yp, np.log10(Y_TICKS)), 2 + (yp[0] - B[:, 1]) / dec)
    o = np.argsort(f)
    return f[o], 10 ** m[o]

def main(pdf, out):
    f, m = trace(pdf)
    q = np.exp(np.linspace(np.log(f.min()), np.log(f.max()), 40))
    v = np.interp(q, f, m)
    with open(out, "w", newline="\n") as fh:
        fh.write("# Kodak publication 0087/00, KODAK FARBWELT Film (Technische Information, May 2000): KODAK FARBWELT 200 Klassik "
                 "(Gold 200 for Germany / Austria); read from the PDF's vector path by tools/digitize_farbwelt.py\n"
                 "# Modulation transfer: daylight exposure, Process C-41, diffuse visual densitometry. Axis \"Linien/mm\" read as "
                 "cycles/mm (Kodak's English sheets, same chart).\n"
                 "# cycles_per_mm,response_percent\n")
        for a, b in zip(q, v):
            fh.write(f"{a:.3f},{b:.3f}\n")
    return out

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    print(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "..", "data", "farbwelt200_mtf.csv")))
