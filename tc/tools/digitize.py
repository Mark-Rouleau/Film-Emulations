"""digitize.py 0.6 - trace one hand-drawn density curve on a 1938-39 GE recording-spectrophotometer graph sheet
(Andreas papers, George Eastman Museum, AT-165 F49). The scans are the museum's and are not in this repository;
request them from the museum (research use). Usage: python digitize.py page.png [overlay.jpg] [start_nm start_density].
Calibration: blue major grid (50 nm and 0.5 density per major division, read from the
sheets' labels); origin = the major lines under the drawn axes (400 nm, density 0).
Curve: dark, unsaturated pixels, tracked column by column from 700 nm leftward."""
import sys, json, numpy as np
from PIL import Image, ImageDraw

def peaks(profile, spacing=147, tol=12):
    # local maxima roughly 'spacing' apart
    p = profile - np.convolve(profile, np.ones(41)/41, "same")
    idx = [i for i in range(3, len(p)-3) if p[i] == p[i-3:i+4].max() and p[i] > np.percentile(p, 97)]
    out = []
    for i in idx:
        if not out or i - out[-1] > spacing*0.6: out.append(i)
        elif p[i] > p[out[-1]]: out[-1] = i
    return out

def calibrate(im, x_axis_guess=None):
    mean = im.mean(2); sat = im.max(2) - im.min(2)
    darkness = 255 - mean
    H, W = mean.shape
    vc = peaks(darkness[int(H*.1):int(H*.9)].mean(0))
    hr = peaks(darkness[:, int(W*.1):int(W*.9)].mean(1))
    ink = (mean < 150) & (sat < 55)
    # y axis: major column with most ink along it (left half)
    vc_l = [c for c in vc if c < W*0.45]
    yax = max(vc_l, key=lambda c: ink[int(H*.15):int(H*.8), c-2:c+3].sum())
    hr_b = [r for r in hr if r > H*0.55]
    xax = max(hr_b, key=lambda r: ink[r-2:r+3, int(W*.3):int(W*.8)].sum())
    sp_x = np.median(np.diff(vc)); sp_y = sp_x  # square grid (checked on overlays)
    return yax, xax, sp_x, sp_y, vc, hr

def trace(path, overlay=None, nm_major=50.0, d_major=0.5, top_d=2.25, start=None):
    # start=(nm, density guess): 0.6 - track left->right from a known point (faint right tails)
    im = np.asarray(Image.open(path).convert("RGB")).astype(float)
    yax, xax, sx, sy, vc, hr = calibrate(im)
    mean = im.mean(2); sat = im.max(2) - im.min(2)
    from scipy.ndimage import uniform_filter
    bg = uniform_filter(mean, 41)
    ink = ((bg - mean) > 28) & (sat < 60)   # 0.3: local contrast, catches faint pencil tails
    ink &= (im[..., 2] - im[..., 0]) < 6     # 0.4: not bluish (grid lines)
    from scipy.ndimage import binary_opening
    from scipy.ndimage import binary_dilation
    loose = (bg - mean) > 10                                   # 0.5: grid found on a loose mask
    hline = binary_opening(loose, structure=np.ones((1, 81)))
    vline = binary_opening(loose, structure=np.ones((81, 1)))
    grid = binary_dilation(hline | vline, iterations=2)
    ink &= ~grid
    pxnm = sx/nm_major; pxd = sy/d_major
    curve = {}; prev = None
    order = range(700, 399, -1) if start is None else range(start[0], 701)
    if start is not None: prev = xax - start[1]*pxd
    for nm in order:
        x = int(round(yax + (nm-400)*pxnm))
        if nm == 400: x += 3            # avoid the drawn axis itself
        col = ink[:, x-1:x+2].any(1)
        ys = np.where(col)[0]
        ys = ys[(ys < xax-3) & (ys > xax - top_d*pxd)] if nm > 405 else ys[(ys < xax+2) & (ys > xax - top_d*pxd)]
        if len(ys) == 0: continue
        runs = np.split(ys, np.where(np.diff(ys) > 2)[0]+1)
        c = [r.mean() for r in runs if len(r) <= 120]
        if not c: continue
        y = max(c) if prev is None else min(c, key=lambda v: abs(v-prev))
        if prev is not None and abs(y-prev) > 70: continue
        prev = y; curve[nm] = round((xax - y)/pxd, 4)
    if overlay:
        o = Image.open(path).convert("RGB"); d = ImageDraw.Draw(o)
        d.line([(yax, 0), (yax, o.size[1])], fill=(255, 0, 0)); d.line([(0, xax), (o.size[0], xax)], fill=(255, 0, 0))
        for nm, v in curve.items():
            x = yax + (nm-400)*pxnm; y = xax - v*pxd
            d.ellipse([x-1.5, y-1.5, x+1.5, y+1.5], fill=(255, 0, 0))
        for nm in (400, 500, 600, 700):
            x = yax + (nm-400)*pxnm; d.line([(x, xax), (x, xax+25)], fill=(0, 160, 0), width=3)
        for dd in (1.0, 2.0):
            y = xax - dd*pxd; d.line([(yax-25, y), (yax, y)], fill=(0, 160, 0), width=3)
        o.save(overlay)
    return dict(yaxis_px=yax, xaxis_px=xax, sx=sx, sy=sy, curve=curve)

if __name__ == "__main__":
    st = (int(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else None
    r = trace(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None, start=st)
    json.dump(r, open(sys.argv[1].rsplit('.',1)[0] + '_trace.json', 'w'))
    print(r["yaxis_px"], r["xaxis_px"], r["sx"], r["sy"], len(r["curve"]))
