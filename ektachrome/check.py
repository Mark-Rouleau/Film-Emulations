#!/usr/bin/env python3
"""check.py - Ektachrome regression and sanity checks (must end "ALL CHECKS OK"). Exit code 1 on any failure.

Revision history
  0.1  2026-12-20  first version (test build 0.1). Limits as Gold 200 / TC / Kodachrome where they apply; the hue-order
                   ceiling is the value measured on 0.1 (recorded so it cannot get worse).
  1.2  2026-12-24  E64 Dye-Bleach Print: strong reds keep at least 0.65 of the slide's lightness range in their brighter half and never get
                   darker (measured 0.71-0.91 on the print accepted in test 0.5; 1.1 had 0.20-0.51), on the finished profile; grays, blues, greens and skin-like colors as without the step (3c). 1.1 did not test this. Greens (3c): 72 leaf colors on the finished profile, median
                   strength 1.05-1.20 of E64 Slide's, none over 1.45, hue at most 17 deg bluer (measured 7); the print's green step and E64 Slide's green factor
                   change nothing outside the green band; the factor is what Kodachrome's CORR gives; lightness and hue of the slide's greens kept.
  1.1  2026-12-23  E64 Dye-Bleach Print: the slide checks with neutral grays, plus its own section 3c (contrast between the maker's two
                   figures, printer balance, middle gray, difference from the slide, one profile per recipe). Model 0.5: exposure maps'
                   sources and neutrality, the red fix's reach; skies fed as Adobe Standard renders them (1.0 fed scene color). Step off
                   black: ceiling tightened 4.6 -> 4.1 (measured 4.05 / 3.21). The magazine fit runs on 1.0's slide (see the tool).
                   E64 Magazine Print as a profile: section 3d compares the FINISHED profile with the page (tone, black, gamut), and section 4 allows
                   no tone curve or color slider in any preset or recipe. 1.0's check compared the preset's values, not what they do in front of a
                   profile, and so missed that its blacks were too deep. No profile's black is assumed to be 0 but the page's own.
  1.0  2026-12-21  first release: tools/readme_downloads.py on the top-level README row (was an INFO line).
  0.6  2026-12-21  the guide: rebuilt byte for byte, names everything shipped, gives the shipped numbers; the only PDF allowed.
  0.5  2026-12-21  Recipes/ rebuilt and compared; recipes.verify; one mask of each kind, profile once, curve only in the magazine recipe.
  0.4  2026-12-21  E64 Magazine Print: curve and saturation as presets.py; fit rerun when FOGRA39L.txt is at hand.
  0.3  2026-12-20  model 0.4: cast checked at the CC05 size (middle gray chroma 0.6-1.2, hue 195-230; was 2-5 / 200-240),
                   the reference cast file reproduces, CC05_SCALE as derived; dark-blue step: drift and skies against the
                   stated-E64 scans, no effect on grays / skin / purples / teals; overshoot past ProPhoto white <= 1 %.
                   Step off black: recorded ceiling 4.6 for E64 Slide (was Kodachrome's limit 4.5; Mark: "1"). The node is
                   the darkest red (ProPhoto 1/32, 0, 0): Kodak's sensitivities render saturated dark reds lighter than they
                   go in (found in 0.1, shared with Kodachrome's K64 chain); the full cyan cast partly masked it - 4.40 with
                   the full cast, 4.52 at the CC05 size (4.58 in the encoded table), 4.63 with neutral grays. The dark-blue
                   step has no part in it. Kodachrome's shipped profiles: 2.46-4.40. A ceiling, so it cannot get worse.
  0.2  2026-12-20  E64 Film Sharpness: values as presets.py, mask over every tone, own IDs (not Kodachrome's or TC's);
                   tools/fit_film_sharpness.py --check refits it; MTF traces name their source and tool.
"""
import sys, os, re, filecmp, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent; REL = ROOT / "release"
sys.path.insert(0, str(ROOT)); sys.path.insert(1, str(ROOT / "src")); sys.path.insert(2, str(ROOT.parent / "gold200"))
import build as B, ekta_model as EM, dye_bleach as DB, magazine_page as MP, model as MD, adobe_table as AT
import importlib.util
_spec = importlib.util.spec_from_file_location("ektachrome_presets", ROOT / "presets.py"); PR = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(PR)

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
    subprocess.run([sys.executable, "-I", str(ROOT / "build.py"), tmp], check=True, capture_output=True)
    TT = Path(tmp)
    for sub in ("Profiles", "LUTs (cube)", "Presets", "Recipes"):
        a = sorted(str(p.relative_to(REL / sub)) for p in (REL / sub).rglob("*") if p.is_file())
        c = sorted(str(p.relative_to(TT / sub)) for p in (TT / sub).rglob("*") if p.is_file())
        ok(a == c and len(a) > 0, f"{sub}: same {len(a)} files")
        for n in a:
            if n not in c: continue
            x, y = REL / sub / n, TT / sub / n
            if x.suffix == ".xmp" and sub == "Presets":
                ok(x.read_bytes() == y.read_bytes(), f"{sub}/{n}: identical")
            elif x.suffix == ".xmp":   # profiles and recipes (they embed the profile table)
                tx, ty = x.read_text(encoding="utf-8"), y.read_text(encoding="utf-8")
                ok(TABLE_RE.sub(r"T\1", tx) == TABLE_RE.sub(r"T\1", ty), f"{sub}/{n}: text identical")
                ok(table_of(tx) == table_of(ty), f"{sub}/{n}: decoded table identical")
            else:
                hx, vx = cube_vals(x); hy, vy = cube_vals(y)
                ok(hx == hy and vx.shape == vy.shape and float(np.abs(vx - vy).max()) <= 2e-6, f"{sub}/{n}: identical (values within 2e-6)")
    ok((REL / "README.txt").read_bytes() == (TT / "README.txt").read_bytes(), "release/README.txt identical to a fresh build")
    _G = "Ektachrome_for_Lightroom_Guide.pdf"
    sys.path.append(str(ROOT.parent / "tools")); import same_guide as _SG   # 2026-12-30: same bytes, or same pages, text and pixels
    _d = _SG.pdf_diff((REL / _G).read_bytes(), (TT / _G).read_bytes()) if (REL / _G).is_file() else "missing"; ok(not _d, f"release/{_G} the same as a fresh build {_d}")
