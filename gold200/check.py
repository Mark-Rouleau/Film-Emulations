#!/usr/bin/env python3
"""check.py - Gold 200 regression and sanity checks (must end "ALL CHECKS OK"). Exit code 1 on any failure.

  1. Rebuild (build.py into a temporary folder) and compare with release/: profile text exactly apart from the
     compressed table bytes (zlib builds differ), decoded tables value for value, LUTs by value (within 2e-6),
     license files and CHANGELOG identical to the folder's own.
  2. Kodak data: every trace names its Kodak source; the digitized film curves give an ISO 5800 speed within
     10 % of 200, and Kodak's Log H Ref gives a red density inside Kodak's gray-card range (0.85-1.05).
  3. Model: 18% gray prints at display middle gray; grays neutral from black to white; black -> 0, white -> 1;
     the gray scale rises monotonically.
  4. Shipped files agree with the model: the profile table equals the model at its nodes; the sRGB LUT gives
     the same colors as the profile table for sRGB input (Oklab median < 0.002, 99th percentile < 0.02).
  4b. Grain presets: effective Amount at middle gray follows presets.py's rule; masks fit the tone curve and follow
      Lightroom's mask rules; version stamp; empty copyright field (T-MAX convention).
  5. Version: build.py's VERSION heads CHANGELOG.md and appears in README.md and release/README.txt.
  6. Privacy / data scan over gold200/: no images, PDFs (Kodak's data sheets are not redistributed) or
     e-mail addresses.
Informational: the gray-scale crossover before gray balance, and how many colors go past sRGB / Display P3.

Revision history
  0.1.0  2026-11-26  first version.
  0.2.0  2026-11-26  grain presets: rebuilt and compared; Amounts follow presets.py's rule (fixed list as a regression
                     guard); version stamp and empty copyright field.
  0.3.0  2026-11-27  grain presets from presets.py 1.1: new expected Amounts, Size 70, PGI factors.
  0.4.0  2026-11-27  masked grain presets (presets.py 1.2): effective Amount at middle gray, mask fit, mask rules,
                     tone curve shape, Grain Off without masks.
  0.5.0  2026-11-27  renamed profile files; three masks, fit within 0.5 levels; profile UUID kept from 0.1.0.
  0.6.0  2026-11-27  film-exposure neutrality check (model.py 1.1).
  0.7.0  2026-11-27  second profile "Gold 200 + EDGE" (model.py 1.2): model, table and LUT checks for each paper; EDGE
                     data (E-7020) source and dye peaks; film curves non-decreasing in the model; EDGE grain presets
                     (own masks; fit within 0.55 levels - three positive masks reach 0.52 at best on EDGE's curve,
                     tools/fit_masks.py 1.1; Endura stays at 0.5); EDGE profile name and UUID.
  0.8.0  2026-11-28  grain presets at the new level (presets.py 1.5): Amounts at middle gray, measured-link constants;
                     fit tolerance in levels uses the Size 70 measurement (0.1224 levels per Amount; was T-MAX's 0.1692).
  0.12.0 2026-11-28  model.py 1.7: stand-in dye data (sources, stated fit and Status M errors, monotone amounts); interlayer
                     green-only 0.42; all-hue smoothness away from black.
  0.11.0 2026-11-28  interlayer values checked as off (model.py 1.6).
  1.0 2026-12-05  grain presets: two masks (EDGE), refitted, still within the 0.55-level tolerance; the comparison with the
                     former 24 MP presets checks global settings, UUID and mask IDs only.
                     G200 Fill Flash: values (Amount 100, Exposure = log2(1 + 2^-0.5), Shadows +85, no color), Mark's mask
                     (depth range, intersected radial, centered inside the frame, feather 74) and only 16 lines changed from his file; named in the guide.
  1.1 2026-12-12  G200 Film Sharpness (presets.py 1.9): exactly Texture +30 / Sharpening 0 / 1.0 / 25, no mask, no Amount
                     slider, own UUID; not counted as a grain preset; tools/fit_film_sharpness.py's model: the shipped
                     setting lowers the mean error against Lightroom's default sharpening in every print case and stays
                     inside the negative-only fit (Texture <= 46, Sharpening <= 6). Data-header rule for
                     data/farbwelt200_mtf.csv (Kodak publication 0087/00) and its curve's stated readings; named in the guide.
  1.2 2026-12-13  presets.py 1.10: exactly the eight expected presets, each file named after its preset; G200 Film
                     Sharpness 120 AA (Sharpening 30 / 1.0 / 25 + Texture +28, no mask, no Amount slider): for 120 with an
                     AA filter its mean error is below Lightroom's default and the 35 mm setting in every print case, and
                     it is the best-by-worst-case setting for the good enlarger (tools/fit_film_sharpness.py 1.1); G200
                     Edge Burn: TMax100 Edge Burn's Post-Crop Vignette settings only, Amount slider; G200 Reset: G200 Grain
                     Off's internal ID, no Amount slider, covers every global setting the other presets set; fill-flash
                     mask named "Fill flash". Kept 1.1 as old/check_1.1.py.
  1.3 2026-12-13  Recipes/ rebuilt and compared; recipes.py verify: each of the three recipes = its profile (embedded as a
                     Look) + its grain preset with the same masks and IDs + its film sharpness settings, no Amount slider;
                     the guide names them. Kept 1.2 as old/check_1.2.py.
  1.4 2026-12-23  one profile (the warm and bright versions are dropped). New: the reds (model.py 1.10, film_map="reds"):
                     without film_map the model still equals 1.6; grays unchanged from 1.3; colors other than reds move by
                     under 1 Oklab unit (x100); the shipped table = the test profile Mark accepted (tests/accepted_1.4.csv).
                     Kept 1.3 as old/check_1.3.py.
  2.0 2026-12-28  two profiles, Gold 200 Print and Gold 200 Scan (negative_model.py 2.2). New: both tables equal the ones approved
                     as tests (APPROVED hashes); the print's gray scale is Lab Print's; its greens have the scan's color at the
                     print's lightness and nothing else moves; without the greens step the scan equals
                     Gold 200 Scan 1.0, and with it only hues near 85-170 change; the scan's own smoothness limits and look; CC BY-SA
                     text and credits in every file. model.py's 1.4 checks stay, on the model (other films use it): its table still equals
                     Lab Print's. Kept 1.5 as old/check_1.5.py.
  0.13.1 2026-12-01  Display P3 and ProPhoto LUTs checked against the profile in their own space and curve (ProPhoto =
                     ROMM gamma 1.8, as ProPhoto RGB documents; the 0.13.0 ProPhoto LUTs, sRGB curve, fail it: Oklab
                     median 0.021, p99 0.068).
  0.13.0 2026-11-29  model.py 1.8: Status M negative and interlayer off checked; model output identical to old/model_1.6.py
                     at every table node (0.11.0's color); per-profile models (build.make_model): grays neutral for the
                     neutral profile, a measured warm cast for the warm one ("Gold 200 Lab Print, warm"); smoothness on the shipped
                     profiles; Endura no longer shipped (no Endura profile, LUT or grain preset); profile names "Gold 200 Lab Print" (EDGE UUID kept) and "..., warm". All-hue smoothness also
                     reported inside / past Rec.2020 (INFO); the limit (10) still covers all colors.
                     Kept 0.12.0 as old/check_0.12.0.py. Grain presets: one per format (presets.py 1.7) - the former 24 MP
                     presets renamed, settings, masks and IDs checked against old/presets_1.6.py. Data-header rule for
                     data/adobe_standard_grayscale_ramp.csv (model.py 1.9 research curve; not used by the profiles).
                     Bright profiles (print 2/3 stop lighter): middle gray L* 65-67, grays neutral, warm cast measured
                     against the bright neutral profile, names and UUIDs; smoothness checks cover them (PMODELS).
                     Guide (make_guide.py 1.0): rebuilt byte for byte; names the version and every profile and preset.
                     Preset names without "EDGE" (presets.py 1.7), IDs checked against the former EDGE 24 MP presets.
  0.10.0 2026-11-28  model.py 1.5 (local camera -> film fit): floor-check color changed (the old one no longer reaches
                     below the curve); smoothness measured where visible (limit 8) plus the step off black (limit 3).
  1.5 2026-12-25  grain at Size 25: new Amounts, links and index factors (4x6 print); descriptions give the Amount per file
                     size; IDs still those of 1.4. 1.4 kept as old/check_1.4.py.
  0.9.1  2026-11-28  interlayer floor (model.py 1.4) and a smoothness check through saturated greens (Mark's green
                     artifacts on Gold 200 + EDGE).
  0.9.0  2026-11-28  model.py 1.3: Status A map files (source, size, stated error) and the interlayer effect (patent
                     values, neutrals unchanged, single-layer gradation 1 + value); README title names the version.
"""
import filecmp, math, os, re, subprocess, sys, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent; REL = ROOT / "release"
sys.path.insert(0, str(ROOT))
import adobe_table as AT, build as B, model as MD, negative_model as NM
import hashlib

