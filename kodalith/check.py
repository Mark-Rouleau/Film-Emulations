#!/usr/bin/env python3
"""check.py - Kodalith regression and sanity checks (must end "ALL CHECKS OK"). Exit code 1 on any failure.

Revision history
  1.0  2026-12-25  first version.
"""
import filecmp, os, re, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent; REL = ROOT / "release"; REPO = ROOT.parent
sys.path.insert(0, str(ROOT))
import build as B
KM, T, AT = B.KM, B.T, B.AT; PR = B.load("kodalith_presets", "presets.py")
bad = 0
def ok(c, m):
    global bad; bad += not c; print(("PASS  " if c else "FAIL  ") + m)
rd = lambda p: p.read_text(encoding="utf-8")
TABLE_RE = re.compile(r'crs:Table_([0-9A-F]+)="([^"]*)"')
def table_of(t):
    v = TABLE_RE.findall(t)[0][1]
    for a, b in (("&quot;", '"'), ("&lt;", "<"), ("&gt;", ">"), ("&amp;", "&")): v = v.replace(a, b)
    return AT.parse(AT.decode(v))
# The tables tried in Lightroom as private tests 0.1 and 0.2 (MD5 of the encoded table). Changing one is a change of look: do it on purpose.
APPROVED = {"Kodalith_D-11_Scan": "4A0744CC0EB54E69D310845E5FFBEB8B", "Kodalith_D-11_Print": "4DC53B708209EE40DECFAB3F88DB3846"}