for f in ("LICENSE", "LICENSE-CONTENT", "LICENSING.md", "CHANGELOG.md"):
    ok((REL / f).is_file() and filecmp.cmp(REL / f, ROOT / f, shallow=False), f"release/{f} identical to ektachrome/{f}")
ok(filecmp.cmp(ROOT / "LICENSE", ROOT.parent / "LICENSE", shallow=False) and
   filecmp.cmp(ROOT / "LICENSE-CONTENT", ROOT.parent / "LICENSE-CONTENT", shallow=False), "license texts identical to the repository's")
for t in ("lrc_fill_flash_template.xmp", "lrc_grain_mask_template.xmp"):
    ok(filecmp.cmp(ROOT / "data" / t, ROOT.parent / "tc" / "data" / t, shallow=False), f"data/{t} identical to the other films' template")

# ---------------------------------------------------------------- 2. data
for name, src in (("ektachrome64_1977", "E-77"), ("e100", "E-4000")):
    for kind in ("characteristic", "sensitivity", "dyes"):
        head = (ROOT / "data" / f"{name}_{kind}.csv").read_text(encoding="utf-8").splitlines()[0]
        ok(head.startswith("#") and src in head, f"data/{name}_{kind}.csv names its source ({src})")
    ok("ANSI/ISO 5-3-1995" in (ROOT / "data" / f"{name}_statusA_map.csv").read_text(encoding="utf-8"), f"data/{name}_statusA_map.csv names the standard")
for kind in ("characteristic", "sensitivity", "dyes"):
    ok("Ilford" in (ROOT / "data" / f"dye_bleach_{kind}.csv").read_text(encoding="utf-8").splitlines()[0], f"data/dye_bleach_{kind}.csv names its source (Ilford)")
ok("ANSI/ISO 5-3-1995" in (ROOT / "data" / "dye_bleach_statusA_map.csv").read_text(encoding="utf-8"), "data/dye_bleach_statusA_map.csv names the standard")
for _n, _src in (("accurate", "OwlMightyCh/film-scan-calibration"), ("adobe", "ampas/rawtoaces-data")):
    _h = "".join((ROOT / "data" / f"film_exposure_map_{_n}.csv").read_text(encoding="utf-8").splitlines(True)[:4]); _ax, _T, _hu = EM.film_map(_n)
    ok(_src in _h and "E-77" in _h and _T.shape == (97, 97, 3) and np.abs(MD.bilinear(_ax, _T, np.full((1, 2), 1 / 3)) - 1 / 3).max() < 1e-9, f"data/film_exposure_map_{_n}.csv names its sources; neutral exposes the three layers equally")
_ax, _T, _hu = EM.film_map("accurate"); _L = MD.local_film_map(EM.EktaSlide("ektachrome64_1977").film_sens); _q = np.array([[.62, .22], [.80, .12], [.845, .078]])
_d = np.log2(MD.bilinear(_ax, _T, _q)[:, 0] / (MD.bilinear(_L["ax"], _L["T"], _q) * _L["corr"])[:, 0])
ok(-0.35 < _d[0] < -0.15 and np.abs(_d[1:]).max() < 0.01, f"red fix: real reds {_d[0]:+.2f} stop on the red layer; no change past the reddest measured chip ({np.abs(_d[1:]).max():.4f})")
for _n, _src in (("ektachrome64_1977_mtf.csv", "DS-14"), ("kodachrome64_1977_mtf.csv", "DS-29")):
    _h = (ROOT / "data" / _n).read_text(encoding="utf-8")
    ok(_src in _h and "E-77" in _h and "trace_e77_mtf.py" in _h and "not used" in _h, f"data/{_n} names its source, tool and the unused top frame")
for film, box in (("ektachrome64_1977", 64), ("e100", 100)):
    m0 = EM.EktaSlide(film)
    ok(abs(m0.speed - box) / box < 0.03, f"{film}: ISO speed from the traced curves {m0.speed:.1f} (box {box}, within 3 %)")
    h, d = EM._csv(f"{film}_dyes.csv")
    try:
        import colour
        cmf = colour.MSDS_CMFS["CIE 1931 2 Degree Standard Observer"]; ill = colour.SDS_ILLUMINANTS["D50"]
        Y = np.array([cmf[w][1] for w in d[:, 0]]); E = np.array([ill[w] for w in d[:, 0]])
        vd = -np.log10((Y * E * 10 ** -d[:, h.index("neutral")]).sum() / (Y * E).sum())
        ok(abs(vd - 1.0) < 0.02, f"{film}: drawn neutral's visual density under D50 {vd:.3f} (Kodak: 1.0, within 0.02)")
    except ImportError:
        print("INFO  colour-science not installed: visual-density check skipped")