# SHA-256 of the 33^3 table values. Changing one is a change of look: do it on purpose.
APPROVED = {"Gold200_Print": "e1b3fe03ffbcd07035004bfae4d674fbcabd8fcc280a970737522f8a3fc91952",       # print test 0.7: greens in the scan's color (negative_model.py 2.2)
            "Gold200_Scan": "07d25414efc4d8895741c70d524cff73be482e7c983a1f9932d8b089b6861b29"}        # Scan 1.0 with the same greens step
PRINT_PLAIN = "e47798e7077f7b611f68b35e01fcedc195683d63acb5c653ad3c0ab0bed7bde8"                       # the print without step 7 (print test 0.5, greens lean measured in 5000-7500 K)
SCAN_1_0 = "72e133665d675a7a1f1c5d39764b4ad3164d41c782395f405ff9dddb7c60f015"                          # Gold 200 Scan 1.0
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
    T = Path(tmp)
    for sub in ("Profiles", "LUTs (cube)", "Presets", "Recipes"):   # 1.3: Recipes (compared as profiles: text + decoded table)
        a = sorted(str(p.relative_to(REL / sub)) for p in (REL / sub).rglob("*") if p.is_file())
        c = sorted(str(p.relative_to(T / sub)) for p in (T / sub).rglob("*") if p.is_file())
        ok(a == c and len(a) > 0, f"{sub}: same {len(a)} files")
        for n in a:
            if n not in c: continue
            x, y = REL / sub / n, T / sub / n
            if sub == "Presets":
                ok(x.read_bytes() == y.read_bytes(), f"{sub}/{n}: identical")
            elif x.suffix == ".xmp":
                tx, ty = x.read_text(encoding="utf-8"), y.read_text(encoding="utf-8")
                ok(TABLE_RE.sub(r"T\1", tx) == TABLE_RE.sub(r"T\1", ty), f"{sub}/{n}: text identical")
                ok(table_of(tx) == table_of(ty), f"{sub}/{n}: decoded table identical")
            else:
                hx, vx = cube_vals(x); hy, vy = cube_vals(y)
                ok(hx == hy and vx.shape == vy.shape and float(np.abs(vx - vy).max()) <= 2e-6, f"{sub}/{n}: identical (values within 2e-6)")
    import make_guide as MG                 # 0.13.0: the guide is rebuilt byte for byte (reportlab invariant mode)
    g = REL / MG.OUT_NAME
    sys.path.append(str(ROOT.parent / "tools")); import same_guide as _SG   # 2026-12-30: same bytes, or same pages, text and pixels
    _d = _SG.pdf_diff(g.read_bytes(), (T / MG.OUT_NAME).read_bytes()) if g.exists() else "missing"; ok(not _d, f"{MG.OUT_NAME}: the same as a fresh build {_d}")
for f in ("LICENSE", "LICENSE-CONTENT", "LICENSING.md", "CHANGELOG.md"):
    ok((REL / f).is_file() and filecmp.cmp(REL / f, ROOT / f, shallow=False), f"release/{f} identical to gold200/{f}")
ok(filecmp.cmp(ROOT / "LICENSE", ROOT.parent / "LICENSE", shallow=False) and
   (ROOT / "LICENSE-CONTENT").read_text(encoding="utf-8").startswith("Creative Commons Attribution-ShareAlike 4.0 International"), "LICENSE is the repository's MIT text; LICENSE-CONTENT is CC BY-SA 4.0")

# ---------------------------------------------------------------- 2. Kodak data
for p in sorted((ROOT / "data").glob("*.csv")):
    head = p.read_text(encoding="utf-8").splitlines()[0]
    src = (any(f"Kodak publication {k}" in head for k in ("E-7022", "E-4070", "E-7020", "0087/00")) or p.name == "adobe_standard_grayscale_measured.csv"
           or (p.name.endswith("_statusA_map.csv") and "ANSI/ISO 5-3-1995" in (full := " ".join(p.read_text(encoding="utf-8").splitlines()[:7]))
               and "Kodak's dye spectra" in full)
           or (p.name == "adobe_standard_grayscale_ramp.csv" and "synthetic raw" in head and "make_ramp_dng.py" in head)  # 1.9 curve
           or (p.name == "vision3_250d_dyes.csv" and "KODAK VISION3 250D" in head)                      # 0.12.0
           or (p.name == "gold200_standin_dyes.csv" and "E-7022" in (full := " ".join(p.read_text(encoding="utf-8").splitlines()[:5]))
               and "vision3_250d_dyes.csv" in full)
           or (p.name == "gold200_layer_dye_amounts.csv" and "E-7022" in (full := " ".join(p.read_text(encoding="utf-8").splitlines()[:6]))
               and "ANSI/ISO 5-3-1995" in full)
           or (p.name == "film_exposure_map_reds.csv" and "E-7022" in (full := " ".join(p.read_text(encoding="utf-8").splitlines()[:5]))
               and "CC BY 4.0" in full)
           or (p.name == "camera_map.csv" and all(k in "".join(l for l in open(p, encoding="utf-8") if l[0] == "#") for k in ("rawtoaces", "OwlMightyCh", "E-7022"))))   # 2.0
    ok(src, f"data/{p.name}: source in header")
c = MD.read_csv("gold200_characteristic.csv"); x = c["log_exposure_lux_s"]
H = {}
for ch in ("red", "green", "blue"):
    D = c[f"density_{ch}"]; H[ch] = float(np.interp(D[:3].mean() + 0.15, D, x))
Hm = 10 ** ((H["green"] + max(H.values())) / 2); iso = 2 ** 0.5 / Hm
ok(180 <= iso <= 220, f"ISO 5800 speed from the digitized curves: {iso:.0f} (Kodak: 200)")
dref = float(np.interp(MD.LOGH_REF, x, c["density_red"]))
ok(0.85 <= dref <= 1.05, f"red density at Log H Ref {MD.LOGH_REF}: {dref:.3f} (Kodak gray card 0.85-1.05)")
for paper in MD.PAPERS:
    pk = [float(MD.read_csv(f"{paper}_dye_{d}.csv")["wavelength_nm"][np.argmax(MD.read_csv(f"{paper}_dye_{d}.csv")["diffuse_density"])]) for d in ("yellow", "magenta", "cyan")]
    pc = MD.read_csv(f"{paper}_characteristic.csv")
    dmax = [float(pc[f"density_{l}"].max()) for l in ("red", "green", "blue")]
    ok(pk == [445.0, 550.0, 650.0] and all(2.0 < d < 3.0 for d in dmax), f"{paper} paper: dye peaks {pk} nm, top densities R/G/B {np.round(dmax, 2).tolist()}")

# ---------------------------------------------------------------- 3. model
MODELS = {paper: MD.GoldPrint(paper) for paper in MD.PAPERS}
PMODELS = {stem: B.make_model(stem) for stem in B.PROFILES}          # 0.13.0: the model behind each shipped profile
m = MODELS["endura"]
ok(bool(np.all(np.diff(m.f_D, axis=1) >= 0)), "film curves non-decreasing in the model (model.py 1.2)")
# 1.3: interlayer effect - neutrals untouched, single-layer gradation x(1 + INTERLAYER)
ok(list(MD.INTERLAYER) == [0.0, 0.0, 0.0] and MD.NEGATIVE == "status_m",
   f"interlayer off and Status M negative (0.13.0, model.py 1.8 = 1.6's color): {list(MD.INTERLAYER)}, {MD.NEGATIVE}")