def _open(b):
    """An .xmp's text with its profile tables taken out, and those tables unpacked (their compressed bytes depend on the machine's zlib)."""
    t = b.decode("utf-8"); un = lambda v: AT.decode(v.replace("&quot;", '"').replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&"))
    return TABLE_RE.sub(r"T\1", t), [un(v) for _, v in TABLE_RE.findall(t)]

# 1. rebuild
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run([sys.executable, "-I", str(ROOT / "build.py"), tmp], check=True, capture_output=True); TT = Path(tmp)
    a, c = (sorted(str(p.relative_to(d)) for p in d.rglob("*") if p.is_file()) for d in (REL, TT))
    ok(a == c and len(a) == 19, f"release/: the expected {len(a)} files, none extra")
    sys.path.append(str(ROOT.parent / "tools")); import same_guide as _SG   # 2026-12-30: the guide may differ in bytes if pages, text and pixels are the same
    diff = [n for n in a if n not in c or (_SG.pdf_diff if n.endswith(".pdf") else (lambda x, y: _open(x) != _open(y)) if n.endswith(".xmp") else lambda x, y: x != y)((REL / n).read_bytes(), (TT / n).read_bytes())]
    ok(not diff, f"release/: every file the same as a fresh build {diff or ''}")
for f in ("LICENSE", "LICENSE-CONTENT", "LICENSING.md", "CHANGELOG.md"): ok(filecmp.cmp(REL / f, ROOT / f, shallow=False), f"release/{f} identical to kodalith/{f}")
ok(all(filecmp.cmp(ROOT / f, REPO / f, shallow=False) for f in ("LICENSE", "LICENSE-CONTENT")), "license texts identical to the repository's")

# 2. data
for f, s in (("kodalith_characteristic.csv", "TI1105"), ("el_camera_sensitivity.csv", "TI2104"), ("camera2000_sensitivity.csv", "TI1995"), ("kodalith_mtf.csv", "Elie")):
    ok(s in "".join(rd(ROOT / "data" / f).splitlines()[:3]), f"data/{f} names its source ({s})")
ok("Stand-in" in rd(ROOT / "data" / "el_camera_sensitivity.csv"), "data/el_camera_sensitivity.csv says it is a stand-in")
m = KM.Kodalith(); sl = lambda c, a, b: (b - a) / float(np.subtract(*(KM.Kodalith(curve=c).logh_at(q) for q in (b, a))))
s11, sk = sl("d11_2.0", .5, 2), sl("kodalith_2.75", .5, 2)
ok(4.2 < s11 < 4.6 and 8.4 < sk < 9.4, f"curve slopes, density 0.5-2: D-11 2 min {s11:.1f}, Kodalith developer {sk:.1f} (guide: 4.4, about 9)")
ok(np.abs(m.w - [-.184, .733, .451]).max() < .001 and abs(m.w.sum() - 1) < 1e-12, f"exposure weights {np.round(m.w, 3)}, sum 1")

# 3. profiles
g = np.linspace(0, 1, 33); X = np.stack(np.meshgrid(g, g, g, indexing="ij"), -1).reshape(-1, 3); ramp = np.repeat(np.linspace(0, 1, 1025)[:, None], 3, 1)
def tri(L, x):
    n = L.shape[0]; p = np.clip(x, 0, 1) * (n - 1); i = np.minimum(p.astype(int), n - 2); f = p - i; o = 0
    for k in range(8):
        b = [k >> 2 & 1, k >> 1 & 1, k & 1]; o = o + np.prod([f[:, j] if b[j] else 1 - f[:, j] for j in range(3)], 0) * L[i[:, 0] + b[0], i[:, 1] + b[1], i[:, 2] + b[2]]
    return o
st = np.linspace(-5, 5, 4001); width = {}
for stem, (name, look, _) in B.PROFILES.items():
    t = rd(REL / "Profiles" / f"{stem}.xmp"); q = table_of(t); L = np.array(q["samples"], float) / 65535
    ok(q["div"] == 33 and q["primaries"] == 2 and q["gamma"] == 1 and (L[:, 0] == L[:, 1]).all() and (L[:, 0] == L[:, 2]).all(), f"{stem}: 33 points, ProPhoto primaries, sRGB curve, every node gray")
    ok(re.search(r'crs:RGBTable="([0-9A-F]+)"', t).group(1) == APPROVED[stem], f"{stem}: the table tried in Lightroom")
    ok(np.abs(L[:, 0] - m.render(X, look)).max() <= .5 / 65535 + 1e-9, f"{stem}: table = model at every node")
    L = L[:, 0].reshape(33, 33, 33); o = tri(L, ramp)
    ok(L[0, 0, 0] == 0 and L[-1, -1, -1] == 1 and ((np.maximum.accumulate(o) - o).max() * 255 < .01), f"{stem}: black 0, white 1, grays never reverse (largest dip {(np.maximum.accumulate(o) - o).max() * 255:.4f} level, limit 0.01)")
    mid = tri(L, np.full((1, 3), KM.MID))[0]; ok(abs(mid - KM.MID) < .004, f"{stem}: middle gray stays ({mid * 255:.0f}, {KM.MID * 255:.0f} of 255)")
    e = np.abs(o - m.render(ramp, look)).max() * 255; ok(e < 5, f"{stem}: grays between nodes within {e:.1f} levels of the model (limit 5)")
    y = {"scan": m.scan, "print": m.print_}[look](st * .30103); k = (y > .05) & (y < .95); width[look] = float(np.ptp(st[k]))
    rng = np.random.default_rng(1); x = rng.random((20000, 3))
    for space, n, sub in B.CUBE_SPACES:
        lines = rd(REL / "LUTs (cube)" / sub / (f"{stem}.cube" if not sub else f"{stem}_{space.replace(' ', '')}.cube")).splitlines()
        v = np.array([l.split() for l in lines if l[:1] in "0123456789"], float); ok(len(v) == n ** 3 and (v[:, 0] == v[:, 1]).all() and (v[:, 0] == v[:, 2]).all(), f"{stem}: {space} LUT has {n}^3 gray values")
        dec, enc = B.CURVE[space]; a = T.srgb_encode(dec(tri(v[:, 0].reshape(n, n, n).transpose(2, 1, 0), x))); b = tri(L, T.srgb_encode(np.clip(dec(x) @ B.TO_PROPHOTO[space].T, 0, 1)))
        d = np.abs(a - b) * 255; ok(np.median(d) < 1 and np.percentile(d, 99) < (8 if look == "scan" else 20), f"{stem}: {space} LUT vs profile, random colors: median {np.median(d):.2f}, 99th percentile {np.percentile(d, 99):.1f} levels")
ok(2.8 < width["scan"] < 3.2 and .9 < width["print"] < 1.2, f"stops of gray (5-95 %): scan {width['scan']:.1f}, print {width['print']:.1f} (guide: about 3 and 1)")
sr = lambda c: T.srgb_encode(np.clip(T.srgb_decode(np.array([c], float)) @ B.TO_PROPHOTO["sRGB"].T, 0, 1)); lv = lambda c: float(m.render(sr(c), "scan")[0])
ok(lv((.75, .08, .1)) < .05 and lv((.85, .8, .2)) > lv((.8, .45, .15)) + .3 and lv((.3, .6, .3)) > lv((.6, .3, .3)), "ortho response: red black, orange much darker than yellow, green lighter than red")

# 4. presets, recipes
r = subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "fit_film_sharpness.py"), "--check"], capture_output=True, text=True); ok(r.returncode == 0, (r.stdout.strip().splitlines() or [r.stderr[-300:]])[-1])
_fs = B.load("kodalith_fit", os.path.join("tools", "fit_film_sharpness.py")).SHIPPED
ok((PR.PRESETS[PR.FS35][0],) * 2 == _fs["35mm"] and (PR.PRESETS[PR.FS45][0], PR.PRESETS[PR.RESET][0]) == _fs["4x5"], "the presets' Sharpening Amounts are the fitted ones (0; 10 / 40)")
for n, (s, _) in PR.PRESETS.items():
    h = {k: v for k, v in PR.RC.head(rd(REL / "Presets" / PR.fname(n))) if k not in PR.RC.META}; ok(h == dict(Texture="0", Sharpness=str(s), SharpenRadius="+1.0", SharpenDetail="25"), f"{n}: only sharpening and Texture ({s} / 1.0 / 25, 0)")
