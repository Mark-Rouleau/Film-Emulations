#!/usr/bin/env python3
"""check.py [BUILD_DIR] - regression check. Rebuilds into BUILD_DIR (default build/) unless --no-build, then:
  1. Profiles, LUTs, Presets, Recipes: identical to release/. LUTs byte for byte; .xmp files by content: every embedded
     table decoded and compared value for value, and all other text compared exactly (the profile UUID is the MD5 of its
     table, so any change to a table shows up here). 1.29.1: the compressed table bytes are not compared, because zlib
     builds (classic zlib, zlib-ng) compress the same table differently; the old byte comparison failed on such machines.
  1a. (1.31) LUT folders are compared recursively. Top-level sRGB cubes byte for byte; Display P3 / ProPhoto cubes by value: header lines
     exactly, numbers within 2e-6 (they are computed; another machine's floating point may round the last printed digit differently).
  1b. License files: LICENSE, LICENSE-CONTENT, LICENSING.md in release/, identical to the repository's own (1.29.1).
  1c. (2.0 work) The Kodachrome 25 / 64 tables reproduce from Kodak's data: src/make_kodak_tables.py --check recomputes
     them with src/kodak_model.py and compares with tables/ (max difference under 1e-6).
  1d. (2.0 work) The 1955-1973 KC Slide tables reproduce from the 1956-2010 tables: src/make_middle_tables.py --check.
  (1f, added for the unreleased 2.2, checked the 1962-1973 KC Slide tables; removed in 2.1.1 with that profile.)
  1h. (2.7) The dye-bleach print tables reproduce: src/make_print_tables.py --check.
  1i. (2.7) The dye-bleach prints, measured on their finished profile tables: grays neutral and rising; largest step between table
     nodes 15 (Oklab x100, Ektachrome's limit); and strong reds keep detail - along ramps of three artificial reds the brighter half
     must cover at least 0.8 of the lightness range it has on the slide profile, and never get darker. (Ektachrome 1.1, without
     the red step, kept 0.20-0.51 of it; the fault showed on a photo of a tower lit by red LEDs.)
     Leaf greens (72 colors, Oklab L .30-.65, hue 118-138, C/L .12-.22): median strength C/L 1.05-1.20 of the slide profile's (the material's
     character, x1.11-1.14 at middle gray, is there), none over 1.45, hue at most 17 deg bluer (measured 16.1 on 1955-1973, 14 and 13 on K25 and K64).
     The first build fails: strength reached 1.57 / 1.99 / 1.97 and hue 19 / 22 / 20 deg.
     Outside the green band the model's green step changes nothing at all.
     (1k: KC Gallery Print is retired; the READMEs' preset and recipe counts match the files.)
     (1j: in order of name, each print comes right after its slide.)
     Hue order of the profile tables: 0.15 deg (K25, K64), 2.0 (1967-1973, the print of 1955-1973 KC Slide).
  1e. (2.1.1) Every table in tables/ reaches black (black node <= 0.001) and white (white node >= 0.99 in every channel;
     the 1956-2010-based tables end at 0.990, the early ones at 1.0). 2.0 and 2.1 shipped K25 with white at 0.9527.
  1g. (2.3) The 1955-1973 darks correction (make_middle_tables 1.3) changes only the darks: against the lift-only table,
     gray nodes (chroma < .01) and nodes at Oklab L >= .55 are unchanged (1e-6), the chroma gain is between 1 and 2, and
     hue (above L .05, where the encoder's clip at 0 is not involved) and lightness are unchanged where the color stays
     inside the table's space. tools/fit_darks.py --check
     reproduces data/kc1955_darks_fit.json when the colour-science package is installed (skipped otherwise).
  2. Guide: same text as release/ (PDF bytes carry a timestamp, so the extracted text is compared; needs pypdf).
  3. Name check: no truncated or retired profile names ("KC Slid", "KC Shee", "KC Slide v.1" ...) in descriptions, README, guide.
  4. Privacy / data scan over the whole repository: no e-mail addresses, no Kodak K3 target file, no untraced third-party
     data files, no images.
  5. (2.5.1) One release number everywhere: RELEASE in src/make_presets.py must be the number on the guide's first page,
     on release/README.txt's first line, in README.md's "Current release", in the first release entry of CHANGELOG.md and
     release/CHANGELOG.md, in the top-level README's Kodachrome row, and at the end of every preset and recipe description
     ("Version <RELEASE>."). The guide said "Release 2.4" in 2.5 (and 2.1.1 through 2.3) because its number was typed in.
  6. (2026-12-16) Shapes, as Gold 200 / TC check theirs, on every table in tables/ that ships (tetrahedral, Oklab x100): grays
     neutral and monotonic at the nodes; smoothness through greens (limit 8, where output L > 5); the step off black (4.5 -
     the slide profiles' largest step is in the first table cell); all hues (10); hue order - the largest backtrack of output
     hue along rings of input hue (L 40-88, C 4-16) under a ceiling recorded per profile (HUE_BACK), so none gets worse.
  7. (2026-12-16) The film sharpness fit reproduces the shipped settings: tools/fit_film_sharpness.py --check (KC Film
     Sharpness mask -51, its per-size advice where it holds (within 1 % of the best), the K25 / K64 recipes' Texture
     +35 / +7 - 2.6, on the corrected E-55 MTF; 2.5: +8 / -10), and KC Film Sharpness K25 / K64 (2.6) carrying
     the same mask and Texture as their film's recipe.
  8. (2026-12-16) The shared visibility tool's self-test: ../tools/visibility.py --selftest.
  9. (2026-12-16) Name sweep: no third-party product names in kodachrome/, the top-level README / LICENSING.md and
     tools/ - ../tools/name_sweep.py (SHA-256 fingerprints only; the names stay in the private project notes).
  10. (2026-12-16) The top-level README's Kodachrome row links the install zip of this release
     (kodachrome-v<RELEASE>/Kodachrome_for_Lightroom_<RELEASE>.zip) and no other - ../tools/readme_downloads.py.
  Exit code 1 on any failure."""
