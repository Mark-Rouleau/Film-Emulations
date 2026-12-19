#!/usr/bin/env python3
"""trace_e55_mtf.py 1.0 - Kodak E-55's modulation-transfer curves for Kodachrome 25, 64 and 200, read from the PDF's vector paths.

Usage: trace_e55_mtf.py E-55.pdf [--write]   (Kodak E-55, June 2009; the PDF is not in the repository - Kodak's publication)
  Prints the response (%) at the cycles/mm grid of data/kodachrome_e55.json and compares it with the stored values;
  --write stores them (mtf_percent of films "25", "64" and "200"; points outside the drawn curve stay null).
Requires PyMuPDF (pip install pymupdf) and numpy.

Why 1.0 (2026-12-19): the MTF values first stored (2.3, with the other E-55 traces) were about 20 % low at every frequency.
Their axis was most likely calibrated on the response labels; the "150" label is printed at the top of the frame, about 7 pt
above where 150 % falls on the grid, which puts 100 % 0.108 log10 too high on the page. This tool calibrates on the drawn
gridlines instead:
  - K25 page (page 3): the chart's 9 horizontal gridlines (100, 70, 50, 30, 20, 10, 7, 5, 3 %) and 9 vertical gridlines
    (2, 3, 4, 5, 10, 20, 50, 100, 200 cycles/mm); a straight line in log10 through each set (max residual under 0.008).
  - K64 and K200 pages (pages 4, 5): their vertical gridlines; of their horizontal gridlines only the 10 % line is a
    separate path, so the K25 page's horizontal lines are shifted by the offset of the axis labels between the pages
    (median of the 1, 10, 20, 50 labels); the shifted 10 % line must fall on the drawn one within 0.05 pt (asserted).
  - Kodachrome 200 (not used by any shipped file): Kodak's PDF draws the same curve as for K64 (equal within 0.01 %).
  - The curve is the chart's only path with more than 6 points; its line and curve end points are read and interpolated
    on log frequency (cubic segments by their end points; the stored grid is 3-70 cycles/mm).
Result: the two Kodak documents (E-55 2009, and the December 1977 data sheets DS-26 / DS-29, private scans) agree, e.g.
K25 at 20 cycles/mm 106 % (1977: 107 %), K64 90 % (1977: 91 %).
"""
import json, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "kodachrome_e55.json"
YV = [100, 70, 50, 30, 20, 10, 7, 5, 3]          # horizontal gridlines, top to bottom (% response)
XV = [2, 3, 4, 5, 10, 20, 50, 100, 200]          # vertical gridlines, left to right (cycles/mm)
BOX = (360, 380, 580, 560)                       # the MTF chart's area on both pages (pt)
PAGES = {"25": 2, "64": 3, "200": 4}             # 0-based page index


def _paths(page):
    H, V, curves = [], [], []
    for d in page.get_drawings():
        r = d["rect"]
        if not (BOX[0] < r.x0 < BOX[2] and BOX[1] < r.y0 < BOX[3]):
            continue
        pts = []
        for it in d["items"]:
            if it[0] == "l": pts += [it[1], it[2]]
            elif it[0] == "c": pts += [it[1], it[4]]
            elif it[0] == "re": pts += [it[1].tl, it[1].br]
        if not pts:
            continue
        xs = np.array([p.x for p in pts]); ys = np.array([p.y for p in pts])
        if np.ptp(ys) < 0.5 and np.ptp(xs) > 20: H.append(round(float(ys.mean()), 2))
        elif np.ptp(xs) < 0.5 and np.ptp(ys) > 20: V.append(round(float(xs.mean()), 2))
        elif len(pts) > 6: curves.append((xs, ys))
    return sorted(set(H)), sorted(set(V)), curves


def _labels(page):
    want = ("1", "10", "20", "50")
    return {w[4]: (w[1] + w[3]) / 2 for w in page.get_text("words") if w[4] in want and 330 < w[0] < 370}


def trace(pdf):
    import pymupdf
    doc = pymupdf.open(pdf)
    H25, V25, C25 = _paths(doc[PAGES["25"]])
    assert len(H25) == 9 and len(V25) == 9 and len(C25) == 1, (len(H25), len(V25), len(C25))
    l25 = _labels(doc[PAGES["25"]])
    charts = {"25": (H25, V25, C25)}
    for film in ("64", "200"):                    # these pages draw only the 10 % line as a separate path
        H, V, C = _paths(doc[PAGES[film]])
        assert len(V) == 9 and len(C) == 1, (film, len(V), len(C))
        lab = _labels(doc[PAGES[film]])
        dy = float(np.median([lab[k] - l25[k] for k in l25 if k in lab]))
        Hs = [h + dy for h in H25]
        assert any(abs(h - Hs[YV.index(10)]) < 0.05 for h in H), f"K{film} page: shifted 10 % line does not meet the drawn one"
        charts[film] = (Hs, V, C)
    out = {}
    for film, (H, V, C) in charts.items():
        cy = np.polyfit(H, np.log10(YV), 1); cx = np.polyfit(V, np.log10(XV), 1)
        res = max(np.abs(np.polyval(cy, H) - np.log10(YV)).max(), np.abs(np.polyval(cx, V) - np.log10(XV)).max())
        assert res < 0.01, (film, res)
        xs, ys = C[0]; o = np.argsort(xs)
        out[film] = (np.polyval(cx, xs[o]), np.polyval(cy, ys[o]))   # log10 cycles/mm, log10 %
    return out


def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    tr = trace(sys.argv[1])
    d = json.load(open(DATA, encoding="utf-8"))
    for film in ("25", "64", "200"):
        lf, lr = tr[film]; F = d["films"][film]; new = []
        for c, old in zip(F["mtf_cycles_mm"], F["mtf_percent"]):
            v = None if old is None else round(float(10 ** np.interp(np.log10(c), lf, lr)), 2)
            if v is not None and not (lf[0] <= np.log10(c) <= lf[-1]): v = None
            new.append(v)
            if v is not None: print(f"K{film} {c:4g} c/mm  {v:7.2f} %  (stored {old if old is None else round(old, 2)})")
        F["mtf_percent"] = new
    if "--write" in sys.argv:
        d["mtf_source"] = ("mtf_percent: tools/trace_e55_mtf.py 1.0 (2026-12-19), calibrated on the chart's gridlines; "
                           "the values stored before were about 20 % low (axis calibrated on the misplaced 150 % label)")
        json.dump(d, open(DATA, "w", encoding="utf-8"), indent=1)
        print("written:", DATA)


if __name__ == "__main__":
    main()