for n, (stem, sh) in PR.RECIPES.items():
    t = rd(REL / "Recipes" / PR.fname(n)); h = {k: v for k, v in PR.RC.head(t) if k not in PR.RC.META}; p = rd(REL / "Profiles" / f"{stem}.xmp")
    ok(h["Sharpness"] == str(PR.PRESETS[sh][0]) and t.count("<crs:Look>") == 1 and TABLE_RE.findall(t) == TABLE_RE.findall(p) and f'crs:UUID="{dict(PR.RC.head(p))["UUID"]}"' in t and "Mask" not in t, f"{n}: its preset's settings, its profile once, no mask")
xs = list(REL.rglob("*.xmp")); ids = [re.search(r'crs:UUID="([^"]*)"', rd(p)).group(1) for p in xs]; ok(len(set(ids)) == len(ids) == 7, "seven different internal IDs")

# 5. version, guide, names, privacy
V = B.VERSION; ok(all(f"Version {V}." in rd(p) for p in xs), f"every .xmp says Version {V}."); ok(f"- v{V}\n" in rd(ROOT / "README.md") and rd(REL / "README.txt").startswith(f"Kodalith for Lightroom {V}\n") and re.search(r"^## (\d\S*)", rd(ROOT / "CHANGELOG.md"), re.M).group(1) == V, f"README, release README and CHANGELOG say {V}")
from pypdf import PdfReader
gt = " ".join(" ".join(pg.extract_text() for pg in PdfReader(str(REL / "Kodalith_for_Lightroom_Guide.pdf")).pages).split())
need = [f"Version {V}", *(v[0] for v in B.PROFILES.values()), *PR.PRESETS, *PR.RECIPES, *(f"{s}.cube" for s in B.PROFILES), "_DisplayP3", "_ProPhoto", "4.4", "EL Camera Film", "D-76", "0.04 stop"]
ok(all(n in gt for n in need), f"guide names everything shipped and the main facts {[n for n in need if n not in gt]}")
f = []
for p in ROOT.rglob("*"):
    if not p.is_file() or "__pycache__" in p.parts: continue
    if p.suffix.lower() in (".pdf", ".jpg", ".jpeg", ".png", ".tif", ".tiff", ".dng", ".json", ".npy", ".zip") and p.name != "Kodalith_for_Lightroom_Guide.pdf": f.append(f"binary {p.name}")
    if p.suffix in (".py", ".md", ".txt", ".csv", ".cube", ".xmp"):
        t = TABLE_RE.sub("", p.read_text(encoding="utf-8", errors="replace")); f += [f"e-mail address in {p.name}"] * bool(re.search(r"[\w.+-]+@[\w-]+\.[A-Za-z]{2,}", t)) + [f"local path in {p.name}"] * ("/home/" + "claude" in t)
ok(not f, f"privacy / data scan: {f or 'clean'}")
for a in ([str(REPO / "tools" / "name_sweep.py"), str(ROOT), str(REPO / "README.md"), str(REPO / "LICENSING.md"), "--git-log", "0"], [str(REPO / "tools" / "readme_downloads.py"), "kodalith"]):
    r = subprocess.run([sys.executable, *a], capture_output=True, text=True); ok(r.returncode == 0, " ".join(r.stdout.split()) or r.stderr[-300:])
print("ALL CHECKS OK" if not bad else f"{bad} CHECK(S) FAILED"); sys.exit(1 if bad else 0)