# ---------------------------------------------------------------- 3. profile = model; tone, cast, ends
PP_TO_S = np.linalg.inv(B.SRGB_TO_XYZ) @ np.linalg.inv(B.BRADFORD_D65_D50) @ MD.PROPHOTO_TO_XYZ
OK1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566], [0.0883024619, 0.2817188376, 0.6299787005]])
OK2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]])
def okpp(enc):   # sRGB-curve ProPhoto -> Oklab x100
    return np.cbrt(np.maximum(MD.srgb_decode(enc) @ PP_TO_S.T, 0) @ OK1.T) @ OK2.T * 100
gg = np.linspace(0, 1, 33); R, G, Bb = np.meshgrid(gg, gg, gg, indexing="ij"); X = np.stack([R, G, Bb], -1)
for stem, (pname, _) in B.PROFILES.items():
    xmp = (REL / "Profiles" / f"{stem}.xmp").read_text(encoding="utf-8"); t = table_of(xmp)
    ok(t["div"] == 33 and t["primaries"] == 2 and t["gamma"] == 1, f"{stem}: table 33 points, ProPhoto primaries, sRGB curve")
    tab = np.array(t["samples"], float).reshape(33, 33, 33, 3) / 65535
    model = B.make_model(stem)
    ok(np.abs(tab - model(X.reshape(-1, 3)).reshape(tab.shape)).max() < 1 / 65535 + 1e-9, f"{stem}: table = model at every node")
    MAG = stem == "E64_Magazine_Print"
    if MAG: ok(np.all(np.abs(MD.srgb_decode(tab[0, 0, 0]) - 0.0111) < 2e-4) and np.all(tab[-1, -1, -1] == 1), f"{stem}: black -> the page's (Y 0.0111, {100 * tab[0,0,0,1]:.1f} % in Lightroom's readout), white -> 1")
    else: ok(np.all(tab[0, 0, 0] == 0) and np.all(tab[-1, -1, -1] == 1), f"{stem}: black -> 0, white -> 1 ({tab[0,0,0]}, {tab[-1,-1,-1]})")
    v = np.linspace(0, 1, 256); g = model(np.repeat(v[:, None], 3, 1)); o = okpp(g)
    ok(bool(np.all(np.diff(o[:, 0]) >= -1e-6)), f"{stem}: gray lightness monotonic")
    PRINT = stem == "E64_Dye_Bleach_Print"
    m = EM.EktaSlide(B.FILM, **{k: v for k, v in B.MODEL_OPTS.items() if k != "blues"}); want = okpp(MD.srgb_encode(np.maximum(m._tone(v)[:, None] * m._cast(v), 0)))
    if PRINT: ok(float(np.hypot(o[:, 1], o[:, 2]).max()) < 0.2, f"{stem}: grays neutral (largest chroma {np.hypot(o[:, 1], o[:, 2]).max():.3f})")
    elif MAG: ok(   # above input 0.95 (L 98) the page cannot print a gray cooler than its paper, and the cast fades out
        float(np.hypot(o[:, 1], o[:, 2]).max()) < 1.0 and float(np.abs(o[128:243, 1:] - want[128:243, 1:]).max()) < 0.06, f"{stem}: grays keep the slide's slight cast (largest chroma {np.hypot(o[:, 1], o[:, 2]).max():.2f}; midtones to input 0.95 within {np.abs(o[128:243, 1:] - want[128:243, 1:]).max():.2f} of the slide)")
    else: ok(float(np.abs(o[:, 1:] - want[:, 1:]).max()) < 0.05, f"{stem}: grays carry the film's own cast as designed (max a/b difference {np.abs(o[:, 1:] - want[:, 1:]).max():.3f})")
    i = int(np.argmin(abs(v - MD.MID_DISPLAY))); C = float(np.hypot(*o[i, 1:])); hue = float(np.degrees(np.arctan2(o[i, 2], o[i, 1])) % 360)
    if not PRINT: ok(0.6 <= C <= 1.2 and 195 <= hue <= 230, f"{stem}: middle gray cast chroma {C:.2f}, hue {hue:.0f} (CC05Y-sized, cyan-blue: ~0.9 at hue ~212)")
    _sl = EM.EktaSlide(B.FILM, **B.MODEL_OPTS); raw = (DB.DyeBleachPrint(_sl) if PRINT else MP.MagazinePage(_sl) if MAG else _sl).render(X.reshape(-1, 3)); over = float(raw.max() - 1)
    ok(over <= 0.01, f"{stem}: model output past ProPhoto white at most {max(over, 0) * 100:.2f} % (limit 1 %; clipped in the table)")
    ok(float(np.hypot(*o[-1, 1:])) < 0.05 and float(np.hypot(*o[0, 1:])) < 0.05, f"{stem}: white and black neutral")
    L = okpp(tab.reshape(-1, 3)).reshape(33, 33, 33, 3); Li = okpp(X.reshape(-1, 3)).reshape(33, 33, 33, 3)
    so = max(np.linalg.norm(np.diff(L, axis=a), axis=-1).max() for a in range(3))
    si = max(np.linalg.norm(np.diff(Li, axis=a), axis=-1).max() for a in range(3))
    ok(so <= 15.0, f"{stem}: largest step between neighbouring nodes {so:.1f} Oklab x100 (input {si:.1f}; limit 15)")
    off = max(float(np.linalg.norm(L[1 if a == 0 else 0, 1 if a == 1 else 0, 1 if a == 2 else 0] - L[0, 0, 0])) for a in range(3))
    OFF_BLACK_CEILING = 4.1   # 1.1: tightened from 4.6 (0.3, Mark: "1"): measured 4.05 slide, 3.21 print - the darkest red node
    ok(off <= OFF_BLACK_CEILING, f"{stem}: step off black {off:.2f} (ceiling {OFF_BLACK_CEILING}: the film data's dark-red lift, see notes)")
    # hue order on rings of constant input lightness and chroma (sRGB-gamut inputs)
    worst = 0.0; rings = 0
    for Lr, Cr in ((30, 5), (40, 6), (50, 8), (60, 10), (70, 11), (80, 10)):   # the largest chroma inside sRGB at each lightness
        hh = np.radians(np.arange(0, 360, 1.0)); lab = np.stack([np.full_like(hh, Lr / 100), Cr / 100 * np.cos(hh), Cr / 100 * np.sin(hh)], 1)
        lms = (lab @ np.linalg.inv(OK2).T) ** 3; srgb = lms @ np.linalg.inv(OK1).T
        if (srgb < 0).any() or (srgb > 1).any(): continue
        rings += 1; pp = srgb @ np.linalg.inv(PP_TO_S).T; out = okpp(model(MD.srgb_encode(pp)))
        ho = np.unwrap(np.arctan2(out[:, 2], out[:, 1]))
        worst = max(worst, float(np.degrees(np.max(np.maximum.accumulate(ho) - ho))))
    HUE_CEILING = 1.0
    ok(rings == 6 and worst <= HUE_CEILING, f"{stem}: hue order kept around {rings}/6 rings, L 30-80 (largest backtrack {worst:.2f} deg; ceiling {HUE_CEILING})")
    # LUTs vs profile, each in its own space
    def trilinear(lut, n, rgb):
        p = np.clip(rgb, 0, 1) * (n - 1); i = np.minimum(np.floor(p).astype(int), n - 2); f = p - i; out = 0
        for dr in (0, 1):
            for dg in (0, 1):
                for db in (0, 1):
                    w = (f[:, 0] if dr else 1 - f[:, 0]) * (f[:, 1] if dg else 1 - f[:, 1]) * (f[:, 2] if db else 1 - f[:, 2])
                    out = out + w[:, None] * lut[i[:, 0] + dr, i[:, 1] + dg, i[:, 2] + db]
        return out
    rng = np.random.default_rng(1); x = rng.random((20000, 3))
    for space, n, sub in B.CUBE_SPACES:
        M = B.TO_PROPHOTO[space]; dec, enc = B.CURVE[space]
        fn = f"{stem}.cube" if not sub else f"{stem}_{space.replace(' ', '')}.cube"
        _, cv = cube_vals(REL / "LUTs (cube)" / sub / fn)
        via_cube = dec(trilinear(cv.reshape(n, n, n, 3).transpose(2, 1, 0, 3), n, x)) @ M.T
        pp_in = np.clip(dec(x) @ M.T, 0, 1)
        via_prof = MD.srgb_decode(trilinear(tab, 33, MD.srgb_encode(pp_in)))
        inside = ((via_prof @ np.linalg.inv(M).T >= 0) & (via_prof @ np.linalg.inv(M).T <= 1)).all(1)
        dd = np.linalg.norm(okpp(MD.srgb_encode(np.clip(via_prof[inside], 0, None))) - okpp(MD.srgb_encode(np.clip(via_cube[inside], 0, None))), axis=1)
        ok(np.median(dd) < 0.3 and np.percentile(dd, 99) < 2.0, f"{stem}: {space} LUT vs profile (colors inside {space}): Oklab x100 median {np.median(dd):.3f}, p99 {np.percentile(dd, 99):.3f}")

