#!/usr/bin/env python3
"""Checks for the grain presets (XML validity, mask parameters, predicted Lightroom grain vs target).
1.2 (2026-12-13): files named TMax100_<Name>.xmp; TMax100 Film Sharpness (was Acutance: Texture +15 + Sharpening 40 / 1.0 / 25)
and TMax100 Film Sharpness No-AA (was No-AA Sharpening: Texture +15 + Sharpening 12 / 1.0 / 25) with their 1.1 internal IDs;
fill-flash mask "Fill flash". 1.1 kept as old/test_grain_1_1.py.
1.3 (2026-12-13): the 12 recipes (recipes.py verify: each = its grain preset with the same masks and IDs + its film
sharpness settings + its profile, no Amount slider); 1.2 kept as old/test_grain_1_2.py."""
import glob, json, os, re, sys
import xml.dom.minidom as M
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import grain as G, tone as T
from build import DEVS, RETIRED_DEVS
from grain import GRAIN_GROUPS, GRAIN_TIERS, GRAIN_FORMATS

FAIL = []
def check(c, m):
    print(("PASS  " if c else "FAIL  ") + m)
    if not c: FAIL.append(m)

rep = {r["file"]: r for r in json.load(open(os.path.join(HERE, "grain_report.json")))}
files = sorted(glob.glob(os.path.join(HERE, "presets", "TMax100_Grain_*.xmp")))
check(len(files) == len(GRAIN_GROUPS) * len(GRAIN_FORMATS), f"{len(GRAIN_GROUPS) * len(GRAIN_FORMATS)} grain presets present, one per format ({len(files)})")
retired = {d[0] for d in RETIRED_DEVS}          # fit-only members (0.18.0: Push+1)
covered = sorted([m for g in GRAIN_GROUPS for m in g[2] if m not in retired] + [m for v in G.GRAIN_ALSO_COVERS.values() for m in v])
check(covered == sorted(d[0] for d in DEVS), "every development variant has exactly one grain preset")
names = []
for f in files:
    b = os.path.basename(f); x = open(f).read()
    try:
        M.parseString(x); ok = True
    except Exception:
        ok = False
    check(ok, f"{b}: well-formed XML")
    name = re.search(r"<crs:Name>.*?<rdf:li[^>]*>([^<]*)<", x, re.S).group(1); names.append(name)
    check(len(name) <= 30, f"{b}: name '{name}' fits (<=30)")
    base = float(re.search(r'crs:GrainAmount="([\d.]+)"', x).group(1))
    check(1 <= base <= 100, f"{b}: global grain {base:.0f} in 1..100")
    lgs = [float(v) for v in re.findall(r'crs:LocalGrain="(-?[\d.]+)"', x)]
    check(all(-1 <= v <= 1 for v in lgs), f"{b}: LocalGrain values within -1..1")
    for lr in re.findall(r'crs:LumRange="([^"]+)"', x):
        q = [float(v) for v in lr.split()]
        check(len(q) == 4 and all(q[k] < q[k + 1] for k in range(3)) and q[0] >= 0.005 and q[3] <= 0.995
              and q[2] - q[1] >= 0.0199,
              f"{b}: LumRange {lr} increasing, inside 0.005..0.995, plateau >= 0.02 (else Lightroom applies it everywhere)")
    # predicted LR effective amount vs target at the 21 test-target levels
    r = rep[b]; tones = G.group_tones(r["members"])
    v_in = np.linspace(0.02, 0.98, 49)
    want = G.group_target(tones, v_in) * r["factor"]
    extra = G.GRAIN_ALSO_COVERS.get(r["group"], [])
    for m, t in zip(r["members"] + extra, tones + G.group_tones(extra)):
        dev = np.abs(G.target_amount(t, v_in) * r["factor"] - want).max() * G.LR_STD_PER_AMOUNT / r["factor"]
        # fitted members 1.25; covered-only variants (Soft, v0.16.0) must stay under 1.47, Mark's measured-invisible difference
        lim = 1.25 if m in r["members"] else 1.47
        check(dev < lim, f"{b}: {'member' if lim == 1.25 else 'covered'} {m} within {lim} levels (24 MP-equivalent view) of the shared preset (max {dev:.2f}; 1.47 measured as invisible)")
    got = G.lr_effective_amount(r["base"], np.array(r["local"]), G.lstar(v_in))
    err = np.abs(got - want).max() / r["factor"]          # in 24 MP-equivalent amount units (what is seen)
    check(err < 3.0, f"{b}: predicted grain amount within 3 of target, 24 MP-equivalent (max err {err:.2f} = {err*G.LR_STD_PER_AMOUNT:.2f} levels)")
