# Ektachrome for Lightroom - changelog

## Repository only (2026-12-30, no release)
- README.md and release/README.txt: one set of install steps for every film, the File menu's import in Lightroom Classic and in Lightroom. The
  published zip is unchanged; the new README.txt goes out with the next release, and the guide's install text follows then.
- README.md shows a before / after picture (../samples/). No shipped file changed.
- check.py (the earlier one kept as old/check_1_2.py): the guide no longer fails the check when another machine packs it into different bytes. If the
  bytes differ, the new shared tools/same_guide.py 1.0 must find the same pages, text and pixels. Everything else is compared as before.
- The packages the scripts need are listed in the new top-level requirements.txt, and GitHub runs every film's checks on each push. No profile,
  preset, recipe, LUT or guide changed.

## 1.2 (2026-12-24)
- **E64 Dye-Bleach Print: strong reds keep the slide's detail** (src/dye_bleach.py 1.1). In 1.1 a vivid red lost its detail in the
  brighter half of its range: the print's cyan dye runs out at about middle brightness, and every brighter red printed as the same
  flat red. Now the redder a color is, the more its lightness comes from the slide; hue and color strength stay the print's. Detail in
  the bright reds of a photo of a red-lit tower: 2.77 -> 3.81 (slide 3.85, Oklab x100). Vivid reds come out 3.6-4.8 darker. Measured
  skin tones move by 0.14 at most; blues, grays and tone are unchanged. A printing choice, not a property of the material.
  A lower print strength and a contrast mask were tried first and dropped: neither brought the fine detail back.
- **E64 Dye-Bleach Print: greens no longer look artificial** (src/dye_bleach.py 1.2). Dark leaves fell to the bottom of the material's
  curves, where red and blue run out together, and came out blue-green and far too strong. Now a green is the slide's color times what
  the material does to it, and for greens darker than middle gray, what it does at middle gray. The material's own effect stays: greens
  about 10 % stronger than the slide's. Lightness is the print's as before; other colors are untouched. A printing choice. First tried:
  less strength only (the hue was the larger fault) and the slide's color alone, which lost the material's character.
- **E64 Slide: greens at 0.83 of their strength** (src/ekta_model.py 0.6), same lightness and hue. Kodak's data alone gave Kodachrome 64 and
  25 greens stronger than slide archives show, by 0.82 and 0.84. I have no such archive for EKTACHROME 64, so this film borrows their mean:
  a judgment, not a measurement of this film. E64 Magazine Print is made from the slide and follows it. On seven test photos E64 Slide
  changes visibly on 0-8 % of the picture (most on a cornfield), E64 Magazine Print on under 1 %, E64 Dye-Bleach Print by its greens on
  0-19 %. Same names and internal IDs: photos edited with 1.1 change with them; keep 1.1's files if they should not.