import sys, re, subprocess, filecmp
from pathlib import Path
ROOT = Path(__file__).resolve().parent; REL = ROOT / "release"
sys.path.insert(0, str(ROOT / "src")); import hald_cube as h
TABLE_RE = re.compile(r'crs:Table_([0-9A-F]+)="([^"]*)"')
def same_file(a, c):
    if a.suffix != ".xmp": return filecmp.cmp(a, c, shallow=False)
    ta, tc = a.read_text(encoding="utf-8"), c.read_text(encoding="utf-8")
    if TABLE_RE.sub(r"T\1", ta) != TABLE_RE.sub(r"T\1", tc): return False
    da, dc = TABLE_RE.findall(ta), TABLE_RE.findall(tc)
    return [k for k, _ in da] == [k for k, _ in dc] and all(h.b85_zlib_decode(x) == h.b85_zlib_decode(y) for (_, x), (_, y) in zip(da, dc))
args = [a for a in sys.argv[1:] if not a.startswith("--")]; b = Path(args[0] if args else ROOT / "build").resolve(); bad = 0
if "--no-build" not in sys.argv: subprocess.run([sys.executable, str(ROOT / "build.py"), str(b)], check=True)
def same_cube(a, c):   # 1.31: computed cubes by value
    la, lc = a.read_text().splitlines(), c.read_text().splitlines()
    if len(la) != len(lc): return False
    num = lambda l: len(l.split()) == 3 and l[:1] in "0123456789-."
    if [l for l in la if not num(l)] != [l for l in lc if not num(l)]: return False
    import numpy as np
    va = np.array([l.split() for l in la if num(l)], float); vc = np.array([l.split() for l in lc if num(l)], float)
    return va.shape == vc.shape and float(np.abs(va - vc).max()) <= 2e-6
for sub in ("Profiles", "LUTs (cube)", "Presets", "Recipes"):
    a = sorted(str(p.relative_to(REL / sub)) for p in (REL / sub).rglob("*") if p.is_file())                 # 1.31: recursive
    c = sorted(str(p.relative_to(b / sub)) for p in (b / sub).rglob("*") if p.is_file()) if (b / sub).exists() else []
    same_file_ = lambda x, y: same_cube(x, y) if (x.suffix == ".cube" and x.parent.name in ("Display P3", "ProPhoto")) else same_file(x, y)
    diff = [n for n in a if n not in c or not same_file_(REL / sub / n, b / sub / n)] + [n for n in c if n not in a]
    print(f"{sub}: {len(a)} files, differing: {diff or 'none'}"); bad += bool(diff)
