#!/usr/bin/env python3
"""test_cubes.py 1.1 (0.18.0: Display P3 and ProPhoto LUTs checked too; 1.0 kept as old/test_cubes_1_0.py).
Checks for the .cube LUTs: format, one per profile, and agreement with the shipped Lightroom profile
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
for space, (folder, suffix, n_pts, *_rest) in C.SPACES.items():     # 1.1 (0.18.0): three color spaces
    cubes = sorted(glob.glob(os.path.join(HERE, "cubes", folder, "*.cube")))
    check(len(cubes) == len(rep), f"{space}: one cube per profile ({len(cubes)} cubes, {len(rep)} profiles)")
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
# ---- 1.1: Display P3 and ProPhoto LUTs
P3_FROM_SRGB = np.linalg.solve(C.P3_TO_XYZ, C.SRGB_TO_XYZ)         # linear sRGB -> linear Display P3 (same D65 white)
PP_FROM_SRGB = C.SRGB_TO_PROPHOTO
film = B.load_film("tmax100")
fits = {filt: B.fit(film, trans)[0] for filt, (trans, _) in B.FILTERS.items()}
wide = rng.random((4000, 3))                                         # anywhere in the document's space
srgb_cols = rgb                                                      # inside sRGB, for the cross-check
for p in rep:
    w = fits[p["filter"]]; tt = B.tone_for(p["dev"], p["curve"], p["ei"])
    _, _, s_lut = load_cube(C.cube_path(p["name"], "sRGB"))
    via_srgb = apply_cube(s_lut, C.SIZE, srgb_cols)[:, 0]           # gray, sRGB curve
    for space in ("Display P3", "ProPhoto"):
        cp = C.cube_path(p["name"], space); b = os.path.join(C.SPACES[space][0], os.path.basename(cp))
        if not os.path.isfile(cp):
            check(False, f"{b}: present"); continue
        n_pts = C.SPACES[space][2]
        title, size, a = load_cube(cp)
        check(title == f"{p['name']} ({space})" and size == n_pts and a.shape == (n_pts ** 3, 3),
              f"{b}: header and {n_pts}^3 entries")
        check(np.all((a >= 0) & (a <= 1)) and np.all(a[:, 0] == a[:, 1]) and np.all(a[:, 1] == a[:, 2]),
              f"{b}: values in 0..1 and pure gray")
        e = np.abs(apply_cube(a, size, wide)[:, 0] - C.gray_from(wide, w, tt, space))
        check(np.percentile(e, 99) < 0.02 and e.max() < 0.08,
              f"{b}: matches the model across the whole space (p99 {np.percentile(e, 99)*255:.1f}, max {e.max()*255:.1f} levels)")
        g = np.linspace(0, 1, 101); dec = C.SPACES[space][3]; enc = C.SPACES[space][5]
        eg = np.abs(apply_cube(a, size, np.repeat(g[:, None], 3, 1))[:, 0] - enc(T.srgb_decode(tt(T.srgb_encode(dec(g))))))
        check(eg.max() < 0.02, f"{b}: grays follow the tone curve in this space's encoding (max {eg.max()*255:.1f} levels)")
        # same sRGB colors, expressed in this space: same gray as the sRGB LUT (compared as sRGB-curve values)
        lin = T.srgb_decode(srgb_cols) @ (P3_FROM_SRGB if space == "Display P3" else PP_FROM_SRGB).T
        x = T.srgb_encode(np.clip(lin, 0, 1)) if space == "Display P3" else C.pp_enc(np.clip(lin, 0, 1))
        out = apply_cube(a, size, x)[:, 0]
        out_s = out if space == "Display P3" else T.srgb_encode(C.pp_dec(out))
        ec = np.abs(out_s - via_srgb)
        check(np.percentile(ec, 99) < 0.02 and ec.max() < 0.08,
              f"{b}: agrees with the sRGB LUT on sRGB colors (p99 {np.percentile(ec, 99)*255:.1f}, max {ec.max()*255:.1f} levels)")

print(f"\n{len(FAIL)} failure(s)"); sys.exit(1 if FAIL else 0)
