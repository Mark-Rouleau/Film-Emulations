#!/usr/bin/env python3
"""readme_downloads.py 1.4 (2026-12-28) - the top-level README's download links point at each film's current release.

  python tools/readme_downloads.py [FILM ...]     (FILM: tmax100, kodachrome, gold200, tc, ektachrome, kodalith; default all six)
  python tools/readme_downloads.py --selftest

Mark (2026-12-16): one-click downloads from the README's film table ("option 1"), in place of an all-films bundle. Each
row's "Current release" cell links the install zip of that release:
  https://github.com/Mark-Rouleau/Film-Emulations/releases/download/<film>-v<version>/<Zip>_for_Lightroom_<version>.zip
(the tag and zip names of the releases decision; GitHub's /releases/latest would cover only the newest release in the
whole repository, not each film's). A link that names an older release would still download, so nothing else would
catch it going stale. For each film this checks, offline: the row's version is the film's own version (the constant
below), and the row holds exactly one download link, to that version's tag and zip. It cannot check that the release
exists - Mark creates releases after the commit, and the link is right as soon as he does. Each film's check runs it
for its own row.
1.1 (2026-12-21): Ektachrome added (ektachrome/build.py VERSION, tag ektachrome-v<version>, Ektachrome_for_Lightroom_<version>.zip);
nothing else changed. 1.0 kept as tools/old/readme_downloads_1_0.py.
1.2 (2026-12-25): Kodalith added (kodalith/build.py VERSION, tag kodalith-v<version>); nothing else changed. 1.1 kept as
tools/old/readme_downloads_1_1.py.
1.3 (2026-12-27): Gold 200 Scan added (gold200_scan/build.py VERSION, tag gold200-scan-v<version>); nothing else changed. 1.2 kept as
tools/old/readme_downloads_1_2.py.
1.4 (2026-12-28): Gold 200 Scan removed, it ships with Gold 200 from 2.0; nothing else changed. 1.3 kept as tools/old/readme_downloads_1_3.py.
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
BASE = "https://github.com/Mark-Rouleau/Film-Emulations/releases/download/"
# film folder: (file holding its version, the constant's name, tag prefix, zip name prefix)
FILMS = {
    "tmax100":    ("tmax100/build.py",             "VERSION", "tmax100",    "TMax100_for_Lightroom"),
    "kodachrome": ("kodachrome/src/make_presets.py", "RELEASE", "kodachrome", "Kodachrome_for_Lightroom"),
    "gold200":    ("gold200/build.py",             "VERSION", "gold200",    "Gold200_for_Lightroom"),
    "tc":         ("tc/build.py",                  "VERSION", "tc",         "TC_for_Lightroom"),
    "ektachrome": ("ektachrome/build.py",          "VERSION", "ektachrome", "Ektachrome_for_Lightroom"),
    "kodalith":   ("kodalith/build.py",            "VERSION", "kodalith",   "Kodalith_for_Lightroom"),
}
LINK = re.compile(re.escape(BASE) + r"[^)\s]*")

def film_version(film, repo=REPO):
    path, const = FILMS[film][:2]
    m = re.search(rf'^{const}\s*=\s*"([^"]+)"', open(os.path.join(repo, path), encoding="utf-8").read(), re.M)
    return m.group(1) if m else None

def check(film, readme_text, version):
    """Problems with this film's README row (empty list = fine)."""
    tag, zipname = FILMS[film][2:]
    rows = [l for l in readme_text.splitlines() if l.startswith("|") and f"[`{film}/`]({film}/)" in l]
    if len(rows) != 1: return [f"{film}: {len(rows)} README table rows (expected 1)"]
    m = re.search(rf"\[`{film}/`\]\({film}/\) \| ([^ |]+) \(", rows[0])
    probs = []
    if not m: probs.append(f"{film}: no version in the Current release cell")
    elif m.group(1) != version: probs.append(f"{film}: README row says {m.group(1)}, the film is {version}")
    want = f"{BASE}{tag}-v{version}/{zipname}_{version}.zip"
    links = LINK.findall(rows[0])
    if links != [want]: probs.append(f"{film}: download link(s) {links or 'missing'}, expected [{want}]")
    return probs

def run(films, readme_text=None, repo=REPO):
    text = readme_text if readme_text is not None else open(os.path.join(repo, "README.md"), encoding="utf-8").read()
    probs = []
    for f in films:
        v = film_version(f, repo)
        probs += [f"{f}: version constant not found"] if v is None else check(f, text, v)
    return probs

def selftest():
    text = open(os.path.join(REPO, "README.md"), encoding="utf-8").read()
    assert not run(FILMS, text), run(FILMS, text)
    n = 0
    for f in FILMS:
        v = film_version(f); tag, zipname = FILMS[f][2:]
        good = f"{BASE}{tag}-v{v}/{zipname}_{v}.zip"
        old = f"{BASE}{tag}-v0.9/{zipname}_0.9.zip"
        mutants = [
            text.replace(good, old),                                          # stale link (release made, row not updated)
            text.replace(good, f"{BASE}{tag}-v{v}/{zipname}_{v}x.zip"),       # wrong zip name
            text.replace(good, good.replace(f"{tag}-v", f"{tag}-")),          # tag without "v"
            text.replace(f"[`{f}/`]({f}/) | {v} (", f"[`{f}/`]({f}/) | 0.9 ("),  # row version not the film's
            text.replace(f"]({good})", f"]({good}) [again]({good})"),          # two links
            text.replace(f"({good})", "(#)"),                                  # link removed
        ]
        for i, t in enumerate(mutants):
            assert t != text, f"{f} mutant {i} did not change the README"
            assert run([f], t), f"{f} mutant {i} passed"
            n += 1
        # another film's mutation must not fail this film
        other = next(o for o in FILMS if o != f)
        ov = film_version(other); otag, ozip = FILMS[other][2:]
        assert not run([f], text.replace(f"{BASE}{otag}-v{ov}/{ozip}_{ov}.zip", old)), f"{f} failed on {other}'s row"
    print(f"readme_downloads selftest: {n} of {n} mutants fail, real README passes")

if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]: selftest(); sys.exit(0)
    films = sys.argv[1:] or list(FILMS)
    bad = [f for f in films if f not in FILMS]
    if bad: sys.exit(f"unknown film(s): {bad}; known: {list(FILMS)}")
    probs = run(films)
    for p in probs: print("FAIL  " + p)
    print(f"README download links ({', '.join(films)}): " + ("OK" if not probs else f"{len(probs)} problem(s)"))
    sys.exit(1 if probs else 0)