lic = [f for f in ("LICENSE", "LICENSE-CONTENT", "LICENSING.md") if not (REL / f).is_file() or not filecmp.cmp(REL / f, ROOT / f, shallow=False)]
print("license files in release/:", "OK" if not lic else f"missing or different: {lic}"); bad += bool(lic)
kt = subprocess.run([sys.executable, str(ROOT / "src" / "make_kodak_tables.py"), "--check"], capture_output=True, text=True)   # 2.0 work
print(kt.stdout.strip().splitlines()[-1] if kt.stdout.strip() else kt.stderr[-300:]); bad += kt.returncode != 0
mt = subprocess.run([sys.executable, str(ROOT / "src" / "make_middle_tables.py"), "--check"], capture_output=True, text=True)   # 2.0 work
print(mt.stdout.strip().splitlines()[-1] if mt.stdout.strip() else mt.stderr[-300:]); bad += mt.returncode != 0
pt = subprocess.run([sys.executable, str(ROOT / "src" / "make_print_tables.py"), "--check"], capture_output=True, text=True)   # 1h (2.7)
print(pt.stdout.strip().splitlines()[-1] if pt.stdout.strip() else pt.stderr[-300:]); bad += pt.returncode != 0
import numpy as np   # 1e (2.1.1): every table reaches black and white (2.0 / 2.1 shipped K25 with white at 0.9527)
ends = {t.name: (float(np.load(t)[0, 0, 0].max()), float(np.load(t)[-1, -1, -1].min())) for t in sorted((ROOT / "tables").glob("*.npy"))}
short = {n: e for n, e in ends.items() if e[0] > 1e-3 or e[1] < 0.99}
print(f"tables reach black and white ({len(ends)}):", "OK" if not short else f"FAILED {short}"); bad += bool(short)
# 1j (2.7): Lightroom lists profiles by name - each print must come right after the slide it is made from
_nm = sorted(m["name"] for m in __import__("json").load(open(ROOT / "tables" / "profiles.json", encoding="utf-8")).values())
_ap = [n for n in _nm if n.endswith(" Dye-Bleach Print") and _nm[_nm.index(n) - 1] != n[:-len(" Dye-Bleach Print")].replace("1967-1973", "1955-1973")]   # material sold from 1967
_ap += ["not three prints"] * (sum(n.endswith(" Dye-Bleach Print") for n in _nm) != 3)
print("each print listed right after its slide:", "OK" if not _ap else f"FAILED {_ap}"); bad += bool(_ap)
# 1k (2.7): KC Gallery Print is retired - no file of it in the release, and the guide and README.txt give the number of files that are there
_gp = [p.name for d in ("Presets", "Recipes") for p in (REL / d).glob("*.xmp") if "Gallery" in p.read_text(encoding="utf-8")]
_np, _nr = (len(list((REL / d).glob("*.xmp"))) for d in ("Presets", "Recipes")); _rt = (REL / "README.txt").read_text(encoding="utf-8").split("CHANGED SINCE")[0]
_ct = [int(x) for x in re.findall(r'\(KC\)" \((\d+)\)', _rt)]; _rm = (ROOT / "README.md").read_text(encoding="utf-8")
if _ct[:2] != [8, _np - 8] or _ct[2:] != [_nr] or f"| {_np} presets" not in _rm or f"| {_nr} one-click" not in _rm: _gp.append(f"counts {_ct} against {_np} presets, {_nr} recipes")
if f"Print presets ({_np - 8})" not in (ROOT / "src" / "make_guide.py").read_text(encoding="utf-8"): _gp.append("print preset count in the guide")
print(f"KC Gallery Print retired; {_np} presets and {_nr} recipes, as the READMEs say:", "OK" if not _gp else f"FAILED {_gp}"); bad += bool(_gp)
# 1i (2.7): the dye-bleach prints on their finished tables
def _prints():
    import json, lut_spaces as L
    meta = json.load(open(ROOT / "tables" / "profiles.json", encoding="utf-8")); sp = lambda m: {2: "ProPhoto", 3: "Display P3"}.get(m.get("primaries", 0), "sRGB"); f = []; hr = np.arange(0, 360, .5)
    LEAF = np.array([[l, l * s * np.cos(np.radians(h)), l * s * np.sin(np.radians(h))] for l in np.arange(.30, .66, .05) for h in (118, 128, 138) for s in (.12, .17, .22)])
    def back(T, s):          # hue order on the profile table: largest backtrack, as on the sRGB tables below
        w = 0.0
        for q in range(40, 92, 4):
            for c in (4, 8, 12, 16):
                x = L.ok_lin(np.stack([np.full_like(hr, q), c * np.cos(np.radians(hr)), c * np.sin(np.radians(hr))], 1) / 100); k = np.all((x >= 0) & (x <= 1), 1)
                if k.sum() < 2: continue
                o = L.lin_ok(np.maximum(L._apply_table(np.clip(x, 0, 1), T, s, "channel"), 0)); h = np.degrees(np.unwrap(np.arctan2(o[:, 2], o[:, 1])))[k]; w = max(w, float((np.maximum.accumulate(h) - h).max()))
        return w
    tab = lambda k: (np.load(ROOT / "tables" / meta[k]["profile_table"]).astype(float), sp(meta[k])); lab = lambda t, s: 100 * L.lin_ok(np.maximum(L.TABLE_SPACE[s][1](L.s_dec(t.reshape(-1, 3))), 0))
    for k, slide in (("1967-1973_KC_Slide_Dye_Bleach_Print", "1955-1973_KC_Slide"), ("1974-2010_KC_Slide_K25_Dye_Bleach_Print", "1974-2010_KC_Slide_K25"), ("1974-2010_KC_Slide_K64_Dye_Bleach_Print", "1974-2010_KC_Slide_K64")):
        T, s = tab(k); S, ss = tab(slide); o = lab(T, s).reshape(33, 33, 33, 3); i = np.arange(33); g = o[i, i, i]
        step = max(np.linalg.norm(np.diff(o, axis=a), axis=-1).max() for a in range(3)); keep, fall = 9.0, 0.0
        for c in ((1, 0, 0), (1, .15, .12), (.85, .1, .12)):
            x = L.s_dec(np.linspace(.15, 1, 33))[:, None] * L.s_dec(np.array(c, float))[None]
            a, b = (100 * L.lin_ok(np.maximum(L._apply_table(x, t, q, "channel"), 0))[:, 0] for t, q in ((T, s), (S, ss))); keep = min(keep, (a[-1] - a[16]) / (b[-1] - b[16])); fall = min(fall, float(np.diff(a).min()))
        gp = L.ok_lin(LEAF); ga, gb = (L.lin_ok(np.maximum(L._apply_table(gp, t, q, "channel"), 0)) for t, q in ((T, s), (S, ss))); cl = lambda z: np.hypot(z[:, 1], z[:, 2]) / z[:, 0]
        gr = cl(ga) / cl(gb); gh = (np.degrees(np.arctan2(ga[:, 2], ga[:, 1]) - np.arctan2(gb[:, 2], gb[:, 1])) + 180) % 360 - 180
        bad_ = [n for n, v in (("leaf greens", not 1.05 <= np.median(gr) <= 1.20 or gr.max() > 1.45 or gh.max() > 17), ("grays", np.hypot(g[:, 1], g[:, 2]).max() > .05 or np.diff(g[:, 0]).min() < 0), ("step", step > 15), ("red detail", keep < .8 or fall < -.05), ("hue order", back(T, s) > (2.0 if k.startswith("1967") else .15))) if v]
        print(f"  {k}: largest step {step:.1f} (15), detail kept in bright strong reds {100 * keep:.0f} % of the slide's (80), hue backtrack {back(T, s):.2f} deg, leaf greens x{np.median(gr):.2f} (at most {gr.max():.2f}), {gh.max():+.0f} deg" + (f"  FAILED {bad_}" if bad_ else "")); f += bad_
    import dye_bleach_print as KP       # the green step leaves everything outside its band exactly alone
    d = np.random.default_rng(3).random((4000, 3))
    for n, m, shown in (("K64", KP.FilmPrint("64"), None), ("1955-1973", KP.EarlyPrint(), None)):
        o = KP.EM.green_weight(KP.EM.oklab_signed((m.shown if n == "K64" else m.slide)(d))) == 0; a, b = m.render(d), m._print(d)
        if not (np.array_equal(a[o], b[o]) and .3 < o.mean() < .95 and np.abs(a[~o] - b[~o]).max() > .01): f.append(f"{n}: green step outside its band")
    return f
