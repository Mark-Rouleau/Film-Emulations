#!/usr/bin/env python3
"""make_bundle.py 1.0 (2026-12-16) - one zip with every film's current install zip, for an "All films" GitHub release.

  python tools/make_bundle.py DIR [OUT_DIR]     (DIR holds the four release assets, downloaded from GitHub)

Mark (2026-12-16): a release that contains everything, beside the per-film releases. The bundle nests each film's
published install zip UNCHANGED (byte-identical to its own release asset, so each keeps its README, upgrade notes,
CHANGELOG and license files) plus a README.txt listing each film's version and SHA-256. Named by date, as the films
have no shared version: Film_Emulations_for_Lightroom_<YYYY.MM.DD>.zip, tag all-v<YYYY.MM.DD>.

Checks before writing: DIR holds exactly the zip of each film's current version (the version constants that
tools/readme_downloads.py reads, so the bundle matches the README's download links), and each zip opens and tests
clean. The bundle is written deterministically (fixed timestamps, stored - the inner zips are already compressed), so
the same inputs give the same bytes.
"""
import datetime, hashlib, os, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import readme_downloads as RD

TITLES = {"tmax100": "Inspired by Kodak T-MAX 100 (B&W)", "kodachrome": "Inspired by Kodak Kodachrome (color slide)",
          "gold200": "Inspired by Kodak Gold 200 (color negative)",
          "tc": "TC: modeled on the three-strip Technicolor dye-transfer process (No. IV)"}
ORDER = ["tmax100", "kodachrome", "gold200", "tc"]

def build(src, out_dir, today=None):
    today = today or datetime.date.today()
    stamp = today.strftime("%Y.%m.%d")
    have = sorted(f for f in os.listdir(src) if f.endswith(".zip"))
    want = {f: f"{RD.FILMS[f][3]}_{RD.film_version(f)}.zip" for f in ORDER}
    if sorted(want.values()) != have:
        sys.exit(f"DIR must hold exactly {sorted(want.values())}; found {have}")
    rows = []
    for f in ORDER:
        p = os.path.join(src, want[f])
        with zipfile.ZipFile(p) as z:
            bad = z.testzip()
            if bad: sys.exit(f"{want[f]}: damaged entry {bad}")
        rows.append((f, RD.film_version(f), want[f], os.path.getsize(p), hashlib.sha256(open(p, "rb").read()).hexdigest()))
    name = f"Film_Emulations_for_Lightroom_{stamp}"
    lines = [f"Film Emulations for Lightroom - all films, {today.strftime('%B')} {today.day}, {today.year}",
             "Every film's current release in one download. Each film's zip inside is its own release, unchanged.", "",
             "CONTENTS"]
    for f, v, z, size, sha in rows:
        lines += [f" {z}", f"     {TITLES[f]}, release {v} ({size:,} bytes)", f"     SHA-256 {sha}"]
    lines += ["", "INSTALLING",
              " Unzip the film you want, then follow the install steps in its README.txt (T-MAX 100: README.md in the",
              " repository's tmax100 folder). Install only the films you need; each is independent.", "",
              "UPDATES",
              " Each film is released on its own; this bundle is a snapshot of the releases on its date. Newer releases",
              " and their upgrade notes: https://github.com/Mark-Rouleau/Film-Emulations/releases", "",
              "LICENSE",
              " Copyright 2026 Mark Rouleau. Profiles, presets, recipes, LUTs and guides: CC BY-NC 4.0 - free to use,",
              " share and adapt with credit, not to sell. Editing your own photos with them, including photos you sell,",
              " is fine. Each film's zip carries LICENSE, LICENSE-CONTENT and LICENSING.md.", "",
              "TRADEMARKS",
              " Kodak, T-MAX, Kodachrome, Gold, Endura, Ektacolor, Edge and VISION3 are trademarks of their respective",
              " owners. This independent project is not affiliated with, sponsored or endorsed by Eastman Kodak Company",
              " or Kodak Alaris. Technicolor is a trademark of its owner; the TC profiles are not affiliated with,",
              " sponsored or endorsed by the owner of the Technicolor brand, or by the George Eastman Museum. Adobe,",
              " Lightroom and Camera Raw are trademarks of Adobe; the profiles are independent and not made or endorsed",
              " by Adobe.", ""]
    readme = "\r\n".join(lines).encode("utf-8")   # CRLF: opens cleanly in Windows Notepad too
    out = os.path.join(out_dir, name + ".zip")
    ts = (today.year, today.month, today.day, 0, 0, 0)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_STORED) as zo:
        entries = [("README.txt", readme)] + [(z, open(os.path.join(src, z), "rb").read()) for _, _, z, _, _ in rows]
        for arc, data in entries:
            zi = zipfile.ZipInfo(f"{name}/{arc}", ts); zi.external_attr = 0o644 << 16
            zo.writestr(zi, data, zipfile.ZIP_STORED)
    # verify: every inner zip byte-identical to its input
    with zipfile.ZipFile(out) as zc:
        for _, _, z, _, sha in rows:
            assert hashlib.sha256(zc.read(f"{name}/{z}")).hexdigest() == sha, z
    return out, rows

if __name__ == "__main__":
    if len(sys.argv) not in (2, 3): sys.exit(__doc__)
    out, rows = build(sys.argv[1], sys.argv[2] if len(sys.argv) == 3 else ".")
    for f, v, z, size, sha in rows: print(f"  {z}  {size:,}  {sha[:16]}...")
    print(f"{out}  {os.path.getsize(out):,} bytes  sha256 {hashlib.sha256(open(out, 'rb').read()).hexdigest()}")
