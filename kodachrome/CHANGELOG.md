# Changelog

Changes per release, newest first. Each release's README.txt has the install and upgrade steps.

## Repository only (December 30, 2026, after 2.7, no release)

```
 * README.md and release/README.txt: the install steps now use the File menu's import, in Lightroom Classic and in Lightroom, as for every film.
 * README.md shows a before / after picture (../samples/).
 * README.md and release/README.txt: steps for a first install. Until now they had upgrade steps only. The published 2.7 zip is
   unchanged; release/README.txt's new INSTALL section goes out with the next release. Nothing else in release/ changed.
 * src/make_print_tables.py 1.1 (1.0 kept): the check of the dye-bleach print tables failed on some processors. Rounding in the 16th digit
   moves up to 20 of 35,937 nodes at the edge of Display P3 by at most 0.03 of an 8-bit level. Such nodes may now differ by up to 0.05 of a
   level; every other node must still match within 1e-6. The tables are unchanged.
 * The packages build.py and check.py need are listed in the new ../requirements.txt, and GitHub runs every film's checks on each
   push (../.github/workflows/checks.yml).
```

## 2.7 (December 25, 2026)

```
 * NEW profiles 1967-1973 KC Slide Dye-Bleach Print, 1974-2010 KC Slide K25 Dye-Bleach Print and
   1974-2010 KC Slide K64 Dye-Bleach Print: the slides printed directly on a silver-dye bleach material (src/dye_bleach_print.py 1.1). Material, curves, dyes and contrast are EKTACHROME 64's print
   (ektachrome/src/dye_bleach.py 1.2; Ilford's published data). LUTs in three color spaces. All existing profiles and
   LUTs are unchanged; so are the presets and recipes that stay, apart from the version line.
   - K25 / K64: Kodak's E-55 data without the slide profiles' archive corrections (colors measured on scans; dyes solved
     from them turned skies teal in print: hue 222, 235 without). Color going into the film as in Ektachrome 1.1: the mean
     of two maps (tools/fit_print_exposure_maps.py 1.0). Errors on colors not used in the fits, before -> after, Oklab
     x100: K64 test colors 2.37 -> 2.04, reds 2.30 -> 1.82, leaves 2.03 -> 1.39, skies 0.74 -> 0.53; K25 2.31 -> 2.05,
     2.12 -> 1.59, 1.99 -> 1.43, 0.53 -> 0.51. The slide profiles keep their map: their corrections were fitted on it.
     Wide color (ProPhoto tables; src/lut_spaces.py 1.2, 1.1 kept).
   - 1955-1973: its slide table taken apart with Kodachrome 64's dyes, a stand-in. Display P3, as its slide.
     Skies lean toward cyan: a clear sky's Oklab hue goes from 246 to 232 (E64 print 232, K64 print 238, K25 print 246).
     There is no film data to print from without the archive colors, so this stays.
   - Strong reds keep the slide's lightness, the print's hue and strength. Without it the print's cyan runs out at
     mid-brightness and bright vivid reds go flat. A printing choice; it starts above the redness of 75 of 100 measured
     skin tones (NIST; ektachrome/tools/fit_red_limits.py) and moves the reddest by 0.1 at most. A lower print strength and a contrast mask were tried first and
     dropped: neither brought back fine detail in a photo of a red-lit tower. Detail there, bright reds, Oklab x100: K64
     2.28 -> 3.16 (slide 3.78), K25 2.43 -> 3.20 (4.03). Vivid reds are 3.6-4.8 darker than without it.
   - Greens keep the material's character without going artificial (step 7 of dye_bleach.py). In the first build dark leaves fell to
     the bottom of the material's curves, where red and blue run out together: on a photo of trees, K64, hue 128 -> 145 and strength
     (Oklab chroma / lightness) 0.17 -> 0.28. Now a green is the slide profile's color times what the material does to that green, and below
     middle gray, what it does at middle gray (strength x1.11-1.14, about 9 degrees bluer): 0.20 and hue 140 on the same leaves. Lightness and all
     other colors are untouched. A printing choice. Tried first and dropped: less strength only; the slide's color alone.
     1.0 of the module never shipped; kept as src/dye_bleach_print_v1.0.py.
   - Each print is named after its slide, so it sits next to it in Lightroom's list, which is in order of name. (Before release they were
     called 1974-2010 KC Dye-Bleach Print K25 and so on.) The print of 1955-1973 KC Slide is called 1967-1973: the material went on sale
     in 1967, so a print of a new slide could not be older. Slides from 1955 on can be printed with it all the same.
   - No print of 1939-1954 or 1938-1951: the material was shown in 1963 and sold to professionals from 1967.
   - Not compared with real prints.
 * NEW recipes KC 1960s-70s Dye-Bleach Print, KC 1970s Dye-Bleach Print K25 and K64 (make_recipes 1.35; 1.33 and the
   unreleased 1.34 kept).
 * RETIRED KC Gallery Print, and the recipes KC 1970s Gallery Print K25 and K64: the dye-bleach print profiles and their recipes take
   their place. The preset was a generic look, a tone curve fitted to museum photographs of 161 dye transfers and 42 Cibachromes; the
   profiles model the material from its maker's data. Lost with it: a dye-transfer look, and an exhibition print for the 1939-1954 and
   1938-1951 profiles. Photos edited with it keep their settings, and copies already installed keep working; KC Reset Print and
   KC Reset All still clear it. Settings kept in src/make_presets_v1.45.py and make_recipes_v1.34.py.
 * check.py: 1h the print tables reproduce; 1i the prints' finished profiles - neutral grays, largest step (15), detail kept in
   strong reds (80 % of the slide's), leaf greens' strength and hue against the slide, nothing outside the greens moved, hue order; the prints in the shape checks. Their sRGB LUTs step back in hue by up to
   3.8 degrees in dark browns, at most 1.1 Oklab x100 (visible from 2): the red step on 33 points. The profiles do not
   (K25, K64) or by 1.8 degrees, 0.6 (1955-1973).
 * Guide 1.73 (1.69 and the unreleased 1.70 to 1.72 kept): the prints in the tables, quick start, limits, sources and "The dye-bleach prints". It no longer
   says that no curve or dye data exist for this kind of material; that is true only of the paper's own data sheet.
 * RELEASE "2.7"; make_presets 1.46 (1.44 and the unreleased 1.45 kept); descriptions end "Version 2.7."
```

## 2.6 (December 19, 2026)

```
 * data/kodachrome_e55.json: Kodak E-55's MTF curves (mtf_percent) corrected. The values stored with the other E-55
   traces were about 20 % low at every frequency - their axis was most likely calibrated on the response labels, and
   the "150" label is printed at the top of the frame, about 7 pt above where 150 % falls on the grid. New
   tools/trace_e55_mtf.py 1.0 reads the curves from the PDF's vector paths on the chart's own gridlines (residual
   under 0.008 log10; the PDF is not in the repository). Corrected vs before, K25: 10 c/mm 137.9 vs 107.8 %, 20: 106.1
   vs 85.9, 30: 76.5 vs 61.9, 50: 34.8 vs 28.7; K64: 10: 116.0 vs 96.4, 20: 90.0 vs 72.9, 30: 67.0 vs 54.2, 50: 29.3 vs
   25.0. Kodak's December 1977 data sheets for Kodachrome 25 / 64 (DS-26, DS-29; private scans) agree: K25 20 c/mm
   107 %, K64 91 %. Kodachrome 200's curve (unused) is drawn identical to K64's in the PDF. No profile uses these data.
 * tools/fit_film_sharpness.py 1.1 (1.0 kept), same method on the corrected curves: the mask -51 is still the best at
   24 MP for K25 and K64, -50 the best at 12 / 14.6 MP with an AA filter (now also without one - the K64 exception kept
   on 2026-12-13 is gone); at 42 MP K64 -52, K25 a tie (-51 x1.337, -52 x1.341), so the advice is unchanged and the
   check accepts an advised mask within 1 % of the best. "Lightroom's default clearly worse" is judged on the log of
   the error factors (K25 1.8 x, K64 3.4 x as far from the film as -51). Texture is searched from -60 to +60 (1.0:
   -30 to +30, which would have stopped K25 at +30). It reads mask and Texture from both the recipes and the new
   presets and fails if they disagree (mutation-tested: preset Texture +20, preset mask -52).
 * KC Film Sharpness split into KC Film Sharpness K25 and KC Film Sharpness K64 (Mark: "two presets please"): the same
   "Film sharpness" mask (same sync IDs - the presets and recipes never stack a second mask) plus the film's Texture.
   Applied alone, the mask without Texture is x1.39 off K25's medium detail (+35: x1.02) and x1.16 off K64 (+7: x1.13).
   KC Film Sharpness K64 keeps KC Film Sharpness's internal ID; K25 gets a new one. make_presets 1.44 (1.43 kept);
   KC Reset All's description names the new presets.
 * CHANGED KC 1974-2010 K25 Slide: Texture +35 (was +8) - best over the K25 edge-effect band (12-32 px on 24 MP),
   rms error x1.024 (+8: x1.274). KC 1974-2010 K64 Slide: Texture +7 (was -10) - best over the whole curve, x1.133
   (-10: x1.282). Kodak's 1977 curves give +29 / +5. Descriptions name KC Film Sharpness K25 / K64. make_recipes 1.33
   (1.32 kept); internal IDs unchanged. Mark (2026-12-19): "yes", after "KC was known for being crisp".
 * Guide 1.69 (make_guide 1.68 kept): the Sharpness paragraph (finest detail at two-fifths to nine-tenths of a
   digital file's contrast; medium detail lifted 26-38 % for K25, 13-22 % for K64), the presets table, the masks
   paragraph and the K25 / K64 recipe rows.
 * RELEASE "2.6"; descriptions end "Version 2.6." Profiles, LUTs and every other preset and recipe setting unchanged.
   check.py 7 runs fit_film_sharpness 1.1. TC keeps its sharpness fit on the curve it was fitted on (tc/CHANGELOG).
```

## Repository only (December 16, 2026, after 2.5.1, no release)