# 0.13.0: identical to model 1.6 (Gold 200 0.11.0) at every profile-table node, both papers
_src = (ROOT / "old" / "model_1.6.py").read_text(encoding="utf-8")
_src = re.sub(r"^HERE = .*$", f"HERE = {str(ROOT)!r}", _src, count=1, flags=re.M)
_m16 = {}; exec(compile(_src, "old/model_1.6.py", "exec"), _m16)
_gg = np.linspace(0, 1, 33); _X = np.stack(np.meshgrid(_gg, _gg, _gg, indexing="ij"), -1).reshape(-1, 3)
for paper in MD.PAPERS:
    _d = float(np.abs(MODELS[paper](_X) - _m16["GoldPrint"](paper)(_X)).max())
    ok(_d == 0.0, f"{paper}: model 1.8 equals model 1.6 (0.11.0) at every table node (max difference {_d})")
# 0.12.0: stand-in dyes - stated fit quality, exact Status M, monotone layer amounts, neutral printing
_t = lambda n, k: " ".join(open(MD.os.path.join(MD.DATA, n), encoding="utf-8").read().splitlines()[:k])
_rms = float(re.search(r"rms ([0-9.]+), max", _t("gold200_standin_dyes.csv", 5)).group(1))
ok(_rms <= 0.02, f"stand-in dyes fit Gold 200's neutral within 0.02 density rms ({_rms})")
_ctl = float(re.search(r"rms ([0-9.]+)\.", _t("vision3_250d_dyes.csv", 5)).group(1))
ok(_ctl <= 0.005, f"VISION3 control: its neutral is the sum of its dyes within 0.005 rms ({_ctl})")
_sme = float(re.search(r"Worst Status M error ([0-9]+\.[0-9]+)", _t("gold200_layer_dye_amounts.csv", 6)).group(1))
ok(_sme <= 0.001, f"layer dye amounts reproduce Kodak's Status M curves ({_sme})")
ok(bool(np.all(np.diff(m.layer_amt, axis=1) >= 0)), "layer dye amounts non-decreasing with exposure")
ok(m.neg_dyes.shape == (3, len(MD.WL)) and bool(np.all(np.isfinite(m.neg_dyes))), "stand-in dyes on the model's wavelength grid")
_n = np.full((5, 3), 0.18) * np.array([[0.1], [0.5], [1], [2], [4]])
ok(np.allclose(m.logH_from_scene(_n), MD.LOGH_REF + np.log10(m.film_exposure(_n) / 0.18), atol=1e-12), "interlayer effect leaves neutral exposures unchanged")
_b = np.full((1, 3), 0.18); _g = []
for i in range(3):
    d = np.zeros((1, 3)); d[0, i] = 1e-4
    # change one layer's log exposure and measure that layer's response through the model's rule
    e = m.film_exposure(_b); L = MD.LOGH_REF + np.log10(e / 0.18); Lp = L + d
    mm = Lp.mean(-1, keepdims=True); out = Lp + MD.INTERLAYER * (Lp - (3 * mm - Lp) / 2)
    mm0 = L.mean(-1, keepdims=True); out0 = L + MD.INTERLAYER * (L - (3 * mm0 - L) / 2)
    _g.append(float((out - out0)[0, i] / 1e-4))
ok(np.allclose(_g, 1 + MD.INTERLAYER, atol=1e-9), f"single-layer gradation x{np.round(_g, 3).tolist()} = 1 + interlayer")
# 0.9.1 (model 1.4): a layer below the curve's bottom does not feed the interlayer term (Mark's green artifacts)
_lo = m.f_logH.min(); _x = np.array([[0.0, 0.05, 0.0]])             # dark saturated green: red and blue layers below the curve (0.10.0)
_L = m.logH_from_scene(_x); _e = m.film_exposure(_x); _L0 = MD.LOGH_REF + np.log10(np.maximum(_e, 1e-7) / 0.18)
_Lc = np.maximum(_L0, _lo); _mm = _Lc.mean(-1, keepdims=True)
ok(bool(_L0[0, 2] < _lo) and np.allclose(_L, _L0 + MD.INTERLAYER * (_Lc - (3 * _mm - _Lc) / 2), atol=1e-12),
   "interlayer term holds layers below the film curve at its bottom (model.py 1.4)")
# 0.9.1: smoothness along rays from black through greens (Oklab). 0.10.0: measured where the output is visible
# (L > 3), limit 8: model 1.3 reached 95 (EDGE) / 101 (Endura), 1.4 3.5 / 3.1, 1.5 3.8 / 3.7; and the step off black
# (output L < 3) at most 3: 1.3 2.5 / 1.3, 1.4 2.6 / 1.4, 1.5 2.5 / 1.4. (0.9.1 measured the gain everywhere, limit 12;
# its largest value was always the first step off black - 0.7-0.8 in L, invisible - which 1.5 put at 12.3.)
_PP = np.array([[0.7976749, 0.1351917, 0.0313534], [0.2880402, 0.7118741, 0.0000857], [0.0, 0.0, 0.8252100]])
# 0.13.0: linear ProPhoto (D50) -> linear Rec.2020 (D65, Bradford), to tell real-world colors from out-of-gamut ones
_XYZ_TO_2020 = np.linalg.inv(np.array([[0.6369580, 0.1446169, 0.1688810], [0.2627002, 0.6779981, 0.0593017], [0.0, 0.0280727, 1.0609851]]))
_PP_TO_2020 = _XYZ_TO_2020 @ np.linalg.inv(B.BRADFORD_D65_D50) @ _PP
def _okpp(lin):
    M1 = np.array([[0.8189330101, 0.3618667424, -0.1288597137], [0.0329845436, 0.9293118715, 0.0361456387], [0.0482003018, 0.2643662691, 0.6338517070]])
    M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]])
    return np.cbrt(np.maximum((lin @ _PP.T) @ M1.T, 0)) @ M2.T * 100
for paper, mod in PMODELS.items():          # 0.13.0: the shipped profiles (keys are profile stems)
    rng = np.random.default_rng(1); worst = 0.0; black = 0.0
    for _ in range(300):
        a = rng.random(3) * [0.5, 0.9, 0.5]; a[1] = max(a[1], a[0] + 0.1, a[2] + 0.1); a = np.clip(a, 0, 1)
        X = a * np.linspace(0, 1, 200)[:, None]; o = _okpp(MD.srgb_decode(mod(X)))
        d = np.linalg.norm(np.diff(o, axis=0), axis=1)
        din = np.linalg.norm(np.diff(_okpp(MD.srgb_decode(X)), axis=0), axis=1)
        worst = max(worst, float((d / np.maximum(din, 1e-3))[o[1:, 0] > 3].max())); black = max(black, float(d[o[:-1, 0] < 3].max()))
    lim, lb = (2.2, 6.81) if paper == "Gold200_Scan" else (8, 3)         # 2.0: the scan's own limits; 6.81 is Lightroom's own first step
    ok(worst <= lim, f"{paper}: smooth through saturated greens (largest step gain {worst:.2f} where visible, limit {lim})")
    ok(black <= lb, f"{paper}: step off black through greens {black:.2f} (Oklab L x100, limit {lb})")
    # 0.12.0: all hues, away from black (output L > 8), limit 10: model 1.6 7.7 EDGE / 13.6 Endura, 1.7 6.3 / 6.0.
    # Closer to black, very dark deep blues step by ~2.5 Oklab units (gain ~21 EDGE in 1.6 and 1.7; README known limits).
    # 0.13.0: also reports the split inside / past Rec.2020 (Rec.2020 holds essentially every real surface color); the
    # limit still applies to all colors. 6.6 inside, 7.7 past (a dark magenta-red at ProPhoto (r, g) = (0.70, 0.04), 1.6x
    # the saturation of any real reflectance of that hue). (Tried "+1 stop" profiles reached 10.04 / 10.9 and were left out.)
    rng = np.random.default_rng(4); worst = 0.0; worst_out = 0.0
    for _ in range(300):
        a = rng.random(3); X = a * np.linspace(0, 1, 200)[:, None]; o = _okpp(MD.srgb_decode(mod(X)))
        d = np.linalg.norm(np.diff(o, axis=0), axis=1); din = np.linalg.norm(np.diff(_okpp(MD.srgb_decode(X)), axis=0), axis=1)
        k = o[1:, 0] > 8
        if not k.any(): continue
        gmax = float((d / np.maximum(din, 1e-3))[k].max())
        inside = bool(np.all(MD.srgb_decode(a) @ _PP_TO_2020.T >= -1e-3 * MD.srgb_decode(a).max()))
        if inside: worst = max(worst, gmax)
        else: worst_out = max(worst_out, gmax)
    ok(max(worst, worst_out) <= 10, f"{paper}: smooth through all hues away from black (largest step gain {max(worst, worst_out):.2f}, limit 10)")
    print(f"INFO  {paper}: largest step gain inside Rec.2020 {worst:.2f}, past Rec.2020 (no real surface color) {worst_out:.2f}")