check(len(set(names)) == len(names), "grain preset names unique")
# 1.0: one preset per format (35mm, 120), as Gold 200. The tier factors stay as the record of the Size 14 measurement.
import json as _j, math as _m
mm = _j.load(open(os.path.join(HERE, "grain", "mp_grain_measured.json")))
for tk, *_ in GRAIN_TIERS:
    f = G._tier_factor(tk)
    for vw in ("view_std_1500px", "view_std_3000px"):
        eq = mm[vw][tk] * f / mm[vw]["24mp"]
        check(abs(eq - 1) < 0.05, f"record: {tk} tier factor x{f:.3f} equalizes frame-relative grain at {vw[9:13]} px within 5% ({eq:.3f})")
tn = sorted(r["name"] for r in rep.values() if r["group"] == "all")
check(tn == ["TMax100 Grain 120", "TMax100 Grain 35mm"], f"grain presets per format: {tn}")
fr = {r["tier"]: r for r in rep.values()}
check(abs(fr["35mm"]["factor"] - 1) < 1e-4 and abs(fr["120"]["factor"] - 1.06 ** (10 * _m.log2(36 / 56))) < 1e-4
      and abs(fr["120"]["factor"] - 0.6898) < 0.001,
      f"120 = 35mm x{fr['120']['factor']:.3f} (Kodak PGI: 20 units per doubling of magnification, 6x6 vs 35 mm; Gold 200's own ratio 0.690)")
old24 = os.path.join(HERE, "old", "tmax100_grain_all_24mp_0_18_0.xmp")
x35 = open(os.path.join(HERE, "presets", fr["35mm"]["file"])).read()
if os.path.exists(old24):
    strip = lambda t: re.sub(r"<crs:(Name|Description)>.*?</crs:\1>", "", t, flags=re.S)
    check(strip(open(old24).read()).replace("0.18.0", "1.0") == strip(x35),
          "TMax100 Grain 35mm = 0.18.0's TMax100 Grain 24MP (settings, masks, UUID, mask IDs) apart from name and description")
check(re.search(r'crs:UUID="([0-9A-F]+)"', x35).group(1) == G._id("TMax100 Grain"), "35mm keeps the 0.9/0.10 'TMax100 Grain' UUID (replaces the 24MP preset)")
# masks must not stack beyond Lightroom's linear range anywhere (v0.7.0 failure mode)
for r in rep.values():
    Lg = np.linspace(0, 1, 501)
    tot = G.lr_effective_amount(r["base"], np.array(r["local"]), Lg)
    check(tot.max() <= 55, f"{r['file']}: combined effective amount <= 55 everywhere (max {tot.max():.1f})")
# reference strength
r = rep["TMax100_Grain_35mm.xmp"]   # 1.0: the former 24 MP preset
check(abs(max(r["knot_targets"]) - G.PEAK_AMOUNT) < 4.0, f"peak amount ~ {G.PEAK_AMOUNT} ({max(r['knot_targets']):.1f})")
# the two presets must be distinguishable (else they should merge)
vv = np.linspace(0.04, 0.96, 47)
for i in range(len(GRAIN_GROUPS)):
    for j in range(i + 1, len(GRAIN_GROUPS)):
        gap = np.abs(G.group_target(G.group_tones(GRAIN_GROUPS[i][2]), vv) -
                     G.group_target(G.group_tones(GRAIN_GROUPS[j][2]), vv)).max() * G.LR_STD_PER_AMOUNT
        check(gap > 1.5, f"{GRAIN_GROUPS[i][1]} vs {GRAIN_GROUPS[j][1]} differ visibly (max {gap:.2f} levels)")
nmask = [len(re.findall(r'crs:What="Correction"', open(f).read())) for f in files]
check(all(n <= 3 for n in nmask), f"grain presets use at most 3 masks ({nmask})")
# film sharpness (AA; 1.2, was Acutance): global Texture + Lightroom's default sharpening, no mask, no grain or clarity fields
import acutance as A
ap = os.path.join(HERE, "presets", A.FILE)
check(os.path.isfile(ap), "film sharpness (AA) preset present")
ax = open(ap).read()
try:
    M.parseString(ax); okx = True