```
 * check.py 6: shape checks on the shipped tables, as Gold 200 and TC run them - grays neutral and monotonic, smoothness
   through greens (8, where output L > 5), the step off black (4.5), all hues (10), and hue order: the largest backtrack
   of output hue along rings of input hue, under a ceiling per profile recorded today - 1938-1951 4.67 deg, 1939-1954
   3.59 (both in dark browns, hue ~42), 1955-1973 0.02, K25 0.88 (tans, hue ~64), K64 0.15. Each is about 1 Oklab x100
   or less, under a just-noticeable difference; Mark: "wait til we have a visible change to fix anything". A fix for K25
   / K64 (the yellows' turn fading in over hue 62-85 instead of 70-85; largest change 1.4 Oklab x100 on 2 million
   colors) is held until a visible K25 / K64 change ships. Mutation-tested: a K25 table with the turn fading in over
   77-85 fails (backtrack 3.98 deg). No shipped file changed.
 * tools/fit_film_sharpness.py 1.0 (new; the 2.3 / 2.5 fits lived in session workspaces only, rebuilt from their record)
   and check.py 7: the fit of Kodak's E-55 MTF reproduces the shipped settings, read from release/ - KC Film Sharpness's
   mask -51 is the best mask at 24 MP for K25 and K64; its description's advice (-50 for 12-16 MP, -52 for 42 MP) is the
   best at 12 and 14.6 MP with an AA filter and at 42 MP; the K25 / K64 slide recipes' Texture +8 / -10 within 2 of the
   best (+9 / -10). Mask -51 / -52 responses as measured from Mark's chart exports. Known exception, kept by Mark on
   2026-12-13: without an AA filter at 12-14.6 MP, K64 fits -51 better than -50 (12 MP x1.095 vs x1.201). Mutation-
   tested (a recipe at Texture +20 fails).
 * check.py 8: the self-test of the new shared tools/visibility.py (the visibility gate, rebuilt from its record).
 * check.py 9: a name sweep - no third-party product names in kodachrome/, the top-level README / LICENSING.md and
   tools/ - by the new shared tools/name_sweep.py 1.0, which holds only SHA-256 fingerprints of the names (a list would
   name them). Run by hand until now. Mutation-tested on every name in the list. * check.py 10: the top-level README's film table now has a download link per film (Mark: one-click downloads in place
   of an all-films bundle); the new shared tools/readme_downloads.py 1.0 checks that the Kodachrome row links
   kodachrome-v<RELEASE>/Kodachrome_for_Lightroom_<RELEASE>.zip and nothing else, so a release whose row is not updated
   fails the check. Self-test: 24 of 24 mutations (stale link, wrong zip name, tag without "v", row version not the
   film's, two links, link removed - for each film) fail. No shipped file changed.
```

## Repository only (December 16, 2026, no release)

```
 * README.md FAQ: new question "Why does the film sharpening preset make fine detail more blurry?" (Mark's text,
   added on GitHub in 918844c / 669b4db); its bold marks fixed (two asterisks, no inner spaces) and a double space
   removed; the question names the preset KC Film Sharpness (Mark, b59a947). No shipped file changed.
```

## 2.5.1 (December 16, 2026)

```
 * Guide 1.68 (make_guide 1.67 kept): the subtitle on page 1 said "Release 2.4" in 2.5 (and "Release 2.1.1" through
   2.3). The number was typed into src/make_guide.py; it now comes from RELEASE in src/make_presets.py, the number
   every preset and recipe description already ends with. Text otherwise unchanged.
 * check.py 5: one release number everywhere - the guide's first page, release/README.txt, README.md, the first
   release entry of both CHANGELOGs, the top-level README row and every preset and recipe description must name
   RELEASE. Run on the 2.5 files it fails only on the guide's page 1, as it should.
 * make_presets 1.43 (1.42 kept): RELEASE "2.5.1"; descriptions end "Version 2.5.1." Preset and recipe settings and
   internal IDs unchanged.
 * Profiles and LUTs byte-identical to 2.5. Found in a cross-film review of the four films' checks (Gold 200, T-MAX 100
   and TC already read their version from one place).
```

## 2.5 (December 16, 2026)

```
 * 1974-2010 KC Slide K25 and K64: limited latitude (src/kodak_model.py 1.4, 1.3 kept). Above middle gray the gray
   target follows the film's own E-55 tone with the scene read through Lightroom's MEASURED highlight curve
   (gold200/data/adobe_standard_grayscale_ramp.csv; Lightroom keeps detail to about +5.9 stops), blended from the
   reference tone at input 0.466 to the film's by 0.60. Clear film (white, no detail) from input 0.945 = +3.0 stops
   over middle gray (K25) / 0.977 = +3.7 (K64); per channel, so bright colors whose lightest layers clear lose those
   dyes. Inputs below 0.466, black and white unchanged (check.py: nodes with every input < .44 identical). Tone, input
   -> Oklab L, 2.4 / 2.5: K25 0.70 .780 / .773, 0.90 .934 / .944, 0.95 .969 / 1.000; K64 0.70 .780 / .769, 0.95
   .969 / .980, 0.98 .988 / 1.000. Visibility on the 53 test photos (1 % glare): K25 4 photos with >= 5 % of pixels
   changed by more than 2 Oklab units (largest 19.0 %), K64 none - K64 ships it with the K64 recipe change. Tested
   privately as "KC K25 / K64 latitude test" 0.2 (tables identical); Mark (2026-12-15): "mild enough that they don't
   blow out in a harsh way, and in some cases seems to recover some color in pale skies". New internal IDs; their
   sRGB / Display P3 / ProPhoto LUTs and the four K25 / K64 recipes (embedded profile) rebuilt.
 * Recipes KC 1974-2010 K25 Slide and KC 1974-2010 K64 Slide set Texture with KC Film Sharpness (src/make_recipes.py
   1.32, 1.31 kept): K25 +8, K64 -10, fitted to Kodak's E-55 MTF from Mark's sharpness-chart exports. Texture on top
   of the -51 mask measured at +10 (two exports agree: 1.62 x the Texture effect measured without the mask). K25: its
   edge-effect lift (film 1.08-1.09 at 16-25 px on a 24 MP file) - Texture +8 gives 12-32 px rms error x1.024 (0:
   x1.093), whole curve x1.117 (0: x1.074); K64 (no lift, slightly below a digital file there): Texture -10, whole
   curve x1.087 (0: x1.148). Mark (2026-12-16): "+8/10 ok". Internal IDs pinned (unchanged); descriptions name the
   Texture. KC Film Sharpness itself is unchanged (shared by both films).
 * tools/fit_darks.py 1.1 (1.0 kept): the 1955-1973 darks fit reads the film chain from src/kodak_model_v1.3.py, the
   model it was made with - 1.4's latitude moves the fit's L .55 reference; data/kc1955_darks_fit.json and the
   1955-1973 profile unchanged (check.py: "darks fit reproduces").
 * make_presets 1.42 (1.41 kept; RELEASE "2.5"). Guide 1.67 (1.66 kept): "Limited latitude (Release 2.5)" paragraph,
   Texture in the K25 / K64 recipe rows and the Sharpness paragraph. Profile descriptions (K25 / K64) name the latitude.
 * Not changed: 1939-1954, 1938-1951 and 1955-1973 profiles and LUTs; every other preset and recipe apart from the
   version stamp.
```

## 2.4 (December 13, 2026)

```
 * Preset names normalized across the four films (Mark, 2026-12-13: "yes" to the rule "<prefix> <role> [format]
   [camera]"; project note claude/preset-normalization.md). KC Grain -> KC Grain 35mm (file KC_Grain_35mm.xmp; same
   internal and mask IDs, src/make_presets.py LEGACY_UUID_NAME), as Gold 200's and T-MAX's "Grain 35mm": Kodachrome's
   grain data and the preset's strength are for a 35 mm frame. The recipes read its settings under the new name and say
   "Includes KC Grain 35mm" (src/make_recipes.py 1.31, 1.30 kept); recipe settings and IDs unchanged.
 * NEW KC Edge Burn (group "Kodachrome Prints (KC)"; Mark: "yes" to replicating T-MAX's edge burn for the Kodachrome
   prints, open item 31): TMax100 Edge Burn's Post-Crop Vignette (Amount -15, Midpoint 30, Feather 80, Roundness 0,
   Color Priority), Amount slider; a new VIGNETTE layer. A printing technique and a matter of taste, not film data.
 * KC Reset Print and KC Reset All also reset the post-crop vignette. Their internal IDs are pinned (PIN_UUID), since
   the ID is otherwise the MD5 of name + settings and would have changed.
 * KC Fill Flash: its mask is named "Fill flash" (sentence case, as every other mask); description follows.
 * make_presets 1.41 (1.40 kept; RELEASE "2.4"). Guide 1.66 (1.65 kept): KC Grain 35mm in the text, KC Edge Burn rows,
   the "Fill flash" mask tip; the subtitle said "Release 2.1.1" in 2.2-2.3 and now names the release.
 * Compared file by file with the kodachrome-v2.3 release: profiles and LUTs identical; KC Grain -> KC Grain 35mm
   (name and description only), KC Reset All / KC Reset Print (vignette lines and description), KC Fill Flash (mask
   name and description) and the new KC Edge Burn; every other preset and recipe differs only in the version stamp,
   generator label and (recipes) the grain preset's name; all internal IDs kept.
```

## Repository only (December 12, 2026, no release)

```
 * README.md "How it was made": the first paragraph rewritten as two and extended to the 2.x profiles - which archives
   each era profile is fitted to, how the 1955 split was measured (Cushman), K25 / K64 from Kodak's E-55 data with
   labeled corrections measured against the archives, the sources of grain, film sharpness and projector fading, and the
   visibility check on 53 test photos. Every fact of the old paragraph is kept; the design-rules paragraph is unchanged.
 * README.md and the top-level README.md said the guide has 13 pages; the 2.3 guide (1.65) has 14 (its last page holds
   only the license line). No shipped file changed.
```

## 2.3 (December 12, 2026)

