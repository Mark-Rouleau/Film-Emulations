#!/usr/bin/env python3
"""visibility.py 1.0 (2026-12-16) - the visibility gate: would a candidate profile look different from the current one?

  python tools/visibility.py CURRENT.cube CANDIDATE.cube PHOTO_FOLDER [--size 400] [--glare 0.01]
  python tools/visibility.py --selftest

For any film in this repository. Rebuilt from the method recorded when the gate was set up (Kodachrome, 2026-12-06;
visibility.py 0.2 lived in a session workspace only).
  Photos: Mark's own Lightroom exports of raw files with Adobe Standard and no other edits, as ProPhoto RGB (8- or 16-bit
          JPEG / TIFF / PNG). They stay private; only this script is in the repository.
  Looks:  two .cube LUTs in ProPhoto RGB (ROMM, gamma 1.8 - the ProPhoto set every film ships, e.g.
          kodachrome/release/LUTs (cube)/ProPhoto/*.cube; a candidate is exported the same way). Each LUT is applied
          to the photo (trilinear), which reproduces the profile on that photo (the checks hold the LUTs to the profiles).
  Measure: per pixel, both renderings -> linear ProPhoto -> XYZ D50 -> Bradford -> linear sRGB, viewing glare of 1 % of
          white added to both (a monitor in a lit room hides deep-shadow differences), -> Oklab x100; the difference is
          the Euclidean distance. For each photo: the share of pixels that change by more than 2 (about one
          just-noticeable difference) and the 99th percentile.
  Gate (claude/film-methodology.md section 11, Mark 2026-12-06): send a test only if at least one photo has >= 5 % of its
          pixels past 2; 5-20 % in the most affected photo is borderline - before / after previews first. Calibration
          (most affected photo, share past 2): K25 white fix 36 % visible; 1955-1973 vs K64 53 % and K25 vs K64 20 %
          "very similar but distinct"; greens refit and hard toe 0 % invisible; K25 latitude test 18.9 % "not
          particularly noticeable" (previews).
  A change that moves no color by 2 anywhere (check the LUTs over a dense color sample, as done for the held K25 / K64
  yellow taper on 2026-12-16) passes no photo, so the photos are not needed for it.
"""
import os, sys
import numpy as np

PP_TO_XYZ50 = np.array([[0.7976749, 0.1351917, 0.0313534], [0.2880402, 0.7118741, 0.0000857], [0.0, 0.0, 0.8252100]])
BRAD_50_65 = np.array([[0.9555766, -0.0230393, 0.0631636], [-0.0282895, 1.0099416, 0.0210077], [0.0122982, -0.0204830, 1.3299098]])
XYZ65_TO_S = np.array([[3.2404542, -1.5371385, -0.4985314], [-0.9692660, 1.8760108, 0.0415560], [0.0556434, -0.2040259, 1.0572252]])
PP_TO_S = XYZ65_TO_S @ BRAD_50_65 @ PP_TO_XYZ50
M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566], [0.0883024619, 0.2817188376, 0.6299787005]])
M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]])

def romm_dec(v):  return np.where(v < 16 / 512, v / 16, np.abs(v) ** 1.8)
def oklab(lin_s): return np.cbrt(lin_s @ M1.T) @ M2.T * 100

def read_cube(path):
    n, rows = None, []
    for l in open(path, encoding="utf-8", errors="replace"):
        s = l.split()
        if not s or s[0].startswith("#"): continue
        if s[0] == "LUT_3D_SIZE": n = int(s[1])
        elif len(s) == 3 and s[0][:1] in "0123456789-.": rows.append([float(x) for x in s])
    if n is None or len(rows) != n ** 3: raise ValueError(f"{path}: not a 3D .cube ({len(rows)} rows, size {n})")
    return np.array(rows).reshape(n, n, n, 3).transpose(2, 1, 0, 3)          # .cube: red fastest -> T[r, g, b]

def apply(T, x):                                                             # trilinear, x encoded 0..1
    n = T.shape[0] - 1; p = np.clip(x, 0, 1) * n; i = np.minimum(p.astype(int), n - 1); f = p - i
    out = np.zeros_like(x)
    for dr in (0, 1):
        for dg in (0, 1):
            for db in (0, 1):
                w = (f[:, 0] if dr else 1 - f[:, 0]) * (f[:, 1] if dg else 1 - f[:, 1]) * (f[:, 2] if db else 1 - f[:, 2])
                out += w[:, None] * T[i[:, 0] + dr, i[:, 1] + dg, i[:, 2] + db]
    return out

