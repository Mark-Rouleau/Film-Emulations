# Changelog

## Repository only (2026-12-30, no release)
- README.md and release/README.txt: one set of install steps for every film, the File menu's import in Lightroom Classic and in Lightroom. The
  published zip is unchanged; the new README.txt goes out with the next release, and the guide's install text follows then.
- README.md shows a before / after picture (../samples/). No shipped file changed.
- check.py (the earlier one kept as old/check_2_3.py): the guide no longer fails the check when another machine packs it into different bytes. If the
  bytes differ, the new shared tools/same_guide.py 1.0 must find the same pages, text and pixels. Everything else is compared as before.
- The packages the scripts need are listed in the new top-level requirements.txt, and GitHub runs every film's checks on each push. No profile,
  preset, recipe, LUT or guide changed.

## Repository only (2026-12-20, no release)
- Wording (Mark, 2026-12-20: use "Technicolor" more prominently - "repository only change for now"): the top-level
  README's film table row, "How it was made" and install bullets and folder layout line now say "Technicolor (TC)";
  tc/README.md's title and opening say what the TC profiles emulate in plain words. Descriptive use only, under the
  existing trademark notice (README, LICENSING.md); product, profile and preset names unchanged. No shipped file changed;
  the release files get the same wording at the next TC release.

## 2.3 - 2026-12-19
- **TC Film Sharpness** refitted (Mark, 2026-12-19: "update technicolor with the new sharpening values"): its yardstick,
  Kodachrome 25's MTF (kodachrome/data/kodachrome_e55.json, read by tools/fit_film_sharpness.py), was about 20 % low
  until Kodachrome 2.6 corrected it. Same method, seat (4 screen widths) and Texture -30, tools/fit_film_sharpness.py 0.4
  (0.3 kept in old/; it reads data/k25_mtf_as_fitted_2.2.csv, the record of what 2.2 was fitted on): Sharpness -54 at
  ~24 MP (was -55); per file size -52 / -53 / -57 for ~12 / ~16 / ~42 MP (was -53 up to ~16 MP, -59 for ~42 MP). 12 and
  14.6 MP now differ, so the description gives both (-53 at 12 MP: worst error x1.635 vs -52 x1.468). presets.py 1.3
  (1.2 kept), recipes.py 1.1 (1.0 kept; descriptions and mask follow), make_guide.py 2.3 (2.2 kept; values in the
  sharpness section and the recipes paragraph), build.py 2.3, check.py 2.3 (values read from presets.py; all four file
  sizes must reproduce the fit). README updated. Profiles, LUTs, TC Grain 35mm and TC Fill Flash: version stamp only.

## Repository only (2026-12-19, no release)
- tools/fit_film_sharpness.py 0.3 (0.2 kept in old/): its yardstick, Kodachrome 25's MTF, is read from the new
  data/k25_mtf_as_fitted_2.2.csv - the values TC 2.2 was fitted on - because Kodachrome 2.6 corrects
  kodachrome/data/kodachrome_e55.json (its MTF was about 20 % low). TC Film Sharpness is unchanged and check.py still
  reproduces it. On the corrected curve the fit would move by 0-2 mask units (12 / 14.6 / 24 / 42 MP -52 / -53 / -54 /
  -57 vs shipped -53 / -53 / -55 / -59 at Texture -30); a refit is a later TC release (done in 2.3). No shipped file changed.

## Repository only (2026-12-16, no release)
- check.py: a name sweep - no third-party product names in this folder (text files, XMP text outside encoded tables, the
  guide's text), the top-level README / LICENSING.md and tools/ - by the shared ../tools/name_sweep.py 1.0, which holds
  only SHA-256 fingerprints of the names (the list itself would name them). Until now the sweep was run by hand.
  Mutation-tested on every name in the list (as words, run together, in an XMP description, in a PDF). No shipped file
  changed.
- check.py: the top-level README's film table now has a download link per film (Mark: one-click downloads in place of an
  all-films bundle); the new shared ../tools/readme_downloads.py 1.0 checks that this film's row links
  tc-v<VERSION>/TC_for_Lightroom_<VERSION>.zip and nothing else, so a release whose row is not updated fails the
  check. Self-test: 24 of 24 mutations fail. No shipped file changed.