```
 * 2.2 was built on December 7-8 and withdrawn before release (see 2.1.1 and the 2.2 record below), so this release
   is numbered 2.3.
 * 1955-1973 KC Slide: the darks (src/make_middle_tables.py 1.3, 1.2 kept; new tools/fit_darks.py 1.0 and
   data/kc1955_darks_fit.json). After the foliage lift, chroma below Oklab L .55 x g(L, h) = 1 + A_L(h), A_L = the
   film / profile chroma-retention ratio - 1 of the 18 ColorChecker colors at L .12-.50 (Kodak E-55 K64 chain without
   archive corrections vs this profile, along each color's exposure path), smoothed over hue (sigma 20 deg), capped
   x2.0; grays, midtones and highlights unchanged. Retention (chroma at L / chroma at L .55, median over colors) at
   L .20 / .30 / .40: Kodak data 0.40 / 0.62 / 0.82; before 0.29 / 0.55 / 0.77 (Lightroom default 0.21 / 0.53 / 0.73);
   now 0.40 / 0.60 / 0.80. On Mark's 53 test photos dark colors gain 4-11 % chroma (dark blues and greens most); family
   medians move 0-4 % (reds 7 %), hues within 0.5 deg; visibility gate: 1 photo at 5.2 % of pixels changed by more
   than 2 (Oklab x100, 1 % glare), 7.7-8 % without glare. Mark, on previews and the test profile "KC 1955-1973 darks
   test": "the difference is visible and moves in the right direction" / "it's subtle but definitely moves in the
   right direction". The table equals the tested one (same internal ID, E55F8B41...). 2,347 dark saturated nodes (P3
   table; 2,243 sRGB) moved to the color space's edge at the same lightness and hue. Description updated. Rebuilt:
   profile (new internal ID), its sRGB / Display P3 / ProPhoto LUTs, recipes KC 1955-1973 Slide and KC 1960s-70s Lab Print.
 * KC Classic Slide: Texture +10 / Clarity +5 removed (Exposure -0.33 kept). Mark's 15 Lightroom exports of a test chart
   measured each slider per detail size: Texture lifts everything finer than ~40 px by the same amount, Clarity every
   size, Sharpening the finest pixels; Texture +10 / Clarity +5 = x1.15-1.18 at every detail size. Kodak's E-55 MTF with
   a 35 mm frame across a digital file's width: K25 0.55 / 0.84 / 0.93 at 33 / 21 / 17 cycles/mm, peak 1.07-1.08 at
   7-10, K64 lower with no peak above 1 - below a digital file in fine detail. No combination of the three sliders
   reproduces that (Luminance noise reduction rejected - Mark: it depends on the image and ISO); Mark chose "1": remove
   them. KC Old Lens: Texture +5 -> -5 (stays 5 softer than KC Classic Slide). make_presets 1.39 (1.38 kept; RELEASE
   "2.3"; presets and recipes whose settings changed keep their 2.1.1 internal IDs - PIN_UUID), make_recipes 1.29
   (1.28 kept; label only). Recipes following: KC 1940s Slide, KC 1950s Slide, KC 1955-1973 Slide, KC 1974-2010 K25 /
   K64 Slide.
 * 1974-2010 KC Slide K25 and K64: strong purples keep Kodak's hue (src/kodak_model.py 1.3, 1.2 kept). Mark, on a photo
   with the 2.1.1 profiles: "strong purple becomes bluish, but only in the 25/64 profiles". 2.1.1's blue turn (-14.09
   deg) ran at full strength to Oklab hue 290 and tapered to zero at 320, so purples (hue ~285-305) took nearly the
   whole turn, which was fitted on blues and skies (Margolies) and never measured on purples. The violet edge is now
   full to 265, zero at 295. Input purples (Oklab L .45, C .13) at hue 285 / 295 / 305, K25: 2.1.1 269.9 / 278.1 / 291.5,
   now 279.8 / 291.7 / 301.2, 2.1 (no turn) 284.1 / 292.0 / 301.2; K64 now 278.4 / 291.6 / 301.8. Refitting blue_hue with the new edge so
   blue and sky medians on Mark's photos stay put gave -14.08 (K25) / -14.03 (K64), so -14.09 is kept. Against 2.1.1 on
   Mark's photos: blue / sky hue medians -0.005 / -0.012 deg (K25), -0.017 / -0.065 (K64), chroma x1.0005 or less; no
   photo has 5 % of its pixels changed by more than 2 (largest 0.1 %) - purples are rare, so the change is local.
   Variants 275/305, 270/300 and 260/290 were compared (private purple_fix 0.1). Descriptions updated. Rebuilt: both
   profiles (new internal IDs), their sRGB / Display P3 / ProPhoto LUTs, recipes KC 1974-2010 K25 / K64 Slide and KC
   1970s Gallery Print K25 / K64. Guide 1.64 (make_guide 1.63 kept): the K25 / K64 blues paragraph.
 * NEW preset KC Film Sharpness (src/make_presets.py 1.40, 1.39 kept): a mask over every tone (Luminance Range 0-1,
   written from the Lightroom-saved grain-mask template) with Sharpness -51. Mark's exports of the sharpness chart
   (two rounds, 2026-12-11/12): mask Sharpness 0 to -50 only removes Lightroom's sharpening (S40 + mask -50 = 1.000 at every
   period); below -50 it blurs by a fixed number of pixels, identical on 12 / 24 / 42 MP canvases; -51 = 0.40 / 0.60 /
   0.80 / 0.88 / 0.92 at 3 / 4 / 6 / 8 / 10 px. Fitted to Kodak's E-55 MTF with a 35 mm frame across a 24 MP file (no
   anti-aliasing filter), film / modeled sensor: K25 mask -51 rms error x1.074, K64 x1.148 (Lightroom's default sharpening
   x2.02 / x2.16); 12-16 MP files fit -50, 42 MP -52 (in the description). Tested by Mark as "KC Film Sharpness test":
   "works well with the grain preset to give a film-ish appearance". The mask's sync IDs are fixed, so the preset and the
   recipes that include it share one mask (Mark: two presets with the same mask ID "do not stack"). Recipes KC
   1974-2010 K25 Slide and KC 1974-2010 K64 Slide include it (src/make_recipes.py 1.30, 1.29 kept; Mark: "add it to the
   k25/k64 recipes only for now" - Kodak's MTF data are for Kodachrome 25 / 64 only); same internal IDs. KC Reset All's
   description names the mask (same ID). Guide 1.65 (1.64 kept): Presets row, the K25 / K64 recipe rows, KC Reset All
   row, the mask tip, and the Principles paragraph "Sharpness" (it said there is no sharpness preset).
 * Release date December 12 (built December 11; held a day for the purple fix and the sharpness preset).
 * check.py 1g: the darks change only the darks (grays and L >= .55 unchanged, gain 1-2, hue and lightness kept inside
   the space); tools/fit_darks.py --check when colour-science is installed.
 * Guide 1.63 (1.62 kept): 1955-1973 profile row, KC Classic Slide / KC Old Lens rows, the pieces paragraph, the LUT
   "by hand" line, Principles "Darks keep their color" and "Sharpness". 13 pages.
 * Compared file by file with the kodachrome-v2.1.1 release: changed only the 1955-1973 profile and its three LUTs, KC
   Classic Slide and KC Old Lens (settings), the recipes above (settings / embedded profile), the guide, README.txt;
   every other preset and recipe differs only in the version stamp and generator label; all preset and recipe IDs kept.
 * Tested and not changed (private research, 2026-12-09/11): old Kodachrome's and Kodachrome II's dyes (traced from
   Caulfield 1964) - dye differences explain part of the 1962 step, no new profile; color toward white - profiles
   follow Kodak's shoulder; grays - Kodak's own gray scale is within about one just-noticeable step of neutral; color
   separation - no 1939-1954 change (an apparent green compression was a measurement artifact); K25 / K64 orange-yellow
   hue range narrower than Kodak's data, about half of it the film's (archives), the rest below visibility. Undecided:
   K25 / K64 cyan-teal hue range (Mark's test photos have too little cyan-teal).
```

## 2.1.1 (December 8, 2026)