# 1.3: Status A map - 20 terms, stated held-out error within 0.002 density, no NaN
for paper in MD.PAPERS:
    hdr = open(MD.os.path.join(MD.DATA, f"{paper}_statusA_map.csv"), encoding="utf-8").read()
    e = float(re.search(r"Status A error max ([0-9.]+)", hdr).group(1))
    mp = MODELS[paper] if "MODELS" in globals() else MD.GoldPrint(paper)
    ok(mp.sa_coef.shape == (20, 3) and np.isfinite(mp.sa_coef).all() and e <= 0.002,
       f"{paper}: Status A map, 20 terms per dye, held-out error {e} density (<= 0.002; densitometer tolerance 0.03)")
def _oklab_pp(enc):                         # ProPhoto sRGB-encoded -> Oklab x100
    return _okpp(MD.srgb_decode(np.asarray(enc, float)))
for paper, mm in PMODELS.items():           # 0.13.0: per shipped profile (keys are profile stems)
    mid = mm(np.full(3, MD.MID_DISPLAY))
    v = np.linspace(0, 1, 256); g = mm(np.repeat(v[:, None], 3, 1))
    ok(bool(np.all(np.diff(g, axis=0) >= -1e-9)), f"{paper}: gray scale monotonic in every channel")
    ok(np.abs(mid - MD.MID_DISPLAY).max() < 2e-3, f"{paper}: middle gray -> {mid.round(4)}")
    ok(np.abs(g - g[:, 1:2]).max() < 1e-3, f"{paper}: grays neutral (largest channel difference {np.abs(g - g[:, 1:2]).max():.5f})")
    ok(g[0].max() < 1e-3 and g[-1].min() > 0.999, f"{paper}: black -> {g[0].round(4)}, white -> {g[-1].round(4)}")
    if paper == "Gold200_Scan": continue
    s = np.linspace(-3.5, 0.5, 200)
    raw = MD.srgb_encode(mm.from_scene_raw(np.repeat(10 ** s[:, None], 3, 1)))
    print(f"INFO  {paper}: crossover before gray balance (encoded R-G, B-G, scene -3.5..+0.5 log): "
          f"R {np.abs(raw[:, 0] - raw[:, 1]).max():.3f}, B {np.abs(raw[:, 2] - raw[:, 1]).max():.3f}")
print(f"INFO  film exposure fit R2 on the training spectra (red, green, blue layer): {np.round(m.fit_r2, 4).tolist()}")
ne = m.film_exposure(np.array([[0.18, 0.18, 0.18], [0.9, 0.9, 0.9]]))
ok(np.abs(ne - np.array([[0.18] * 3, [0.9] * 3])).max() < 1e-6, "film exposure: neutrals expose all three layers equally")

# ---------------------------------------------------------------- 4. shipped files vs model
def trilinear(lut, n, rgb):              # lut indexed [r, g, b]
    p = np.clip(rgb, 0, 1) * (n - 1); i = np.minimum(np.floor(p).astype(int), n - 2); f = p - i
    out = 0
    for dr in (0, 1):
        for dg in (0, 1):
            for db in (0, 1):
                w = (f[:, 0] if dr else 1 - f[:, 0]) * (f[:, 1] if dg else 1 - f[:, 1]) * (f[:, 2] if db else 1 - f[:, 2])
                out = out + w[:, None] * lut[i[:, 0] + dr, i[:, 1] + dg, i[:, 2] + db]
    return out
def oklab(lin_srgb):
    xyz = lin_srgb @ B.SRGB_TO_XYZ.T
    M1 = np.array([[0.8189330101, 0.3618667424, -0.1288597137], [0.0329845436, 0.9293118715, 0.0361456387], [0.0482003018, 0.2643662691, 0.6338517070]])
    M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]])
    return np.cbrt(np.maximum(xyz @ M1.T, 0)) @ M2.T
XMP = {}
for stem, (pname, _cls, _) in B.PROFILES.items():
    mm = PMODELS[stem]
    xmp = XMP[stem] = (REL / "Profiles" / f"{stem}.xmp").read_text(encoding="utf-8")
    t = table_of(xmp)
    ok(t["div"] == 33 and t["primaries"] == 2 and t["gamma"] == 1, f"{stem}: profile table 33 points, ProPhoto primaries, sRGB curve")
    tab = np.array(t["samples"], float).reshape(33, 33, 33, 3) / 65535
    gg = np.linspace(0, 1, 33); R, G, Bb = np.meshgrid(gg, gg, gg, indexing="ij")
    ok(np.abs(tab - mm(np.stack([R, G, Bb], -1))).max() < 1 / 65535 + 1e-9, f"{stem}: profile table = model at every node")
    ok(hashlib.sha256(np.array(t["samples"]).astype("<u2").tobytes()).hexdigest() == APPROVED[stem], f"{stem}: the approved table, unchanged")
    rng = np.random.default_rng(1); srgb = rng.random((20000, 3))
    M = B.TO_PROPHOTO["sRGB"]
    via_profile = MD.srgb_decode(trilinear(tab, 33, MD.srgb_encode(MD.srgb_decode(srgb) @ M.T))) @ np.linalg.inv(M).T
    _, cv = cube_vals(REL / "LUTs (cube)" / f"{stem}.cube")
    via_cube = MD.srgb_decode(trilinear(cv.reshape(33, 33, 33, 3).transpose(2, 1, 0, 3), 33, srgb))
    d = np.linalg.norm(oklab(np.clip(via_profile, 0, 1)) - oklab(via_cube), axis=1)
    ok(np.median(d) < 0.002 and np.percentile(d, 99) < 0.02, f"{stem}: sRGB LUT vs profile on sRGB colors: Oklab median {np.median(d):.4f}, p99 {np.percentile(d, 99):.4f}")
    # 0.13.1: the Display P3 and ProPhoto LUTs against the profile, each in its own space and curve (ProPhoto RGB
    # documents use ROMM gamma 1.8; 0.13.0's ProPhoto LUTs used the sRGB curve and fail this check)
    S_INV = np.linalg.inv(B.TO_PROPHOTO["sRGB"])
    for space, n_pts, sub in B.CUBE_SPACES[1:]:
        dec, enc = B.CURVE[space]; Ms = B.TO_PROPHOTO[space]
        x = rng.random((20000, 3))                                     # anywhere in the document's space
        pp_in = dec(x) @ Ms.T
        out_s = MD.srgb_decode(trilinear(tab, 33, MD.srgb_encode(np.clip(pp_in, 0, 1)))) @ np.linalg.inv(Ms).T
        ref = np.clip(out_s, 0, 1) @ Ms.T @ S_INV.T                     # profile result, clipped to the space, as linear sRGB
        _, cv = cube_vals(REL / "LUTs (cube)" / sub / f"{stem}_{space.replace(' ', '')}.cube")
        got = dec(trilinear(cv.reshape(n_pts, n_pts, n_pts, 3).transpose(2, 1, 0, 3), n_pts, x)) @ Ms.T @ S_INV.T
        d = np.linalg.norm(oklab(ref) - oklab(got), axis=1)
        ok(np.median(d) < 0.002 and np.percentile(d, 99) < 0.02,
           f"{stem}: {space} LUT vs profile in {space} documents: Oklab median {np.median(d):.4f}, p99 {np.percentile(d, 99):.4f}")
    out_pp = MD.srgb_decode(mm(MD.srgb_encode(MD.srgb_decode(srgb) @ M.T)))
    xyz = out_pp @ (np.linalg.inv(B.BRADFORD_D65_D50) @ MD.PROPHOTO_TO_XYZ).T
    past = lambda P: np.mean(np.any((xyz @ np.linalg.inv(P).T < -0.002) | (xyz @ np.linalg.inv(P).T > 1.002), 1))
    print(f"INFO  {stem}: sRGB inputs whose print color lies past sRGB: {past(B.SRGB_TO_XYZ):.1%}, past Display P3: {past(B.P3_TO_XYZ):.1%}")