except Exception:
    okx = False
check(okx, "film sharpness preset: well-formed XML")
check(re.search(r'crs:Texture="\+?(\d+)"', ax) and int(re.search(r'crs:Texture="\+?(\d+)"', ax).group(1)) == A.TEXTURE,
      f"film sharpness preset sets global Texture +{A.TEXTURE}")
check("MaskGroupBasedCorrections" not in ax, "film sharpness preset has no mask (global, per Mark)")
check('crs:Sharpness="40"' in ax and 'crs:SharpenRadius="+1.0"' in ax and 'crs:SharpenDetail="25"' in ax,
      "film sharpness (AA) sets Lightroom's raw default Sharpening 40 / 1.0 / 25")
check(not re.search(r'crs:(Grain\w*|Clarity2012)=', ax), "film sharpness preset touches no grain or clarity settings")
check('crs:SupportsAmount="False"' in ax, "film sharpness preset has no Amount slider (1.2, as G200 Film Sharpness)")
check(re.search(r'crs:UUID="([0-9A-F]+)"', ax).group(1) == "D5F0D9934436563FA43BB082ED55BC5D",
      "film sharpness keeps TMax100 Acutance's internal ID (replaces it in Lightroom)")
check(not any(re.search(r'crs:Texture=', open(f).read()) for f in files), "grain presets do not touch Texture")
grp = lambda x: re.search(r"<crs:Group>.*?<rdf:li[^>]*>([^<]*)<", x, re.S).group(1)
allp = sorted(glob.glob(os.path.join(HERE, "presets", "*.xmp")))
check({grp(open(f).read()) for f in allp} == {G.PRESET_GROUP}, f"all presets in one group '{G.PRESET_GROUP}'")
pn = sorted(re.search(r"<crs:Name>.*?<rdf:li[^>]*>([^<]*)<", open(f).read(), re.S).group(1) for f in allp)
check(pn == ["TMax100 Edge Burn", "TMax100 Fill Flash", "TMax100 Film Sharpness", "TMax100 Film Sharpness No-AA",
            "TMax100 Grain 120", "TMax100 Grain 35mm", "TMax100 Reset"], f"preset group order: {pn}")
fname = lambda x: re.search(r"<crs:Name>.*?<rdf:li[^>]*>([^<]*)<", x, re.S).group(1)
check(all(os.path.basename(f) == fname(open(f).read()).replace(" ", "_") + ".xmp" for f in allp),
      "1.2: every preset file is named after its preset (TMax100_<Name>.xmp)")
# extras: edge burn touches only the post-crop vignette; reset covers every setting the other presets set
import extras as X
def keys(x):
    skip = {"PresetType", "Cluster", "UUID", "SupportsAmount2", "SupportsAmount", "SupportsColor", "SupportsMonochrome",
            "SupportsHighDynamicRange", "SupportsNormalDynamicRange", "SupportsSceneReferred", "SupportsOutputReferred",
            "RequiresRGBTables", "ShowInPresets", "ShowInQuickActions", "CameraModelRestriction", "Copyright",
            "ContactInfo", "Version", "CompatibleVersion", "ProcessVersion", "HasSettings"}
    head = x.split("<crs:Name>")[0]
    return {k for k in re.findall(r"crs:(\w+)=", head)} - skip
px = {os.path.basename(f): open(f).read() for f in allp}
burn, reset = px["TMax100_Edge_Burn.xmp"], px["TMax100_Reset.xmp"]
check(keys(burn) and all(k.startswith("PostCropVignette") for k in keys(burn)), f"edge burn sets only Post-Crop Vignette ({sorted(keys(burn))})")
check("MaskGroupBasedCorrections" not in burn and "MaskGroupBasedCorrections" not in reset, "edge burn and reset have no masks")
others = set().union(*[keys(x) for b, x in px.items() if b != "TMax100_Reset.xmp"])
check(others <= keys(reset), f"reset covers every setting the other presets set (missing {sorted(others - keys(reset))})")
check(re.search(r'crs:GrainAmount="0"', reset) and re.search(r'crs:Texture="0"', reset)
      and re.search(r'crs:PostCropVignetteAmount="0"', reset), "reset returns Grain, Texture and vignette to 0")
