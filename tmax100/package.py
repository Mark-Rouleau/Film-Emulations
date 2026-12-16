#!/usr/bin/env python3
"""Build the release zips and verify their contents.
(2026-12-16: the install zip also holds README.txt - from release_README.txt, its first line names the release - and
CHANGELOG.md, as the other films' zips do; package.py 1.3 kept as old/package_1_3.py.)

  dist/TMax100_for_Lightroom_<ver>.zip  - ("_v<ver>" until 0.18.0) everything, one zip (0.12.0, Mark): profiles/ (15),
        presets/ (grain per format + acutance), cubes/ (.cube LUTs; Lightroom ignores them, Mark 0.13.1)
        recipes/ (1.3: 12 one-click recipes, recipes.py) and the guide PDF. Install with Lightroom Classic's
        File > Import Develop Profiles and Presets (imports XMP profiles and presets from a zip).
  dist/TMax100_BW_profiles_v<ver>_source.zip - source, data, tests, baselines, docs; contains NO .xmp,
        so importing it by mistake adds nothing to Lightroom
"""
import glob, os, shutil, subprocess, sys, zipfile
from build import VERSION, FILTERS, DEVS, FILMS

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
NAME = "TMax100_BW_profiles"
GUIDE = "guide/TMax100_for_Lightroom_Guide.pdf"
os.makedirs("dist", exist_ok=True)
for old in glob.glob("dist/*.zip"):
    os.remove(old)

# Built with the standard `zip` tool with files inside folders: the layout Lightroom accepted since 0.5.0.
# A Python-zipfile archive with top-level files was rejected in 0.5.1 ("no items to be imported").
stage = os.path.join("dist", "stage"); shutil.rmtree(stage, ignore_errors=True); os.makedirs(stage)
shutil.copytree("profiles", os.path.join(stage, "profiles"))
shutil.copytree("presets", os.path.join(stage, "presets"))
shutil.copytree("recipes", os.path.join(stage, "recipes"))   # 1.3
shutil.copy(GUIDE, stage)
shutil.copy("release_README.txt", os.path.join(stage, "README.txt"))   # 1.3 + 2026-12-16: notes and changelog in the zip, as the other films
shutil.copy("CHANGELOG.md", stage)
for lf in ("LICENSING.md", "LICENSE", "LICENSE-CONTENT"):      # 0.17.0
    shutil.copy(lf, stage)
# .cube LUTs for other software. 0.13.0 shipped them in a separate zip; Mark confirmed Lightroom's
# importer ignores .cube files, so since 0.13.1 they are in the main zip.
open(os.path.join("cubes", "README.txt"), "w").write(
    f"TMax100 .cube LUTs, release {VERSION}\n\nEach Lightroom profile as a 3D LUT, same model, in three color spaces "
    "(0.18.0).\nA .cube file has no color-space tag: pick the version that matches your document.\n"
    "  cubes/              sRGB / Rec.709 (sRGB curve), 33 points - sRGB documents and Rec.709 video\n"
    "  cubes/Display P3/   Display P3 (sRGB curve), 33 points - Display P3 documents\n"
    "  cubes/ProPhoto/     ProPhoto RGB (gamma 1.8), 65 points - ProPhoto RGB documents\n"
    "Results depend on the app: the LUTs are built on Lightroom's Adobe Standard rendering, and other apps'\n"
    "raw rendering can differ. Apply to a neutral rendering of a raw file with your own exposure; the LUT does\n"
    "the black-and-white conversion, filter and film tone. Grain and film sharpness are not included.\n"   # 1.2: was "acutance"
    "See TMax100_for_Lightroom_Guide.pdf, 'Using the LUTs in other software'.\n")
shutil.copytree("cubes", os.path.join(stage, "cubes"))
install = f"dist/TMax100_for_Lightroom_{VERSION}.zip"   # 1.0: no "v", as the other films' zips (Mark)
subprocess.run(["zip", "-q", "-r", os.path.abspath(install), "profiles", "presets", "recipes", "cubes", os.path.basename(GUIDE), "README.txt", "CHANGELOG.md", "LICENSING.md", "LICENSE", "LICENSE-CONTENT"],
               check=True, cwd=stage)
shutil.rmtree(stage)

source_items = ["README.md", "release_README.txt", "test_repo.py", "fit_film_sharpness.py", "CHANGELOG.md", "build.py", "tone.py", "adobe_table.py", "test_profiles.py",
                "package.py", "build_report.json"]
