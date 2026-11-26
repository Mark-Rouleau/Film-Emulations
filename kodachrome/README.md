# Kodachrome for Lightroom

*Inspired by Kodak Kodachrome film.* Kodak and Kodachrome are trademarks of their respective owners; this independent
project is not affiliated with, sponsored or endorsed by Eastman Kodak Company or Kodak Alaris.

Camera profiles and develop presets for Adobe Lightroom Classic that render digital photos the way Kodachrome
slides look, built from measurements of real slides rather than from memory of how Kodachrome "should" look.

**Current release: 1.32 (November 26, 2026).** Everything a Lightroom user needs is in [`release/`](release/):

| Folder | What it is |
|---|---|
| `release/Profiles/` | 3 camera profiles (group "Kodachrome"): **1939-1955 KC Slide**, **1938-1951 KC Sheet**, **1956-2010 KC Slide** (Display P3: holds colors beyond sRGB as far as Kodak's film data reach) |
| `release/Presets/` | 14 presets: KC Classic Slide, KC Old Lens, KC Grain K64 / K25 (12 / 24 / 42 MP), KC Projector Fading 20 min, the print looks, and resets |
| `release/Recipes/` | 8 one-click era looks (profile + presets), e.g. KC 1940s Slide, KC 1960s-2000s Slide |
| `release/LUTs (cube)/` | the same three looks as .cube LUTs for other software: sRGB / Rec.709 (top level), `Display P3/` and `ProPhoto/` - use the one that matches the document; results vary by host app, see the guide's section on the LUTs |
| `release/Kodachrome_for_Lightroom_Guide.pdf` | 9-page guide: Part 1 how to use the profiles, presets, recipes and LUTs; Part 2 what the data show |

Install steps are in [`release/README.txt`](release/README.txt). KC Old Lens, KC Reset All and the recipes need
Lightroom Classic 16 (they use the Glow panel); the profiles and the other presets work in earlier versions.

## How it was made

The profiles are 33×33×33 look tables fitted to color statistics of Kodachrome slides: Library of Congress FSA/OWI
(1939-45) and John Margolies (1974-2008) slides, the Indiana University Charles W. Cushman collection,
about 200 Creative Commons scans, and a private collection of family slides. Tone and grain come from Kodak's
published datasheets (E-55, E-88). The guide explains the main findings: why there are two slide eras, how skies,
oranges and yellows shift with exposure, and what was tested and left out.

Design rules the files are checked against: grays stay neutral and monotonic, no hue reversals, no vignette or grain
in the profiles, colors follow the slide data, and colors beyond sRGB only where Kodak's measurements of the film reach
(1956-2010 KC Slide; Kodak's Q-60 K3 target and datasheets).

## Repository layout

```
release/   the shipped Lightroom files (what users download)
tables/    the three profile tables (float32 .npy) + names and descriptions (profiles.json) - the source of the profiles;
           1956-2010_KC_Slide_P3.npy is that profile's Display P3 table (its sRGB LUT is built from the sRGB table, its
           Display P3 and ProPhoto LUTs from the P3 table)
src/       generators: hald_cube.py (xmp / cube writer), lut_spaces.py (Display P3 / ProPhoto LUTs), make_presets.py,
           make_recipes.py, make_guide.py, notice.py
tools/     compare_release.py (wording-only release check)
data/      our traces of Kodak's published Kodachrome curves (see data/SOURCES.txt)
build.py   rebuilds every file in release/ from tables/ and src/
check.py   rebuilds and compares with release/ (tables value for value), plus license, name and privacy checks
```

## Building and checking

```
pip install numpy pypdf reportlab
python check.py          # builds into build/ and compares with release/ - must end with "ALL CHECKS OK"
```

Any change to a table, preset or recipe shows up in `check.py` as a differing file; update `release/` only on purpose,
and record the change in [CHANGELOG.md](CHANGELOG.md).

## What is not here

The measurement images (archive scans, museum print photos, family slides) are not included: they were used for color
statistics only, and most are not ours to redistribute. Kodak's Q-60 K3 target data and Adobe's DNG SDK tone table were
used during development and are not redistributed either. See [CREDITS.md](CREDITS.md).

## License

Copyright 2026 Mark Rouleau. Build code: MIT ([LICENSE](LICENSE)). Profiles, presets, recipes, LUTs, tables and the
guide: CC BY-NC 4.0 ([LICENSE-CONTENT](LICENSE-CONTENT)) - free to use, share and adapt with credit, not to sell.
Editing your own photos with them, including photos you sell, is fine. Details: [LICENSING.md](LICENSING.md).

Kodak and Kodachrome are trademarks of their respective owners. This independent project is not affiliated with, sponsored
or endorsed by Eastman Kodak Company or Kodak Alaris. Adobe, Lightroom and Camera Raw are trademarks of Adobe; the profiles are independent and not made or endorsed by Adobe.