def read_photo(path, size):
    """RGB 0..1, long side reduced to `size`. 16-bit TIFFs need the tifffile package (Pillow reads only 8-bit RGB)."""
    from PIL import Image
    if path.lower().endswith((".tif", ".tiff")):
        try:
            import tifffile
            a = tifffile.imread(path)[..., :3]; a = a / (65535.0 if a.dtype == np.uint16 else 255.0)
            step = max(1, int(np.ceil(max(a.shape[:2]) / size))); return a[::step, ::step].reshape(-1, 3)
        except ImportError:
            pass
    im = Image.open(path).convert("RGB"); im.thumbnail((size, size))
    return (np.asarray(im) / 255.0).reshape(-1, 3)

def compare(TA, TB, x, glare=0.01):
    la = romm_dec(apply(TA, x)) @ PP_TO_S.T + glare; lb = romm_dec(apply(TB, x)) @ PP_TO_S.T + glare
    return np.linalg.norm(oklab(la) - oklab(lb), axis=1)

def gate(stats):
    top = max(s for _, s, _ in stats) if stats else 0.0
    if top < 5: return f"below the gate (most affected photo {top:.1f} % past 2): hold as correct but invisible"
    if top < 20: return f"borderline ({top:.1f} %): send before / after previews first"
    return f"passes the gate ({top:.1f} %): test files are worth Mark's time"

def main(a, b, folder, size=400, glare=0.01):
    TA, TB = read_cube(a), read_cube(b); stats = []
    for nm in sorted(os.listdir(folder)):
        if not nm.lower().endswith((".jpg", ".jpeg", ".tif", ".tiff", ".png")): continue
        d = compare(TA, TB, read_photo(os.path.join(folder, nm), size), glare)
        stats.append((nm, float((d > 2).mean() * 100), float(np.percentile(d, 99))))
    if not stats: sys.exit(f"no photos in {folder}")
    for nm, s, p in sorted(stats, key=lambda r: -r[1]): print(f"  {nm:40s} past 2: {s:6.2f} %   p99 {p:5.2f}")
    sh = sorted(s for _, s, _ in stats)
    print(f"{len(stats)} photos; median photo {sh[len(sh) // 2]:.2f} % past 2; photos with >= 5 %: {sum(s >= 5 for s in sh)}")
    print(gate(stats))

def selftest():
    rng = np.random.default_rng(5); n = 17; g = np.linspace(0, 1, n)
    I = np.stack(np.meshgrid(g, g, g, indexing="ij"), -1)                     # identity LUT T[r, g, b]
    x = rng.random((20000, 3)); bad = []
    if compare(I, I, x).max() > 1e-9: bad.append("identical LUTs differ")
    if np.abs(apply(I, x) - x).max() > 1e-9: bad.append("identity LUT does not return its input")
    lin = romm_dec(I); dark = np.where(lin > 0, (lin * 0.97) ** (1 / 1.8), 0)  # 3 % darker everywhere: below 2 for most
    d = compare(I, dark, x)
    if not (0 < np.median(d) < 2): bad.append(f"3 % darker: median {np.median(d):.2f}, expected between 0 and 2")
    dark2 = np.where(lin > 0, (lin * 0.6) ** (1 / 1.8), 0)                    # 40 % darker: past 2 almost everywhere
    if (compare(I, dark2, x) > 2).mean() < 0.9: bad.append("40 % darker not seen as visible")
    if gate([("a", 4.9, 0)]).startswith("passes") or not gate([("a", 25, 0)]).startswith("passes"): bad.append("gate thresholds")
    print("visibility.py self-test:", "OK" if not bad else f"FAILED {bad}"); return not bad

if __name__ == "__main__":
    if "--selftest" in sys.argv: sys.exit(0 if selftest() else 1)
    argv = sys.argv[1:]; opts = {}
    for k in ("--size", "--glare"):
        if k in argv: i = argv.index(k); opts[k] = float(argv[i + 1]); del argv[i:i + 2]
    if len(argv) != 3: sys.exit(__doc__)
    main(*argv, size=int(opts.get("--size", 400)), glare=opts.get("--glare", 0.01))
