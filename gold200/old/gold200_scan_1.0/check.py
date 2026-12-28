#!/usr/bin/env python3
"""check.py - Gold 200 Scan regression and sanity checks (must end "ALL CHECKS OK"). Exit code 1 on any failure.

Revision history
  1.0  2026-12-27  first version.
"""
import colorsys, filecmp, hashlib, re, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent; REL = ROOT / "release"; REPO = ROOT.parent
sys.path.insert(0, str(ROOT))
import build as B
SM, AT = B.SM, B.AT; E, D = SM.E, SM.D; bad = 0
def ok(c, m):
    global bad; bad += not c; print(("PASS  " if c else "FAIL  ") + m)
rd = lambda p: p.read_text(encoding="utf-8")
TABLE_RE = re.compile(r'crs:Table_([0-9A-F]+)="([^"]*)"')
def table_of(t):
    v = TABLE_RE.findall(t)[0][1]
    for a, b in (("&quot;", '"'), ("&lt;", "<"), ("&gt;", ">"), ("&amp;", "&")): v = v.replace(a, b)
    return AT.parse(AT.decode(v))
# SHA-256 of the 33^3 table values tried in Lightroom as private test 2.0D. Changing it is a change of look: do it on purpose.
APPROVED = "72e133665d675a7a1f1c5d39764b4ad3164d41c782395f405ff9dddb7c60f015"
GUIDE = "Gold200_Scan_for_Lightroom_Guide.pdf"

# 1. rebuild
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run([sys.executable, "-I", str(ROOT / "build.py"), tmp], check=True, capture_output=True)
    a, c = (sorted(str(p.relative_to(d)) for p in d.rglob("*") if p.is_file()) for d in (REL, Path(tmp)))
    ok(a == c and len(a) == 10, f"release/: the expected {len(a)} files, none extra")
    diff = [n for n in a if n not in c or (REL / n).read_bytes() != (Path(tmp) / n).read_bytes()]; ok(not diff, f"release/: every file identical to a fresh build {diff or ''}")
ok(filecmp.cmp(ROOT / "LICENSE", REPO / "LICENSE", shallow=False) and rd(ROOT / "LICENSE-CONTENT").startswith("Creative Commons Attribution-ShareAlike 4.0 International"), "LICENSE is the repository's MIT text; LICENSE-CONTENT is CC BY-SA 4.0")

# 2. profile
t = rd(REL / "Profiles" / "Gold200_Scan.xmp"); q = table_of(t); s = np.array(q["samples"]); L = s.reshape(33, 33, 33, 3) / 65535
ok(hashlib.sha256(s.astype("<u2").tobytes()).hexdigest() == APPROVED, "profile: the table tried in Lightroom (test 2.0D)")
m = SM.Scan(); ok((np.array(B.GB.table_samples(m)[0]) == s).all() and q["div"] == 33, "profile: table = model at every node, 33 points")
g = L[np.arange(33), np.arange(33), np.arange(33)]
ok(np.ptp(g, 1).max() < 1e-3 and g[0].max() == 0 and g[-1].min() == 1 and (np.diff(g.mean(1)) > 0).all(), "grays neutral, black 0, white 1, never reversing")
v = np.repeat(np.linspace(0, 1, 1025)[:, None], 3, 1); y = m(v); ok(np.ptp(y, 1).max() < 1e-3 and (np.diff(y.mean(1)) >= 0).all(), "the same between the nodes (model, 1,025 grays)")
mid = float(m(np.full((1, 3), SM.MID))[0, 1]); ok(abs(mid - SM.MID) < .002, f"middle gray stays ({mid * 255:.1f}, {SM.MID * 255:.0f} of 255)")

# 3. color: smoothness limits as in the tests, and the look the guide describes
_X = np.linalg.inv(SM._BR) @ SM._PP
_A = np.array([[0.8189330101, 0.3618667424, -0.1288597137], [0.0329845436, 0.9293118715, 0.0361456387], [0.0482003018, 0.2643662691, 0.6338517070]])
_B = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]])
lab = lambda enc: np.cbrt(np.maximum(D(enc) @ _X.T @ _A.T, 0)) @ _B.T * 100
sr = lambda c: E(np.clip(D(np.asarray(c, float)) @ SM.SRGB_TO_PP.T, 0, 1)); C = lambda o: np.hypot(o[..., 1], o[..., 2]); H = lambda o: np.degrees(np.arctan2(o[..., 2], o[..., 1])) % 360
def rays(seed, green):                   # steps along 300 lines from black, against the same steps in the input (as gold200's smoothness test)
    a = np.random.default_rng(seed).random((300, 3))
    if green: a = a * [.5, .9, .5]; a[:, 1] = np.maximum(a[:, 1], np.maximum(a[:, 0] + .1, a[:, 2] + .1)); a = np.clip(a, 0, 1)
    x = a[:, None] * np.linspace(0, 1, 200)[None, :, None]; o = lab(m(x.reshape(-1, 3))).reshape(300, 200, 3); i = lab(x); d = np.linalg.norm(np.diff(o, axis=1), axis=2)
    return o, d, d / np.maximum(np.linalg.norm(np.diff(i, axis=1), axis=2), 1e-3)