## 2.2 - 2026-12-15
- New preset **TC Film Sharpness** (group "TC"): one mask "Film sharpness" over every tone with Sharpness -55 and Texture
  -30 - the softness of a three-strip dye-transfer print from Technicolor's own definition readings (new data file
  data/technicolor_1949_definition.csv: C. L. Isham to L. M. Dearing, April 30, 1949, Table II, George Eastman Museum,
  Andreas Collection AT-156 F16; the IB transfer resolved about a third of its matrix; C. F. J. Overhage, November 14,
  1939, AT-106 F13: the 1939 production dyes W-142 / W-141 at 27 / 22 lines/mm by machine transfer, consistent). Fitted
  by tools/fit_film_sharpness.py 0.2 (new) for a print seen from 4 screen widths in a theater at a full-screen view; the
  seat is Mark's choice after tests at 41.6 / 36 / 30 degrees and 3 / 4 widths (Mark, 2026-12-15: "4 widths ... gives it
  that slightly soft film glow"). For ~24 MP files; -53 up to ~16 MP and -59 for ~42 MP in the description.
- New preset **TC Grain 35mm** (named by the preset naming rule of 2026-12-13, as KC Grain 35mm; during testing it was
  "TC Grain" and it keeps that name's preset and mask IDs): global Amount 6 plus one mask "Grain light tones" (input lightness 57-95, full 73-83) to about
  Amount 26, Size 70 - twice Mark's measured just-visible level (Mark: "2x seems about right", after 1x / 2x / 3x tests).
  Tone shape from Andreas's 1942 memo on print graininess (AT-106 F35): worst at print densities 0.2-0.4, much smoother
  in denser areas. Strength, size and the dark-tone share are labeled choices; Technicolor's digitized records hold no
  grain strength.
- Both written from the Lightroom-saved grain-mask template Kodachrome uses (data/lrc_grain_mask_template.xmp, new,
  byte-identical to kodachrome/src/data/). presets.py 1.1, build.py 2.2, check.py 2.2 (both presets' values, the
  template, the sharpness fit reproduced, the data file's citation), guide 2.2 (quick start, "Film sharpness and grain",
  installing, tips, choices, sources). 2.1 versions and fit_film_sharpness 0.1 kept in old/.
- New one-click recipes (group "TC Recipes"; Mark, 2026-12-15: "we can now add recipes for a one-click change"):
  **TC Print 35mm** (TC-Print + TC Film Sharpness + TC Grain 35mm) and **TC Theater 35mm** (TC-Theater + the same).
  recipes.py 1.0 (new) builds them from the shipped files - the grain preset's mask and settings, TC Film Sharpness's mask
  with the same IDs, the profile embedded as a Look; check.py verifies each recipe equals its parts.
- Why a sharpness preset softens: a note in the guide ("Film sharpness and grain"), in this folder's README and in the
  preset's description - "sharpness" is the print's; a print held much less fine detail than a digital file.
- presets.py 1.2 (rename, descriptions), recipes.py 1.0, build.py / check.py / guide revised within 2.2 (the first 2.2
  versions kept in old/ as *_2_2a.py and presets_1_1.py).
- Profiles, LUTs and TC Fill Flash: version stamp only.

## 2.1 - 2026-12-13
- New preset **TC Fill Flash** (group "TC"; Mark, 2026-12-13: "yes" to replicating the fill flash when the preset names
  were normalized across the four films - project note claude/preset-normalization.md): the other films' fill flash -
  Mark's Lightroom-saved preset (data/lrc_fill_flash_template.xmp, byte-identical to their copies) with names, IDs,
  values (Amount 100, Exposure +0.77, Shadows +85, no color), the radial (centered, 2 % inside the frame) and the
  description replaced; its mask is named "Fill flash". A photo technique, not process data. presets.py 1.0 (new).
  No TC Reset (planned in the normalization note): TC Fill Flash sets no global setting, so a reset would have nothing
  to undo, and presets cannot delete masks.
- Green camera filter: README and guide now cite L. T. Troland's diary for June 13, 1931 (Technicolor notebooks
  collection, George Eastman Museum) - three-color test negatives through Wratten No. 47, No. 58 (B2) and F. It supports
  the model's No. 58; the production camera's filter is still not documented. No model change.
- build.py 2.1 (writes Presets/), check.py 2.1 (Presets rebuilt and compared; the fill flash's values, mask, 16 changed
  lines, template identical to the other films'), guide 2.1 (quick start, how the pieces fit, a "Fill flash" section,
  installing, the green filter row and sources). 2.0 versions kept in old/.
- Profiles and LUTs: version stamp only.

## 2.0 - 2026-12-12
- TC-Dense becomes **TC-Print** (same UUID, so photos edited with TC-Dense use it): its tone is fitted to Technicolor's
  1953 report, Table IV - the measured gray scale of a three-strip print, relative to its white (data/technicolor_1953_gray_scale.csv).
  Toe -0.5 -> -0.6 EV, fading out at display 0.95 instead of 0.80: midtones a little denser and the extra density reaches
  higher into the light tones (middle gray 0.378 -> 0.361). Gray-scale error N9-N4 0.23 -> 0.11 Munsell value steps.
