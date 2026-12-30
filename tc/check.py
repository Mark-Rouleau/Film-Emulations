#!/usr/bin/env python3
"""check.py - TC regression and sanity checks (must end "ALL CHECKS OK"). Exit code 1 on any failure.

  1. Rebuild (build.py into a temporary folder) and compare with release/: profile text exactly apart from the
     compressed table bytes, decoded tables value for value, LUTs by value (within 2e-6), the guide byte for byte;
     license files and CHANGELOG identical to the folder's own and the repository's license texts.
  2. Data: the data files name their source; the dye file names the museum's citation; the traced dye peaks are
     the drawn maxima (magenta 1.7, yellow 1.4, cyan 2.0 within 0.02); every gray level of the print is neutral.
  3. Model (each profile): grays monotonic and neutral; middle gray where intended (TC-Print: the fitted denser level;
     TC-Theater: that gray as seen in the theater); black -> 0, white -> 1; smoothness through saturated greens (gain <= 8), the step
     off black (<= 3), all hues away from black (gain <= 10) - the limits of Gold 200's checks. (1.1) Hue order: every
     hue rotation keeps the order of hues (output hue rises with input hue everywhere; a folding rotation scrambles a
     hue range - a purple test rotation did, research notes revision 108); the lightness step leaves neutrals alone.
     (2.0) TC-Print's gray scale against Technicolor's 1953 measurement (Table IV, N9-N4, mean |Munsell value
     difference| <= 0.15); the CIECAM02 step is the identity when screen and monitor are the same, and keeps grays,
     black and white; TC-Theater's midtones are lighter than TC-Print's.
  4. Shipped files vs model: profile table = model at every node; sRGB, Display P3 and ProPhoto LUTs vs the profile
     in their own space and curve (Oklab median < 0.002, p99 < 0.02).
  5. Version and names: VERSION heads CHANGELOG.md and appears in README.md and release/README.txt; profile names,
     UUIDs and group; the guide names the version, both profiles and the LUT stems.
  6. Privacy / data scan over tc/: no images or PDFs except the guide, no e-mail addresses, no development-only
     material (the private comparison dye set and archive photographs are not part of this folder).
Informational: crossover before gray balance; share of colors past sRGB / Display P3.

Revision history
  1.0  2026-12-08  first version.
  1.1  2026-12-11  hue-order (fold) check of the hue rotations; lightness step leaves neutrals unchanged (1.0 kept as old/check_1_0.py).
  2.0  2026-12-12  profiles TC-Print / TC-Theater (UUID_KEY); Table IV gray-scale check; theater-step checks; the 1953 gray-scale
                   file's citation (1.1 kept as old/check_1_1.py).
  2.1  2026-12-13  Presets/ rebuilt and compared; TC Fill Flash: the reviewed values (Amount 100, Exposure = log2(1 + 2^-0.5),
                   Shadows +85, no color), Mark's mask (depth range intersected with a centered radial inside the frame,
                   feather 74, mask "Fill flash"), only 16 lines changed from his file, which is byte-identical to the other
                   films' copies; the guide names it (2.0 kept as old/check_2_0.py).
  2.2  2026-12-15  TC Film Sharpness and TC Grain: built from the Lightroom-saved grain-mask template (identical to
                   Kodachrome's copy) with only the intended lines changed; their values (Sharpness -55, Texture -30 over
                   every tone; Grain global 6, mask 'Grain light tones' with the light-tone range and LocalGrain for ~26);
                   the shipped sharpness and the per-size values in the description reproduce
                   tools/fit_film_sharpness.py's 4-screen-width fit; the 1949 definition data file names its source;
                   the guide names both (2.1 kept as old/check_2_1.py).
  2.2  2026-12-15  (before release; the first 2.2 check kept as old/check_2_2a.py) TC Grain 35mm (naming rule; keeps the
                   IDs of "TC Grain"); Recipes/ rebuilt and compared; recipes.verify (each recipe = TC Grain 35mm's settings
                   and mask + TC Film Sharpness's mask with the same IDs + its profile as a Look); recipe names follow the
                   rule; the guide names the recipes and explains why the sharpness preset softens.
  2.3  2026-12-19  TC Film Sharpness's values are read from presets.py (FS_SHARP, FS_BY_SIZE) instead of typed in, and the
                   fit must reproduce all four file sizes (12 / 14.6 MP now differ: -52 / -53); refitted on Kodachrome 25's
                   corrected MTF (2.2 kept as old/check_2_2.py).
"""
import filecmp, os, re, subprocess, sys, tempfile, uuid
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent; REL = ROOT / "release"
sys.path.insert(0, str(ROOT))
import build as B, process as T
MD, AT = B.MD, B.AT

