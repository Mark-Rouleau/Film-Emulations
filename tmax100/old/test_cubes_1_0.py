#!/usr/bin/env python3
"""Checks for the .cube LUTs: format, one per profile, and agreement with the shipped Lightroom profile
(same sRGB colors through the cube vs. through the profile's table) and with the tone curve on grays."""
import glob, json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build as B, tone as T, cube as C
import test_profiles as TP

FAIL = []
def check(c, m):
    print(("PASS  " if c else "FAIL  ") + m)
    if not c: FAIL.append(m)

def load_cube(path):
    size = None; vals = []; title = None
    for line in open(path):
        s = line.strip()
        if not s or s.startswith("#"): continue
        if s.startswith("TITLE"): title = s.split('"')[1]; continue
        if s.startswith("LUT_3D_SIZE"): size = int(s.split()[1]); continue
        if s.startswith("DOMAIN"): continue
        vals.append([float(v) for v in s.split()])
    a = np.array(vals)
    return title, size, a

def apply_cube(a, size, rgb):
    # file order: red fastest -> index [b, g, r]
    lut = a.reshape(size, size, size, 3)
    p = np.clip(rgb, 0, 1) * (size - 1); i0 = np.minimum(np.floor(p).astype(int), size - 2); t = p - i0
    out = 0
    for dr in (0, 1):
        for dg in (0, 1):
            for db in (0, 1):
                w = ((t[:, 0] if dr else 1 - t[:, 0]) * (t[:, 1] if dg else 1 - t[:, 1]) * (t[:, 2] if db else 1 - t[:, 2]))
                out = out + w[:, None] * lut[i0[:, 2] + db, i0[:, 1] + dg, i0[:, 0] + dr]
    return out

rep = json.load(open(os.path.join(HERE, "build_report.json")))["profiles"]
cubes = sorted(glob.glob(os.path.join(HERE, "cubes", "*.cube")))
check(len(cubes) == len(rep), f"one cube per profile ({len(cubes)} cubes, {len(rep)} profiles)")
rng = np.random.default_rng(3); rgb = rng.random((4000, 3))
ramp = np.repeat(np.linspace(0, 1, 101)[:, None], 3, 1)
for p in rep:
    cp = os.path.join(HERE, "cubes", p["name"].replace(" ", "_") + ".cube")
    b = os.path.basename(cp)
    if not os.path.isfile(cp):
        check(False, f"{b}: present"); continue
    title, size, a = load_cube(cp)
    check(title == p["name"] and size == C.SIZE and a.shape == (size ** 3, 3), f"{b}: header and {C.SIZE}^3 entries")
    check(np.all((a >= 0) & (a <= 1)) and np.all(a[:, 0] == a[:, 1]) and np.all(a[:, 1] == a[:, 2]),
          f"{b}: values in 0..1 and pure gray")
    # agreement with the Lightroom profile on the same sRGB colors
    _, _, lut = TP.load_table(os.path.join(HERE, "profiles", p["file"]))
    via_profile = TP.apply_lut(lut, TP.srgb_encode(np.clip(TP.srgb_decode(rgb) @ TP.SRGB_TO_PP.T, 0, 1)))[:, 0]
    via_cube = apply_cube(a, size, rgb)[:, 0]
    e = np.abs(via_cube - via_profile)
    check(np.percentile(e, 99) < 0.02 and e.max() < 0.08,
          f"{b}: matches its profile (p99 {np.percentile(e, 99)*255:.1f}, max {e.max()*255:.1f} levels)")
    tt = T.Tone(p["curve"], p["ei"], p.get("paper"))
    eg = np.abs(apply_cube(a, size, ramp)[:, 0] - tt(ramp[:, 0])).max()
    check(eg < 0.02, f"{b}: grays follow the tone curve (max {eg*255:.1f} levels)")
print(f"\n{len(FAIL)} failure(s)"); sys.exit(1 if FAIL else 0)
