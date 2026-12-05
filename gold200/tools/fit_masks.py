#!/usr/bin/env python3
"""fit_masks.py [N] [PAPER] - search luminance-range mask layouts for the Gold 200 grain-vs-tone curve (presets.tone_curve).

Development tool (needs scipy; build.py does not): finds N trapezoid masks (LumRange a < b < c < d inside 0.005-0.995,
plateau >= 0.02) whose least-squares amounts best fit the curve, middle gray held exactly. The result is copied into
presets.py RANGES (rounded to 3 decimals). Reports the worst error relative to middle gray and in 8-bit levels at the
strongest preset (35 mm 42 MP, Amount 91 at middle gray; Lightroom grain std 0.1692 levels per Amount, tmax100/grain.py).

Revision history
  1.0  2026-11-27  first version (Gold 200 0.5.0): 2 masks 0.95 levels, 3 masks 0.51, 4 masks 0.48 (seed 3, 60 starts).
                   Kept as old/tools/fit_masks_1.0.py.
  1.2  2026-12-05  c held at or below 0.994 so every mask has a falloff (d > c), as the shipped highlight mask; "2 edge" now
                   0.0575 of middle gray (0.25 levels at today's 35 mm preset) - Gold 200 0.14.0's two masks. 1.1 kept as
                   old/tools/fit_masks_1.1.py.
  1.1  2026-11-27  optional PAPER argument (endura, edge; default endura) for the EDGE print's curve (Gold 200 0.7.0).
"""
import os, sys
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import presets as P, model as M

n = int(sys.argv[1]) if len(sys.argv) > 1 else 3
paper = sys.argv[2] if len(sys.argv) > 2 else "endura"
Lc, rc = P.tone_curve(paper)
L = np.linspace(0.02, 0.98, 300); want = np.interp(L, Lc, rc)
Lm = float(P.lstar(M.MID_DISPLAY))
trap = lambda L, a, b, c, d: np.interp(L, [a, b, c, d], [0, 1, 1, 0], left=0, right=0)


def unpack(x):
    out = []
    for i in range(n):
        a, w1, p, w2 = x[4 * i:4 * i + 4]
        a = np.clip(a, 0.005, 0.9); b = a + abs(w1) + 0.005; c = min(b + max(abs(p), 0.02), 0.994); d = min(c + abs(w2) + 0.001, 0.995)   # 1.2: c <= 0.994, so d > c
        out.append((a, b, c, d))
    return out


def solve(r):
    H = np.stack([trap(L, *q) for q in r], 1); Hm = np.array([trap(np.array([Lm]), *q)[0] for q in r])
    amt, *_ = np.linalg.lstsq(np.vstack([H, 200 * Hm]), np.r_[want, 200.0], rcond=None)
    return amt, H @ amt


def cost(x):
    r = unpack(x)
    if any(q[3] <= q[2] for q in r): return 1e3
    return float(np.max(np.abs(solve(r)[1] - want)))


rng = np.random.default_rng(3); best = (9, None)
for _ in range(60):
    x0 = sum(([rng.uniform(0.005, 0.7), rng.uniform(0.02, 0.4), rng.uniform(0.02, 0.3), rng.uniform(0.02, 0.4)] for _ in range(n)), [])
    res = minimize(cost, x0, method="Nelder-Mead", options={"maxiter": 6000, "xatol": 1e-5, "fatol": 1e-6})
    if res.fun < best[0]: best = (res.fun, res.x)
r = unpack(best[1]); amt, _ = solve(r)
print(f"{n} masks: worst error x{best[0]:.4f} of middle gray = {best[0] * 91 * 0.1692:.2f} 8-bit levels at Amount 91")
for q, a in zip(r, amt): print("  (%.3f, %.3f, %.3f, %.3f)   relative amount %.3f" % (*q, a))