# ---------------------------------------------------------------- 3b. cast size and dark blues (model 0.4)
_r = subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "reference_cast.py"), "--check"], capture_output=True, text=True)
ok(_r.returncode == 0, (_r.stdout.strip().splitlines() or [_r.stderr[-300:]])[-1])
ok(abs(EM.CC05_SCALE - 0.87 / 2.15) < 1e-12 and B.MODEL_OPTS == dict(keep_cast="relative", cast_scale=EM.CC05_SCALE, blues=True, film_maps=True, greens=EM.GREEN["scale"]),
   f"model options: relative cast x{EM.CC05_SCALE:.3f} (CC05Y 0.87 / relative 2.15), dark-blue step on, two exposure maps, greens x{EM.GREEN['scale']:.3f}")
_hk = lambda o: np.degrees(np.arctan2(o[:, 2], o[:, 1])) % 360
_mb = EM.EktaSlide(B.FILM, **B.MODEL_OPTS); _m0 = EM.EktaSlide(B.FILM, **{k: v for k, v in B.MODEL_OPTS.items() if k != "blues"})
_rng = np.random.default_rng(5); _n = 6000
_lab = np.stack([_rng.uniform(.25, .75, _n), *(lambda C, h: (C * np.cos(h), C * np.sin(h)))(_rng.uniform(.06, .16, _n), np.radians(_rng.uniform(245, 270, _n)))], 1)
_lin = ((_lab @ np.linalg.inv(OK2).T) ** 3) @ np.linalg.inv(OK1).T; _lin = _lin[(_lin >= 0).all(1) & (_lin <= 1).all(1)]
_disp = MD.srgb_encode(np.maximum(_lin @ np.linalg.inv(PP_TO_S).T, 0))
def _drift(o):
    h = _hk(o); md = lambda lo, hi: np.median(h[(o[:, 0] >= lo) & (o[:, 0] < hi)])
    return md(.25, .40) - md(.60, .75)