o, d, r = rays(1, True); w = float((r * (o[:, 1:, 0] > 3)).max()); k = float((d * (o[:, :-1, 0] < 3)).max()); o, d, r = rays(4, False); h = float((r * (o[:, 1:, 0] > 8)).max())
ok(w < 2.2 and k < 6.81 and h < 10, f"smooth: greens {w:.2f} (limit 2.2), step off black {k:.2f} (6.81, Lightroom's own), all hues {h:.2f} (10)")
P = {n: np.array(c) / 255 for n, c in dict(red=(175, 55, 50), skin=(205, 155, 130), yellow=(225, 190, 55), foliage=(90, 120, 60), cyan=(60, 150, 165), sky=(110, 155, 210)).items()}
o = {n: (lab(sr(c)), lab(m(sr(c)))) for n, c in P.items()}; dh = {n: float((H(b) - H(a) + 180) % 360 - 180) for n, (a, b) in o.items()}; dc = {n: float(C(b) / C(a)) for n, (a, b) in o.items()}
print("      hue change / chroma ratio:", "; ".join(f"{n} {dh[n]:+.0f} deg x{dc[n]:.2f}" for n in P))
ok(dh["yellow"] < -3 and dh["skin"] < -3 and o["foliage"][1][0] < o["foliage"][0][0] - 1 and dc["cyan"] < .9 and dc["sky"] < .95 and abs(dh["sky"]) < 5 and dc["red"] > 1.05, "the look in the guide: strong red, golden yellow, redder skin, darker foliage, soft cyan and sky, sky hue kept")

# 4. LUTs
def tri(T, x):
    n = T.shape[0]; p = np.clip(x, 0, 1) * (n - 1); i = np.minimum(p.astype(int), n - 2); f = p - i; o = 0
    for k in range(8):
        b = [k >> 2 & 1, k >> 1 & 1, k & 1]; o = o + np.prod([f[:, j] if b[j] else 1 - f[:, j] for j in range(3)], 0)[:, None] * T[i[:, 0] + b[0], i[:, 1] + b[1], i[:, 2] + b[2]]
    return o
x = np.random.default_rng(1).random((20000, 3))
for space, n, sub in B.CUBE_SPACES:
    v = np.array([l.split() for l in rd(REL / "LUTs (cube)" / sub / B.cube_name(space, sub)).splitlines() if l[:1] in "0123456789"], float); ok(len(v) == n ** 3, f"{space} LUT has {n}^3 values")
    dec, enc = B.CURVE[space]; M = B.TO_PROPHOTO[space]; a = tri(v.reshape(n, n, n, 3).transpose(2, 1, 0, 3), x)
    b = np.clip(enc(np.clip(D(tri(L, E(np.clip(dec(x) @ M.T, 0, 1)))) @ np.linalg.inv(M).T, 0, 1)), 0, 1); d = np.abs(a - b).max(1) * 255
    ok(np.median(d) < 1.5 and np.percentile(d, 99) < 12, f"{space} LUT vs profile, random colors: median {np.median(d):.2f}, 99th percentile {np.percentile(d, 99):.1f} levels")

# 5. sources, version, guide, names, privacy
h = "".join(l for l in open(ROOT / "data" / "camera_map.csv", encoding="utf-8") if l[0] == "#"); ok(all(k in h for k in ("rawtoaces", "OwlMightyCh", "E-7022")), "data/camera_map.csv names its sources")
V = B.VERSION; ok(f"Version {V}." in t and f"- v{V}\n" in rd(ROOT / "README.md") and rd(REL / "README.txt").startswith(f"Gold 200 Scan for Lightroom {V}\n") and re.search(r"^## (\S+)", rd(ROOT / "CHANGELOG.md"), re.M).group(1) == V, f"profile, README, release README and CHANGELOG say {V}")
from pypdf import PdfReader
gt = " ".join(" ".join(p.extract_text() for p in PdfReader(str(REL / GUIDE)).pages).split())
need = [f"Version {V}", B.NAME, "Gold200_Scan.cube", "_DisplayP3", "_ProPhoto", "1.6, 1.7 and 2.4"]; ok(all(n in gt for n in need), f"guide names everything shipped and the main facts {[n for n in need if n not in gt]}")
for n, x in (("profile", t), ("guide", gt), ("release README", rd(REL / "README.txt")), ("LICENSING", rd(REL / "LICENSING.md"))): ok("Paulo Cunha Martins - Alchemy Color" in x.replace("–", "-") and "OwlMightyCh" in x and "BY-SA 4.0" in x, f"{n}: credits both measurement sources and names CC BY-SA 4.0")
f = []
for p in ROOT.rglob("*"):
    if not p.is_file() or "__pycache__" in p.parts: continue
    if p.suffix.lower() in (".pdf", ".jpg", ".jpeg", ".png", ".tif", ".tiff", ".dng", ".dcp", ".json", ".npy", ".npz", ".zip") and p.name != GUIDE: f.append(f"binary {p.name}")
    if p.suffix in (".py", ".md", ".txt", ".csv", ".cube", ".xmp"):
        x = TABLE_RE.sub("", p.read_text(encoding="utf-8", errors="replace")); f += [f"e-mail address in {p.name}"] * bool(re.search(r"[\w.+-]+@[\w-]+\.[A-Za-z]{2,}", x)) + [f"local path in {p.name}"] * ("/home/" + "claude" in x)
ok(not f, f"privacy / data scan: {f or 'clean'}")
for a in ([str(REPO / "tools" / "name_sweep.py"), str(ROOT), str(REPO / "README.md"), str(REPO / "LICENSING.md"), "--git-log", "0"], [str(REPO / "tools" / "readme_downloads.py"), "gold200_scan"]):
    r = subprocess.run([sys.executable, *a], capture_output=True, text=True); ok(r.returncode == 0, " ".join(r.stdout.split()) or r.stderr[-300:])
print("ALL CHECKS OK" if not bad else f"{bad} CHECK(S) FAILED"); sys.exit(1 if bad else 0)