_pf = _prints(); print("dye-bleach prints (grays, steps, red detail, greens):", "OK" if not _pf else f"FAILED {_pf}"); bad += bool(_pf)
# 1g (2.3): the 1955-1973 darks correction changes only the darks
import json as _json, importlib.util as _iu
import make_middle_tables as _MT, lut_spaces as _LS
_fit = _json.load(open(ROOT / "data" / "kc1955_darks_fit.json")); _dk = []
for _sp, _sx in (("Display P3", "_P3"), ("sRGB", "")):
    _A, _ = _MT.lift(np.load(ROOT / "tables" / f"1956-2010_KC_Slide{_sx}.npy"), _sp); _B = np.load(ROOT / "tables" / f"1955-1973_KC_Slide{_sx}.npy")
    _M = _LS.P3_TO_S if _sp == "Display P3" else np.eye(3)
    _oa = _LS.lin_ok(_LS.s_dec(_A.reshape(-1, 3)) @ _M.T); _ob = _LS.lin_ok(_LS.s_dec(_B.reshape(-1, 3)) @ _M.T)
    _d = np.abs(_A - _B).reshape(-1, 3).max(1); _Ca = np.hypot(_oa[:, 1], _oa[:, 2]); _Cb = np.hypot(_ob[:, 1], _ob[:, 2])
    _keep = (_Ca < .01) | (_oa[:, 0] >= .55)
    if _d[_keep].max() > 1e-6: _dk.append(f"{_sp}: grays / L >= .55 changed {_d[_keep].max():.1e}")
    _g = _MT.darks_gain(_oa, _fit)
    if _g.min() < 1 - 1e-9 or _g.max() > 2 + 1e-9: _dk.append(f"{_sp}: gain outside 1-2")
    _in = np.abs(_Cb - _Ca * _g) < 1e-4   # colors not moved to the gamut edge
    _dh = np.abs((np.degrees(np.arctan2(_ob[:, 2], _ob[:, 1]) - np.arctan2(_oa[:, 2], _oa[:, 1])) + 180) % 360 - 180)
    if (np.abs(_ob[_in, 0] - _oa[_in, 0]).max() > 1e-4) or (_dh[_in & (_Ca > .01) & (_oa[:, 0] > .05)].max() > 0.05): _dk.append(f"{_sp}: hue or lightness changed")   # below L .05 the encoder's clip at 0 turns hue up to 0.12 deg