_o0, _o1 = EM.pp_to_oklab(_m0.render(_disp)), EM.pp_to_oklab(_mb.render(_disp))
ok(abs(_drift(_o1) - 5.05) < 0.5 and _drift(_o0) > 12, f"dark blues: dark-minus-light hue drift {_drift(_o0):.1f} -> {_drift(_o1):.1f} deg (stated-E64 scans 4.6 / 5.5)")
_sc = np.loadtxt(ROOT / "data" / "adobe_sky_colors.csv", delimiter=",", comments="#"); _sc = _sc * (0.35 / (_sc @ EM.YW))[:, None]
_vv = np.linspace(0, 1, 4097); _sv = MD.display_to_scene(np.repeat(MD.srgb_decode(_vv)[:, None], 3, 1))[:, 0]; _f1 = lambda x: np.interp(x, _sv, MD.srgb_decode(_vv))
_hi, _lo = _sc.max(1), _sc.min(1); _dd = np.stack([_f1(_lo) + (_f1(_hi) - _f1(_lo)) * np.where(_hi > _lo, (_sc[:, c] - _lo) / np.maximum(_hi - _lo, 1e-12), 0) for c in range(3)], 1)
_inp = EM.pp_to_oklab(_dd); _sel = (_hk(_inp) > 220) & (_hk(_inp) < 290) & (np.hypot(_inp[:, 1], _inp[:, 2]) > 0.03)
_skyh = float(np.median(_hk(EM.pp_to_oklab(_mb.render(MD.srgb_encode(_dd[_sel]))))))
ok(249.9 <= _skyh <= 261.3, f"skies: median hue {_skyh:.1f} inside the stated-E64 scans' range 249.9-261.3 (median 257.9)")
_keep = np.array([[94, 60, 108], [120, 60, 140], [80, 40, 120], [194, 150, 130], [115, 82, 68], [20, 80, 90], [40, 40, 40], [118, 118, 118], [200, 200, 200]]) / 255.0
_kin = MD.srgb_encode(np.maximum(np.where(_keep <= 0.04045, _keep / 12.92, ((_keep + 0.055) / 1.055) ** 2.4) @ np.linalg.inv(PP_TO_S).T, 0))
ok(float(np.abs(_mb.render(_kin) - _m0.render(_kin)).max()) < 1e-12, "dark-blue step leaves purples, skin, teal and grays unchanged")
_old = EM.EktaSlide(B.FILM, **{k: v for k, v in B.MODEL_OPTS.items() if k != "film_maps"}); _g = np.repeat(np.linspace(0, 1, 101)[:, None], 3, 1)
ok(float(np.abs(okpp(MD.srgb_encode(np.maximum(_mb.render(_g), 0))) - okpp(MD.srgb_encode(np.maximum(_old.render(_g), 0)))).max()) < 0.02, "E64 Slide: grays and tone as in 1.0")

# ---------------------------------------------------------------- 3c. the dye-bleach print
_x, _D = DB.material(); _m = _D.mean(0); _f = lambda t: float(np.interp(-t, -_m, _x)); _mid = 0.8 / (_f(0.6) - _f(1.4)); _rng = _f(0.04) - _f(0.9 * _m.max())
ok(1.05 <= _mid <= 1.15 and 1.90 <= _rng <= 2.05, f"print contrast: midtone {_mid:.2f} (published for the paper 1.15), exposure range {_rng:.2f} (2.05)")
_pr = DB.DyeBleachPrint(_mb); _eighteen = np.full((1, 3), 0.18); _w = _pr.color(np.zeros((1, 3)))[0]; _c = _pr.raw(_eighteen)[0] / _w
_st = float(_mb.raw(_eighteen)[0] @ EM.YW / (_mb.raw(np.full((1, 3), 1e3))[0] @ EM.YW))
ok(np.ptp(_c) / _c.mean() < 0.02 and abs(_c.mean() / _st - 1) < 0.02, f"print of 18 % gray: neutral, and as bright as on the slide ({_c.mean():.3f} / {_st:.3f} of white)")
_a, _b = (okpp(np.clip(MD.srgb_encode(np.maximum(q.render(_g), 0)), 0, 1))[:, 0] for q in (_mb, _pr))
ok(_b[25] < _a[25] - 2 and _b[75] > _a[75] + 4, f"print darker in the shadows and lighter in the highlights than the slide (L {_a[25]:.1f} -> {_b[25]:.1f}, {_a[75]:.1f} -> {_b[75]:.1f})")
_tb = {n: np.array(table_of((REL / "Profiles" / f"{n}.xmp").read_text(encoding="utf-8"))["samples"], float).reshape(33, 33, 33, 3) / 65535 for n in ("E64_Dye_Bleach_Print", "E64_Slide")}
_keepr, _fall = 9.0, 0.0
for _c in ((1, 0, 0), (1, .15, .12), (.85, .1, .12)):          # three artificial reds (encoded sRGB), dark to full, through the finished profiles
    _rx3 = MD.srgb_encode(np.maximum((MD.srgb_decode(np.linspace(.15, 1, 33))[:, None] * MD.srgb_decode(np.array(_c, float))) @ np.linalg.inv(PP_TO_S).T, 0))
    _ra, _rb = (okpp(trilinear(_tb[n], 33, _rx3))[:, 0] for n in ("E64_Dye_Bleach_Print", "E64_Slide")); _keepr = min(_keepr, (_ra[-1] - _ra[16]) / (_rb[-1] - _rb[16])); _fall = min(_fall, float(np.diff(_ra).min()))
