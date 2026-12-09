"""clean_traces.py 0.3 (2026-12-08: paths for the repository - SCANS folder argument, writes ../data/dyes_1938_standard.csv
values via the JSON it writes; 0.2 / 0.1 were development versions) - turn digitize.py traces of the Technicolor Standard dye sheets
(Andreas papers, AT-165 F49, 1938-39) into 5 nm curves (the numbers in ../data/dyes_1938_standard.csv)."""
import json, os, sys, numpy as np
SCANS = sys.argv[1] if len(sys.argv) > 1 else "scans"   # folder with p-<page>.png and digitize.py's p-<page>_trace.json
WL = np.arange(400, 701, 5)
YZERO = {158: 948, 159: 948}   # 0.2: zero major line on the yellow sheets (rows at 150 dpi)
SHEETS = {"magenta_1138": 129, "magenta_0239": 103, "yellow_1138": 158, "yellow_0239": 159,
          "cyan_1138_a": 219, "cyan_1138_b": 220}
def load(p):
    c = json.load(open(os.path.join(SCANS, f"p-{p}_trace.json")))["curve"]
    x = np.array(sorted(int(k) for k in c)); y = np.array([c[str(k)] for k in x])
    # outliers: > 0.05 from a 9-point running median
    med = np.array([np.median(y[max(0, i-4):i+5]) for i in range(len(y))])
    ok = np.abs(y - med) < 0.05
    x, y = x[ok], y[ok]
    if p in (158, 159):
        # 0.2: digitize.py took the darkest row near zero, which on the yellow sheets is the curve's own flat
        # red tail; the zero major line is ~19-22 px lower (checked: '1.0' major 294 px above it; the peak then
        # reads 1.39 vs the sheet's 'reduced to 1.4 max density').
        t = json.load(open(os.path.join(SCANS, f"p-{p}_trace.json"))); xax, yax, sx = t["xaxis_px"], t["yaxis_px"], t["sx"]
        zero = YZERO[p]; off = (zero - xax) / (sx / 0.5)
        keep = x <= 575; x, y = x[keep], y[keep] + off
        # flat tail: darkest row 912-936 in each column, 580-700 nm
        from PIL import Image
        m = np.asarray(Image.open(os.path.join(SCANS, f"p-{p}.png")).convert("L")).astype(float)
        tx, ty = [], []
        for nm in range(580, 701, 5):
            c = int(round(yax + (nm - 400) * sx / 50)); col = 255 - m[912:937, c-1:c+2].mean(1)
            r = 912 + np.argmax(col); tx.append(nm); ty.append((zero - r) / (sx / 0.5))
        x = np.concatenate([x, tx]); y = np.concatenate([y, ty])
    v = np.interp(WL, x, y)        # flat beyond the last traced point
    return v, int(x.min()), int(x.max())
out = {}; info = {}
for k, p in SHEETS.items():
    v, a, b = load(p); out[k] = [round(float(t), 4) for t in v]; info[k] = (p, a, b, round(float(v.max()), 3), int(WL[v.argmax()]))
for k, i in info.items(): print(k, "page %d traced %d-%d nm, max %.3f at %d" % i)
def rms(a, b): a, b = np.array(out[a]), np.array(out[b]); return float(np.sqrt(np.mean((a-b)**2)))
print("repeat cyan (same sheet test, two copies) rms %.3f" % rms("cyan_1138_a", "cyan_1138_b"))
print("magenta 11/38 vs 2/39 rms %.3f" % rms("magenta_1138", "magenta_0239"))
print("yellow 11/38 vs 2/39 rms %.3f" % rms("yellow_1138", "yellow_0239"))
avg = lambda a, b: [round((x+y)/2, 4) for x, y in zip(out[a], out[b])]
data = {"_note": "Technicolor Standard Cyan / Magenta / Yellow, GE recording spectrophotometer, transfers of "
         "Nov. 1938 - Feb. 1939, 'reduced to max density ... correction for base density'. Traced from "
         "AT-165 F49 (George Eastman Museum, Andreas papers) by digitize.py 0.6 / clean_traces.py 0.2. "
         "Cyan plotted flat at 2.0 about 645-665 nm (instrument limit, ~1 % transmission): true peak shape unknown there. "
         "Cite: 49 - [Dyes, Miscellaneous], 1940, Box: AT-165, Folder: 49. Dr. John Andreas Collection, Technicolor "
         "collections, MID-SPP002. Moving Image Department. George Eastman Museum.",
        "andreas1938_std": {"wl": WL.tolist(), "unit": "density, base corrected, as plotted",
            "curves": {"cyan": avg("cyan_1138_a", "cyan_1138_b"), "magenta": avg("magenta_1138", "magenta_0239"),
                       "yellow": avg("yellow_1138", "yellow_0239")}},
        "sheets": {k: {"page": info[k][0], "wl": WL.tolist(), "density": out[k]} for k in out}}
json.dump(data, open(os.path.join(SCANS, "andreas_measured.json"), "w"), indent=1)