# ---------------------------------------------------------------- 4b. grain presets follow their rule
import presets as PR
got = {}
for p in sorted((REL / "Presets").glob("*.xmp")):
    t = p.read_text(encoding="utf-8")
    name = re.search(r'<crs:Name>\s*<rdf:Alt>\s*<rdf:li xml:lang="x-default">([^<]+)<', t).group(1)
    ok(f"Version {B.VERSION}." in t and 'crs:Copyright=""' in t, f"Presets/{p.name}: version stamp, empty copyright field")
    if name in (PR.FILL_NAME,) + tuple(g[0] for g in PR.GLOBAL_PRESETS):    # 1.0 fill flash, 1.1-1.2 global presets: checked below, not as grain presets
        continue
    got[name] = ({k: re.search(rf'crs:{k}="([^"]*)"', t).group(1) for k in PR.GRAIN_KEYS},
                 [float(x) for x in re.findall(r'crs:LocalGrain="([^"]*)"', t)],
                 [tuple(float(v) for v in x.split()) for x in re.findall(r'crs:LumRange="([^"]*)"', t)])
mid_exp = {"G200 Grain 35mm 24MP": 38, "G200 Grain 120 24MP": 27}                               # 1.5, Size 25 (0.8.0-1.4: 36 / 25 at Size 70)
ok(PR.THRESHOLD == 21.7 and PR.LR_LOCAL_GAIN == 1.25 and [k for _, k, _ in PR.TIERS] == [0.7328, 1.0, 1.1905]
   and PR.LEVELS_PER_AMOUNT == 0.1385, "grain links as measured at Size 25 (threshold 21.7, mask gain 1.25, file size x0.7328 / x1.1905)")
mid_exp = {n.replace("G200 Grain", "G200 EDGE Grain"): v for n, v in mid_exp.items()}   # same level, own masks; 0.13.0: EDGE only
# 0.13.0 (presets.py 1.7, Mark 2026-11-30): one preset per format - the 24 MP strength, renamed, IDs kept
mid_exp = {n[:-5].replace("G200 EDGE Grain", "G200 Grain"): v for n, v in mid_exp.items() if n.endswith(" 24MP")}   # names without "EDGE"
_LEG = lambda n: n.replace("G200 Grain", "G200 EDGE Grain") + " 24MP"          # the former preset each one continues
ok(PR.SHIPPED_TIER == "24MP" and all("about 75 for 12 MP or 120 for 42 MP" in d and "any file size" not in d for d, _ in PR.presets().values())
   and abs(0.75 / 0.7328 - 1) < 0.05 and abs(1.20 / 1.1905 - 1) < 0.05, "1.5: one grain preset per format, each giving the Amount for 12 and 42 MP files (Size 25 depends on file size)")
import importlib.util as _ilu
_sp = _ilu.spec_from_file_location("presets_1_6", ROOT / "old" / "presets_1.6.py"); _P16 = _ilu.module_from_spec(_sp); _sp.loader.exec_module(_P16)
_old = _P16.presets()
for n in mid_exp:
    o = _old[_LEG(n)][1]; c = PR.presets()[n][1]
    t = (REL / "Presets" / (n.replace(" ", "_") + ".xmp")).read_text(encoding="utf-8")
    ok({k: o[k] for k in PR.GRAIN_KEYS if k != "GrainSize"} == {k: c[k] for k in PR.GRAIN_KEYS if k != "GrainSize"} and (o["GrainSize"], c["GrainSize"]) == ("70", "25")
       and f'crs:UUID="{PR._id(_LEG(n))}"' in t and PR._id(_LEG(n) + "m0") in t,
       f"{n}: UUID and mask IDs of the former \"{_LEG(n)}\", same global settings except Size 25 for 70 (1.5)")
FIT_LEVELS = {"endura": 0.5, "edge": 0.55}     # EDGE: three positive masks reach 0.52 at best (tools/fit_masks.py 1.1)
ok(set(got) == set(mid_exp), f"grain presets: {sorted(got)} (and {PR.FILL_NAME}, {', '.join(g[0] for g in PR.GLOBAL_PRESETS)})")
Lg = np.linspace(0.02, 0.98, 400)
for n, want_mid in mid_exp.items():
    if n not in got: continue                 # reported missing above
    st, loc, rng = got[n]; paper = PR.presets()[n][1]["_paper"]
    ok(rng == [r for _, r in PR.RANGES_BY_PAPER[paper]], f"{n}: the {paper} masks")
    full = np.zeros(len(PR.RANGES_BY_PAPER[paper])); used = [i for i, c in enumerate(PR.presets()[n][1]["_local"]) if abs(c) >= 0.0005]
    full[used] = loc
    eff = PR.effective(float(st["GrainAmount"]), full, Lg, paper)
    mid_eff = float(PR.effective(float(st["GrainAmount"]), full, PR.lstar(MD.MID_DISPLAY), paper))
    err = float(np.abs(eff - PR.target(PR.presets()[n][1]["_mid"], Lg, paper)).max())
    ok(abs(mid_eff - want_mid) <= 1.5 and st["GrainSize"] == "25", f"{n}: effective Amount {mid_eff:.1f} at middle gray (rule {want_mid}), Size {st['GrainSize']}")
    lv = err * PR.LEVELS_PER_AMOUNT
    ok(lv <= FIT_LEVELS[paper], f"{n}: masks fit the {paper} tone curve within {lv:.2f} 8-bit levels (<= {FIT_LEVELS[paper]}; T-MAX: Mark could not see 1.47)")
    ok(eff.max() <= 100 and len(rng) == len(PR.RANGES_BY_PAPER[paper]) == (2 if paper == "edge" else 3) and all(a < b < c < d for a, b, c, d in rng) and
       min(r[0] for r in rng) >= PR.END_LO and max(r[3] for r in rng) <= PR.END_HI,
       f"{n}: {len(rng)} masks, peak {eff.max():.0f} <= 100, Lightroom mask rules (b < c, ends 0.005 / 0.995)")
# 1.0: G200 Fill Flash = Mark's Lightroom-saved preset with only names, IDs, the reviewed values and the description replaced
_ff = REL / "Presets" / (PR.FILL_NAME.replace(" ", "_") + ".xmp")
_tpl = (ROOT / "data" / "lrc_fill_flash_template.xmp").read_text(encoding="utf-8")
if _ff.exists():
    _t = _ff.read_text(encoding="utf-8")
    _vals = {k: re.search(rf'crs:{k}="([^"]*)"', _t).group(1) for k in ("CorrectionAmount", "LocalExposure2012", "LocalShadows2012",
             "LocalTemperature", "LocalTint", "LocalSaturation", "MaskBlendMode", "DepthRange", "Left", "Right", "Feather")}
    ok(_vals["CorrectionAmount"] == "1" and abs(float(_vals["LocalExposure2012"]) * 4 - math.log2(1 + 2 ** -PR.FILL_U)) < 0.005
       and _vals["LocalShadows2012"] == "0.85" and _vals["LocalTemperature"] == _vals["LocalTint"] == _vals["LocalSaturation"] == "0",
       f"G200 Fill Flash: Amount 100, Exposure +{float(_vals['LocalExposure2012']) * 4:.2f} (a flash {PR.FILL_U} stop under the ambient), Shadows +85, no color change")
    _box = [float(re.search(rf'crs:{k}="([^"]*)"', _t).group(1)) for k in ("Top", "Left", "Bottom", "Right")]
    ok(all(0 < v < 1 for v in _box) and abs(_box[0] + _box[2] - 1) < 1e-6 and abs(_box[1] + _box[3] - 1) < 1e-6,
       f"G200 Fill Flash: radial centered with its handles inside the frame (Top / Left / Bottom / Right {_box})")
    ok(abs(float(_vals["Left"]) + float(_vals["Right"]) - 1) < 1e-6 and _vals["DepthRange"] == "0.000000 0.000000 0.468646 0.722772"
       and _t.count('crs:MaskBlendMode="1"') == 1 and _t.count('crs:MaskInverted="true"') == 1 and _vals["Feather"] == "74",
       "G200 Fill Flash: Mark's depth range intersected with his radial (centered), feather 74")
    _diff = [(a, b) for a, b in zip(_tpl.splitlines(), _t.splitlines()) if a != b]
    ok(len(_tpl.splitlines()) == len(_t.splitlines()) and len(_diff) == 16,
       f"G200 Fill Flash: {len(_diff)} lines differ from Mark's Lightroom-saved file (names, IDs, values, radial, description; 16 expected)")
    ok('crs:CorrectionName="Fill flash"' in _t, "G200 Fill Flash: mask named 'Fill flash' (1.2, sentence case as every other mask)")