ok(_keepr >= .65 and _fall > -.05, f"print: detail kept in bright strong reds {100 * _keepr:.0f} % of the slide's (at least 65; 1.1 kept 20), none gets darker as it brightens")
_calm = MD.srgb_encode(np.maximum(np.where(_keep <= 0.04045, _keep / 12.92, ((_keep + 0.055) / 1.055) ** 2.4)[[3, 4, 5, 6, 7, 8]] @ np.linalg.inv(PP_TO_S).T, 0)); _nr = DB.DyeBleachPrint(_mb, red_lo=None)
_cd = np.abs(okpp(MD.srgb_encode(np.maximum(_pr.render(_calm), 0))) - okpp(MD.srgb_encode(np.maximum(_nr.render(_calm), 0)))).max()
ok(_cd < .15, f"print: the red step leaves skin, teal and grays alone (largest change {_cd:.3f} Oklab x100)")
_lab = np.array([[l, l * s * np.cos(np.radians(h)), l * s * np.sin(np.radians(h))] for l in np.arange(.30, .66, .05) for h in (118, 128, 138) for s in (.12, .17, .22)])
_lf = MD.srgb_encode(np.maximum(((_lab @ np.linalg.inv(OK2).T) ** 3) @ np.linalg.inv(OK1).T @ np.linalg.inv(PP_TO_S).T, 0))
_ga, _gb = (okpp(trilinear(_tb[n], 33, _lf)) for n in ("E64_Dye_Bleach_Print", "E64_Slide")); _cl = lambda z: np.hypot(z[:, 1], z[:, 2]) / z[:, 0]
_gr = _cl(_ga) / _cl(_gb); _gh = (_hk(_ga) - _hk(_gb) + 180) % 360 - 180
ok(1.05 <= np.median(_gr) <= 1.20 and _gr.max() <= 1.45 and _gh.max() <= 17, f"print: leaf greens x{np.median(_gr):.2f} of E64 Slide's strength (1.05-1.20; at most x{_gr.max():.2f}), at most {_gh.max():+.0f} deg bluer")
_rd = np.random.default_rng(3).random((4000, 3)); _shown = _mb.render(_rd); _out = EM.green_weight(EM.oklab_signed(_shown)) == 0; _p1, _p0 = _pr.render(_rd), _pr._print(_rd)
ok(np.array_equal(_p1[_out], _p0[_out]) and .3 < _out.mean() < .95, f"print: the green step leaves everything outside its band exactly alone ({100 * _out.mean():.0f} % of random colors)")
_s0 = _mb.render(_rd, greens=False); _b0, _b1 = EM.oklab_signed(_s0), EM.oklab_signed(_shown); _w = EM.green_weight(_b0); _in = (_w > .999) & (_shown > 0).all(1); _rt = np.hypot(_b1[_in, 1], _b1[_in, 2]) / np.hypot(_b0[_in, 1], _b0[_in, 2])
ok(np.array_equal(_shown[_w == 0], _s0[_w == 0]) and _in.sum() > 200 and np.abs(_rt - EM.GREEN["scale"]).max() < 1e-3 and np.abs(_b1[_in, 0] - _b0[_in, 0]).max() < 1e-4,
   f"E64 Slide: greens x{_rt.min():.3f}-{_rt.max():.3f}, same lightness; other colors exactly alone")
_kc = [float(q) for q in re.findall(r"dict\(green=([0-9.]+)", (ROOT.parent / "kodachrome" / "src" / "kodak_model.py").read_text(encoding="utf-8"))]
ok(len(_kc) == 2 and abs(EM.GREEN["scale"] - (_kc[0] * _kc[1]) ** .5) < 1e-9, f"E64 Slide: green factor = geometric mean of Kodachrome's archive factors {_kc}")
_before = okpp(MD.srgb_encode(np.maximum(_mb.render(_kin), 0)))
ok(np.array_equal(_before, okpp(MD.srgb_encode(np.maximum(EM.EktaSlide(B.FILM, **B.MODEL_OPTS).render(_kin), 0)))), "rendering a print leaves the slide model as it was")