```
 * Released instead of 2.2 (below): the 2.2 build added a 1962-1973 KC Slide for Kodachrome II / X; it was withdrawn
   before release and merged back into 1955-1973 KC Slide, which is restored exactly as in 2.1 (same file names,
   tables, LUTs and internal ID - byte-identical to 2.1). Why: after two of Mark's reviews of the test profile -
   "62-73 suddenly skies get really desaturated" / "there's a difference between lighter, truer and just faded" (its
   skies set to a camera's saturation) and "a rather jarring shift in some reds that moves it from red to magenta ...
   I consider it suspect" (the red hue band dropped, private candidate) - what was left differed from 1955-1973 less
   than K25 differs from K64: 0.0 % / 7.2 % of pixels past 2 (Oklab x100) on the typical / most affected test photo,
   against 0.1 % / 19.9 % for K25 vs K64. Mark's condition was "as long as it's still distinct enough to support a
   separate profile"; it was not, so he chose 2.1.1. Most of Cushman's 1962 sky step was the whole scan getting
   lighter (chroma x0.82 with sky lightness relative to the frame x1.00), not a different sky color.
 * Scripts: make_middle_tables 1.2 writes 1955-1973 again (1.1 kept); make_k2_tables 1.2 retired - exits without
   writing, not called by build or check (1.1, 1.0 kept); check.py 1f (the 1962-1973 tables) removed; make_recipes
   1.28 = 1.26's ten recipes (1.27 kept); profiles.json: the 1955-1973 entry as in 2.1, 1962-1973 removed.
 * K25 and K64 (src/kodak_model.py 1.2, 1.1 kept; tables rebuilt, new internal IDs), as in the 2.2 build below:
   (a) blues and skies 14.09 deg toward cyan, both films (Margolies: blue / sky hue unchanged from Kodachrome II,
   1972-73, to Kodachrome 25; Kodak's data had K25 +12.7 / +11.1 deg from Cushman's Kodachrome II blues as built into
   the 1962-1973 tables); (b) greens' saturation x0.822 / x0.837 (K64 / K25; were x0.869 / x0.885); (c) the deepest
   shadows follow each film's own E-55 curve below Lightroom input 0.10, blending in by 0.20. Profile descriptions
   updated ("2.1.1"). Rebuilt with it: K25 / K64 profiles, LUTs (sRGB, Display P3, ProPhoto) and the recipes KC
   1974-2010 K25 / K64 Slide and KC 1970s Gallery Print K25 / K64.
 * Guide 1.62 (1.61, 1.60, 1.59 kept): built from 1.58 (the 2.1.1 text below) with 1.60's K25 / K64 changes (profile
   table row, shadows sentence, greens numbers, paragraph "Blues kept Kodachrome II's hue") and a FAQ answer on why
   Kodachrome II / X have no profile of their own. The 1.59-1.61 Kodachrome II and X section is not carried over
   (its findings are in the FAQ answer and the 2.2 record below). 13 pages (2.1: 12).
 * Version stamps 2.1.1: every preset and recipe description ends "Version 2.1.1." (make_presets 1.38, 1.37 kept;
   settings and internal IDs unchanged).
 * Compared file by file with the kodachrome-v2.1 release: 1955-1973 KC Slide profile and its three LUTs, and the
   1939-1954 / 1938-1951 profiles and LUTs, byte-identical; presets and the non-K25 / K64 recipes differ only in the
   version stamp and generator label.
 * Also in 2.1.1 (prepared December 6 as 2.1.1, then folded into the 2.2 build, now released here):
   - FIX 1974-2010 KC Slide K25: its whites never reached white - the brightest tones stopped at a light gray (0.953
   encoded, 243 of 255 in an 8-bit file; K64 and 1955-1973 reach 0.990). Cause: Kodachrome 25's clear film saturates
   just below Lightroom's white, and the step that maps the film's grays onto the reference tone kept the first point
   of that flat stretch instead of the last, so everything brighter took the gray where it starts. src/kodak_model.py
   1.1 (1.0 kept): a flat stretch at the top goes to white, at the bottom to black. 272 of 35,937 table points change,
   all highlights (largest 2.9 Oklab x100); the K64 tables are identical. Found in a tone check against Kodak's
   E-55 curves (2026-12-06).
   - Rebuilt with it: the K25 profile (new internal ID, as every Kodachrome table change), the K25 LUTs (sRGB, Display
   P3, ProPhoto) and the recipes KC 1974-2010 K25 Slide and KC 1970s Gallery Print K25.
   - check.py 1e: every table must reach black and white (the 2.0 / 2.1 K25 table fails it).
   - Version stamps: every preset and recipe description ends "Version 2.1.1." (make_presets 1.36; settings and internal
   IDs unchanged); guide 1.57, subtitle only.
   - Guide 1.58: quick start step 2 offers two white balances (Mark): neutral grays for pleasing results, or Lightroom's
   Daylight setting (5500 K, Tint +10) for authentic ones - Kodachrome was daylight film and could not be rebalanced.
   The "Not included" line now says Lightroom's Daylight setting does what a Daylight preset would (it said such a
   preset read as a wrong white balance).
```

## 2.2 (December 8, 2026, built but NOT released - withdrawn; see 2.1.1)

```
 * NEW profile 1962-1973 KC Slide (Kodachrome II, 1961, and Kodachrome-X, 1962). The 1962 reviews (Modern Photography,
   "35mm Daylight Kodachrome-X"; P. Leonian, "Introducing Kodachrome X") describe lighter, more normal skies, pinker
   faces, neutral shade and blacks; inside Indiana University's Cushman slides, 1955-61 -> 1962-69: blues C/L x0.731
   [0.682, 0.779], hue -4.7 deg; skies x0.740, -4.5 deg; reds hue -8.6 deg; skin C/L x0.905 - each also in his
   California slides alone. The former 1955-1973 KC Slide matches his 1955-61 slides (its step from 1939-1954 equals
   the archive's step to 1955-61, not to 1962-69), so the new profile = 1955-1961 + those changes as Oklab hue bands,
   fitted so Mark's 53 test photos reach the archive's numbers (src/make_k2_tables.py 1.0; check.py 1f). Grays, greens,
   yellows, black and white unchanged. Mark on the test profile: "I very much like the new profile."
 * 1955-1973 KC Slide renamed 1955-1961 KC Slide (tables identical, same internal ID; files renamed;
   make_middle_tables 1.1, 1.0 kept).
 * Recipes (make_recipes 1.27, 1.26 kept): KC 1955-1973 Slide -> KC 1955-1961 Slide; NEW KC 1962-1973 Slide; KC
   1960s-70s Lab Print moves to 1962-1973. Eleven recipes.
 * Guide 1.59 (1.58 kept): six profiles, recipe rows, "almost identical" note (1955-1961, K25, K64; 1962-1973 the
   exception), FAQ and Eras rewritten, new Part 2 section "Kodachrome II and X", sources.
 * K25 and K64 (src/kodak_model.py 1.2, 1.1 kept; tables rebuilt, new internal IDs): (a) blues and skies 14.09 deg
   toward cyan, both films. In the Library of Congress Margolies slides (one photographer, ASA 25 Kodachrome throughout,
   one scanning) blue / sky hue from Kodachrome II (1972-73, all 20 slides) to Kodachrome 25: +0.1 / +0.9 deg (1975-77,
   440 slides), +1.7 / +4.7 (1978-85); Kodak's data put K25 +12.7 / +11.1 deg from 1962-1973 KC Slide on the test
   photos (that step rejected: p .002 sky, < .001 blue; slides cluster in three shoots). Fitted so K25's blue hue is
   1962-1973's +0.9; achieved +1.4 / +0.7 (sky). K64 takes the same turn (its own fit closed the K25 / K64 gap by only
   1-2 deg). Saturation not comparable in that archive (all colors move together between trips); reds unchanged.
   Mark on the evidence: "Kodak's curves burned us before on greens". (b) Greens' saturation x0.822 / x0.837 (K64 /
   K25; were x0.869 / x0.885): green C/L on the test photos .155 -> .148, the archives' level by the archive's measure.
   (c) Deepest shadows follow each film's own E-55 curve below Lightroom input 0.10, blending into the reference tone
   by 0.20 (solid black about 5 stops under middle gray); midtones, highlights, black and white unchanged. (b) and (c)
   were tested in 2.0-2.1 work and judged invisible (held until a visible change to these profiles, methodology 11);
   (a) passed the visibility gate in the borderline zone (top photo 17 % of pixels past 2), previews and test profiles
   ("KC K25 / K64 blue test") went to Mark first. Grays neutral; the most saturated blues lose some chroma at the
   display gamut's edge.
 * Rebuilt with it: K25 / K64 profiles, LUTs (sRGB, Display P3, ProPhoto) and the recipes KC 1974-2010 K25 / K64 Slide
   and KC 1970s Gallery Print K25 / K64; profile descriptions updated.
 * Guide 1.60 (1.59 kept): K25 / K64 section (blues paragraph, greens numbers, shadows), Kodachrome II and X section
   (what carried into K25 / K64), profile table row. 14 pages (were 13); READMEs updated.
 * 1962-1973 KC Slide: blues and skies at a camera's saturation, hue shift kept (src/make_k2_tables.py 1.1, 1.0
   kept; BLUE_F 0.617263 -> 0.950923, BLUE_DH +1.128073 -> -4.914871; tables rebuilt, new internal ID). Mark: "62-73
   suddenly skies get really desaturated compared to the era before and after" / "there's a difference between lighter,
   truer and just faded". Measured: Cushman's 1962 sky step is chroma x0.82 [0.76, 0.89] with sky lightness relative
   to the frame unchanged (x1.00) - the whole scan got lighter, which lowers C/L (x0.74) without changing the color;
   and 1955-1961's skies / blues sit at x1.04 / x1.02 of Lightroom's default on the test photos, so the full ratio put
   1962-1973 at x0.74 / x0.76 of the camera. Now sky C/L x1.005, blue x0.992 of the default, blue hue -4.73 deg from
   1955-1961; reds, skin, grays unchanged. Visibility check: 45 % of pixels past 2 in the most affected test photo;
   previews to Mark first. K25 / K64 vs the new 1962-1973: sky C/L x1.00 / x0.97, blue hue +3.4 / -1.5 deg (inside the
   Margolies range +0.1 to +4.7; K25 / K64 not refitted).
 * Rebuilt with it: 1962-1973 LUTs (sRGB, Display P3, ProPhoto) and the recipes KC 1962-1973 Slide and KC 1960s-70s Lab
   Print. Guide 1.61 (1.60 kept): profile table row, "almost identical" note, FAQ, Kodachrome II and X section ("Lighter
   and truer, not faded").
 * Version stamps 2.2 (make_presets 1.37, 1.36 kept). The December 6 2.1.1 items were folded in; they ship in 2.1.1 above.
```

## 2.1 (December 5, 2026)

```
 * NEW preset KC Fill Flash (Mark's preset, reviewed and tested with him): a mask of Lightroom's Depth Range (the
   nearest part of each photo's depth) intersected with a large feathered radial, with Exposure +0.77 and Shadows +85
   and no color change. Light model: a flash u stops under the ambient light adds Exposure log2(1 + 2^-u) where the
   sun already falls and lifts shaded parts of the subject more; Mark chose u = 0.5 from test presets at 2, 1.5, 1 and
   0.5 stops (2 was "overly subtle"). Shadows +85 judged by eye, not measured. Neutral: flash on daylight film. Changes
   from Mark's original: Exposure +1.00 at mask Amount 133 and a warm Temperature +20 replaced by the above; radial
   centered and pulled inside the frame, 2 % from each edge (Mark: "the outer handles should sit within the frame
   when possible"); name "KC Fill Flash" (was "KC Flash Photography"). Written from Mark's Lightroom-saved file
   (src/data/lrc_fill_flash_template.xmp) with only names, IDs, these values and the description replaced.
 * The preset's description, the guide and README.txt say it is a starting point: move or rotate the radial, change
   the depth mask's feathering or widen the radial's feather to suit each photo (Mark).
   Flash power is the Fill Flash mask's Amount slider; the description, guide and README.txt say so (Mark).
 * KC Reset All: description says to delete a KC Grain or KC Fill Flash mask (it named KC Old Lens's old mask);
   settings and internal ID unchanged.
 * Guide 1.56: KC Fill Flash row in the Presets table; KC Reset All row and the mask tip name its mask. Subtitle 2.1.
 * Guide: Quick start reordered (Mark): correct the exposure first with the Exposure slider only and leave the other tone sliders
   (Contrast, Highlights, Shadows, Whites, Blacks) at zero, then set white balance, then pick the profile and the optional presets.
 * Preset review (Mark: "make sure they are normalized and consistent"):
   - KC Grain no longer resets Post-Crop Vignette. Its Lightroom-saved template carried a vignette of 0, so applying it
     cleared any vignette you had set (since 1.18). Settings and internal ID otherwise unchanged.
   - KC Reset All and KC Reset Print have no Amount slider (as TMax100 Reset; a partial reset means nothing).
   - Every preset and recipe description ends "Version 2.1." (as Gold 200's presets), so a preset can be traced to its release.
   - KC Grain's description and the guide give the measured file-size effect (x1.36 on 12 MP, x0.84 on 42 MP) and the
     Amounts that match (15 / 25); one preset for every file size is a choice.
   - KC Classic Slide (the -1/3 stop), KC Old Lens and the print presets' color tweaks are labeled as choices, not film data.
   - KC Grain's mask and the recipes' grain mask are named "Grain highlights" (were "Mask 1" / "<recipe> highlights"), as T-MAX's and Gold 200's grain masks are named by
     role. It stays one mask (grain fades to about half in the brightest tones); the grain-vs-tone curve behind it
     comes from a research script outside the repository, so it was not refitted.
   - Generator labels in the files: make_presets.py 1.35, make_recipes.py 1.26 (they said 1.23 and 1.15).
   - make_recipes 1.26 (1.25 kept). Settings and internal IDs of every preset and recipe unchanged.
 * make_presets 1.35 (1.34 kept), make_guide 1.56 (1.55 kept). Profiles and LUTs byte-identical to 2.0.
```