else:
    ok(False, "G200 Fill Flash present")

# 1.2: the preset set, file names, G200 Reset, G200 Edge Burn, G200 Film Sharpness 120 AA
_names = {}
for p in sorted((REL / "Presets").glob("*.xmp")):
    _names[re.search(r'<crs:Name>\s*<rdf:Alt>\s*<rdf:li xml:lang="x-default">([^<]+)<', p.read_text(encoding="utf-8")).group(1)] = p.name
ok(sorted(_names) == ["G200 Edge Burn", "G200 Fill Flash", "G200 Film Sharpness", "G200 Film Sharpness 120 AA", "G200 Grain 120",
                      "G200 Grain 35mm", "G200 Reset"], f"1.2: the seven presets ({sorted(_names)})")
ok(all(f == n.replace(" ", "_") + ".xmp" for n, f in _names.items()), "1.2: every preset file is named after its preset")
# 1.3: recipes - each = profile + grain preset (same masks, IDs) + film sharpness settings
import recipes as RC
_rerr = RC.verify(B.VERSION, str(REL))
ok(not _rerr, f"1.3: the three recipes each equal their parts (profile, grain preset with its masks and IDs, film sharpness) {_rerr[:3]}")
ok(sorted(RC.recipes(B.VERSION, str(REL))) == ["G200 120 AA", "G200 120 No-AA", "G200 35mm"]
   and RC.RECIPES["G200 120 AA"][1] == "G200_Film_Sharpness_120_AA.xmp" and RC.RECIPES["G200 120 No-AA"][1] == RC.RECIPES["G200 35mm"][1] == "G200_Film_Sharpness.xmp",
   "1.3: recipes pair 120 + AA camera with G200 Film Sharpness 120 AA, every other case with G200 Film Sharpness")
_SKIP = {"PresetType", "Cluster", "UUID", "SupportsAmount2", "SupportsAmount", "SupportsColor", "SupportsMonochrome",
         "SupportsHighDynamicRange", "SupportsNormalDynamicRange", "SupportsSceneReferred", "SupportsOutputReferred",
         "RequiresRGBTables", "ShowInPresets", "ShowInQuickActions", "CameraModelRestriction", "Copyright", "ContactInfo",
         "Version", "CompatibleVersion", "ProcessVersion", "HasSettings"}
def _glob_keys(x):
    return {k for k in re.findall(r"crs:(\w+)=", x.split("<crs:Name>")[0])} - _SKIP
_px = {n: (REL / "Presets" / f).read_text(encoding="utf-8") for n, f in _names.items()}
_rs = _px.get("G200 Reset", "")
_others = set().union(*[_glob_keys(x) for n, x in _px.items() if n != "G200 Reset"])
ok(_rs and _others <= _glob_keys(_rs) and "MaskGroupBasedCorrections" not in _rs and 'crs:SupportsAmount="False"' in _rs
   and f'crs:UUID="{PR._id("G200 Grain Off")}"' in _rs,
   f"G200 Reset: covers every global setting the presets set (missing {sorted(_others - _glob_keys(_rs))}), no mask, no Amount slider, G200 Grain Off's internal ID")
ok(dict(re.findall(r'crs:(GrainAmount|Texture|Sharpness|SharpenRadius|SharpenDetail|PostCropVignetteAmount)="([^"]*)"', _rs))
   == {"GrainAmount": "0", "Texture": "0", "Sharpness": "40", "SharpenRadius": "+1.0", "SharpenDetail": "25", "PostCropVignetteAmount": "0"},
   "G200 Reset: Grain 0, Texture 0, Sharpening 40 / 1.0 / 25 (raw default), vignette 0")
_bn = _px.get("G200 Edge Burn", "")
_tb = (ROOT.parent / "tmax100" / "presets" / "TMax100_Edge_Burn.xmp")
_vig = lambda x: dict(re.findall(r'crs:(PostCropVignette\w+)="([^"]*)"', x))
ok(_bn and _glob_keys(_bn) == set(_vig(_bn)) and 'crs:SupportsAmount="True"' in _bn and "MaskGroupBasedCorrections" not in _bn
   and (not _tb.exists() or _vig(_bn) == _vig(_tb.read_text(encoding="utf-8"))),
   f"G200 Edge Burn: Post-Crop Vignette only, the same settings as TMax100 Edge Burn, Amount slider ({_vig(_bn)})")

# 1.1: G200 Film Sharpness - global Texture / Sharpening from Kodak's Gold 200 MTF (0087/00) with a modeled print stage
_fs = REL / "Presets" / (PR.FS_NAME.replace(" ", "_") + ".xmp")
if _fs.exists():
    _t = _fs.read_text(encoding="utf-8")
    _set = dict(re.findall(r'crs:(Sharpness|SharpenRadius|SharpenDetail|Texture)="([^"]*)"', _t))
    ok(_set == {"Sharpness": "0", "SharpenRadius": "+1.0", "SharpenDetail": "25", "Texture": "+30"} and dict(PR.FS_SETTINGS) == _set,
       f"G200 Film Sharpness: Texture {_set.get('Texture')}, Sharpening {_set.get('Sharpness')} / {_set.get('SharpenRadius')} / {_set.get('SharpenDetail')}")
    _other = sorted(set(re.findall(r'crs:(\w+)="', _t)) - {"PresetType", "Cluster", "UUID", "SupportsAmount2", "SupportsAmount",
             "SupportsColor", "SupportsMonochrome", "SupportsHighDynamicRange", "SupportsNormalDynamicRange", "SupportsSceneReferred",
             "SupportsOutputReferred", "RequiresRGBTables", "ShowInPresets", "ShowInQuickActions", "CameraModelRestriction",
             "Copyright", "ContactInfo", "Version", "HasSettings"} - set(_set))
    ok(not _other and "MaskGroupBasedCorrections" not in _t and 'crs:SupportsAmount="False"' in _t and f'crs:UUID="{PR._id(PR.FS_NAME)}"' in _t,
       f"G200 Film Sharpness: no other settings ({_other or 'none'}), no mask, no Amount slider, own UUID")
    _sp = _ilu.spec_from_file_location("fit_film_sharpness", ROOT / "tools" / "fit_film_sharpness.py")
    FFS = _ilu.module_from_spec(_sp); _sp.loader.exec_module(FFS)
    _S, _T = int(_set["Sharpness"]), int(_set["Texture"])
    for _lab, _m40 in FFS.PRINTS.items():
        _TG = FFS.targets(_m40)
        _shp = np.mean([FFS.err(_TG, c, _S, _T) for c in FFS.CASES]); _dft = np.mean([FFS.err(_TG, c, 40, 0) for c in FFS.CASES])
        ok(_shp < _dft, f"G200 Film Sharpness vs Lightroom's default sharpening, {_lab}: mean error x{_shp:.3f} < x{_dft:.3f} (12-42 MP, AA / no AA)")
    _TG = FFS.targets(None)
    _ub = min(((S, T) for S in range(0, 41) for T in range(0, 71)), key=lambda st: max(FFS.err(_TG, c, *st) for c in FFS.CASES))
    ok(_ub == (6, 46) and _S <= _ub[0] and _T <= _ub[1],
       f"G200 Film Sharpness inside the negative-only fit (upper bound Sharpening {_ub[0]}, Texture +{_ub[1]}): {_S} / +{_T}")
    _x120 = _px.get(PR.FS120_NAME, "")
    _s120 = dict(re.findall(r'crs:(Sharpness|SharpenRadius|SharpenDetail|Texture)="([^"]*)"', _x120))
    ok(_s120 == {"Sharpness": "30", "SharpenRadius": "+1.0", "SharpenDetail": "25", "Texture": "+28"} and _glob_keys(_x120) == set(_s120)
       and "MaskGroupBasedCorrections" not in _x120 and 'crs:SupportsAmount="False"' in _x120 and (30, 28) == FFS.SHIPPED_120_AA,
       f"G200 Film Sharpness 120 AA: Texture {_s120.get('Texture')}, Sharpening {_s120.get('Sharpness')} / 1.0 / 25 only, no mask, no Amount slider")
    for _lab, _m40 in FFS.PRINTS.items():
        _TG = FFS.targets(_m40, "120", FFS.CASES_120_AA)
        _e = lambda S, T: np.mean([FFS.err(_TG, c, S, T) for c in FFS.CASES_120_AA])
        ok(_e(30, 28) < _e(40, 0) and _e(30, 28) < _e(_S, _T),
           f"G200 Film Sharpness 120 AA, 120 with an AA filter, {_lab}: mean error x{_e(30, 28):.3f} < default x{_e(40, 0):.3f} and 35 mm setting x{_e(_S, _T):.3f}")
    _TG = FFS.targets(FFS.PRINTS["good enlarger (0.70)"], "120", FFS.CASES_120_AA)
    _b = min(((S, T) for S in range(0, 41) for T in range(0, 71)), key=lambda st: max(FFS.err(_TG, c, *st) for c in FFS.CASES_120_AA))
    ok(_b == (30, 28), f"G200 Film Sharpness 120 AA = the best-by-worst-case setting for 120 with an AA filter, good enlarger ({_b})")
