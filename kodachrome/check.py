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
  1d. (2.0 work) The 1955-1961 KC Slide tables (named 1955-1973 until 2.2) reproduce from the 1956-2010 tables:
     src/make_middle_tables.py --check.
  1f. (2.2) The 1962-1973 KC Slide tables (Kodachrome II / X) reproduce from the 1955-1961 tables: src/make_k2_tables.py --check.
  1e. (2.1.1) Every table in tables/ reaches black (black node <= 0.001) and white (white node >= 0.99 in every channel;
     the 1956-2010-based tables end at 0.990, the early ones at 1.0). 2.0 and 2.1 shipped K25 with white at 0.9527.
  2. Guide: same text as release/ (PDF bytes carry a timestamp, so the extracted text is compared; needs pypdf).
  3. Name check: no truncated or retired profile names ("KC Slid", "KC Shee", "KC Slide v.1" ...) in descriptions, README, guide.
  4. Privacy / data scan over the whole repository: no e-mail addresses, no Kodak K3 target file, no untraced third-party
     data files, no images. Exit code 1 on any failure."""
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
k2 = subprocess.run([sys.executable, str(ROOT / "src" / "make_k2_tables.py"), "--check"], capture_output=True, text=True)   # 2.2
print(k2.stdout.strip().splitlines()[-1] if k2.stdout.strip() else k2.stderr[-300:]); bad += k2.returncode != 0
import numpy as np   # 1e (2.1.1): every table reaches black and white (2.0 / 2.1 shipped K25 with white at 0.9527)
ends = {t.name: (float(np.load(t)[0, 0, 0].max()), float(np.load(t)[-1, -1, -1].min())) for t in sorted((ROOT / "tables").glob("*.npy"))}
short = {n: e for n, e in ends.items() if e[0] > 1e-3 or e[1] < 0.99}
print(f"tables reach black and white ({len(ends)}):", "OK" if not short else f"FAILED {short}"); bad += bool(short)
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
print("ALL CHECKS OK" if not bad else f"{bad} CHECK(S) FAILED"); sys.exit(1 if bad else 0)