- The presets: version stamp only. The recipes carry the new profiles.
- New tool fit_red_limits.py 1.0 (where the step begins, from NIST's skin reflectances). check.py 1.2 measures the detail kept in
  strong reds and the strength and hue of leaf greens on the finished profile, and that nothing outside the greens moves. Guide 1.4. The material model now also serves Kodachrome's dye-bleach prints.
  Earlier versions in old/ (build_1_1, dye_bleach_1_0 and 1_1, ekta_model_0_5, make_guide_1_2 and 1_3, check_1_1).

## 1.1 (2026-12-23)
- New profile **E64 Dye-Bleach Print**: E64 Slide printed directly on a silver-dye bleach material (src/dye_bleach.py 1.0), from
  the maker's published curves, sensitivity and dyes, at the contrast it published for medium-grade paper. LUTs in the three
  color spaces and a recipe, E64 Dye-Bleach Print 35mm. On six test photos 49-94 % of the picture differs visibly from E64 Slide.
- **E64 Slide: corrected color going into the film** (ekta_model.py 0.5). Reds are fitted to measured paint chips; 1.0 had
  learned them from idealized spectra and gave real reds about a quarter stop too much on the red-sensitive layer. And half of a
  correction for Adobe Standard's own color, measured over 46 cameras. Errors on colors not used in the fits: reds 3.21 -> 2.51
  and 2.41 -> 1.62, leaves 1.99 -> 1.44, skies 0.73 -> 0.54 (Oklab x100). The dark-blue step is refitted to the same two scans (-12.9
  degrees, was -11.1). On six test photos 0-12 % of the picture changes visibly, mostly reds. Grays and tone are unchanged; the step from black to the
  darkest red is smaller (4.05, was 4.58). Same name and internal ID: photos edited with 1.0 change with it.
- **E64 Magazine Print is a profile now, and its blacks are right** (src/magazine_page.py 1.0), with LUTs in the three color spaces.
  The 1.0 preset is retired. Its tone curve and red / orange saturation were fitted as if they acted on the finished slide, but
  Lightroom applies a preset's curve and color sliders before the profile, which darkened the lifted black again: by calculation about
  3 % in Lightroom's readout, where the printed page has 11 %. That was visible on 10-49 % of each of six test photos; midtones and
  highlights were right. The profile also holds every color to what the inks print, not only reds and oranges. The recipe E64 Magazine
  Print 35mm uses it. Upgrading: delete the 1.0 preset and recipe; photos edited with them keep their settings (README.txt).
- Presets: E64 Film Sharpness, E64 Grain 35mm and E64 Fill Flash unchanged apart from the version stamp.
- Guide 1.2. New tools: fit_exposure_maps.py 1.0, dye_bleach_data.py 1.0, tracing/trace_dye_bleach.py, magazine_page_gamut.py 1.0
  (fit_magazine_print.py 0.1 to old/tools/). check.py 1.1 measures the magazine page on the finished profile, and allows no tone curve
  or color slider in any preset or recipe. Earlier versions in old/.

## 1.0 (2026-12-21) - first release
- E64 Slide: a fresh KODAK EKTACHROME 64 slide (1977, first E-6 generation) from Kodak's published data, with the film's
  own slight cool cast (at the size of Kodak's advice for bluish slides) and dark blues fitted to identified E64 slides.
- Presets: E64 Film Sharpness, E64 Grain 35mm, E64 Magazine Print, E64 Fill Flash. Recipes: E64 Slide 35mm, E64 Magazine
  Print 35mm. LUTs in sRGB, Display P3 and ProPhoto. Guide (4 pages).
- The test builds 0.1-0.8 below are the record of how it got here.
- Repository: tools/tracing/ holds the working scripts that traced Kodak's data sheets (record; Kodak's documents not
  included); the top-level README links this release's zip (tools/readme_downloads.py 1.1).

## 0.8 (2026-12-21) - test build, not released
- This changelog written in the first person, like the guide (earlier entries quoted my decisions in the third person).
  Everything else: version stamp only.

## 0.7 (2026-12-21) - test build, not released
- Guide 1.1: written in the first person ("My choice" for the tone anchor; also README.md); the questions about
  the slight cast and about E64 versus E100 removed. Everything else: version stamp only.

## 0.6 (2026-12-21) - test build, not released
- New guide, Ektachrome_for_Lightroom_Guide.pdf (make_guide.py 1.0; layout as TC's and Gold 200's): quick start with the
  white-balance advice for the cast, the profile, presets, recipes, LUTs, installing, tips and limits, questions; how the
  profile was made, choices, what was tried, sources. Rebuilt byte for byte by check.py.
- Profile, LUTs, presets and recipes: version stamp only.

## 0.5 (2026-12-21) - test build, not released
- Recipes, as for the other films, group
  "Ektachrome Recipes": E64 Slide 35mm (E64 Slide + E64 Film Sharpness + E64 Grain 35mm) and E64 Magazine Print 35mm
  (the same + E64 Magazine Print). New recipes.py 0.1 (TC's method): written from the shipped presets and profile and
  checked against them; same mask IDs as the presets; no Amount slider; no fill flash (per photo).
- Profile, LUTs and presets: version stamp only.

## 0.4 (2026-12-21) - test build, not released
- New preset E64 Magazine Print (named generically): the slide as a magazine
  printed it, offset on coated paper, fitted to the FOGRA39 characterization data (ISO 12647-2; Fogra's TVI table
  reproduced): black lifted to the page's darkest (density 1.96, black point compensation) as a point curve; red / orange
  Saturation -8 / -11 for the colors the inks cannot reach. New tools/fit_magazine_print.py (the data file is not included).
- Push processing looked at: Kodak's 1977 data book gives only first-developer times ("a compromise in quality"; for
  EKTACHROME 64 "in an emergency") - no curves, so no pushed variant.
- E64 Slide, LUTs and the other presets: version stamp only.

## 0.3 (2026-12-20) - test build, not released
- E64 Slide: the cast reduced and dark blues corrected (src/ekta_model.py 0.4). On 0.2 the image looked very cool
  even when properly white-balanced, and skin was pale. Measured: the same chain gives E100 (Kodak: "neutral color
  balance") and Kodachrome 25 / 64 a cool cast too, so the profile now keeps EKTACHROME 64's cast relative to theirs
  (tools/reference_cast.py, data/reference_gray_cast.csv), sized to Kodak's 1977 CC05Y advice for bluish slides (middle
  gray Oklab chroma 3.37 -> about 0.9 x100, cyan-blue). Dark blues: -11.1 deg hue, fading in with darkness, fitted to two
  identified EKTACHROME 64 scans. Same name and UUID: photos using E64 Slide update.
- check.py 0.3: the step off black has a recorded ceiling of 4.6 for E64 Slide (4.58; was 4.43): with less cast the
  film data's dark-red lift shows a little more (recorded rather than corrected: there is nothing to fit a correction to).
- E64 Film Sharpness, E64 Grain 35mm, E64 Fill Flash: version stamp only. LUTs rebuilt from the new profile.

## 0.2 (2026-12-20) - test build, not released
- New preset E64 Film Sharpness: Kodak's sharpness data for EKTACHROME 64 (E-77, DS-14 MTF curve) fitted with
  Kodachrome's method - a mask over every tone with Sharpness -51 (removes Lightroom's digital sharpening, softens the
  finest detail slightly) and Texture -7. The curve is put on the footing of Kodak's later E-55 sheet, to which
  Kodachrome 64's preset (+7) was fitted, so the two films compare on one scale (my choice; -10 on the 1977
  curve as drawn). Per-size advice: mask -50 up to about 16 MP, -52 for about 42 MP.