print("1955-1973 darks change only the darks:", "OK" if not _dk else f"FAILED {_dk}"); bad += bool(_dk)
if _iu.find_spec("colour") is not None:
    _fd = subprocess.run([sys.executable, str(ROOT / "tools" / "fit_darks.py"), "--check"], capture_output=True, text=True)
    print(_fd.stdout.strip().splitlines()[-1] if _fd.stdout.strip() else _fd.stderr[-300:]); bad += _fd.returncode != 0
else:
    print("darks fit reproduces: SKIPPED (colour-science not installed)")
def pdf_text(p):
    from pypdf import PdfReader
    return " ".join(" ".join(pg.extract_text() for pg in PdfReader(p).pages).split())
G = "Kodachrome_for_Lightroom_Guide.pdf"
try:
    same = pdf_text(REL / G) == pdf_text(b / G); print("guide text identical:", same); bad += not same
except ImportError: print("guide: pypdf not installed, text not compared")
except FileNotFoundError: print("guide: not built"); bad += 1
BADNAME = re.compile(r"KC Slid(?!e)|KC Shee(?!t)|KC (?:Slide|Sheet) v\.[12]")
texts = {str(p.relative_to(ROOT)): re.search(r"<crs:Description>.*?</crs:Description>", p.read_text(encoding="utf-8"), re.S).group(0)
         for d in ("Profiles", "Presets", "Recipes") for p in (REL / d).glob("*.xmp")}
