#!/usr/bin/env python3
"""test_repo.py 1.4 (2026-12-30; 1.1: check 3; 1.2: check 4; 1.3: check 5; 1.4: check 1 compares the guide by content) - repository checks for T-MAX 100 that Gold 200 and TC already have.

  1. The guide rebuilds byte for byte: guide/make_guide.py (reportlab invariant mode since 1.16.1) run twice gives the
     same PDF, identical to the committed guide/TMax100_for_Lightroom_Guide.pdf, and the same three figures as
     guide/fig/*.png. The committed files are restored afterwards, so a failing run leaves the tree as it was.
     (1.4) Another machine can pack the same guide into different bytes and place chart lettering a few pixels apart. If the
     bytes differ, ../tools/same_guide.py must find the same pages, text and pictures. 1.3 kept in old/.
  2. Privacy / data scan: no e-mail addresses in text files; binary files only those listed in BINARIES (the guide,
     its own figures, and Mark's own Lightroom measurement exports and generated test targets under grain/); no
     previews/ folder (third-party comparison renders were dropped in 0.17.0).
  3. (1.1) The film sharpness fit reproduces the shipped presets: fit_film_sharpness.py --check.
  4. (1.2) Name sweep: no third-party product names in tmax100/ (text files and the guide's text) - ../tools/name_sweep.py.
  5. (1.3) The top-level README's T-MAX row links the install zip of this release
     (tmax100-v<VERSION>/TMax100_for_Lightroom_<VERSION>.zip) and no other - ../tools/readme_downloads.py.
Non-zero exit on any failure.
"""
import os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
fail = []
def ok(cond, msg):
    print(("PASS  " if cond else "FAIL  ") + msg)
    if not cond: fail.append(msg)

sys.path.append(os.path.join(HERE, "..", "tools"))
try: import same_guide as SG          # not in the source zip: bytes only there
except ImportError: SG = None

# 1. guide
GUIDE = "guide/TMax100_for_Lightroom_Guide.pdf"
FIGS = [f"guide/fig/{n}.png" for n in ("spectral", "tone", "grain")]
keep = {p: open(p, "rb").read() for p in [GUIDE] + FIGS}
try:
    runs = []
    for _ in range(2):
        subprocess.run([sys.executable, "guide/make_guide.py"], check=True, capture_output=True)
        runs.append({p: open(p, "rb").read() for p in keep})
    ok(runs[0] == runs[1], "guide: two builds are byte-identical (reproducible)")
    for p in keep:
        same, how = runs[1][p] == keep[p], "identical to a fresh build"
        if not same and SG:
            new = os.path.join(tempfile.mkdtemp(), "x.png"); open(new, "wb").write(runs[1][p]); old = new[:-5] + "y.png"; open(old, "wb").write(keep[p])
            why = SG.pdf_diff(keep[p], runs[1][p]) if p == GUIDE else SG.image_diff(old, new)
            same, how = not why, f"differs from a fresh build: {why}" if why else "the same as a fresh build (bytes differ)"
        ok(same, f"{p}: {how}")
finally:
    for p, b in keep.items():
        open(p, "wb").write(b)

# 2. privacy / data scan
BINARIES = {GUIDE, *FIGS, "grain/acutance_measured.npy", "grain/acutance_target.tif", "grain/calib_exports.npy",
            "grain/diag_ramp.npy", "grain/grain_test_target.tif", "grain/mp_measured.npy", "grain/target_mp12.tif",
            "grain/validate_d76normal.npy", "grain/validate_v071_d76normal.npy"}
EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.(?:com|net|org|edu|gov|io)\b")
TABLE = re.compile(r'crs:Table_[0-9A-F]+="[^"]*"')
tracked = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "."], capture_output=True, text=True).stdout.split("\0")
files = [f for f in tracked if f] or [os.path.relpath(os.path.join(d, n)) for d, _, ns in os.walk(".") for n in ns
                                       if "dist" not in d and "__pycache__" not in d and ".git" not in d]
found = []
for f in files:
    if f.lower().endswith((".pdf", ".png", ".jpg", ".jpeg", ".tif", ".tiff", ".dng", ".webp", ".npy", ".raw")) and f not in BINARIES:
        found.append(f"binary {f}")
    if f.endswith((".py", ".md", ".txt", ".csv", ".json", ".cube", ".xmp", ".baseline", ".sample")):
        found += [f"e-mail address in {f}" for _ in EMAIL.findall(TABLE.sub("", open(f, encoding="utf-8", errors="replace").read()))]
    if f.startswith("previews/"): found.append(f"third-party comparison folder: {f}")
ok(not found, f"privacy / data scan ({len(files)} files): {found or 'clean'}")
# 3. film sharpness fit (1.1)
fs = subprocess.run([sys.executable, "fit_film_sharpness.py", "--check"], capture_output=True, text=True)
ok(fs.returncode == 0, (fs.stdout.strip().splitlines() or [fs.stderr[-200:]])[-1])
# 4. name sweep (1.2)
ns = os.path.join(HERE, "..", "tools", "name_sweep.py")
if os.path.isfile(ns):
    r = subprocess.run([sys.executable, ns, HERE, "--git-log", "0"], capture_output=True, text=True)
    ok(r.returncode == 0, (r.stdout.strip().splitlines() or [r.stderr[-200:]])[-1])
# 5. README download link (1.3)
rd = os.path.join(HERE, "..", "tools", "readme_downloads.py")
if os.path.isfile(rd):
    r = subprocess.run([sys.executable, rd, "tmax100"], capture_output=True, text=True)
    ok(r.returncode == 0, "\n      ".join(r.stdout.strip().splitlines() or [r.stderr[-200:]]))
print(f"{len(fail)} failure(s)"); sys.exit(1 if fail else 0)