## 2.0 (December 2, 2026)

```
 * NEW lineup of five profiles. The later Kodachrome is now three profiles instead of one:
   - 1955-1973 KC Slide (Kodachrome, Kodachrome II and X): the color of the former 1956-2010 KC Slide, with foliage
     lightened to the relative lightness the slide archives show (dark greens lifted most; saturation and hue kept).
   - 1974-2010 KC Slide K25 and 1974-2010 KC Slide K64: Kodachrome 25 and 64 rendered from Kodak's published data for
     each film (E-55: spectral sensitivities, characteristic curves, dye spectra; Status A densitometry per ANSI/ISO 5-3)
     with the camera-to-film method of this project's Gold 200 model; tone and grays as 1955-1973; small corrections
     measured against slide archives: greens' saturation x0.87 / x0.89 (K64 / K25), skin saturation x1.20 / x1.27
     (K25's skin hue 7.5 degrees toward pink, to K64's), yellows 9.2 / 11.9 degrees toward orange. K25's more violet
     skies come from Kodak's K25 data and match the Kodachrome 25 slides of the Margolies archive.
   - All three are Display P3 tables; colors past Display P3 are moved to its edge at the same lightness and hue.
     They often look almost identical, because the data say they should.
 * 1939-1955 KC Slide renamed 1939-1954 KC Slide (same profile and internal ID - edited photos keep it).
   1938-1951 KC Sheet unchanged.
 * 1956-2010 KC Slide is no longer included. Photos edited with it keep their look as long as its file stays
   installed - see UPGRADING in README.txt.
 * Recipes (10): KC 1960s-2000s Slide replaced by KC 1955-1973 Slide, KC 1974-2010 K25 Slide and KC 1974-2010 K64 Slide;
   KC 1960s-70s Lab Print now uses 1955-1973; KC 1970s Gallery Print replaced by KC 1970s Gallery Print K25 and K64.
   Every recipe now also includes KC Grain (grain settings and highlight mask; Mark: "let's add grain to all the
   recipes"); otherwise the other recipes show the early profile's new name only.
 * NEW preset KC Grain: grain is back as one optional preset - Kodachrome 64's measured grain (Kodak E-55, RMS 10)
   for files of about 24 MP, Amount 21, Size 14, with the highlight mask; the former KC Grain 24MP of Release 1.32-1.33
   (same settings and internal ID). Kodachrome 25 (RMS 9) is too close to need its own; no 12 / 42 MP versions.
   Barely visible at 100 %, it adds a little analog texture (Mark: "keep it simple"). Other presets unchanged.
 * Guide 1.55 (12 pages): the new profiles, recipes and grain preset; FAQ "Why is the grain so subtle?"; the era section corrected (the mid-1950s change measured in
   1,300 of Cushman's slides is mainly in skies, not greens); a new section on the K25 / K64 profiles; FAQ updated.
 * Build: src/kodak_model.py 1.0, src/make_kodak_tables.py 1.0, src/make_middle_tables.py 1.0, tools/statusa_map.py 1.0
   (Status A density -> dye maps; only the fitted numbers are included, not the standard's table), make_recipes 1.25,
   make_presets 1.34, make_guide 1.55 (earlier versions kept); check.py verifies the new tables reproduce. CREDITS.md updated.
```

## Repository only (November 28, 2026, no release)

```
 * Top-level README: a license line near the top (profiles, presets, LUTs and guides CC BY-NC 4.0; code MIT; GitHub's
   "MIT" label covers the code only). The top-level LICENSE was briefly renamed LICENSE-CODE (ddc3e99) and renamed
   back: GitHub still read it as the repository's license. Shipped files unchanged.
```

## Repository only (November 27, 2026, no release)

```
 * README.md (top level) and kodachrome/README.md: the guide is 10 pages since 1.35 (the intro page); both said 9.
   No shipped file changed.
```

## 1.35 (November 27, 2026)

```
 * Guide 1.51: an introduction page ("Kodachrome: my white whale") at the front and an FAQ at the end of Part 1 (why
   three profiles, why skies differ from online scans, why no grain, other projection times). The same text is in the
   repository's kodachrome/README.md. Profiles, LUTs, presets and recipes unchanged - nothing to reinstall.
 * src/make_guide.py 1.51 (1.50 kept).
```

## 1.34 (November 27, 2026)

```
 * Grain presets removed (KC Grain 12MP / 24MP / 42MP). Kodachrome was famously fine-grained: at its measured strength
   (Kodak E-55) the grain stays below what can be seen at normal viewing sizes - in a visibility test it needed about
   three times that strength to show at a full-screen view - so the presets added nothing. Add Lightroom grain
   yourself if you want a visible texture. KC Reset All still clears grain set by earlier releases.
 * Guide 1.50: no grain row; quick start step 2 and the recipe sentence reworded (an edit from November 24 that
   had not reached the guide). Profiles, LUTs, the other presets and the recipes unchanged.
 * src/make_presets.py 1.33 (1.32 kept), src/make_guide.py 1.50 (1.49 kept).
```

## 1.33 (November 27, 2026)

```
 * Grain: one preset per file size - KC Grain 12MP, 24MP and 42MP, with Kodachrome 64's grain. Kodachrome 25's grain is
   about 11% finer, less than the smallest grain difference people see in a picture (about 15%; Kodak research, Zwick
   1977), so the separate K25 presets are gone. The new presets are the former KC Grain K64 versions, renamed (same
   settings and internal IDs).
 * Recipe KC 1974-2010 K25 removed: without its own grain it was KC 1960s-2000s Slide plus grain. For Kodachrome 25
   slides use KC 1960s-2000s Slide and add the KC Grain preset for your file size.
 * Guide 1.49. Profiles, LUTs, the other presets and recipes unchanged.
 * src/make_presets.py 1.32 (1.31 kept), src/make_recipes.py 1.23 (1.22 kept), src/make_guide.py 1.49 (1.48 kept).
```

## Repository only (November 26, 2026, no release)

```
 * README.md: the trademark notice matches the rest of the repository (Kodak and Kodak Alaris) and names Adobe's
   trademarks. Shipped files unchanged.
```

## 1.32 (November 26, 2026)

```
 * NEW preset KC Projector Fading 20 min (group "Kodachrome (KC)"): fading caused by projection. Projector light fades
   Kodachrome's magenta dye first and most in the lightest areas (Wilhelm 1993, ch. 6, Table 6.3), so light tones turn
   green, pale skies teal and light skin yellow-green while shadows barely change. Default 20 minutes of total
   projection (Wilhelm's limit for critical viewing). The effect is linear in projection time, so the Amount slider sets
   other times: 50 = about 10 minutes, 150 = about 30, 200 = about 40. Color Grading (applied after the profile),
   fitted to Wilhelm's numbers with test exports of a raw photo through 1956-2010 KC Slide (fitted and checked at 1
   hour, shipped at one third). Optional: the profiles still show unfaded slides (fading explains at most a third to a
   half of the teal in pale archive skies and none of the profiles' sky drift, which comes from Kodak's film data).
 * Grain by file size (as T-MAX): KC Grain K64 / K25 now come in 12MP (files up to about 16 MP), 24MP (about 16-33 MP)
   and 42MP (above) versions. Lightroom's grain looks x1.36 stronger at 12 MP and x0.84 at 42 MP than at 24 MP at the
   same setting (T-MAX's measurement of Lightroom), so Amount and the highlight mask's grain are scaled x0.73 / x1.19:
   K64 Amount 15 / 21 / 25, K25 14 / 19 / 23; Size unchanged. The 24MP versions are the previous presets renamed (same
   settings and internal IDs). The old descriptions' rough advice (42 MP ~27 / 24, 12 MP ~14 / 13) is replaced. The K25
   recipe keeps the 24 MP grain (description names KC Grain K25 24MP).
 * KC Reset All also clears the new Color Grading settings.
 * Print presets (KC Gallery Print, KC Type R Print, KC Internegative Print), KC Reset Print and the eight recipes no
   longer set the highlight color-grading wheel or Blending. They only ever set the defaults (hue 0, saturation 0,
   Blending 50), so nothing looks different, but now they leave those controls alone for your own grading and for the
   fading preset. Presets with a removed setting get a new internal ID; settings otherwise identical.
 * Guide 1.48: the fading preset in the Presets table; a Part 2 note on fading. Profiles and LUTs unchanged.
 * src/make_presets.py 1.31 (1.30 kept as src/make_presets_v1.30.py), src/make_guide.py 1.48 (1.47 kept).
 * src/hald_cube.py: American spellings in comments and help text (color, not colour); no code change, version
   stays 1.5.0.
```

## 1.31.2 (November 26, 2026)