- New **TC-Theater** (new UUID): TC-Print as an audience saw it - each color's CIECAM02 appearance on a 16 fL screen in a
  dark room (SMPTE 196M) shown as the color with the same appearance on a monitor in a dim room (100 cd/m2, assumed).
  Lighter shadows and midtones (middle gray 0.405), same hues and saturation, black and white unchanged.
- **TC-Standard retired.** It printed about a Munsell value step lighter than Technicolor's measurement in the midtones
  (gray-scale error 0.53). The 1.0 / 1.1 README, release notes and guide said it matched the 1953 report; that compared
  the model's absolute 18 % gray density with the report's without the print's own white - corrected. Keep the old
  TC_Standard.xmp if past edits should keep their look.
- LUTs for both profiles in the three spaces; guide 2.0.
- build.py 2.0: TOE_MID_EV / TOE_ANCHOR, UUID_KEY, theater_view with an own CIECAM02 (CIE 159:2004, full adaptation;
  agrees with the colour-science package within 0.0009 at the 99th percentile on random ProPhoto colors; they differ
  only for deep ProPhoto blues the print cannot produce, where CIECAM02's achromatic response goes below zero). check.py 2.0: TC-Print's gray scale vs the 1953 measurement (<= 0.15), CIECAM02 round
  trip, theater step keeps grays / black / white, TC-Theater lighter than TC-Print, TC-Print keeps TC-Dense's UUID.
  1.1 versions of build.py, check.py and make_guide.py kept in old/.

## Repository only (2026-12-12, no release)
- README.md: new section "How it was made" - the method in two paragraphs (the three-strip camera and dye-transfer
  print modeled from period sources and Technicolor's 1938-39 dye curves; the four labeled corrections fitted to the
  1953 chart test, with the hold-out result; TC-Dense as a look choice). Profiles, presets, LUTs and guide unchanged;
  release/CHANGELOG.md gets this entry too (check.py requires it to match this file). The published 1.1 zip is unaffected.
- Top-level README.md: the TC row said 3-page guide; the 1.1 guide has 4 pages.

## 1.1 - 2026-12-11
- Both profiles (UUIDs unchanged, so photos using them pick up the change): a fourth empirical correction from
  Technicolor's 1953 Munsell-chart test - lightness by hue for saturated colors. The lift grows with saturation (full at
  C/L 0.25), so pale colors, foliage and skin change little while strong blues and blue-violets (up to about +10 %),
  blue-greens (+6-8 %) and greens (+4-6 %) gain lightness; neutrals, reds and yellows are essentially unchanged. Chart
  value error 0.57 -> 0.47 Munsell steps (0.49 with each chip left out of the fit); hue and chroma errors unchanged.
- LUTs rebuilt from the new profiles; guide 1.1 (corrections, choices table, tried-and-not-added: a purple correction
  that scrambled neighboring purples).
- check.py 1.1: the hue rotations must keep hue order (no fold); the lightness step must leave neutrals unchanged.
- build.py, check.py and make_guide.py 1.0 kept in old/.

## 1.0 - 2026-12-09
- First release. Two Look profiles in the group "TC": **TC-Dense** (dense, rich midtones with a dye-transfer toe) and
  **TC-Standard** (middle gray at the density Technicolor's 1953 report measured), with .cube LUTs in sRGB,
  Display P3 and ProPhoto, and a guide (TC_for_Lightroom_Guide.pdf).
- Model: three-strip camera records (2/3 of the light to the bipack through a Wratten No. 32, 1/3 through a No. 58 green;
  blue record on orthochromatic film), a logistic print curve (overall gamma 1.85), Technicolor's own 1938-39 standard
  production dyes (George Eastman Museum, Andreas papers), projection at 5400 K.
- Three empirical corrections fitted to Technicolor's 1953 Munsell-chart test of a three-strip print: blues toward
  violet (up to 20 degrees), greens toward yellow (up to 20 degrees; the chart's best fit was 30, 20 was
  chosen in testing so foliage does not look sickly - within the chart's precision), saturation by hue (yellows +35 %, oranges / skin
  and yellow-greens +17 %, blue-violets and purples +17-20 %, grass greens -18 %, reds -9 %), never past what the dyes
  can print.
- Development history (profiles B to Q, December 5-8, 2026) is summarized in the guide's background section.