else:
    ok(False, "G200 Film Sharpness present")
_mtf = np.loadtxt(ROOT / "data" / "farbwelt200_mtf.csv", delimiter=",", comments="#")
_at = lambda f: float(np.interp(f, _mtf[:, 0], _mtf[:, 1]))
ok(abs(_at(15) - 138.4) < 0.5 and abs(_at(40) - 99.7) < 0.5 and abs(_at(50) - 85.4) < 0.5 and _mtf[:, 1].max() < 140,
   f"Gold 200 MTF (0087/00): {_at(15):.1f} % at 15 c/mm, {_at(40):.1f} % at 40, {_at(50):.1f} % at 50 (as read when the preset was set)")
Le, re_ = PR.tone_curve("edge")
ok(float(np.interp(0.9, Le, re_)) > float(np.interp(0.9, *PR.tone_curve())) and abs(float(np.interp(PR.lstar(MD.MID_DISPLAY), Le, re_)) - 1) < 0.01,
   f"EDGE grain tone curve: 1 at middle gray, x{np.interp(0.9, Le, re_):.2f} at L* 90 (more than Endura: softer print)")
Lc, rc = PR.tone_curve()
ok(0.95 <= float(np.interp(PR.lstar(MD.MID_DISPLAY), Lc, rc)) <= 1.05 and rc.max() < 1.1 and float(np.interp(0.9, Lc, rc)) < 0.6
   and float(np.interp(0.2, Lc, rc)) < 0.5, f"grain tone curve: x{np.interp(0.2, Lc, rc):.2f} at L* 20, 1 at middle gray, peak x{rc.max():.2f}, x{np.interp(0.9, Lc, rc):.2f} at L* 90")
ok(abs(PR.factor("35mm") - 1.739) < 0.002 and abs(PR.factor("120") - 1.262) < 0.002 and PR.pgi_at("35mm", 4.4) == 44 and PR.pgi_at("120", 2.6) == 33,
   f"PGI factors 35 mm x{PR.factor('35mm'):.3f}, 120 x{PR.factor('120'):.3f} (Kodak E-7022 PGI at the reference view)")