check('crs:SupportsAmount="False"' in reset, "reset has no Amount slider")
# 1.0: TMax100 Fill Flash = Mark's Lightroom-saved preset with only names, IDs, the reviewed values, radial and description replaced
import math
ff = px["TMax100_Fill_Flash.xmp"]
tpl = open(os.path.join(HERE, "data", "lrc_fill_flash_template.xmp.txt"), encoding="utf-8").read()
v = lambda k: re.search(rf'crs:{k}="([^"]*)"', ff).group(1)
check(v("CorrectionAmount") == "1" and abs(float(v("LocalExposure2012")) * 4 - math.log2(1 + 2 ** -X.FILL_U)) < 0.005
      and v("LocalShadows2012") == "0.85" and v("LocalTemperature") == v("LocalTint") == v("LocalSaturation") == "0",
      f"fill flash: Amount 100, Exposure +{float(v('LocalExposure2012')) * 4:.2f} (flash {X.FILL_U} stop under the ambient), Shadows +85, no color change")
box = [float(v(k)) for k in ("Top", "Left", "Bottom", "Right")]
check(all(0 < b < 1 for b in box) and abs(box[0] + box[2] - 1) < 1e-6 and abs(box[1] + box[3] - 1) < 1e-6 and v("Feather") == "74"
      and v("DepthRange") == "0.000000 0.000000 0.468646 0.722772" and ff.count('crs:MaskBlendMode="1"') == 1,
      f"fill flash: Mark's depth range intersected with a centered radial inside the frame {box}")
d = [1 for a, b in zip(tpl.splitlines(), ff.splitlines()) if a != b]
check(len(tpl.splitlines()) == len(ff.splitlines()) and len(d) == 16, f"fill flash: {len(d)} lines differ from Mark's file (16 expected)")
check('crs:CorrectionName="Fill flash"' in ff, "fill flash: mask named 'Fill flash' (1.2, sentence case as every other mask)")
# 1.2: TMax100 Film Sharpness No-AA = global Texture +15 + Sharpening 12 / 1.0 / 25, no mask, no Amount slider,
# internal ID of 1.1's TMax100 No-AA Sharpening; Reset restores 40 / 1.0 / 25
na = px["TMax100_Film_Sharpness_No-AA.xmp"]
check(keys(na) == {"Texture", "Sharpness", "SharpenRadius", "SharpenDetail"} and 'crs:Texture="+15"' in na and 'crs:Sharpness="12"' in na
      and 'crs:SharpenRadius="+1.0"' in na and 'crs:SharpenDetail="25"' in na and "MaskGroupBasedCorrections" not in na
      and 'crs:SupportsAmount="False"' in na,
      f"film sharpness no-AA: global Texture +15, Sharpening 12 / 1.0 / 25 only ({sorted(keys(na))})")
check(re.search(r'crs:UUID="([0-9A-F]+)"', na).group(1) == "BA4DD6EDEA2351E7ABE88CA5813D27B9",
      "film sharpness no-AA keeps TMax100 No-AA Sharpening's internal ID")
check(keys(na) - {"Sharpness"} == keys(ax) - {"Sharpness"} and re.search(r'crs:Texture="([^"]+)"', na).group(1)
      == re.search(r'crs:Texture="([^"]+)"', ax).group(1), "the two film sharpness presets differ only in Sharpening amount (40 vs 12)")
check('crs:Sharpness="40"' in reset and 'crs:SharpenRadius="+1.0"' in reset and 'crs:SharpenDetail="25"' in reset,
      "reset returns Sharpening to Lightroom's raw default 40 / 1.0 / 25")
from build import VERSION as _V
check(ff == X.fill_flash_xmp(_V), "fill flash: presets/TMax100_Fill_Flash.xmp is what extras.py writes")
# 1.3: recipes - each is its grain preset (same masks and IDs) + its film sharpness settings + its profile
import recipes as RC
_rerr = RC.verify(_V)
check(not _rerr, f"12 recipes: each = profile + grain preset (same masks, IDs) + film sharpness, no Amount slider {_rerr[:3]}")
check(len(RC.recipes(_V)) == 12 and sorted({n.split(' ')[-1] for n in RC.recipes(_V)}) == ["AA", "No-AA"],
      "recipes: 3 looks x 2 formats x 2 camera types, camera type always named")
check(all(len(n) <= 30 for n in RC.recipes(_V)), "recipe names fit Lightroom's 30 characters")
print(f"\n{len(FAIL)} failure(s)"); sys.exit(1 if FAIL else 0)