texts["release/README.txt"] = (REL / "README.txt").read_text(encoding="utf-8").split("UPGRADING")[0]
try: texts["guide"] = pdf_text(REL / G).replace("v.2 pale-sky", "")
except ImportError: pass
hits = {n: BADNAME.findall(t) for n, t in texts.items() if BADNAME.findall(t)}; print("truncated / retired names:", hits or "none"); bad += bool(hits)
EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.(?:com|net|org|edu|gov|io)\b")
TABLE = re.compile(r'crs:Table_[0-9A-F]+="[^"]*"')
found = []
for p in ROOT.rglob("*"):
    if not p.is_file() or ".git" in p.parts or b in p.parents: continue
    r = str(p.relative_to(ROOT))
    if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".tif", ".tiff", ".dng", ".raw", ".webp"): found.append(f"image {r}")
    if re.search(r"(?i)k3\d{6}|\.q60$|kodachrome64_e88\.json|acr3_tone|handoff", p.name): found.append(f"protected file {r}")
    if p.suffix in (".py", ".md", ".txt", ".xmp", ".json", ".cube"):
        t = TABLE.sub("", p.read_text(encoding="utf-8", errors="replace"))
        found += [f"e-mail address in {r}" for _ in EMAIL.findall(t)]
print("privacy / data scan:", found or "clean"); bad += bool(found)
# 5 (2.5.1): one release number everywhere (the guide's subtitle was typed in and went stale twice)
_rel = re.search(r'^RELEASE = "([0-9.]+)"', (ROOT / "src" / "make_presets.py").read_text(encoding="utf-8"), re.M).group(1); _vb = []
try:
    from pypdf import PdfReader as _PR
    for _w, _p in (("release", REL / G), ("build", b / G)):
        if _p.is_file() and f"Release {_rel} " not in " ".join(_PR(_p).pages[0].extract_text().split()) + " ": _vb.append(f"guide page 1 ({_w})")
except ImportError: print("guide page 1: pypdf not installed, not checked")
if not (REL / "README.txt").read_text(encoding="utf-8").startswith(f"Kodachrome for Lightroom - Release {_rel} ("): _vb.append("release/README.txt first line")
if f"**Current release: {_rel} (" not in (ROOT / "README.md").read_text(encoding="utf-8"): _vb.append("README.md current release")
for _c in (ROOT / "CHANGELOG.md", REL / "CHANGELOG.md"):
    _h = [l for l in _c.read_text(encoding="utf-8").splitlines() if l.startswith("## ") and not l.startswith("## Repository only")]
    if not _h or not _h[0].startswith(f"## {_rel} ("): _vb.append(f"{_c.relative_to(ROOT)} first release entry {_h[0] if _h else None!r}")
_top = ROOT.parent / "README.md"
if _top.is_file() and not re.search(rf"\[`kodachrome/`\]\(kodachrome/\) \| {re.escape(_rel)} \(", _top.read_text(encoding="utf-8")): _vb.append("top-level README row")
for _d in ("Presets", "Recipes"):
    for _x in sorted((REL / _d).glob("*.xmp")):
        _m = re.search(r"<crs:Description>.*?</crs:Description>", _x.read_text(encoding="utf-8"), re.S)
        if not _m or not re.sub(r"<[^>]+>", "", _m.group(0)).strip().endswith(f"Version {_rel}."): _vb.append(f"{_d}/{_x.name} description")
print(f"release number {_rel} everywhere:", "OK" if not _vb else f"FAILED {_vb}"); bad += bool(_vb)
# 6 (2.6): shape checks as Gold 200 / TC run them, on every shipped table (tetrahedral interpolation, Oklab x100)
def _tetra(T, x):                       # T[r, g, b, c]; x encoded inputs 0..1
    n = T.shape[0] - 1; p = np.clip(x, 0, 1) * n; i = np.minimum(p.astype(int), n - 1); f = p - i
    r, g, bb = f[:, :1], f[:, 1:2], f[:, 2:]; J = lambda dr, dg, db: T[i[:, 0] + dr, i[:, 1] + dg, i[:, 2] + db]
    a, z = J(0, 0, 0), J(1, 1, 1); o = np.empty_like(x)
    for c, (k1, k2, w1, w2, w3) in (((r >= g) & (g >= bb), ((1, 0, 0), (1, 1, 0), r, g, bb)), ((r >= bb) & (bb > g), ((1, 0, 0), (1, 0, 1), r, bb, g)),
                                     ((bb > r) & (r >= g), ((0, 0, 1), (1, 0, 1), bb, r, g)), ((g > r) & (r >= bb), ((0, 1, 0), (1, 1, 0), g, r, bb)),
                                     ((g >= bb) & (bb > r), ((0, 1, 0), (0, 1, 1), g, bb, r)), ((bb > g) & (g > r), ((0, 0, 1), (0, 1, 1), bb, g, r))):
        c = c[:, 0]
        if c.any(): o[c] = a[c] + w1[c] * (J(*k1)[c] - a[c]) + w2[c] * (J(*k2)[c] - J(*k1)[c]) + w3[c] * (z[c] - J(*k2)[c])
    return o