```
 * Text only. Wording updates in LICENSING.md and in the guide's section on using the LUTs in other apps, which is
   now shorter and more general; the 1.31.1 entry below matches it. Guide 1.47 (also the new release number).
 * src/hald_cube.py: its usage notes now describe this project's own pipeline (profiles and LUTs written from the
   measured tables), with the HALD commands documented as a general tool for turning your own grade into a LUT.
   No code change; its version stays 1.5.0 because it is written into the wide-color profile.
 * Profiles, LUTs, presets and recipes are byte-identical to 1.31.1 - nothing to reinstall.
```

## 1.31.1 (November 24, 2026)

```
 * Guide 1.46: a warning at the top of the LUT section - results depend on the app. A LUT changes whatever picture the
   app hands it, and every raw editor renders raw files its own way; the LUTs were built on Lightroom's rendering, so
   other apps can give different - sometimes interesting - results. Nothing else changed - nothing to reinstall.
```

## 1.31 (November 24, 2026)

```
 * LUTs in three color spaces. A .cube file cannot say which color space it is in - the app feeds it the document's
   numbers - so each look now comes as sRGB (top of LUTs (cube), also right for Rec.709 video, unchanged), Display P3
   (LUTs (cube)\Display P3, 33 points) and ProPhoto (LUTs (cube)\ProPhoto, 65 points). Use the one that matches the
   document: the sRGB LUT in a ProPhoto document is clearly off. The Display P3 and ProPhoto LUTs of 1956-2010 KC Slide
   carry its wide colors. Accuracy against the profiles: median 0.04-0.06, 99% of pixels under 0.5 (Oklab x100).
 * Guide 1.45: the LUT section says which version to use. Profiles, presets and recipes unchanged.
 * src/lut_spaces.py 1.1 (new); build.py and check.py extended (check.py compares the computed LUTs by value).
```

## 1.30.3 (November 24, 2026)

```
 * Guide 1.44: cleaner layout (contents list with page numbers, numbered quick start, indented bullets, headings kept
   with their text) and a new section "Using the LUTs in other apps": what the LUTs expect (a neutral sRGB rendering,
   correct white balance, lens correction first), how to apply them in Photoshop, Affinity Photo, raw editors and video
   tools, and what they leave out. 9 pages. Profiles, presets, recipes and LUTs unchanged - nothing to reinstall.
```

## 1.30.2 (November 24, 2026)

```
 * Guide 1.43: quick start corrected - set the white balance so that grays are neutral (the profiles assume a properly
   balanced slide); there is no need to choose Adobe Standard first, Lightroom sets the base rendering when you pick a
   Kodachrome profile. Nothing else changed - nothing to reinstall.
```

## 1.30.1 (November 24, 2026)

```
 * Guide 1.42 reorganized into two parts. Part 1 "Using it": quick start, how profile / presets / recipes fit
   together, profiles, presets, era recipes, print presets, tips and known limits. Part 2 "Background": Kodachrome
   history, how the profiles were made, printing in depth, sources. The text is the same, moved; new are the headings
   and one short "how the pieces fit together" paragraph. 8 pages.
 * Profiles, presets, recipes and LUTs are unchanged - nothing to reinstall.
 * README: "see guide page 5" -> "see the guide's Era recipes section" (page numbers moved).
```

## 1.30 (November 23, 2026)

```
 * Wide color: 1956-2010 KC Slide is now a Display P3 table. Inside sRGB it renders as before (differences far below
   what the eye can see); colors that reach the edge of sRGB may go further, as far as Kodak's own Kodachrome data
   reach (the Q-60 K3 target made on the film and our film model built from Kodak's datasheets), never past Display P3.
   On typical photos this is a fraction of a percent of the pixels (painted metal, flowers, signs) and shows only on
   wide-gamut displays and in Display P3 / ProPhoto exports. 1939-1955 KC Slide and 1938-1951 KC Sheet stay sRGB (no
   measurements of the earlier dyes) and are unchanged.
 * The four recipes built on 1956-2010 KC Slide regenerated (they embed the profile); settings unchanged. Presets and
   LUTs unchanged.
 * Guide 1.41: "Wide color" paragraph; LUT note: the LUTs are sRGB and other apps must correct lens vignetting first.
 * hald_cube.py 1.5.0: RGB-table color space (primaries / gamma, DNG SDK codes); sRGB files unchanged byte for byte.
```

## 1.29.1 (November 23, 2026)

```
 * Licensing and credit, wording only. Profile tables, UUIDs, LUT values, presets and recipes are unchanged - no
   reinstall needed; the look is identical.
 * License (Mark, matching the T-MAX project): build code MIT (LICENSE); profiles, presets, recipes, LUTs, tables and
   the guide CC BY-NC 4.0 (LICENSE-CONTENT, official text). LICENSING.md explains the split. Replaces the draft that
   proposed CC BY 4.0, which would have allowed resale. All three files now ship in release/.
 * Profiles: descriptions start "Inspired by Kodak Kodachrome film."; copyright line "(c) 2026 Mark Rouleau. Profiles
   licensed CC BY-NC 4.0" (presets and recipes leave the field empty, as in T-MAX). LUT headers carry the same line and
   the trademark notice.
 * Guide 1.40: subtitle "Inspired by Kodak Kodachrome film"; trademark notice and license line after Sources. Still 7
   pages; no other text changed.
 * check.py: .xmp files are compared by content (decoded tables value for value, all other text exactly) instead of
   byte for byte. The byte comparison failed on machines whose zlib (e.g. zlib-ng) compresses the same table
   differently, although nothing had changed. It now also checks that the license files ship in release/.
 * tools/compare_release.py: the check used for this release (only wording may differ from 1.29).
 * src/hald_cube.py 1.4.1: optional copyright (profiles) and comment lines (LUTs); notice.py holds the shared wording.
```

## 1.29 (November 22, 2026)

```
 * Deeper reds: strong reds in 1939-1955 KC Slide and 1956-2010 KC Slide are darker at the same saturation and hue (Oklab
   lightness -0.01 / -0.03). Releases 1.11 and 1.19 had left them lighter than the camera records them; Kodak's film data,
   the Spektrafilm model and red-against-white on flags and stop signs in slides all render them darker. Saturation is
   unchanged (a version cut to the pooled archive average was tested and looked washed out). Lips, skin, pink / brick reds
   and every other color are unchanged. 1938-1951 KC Sheet is unchanged (its reds were already there).
 * Recipes regenerated (they embed the profiles); settings unchanged. Presets unchanged.
 * Guide 1.39: new paragraph "Reds a little deeper".
```

## 1.28.1 (November 22, 2026)

```
 * Wording only: the guide and the descriptions of 1939-1955 KC Slide and 1938-1951 KC Sheet now refer to "a private
   collection of family slides"; guide 1.38 (also: "Known limits" no longer describes the KC Old Lens mask removed in
   1.28; revision history now CHANGELOG.md). Profile tables, LUTs, presets and recipes unchanged - no reinstall needed.
```

## 1.28 (November 22, 2026)

```
 * KC Old Lens: adds Effects > Glow (Diffusion, Amount 30, Range 25, Spread 75, Warmth 0) - the soft veiling glow of an
   uncoated 1940s lens around bright areas. Needs Lightroom Classic 16.
 * KC Old Lens no longer uses a mask: it sets Texture +5 and Clarity 0 (= KC Classic Slide minus 5). Apply it AFTER
   KC Classic Slide. KC Reset All now removes it completely, glow included.
 * Recipes: KC 1940s Slide carries the glow and the new Old Lens settings; the other seven set Glow to 0, so switching
   recipes clears it. Profiles unchanged (same as 1.27 / 1.27.1). Other presets unchanged.
 * Guide 1.37: KC Old Lens and KC Reset All rows, how-to step 3, recipe note.
 * KC Old Lens, KC Reset All and the eight recipes now need Lightroom Classic 16 (they carry Glow settings); the other
   presets are unchanged.
```

## 1.27.1 (November 22, 2026)

```
 * Recipe descriptions and the guide's recipe table showed the profile names with their last letter cut off.
   Fixed. Profiles, presets and recipe settings are unchanged - if you installed 1.27, just
   re-import the eight recipes and replace the guide.
```

## 1.27 (November 21, 2026)

```
 * THREE PROFILES INSTEAD OF SIX: 1939-1955 KC Slide, 1938-1951 KC Sheet, 1956-2010 KC Slide (group still "Kodachrome").
   The v.1 / v.2 pairs are retired.
 * Skies now behave like the film: a blue sky drifts toward teal as it gets brighter (more exposure) and leans slightly
   violet when darker (Kodak's film data; 2,463 Cushman slides). Typical skies keep their v.1 color.
 * Oranges and yellows turn more golden when lighter and redder when darker, as on Cushman's slides (confirmed by the
   Spektrafilm Kodachrome 64 model). Reds, greens and grays are unchanged (blues change only as
   described for skies); lip color and skin saturation unchanged.
   (A foliage shift was tested and dropped - harsh sunlit / shade edges, weak evidence.)
 * Presets byte-identical to 1.26 (the Old Lens glow is on hold). Recipes: same names and settings, pointing to the
   new profiles.
 * Guide 1.35: new profile table, sky / warm-color section, "about 1953-57 may suit either profile".
```

## 1.26 (November 17, 2026)

```
 * PROFILE NAMES (your request): "Kodachrome" shortened to "KC" and the dates normalized. The group is still
   "Kodachrome".
     1939-1950s Kodachrome Slide v.1/v.2  ->  1939-1955 KC Slide v.1/v.2
     1938-1951 Kodachrome Sheet v.1/v.2   ->  1938-1951 KC Sheet v.1/v.2   (dates unchanged)
     1960-2010 Kodachrome Slide v.1/v.2   ->  1956-2010 KC Slide v.1/v.2   (table byte-identical to 1.25)
   Why 1955: Kodak's K-11 process arrived in 1955. Cushman's slides show greens about 5 % richer from the mid 1950s
   on, but there are too few rolls per year to confirm the exact year, so 1954-57 slides may suit either profile.
 * Skin E in the four early profiles (replaces 1.25's skin C). The early fit stretched small differences in warm
   colors (that caused the red stripe beside the nose); warm-color saturation now follows the camera in proportion,
   with face skin at the level measured on early slides (same as 1.25). Portrait stripe: x1.42 of skin, as in 1.24 and
   below 1.25. Stop sign and jacket are 2-7 % stronger than 1.24; lips stay within the slide range (worst lip hue shift
   about 2 degrees); grays, lightness and all non-warm colors unchanged.
 * Presets byte-identical to 1.25. Recipes: same names and settings, pointing to the new profile names; the four
   early ones carry the new table.
 * Guide 1.34: new names throughout, 1955 explained, skin paragraph and era comparison numbers updated.
```