# ---------------------------------------------------------------- 3d. the magazine page, measured on the finished profile
_mt = np.array(table_of((REL / "Profiles" / "E64_Magazine_Print.xmp").read_text(encoding="utf-8"))["samples"], float) / 65535; _st3 = np.array(table_of((REL / "Profiles" / "E64_Slide.xmp").read_text(encoding="utf-8"))["samples"], float) / 65535
_my, _sy = (MD.srgb_decode(t) @ EM.YW / EM.YW.sum() for t in (_mt, _st3)); _i = np.arange(33) * (33 * 33 + 33 + 1); _yb, _, _, _C = MP.load_gamut()
ok(np.abs(np.cbrt(_my[_i]) - np.cbrt(_yb + (1 - _yb) * _sy[_i])).max() < 0.002, f"magazine page: every gray is the slide's gray with the page's black (Y {_yb}) added, in the finished profile (largest lightness error {100 * np.abs(np.cbrt(_my[_i]) - np.cbrt(_yb + (1 - _yb) * _sy[_i])).max():.2f})")
_mp = MP.MagazinePage(_mb); _o = MP.xyz_to_oklab(MD.srgb_decode(_mt) @ MD.PROPHOTO_TO_XYZ.T); _ov = 100 * (np.hypot(_o[:, 1], _o[:, 2]) - _mp.limit(_o))
_so = MP.xyz_to_oklab(_yb * MP.D50 + (1 - _yb) * MD.srgb_decode(_st3) @ MD.PROPHOTO_TO_XYZ.T); _in = np.hypot(_so[:, 1], _so[:, 2]) < 0.98 * _mp.limit(_so)
ok(_ov.max() < 0.15, f"magazine page: no color past what the inks print (largest excess {max(_ov.max(), 0):.2f} Oklab x100)")
ok(100 * np.abs(_o[_in] - _so[_in]).max() < 0.15 and 0.05 < 1 - _in.mean() < 0.95, f"magazine page: colors the page can print are left alone ({100 * _in.mean():.0f} % of the table's nodes)")
_fg = ROOT.parent.parent / "ekta_src" / "FOGRA39L.txt"; _fg = Path(os.environ.get("FOGRA39L", _fg))
if _fg.is_file():
    _r = subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "magazine_page_gamut.py"), str(_fg), "--check"], capture_output=True, text=True)
    ok(_r.returncode == 0, (_r.stdout.strip().splitlines() or [_r.stderr[-300:]])[-1])
else:
    print("INFO  FOGRA39L.txt not found: data/magazine_page_gamut.csv not recomputed (set FOGRA39L to its path)")

# ---------------------------------------------------------------- 4. presets, version, names
_tone = re.compile(r"ToneCurve|SaturationAdjustment|HueAdjustment|LuminanceAdjustment|crs:(?:Saturation|Vibrance|Contrast2012|Highlights2012|Shadows2012|Whites2012|Blacks2012|Exposure2012|Parametric\w+)=\"(?!0|\+0)")
_hits = {p.name: sorted(set(_tone.findall(TABLE_RE.sub("", p.read_text(encoding="utf-8"))))) for d in ("Presets", "Recipes") for p in (REL / d).glob("*.xmp")}
ok(not any(_hits.values()) and not (REL / "Presets" / "E64_Magazine_Print.xmp").exists(), f"no preset or recipe sets global tone or color (Lightroom applies those before the profile) { {k: v for k, v in _hits.items() if v} or ''}")
ok(PR.GR_AMOUNT == round(PR.KC_AMOUNT * PR.GR_RMS / PR.KC_RMS), f"E64 Grain 35mm Amount {PR.GR_AMOUNT} = Kodachrome 64's {PR.KC_AMOUNT} x rms {PR.GR_RMS}/{PR.KC_RMS}")
kc = (ROOT.parent / "kodachrome" / "release" / "Presets" / "KC_Grain_35mm.xmp").read_text(encoding="utf-8")
ok(f'crs:GrainAmount="{PR.KC_AMOUNT}"' in kc and f'LocalGrain="{PR.KC_LOCAL}"' in kc and 'crs:GrainSize="14"' in kc,
   "Kodachrome's shipped KC Grain 35mm still has the values E64 Grain 35mm is scaled from")
gx = (REL / "Presets" / "E64_Grain_35mm.xmp").read_text(encoding="utf-8")
ok(f'crs:GrainAmount="{PR.GR_AMOUNT}"' in gx and f'LocalGrain="{PR.GR_LOCAL}"' in gx and PR.GR_RANGE in gx, "E64 Grain 35mm: values and mask range as presets.py")
fx = (REL / "Presets" / "E64_Film_Sharpness.xmp").read_text(encoding="utf-8")
ok(f'crs:Texture="{PR.FS_TEXTURE}"' in fx and f'crs:LocalSharpness="{PR.FS_SHARP:.2f}"' in fx and 'crs:LumRange="0.000000 0.000000 1.000000 1.000000"' in fx
   and 'crs:CorrectionName="Film sharpness"' in fx and "GrainAmount" not in fx and 'crs:LocalGrain="0"' in fx,
   f"E64 Film Sharpness: mask Sharpness {PR.FS_SHARP} over every tone, Texture {PR.FS_TEXTURE}, no grain")
_ids = lambda t: set(re.findall(r'(?:CorrectionSyncID|MaskSyncID)="([0-9A-F]{32})"', t))
_other = set()
for _q in (ROOT.parent / "kodachrome" / "release" / "Presets").glob("KC_Film_Sharpness_*.xmp"): _other |= _ids(_q.read_text(encoding="utf-8"))
_q = ROOT.parent / "tc" / "release" / "Presets" / "TC_Film_Sharpness.xmp"
if _q.is_file(): _other |= _ids(_q.read_text(encoding="utf-8"))
ok(len(_ids(fx)) == 2 and not (_ids(fx) & _other) and not (_ids(fx) & _ids(gx)), "E64 Film Sharpness: its own mask IDs (not Kodachrome's, TC's or E64 Grain's)")
_r = subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "fit_film_sharpness.py"), "--check"], capture_output=True, text=True)
ok(_r.returncode == 0, (_r.stdout.strip().splitlines() or [_r.stderr[-300:]])[-1])
V = B.VERSION; stamp = f"Version {V}."
for p in list((REL / "Profiles").glob("*.xmp")) + list((REL / "Presets").glob("*.xmp")) + list((REL / "Recipes").glob("*.xmp")):
    ok(stamp in p.read_text(encoding="utf-8"), f"{p.name}: description ends '{stamp}'")