# ---------------------------------------------------------------- 5. version
first = re.search(r"^## (\d\S*)", (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"), re.M).group(1)   # first released version
ok(first == B.VERSION, f"CHANGELOG.md starts with {B.VERSION} (found {first})")
for f in ("README.md", "release/README.txt"):
    ok(B.VERSION in (ROOT / f).read_text(encoding="utf-8"), f"{f} names version {B.VERSION}")
ok((ROOT / "README.md").read_text(encoding="utf-8").splitlines()[0].endswith(f"- v{B.VERSION}"),
   f"README.md title names v{B.VERSION}")   # 0.9.0: the 0.8.0 title still said v0.7.0
import uuid as _uuid
ok(all(f"Version {B.VERSION}." in x for x in XMP.values()), "profile descriptions carry the version")
ok(list(B.PROFILES) == ["Gold200_Print", "Gold200_Scan"] and sorted(p.name for p in (REL / "Profiles").iterdir()) == ["Gold200_Print.xmp", "Gold200_Scan.xmp"],
   "2.0: Gold 200 Print and Gold 200 Scan, nothing else in Profiles")
# 2.0: against the versions before
_g = np.repeat(np.linspace(0, 1, 256)[:, None], 3, 1); _lp = MD.GoldPrint("edge", film_map="reds")
_d = float(np.abs(PMODELS["Gold200_Print"](_g) - _lp(_g)).max()); ok(_d < 1e-3, f"2.0: Gold 200 Print has Lab Print's gray scale (largest difference {_d:.1e})")
_s1 = NM.Scan(lean=False); _t1 = np.array(B.table_samples(_s1)[0]); ok(hashlib.sha256(_t1.astype("<u2").tobytes()).hexdigest() == SCAN_1_0, "2.0: without the greens step the scan is Gold 200 Scan 1.0 exactly")
_t2 = np.array(table_of(XMP["Gold200_Scan"])["samples"]); _hh = NM.hue(NM.oklab(MD.srgb_decode(_X))); _w = MD.srgb_decode(_X) @ np.linalg.inv(B.TO_PROPHOTO["Display P3"]).T
_p3 = np.all((_w > -1e-6) & (_w < 1 + 1e-6), axis=1)               # ProPhoto's corners hold values no real color has; there the step can clip
_k = _p3 & ((_hh < 84.9) | (_hh > 170.1))
ok(_k.sum() > 5000 and int(np.abs(_t1 - _t2)[_k].max()) <= 16, f"2.0: scan colors outside greens as in 1.0 ({_k.sum()} table nodes inside Display P3, largest difference {int(np.abs(_t1 - _t2)[_k].max())} of 65535, limit 16 = 0.06 of an 8-bit level)")
_a, _b = (f(NM.undo_lean(MD.srgb_decode(_X[_p3])) - 0) - f(MD.srgb_decode(_X[_p3])) for f in (lambda x: NM.oklab(x)[:, 0], lambda x: NM.chroma(NM.oklab(x))))
ok(np.abs(_a).max() < 1e-9 and np.abs(_b).max() < 1e-9, "2.0: the greens step keeps lightness and chroma inside Display P3")
_P = {n: np.array(c) / 255 for n, c in dict(red=(175, 55, 50), skin=(205, 155, 130), yellow=(225, 190, 55), foliage=(90, 120, 60), cyan=(60, 150, 165), sky=(110, 155, 210)).items()}
def _look(m):
    r = {}
    for n, c in _P.items():
        x = MD.srgb_encode(MD.srgb_decode(c) @ B.TO_PROPHOTO["sRGB"].T)[None]; a, b = NM.oklab(MD.srgb_decode(x))[0], NM.oklab(MD.srgb_decode(m(x)))[0]
        r[n] = (float((NM.hue(b) - NM.hue(a) + 180) % 360 - 180), float(NM.chroma(b) / NM.chroma(a)), float(b[0] - a[0]))
    return r
_l = _look(PMODELS["Gold200_Scan"]); ok(_l["yellow"][0] < -3 and _l["skin"][0] < -3 and _l["foliage"][2] < -1 and _l["cyan"][1] < .9 and _l["sky"][1] < .95 and abs(_l["sky"][0]) < 5 and _l["red"][1] > 1.05,
   "2.0: the scan as the guide describes it (strong red, golden yellow, redder skin, darker foliage, soft cyan and sky)")
_p0 = NM.Print(greens=False); _t3 = np.array(B.table_samples(_p0)[0]); _t4 = np.array(table_of(XMP["Gold200_Print"])["samples"])
ok(hashlib.sha256(_t3.astype("<u2").tobytes()).hexdigest() == PRINT_PLAIN, "2.0: without step 7 the print is the one built from the paper model alone")
_sc = NM.oklab(MD.srgb_decode(PMODELS["Gold200_Scan"](_X))); _hs = NM.hue(_sc); _o = (_hs < NM.GREEN[0]) | (_hs > NM.GREEN[3]) | (NM.chroma(_sc) < 1e-3)
ok(_o.sum() > 10000 and int(np.abs(_t3 - _t4)[_o].max()) <= 1, f"2.0: step 7 changes greens only ({_o.sum()} other table nodes, largest difference {int(np.abs(_t3 - _t4)[_o].max())} of 65535)")
_q0, _q1 = (NM.oklab(MD.srgb_decode(m(_X[_p3]))) for m in (_p0, PMODELS["Gold200_Print"])); _d = float(np.abs(_q0[:, 0] - _q1[:, 0]).max())
ok(_d < .5, f"2.0: step 7 keeps the print's lightness inside Display P3 (largest change {_d:.2f}, Oklab x100)")
for _n, _c in (("sunlit leaf", (150, 180, 80)), ("shaded leaf", (40, 55, 30))):
    _x = MD.srgb_encode(MD.srgb_decode(np.array(_c) / 255) @ B.TO_PROPHOTO["sRGB"].T)[None]; _a, _b = (NM.oklab(MD.srgb_decode(PMODELS[k](_x)))[0] for k in ("Gold200_Print", "Gold200_Scan"))
    _r = float(NM.chroma(_a) / _a[0] / (NM.chroma(_b) / _b[0])); ok(abs(_r - 1) < .02 and abs(float(NM.hue(_a) - NM.hue(_b))) < 1, f"2.0: a {_n} has the scan's hue and strength in the print (strength for its lightness x{_r:.2f})")
_l = _look(PMODELS["Gold200_Print"]); ok(abs(_l["foliage"][0]) < 6 and _l["foliage"][0] > -1 and _l["sky"][0] < -3 and _l["red"][1] > 1.1, "2.0: the print as the guide describes it (foliage not yellower than Lightroom's, skies toward cyan, strong red)")
# 1.4: the reds, in model.py (2.0: checked on the model; Lab Print itself is retired)
_new = _lp; _old = MD.GoldPrint("edge"); _g = np.repeat(np.linspace(0, 1, 256)[:, None], 3, 1)
_d = float(np.abs(_new(_g) - _old(_g)).max()); ok(_d < 1e-6, f"1.4: gray scale identical to 1.3 (largest difference {_d:.1e})")
_lms = np.linalg.inv(B.BRADFORD_D65_D50) @ _PP                       # Oklab with ProPhoto's white adapted, so grays have no hue
def _okn(lin): return _okpp(lin @ (np.linalg.inv(_PP) @ _lms).T)
_i = _okn(MD.srgb_decode(_X)); _h = np.degrees(np.arctan2(_i[:, 2], _i[:, 1])) % 360; _c = np.hypot(_i[:, 1], _i[:, 2])
_s = MD.srgb_decode(_X) @ np.linalg.inv(B.TO_PROPHOTO["sRGB"]).T; _in = np.all((_s > -1e-6) & (_s < 1 + 1e-6), axis=1)
_e = np.linalg.norm(_okn(MD.srgb_decode(_new(_X))) - _okn(MD.srgb_decode(_old(_X))), axis=1)
_far = _in & (_c > 2) & (_h > 60) & (_h < 300)
ok(_far.sum() > 1000 and float(_e[_far].max()) < 1, f"1.4: greens, cyans, blues and yellows as in 1.3 (largest change {_e[_far].max():.2f} Oklab x100, {_far.sum()} colors)")
_red = _in & (_c > 8) & ((_h < 25) | (_h > 345)); _cc = lambda m: np.median(np.hypot(*_okn(MD.srgb_decode(m(_X[_red]))).T[1:]))
ok(_cc(_new) < _cc(_old), f"1.4: reds calmer than in 1.3 (median saturation x{_cc(_new) / _cc(_old):.2f})")
_a = np.loadtxt(ROOT / "tests" / "accepted_1.4.csv", delimiter=",", comments="#", skiprows=2, dtype=int); _t = np.array(B.table_samples(_new)[0], int).reshape(33, 33, 33, 3)
_d = int(np.abs(_t[_a[:, 0], _a[:, 1], _a[:, 2]] - _a[:, 3:]).max()); ok(len(_a) == 729 and _d <= 1, f"1.4: model.py still gives Lab Print's table (largest difference {_d} of 65535, 729 nodes)")
def _uid(k): return f'crs:UUID="{_uuid.uuid5(_uuid.NAMESPACE_URL, "gold200-profile:" + k).hex.upper()}"'
for stem, key in (("Gold200_Print", "Gold200_Print/2.0"), ("Gold200_Scan", "Gold200_Scan")):
    ok(_uid(key) in XMP[stem] and f'<rdf:li xml:lang="x-default">{B.PROFILES[stem][0]}</rdf:li>' in XMP[stem], f"{stem}: name and internal ID ({'new, not Lab Print' if 'Print' in stem else 'as Gold 200 Scan 1.0'})")
ok(_uid("Gold200_Print/2.0") not in (_uid("Gold200_EDGE"), _uid("Gold200_Print")), "Gold 200 Print does not share an ID with Lab Print or earlier prints")

# 0.13.0: the guide names this version, every shipped profile and grain preset, and the LUT file stems
import make_guide as _MG, pymupdf as _pm
_gt = " ".join(pg.get_text() for pg in _pm.open(REL / _MG.OUT_NAME)).replace("\n", " ")
_gt = re.sub(r"\s+", " ", _gt)
_need = [f"Version {B.VERSION}"] + [v[0] for v in B.PROFILES.values()] + list(PR.presets()) + [PR.FILL_NAME] + [g[0] for g in PR.GLOBAL_PRESETS] + list(RC.RECIPES) + list(B.PROFILES)
ok(all(n in _gt for n in _need), f"guide names version {B.VERSION}, the {len(B.PROFILES)} profiles, {len(_need) - 1 - 2 * len(B.PROFILES)} presets and LUT stems"
   + ("" if all(n in _gt for n in _need) else f" - missing {[n for n in _need if n not in _gt]}"))
for n, x in [(f"{k} profile", v) for k, v in XMP.items()] + [("guide", _gt), ("release README", (REL / "README.txt").read_text(encoding="utf-8")), ("LICENSING", (REL / "LICENSING.md").read_text(encoding="utf-8")),
             ("LUT header", (REL / "LUTs (cube)" / "Gold200_Print.cube").read_text()[:1500])] + [(f"recipe {p.name}", p.read_text(encoding="utf-8")) for p in sorted((REL / "Recipes").iterdir())]:
    ok("Paulo Cunha Martins - Alchemy Color" in x.replace("\u2013", "-") and "OwlMightyCh" in x and "BY-SA 4.0" in x, f"2.0: {n} credits both measurement sources and names CC BY-SA 4.0")
# ---------------------------------------------------------------- 6. privacy / data scan
ALLOWED_BINARY = {"release/Gold200_for_Lightroom_Guide.pdf"}   # 0.13.0: the guide only (built by make_guide.py, rebuilt and compared above)
EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.(?:com|net|org|edu|gov|io)\b")
found = []
for p in ROOT.rglob("*"):
    if not p.is_file() or "__pycache__" in p.parts: continue
    r = str(p.relative_to(ROOT))
    if p.suffix.lower() in (".pdf", ".jpg", ".jpeg", ".png", ".tif", ".tiff", ".dng", ".webp") and r not in ALLOWED_BINARY:
        found.append(f"binary {r}")
    if p.suffix in (".py", ".md", ".txt", ".csv", ".cube", ".xmp"):
        if p.relative_to(ROOT).parts[0] != "old" and "/home/" + "claude" in p.read_text(encoding="utf-8", errors="replace"): found.append(f"local path in {r}")
        found += [f"e-mail address in {r}" for _ in EMAIL.findall(TABLE_RE.sub("", p.read_text(encoding="utf-8", errors="replace")))]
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
    _r = _sp.run([sys.executable, str(_rd), "gold200"], capture_output=True, text=True)
    ok(_r.returncode == 0, "\n      ".join(_r.stdout.strip().splitlines() or [_r.stderr[-300:]]))

print("ALL CHECKS OK" if not bad else f"{bad} CHECK(S) FAILED"); sys.exit(1 if bad else 0)