## 1.25 (November 16, 2026)

```
 * The four early profiles (1939-1950s Kodachrome Slide v.1 / v.2, 1938-1951 Kodachrome Sheet v.1 / v.2): skin is
   paler, matching skin measured on faces in early slides (it was about a third richer). Light skin-like colors go with
   it: pink and salmon fabric, blond and light-brown hair, tan and light wood lose some saturation (about 10-15 %).
   Darker and vivid reds, the red hue, lightness, grays and all other colors are unchanged. Lips come out a little paler.
 * The two 1960-2010 profiles and all nine presets are byte-identical to 1.24. Recipes regenerated: the four built on
   an early profile carry the new table, the other four are byte-identical.
 * Guide 1.33: the era section's skin sentence is corrected (1.24's guide said the early skin had been checked against
   the slides; it was a third too rich) and the era comparison numbers are updated.
```

## 1.24 (November 15, 2026)

```
 * The four early profiles (1939-1950s Kodachrome Slide v.1 / v.2, 1938-1951 Kodachrome Sheet v.1 / v.2): muted reds -
   browns, brick, earth, flushed skin - are up to 17 % less saturated, which brings them to within a few percent of the
   1960-2010 profile. Vivid reds (signs, flags, a red jacket), the red hue, lightness, grays and every other color are
   unchanged. Lips and flushed cheeks come out slightly paler.
 * The two 1960-2010 profiles and all nine presets are byte-identical to 1.23. Recipes regenerated: the four built on
   an early profile carry the new table, the other four are byte-identical.
 * Guide 1.32: the era section is corrected (1.23's guide wrongly called the difference in reds between the eras a
   choice about vivid reds; it sat in muted reds and came from the fit) and mentions the ColorChecker-on-K64 check.
```

## 1.23 (November 15, 2026)

```
 * Guide only (1.31, now 7 pages): the section on the two eras is rewritten - why there are two profiles, how the two
   looks differ (measured), which of those differences the slides support, and why the film probably changed (marked
   as conjecture). The old text wrongly said reds are stronger after 1960; in the profiles reds and skin tones are
   stronger in 1939-1950s, and the guide now says that this is a choice, not a measured change in the film.
 * Every profile, LUT, preset and recipe is byte-identical to 1.22.
```

## 1.22 (November 15, 2026)

```
 * KC Gallery Print: the slight yellow tint in the paper white is removed (highlight color grade hue 50 / saturation 3
   -> 0 / 0). It is not known whether the prints' paper was off-white when new or has yellowed with age. Whites are
   now neutral. Tone curve and saturation +5 are unchanged; blue saturation stays 0 as in 1.21.
 * Recipe KC 1970s Gallery Print carries the same change. The other seven recipes, the other eight presets, all
   profiles and LUTs are byte-identical to 1.21.
 * Guide 1.30.
```

## 1.21 (November 15, 2026)

```
 * KC Gallery Print no longer reduces blue saturation (was -15, now 0): skies and other blues in the print now match
   the slide. The cut came from museum dye transfers only and from comparing different subjects; Cibachromes did not
   show it. Tone curve, saturation +5 and the slightly warm paper white are unchanged.
 * Recipe KC 1970s Gallery Print carries the same change. The other seven recipes, the other eight presets, all
   profiles and LUTs are byte-identical to 1.20.
 * Guide 1.29: wording corrected (it had said the blue difference held for both print types).
```

## 1.20 (November 15, 2026)

```
 * KC Gallery Print: description only. It now says what it is - a generic exhibition-print look fitted to museum print
   scans, not a measured Ilfochrome (Cibachrome). Its curve, settings and look are unchanged.
 * Guide 1.28: the same clarification, with what Ilford's Ilfochrome data showed.
 * Profiles, LUTs, the other eight presets and all recipes are byte-identical to 1.19.
```

## 1.19 (November 15, 2026)

```
 * All six profiles: saturated crimson (bluish) reds - a red fleece jacket, a flag - no longer turn toward magenta and
   come out slightly lighter and richer. They move up to 6 degrees toward scarlet; reds that are already scarlet do not
   move, so nothing turns orange. Lips and skin are unchanged (checked on every face in the test photos). Everything
   outside the red hues, the gray scale and the shadow toe of 1.18 are unchanged.
 * In the 1939-1950s and 1938-1951 profiles the same reds stay a little denser than in 1960-2010 (their tone is denser).
 * Presets: all nine identical to 1.18. Recipes regenerated (they embed the updated profiles).
 * Guide 1.27: paragraph "Crimson reds stay red".
```

## 1.18 (November 15, 2026)

```
 * The shadow lift of Releases 1.16 / 1.17 is withdrawn: it left a flat, low-contrast step just above black.
 * 1960-2010 Kodachrome Slide v.1 / v.2: the shadow toe now follows Kodak's published Kodachrome 64 curve smoothly
   down to pure black (dense, film-like shadows; contrast falls gradually toward black). Midtones, highlights, vivid
   reds and vivid greens are as in 1.17.
 * 1939-1950s Kodachrome Slide v.1 / v.2 and 1938-1951 Kodachrome Sheet v.1 / v.2: back to the Release 1.15 tone
   (the color tables are identical to 1.15).
 * Presets: all nine are identical to Release 1.15 (the three print curves return to their 1.15 values).
   Prints from the 1960-2010 profiles have slightly deeper shadows than in 1.15, following the slide.
 * Recipes regenerated (the four built on a 1960-2010 profile embed the new table; the other four equal 1.15).
 * Guide 1.26: shadow note rewritten.
 Shadows are heavier than in 1.16 / 1.17. For more open shadows on a photo, use Lightroom's Shadows slider.
```

## 1.17 (November 14, 2026)

```
 * 1960-2010 Kodachrome Slide v.1 / v.2: vivid greens restored (sunlit grass and foliage are richer; typical greens,
   green hue and lightness, and every other color are unchanged). Based on two samples of post-1961 Kodachrome scans.
 * The four 1939-1950s / 1938-1951 profiles and all nine presets are identical to 1.16.
 * Recipes: the four built on a 1960-2010 profile (KC 1960s-2000s Slide, KC 1960s-70s Lab Print, KC 1970s Gallery
   Print, KC 1974-2010 K25) embed the updated profile; the other four are identical to 1.16.
 * Guide 1.25: note on greens rewritten.
```

## 1.16 (November 14, 2026)

```
 * Shadows opened in all six profiles: dark tones are lighter, as slide scans show them; the black point, midtones,
   highlights, hue and saturation are unchanged. (Kodak's curve gives denser shadows than any scan shows.)
 * Print presets: the three print curves were recomputed so prints look as in 1.15 on the opened profiles (within
   about one just-noticeable step; a little more in the deepest shadows of KC Gallery Print on 1960-2010).
   The other six presets are unchanged.
 * Recipes: same eight; they embed the updated profiles and print curves.
 * Greens: checked again and left as they are (they match the slides). Guide 1.24.
```

## 1.15 (November 14, 2026)

```
 * Profiles RENAMED, colors unchanged (same tables, same internal IDs): "Slide 1" -> "Slide v.1", "Slide 2" ->
   "Slide v.2", "Sheet 1" -> "Sheet v.1", "Sheet 2" -> "Sheet v.2" (all three eras), to show they are variations.
 * Recipes: same eight, same settings; only the embedded profile name changed. Presets: unchanged.
 * Guide 1.23: new names.
```

## 1.14.2 (November 14, 2026)

```
 * Guide 1.22 only: the K3 note is made exact - in yellows and greens the profiles sit below Kodak's limit, in blues
   and violets they pass it in places as the slides do; only vivid reds were held below the slides. From 1.14 or
   1.14.1: replace Kodachrome_for_Lightroom_Guide.pdf; nothing to reinstall in Lightroom.
```

## 1.14.1 (November 14, 2026)

```
 * Guide 1.21 only: the note on Kodak's K3 gamut data is corrected. Real slides pass that data's edge in several
   hues, not only reds; the limit just never held the profiles back anywhere else. Profiles, presets, recipes
   unchanged. From 1.14: replace Kodachrome_for_Lightroom_Guide.pdf; nothing to reinstall in Lightroom.
```

## 1.14 (November 14, 2026)

```
 * Vivid reds: in all six profiles the most vivid reds can now go further than Kodak's K3 target limit, as they do
   in real slides (1939-1950s / 1938-1951 x1.25, from copies of slides from a private family collection; 1960-2010 x1.15, from the Margolies and
   Cushman 1956-61 archives). Only the most vivid reds change (about 5% of red pixels); ordinary reds, skin,
   sunsets and every other color are unchanged. Profile names are unchanged.
 * Recipes: same eight, same settings; they embed the updated profiles. Presets: unchanged.
 * Guide 1.20: new note on reds, corrected note on the copies of slides from a private family collection.
```

## 1.13 (November 13, 2026)

```
 * Profiles RENAMED, colors unchanged (same tables, same internal IDs):
      1939-1950s Kodachrome Std    -> 1939-1950s Kodachrome Slide 1
      1939-1950s Kodachrome Teal   -> 1939-1950s Kodachrome Slide 2
      1939-1950s Kodachrome Dense  -> 1938-1951 Kodachrome Sheet 1   (named for the film it emulates)
      1960-2010 Kodachrome Slide   -> 1960-2010 Kodachrome Slide 1
      1960-2010 Kodachrome Teal    -> 1960-2010 Kodachrome Slide 2
 * NEW: 1938-1951 Kodachrome Sheet 2 = Sheet 1 with the pale-sky variation (the "Dense Teal test" you approved).
 * Reds: tested against classic-era flags and left as they were (kept vivid by choice; see the guide).
 * Recipes: same eight and same settings; only the embedded profile name changed. Presets: unchanged.
 * Guide 1.19 (new names, Sheet 2, a note on reds). Hue reversals: none in any profile.
```