bad = 0
def ok(cond, msg):
    global bad; bad += not cond; print(("PASS  " if cond else "FAIL  ") + msg)

TABLE_RE = re.compile(r'crs:Table_([0-9A-F]+)="([^"]*)"')
def table_of(text):
    k, v = TABLE_RE.findall(text)[0]
    return AT.parse(AT.decode(v.replace("&quot;", '"').replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")))

def cube_vals(p):
    lines = p.read_text().splitlines()
    isnum = lambda l: len(l.split()) == 3 and l[:1] in "0123456789-."
    return [l for l in lines if not isnum(l)], np.array([l.split() for l in lines if isnum(l)], float)

# ---------------------------------------------------------------- 1. rebuild
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run([sys.executable, str(ROOT / "build.py"), tmp], check=True, capture_output=True)
    TT = Path(tmp)
    for sub in ("Profiles", "LUTs (cube)", "Presets", "Recipes"):   # 2.1: Presets; 2.2: Recipes
        a = sorted(str(p.relative_to(REL / sub)) for p in (REL / sub).rglob("*") if p.is_file())
        c = sorted(str(p.relative_to(TT / sub)) for p in (TT / sub).rglob("*") if p.is_file())
        ok(a == c and len(a) > 0, f"{sub}: same {len(a)} files")
        for n in a:
            if n not in c: continue
            x, y = REL / sub / n, TT / sub / n
            if x.suffix == ".xmp" and sub == "Presets":   # 2.1: presets carry no table
                ok(x.read_bytes() == y.read_bytes(), f"{sub}/{n}: identical")
            elif x.suffix == ".xmp":
                tx, ty = x.read_text(encoding="utf-8"), y.read_text(encoding="utf-8")
                ok(TABLE_RE.sub(r"T\1", tx) == TABLE_RE.sub(r"T\1", ty), f"{sub}/{n}: text identical")
                ok(table_of(tx) == table_of(ty), f"{sub}/{n}: decoded table identical")
            else:
                hx, vx = cube_vals(x); hy, vy = cube_vals(y)
                ok(hx == hy and vx.shape == vy.shape and float(np.abs(vx - vy).max()) <= 2e-6, f"{sub}/{n}: identical (values within 2e-6)")
    import make_guide as MG
    g = REL / MG.OUT_NAME
    sys.path.append(str(ROOT.parent / "tools")); import same_guide as _SG   # 2026-12-30: same bytes, or same pages, text and pixels
    _d = _SG.pdf_diff(g.read_bytes(), (TT / MG.OUT_NAME).read_bytes()) if g.exists() else "missing"; ok(not _d, f"{MG.OUT_NAME}: the same as a fresh build {_d}")
for f in ("LICENSE", "LICENSE-CONTENT", "LICENSING.md", "CHANGELOG.md"):
    ok((REL / f).is_file() and filecmp.cmp(REL / f, ROOT / f, shallow=False), f"release/{f} identical to tc/{f}")
ok(filecmp.cmp(ROOT / "LICENSE", ROOT.parent / "LICENSE", shallow=False) and
   filecmp.cmp(ROOT / "LICENSE-CONTENT", ROOT.parent / "LICENSE-CONTENT", shallow=False), "license texts identical to the repository's")

# ---------------------------------------------------------------- 2. data
dye_head = (ROOT / "data" / "dyes_1938_standard.csv").read_text(encoding="utf-8")
ok("AT-165, Folder: 49" in dye_head and "George Eastman Museum" in dye_head and "MID-SPP002" in dye_head,
   "dyes_1938_standard.csv carries the museum's citation")
ok("Wratten Light Filters" in (ROOT / "data" / "wratten_1928_32_58.csv").read_text(encoding="utf-8"), "wratten_1928_32_58.csv names its source")
_gs = (ROOT / "data" / "technicolor_1953_gray_scale.csv").read_text(encoding="utf-8")
ok("AT-109, Folder 27" in _gs and "George Eastman Museum" in _gs, "technicolor_1953_gray_scale.csv carries the museum's citation")
d = T._csv("dyes_1938_standard.csv")
for col, name, mx in ((2, "magenta", 1.7), (1, "yellow", 1.4), (3, "cyan", 2.0)):
    ok(abs(d[:, col].max() - mx) <= 0.02, f"traced {name} peak {d[:, col].max():.3f} = drawn maximum {mx} (within 0.02)")
pr = T.Print()
ok(pr.bad == 0, f"print: every neutral level 0-3.3 made neutral by the dyes ({pr.bad} not)")

# ---------------------------------------------------------------- 3. model
_PP = np.array([[0.7976749, 0.1351917, 0.0313534], [0.2880402, 0.7118741, 0.0000857], [0.0, 0.0, 0.8252100]])
def okpp(lin):
    return np.cbrt(np.maximum((lin @ _PP.T) @ T.OK1.T, 0)) @ T.OK2.T * 100
MODELS = {stem: B.make_model(stem) for stem in B.PROFILES}
for stem, m in MODELS.items():
    v = np.linspace(0, 1, 256); g = m(np.repeat(v[:, None], 3, 1))
    ok(bool(np.all(np.diff(g, axis=0) >= -1e-9)), f"{stem}: grays monotonic")
    ok(float(np.abs(g - g[:, 1:2]).max()) < 1e-3, f"{stem}: grays neutral (max channel difference {np.abs(g - g[:, 1:2]).max():.5f})")
    mid = float(m(np.full((1, 3), B.MID))[0, 1])
    ok(abs(mid - m.mid_target) < 1e-3, f"{stem}: middle gray -> {mid:.4f} (target {m.mid_target:.4f})")
    ok(max(g[0]) < 1e-3 and min(g[-1]) > 0.999, f"{stem}: black -> 0, white -> 1")
    rng = np.random.default_rng(1); worst = black = 0.0
    for _ in range(300):
        a = rng.random(3) * [0.5, 0.9, 0.5]; a[1] = max(a[1], a[0] + 0.1, a[2] + 0.1); a = np.clip(a, 0, 1)
        X = a * np.linspace(0, 1, 200)[:, None]; o = okpp(MD.srgb_decode(m(X)))
        dd = np.linalg.norm(np.diff(o, axis=0), axis=1); din = np.linalg.norm(np.diff(okpp(MD.srgb_decode(X)), axis=0), axis=1)
        worst = max(worst, float((dd / np.maximum(din, 1e-3))[o[1:, 0] > 3].max())); black = max(black, float(dd[o[:-1, 0] < 3].max()))
    ok(worst <= 8, f"{stem}: smooth through saturated greens: gain {worst:.2f} (limit 8)")
    ok(black <= 3, f"{stem}: step off black {black:.2f} (limit 3)")
    rng = np.random.default_rng(4); worst = 0.0
    for _ in range(300):
        a = rng.random(3); X = a * np.linspace(0, 1, 200)[:, None]; o = okpp(MD.srgb_decode(m(X)))
        dd = np.linalg.norm(np.diff(o, axis=0), axis=1); din = np.linalg.norm(np.diff(okpp(MD.srgb_decode(X)), axis=0), axis=1)
        k = o[1:, 0] > 8
        if k.any(): worst = max(worst, float((dd / np.maximum(din, 1e-3))[k].max()))
    ok(worst <= 10, f"{stem}: smooth through all hues away from black: gain {worst:.2f} (limit 10)")
    print(f"INFO  {stem}: 18 % gray print density {m.d18:.3f}; crossover before gray balance {m.raw_crossover:.4f}")
hh = np.arange(0, 360, 0.25); ring = np.stack([np.full_like(hh, 0.6), 0.15 * np.cos(np.radians(hh)), 0.15 * np.sin(np.radians(hh))], 1)
for nm, rot in (("blue", B.BLUE_ROT), ("green", B.GREEN_ROT)):
    o = B.rotate_hue(ring, rot); slope = np.diff(np.degrees(np.unwrap(np.arctan2(o[:, 2], o[:, 1])))) / 0.25
    ok(float(slope.min()) > 0.1, f"{nm} rotation keeps hue order (lowest slope of output vs input hue {slope.min():+.2f}; must stay above 0.1)")
grays = np.stack([np.linspace(0.05, 1, 20), np.zeros(20), np.zeros(20)], 1)
ok(float(np.abs(B.lightness_scale(grays, B.LIGHT_ADJ) - grays).max()) == 0.0, "lightness step leaves neutrals unchanged")
ok(MODELS["TC_Print"].mid_target < B.MID - 0.05, f"TC-Print: midtones denser than display middle gray (middle gray {MODELS['TC_Print'].mid_target:.3f})")
ok(MODELS["TC_Theater"].mid_target > MODELS["TC_Print"].mid_target + 0.02,
   f"TC-Theater: midtones lighter than TC-Print (middle gray {MODELS['TC_Theater'].mid_target:.3f})")
# round trip over every color TC-Print can print (the theater step's input; a 33-point grid of the whole input cube).
# Deep ProPhoto blues outside the print's range push CIECAM02's achromatic response below zero and do not round-trip.
_gg = np.linspace(0, 1, 33); _x = np.clip(MD.srgb_decode(MODELS["TC_Print"](np.stack(np.meshgrid(_gg, _gg, _gg, indexing="ij"), -1).reshape(-1, 3))), 0, None)
_xyz = np.einsum("ij,...j->...i", MD.PROPHOTO_TO_XYZ, _x) * 100
_J, _C, _h = B.cam02_forward(_xyz, B._W50, 11.0, 20.0, "dark")
ok(float(np.abs(B.cam02_inverse(_J, _C, _h, B._W50, 11.0, 20.0, "dark") - _xyz).max()) < 1e-6,
   "CIECAM02: forward then inverse under the same viewing returns every TC-Print color (within 1e-6)")
_g = B.theater_view(np.linspace(0, 1, 21)[:, None].repeat(3, 1))
ok(float(np.abs(_g - _g[:, 1:2]).max()) < 1e-4 and float(np.abs(_g[0]).max()) < 1e-9 and float(np.abs(_g[-1] - 1).max()) < 1e-4,
   "theater step keeps grays neutral, black at 0 and white at 1")
# TC-Print's gray scale vs Technicolor's 1953 print (Table IV): lightness relative to the white card (N 9.6), Munsell value
_gsd = np.array([[float(v) for v in l.split(",")] for l in (ROOT / "data" / "technicolor_1953_gray_scale.csv").read_text().splitlines() if l and l[0].isdigit()])
_Y = lambda V: 1.1914 * V - 0.22533 * V ** 2 + 0.23352 * V ** 3 - 0.020484 * V ** 4 + 0.00081939 * V ** 5   # ASTM D1535
_VV = np.linspace(0, 10, 10001); _V = lambda Y: np.interp(Y, _Y(_VV), _VV)
_vv = np.linspace(0, 1, 4097); _sc = MD.display_to_scene(MD.srgb_decode(np.repeat(_vv[:, None], 3, 1)), black_is_zero=False)[:, 1]
_k = 0.18 / float(MD.display_to_scene(MD.srgb_decode(np.full((1, 3), B.MID)), black_is_zero=False)[0, 1])
_disp = np.interp(_Y(_gsd[:, 0]) / 100 / _k, _sc, _vv)
_out = MD.srgb_decode(MODELS["TC_Print"](np.repeat(_disp[:, None], 3, 1)))[:, 1]
_model_v = _V(_Y(9.6) * _out / _out[0]); _tech_v = _V(_Y(9.6) * 10 ** -(_gsd[:, 1] - _gsd[0, 1]))
_sel = (_gsd[:, 0] <= 9.0) & (_gsd[:, 0] >= 4.0); _err = float(np.mean(np.abs(_model_v[_sel] - _tech_v[_sel])))
ok(_err <= 0.15, f"TC-Print gray scale vs Technicolor's 1953 print, N9-N4: mean |value difference| {_err:.2f} (limit 0.15)")
print("INFO  gray scale N9..N2, Technicolor / TC-Print: " + " ".join(f"{a:.2f}/{b:.2f}" for a, b in zip(_tech_v[1:9], _model_v[1:9])))

# ---------------------------------------------------------------- 4. shipped files vs model
def trilinear(lut, n, rgb):
    p = np.clip(rgb, 0, 1) * (n - 1); i = np.minimum(np.floor(p).astype(int), n - 2); f = p - i
    out = 0
    for dr in (0, 1):
        for dg in (0, 1):
            for db in (0, 1):
                w = (f[:, 0] if dr else 1 - f[:, 0]) * (f[:, 1] if dg else 1 - f[:, 1]) * (f[:, 2] if db else 1 - f[:, 2])
                out = out + w[:, None] * lut[i[:, 0] + dr, i[:, 1] + dg, i[:, 2] + db]
    return out
def oklab(lin_srgb):
    return np.cbrt(np.maximum((lin_srgb @ B.SRGB_TO_XYZ.T) @ T.OK1.T, 0)) @ T.OK2.T
XMP = {}
for stem, (pname, _ev, _) in B.PROFILES.items():
    m = MODELS[stem]
    xmp = XMP[stem] = (REL / "Profiles" / f"{stem}.xmp").read_text(encoding="utf-8")
    t = table_of(xmp)
    ok(t["div"] == 33 and t["primaries"] == 2 and t["gamma"] == 1, f"{stem}: profile table 33 points, ProPhoto primaries, sRGB curve")
    tab = np.array(t["samples"], float).reshape(33, 33, 33, 3) / 65535
    gg = np.linspace(0, 1, 33); R, G, Bb = np.meshgrid(gg, gg, gg, indexing="ij")
    ok(np.abs(tab - m(np.stack([R, G, Bb], -1))).max() < 1 / 65535 + 1e-9, f"{stem}: profile table = model at every node")
    rng = np.random.default_rng(1); srgb = rng.random((20000, 3)); M = B.TO_PROPHOTO["sRGB"]
    via_profile = MD.srgb_decode(trilinear(tab, 33, MD.srgb_encode(MD.srgb_decode(srgb) @ M.T))) @ np.linalg.inv(M).T
    _, cv = cube_vals(REL / "LUTs (cube)" / f"{stem}.cube")
    via_cube = MD.srgb_decode(trilinear(cv.reshape(33, 33, 33, 3).transpose(2, 1, 0, 3), 33, srgb))
    dd = np.linalg.norm(oklab(np.clip(via_profile, 0, 1)) - oklab(via_cube), axis=1)
    ok(np.median(dd) < 0.002 and np.percentile(dd, 99) < 0.02, f"{stem}: sRGB LUT vs profile: Oklab median {np.median(dd):.4f}, p99 {np.percentile(dd, 99):.4f}")
    S_INV = np.linalg.inv(B.TO_PROPHOTO["sRGB"])
    for space, n_pts, sub in B.CUBE_SPACES[1:]:
        dec, enc = B.CURVE[space]; Ms = B.TO_PROPHOTO[space]
        x = rng.random((20000, 3)); pp_in = dec(x) @ Ms.T
        out_s = MD.srgb_decode(trilinear(tab, 33, MD.srgb_encode(np.clip(pp_in, 0, 1)))) @ np.linalg.inv(Ms).T
        ref = np.clip(out_s, 0, 1) @ Ms.T @ S_INV.T
        _, cv = cube_vals(REL / "LUTs (cube)" / sub / f"{stem}_{space.replace(' ', '')}.cube")
        got = dec(trilinear(cv.reshape(n_pts, n_pts, n_pts, 3).transpose(2, 1, 0, 3), n_pts, x)) @ Ms.T @ S_INV.T
        dd = np.linalg.norm(oklab(ref) - oklab(got), axis=1)
        ok(np.median(dd) < 0.002 and np.percentile(dd, 99) < 0.02, f"{stem}: {space} LUT vs profile in {space} documents: Oklab median {np.median(dd):.4f}, p99 {np.percentile(dd, 99):.4f}")
    out_pp = MD.srgb_decode(m(MD.srgb_encode(MD.srgb_decode(srgb) @ M.T)))
    xyz = out_pp @ (np.linalg.inv(B.BRADFORD_D65_D50) @ MD.PROPHOTO_TO_XYZ).T
    past = lambda P: np.mean(np.any((xyz @ np.linalg.inv(P).T < -0.002) | (xyz @ np.linalg.inv(P).T > 1.002), 1))
    print(f"INFO  {stem}: sRGB inputs whose print color lies past sRGB: {past(B.SRGB_TO_XYZ):.1%}, past Display P3: {past(B.P3_TO_XYZ):.1%}")

# ---------------------------------------------------------------- 5. version and names
first = re.search(r"^## (\d\S*)", (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"), re.M).group(1)
ok(first == B.VERSION, f"CHANGELOG.md starts with {B.VERSION} (found {first})")
for f in ("README.md", "release/README.txt"):
    ok(B.VERSION in (ROOT / f).read_text(encoding="utf-8"), f"{f} names version {B.VERSION}")
ok((ROOT / "README.md").read_text(encoding="utf-8").splitlines()[0].endswith(f"- v{B.VERSION}"), f"README.md title names v{B.VERSION}")
ok(all(f"Version {B.VERSION}." in x for x in XMP.values()), "profile descriptions carry the version")
for stem, (pname, _, _) in B.PROFILES.items():
    ok(f'crs:UUID="{uuid.uuid5(uuid.NAMESPACE_URL, "tc-profile:" + B.UUID_KEY[stem]).hex.upper()}"' in XMP[stem]
       and f'<rdf:li xml:lang="x-default">{pname}</rdf:li>' in XMP[stem] and '<rdf:li xml:lang="x-default">TC</rdf:li>' in XMP[stem],
       f"{stem}: named {pname}, group TC, UUID from key {B.UUID_KEY[stem]}")
ok(B.UUID_KEY["TC_Print"] == "TC_Dense", "TC-Print keeps TC-Dense's UUID (photos edited with TC-Dense switch to it)")
import make_guide as _MG, pymupdf as _pm
_gt = re.sub(r"\s+", " ", " ".join(pg.get_text() for pg in _pm.open(REL / _MG.OUT_NAME)).replace("\n", " "))
_need = [f"Version {B.VERSION}"] + [v[0] for v in B.PROFILES.values()] + list(B.PROFILES)
ok(all(n in _gt for n in _need), f"guide names version {B.VERSION}, both profiles and the LUT stems"
   + ("" if all(n in _gt for n in _need) else f" - missing {[n for n in _need if n not in _gt]}"))

# 2.1: TC Fill Flash = Mark's Lightroom-saved preset with only names, IDs, the reviewed values, radial and description replaced
import math, presets as PR
_ff = REL / "Presets" / (PR.FILL_NAME.replace(" ", "_") + ".xmp")
_tpl = (ROOT / "data" / "lrc_fill_flash_template.xmp").read_text(encoding="utf-8")
ok(sorted(p.name for p in (REL / "Presets").glob("*")) == ["TC_Fill_Flash.xmp", "TC_Film_Sharpness.xmp", "TC_Grain_35mm.xmp"],
   "Presets: TC Fill Flash, TC Film Sharpness, TC Grain 35mm (2.2; no reset: TC Grain 35mm's description says how to undo it)")
ok(all(not (ROOT.parent / f).exists() or (ROOT.parent / f).read_text(encoding="utf-8") == _tpl for f in
       ("gold200/data/lrc_fill_flash_template.xmp", "kodachrome/src/data/lrc_fill_flash_template.xmp", "tmax100/data/lrc_fill_flash_template.xmp.txt")),
   "fill-flash template identical to the other films' copies of Mark's file")
_t = _ff.read_text(encoding="utf-8") if _ff.exists() else ""
_v = lambda k: (re.search(rf'crs:{k}="([^"]*)"', _t) or [None, ""])[1]
ok(_v("CorrectionAmount") == "1" and _v("LocalExposure2012") and abs(float(_v("LocalExposure2012")) * 4 - math.log2(1 + 2 ** -PR.FILL_U)) < 0.005
   and _v("LocalShadows2012") == "0.85" and _v("LocalTemperature") == _v("LocalTint") == _v("LocalSaturation") == "0",
   "TC Fill Flash: Amount 100, Exposure +0.77 (a flash half a stop under the ambient), Shadows +85, no color change")
_box = [float(_v(k) or "nan") for k in ("Top", "Left", "Bottom", "Right")]
ok(all(0 < b < 1 for b in _box) and abs(_box[0] + _box[2] - 1) < 1e-6 and abs(_box[1] + _box[3] - 1) < 1e-6 and _v("Feather") == "74"
   and _v("DepthRange") == "0.000000 0.000000 0.468646 0.722772" and _t.count('crs:MaskBlendMode="1"') == 1
   and 'crs:CorrectionName="Fill flash"' in _t and f'crs:UUID="{PR._id(PR.FILL_NAME)}"' in _t,
   f"TC Fill Flash: Mark's depth range intersected with a centered radial inside the frame {_box}, mask 'Fill flash', own UUID")
_d = [1 for a, b in zip(_tpl.splitlines(), _t.splitlines()) if a != b]
ok(len(_tpl.splitlines()) == len(_t.splitlines()) and len(_d) == 16, f"TC Fill Flash: {len(_d)} lines differ from Mark's file (16 expected)")
ok(f"Version {B.VERSION}." in _t and ">TC<" in _t, "TC Fill Flash: version stamp, group TC")
ok(PR.FILL_NAME in _gt, "guide names TC Fill Flash")

# 2.2: TC Film Sharpness and TC Grain from the Lightroom-saved grain-mask template
_gtpl = (ROOT / "data" / "lrc_grain_mask_template.xmp").read_text(encoding="utf-8")
ok(_gtpl == (ROOT.parent / "kodachrome/src/data/lrc_grain_mask_template.xmp").read_text(encoding="utf-8"),
   "grain-mask template identical to Kodachrome's copy of the Lightroom-saved file")
def _vals(t, k):
    return re.findall(rf'crs:{k}="([^"]*)"', t)
_fs = (REL / "Presets" / "TC_Film_Sharpness.xmp").read_text(encoding="utf-8") if (REL / "Presets" / "TC_Film_Sharpness.xmp").exists() else ""
_gr = (REL / "Presets" / "TC_Grain_35mm.xmp").read_text(encoding="utf-8") if (REL / "Presets" / "TC_Grain_35mm.xmp").exists() else ""
ok(_vals(_fs, "LocalSharpness") == [f"{PR.FS_SHARP / 100:.2f}"] and _vals(_fs, "LocalTexture") == ["-0.30"] and _vals(_fs, "LocalGrain") == ["0"]
   and _vals(_fs, "LumRange") == ["0.000000 0.000000 1.000000 1.000000"] and not _vals(_fs, "GrainAmount")
   and 'crs:CorrectionName="Film sharpness"' in _fs and not _vals(_fs, "PostCropVignetteAmount"),
   f"TC Film Sharpness: one mask 'Film sharpness' over every tone, Sharpness {PR.FS_SHARP}, Texture -30, no grain, no vignette setting")
ok(_vals(_gr, "GrainAmount") == ["6"] and _vals(_gr, "GrainSize") == ["70"] and _vals(_gr, "GrainFrequency") == ["50"]
   and _vals(_gr, "LocalGrain") == [f"{PR.GR_LOCAL}"] and abs(6 + 100 * 1.42 * float(PR.GR_LOCAL) - 26) < 0.05
   and _vals(_gr, "LumRange") == ["0.570000 0.730000 0.830000 0.950000"] and 'crs:CorrectionName="Grain light tones"' in _gr
   and _vals(_gr, "LocalSharpness") == ["0"] and _vals(_gr, "LocalTexture") == ["0"] and not _vals(_gr, "PostCropVignetteAmount"),
   "TC Grain 35mm: global 6, mask 'Grain light tones' (input lightness 57-95, full 73-83) to ~26 at Size 70, no vignette setting")
import difflib
for _n, _t2, _nd in (("TC Film Sharpness", _fs, 16), ("TC Grain 35mm", _gr, 13)):
    _ops = [o for o in difflib.SequenceMatcher(None, _gtpl.splitlines(), _t2.splitlines(), autojunk=False).get_opcodes() if o[0] != "equal"]
    _nch = sum(max(i2 - i1, j2 - j1) for _, i1, i2, j1, j2 in _ops)
    ok(_nch == _nd and all(o[0] in ("replace", "delete") for o in _ops),
       f"{_n}: {_nch} template lines replaced or removed ({_nd} expected: names, IDs, values, ranges, description, grain / vignette lines)")
    ok(f"Version {B.VERSION}." in _t2 and ">TC<" in _t2 and f'crs:UUID="{PR.preset_id(_n)}"' in _t2, f"{_n}: version stamp, group TC, own UUID")
sys.path.insert(0, str(ROOT / "tools"))
import fit_film_sharpness as FS
_sf = FS.seat_fit(4)
ok(_sf[24][2][0] == PR.FS_SHARP and [_sf[mp][2][0] for mp in (12, 14.6, 24, 42)] == [PR.FS_BY_SIZE[k] for k in ("~12 MP", "~16 MP", "~24 MP", "~42 MP")],   # 2.3
   f"TC Film Sharpness reproduces the 4-screen-width fit (Texture -30): 12 / 14.6 / 24 / 42 MP {[_sf[mp][2][0] for mp in (12, 14.6, 24, 42)]}")
ok(all(f"{v}" in PR.FS_DESC for v in PR.FS_BY_SIZE.values()), "TC Film Sharpness description gives the per-size Sharpness")   # 2.3: read from FS_BY_SIZE
_dd = (ROOT / "data" / "technicolor_1949_definition.csv").read_text(encoding="utf-8")
ok("Isham" in _dd and "April 30, 1949" in _dd and "George Eastman Museum" in _dd and "MID-SPP002" in _dd,
   "1949 definition data file names its source and the museum collection")
ok(PR.FS_NAME in _gt and PR.GR_NAME in _gt, "guide names TC Film Sharpness and TC Grain 35mm")

# 2.2 (before release): naming rule and recipes
ok(PR.GR_NAME == "TC Grain 35mm" and PR.preset_id("TC Grain 35mm") == PR._id("TC Grain")
   and 'crs:MaskSyncID="' + PR._id("TC Grain m") + '"' in _gr,
   "TC Grain 35mm: named by the rule (prefix, role, format), keeps the preset and mask IDs of the test name 'TC Grain'")
_names = [re.search(r'<crs:Name>\s*<rdf:Alt>\s*<rdf:li xml:lang="x-default">([^<]*)<', p.read_text(encoding="utf-8")).group(1)
          for p in sorted((REL / "Presets").glob("*.xmp"))]
ok(all(n.startswith("TC ") and (REL / "Presets" / (n.replace(" ", "_") + ".xmp")).exists() for n in _names),
   f"preset names start with the prefix and the files are named after them: {_names}")
import recipes as RC
_re = RC.verify(B.VERSION)
ok(not _re, f"recipes: TC Print 35mm and TC Theater 35mm each equal TC Grain 35mm + TC Film Sharpness's mask + their profile"
   + ("" if not _re else f" - {_re}"))
ok(sorted(p.name for p in (REL / "Recipes").glob("*")) == ["TC_Print_35mm.xmp", "TC_Theater_35mm.xmp"]
   and all(n in _gt for n in RC.RECIPES) and "TC Recipes" in _gt, "Recipes: two files named after the recipes; the guide names them and the group")
_rx = [(REL / "Recipes" / f).read_text(encoding="utf-8") for f in ("TC_Print_35mm.xmp", "TC_Theater_35mm.xmp")]
ok(all(x.count('crs:CorrectionName="Film sharpness"') == 1 and x.count('crs:CorrectionName="Grain light tones"') == 1
       and 'crs:SupportsAmount="False"' in x and f"Version {B.VERSION}." in x for x in _rx),
   "recipes: one Film sharpness and one Grain light tones mask each, no Amount slider, version stamp")
ok("Why a sharpness preset adds blur" in _gt and "not a sharpening effect" in PR.FS_DESC,
   "guide and TC Film Sharpness's description say why the preset softens")

# ---------------------------------------------------------------- 6. privacy / data scan
ALLOWED_BINARY = {f"release/{_MG.OUT_NAME}"}
EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.(?:com|net|org|edu|gov|io|no|ch)\b")
DEV_ONLY = re.compile(r"(?<![\d.])(?:12593|12484)(?![\d])|FilmColors|NSMM|Trumpy|fc_curves|fc_measured", re.I)   # numbers not inside LUT values
found = []
for p in ROOT.rglob("*"):
    if not p.is_file() or "__pycache__" in p.parts: continue
    r = str(p.relative_to(ROOT))
    if p.suffix.lower() in (".pdf", ".jpg", ".jpeg", ".png", ".tif", ".tiff", ".dng", ".webp", ".json") and r not in ALLOWED_BINARY:
        found.append(f"binary or data dump {r}")
    if p.suffix in (".py", ".md", ".txt", ".csv", ".cube", ".xmp"):
        txt = TABLE_RE.sub("", p.read_text(encoding="utf-8", errors="replace"))
        found += [f"e-mail address in {r}" for _ in EMAIL.findall(txt)]
        found += [f"development-only reference in {r}" for _ in DEV_ONLY.findall(txt) if r not in ("check.py", "old/check_1_0.py", "old/check_1_1.py", "old/check_2_0.py", "old/check_2_1.py", "old/check_2_2a.py", "old/check_2_2.py", "old/check_2_3.py")]
ok(not found, f"privacy / data scan: {found or 'clean'}")

# name sweep (2026-12-16): no third-party product names - ../tools/name_sweep.py (SHA-256 fingerprints only)
import subprocess as _sp
_ns = ROOT.parent / "tools" / "name_sweep.py"
if _ns.is_file():
    _r = _sp.run([sys.executable, str(_ns), str(ROOT), str(ROOT.parent / "README.md"), str(ROOT.parent / "LICENSING.md"), str(ROOT.parent / "tools"), "--git-log", "0"], capture_output=True, text=True)
    ok(_r.returncode == 0, (_r.stdout.strip().splitlines() or [_r.stderr[-300:]])[-1])

# README download link (2026-12-16): the top-level README's row links this release's install zip - ../tools/readme_downloads.py
_rd = ROOT.parent / "tools" / "readme_downloads.py"
if _rd.is_file():
    _r = _sp.run([sys.executable, str(_rd), "tc"], capture_output=True, text=True)
    ok(_r.returncode == 0, "\n      ".join(_r.stdout.strip().splitlines() or [_r.stderr[-300:]]))

print("ALL CHECKS OK" if not bad else f"{bad} CHECK(S) FAILED"); sys.exit(1 if bad else 0)
