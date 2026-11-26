#!/usr/bin/env python3
"""compare_release.py OLD_DIR NEW_DIR - wording-only release check (written for 1.29 -> 1.29.1, 2026-11-23).
Passes only if every profile table, UUID and setting is unchanged; the only allowed differences are the
profiles' crs:Copyright and "Inspired by" description prefix, cube comment lines, and the guide's new
subtitle / trademark / license text. Presets and recipes must be unchanged (copyright left empty, as in T-MAX)."""
import sys, re, filecmp
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import numpy as np, hald_cube as h
from notice import INSPIRED, COPYRIGHT, TM_NOTICE, LICENSE_LINE
old, new = map(Path, sys.argv[1:3]); bad = 0
def ok(cond, msg):
    global bad; bad += not cond; print(("PASS " if cond else "FAIL ") + msg)
for sub in ("Profiles", "Presets", "Recipes"):
    names = sorted(p.name for p in (old / sub).glob("*.xmp"))
    ok(names == sorted(p.name for p in (new / sub).glob("*.xmp")), f"{sub}: same {len(names)} file names")
    for n in names:
        a = (old / sub / n).read_text(encoding="utf-8"); b = (new / sub / n).read_text(encoding="utf-8")
        if sub != "Presets":
            ok(np.array_equal(h.read_xmp_table(old / sub / n), h.read_xmp_table(new / sub / n)), f"{sub}/{n}: decoded table identical")
        uu = lambda t: re.findall(r'crs:UUID="([^"]+)"', t)
        ok(uu(a) == uu(b), f"{sub}/{n}: UUIDs identical")
        norm = lambda t: re.sub(r'crs:Table_([0-9A-F]+)="[^"]*"', r"T\1", t)
        b2 = b.replace(f'crs:Copyright="{COPYRIGHT}"', 'crs:Copyright=""').replace(f">{INSPIRED}. ", ">")
        b2 = re.sub(r'x:xmptk="hald_cube.py [0-9.]+"', 'x:xmptk="V"', b2); a = re.sub(r'x:xmptk="hald_cube.py [0-9.]+"', 'x:xmptk="V"', a)
        ok(norm(a) == norm(b2), f"{sub}/{n}: identical apart from copyright / Inspired-by")
        if sub == "Profiles": ok(f'crs:Copyright="{COPYRIGHT}"' in b, f"{sub}/{n}: carries the copyright line")
        else: ok(norm(a) == norm(b), f"{sub}/{n}: unchanged")
for p in sorted((old / "LUTs (cube)").glob("*.cube")):
    a = [l for l in p.read_text().splitlines() if not l.startswith("#")]   # comment lines (generator version, notices) may differ
    q = new / "LUTs (cube)" / p.name; b = [l for l in q.read_text().splitlines() if not l.startswith("#")]
    ok(a == b, f"LUTs/{p.name}: every data line identical"); ok(TM_NOTICE in q.read_text(), f"LUTs/{p.name}: trademark notice in header")
from pypdf import PdfReader
G = "Kodachrome_for_Lightroom_Guide.pdf"; txt = lambda p: " ".join(" ".join(pg.extract_text() for pg in PdfReader(p).pages).split())
ta, tb = txt(old / G), txt(new / G)
tb2 = (tb.replace(f"{INSPIRED} | Release 1.29.1 |", "Release 1.29 |").replace(" " + " ".join(TM_NOTICE.split()), "")
         .replace(" " + " ".join(LICENSE_LINE.split()), ""))
ok(ta == tb2, "guide: text identical apart from subtitle, trademark notice and license line")
ok(len(PdfReader(old / G).pages) == len(PdfReader(new / G).pages), "guide: same page count")
for lf in ("LICENSE", "LICENSE-CONTENT", "LICENSING.md"): ok((new / lf).is_file(), f"{lf} ships with the release")
print("ALL CHECKS OK" if not bad else f"{bad} CHECK(S) FAILED"); sys.exit(1 if bad else 0)