## 1.12 (November 12, 2026)

```
 * Profiles Std / Dense / Slide = the v27 versions you tested: wherever the slide archives agree, the measured
   signatures (sky hue, foliage saturation and lightness, face saturation) are set to the median archive instead of
   whatever the statistical fit gave (the fit was shown to deliver only about a third of real hue differences).
   Visible: greens darker, skies a touch more violet, faces slightly richer.
 * NEW: 1939-1950s Kodachrome Teal and 1960-2010 Kodachrome Teal = the Teal tests you approved. In 27-63% of the
   archive slides the lighter parts of the sky turn teal (-7 deg at mid lightness to -32 deg near white) while deep
   skies stay blue; all five archives agree. Cause unknown, so it is its own profile; grays stay neutral.
 * Print presets: curves refitted for the order in which Lightroom really applies them (Point Curve, Color Mixer and
   Saturation BEFORE the profile, Color Grading after - measured with your test exports). Type R's and the
   Internegative's lifted print blacks now actually appear. KC Gallery Print's slight highlight warmth now applies
   (it was written under setting names Lightroom ignores), and the reset presets now clear it.
 * Recipes: same eight, re-embedded with the new profiles and print curves. Teal profiles are not in recipes.
 * Hue reversals: none in any profile. Guide 1.18.
```

## 1.11 (November 11, 2026)

```
 * All three profiles refitted. Color now comes from 161 of your photos (12 cameras) against every slide archive of
   the era, each archive's scan cast removed. Every hand-set color adjustment was removed unless a like-for-like
   measurement on the slides (skies, foliage, faces) supported it. Two adjustments remain: foliage saturation x0.70,
   and even saturation across the blues.
 * What you will see: skies no longer pulled toward cyan (about 3-4 degrees more violet-blue than before on deep
   skies); deep blues stay blue instead of turning cyan; grass and teals more muted; reds slightly less crimson;
   1939-1950s yellows and magentas no longer shifted by 10 degrees. Tone (grays) is unchanged.
 * 1939-1950s Std / Dense: color fitted to Library of Congress FSA/OWI and Indiana University Cushman 1946-55 slides.
   Slides from the private family collection are camera scans whose blues follow the scanning camera, so they are used for skin tones only.
 * 1939-41 Kodachrome Early and the recipe KC 1939-41 Slide are REMOVED: the early cyan sky was an overall cast of the
   surviving slides, and nothing left after removing it can be attributed to the film. Use 1939-1950s Kodachrome Std /
   KC 1940s Slide.
 * The profile simulation was checked against a Lightroom export for the first time (they agree).
 * Hue reversals: none in any profile. Presets identical to 1.10. Guide 1.17.
 (1.10: KC Gallery Print. 1.9: Kodak Data extras removed. 1.8: scan casts removed.)
```

## 1.10 (November 11, 2026)

```
 * KC Dye Transfer Print, KC Dye Transfer Rich, KC Cibachrome and KC Cibachrome Masked are replaced by one preset,
   KC Gallery Print: what a professional printer would have made from the slide. Real dye transfers and Cibachromes
   differ mainly in shadow depth, and separate presets fitted to each differed too little to be worth choosing
   between. Tone curve fitted to 203 museum prints (161 dye transfers, 42 Cibachromes), between the two; blues -15;
   slightly warm paper white.
 * Recipe KC 1970s Gallery Print uses KC Gallery Print. KC Reset Print / KC Reset All still clear the old presets.
 * Guide 1.16. Profiles and all other presets and recipes identical to 1.9.
 (1.9: Kodak Data extras removed. 1.8: scan casts removed, skies reshaped. 1.7: Cibachrome Masked blacks.)
```

## 1.9 (November 10, 2026)

```
 * Removed: the four Kodak Data extras (K25 / K64, Neutral / Crossover). Built from Kodak's data sheets alone, they did
   not look like Kodachrome, and neither of two attempted fixes (modeled layer interactions; spectra from measured
   real surfaces) closed the gap. Kodak's data still sets the 1960-2010 tone curve and the grain.
 * KC 1974-2010 K25 recipe now uses 1960-2010 Kodachrome Slide + KC Classic Slide + KC Grain K25.
 * Guide 1.15. Profiles and presets byte-identical to 1.8; the other 8 recipes identical.
 (1.8: scan casts removed, skies reshaped. 1.7: Cibachrome Masked blacks. 1.6: 1939-1950s skies. 1.5: extras
  gamut-limited. 1.4: Proj removed. 1.3: 1960-2010 refit, gamut limit.)
```

## 1.8 (November 10, 2026)

```
 * 1960-2010 Kodachrome Slide: refitted with each slide archive's overall scan cast removed (a slight purple-magenta
   in the Cushman and Margolies scans, from scanning rather than the film). Skies 1-3 degrees less violet, greens and
   cyans a little less saturated. Very small change.
 * 1939-1950s Std / Dense and 1939-41 Early: the 1.6 sky shift reshaped to the same cast-free evidence: about +4
   degrees for mid-sky blues, +2 to +3 for pale and deeper blues, none for violet-blues (1.6 gave +4 across the board).
 * Every sky still less violet than the camera records it. Grays identical. See sky_swatches_1.8.png.
 * Recipes re-embed the updated profiles (K25 recipe unchanged). Extras and presets identical to 1.7. Guide 1.14.
 (1.7: Cibachrome Masked blacks. 1.6: 1939-1950s skies. 1.5: extras gamut-limited. 1.4: Proj removed.
  1.3: 1960-2010 refit, gamut limit.)
```

## 1.7 (November 7, 2026)

```
 * KC Cibachrome Masked: deeper blacks (now as deep as the straight KC Cibachrome), gentler mid-tones and highlights
   unchanged. Measured on 42 museum Cibachrome prints by 32 photographers (Art Institute of Chicago, Minneapolis
   Institute of Art): exhibition Cibachromes print to full black even when masked. Colors unchanged (evidence too
   mixed). Guide 1.13. Everything else byte-identical to 1.6.
 (1.6: 1939-1950s skies +4 deg. 1.5: extras gamut-limited. 1.4: Proj removed. 1.3: 1960-2010 refit, gamut limit.)
```

## 1.6 (November 7, 2026)

```
 * 1939-41 Kodachrome Early, 1939-1950s Kodachrome Std / Dense: skies turned about 3-4 degrees back toward violet
   (from the Indiana University Cushman archive). Still less violet than the camera for blue and violet skies - no
   purple skies; cyan-leaning skies end up plain blue. Nothing else changes (grays identical).
 * Recipes that use those profiles embed the new versions. 1960-2010 Slide, extras, presets: identical to 1.5.
 (1.5: Kodak Data extras gamut-limited. 1.4: Proj profiles removed. 1.3: 1960-2010 refitted, gamut limit added.)
```

## 1.5 (November 7, 2026)

```
 * Kodak Data K25 / K64 Neutral / Crossover (Extras): limited to Kodachrome's real gamut (Kodak Q-60 K3 data), like
   the main profiles since 1.3. Only very saturated colors change; grays unchanged.
 * Recipe KC 1974-2010 K25 embeds the updated K25 Neutral. Guide 1.12. Everything else byte-identical to 1.4.
 (1.4 removed the Proj profiles and Slide Show recipes; 1.3 refitted 1960-2010 and added the gamut limit.)
```

## 1.4 (November 7, 2026)

```
 * Removed: 1939-1950s Kodachrome Proj and 1960-2010 Kodachrome Proj, and the recipes KC 1940s Slide Show and
   KC 1960s-2000s Slide Show. Their extra contrast and color were set by hand, not measured, and a published
   color-appearance model (CAM16) predicts the opposite (a projected slide on a monitor looks slightly flatter and
   paler). Everything else is byte-identical to 1.3.
 * Guide 1.11.
```

## 1.3 (November 7, 2026)

```
 * 1960-2010 Slide / Proj: colors refitted on three slide archives with equal weight (Creative Commons scans +
   Indiana University Cushman 1956-61 + Library of Congress Margolies 1974-2008) instead of the Creative Commons
   scans alone, which held colors Kodachrome cannot produce. Slightly less saturated cyans, greens and magentas;
   skies a touch more violet. Typical change small (see preview).
 * All six profiles: limited to Kodachrome's real color gamut (Kodak Q-60 K3 Kodachrome target data). Only the most
   saturated colors change (3-6% of pixels in typical photos, barely visible). Grays unchanged.
 * Presets: KC Grain K64 / K25 with a working highlight mask; KC Classic Slide without Highlights/Shadows;
   print presets without the red shift (it came from museum lighting); recipes embed the 1.3 profiles.
 * Guide updated (1.10).
```

## 1.2 (November 6, 2026)

```
 * New profile: 1939-41 Kodachrome Early.
 * Kodak Data K64 rebuilt from our own trace of Kodak's E-55 datasheet (difference invisible: max 0.4 dE).
 * Print presets adjusted from 571 real prints (Art Institute of Chicago): reds toward orange; dye-transfer blues weaker.
 * Era recipes (new). Guide updated.
```

## 1.1 (November 5, 2026)

```
 * Profiles renamed (colors unchanged; same internal IDs, so photos you already edited keep their look):
     1939-55 Kodachrome Std/Dense/Proj  ->  1939-1950s Kodachrome Std/Dense/Proj
     1960-80 Kodachrome Slide/Proj      ->  1960-2010 Kodachrome Slide/Proj
 * New extras: Kodak Data K25 Neutral / Crossover (from Kodak's E-55 datasheet).
 * Presets: the current set (Presets 1.7): KC Classic Slide, KC Old Lens, KC Reset All, and the print group
   (Dye Transfer Print/Rich, Cibachrome, Cibachrome Masked, Type R Print, Internegative Print, KC Reset Print).
 * Guide PDF: Kodachrome_for_Lightroom_Guide.pdf.
```

## 1.0 (2026-11-03)

```
First release (2026-11-03). Profiles built from a private collection of family slides (1939-55), Library of Congress
FSA/OWI slides, Creative Commons 1960s-80s scans and Kodak's Kodachrome 64 datasheet (E-88); KC presets and the guide.
```