ok(re.search(rf"\bv{re.escape(V)}\b", (ROOT / "README.md").read_text(encoding="utf-8").splitlines()[0]) is not None, f"README.md title names v{V}")
ok([s for s in (ROOT / "CHANGELOG.md").read_text(encoding="utf-8").split("\n## ")[1:] if not s.startswith("Repository only")][0].startswith(V), f"CHANGELOG.md's newest release entry is {V}")
ok((REL / "README.txt").read_text(encoding="utf-8").startswith(f"Ektachrome for Lightroom {V}"), f"release/README.txt names {V}")

_spec = importlib.util.spec_from_file_location("ektachrome_recipes", ROOT / "recipes.py"); RC = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(RC)
_re = RC.verify(V, str(REL))
ok(not _re, f"recipes: all three equal their presets (settings, masks) + their profile {_re or ''}")
_rx = {f.name: f.read_text(encoding="utf-8") for f in (REL / "Recipes").glob("*.xmp")}
_uid = {n: re.search(r'crs:UUID="(\w+)"', (REL / "Profiles" / f"{n}.xmp").read_text(encoding="utf-8")).group(1) for n in B.PROFILES}
_pof = {"E64_Slide_35mm.xmp": "E64_Slide", "E64_Magazine_Print_35mm.xmp": "E64_Magazine_Print", "E64_Dye_Bleach_Print_35mm.xmp": "E64_Dye_Bleach_Print"}
ok(len(set(_uid.values())) == 3 and all((u in t) == (_pof[n] == q) for n, t in _rx.items() for q, u in _uid.items()), "recipes: each holds its own profile and no other")
ok(sorted(_rx) == ["E64_Dye_Bleach_Print_35mm.xmp", "E64_Magazine_Print_35mm.xmp", "E64_Slide_35mm.xmp"] and all(t.count("<crs:MaskGroupBasedCorrections>") == 1 and t.count('crs:CorrectionName="Film sharpness"') == 1
   and t.count('crs:CorrectionName="Grain highlights"') == 1 and 'crs:SupportsAmount="False"' in t and t.count("<crs:Look>") == 1 for t in _rx.values()),
   "recipes: three files; one Film sharpness and one Grain highlights mask each, the profile embedded once, no Amount slider")
import pymupdf as _pm
_gt = " ".join("".join(pg.get_text() for pg in _pm.open(str(REL / "Ektachrome_for_Lightroom_Guide.pdf"))).split())   # whitespace collapsed: lines break inside numbers
_need = [f"Version {V}", "E64 Slide", PR.FS_NAME, PR.GR_NAME, PR.FILL_NAME, *RC.RECIPES, *(n for n, _ in B.PROFILES.values()), *(f"{q}.cube" for q in B.PROFILES), "_DisplayP3", "_ProPhoto"]
ok(all(n.replace(" - ", " – ") in _gt for n in _need), f"guide names version {V}, every profile, and recipe, and the LUT files {[n for n in _need if n not in _gt]}")
ok("-51" in _gt and "-7" in _gt and "1.96" in _gt and "0.88" in _gt and f"{-EM.BLUE_DH[True]:.1f}" in _gt and f"{_mid:.2f} and {_rng:.2f}" in _gt, "guide gives the shipped numbers (sharpness -51 / -7, page black density 1.96, cast 0.88, dark blues, print contrast)")
# privacy / data scan: no binaries or dumps, no e-mail addresses, no development-only files
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
found = []
for p in ROOT.rglob("*"):
    if not p.is_file() or "__pycache__" in p.parts: continue
    r = str(p.relative_to(ROOT))
    if p.suffix.lower() in (".pdf", ".jpg", ".jpeg", ".png", ".tif", ".tiff", ".dng", ".webp", ".json", ".npy", ".zip", ".rar", ".q60"):
        if r != "release/Ektachrome_for_Lightroom_Guide.pdf": found.append(f"binary or data dump {r}")
    if p.suffix in (".py", ".md", ".txt", ".csv", ".cube", ".xmp"):
        txt = TABLE_RE.sub("", p.read_text(encoding="utf-8", errors="replace"))
        found += [f"e-mail address in {r}" for _ in EMAIL.findall(txt)]
ok(not found, f"privacy / data scan: {found or 'clean'}")

_ns = ROOT.parent / "tools" / "name_sweep.py"
if _ns.is_file():
    _r = subprocess.run([sys.executable, str(_ns), str(ROOT), str(ROOT.parent / "README.md"), str(ROOT.parent / "LICENSING.md"), str(ROOT.parent / "tools"), "--git-log", "0"], capture_output=True, text=True)
    ok(_r.returncode == 0, (_r.stdout.strip().splitlines() or [_r.stderr[-300:]])[-1])
_rd = ROOT.parent / "tools" / "readme_downloads.py"   # 1.0: the top-level README row links this release's zip
_r = subprocess.run([sys.executable, str(_rd), "ektachrome"], capture_output=True, text=True)
ok(_r.returncode == 0, "\n      ".join(_r.stdout.strip().splitlines() or [_r.stderr[-300:]]))

print("ALL CHECKS OK" if not bad else f"{bad} CHECK(S) FAILED"); sys.exit(1 if bad else 0)
