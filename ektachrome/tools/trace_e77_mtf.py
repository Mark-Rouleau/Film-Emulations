#!/usr/bin/env python3
"""trace_e77_mtf.py 0.1 (2026-12-20) - pixel-traces a Modulation Transfer Curve from a page scan of Kodak's E-77
"Kodak Color Films" (December 1977) and writes data/<film>_mtf.csv.

  python3 -I tools/trace_e77_mtf.py SCAN_FOLDER            (SCAN_FOLDER holds E-77_38.jpg and E-77_53.jpg)

Kodak's scans are not in the repository (Mark's copy, ~150 dpi); this tool is the record of how the traces were made.
Method (the K25 lesson, kodachrome/tools/trace_e55_mtf.py: E-55 was once calibrated on a misplaced "150" label, 20 % low):
  - no label is used. Gridlines are found as long dark rows / columns and given values by their spacing pattern alone
    (frequency 1, 5, 10, 20, 50, 100, 200, 400; response 2, 3, 5, 7, 10, 20, 30, 50, 70, 100, 150 - each pattern fits one set of
    values only). The top frame (labeled 150) is reported but never used: on DS-14 it reads 144 %.
  - axes fitted with a page tilt (x = a + b log f + t (y - 900); y = a' + b' log R + t' (x - 450)) on gridline centroids
    along their length, dropping samples > 1.2 px off (curve crossings); residuals printed.
  - the curve is followed column by column from its low right-hand end, skipping pixels within 2 px of any detected
    gridline (at its measured place) and the chart's text box; strokes > 5 px tall (text, ticks) dropped.
  - values at fixed frequencies: a log-log line over +-0.05 decade, or a quadratic over +-0.09 / 0.14 decade where the
    curve runs on a gridline (fewer than 6 points); points > 6 % from a running median dropped first.
Checked 2026-12-20: on E-77's Kodachrome 25 / 64 pages the traces are 0.96 / 0.955 (median) of the corrected vector-read E-55
curves, matching at 50 c/mm - a drawing difference in the hump, not a constant (misread) factor.
"""
import os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(os.path.dirname(HERE), "data")
FV = [1, 5, 10, 20, 50, 100, 200, 400]; RV = [2, 3, 5, 7, 10, 20, 30, 50, 70, 100, 150]
PAGES = {   # film: (page, chart box x0 y0 x1 y1, text box to skip, header, frequencies written)
    "ektachrome64_1977": (38, (195, 742, 612, 1045), (438, 740, 612, 823),
        "Kodak E-77 (December 1977), DS-14, KODAK EKTACHROME 64 Professional Film (Daylight), EPR: Modulation Transfer Curve "
        "(exposure daylight, process E-6, densitometry visual)", [1.5, 2, 3, 5, 7, 10, 15, 20, 30, 40, 50, 60, 70, 80]),
    "kodachrome64_1977": (53, (172, 776, 580, 1084), (376, 778, 580, 830),
        "Kodak E-77 (December 1977), DS-29, KODACHROME 64 Film (Daylight), KR: Modulation Transfer Curve (illuminant daylight, "
        "process K-14)", [2, 3, 5, 7, 10, 15, 20, 30, 40, 50, 60, 70]),
}


def _lines(prof, minlen):
    idx = np.where(prof > minlen)[0]
    if len(idx) == 0:
        return []
    return [float(np.average(g, weights=prof[g])) for g in np.split(idx, np.where(np.diff(idx) > 2)[0] + 1)]


def _assign(pos, vals, sign):
    """Values for the gridlines from their spacing alone: the scale and anchor whose log grid hits the most lines."""
    best = None
    for s in np.arange(140, 172, 0.25):
        for anchor in pos:
            for v0 in vals:
                pred = {v: anchor + sign * s * (np.log10(v) - np.log10(v0)) for v in vals}
                m = [(p, min(vals, key=lambda v: abs(pred[v] - p))) for p in pos]
                score = sum(min(abs(pred[v] - p), 3) for p, v in m) - 3 * len(set(v for _, v in m))
                if best is None or score < best[0]:
                    best = (score, m)
    return best[1]


