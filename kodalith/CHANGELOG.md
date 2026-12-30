# Kodalith for Lightroom - changelog

## Repository only (2026-12-30, no release)
- README.md and release/README.txt: one set of install steps for every film, the File menu's import in Lightroom Classic and in Lightroom. The
  published zip is unchanged; the new README.txt goes out with the next release, and the guide's install text follows then.
- README.md shows a before / after picture (../samples/). No shipped file changed.
- check.py (the earlier one kept as old/check_1_0.py): the guide no longer fails the check when another machine packs it into different bytes. If the
  bytes differ, the new shared tools/same_guide.py 1.0 must find the same pages, text and pixels. Profile tables are
  compared unpacked, because their compressed bytes depend on the machine too. Everything else is compared as before.
- The packages the scripts need are listed in the new top-level requirements.txt, and GitHub runs every film's checks on each push. No profile,
  preset, recipe, LUT or guide changed.

## 1.0 (2026-12-25)
First release.
- Profiles **Kodalith D-11 Scan** and **Kodalith D-11 Print**: tone from Kodak's D-11 curve for Kodalith Ortho Type 3 (TI1105), color response
  from a sister Kodak orthochromatic film (EL Camera Film, TI2104). Their tables are identical to the private test profiles 0.1 and 0.2
  that were tried in Lightroom; only names, descriptions and internal IDs are new.
- Presets **Kodalith Film Sharpness 35mm**, **Kodalith Film Sharpness 4x5 No-AA** and **Kodalith Reset**, from MTF measurements of Kodalith (RIT,
  1977). Same settings as in test 0.2.
- Recipes **Kodalith D-11 Scan 35mm** and **Kodalith D-11 Print 35mm**.
- .cube LUTs in sRGB, Display P3 and ProPhoto RGB; guide 1.0.
- Left out, with reasons in the README: grain (no data), a softer development (no curve), fill flash (not tried on a film this steep).

## Tests before 1.0 (2026-12-25, not released)
- 0.2: sharpness presets; profiles unchanged.
- 0.1: first private test of the two profiles.