- New data: data/ektachrome64_1977_mtf.csv and data/kodachrome64_1977_mtf.csv, traced by tools/trace_e77_mtf.py 0.1
  (gridlines given values by their spacing, never by labels: E-55's K25 trace was once calibrated on a misplaced "150";
  on DS-14 the top frame reads 144 %). Checked on E-77's Kodachrome 25 / 64 charts against the corrected E-55 curves:
  0.96 / 0.955 of them, matching at 50 c/mm. New tools/fit_film_sharpness.py 0.1.
- Profile, LUTs, E64 Fill Flash and E64 Grain 35mm: version stamp only.

## 0.1 (2026-12-20) - test build, not released
- First version. Profile "E64 Slide": a fresh, unfaded KODAK EKTACHROME 64 slide (first E-6 generation) from Kodak's 1977
  data (E-77, DS-14): spectral sensitivities, characteristic curves and dyes through the slide model of src/ekta_model.py
  0.2 (Kodachrome K25 / K64's reversal chain on Gold 200's methods). Middle gray at Kodak's speed point for an average
  metered scene (my choice). The film's own cool, cyan-blue gray cast kept; white stays white, black stays black. Wide color (ProPhoto table). No corrections.
- LUTs: sRGB (33), Display P3 (33), ProPhoto (65).
- Presets: E64 Fill Flash; E64 Grain 35mm (Kodachrome's grain method scaled by Kodak's rms granularity, 12 vs 10).
- Data: traces of E-77 DS-14 (raster scan; speed from the traced curves 64.2, box 64; normalized dyes' visual density
  0.998 at D50, Kodak: 1.0) and of E-4000 (E100, vector paths; speed 99.0, box 100; visual density 1.006).