def trace(path, box, tbox):
    im = np.asarray(Image.open(path).convert("L")).astype(float)
    x0, y0, x1, y1 = box; C = im[y0:y1, x0:x1] < 200
    vx = _assign([x + x0 for x in _lines(C.sum(0), 0.33 * (y1 - y0))], FV, +1)
    hy = _assign([y + y0 for y in _lines(C.sum(1), 0.33 * (x1 - x0))], RV, -1)

    def cen(vert, p0, t):
        seg = 255 - (im[t, int(p0) - 3:int(p0) + 4] if vert else im[int(p0) - 3:int(p0) + 4, t])
        return None if seg.max() < 60 else int(p0) - 3 + np.sum(np.arange(7) * seg) / seg.sum()

    def rfit(rows):
        A = np.array([r[0] for r in rows]); b = np.array([r[1] for r in rows]); k = np.ones(len(b), bool)
        for _ in range(4):
            c, *_ = np.linalg.lstsq(A[k], b[k], rcond=None); r = b - A @ c; k = np.abs(r) < 1.2
        return c, float(np.sqrt(np.mean(r[k] ** 2)))
    rv = [([1, np.log10(f), y - 900], c) for p, f in vx for y in range(y0 + 5, y1 - 5, 2)
          if (c := cen(True, p, y)) is not None and abs(c - p) < 2]
    rh = [([1, np.log10(r), x - 450], c) for p, r in hy if r != 150 for x in range(x0 + 5, x1 - 5, 2)
          if (c := cen(False, p, x)) is not None and abs(c - p) < 2]
    cx, ex = rfit(rv); cy, ey = rfit(rh)
    to_val = lambda x, y: (10 ** ((x - cx[0] - cx[2] * (y - 900)) / cx[1]), 10 ** ((y - cy[0] - cy[2] * (x - 450)) / cy[1]))
    p150 = [p for p, r in hy if r == 150]
    top = to_val(300, p150[0])[1] if p150 else float("nan")
    hrows = [p for p, _ in hy]; vcols = [p for p, _ in vx]
    pts, prev, lastx = [], None, None
    for x in range(x1 - 3, x0 + 3, -1):
        if any(abs(x - p) < 1.5 for p in vcols):
            continue
        fx = to_val(x, 900)[0]
        if fx < 1.05 or fx > 150:
            continue
        ys = [y for y in np.where(im[y0:y1, x] < 150)[0] + y0
              if all(abs(y - (p + cy[2] * (x - 450))) >= 2 for p in hrows) and not (tbox[0] <= x <= tbox[2] and tbox[1] <= y <= tbox[3])]
        if not ys:
            continue
        runs = [r for r in np.split(np.array(ys), np.where(np.diff(ys) > 1)[0] + 1) if len(r) <= 5]
        if not runs:
            continue
        cents = [np.average(r, weights=255 - im[r, x]) for r in runs]
        if prev is None:
            ok = [c for c in cents if 5 < to_val(x, c)[1] < 15]
            if not ok:
                continue
            c = ok[0]
        else:
            c = min(cents, key=lambda v: abs(v - prev))
            if abs(c - prev) > 3 + 2.5 * (lastx - x):
                continue
        pts.append((x, c)); prev, lastx = c, x
    pts = np.array(pts[::-1]); f, R = to_val(pts[:, 0], pts[:, 1])
    lf = np.log10(f)
    keep = np.array([abs(np.log10(R[i]) - np.median(np.log10(R[np.abs(lf - lf[i]) <= 0.06]))) < 0.025 for i in range(len(f))])
    return dict(f=f[keep], R=R[keep], dropped=int((~keep).sum()), scale=(cx[1], cy[1]), tilt=(cx[2], cy[2]), resid=(ex, ey), top=top)


def value_at(T, fq):
    lf, lr = np.log10(T["f"]), np.log10(T["R"])
    for w, deg in ((0.05, 1), (0.09, 2), (0.14, 2)):
        k = np.abs(lf - np.log10(fq)) <= w
        if k.sum() >= 6 and lf[k].min() < np.log10(fq) < lf[k].max():
            return float(10 ** np.polyval(np.polyfit(lf[k], lr[k], deg), np.log10(fq))), w
    return float("nan"), None


def main(folder):
    for film, (page, box, tbox, head, grid) in PAGES.items():
        T = trace(os.path.join(folder, f"E-77_{page:02d}.jpg"), box, tbox)
        vals = [value_at(T, fq) for fq in grid]
        note = (f"pixel-traced (tools/trace_e77_mtf.py 0.1) from a ~150 dpi scan, E-77_{page:02d}.jpg: gridlines matched by spacing, "
                f"{T['scale'][0]:.1f} / {-T['scale'][1]:.1f} px per decade, tilt {T['tilt'][0]:+.4f} px/row / {T['tilt'][1]:+.4f} px/col, "
                f"residuals {T['resid'][0]:.2f} / {T['resid'][1]:.2f} px; top frame (labeled 150) reads {T['top']:.0f} % and is not used; "
                f"curve {T['f'][0]:.1f}-{T['f'][-1]:.1f} c/mm, {T['dropped']} outlier points dropped")
        filled = [str(fq) for fq, (v, w) in zip(grid, vals) if w and w > 0.05]
        with open(os.path.join(DATA, f"{film}_mtf.csv"), "w", newline="\n") as fh:
            fh.write(f"# {head}\n# {note}\n")
            fh.write(f"# response %, one curve; a log-log line over +-0.05 decade at each frequency"
                     + (f"; {', '.join(filled)} c/mm (curve on a gridline) a quadratic over a wider window" if filled else "") + "\n")
            fh.write("cycles_per_mm,response_percent\n")
            for fq, (v, _) in zip(grid, vals):
                if np.isfinite(v):
                    fh.write(f"{fq:g},{v:.1f}\n")
        print(film, note); print("   ", ", ".join(f"{fq:g}: {v:.1f}" for fq, (v, _) in zip(grid, vals) if np.isfinite(v)))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
