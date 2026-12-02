#!/usr/bin/env python3
"""make_kodak_tables.py [--check] - writes the Kodachrome 25 / 64 tables from Kodak's data (src/kodak_model.py):
  tables/1974-2010_KC_Slide_K25_P3.npy, tables/1974-2010_KC_Slide_K64_P3.npy   profile tables (Display P3, 33 points)
  tables/1974-2010_KC_Slide_K25.npy,    tables/1974-2010_KC_Slide_K64.npy      sRGB tables (sRGB / Rec.709 LUTs)
Their entries in tables/profiles.json are edited by hand. With --check nothing is written: the tables are recomputed and
compared with the committed ones (max difference must be under 1e-6), as check.py does.
Needs numpy and the repository's gold200/model.py (the model imports it).

Revision history
  1.0  2026-12-02  first version (Kodachrome 2.0 work).
"""
import sys, os
import numpy as np
SRC = os.path.dirname(os.path.abspath(__file__)); TABLES = os.path.join(os.path.dirname(SRC), "tables")
sys.path.insert(0, SRC)
import kodak_model as KM

TOL = 1e-6


def main(check=False):
    worst = 0.0
    for film in ("25", "64"):
        for space, suffix in (("Display P3", "_P3"), ("sRGB", "")):
            T, moved = KM.table(film, space)
            p = os.path.join(TABLES, f"1974-2010_KC_Slide_K{film}{suffix}.npy")
            if check:
                d = float(np.abs(np.load(p) - T).max()); worst = max(worst, d)
                print(f"K{film} {space:10s}: max difference from committed table {d:.2e}")
            else:
                np.save(p, T); print(f"K{film} {space:10s}: written {os.path.basename(p)}; nodes moved to the gamut edge {moved}")
    if check:
        print("kodak tables reproduce:", "OK" if worst < TOL else "FAILED"); return worst < TOL
    return True


if __name__ == "__main__":
    sys.exit(0 if main("--check" in sys.argv) else 1)