_ok = lambda lin: _LS.lin_ok(lin) * 100
_okinv = lambda o: _LS.ok_lin(o / 100)
# Hue order: TC's rule is no backtrack (hue turns keep hue order). Kodachrome's tables backtrack slightly today (largest
# backtrack of output hue along a ring of input hue, rings L 40-88, C 4-16): recorded 2026-12-16 as ceilings so none gets worse.
# All are about 1 Oklab x100 or less (invisible); Mark (2026-12-16): "wait til we have a visible change to fix anything".
# Held fix for K25 / K64: yellows' lower taper 62-85 (kodak_model correct(); private notes) - when it ships, lower their
# ceilings to the new measured values (K25 0.30: a light-cyan backtrack near hue 202 remains; mutation test 2026-12-16). The early tables have no generator in the repo (fitted by private research scripts).
HUE_BACK = {"1938-1951_KC_Sheet": 4.85, "1939-1954_KC_Slide": 3.75, "1955-1973_KC_Slide": 0.05,
            "1974-2010_KC_Slide_K25": 0.90, "1974-2010_KC_Slide_K64": 0.20,
            "1967-1973_KC_Slide_Dye_Bleach_Print": 2.0, "1974-2010_KC_Slide_K25_Dye_Bleach_Print": 1.65, "1974-2010_KC_Slide_K64_Dye_Bleach_Print": 3.9}