source_items += sorted(glob.glob("data/*")) + sorted(glob.glob("regress_*/profiles/*.xmp.baseline"))
# previews/ dropped from the source in 0.17.0: it holds third-party comparison renders and a third-party test chart's chart (third-party).
source_items += ["LICENSING.md", "LICENSE", "LICENSE-CONTENT"]
source_items += ["recipes.py", "grain.py", "test_grain.py", "grain_report.json", "acutance.py", "extras.py", "cube.py", "test_cubes.py"] + sorted(glob.glob("old/*.py")) + sorted(f for f in glob.glob("grain/*") if os.path.isfile(f))
source_items += ["guide/make_guide.py", "guide/TMax100_for_Lightroom_Guide.pdf"] + sorted(glob.glob("guide/fig/*.png"))
source = f"dist/{NAME}_v{VERSION}_source.zip"
with zipfile.ZipFile(source, "w", zipfile.ZIP_DEFLATED) as z:
    for p in source_items:
        z.write(p, p)

# verification
from grain import GRAIN_GROUPS, GRAIN_TIERS, GRAIN_FORMATS
fail = []
n_prof = len(FILTERS) * len(DEVS) * len(FILMS)
import extras
n_pre = len(GRAIN_GROUPS) * len(GRAIN_FORMATS) + 1 + len(extras.PRESETS) + 1   # + acutance + edge burn, reset + fill flash (1.0)
with zipfile.ZipFile(install) as z:
    names = [n for n in z.namelist() if not n.endswith("/")]
prof = [n for n in names if n.startswith("profiles/") and n.endswith(".xmp")]
pre = [n for n in names if n.startswith("presets/") and n.endswith(".xmp")]
cub = [n for n in names if n.startswith("cubes/") and n.endswith(".cube")]
import recipes as R                                                                  # 1.3
rec = [n for n in names if n.startswith("recipes/") and n.endswith(".xmp")]
if len(rec) != len(R.recipes(VERSION)): fail.append(f"install zip must hold {len(R.recipes(VERSION))} recipes/*.xmp, found {len(rec)}")
other = [n for n in names if n not in prof and n not in pre and n not in cub and n not in rec]
if len(prof) != n_prof: fail.append(f"install zip must hold {n_prof} profiles/*.xmp, found {len(prof)}")
if len(pre) != n_pre: fail.append(f"install zip must hold {n_pre} presets/*.xmp, found {len(pre)}")
if len(cub) != 3 * n_prof: fail.append(f"install zip must hold {3 * n_prof} .cube files (3 color spaces), found {len(cub)}")   # 0.18.0
for sub, sfx in (("cubes/Display P3/", "_DisplayP3.cube"), ("cubes/ProPhoto/", "_ProPhoto.cube")):
    k = [n for n in cub if n.startswith(sub) and n.endswith(sfx)]
    if len(k) != n_prof: fail.append(f"install zip must hold {n_prof} {sub}*{sfx}, found {len(k)}")
LIC = ["LICENSING.md", "LICENSE", "LICENSE-CONTENT"]
if sorted(other) != sorted([os.path.basename(GUIDE), "README.txt", "CHANGELOG.md", "cubes/README.txt"] + LIC):
    fail.append(f"install zip extra files must be only the guide, README.txt, CHANGELOG.md, cubes/README.txt and license files, found {other}")
with zipfile.ZipFile(install) as z:                                                  # 2026-12-16: the notes name this release
    if not z.read("README.txt").decode("utf-8").startswith(f"TMax 100 for Lightroom - Release {VERSION}."):
        fail.append(f"README.txt's first line must name release {VERSION}")
    _rel = [h for h in z.read("CHANGELOG.md").decode("utf-8").split("\n## ")[1:] if not h.startswith("Repository only")]
    if not _rel or not _rel[0].startswith(f"{VERSION} "):
        fail.append(f"CHANGELOG.md's first release entry must be {VERSION}")
with zipfile.ZipFile(source) as z:
    bad = [n for n in z.namelist() if n.lower().endswith(".xmp")]
    if bad:
        fail.append(f"source zip contains importable .xmp files: {bad[:3]}")
    third = [n for n in z.namelist() if n.startswith("previews/")]   # third-party comparison renders and test chart
    if third:
        fail.append(f"source zip contains third-party comparison images: {third[:3]}")
    if not all(l in z.namelist() for l in LIC):
        fail.append("source zip is missing license files")
for f in fail:
    print("FAIL ", f)
print(f"{install}: {len(prof)} profiles + {len(pre)} presets + {len(rec)} recipes + {len(cub)} cubes + guide\n{source}: {len(source_items)} files"
      + ("" if fail else ", no .xmp"))
sys.exit(1 if fail else 0)