# 2.7, measured 2026-12-24: the prints' backtracks (1.9 / 1.6 / 3.8 deg, dark browns) are the red-detail step sampled on 33 points of the sRGB LUT
# tables: at most 1.1 Oklab x100 (visible from 2). The K25 / K64 models have none, nor do their ProPhoto profile tables (check 1i holds those to 0.15).
_sh = []
for _n in ("1938-1951_KC_Sheet", "1939-1954_KC_Slide", "1955-1973_KC_Slide", "1974-2010_KC_Slide_K25", "1974-2010_KC_Slide_K64",
           "1967-1973_KC_Slide_Dye_Bleach_Print", "1974-2010_KC_Slide_K25_Dye_Bleach_Print", "1974-2010_KC_Slide_K64_Dye_Bleach_Print"):
    _T = np.transpose(np.load(ROOT / "tables" / f"{_n}.npy").astype(float), (2, 1, 0, 3)); _m = lambda x: _tetra(_T, x)
    _g = np.array([_T[i, i, i] for i in range(_T.shape[0])])
    if np.abs(_g - _g[:, 1:2]).max() > 1e-6 or np.diff(_g, axis=0).min() < -1e-9: _sh.append(f"{_n}: grays not neutral / monotonic")
    _rng = np.random.default_rng(1); _gr = _bl = 0.0
    for _ in range(300):
        _a = _rng.random(3) * [0.5, 0.9, 0.5]; _a[1] = max(_a[1], _a[0] + .1, _a[2] + .1); _a = np.clip(_a, 0, 1)
        _X = _a * np.linspace(0, 1, 200)[:, None]; _o = _ok(_LS.s_dec(_m(_X)))
        _dd = np.linalg.norm(np.diff(_o, axis=0), axis=1); _di = np.linalg.norm(np.diff(_ok(_LS.s_dec(_X)), axis=0), axis=1)
        _gr = max(_gr, float((_dd / np.maximum(_di, 1e-3))[_o[1:, 0] > 5].max())); _bl = max(_bl, float(_dd[_o[:-1, 0] < 3].max()))
    _rng = np.random.default_rng(4); _ah = 0.0
    for _ in range(300):
        _X = _rng.random(3) * np.linspace(0, 1, 200)[:, None]; _o = _ok(_LS.s_dec(_m(_X)))
        _dd = np.linalg.norm(np.diff(_o, axis=0), axis=1); _di = np.linalg.norm(np.diff(_ok(_LS.s_dec(_X)), axis=0), axis=1); _k = _o[1:, 0] > 8
        if _k.any(): _ah = max(_ah, float((_dd / np.maximum(_di, 1e-3))[_k].max()))
    _hr = np.arange(0, 360, 0.25); _bk = (0.0, "")        # hue order: largest backtrack of output hue along rings of input hue
    for _L in range(40, 92, 4):
        for _C in (4, 6, 8, 10, 12, 14, 16):
            _lin = _okinv(np.stack([np.full_like(_hr, _L), _C * np.cos(np.radians(_hr)), _C * np.sin(np.radians(_hr))], 1)); _in = np.all((_lin >= 0) & (_lin <= 1), 1)
            if _in.sum() < 2: continue
            _o = _ok(_LS.s_dec(_m(_LS.s_enc(np.clip(_lin, 0, 1))))); _h = np.where(_in, np.degrees(np.unwrap(np.arctan2(_o[:, 2], _o[:, 1]))), np.nan)
            _back = np.nanmax(np.fmax.accumulate(np.nan_to_num(_h, nan=-1e9)) - _h)
            if _back > _bk[0]: _bk = (float(_back), f"L{_L} C{_C} near hue {_hr[np.nanargmax(np.fmax.accumulate(np.nan_to_num(_h, nan=-1e9)) - _h)]:.0f}")
    _hs = (_bk[0], _bk[1])
    _f = [k for k, v, lim in (("greens", _gr, 8), ("off black", _bl, 4.5), ("all hues", _ah, 10), ("hue order", _hs[0], HUE_BACK[_n])) if v > lim]
    print(f"  {_n}: greens {_gr:.2f} (8, output L > 5), off black {_bl:.2f} (4.5), all hues {_ah:.2f} (10), hue backtrack {_hs[0]:.2f} deg ({_hs[1]}; ceiling {HUE_BACK[_n]})" + (f"  FAILED {_f}" if _f else ""))
    if _f: _sh.append(f"{_n}: {_f}")
print("shapes (grays, smoothness, step off black, hue order):", "OK" if not _sh else f"FAILED {_sh}"); bad += bool(_sh)
_fs = subprocess.run([sys.executable, str(ROOT / "tools" / "fit_film_sharpness.py"), "--check"], capture_output=True, text=True)   # 7
print(_fs.stdout.strip().splitlines()[-1] if _fs.stdout.strip() else _fs.stderr[-300:]); bad += _fs.returncode != 0
_vt = ROOT.parent / "tools" / "visibility.py"   # 8
if _vt.is_file():
    _v = subprocess.run([sys.executable, str(_vt), "--selftest"], capture_output=True, text=True)
    print(_v.stdout.strip().splitlines()[-1] if _v.stdout.strip() else _v.stderr[-300:]); bad += _v.returncode != 0
_ns = ROOT.parent / "tools" / "name_sweep.py"   # 9
if _ns.is_file():
    _r = subprocess.run([sys.executable, str(_ns), str(ROOT), str(ROOT.parent / "README.md"), str(ROOT.parent / "LICENSING.md"), str(ROOT.parent / "tools"), "--git-log", "0"], capture_output=True, text=True)
    print(_r.stdout.strip().splitlines()[-1] if _r.stdout.strip() else _r.stderr[-300:]); bad += _r.returncode != 0
_rd = ROOT.parent / "tools" / "readme_downloads.py"   # 10
if _rd.is_file():
    _r = subprocess.run([sys.executable, str(_rd), "kodachrome"], capture_output=True, text=True)
    print(_r.stdout.strip() if _r.stdout.strip() else _r.stderr[-300:]); bad += _r.returncode != 0
print("ALL CHECKS OK" if not bad else f"{bad} CHECK(S) FAILED"); sys.exit(1 if bad else 0)
