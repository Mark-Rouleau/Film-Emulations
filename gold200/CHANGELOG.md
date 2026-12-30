# Changelog

## Repository only (2026-12-30, no release)
- README.md and release/README.txt: one set of install steps for every film, the File menu's import in Lightroom Classic and in Lightroom. The
  published zip is unchanged; the new README.txt goes out with the next release, and the guide's install text follows then.
- README.md shows a before / after picture (../samples/). No shipped file changed.
- check.py (the earlier one kept as old/check_2.0.py): the guide no longer fails the check when another machine packs it into different bytes. If the
  bytes differ, the new shared tools/same_guide.py 1.0 must find the same pages, text and pixels. Everything else is compared as before.
- The packages the scripts need are listed in the new top-level requirements.txt, and GitHub runs every film's checks on each push. No profile,
  preset, recipe, LUT or guide changed.

## 2.0 - 2026-12-28
- **Two profiles from one film model.** Gold 200 Print and Gold 200 Scan now share the film steps that were fitted to measurements of real Gold 200 negatives
  (Paulo Cunha Martins - Alchemy Color, Athanor 2027, CC BY-SA 4.0). Gold 200 Scan 1.0 was a release of its own in gold200_scan/; that folder is gone.
- **Gold 200 Print replaces Gold 200 Lab Print.** New name and internal ID, so photos edited with Lab Print do not change. Same paper, contrast and gray scale. Different:
  the film color, and paper black stretched to display black by brightness instead of per channel, which had made dark colors too strong. Reds, skin and yellows are a little stronger,
  sunlit greens a little quieter. Lab Print is retired; release 1.5 stays available.
- **Sunlit leaves stay green, in both profiles.** Adobe Standard turns foliage toward yellow; the average of 46 cameras in sunny and cloudy daylight
  (5000-7500 K), up to 6.1 degrees of hue, is now taken out before the film steps.
- **The print's greens have the scan's color** (hue and strength), at the print's own lightness. The film without paper was checked on real negatives; the paper model was never
  checked on a real print. On its own it made shaded leaves nearly gray and sunlit leaves about 23 % stronger than the scan. This is a choice (Mark, after comparing three tests).
- **Gold 200 Scan keeps its internal ID**, so photos edited with 1.0 take on the corrected greens. Grays, contrast, reds, skies and all other hues are as in 1.0.
- Recipes use Gold 200 Print. Presets: settings, masks and IDs unchanged; the grain descriptions name the new profiles.
- LUTs are named Gold200_Print and Gold200_Scan (were Gold200_EDGE and Gold200_Scan).
- **License: CC BY-SA 4.0** (1.5 and earlier: CC BY-NC 4.0), because of the measurements above.
- negative_model.py 2.2 (from gold200_scan/scan_model.py 1.0), build.py, check.py, presets.py 1.13, recipes.py 1.2, guide 2.0, tools/fit_camera_map.py 1.2, tools/real_negatives.py moved here.
  model.py and its data are unchanged. Earlier versions are in old/.

## 1.5 - 2026-12-25
- **Finer grain.** G200 Grain 35mm, G200 Grain 120 and the three recipes use Lightroom's grain Size 25 (was 70). On smooth areas such as skin the
  old grain looked "more blotchy than grainy" (Mark). Amount at middle gray 38 (35 mm) and 27 (120); 1.4: 36 / 25 at Size 70.
- How it was set: a new blind test on Size 25 grain (just noticeable at Amount 21.7, 95 % range 19.9-23.8) times Kodak's Print Grain Index for a
  4x6 in. print (44 / 33). To 1.4 the reference was a full-screen view, which would give 59 / 41; the 4x6 view is a choice, made after Mark
  preferred that strength in test presets. Size 25 is a choice too, guided by a model of film grain in an enlarged print.
- **File size matters more at Size 25:** the presets are set for about 24 MP; use the preset's Amount slider at about 75 for 12 MP and 120 for 42 MP.
  1.4's "any file size" held for Size 70 only.
- Already edited photos keep their old grain. Delete their two "Grain ..." masks before applying the new preset or recipe.
- Unchanged: the profile's color table and all LUT values, fill flash, film sharpness, edge burn and reset (version stamp only); names, internal IDs, mask
  shapes and mask IDs.
- presets.py 1.12, build.py, check.py, guide 1.7, tools/measure_grain_exports.py 1.1; new tools/grain_blind_test/. Earlier versions are in old/.

## 1.4 - 2026-12-23
- **Gold 200 Lab Print: corrected reds.** The step from camera color to film exposure had learned reds from idealized spectra and gave
  real reds 0.2-0.5 stop too much on the film's red-sensitive layer, since 0.10.0. Dark reds printed too strong and too orange. The reds are now
  fitted to 649 measured paint chips (tools/fit_red_map.py 1.0; Munsell reflectances from github.com/OwlMightyCh/film-scan-calibration, CC BY 4.0).
  Median print error in reds on sets not used in the fit: 2.46 -> 1.72 (Academy) and 2.71 -> 1.64 (matt Munsell chips), Oklab x100. On six test photos 0-12 % of the
  picture changes visibly. Grays and tone are identical, colors other than reds and their neighbors are as in 1.3. Same name and internal ID.
- The warm, bright and warm-bright profiles are no longer included (Mark: "anyone who wants that look can adjust the temp or exposure sliders"). With the new
  reds the bright ones would miss the all-hue smoothness limit (10.65 against 10). Keep 1.3's files for photos edited with them.
- Presets: settings, masks and IDs unchanged; the grain descriptions no longer mention the dropped versions. Recipes: same parts, with the corrected profile.
- model.py 1.10 (film_map="reds"; off by default, so other films that use this model do not change), build.py, check.py, presets.py 1.11,
  recipes.py 1.1, guide 1.6 (6 pages). Earlier versions are in old/. check.py: grays as in 1.3, other colors as in 1.3, the accepted test table.

## Repository only (2026-12-16, no release)
- check.py: a name sweep - no third-party product names in this folder (text files, XMP text outside encoded tables, the
  guide's text), the top-level README / LICENSING.md and tools/ - by the shared ../tools/name_sweep.py 1.0, which holds
  only SHA-256 fingerprints of the names (the list itself would name them). Until now the sweep was run by hand.
  Mutation-tested on every name in the list (as words, run together, in an XMP description, in a PDF). No shipped file
  changed.
- check.py: the top-level README's film table now has a download link per film (Mark: one-click downloads in place of an
  all-films bundle); the new shared ../tools/readme_downloads.py 1.0 checks that this film's row links
  gold200-v<VERSION>/Gold200_for_Lightroom_<VERSION>.zip and nothing else, so a release whose row is not updated fails the
  check. Self-test: 24 of 24 mutations fail. No shipped file changed.

## 1.3 - 2026-12-13
- New: three one-click recipes, group "Gold 200 Recipes" (release/Recipes; Mark, 2026-12-13: recipes "as a one-click
  convenience"): G200 35mm (Gold 200 Lab Print + G200 Grain 35mm + G200 Film Sharpness, any camera), G200 120 No-AA
  (+ G200 Grain 120 + G200 Film Sharpness) and G200 120 AA (+ G200 Grain 120 + G200 Film Sharpness 120 AA). Each recipe
  = the profile embedded as a Look (UUID, name, group, table unchanged) + the grain preset's text (settings and both
  masks with the same IDs) + the film sharpness settings. No edge burn or fill flash; no Amount slider.
- recipes.py 1.0 (new; the same builder as tmax100/recipes.py). build.py writes Recipes/; check.py (1.2 kept in old/):
  Recipes rebuilt and compared, each recipe equals its parts, the pairing of format and camera with the sharpness
  preset. Guide 1.5 (1.4 kept in old/): a "Recipes" section; quick start step 4.
- Profiles, LUTs and presets: version stamp only. 1.2 was built but not released; its changes ship in 1.3.

## 1.2 - 2026-12-13
- Preset names normalized across the four films (Mark, 2026-12-13: "yes" to the naming rule "<prefix> <role> [format]
  [camera]"; project note claude/preset-normalization.md):
  - "G200 Grain Off" -> "G200 Reset" (file G200_Reset.xmp; same internal ID, so Lightroom replaces it). It now also
    resets Texture 0, Sharpening 40 / 1.0 / 25 and the post-crop vignette, so it undoes every Gold 200 preset's global
    settings (G200 Film Sharpness had to be undone by hand); masks are still deleted by hand. No Amount slider.
  - The fill-flash mask is named "Fill flash" (sentence case, as every other mask).
- New preset G200 Edge Burn (Mark: "yes" to replicating T-MAX's): TMax100 Edge Burn's Post-Crop Vignette settings
  (Amount -15, Midpoint 30, Feather 80, Roundness 0, Color Priority), Amount slider. A printing technique and a matter
  of taste, not film data (labeled so).
- New preset G200 Film Sharpness 120 AA: Texture +28, Sharpening 30 / 1.0 / 25, for 120 negatives on cameras with an
  anti-aliasing filter. tools/fit_film_sharpness.py 1.1 (1.0 kept in old/tools/) scores a 56 mm frame: there the 35 mm
  setting (Sharpening 0 + Texture +30) did worse than Lightroom's default (good enlarger, worst x1.326 vs 1.227); the
  best setting by worst case is Sharpening 30 + Texture +28 (x1.105), and its mean error is below both in every print
  case (negative 1.142 vs 1.293 / 1.365; excellent 1.089 vs 1.219 / 1.282; good 1.083 vs 1.193 / 1.235; minilab 1.096
  vs 1.178 / 1.190). Mark: add it "only if it's noticeably different" - its Lightroom response differs from the 35 mm
  setting by x1.53 / 1.24 / 1.05 at 3.3 / 6.5 / 15 px, about as much as T-MAX's AA / No-AA pair (x1.42 / 1.22 / 1.06).
  120 without an AA filter: the 35 mm setting is already the best (worst 1.112 vs best 1.111). Same modeled print
  stage as 1.1 (no print data).
- G200 Film Sharpness: description says which formats and cameras it is for, and that G200 Reset undoes it.
- presets.py 1.10 (1.9 kept in old/): global_xmp writes every global-setting preset; presets() returns the grain
  presets only. check.py (1.1 kept in old/): the seven presets, file names, Reset coverage and ID, Edge Burn = T-MAX's,
  the 120 AA fit, the "Fill flash" mask. Guide 1.4 (1.3 kept in old/): quick start step 4, grain table, film sharpness
  (120 AA), new section "Edge burn and reset", Choices rows, upgrade note.
- Upgrade: delete G200_*.xmp first (G200_Grain_Off.xmp is replaced by G200_Reset.xmp).
- Unchanged apart from the version stamp: profiles, LUTs, grain presets; fill flash (mask name and description) and
  film sharpness (description) settings unchanged.

## 1.1 - 2026-12-12
- New preset G200 Film Sharpness: Texture +30, Sharpening 0 / 1.0 / 25 (global, no mask, no Amount slider). Optional.
  Mark: "consider what we learned about Kodachrome sharpening and see if the same applies to Kodak Gold".
- Data: Gold 200's only published MTF, from Kodak publication 0087/00 "KODAK FARBWELT Film" (May 2000; FARBWELT 200
  Klassik is Gold 200 as sold in Germany and Austria), supplied by Mark. New tools/digitize_farbwelt.py 1.0 reads the
  curve from the PDF's vector path into data/farbwelt200_mtf.csv (138 % at 15 c/mm, 100 % at 40). E-7022 has none.
- Fit: new tools/fit_film_sharpness.py 1.0 (Kodachrome 2.3's and T-MAX 1.1's method). Gold's edge effect is the
  opposite of Kodachrome: it wants more Texture, not a blur (KC Film Sharpness is the worst setting for Gold). Negative
  alone: Sharpening 6 + Texture +46 (test preset 0.1; Mark: "no halos yet", "+46 texture is an upper boundary"). With a
  modeled print stage (enlarger + paper; no data): Sharpening 0 + Texture +35 to +10. Mark chose Sharpening 0 + Texture
  +30 from test preset 0.2 ("+30 I think is more believable"). It lowers the mean error against Lightroom's default
  sharpening in every modeled case.
- presets.py 1.9 (1.8 kept in old/), build.py, check.py (the preset's exact settings, no mask, own UUID; better than
  the default in every print case; inside the negative-only fit; the MTF readings; data-header rule for 0087/00),
  guide 1.3 (1.2 kept in old/; a "Film sharpness" section, quick start, Choices row, sources; the no-acutance note and
  FAQ answer replaced), README.md ("Film sharpness preset (1.1)" replaces "No acutance preset"), release/README.txt,
  top-level README.md row.
- Profiles, LUTs, grain and fill-flash presets: version stamp only.

## Repository only (2026-12-12, no release)
- README.md: new section "How it was made" - the method in two paragraphs (film, printer and EDGE paper from Kodak's
  data sheets read from their vector paths; checks on the digitizing; what is left out for lack of data, what was
  tried and reverted, the labeled warm / bright choices, grain). Profiles, presets, LUTs and guide unchanged;
  release/CHANGELOG.md gets this entry too (check.py requires it to match this file). The published 1.0 zip is unaffected.
- Top-level README.md: the Gold 200 row said 0.14.0, the build number of the release published as 1.0; now 1.0.

## 1.0 - 2026-12-05
- Version 1.0 (Mark, 2026-12-05: "normalize the versions"): the first full release, numbered like Kodachrome
  (two-part, 2.1). This release was built as 0.14.0; nothing else about it differs.
- New preset G200 Fill Flash (Mark's preset, reviewed and tested with him; also KC Fill Flash in Kodachrome 2.1 and
  TMax100 Fill Flash in T-MAX 1.0): a mask of Lightroom's Depth Range (near subjects) intersected with a large radial,
  Exposure +0.77 and Shadows +85, no color change. Light model: a flash u stops under the ambient light adds
  log2(1 + 2^-u) stops where the sun already falls and lifts shaded parts more; Mark chose u = 0.5 from test presets
  at 2, 1.5, 1 and 0.5 stops (2 was "overly subtle"); Shadows +85 judged by eye, not measured. Changes from Mark's
  draft: Exposure +1.00 at mask Amount 133 and Temperature +20 replaced by the above; radial centered and pulled inside
  the frame, 2 % from each edge (Mark: "the outer handles should sit within the frame when possible"); renamed from
  "KC Flash Photography". presets.py 1.8 (1.7 kept in old/) writes it from Mark's Lightroom-saved file
  (data/lrc_fill_flash_template.xmp); check.py checks its values, mask and that only 16 lines differ from his file.
- The preset's description, the guide, README.md and release/README.txt say it is a starting point: move or rotate the
  radial, change the depth mask's feathering or widen the radial's feather to suit each photo (Mark). Flash power is the
  Fill Flash mask's Amount slider; the same places say so (Mark).
- Guide 1.2 (1.1 kept in old/): a "Fill flash" section after the grain presets. Quick start reordered (Mark): correct the exposure first with the Exposure slider only and leave the other tone sliders
  (Contrast, Highlights, Shadows, Whites, Blacks) at zero, then set white balance, then pick the profile and the optional presets. release/README.txt
  gives the same order. README.md and release/README.txt
  describe the preset.
- Preset review (Mark: "make sure they are normalized and consistent"): G200 Grain Off has no Amount slider (as the other
  films' resets). The guide and README.md say why there is no acutance preset (E-7022 has no MTF curve).
- Grain masks normalized across the films (Mark: "go ahead"): G200 Grain 35mm and 120 now add two masks, "Grain
  midtones" and "Grain highlights" (were three: shadows, midtones, highlights). One rule for every film: the fewest
  masks that fit the film's grain-vs-tone curve within the tolerance at the shipped strength. Three were needed when
  the grain was strong (0.7.0, Amount 91 at middle gray: two masks were 0.95 levels off); at 0.8.0's strength two fit
  within 0.32 levels (35 mm) / 0.24 (120), tolerance 0.55. On the bright prints the largest difference from their own
  grain curve is 1.23 levels (was 1.38 by the same measure). Strength at middle gray, global settings, UUIDs and mask
  IDs unchanged. tools/fit_masks.py 1.2 (1.1 in old/tools/): masks keep a falloff at the white end.
- Unchanged: profiles, LUTs (version stamp only).

## 0.13.1 - 2026-12-01
- ProPhoto LUTs fixed (Mark: "lets fix Gold's prophoto lut"). 0.13.0's LUTs (cube)/ProPhoto/*.cube used ProPhoto
  primaries with the sRGB curve, Lightroom's internal encoding; ProPhoto RGB documents in Photoshop and other apps use
  ROMM gamma 1.8 (ISO 22028-2), as the Kodachrome and T-MAX ProPhoto LUTs do. Used in a ProPhoto document, the 0.13.0
  LUTs were off from the profile by Oklab x100 median 2.1, p99 6.8 (about 1 is just noticeable). Now median 0.04,
  p99 0.22-0.26 (same check as the sRGB LUT; check.py 157 PASS, was 149). build.py: CURVE per space, romm_decode / romm_encode; SPACE_NOTE.
- check.py: the Display P3 and ProPhoto LUTs are now checked against the profile in their own space and curve (before,
  only the sRGB LUT was; the others were only compared with a rebuild). The 0.13.0 ProPhoto LUTs fail the new check.
- Unchanged: profiles (tables, UUIDs), sRGB and Display P3 LUT values, presets (version stamp only). Guide 1.1:
  "gamma 1.8" in the LUT section, version and month. release/README.txt: the LUT line now covers all four profiles
  (it named two).

## 0.13.0 - 2026-11-30 (first release)
- Release wording (Mark: "guide is ok, remove the test stuff, change the grain presets by removing the word EDGE"):
  "test build" removed from the READMEs; the grain presets are named "G200 Grain 35mm" and "G200 Grain 120" (were
  "G200 EDGE Grain 35mm / 120" in the 0.13.0 test zips; same settings, masks and internal IDs). Delete the
  G200_EDGE_Grain_*.xmp files if a 0.13.0 test zip was installed.
- Back to 0.11.0's color. Mark compared, on EDGE paper, 0.11.0, 0.12.0 and other test builds with Gold 200 scans
  online: "I think own model v.11 is mostly right. I find thin evidence for the neon greens ... it's really only that
  green under direct sunlight" - "good enough to proceed". model.py 1.8 prints through Kodak's Status M curves with the
  interlayer step off, as model 1.6 did; the EDGE profile table is identical to 0.11.0's (check.py compares model 1.8
  with old/model_1.6.py at every table node: no difference). 0.12.0's spectral negative (stand-in dyes, green
  interlayer) stays in the code as model.NEGATIVE = "spectral" with tools/standin_dyes.py and its data, unused.
- Against 0.12.0's EDGE profile (Lightroom-default renderings): natural greens x1.15 more saturated (x1.00 against
  Lightroom's default, no hue change; 0.12.0 x0.87), light skin about 17 degrees less rosy, blue sky about 12 degrees less
  cyan; tone as 0.11.0.
- New profile "Gold 200 Lab Print, warm" (Gold200_EDGE_Warm, own UUID): the EDGE print with the printer's yellow
  filtration reduced by 2.5 CC, applied after the neutral printer and gray balance (model 1.8 warm_cc), so grays carry
  a warm cast as in a lab print: middle gray Oklab b +1.15 x100 against the neutral profile (blue 0.435 instead of
  0.466). Against the neutral profile: light skin about 9 degrees warmer, greens about 2 degrees toward yellow, blue sky
  about 6 degrees toward cyan. A lab choice, offered as an option (Mark: warmth optional because it "makes the greens
  yellower than I would expect from Gold"; "2.5 for the optional warming"). Its LUTs in sRGB, Display P3 and ProPhoto.
- New profiles "Gold 200 Lab Print, bright" and "Gold 200 Lab Print, warm, bright" (Gold200_EDGE_Bright,
  Gold200_EDGE_Warm_Bright, own UUIDs), with their LUTs: the same prints made 2/3 stop lighter, as a lab prints lighter
  on request (model.py 1.9 exposure_ev; Mark: "let's say bright. This seems to match the sunny vibe that 200 is known
  for"). Middle gray at L* 66 instead of 50; highlights ease into the paper's white (separation at L* 80-90 x0.48,
  normal x0.90) instead of clipping as Lightroom's Exposure slider does. 2/3 stop is the most that passes every
  smoothness check (all hues 9.94 / 9.96, limit 10). Tested before: 1/3 and 2/3 stop (Mark: "the 2/3 is probably worth
  doing").
- Not added: overexposure printed normally (the lab correcting the printer): at +3 stops the print changes by about 1
  Oklab unit, mostly in bright skies (Mark: "very subtle -- only noticeable in bright blue skies"). model.py 1.9 keeps it
  as film_ev for research.
- New: the guide, Gold200_for_Lightroom_Guide.pdf (5 pages; make_guide.py 1.0; Mark: "lets build it and the guide"):
  Part 1 using it (quick start, the four profiles and which to pick, bright profile vs the Exposure slider, grain,
  LUTs, installing and upgrading, tips and limits, questions), Part 2 how the profiles were made (Gold 200 in brief, the
  model step by step, choices, tried and not added, sources). Built with the release and checked byte for byte.
- Renamed: "Gold 200 + EDGE" is now "Gold 200 Lab Print" (Mark: "I don't know that most people know what EDGE is"); the
  paper is named in the description; file name and UUID unchanged, so photos keep the profile.
- Dropped: the Endura profile ("Gold 200 + Endura"), its LUTs and its grain presets ("G200 Grain 35mm / 120"; Mark: "not
  sure people shooting Gold 200 are going for the fancy paper"). Delete the old files before installing. The model keeps
  Endura's data (check.py still checks it).
- Not added: "+1 stop" profiles (the print made one stop lighter inside the model, so the highlights would follow the film
  and paper curves instead of Lightroom's Exposure clip). Tried in this version: middle gray at L* 73, no hard clip on a
  gray ramp - but everything above about input L* 75 lands in the last 7 L* below paper white (separation down to x0.07),
  the channels reach the paper's white unevenly, and photos look clipped (Mark: "the +1 exposures still tend to clip,
  leading to ugliness"); they also failed the all-hue smoothness limit (10.9, dark magentas off the film's toe). A
  print cannot go whiter than its paper; the bright "overexposed Gold" look online comes mostly from scanning.
- Not changed: the reading of Lightroom's tone curve. A synthetic raw (tools/make_ramp_dng.py, measured with
  tools/measure_ramp_exports.py 1.2 from Mark's Camera Raw exports) showed Lightroom rolls highlights off to about
  +5.8 stops over middle gray, not +2.9 as the old chart measurement implies (data/adobe_standard_grayscale_ramp.csv).
  Test profiles built on it (model.py 1.9, TONE_CURVE = "ramp") looked almost the same in Lightroom, but a bright white
  sky turned cyan (Mark: "very negligible difference except that in one test photo, the bright white sky turned
  cyan"): undoing Lightroom's squeeze of +3.8..+6.4 stops into its top 2% pushes a channel at the ceiling far past the
  others. The all-hue smoothness check had flagged it (17.9, limit 10). The shipped curve stays the chart curve.
- Not added: a scan profile - lab scanners' color and tone processing is not published (only described in words), so a
  scan look would be matched by eye (Mark: left out).
- Grain presets: one per negative format, "G200 EDGE Grain 35mm" and "G200 EDGE Grain 120", for any file size (Mark:
  "drop the megapixel variations as being too close to each other to be worth having separate, and just go with a 35mm
  and 120 variant"). The 12 MP and 42 MP versions were -9 % and +5 % of the 24 MP strength, under the ~15 % grain
  difference that is just noticeable in pictures (Zwick 1977). The two presets are the former 24 MP ones renamed (Amount
  36 / 25 at middle gray; same masks and internal IDs); the 12 MP and 42 MP presets are removed - delete the old
  G200_*.xmp files before installing. Mask LocalGrain refitted to 0.11.0's tone curve (as 0.11.0's presets); the
  descriptions name every Lab Print profile. On the bright profiles the masks follow the normal print's grain-vs-tone
  curve, at most 1.29 8-bit levels from the bright print's own (README, Known limits).
- model.py 1.9 (TONE_CURVE "chart" shipped / "ramp" research, exposure_ev for tests; with "chart" identical to 1.8 and
  1.6; 1.8 kept as old/model_1.8.py; 1.7 kept as old/model_1.7.py), tools/make_ramp_dng.py 1.3 (with tools/dcp_read.py 1.0, our own DCP reader; 1.2 kept) and
  tools/measure_ramp_exports.py 1.2 (1.1 kept), check.py header rule for the ramp data, presets.py 1.7 (EDGE only, one preset per format; 1.6 and 1.5 kept), check.py 0.13.0 (model equals 1.6
  at every node, interlayer off and Status M negative, warm cast measured on the warm profile, smoothness on both shipped
  profiles - all-hue 7.7 against the limit of 10 - and no Endura file shipped; 0.12.0 kept), tools/compare_film_maps.py
  1.3 (print stage through printing_density(); 1.2 kept), build.py 0.13.0 (PROFILES carry warm_cc and print_ev; make_model(); writes the guide), make_guide.py 1.0.

## 0.12.0 - 2026-11-28
- Gold 200's character from data (Mark, 2026-11-28: "if we can't extract the character and signature colors/tones of
  Gold 200, this is kind of a futile exercise" - 0.11.0 was close to Adobe Standard). The negative is now a spectrum
  with realistic, impure dyes (model.py 1.7): Gold's minimum density plus stand-in dyes - Kodak's VISION3 250D dye
  curves, shifted to add up to Gold 200's own published neutral within 0.016 density rms (Mark supplied the VISION3
  and VERITA 200D sheets; VERITA shows only the neutral). The paper is exposed through that spectrum with its own
  spectral sensitivities. Interlayer back, on the green-sensitive layer only, at 1.42 (Kodak's lowest measured green
  value). Mark on test profiles: impure dyes alone - "skies look right ... but the greens get dulled out"; with the
  green interlayer - "get closer"; "I think the colors are right".
- Against Lightroom's default rendering (ColorChecker / Endura, EDGE): saturation x1.07 / x0.97 (0.11.0 x1.12 / x1.03);
  blue sky 14 / 15 degrees toward cyan (was 3); orange 7 / 9 degrees golden (was 0 / +1); light skin 9 / 11 degrees
  rosier (was 8 / 6 degrees yellower); greens x1.19 / x1.02. Against 0.11.0: color difference median 3.1 / 3.0, max
  5.8 / 5.3 (blue). Tone nearly unchanged (scene 5 % gray: 8-bit 18 / 30, was 21 / 32; mid gray unchanged). Grays neutral.
  Shadows: Mark found them dense; kept as the print's own contrast ("as is"); a real-print-black and a scan variant
  were offered (scan variant to come).
- Grain presets rebuilt on the new tone curve (Amounts unchanged; mask LocalGrain values refitted).
- New: tools/standin_dyes.py 1.0 and data/vision3_250d_dyes.csv, gold200_standin_dyes.csv, gold200_layer_dye_amounts.csv.
  model.py 1.7 (1.6 kept as old/model_1.6.py), tools/compare_film_maps.py 1.2 (uses the new print stage; 1.1 in
  old/tools/), check.py 0.12.0 (stand-in data sources and stated errors, interlayer values, smoothness through all hues
  away from black - 0.11.0 would have failed it on Endura, 13.6 against the limit of 10), build.py 0.12.0.
- Camera-to-film comparison with the new print stage (median / p90, polynomial vs local fit): Academy 1.73 / 5.32 vs
  1.42 / 4.61; leaves 1.13 / 2.49 vs 0.90 / 2.37; skies 1.29 / 2.07 vs 0.54 / 1.37; reds 1.25 / 3.71 vs 1.25 / 3.24;
  greens + cyans 5.17 / 12.04 vs 2.65 / 7.07; ColorChecker 1.41 / 3.66 vs 0.97 / 3.22.

## 0.11.0 - 2026-11-28
- Less saturated (Mark: "our overall saturation is too high, not just in the greens. All of the other emulations I've
  checked, as well as eyeballing scans on websites, agree with that"; test profiles without the interlayer step "move
  slightly in the right direction"): the interlayer step added in 0.9.0 is off (model.py 1.6, INTERLAYER = 0; the code
  stays so a measured Gold 200 value can be set later). Reason: in real film the interlayer effect partly corrects the
  film's own impure dyes; this model's negative has pure dyes, so the step double-counted.
- ColorChecker saturation against Lightroom's default rendering: Endura x1.30 -> x1.12, EDGE x1.21 -> x1.03. Against
  0.10.0: about 14 % less (x0.86 median, 0.77-0.94; greens most - foliage x0.77, green x0.80; yellow x0.92); color
  difference median 3.0 Oklab x100 (max 7.8, green). Grays and tone unchanged; grain presets unchanged (version text).
- Tried and not adopted (test profiles, recorded in the project notes): the print's real black and paper white kept
  instead of stretched (less saturated darks / brights, matte blacks, dull whites); Kodak's crossover left unbalanced
  ("too subtle to make much difference"); a scan rendering without paper ("look awful"); Kodak-measured interlayer
  strengths 1.15-1.79 ("nuclear colors").
- model.py 1.6 (1.5 kept as old/model_1.5.py), build.py and check.py 0.11.0.

## 0.10.0 - 2026-11-28
- Mark tested the 0.10.0 test build on the same frame: "the greens aren't radioactive anymore so that's good".
- Bright saturated greens no longer print yellow (Mark, 0.9.1: "endura looks better, Edge is still clipping or doing
  something weird with the brightest greens"). Cause, older than 0.9.0: the camera-to-film step (a 2nd-order
  polynomial since 0.6.0) bends back for saturated greens and gave the film's red-sensitive layer 0.25-0.42 of their
  exposure, where Kodak's sensitivities give 0.04-0.10; more red exposure on the film means less cyan in the print,
  so bright greens went yellow, and the 0.9.0 interlayer step then pushed green past white (table clipping). EDGE
  showed it more because its softer highlights leave more of these greens near the top.
- New camera-to-film step (model.py 1.5): a local fit to the reflectance spectra of similar color; colors beyond any
  reflectance in the data move toward white onto its edge. Against the film's true exposure (print color, Oklab x100,
  median / p90; was / now): Academy 190 1.82 / 4.95 -> 1.46 / 4.60; leaves 1.14 / 2.39 -> 0.93 / 2.23; skies
  1.36 / 2.24 -> 0.59 / 1.49; reds 1.19 / 3.41 -> 1.16 / 2.93; greens + cyans 4.50 / 9.34 -> 2.45 / 6.07;
  ColorChecker 24 1.49 / 3.42 -> 0.91 / 3.22 (new set). Better on every set. The fit's radius and weights were chosen
  on these sets; a first choice (radius 0.04) was better on the first five but worse on the ColorChecker (moderate
  red, purple) and was not used.
- What else moved (vs 0.9.1): ColorChecker colors median 1.2 Oklab x100 (max 2.8, purple), chroma unchanged overall
  (median x0.99); sRGB-range colors median 1.4; grays, tone, interlayer strength and grain presets unchanged (version
  text only). Table clipping of bright greens: gone on a test chart (was up to 3 % of a bright-green ramp).
- Smoothness check reworked (check.py 0.10.0): the step gain is measured where the output is visible (limit 8; 1.5:
  3.7 EDGE / 3.6 Endura, 0.9.1 3.5 / 3.1, 0.9.0's bug ~100), plus the step off black (limit 3). 0.9.1's form took its
  largest value at the first step off black (invisible, ~0.8 L), which reached 12.3 with the new fit.
- model.py 1.5 (1.4 kept as old/model_1.4.py), tools/compare_film_maps.py 1.1 (adds the ColorChecker and the new fit;
  1.0.1 kept in old/tools/), build.py and check.py 0.10.0.

## 0.9.1 - 2026-11-28
- Fixed: neon-green speckles and contours in very saturated greens (Mark, Gold 200 + EDGE on grass: "weird green
  artifacting in some images"; also very saturated azure blues), added in 0.9.0. Where the blue-sensitive (or
  red-sensitive) layer receives almost no light, its log exposure fell far below Kodak's curves and the 0.9.0
  interlayer step passed that on to the other two layers, which jumped by up to about 1 log exposure. Below the bottom
  of the curves a layer develops no density; the interlayer step now holds it there (model.py 1.4). Largest Oklab step
  per input step through saturated greens: 0.9.0 up to 95 (EDGE) / 212 (Endura), now 9.3 / 5.7 (0.8.0: 9.9 / 6.3).
- What else moved: 99.8 % of sRGB-range colors within 0.1 Oklab x100 of 0.9.0 (max 14, saturated azure blues);
  grays, tone and the interlayer strength unchanged.
- check.py 0.9.1: the interlayer floor, and a smoothness check through saturated greens on both papers (limit 12).
- model.py 1.4 (1.3 kept as old/model_1.3.py), build.py 0.9.1.

## 0.9.0 - 2026-11-28
- Colors richer and closer to how the film and paper behave (Mark tested both changes as side-by-side test profiles:
  "it looks better", "the interlayer tests seem to get closer"). Both profiles and all LUTs rebuilt; on a color chart,
  colors are about 25 % more saturated than in 0.8.0 (median; 9-46 %), grays still neutral.
- Status A densitometry (model.py 1.3; Mark: "yes to densitometer fix"): Kodak's paper curves are Status A densities;
  dye amounts now reproduce them as a densitometer reads them (ANSI/ISO 5-3-1995 Table 3 spectral products; Mark
  supplied the standard), through data/<paper>_statusA_map.csv (tools/statusa_map.py 1.0, within 0.0013 density of
  the exact solution; the standard's table is not included). Reading the dyes at their peaks (0.1.0-0.8.0) made prints
  read up to 0.43 lower in Status A than Kodak's curves; equal Status A densities now print neutral (Oklab chroma x100
  0.3, was 1.1).
- Interlayer effect (model.py 1.3; Mark: "option 1, but consider we might not get permission to use the colorchecker
  data"): each layer develops more strongly when only its own color is exposed - 15 / 25 / 10 % (red- / green- /
  blue-sensitive), the minimum values of patent US 4,830,954. Kodak publishes no value for Gold 200; documented in
  the README as a general value, with the ways to anchor it to Gold 200 if chart permission is not granted.
- Tone: slightly more contrast (Endura display 0.2 -> 0.084, was 0.090; 0.7 -> 0.784, was 0.778; EDGE table updated).
- Grain presets: same Amounts; mask LocalGrain values refitted to the new tone curve (changes under 0.01). Profile
  names and IDs unchanged.
- README: title and date line said v0.7.0 / November 27 since 0.8.0 (missed then); now 0.9.0. check.py now checks
  the README title's version.
- model.py 1.3 (1.2 kept as old/model_1.2.py), build.py and check.py 0.9.0, tools/statusa_map.py 1.0,
  tools/compare_film_maps.py 1.0.1 (docstring: results with the new print stage; 1.0 kept in old/tools/).

## 0.8.0 - 2026-11-28
- Grain presets about half as strong (Mark, 2026-11-27: "all the presets looked too strong"). Amount at middle gray,
  35 mm 12 / 24 / 42 MP: 32 / 36 / 37 (were 56 / 76 / 91); 120: 22 / 25 / 26 (were 39 / 53 / 63); the same for the EDGE
  presets. Masks, Size, Frequency and preset IDs unchanged; only the strengths changed.
- Why: the strength is a multiple of the Amount at which grain is just noticeable. That threshold is now measured
  blind (tools/grain_threshold_test/, at Mark's full-screen scale on Lightroom's own Size 70 grain): grain noticed on
  its own half the time at Amount 13.1 (yes / no test, no false alarms in 48 smooth patches); picked against a smooth
  patch 75 % of the time at Amount 9. 0.3.0-0.7.0 used Mark's slider estimate, 28. The test page shows the same grain
  as Lightroom (Mark matched Amount 28 to 28).
- Lightroom's grain measured at Size 70 (tools/measure_grain_exports.py 1.0 on Mark's exports of flat gray) replaces
  values carried over from Size 14: strength exactly proportional to Amount (confirmed); file-size factors x0.909 at
  12 MP and x1.050 at 42 MP (were x0.7328 / x1.1905, which made 12 MP presets 19 % weaker and 42 MP presets 14 % stronger
  than the 24 MP ones); mask grain 1.42x global per unit (was 1.25).
- Checked against Kodak's own table: 20 Print Grain Index units for twice the magnification, i.e. about 7 % more
  granularity per 2 units, so the 6 % per 2 units scale stands.
- presets.py 1.5 (1.4 kept as old/presets_1.4.py), build.py and check.py 0.8.0; tools/measure_grain_exports.py 1.0
  and tools/grain_threshold_test/ (the test page, 1.2) added. Profiles and LUTs unchanged.

## 0.7.0 - 2026-11-27
- New profile "Gold 200 + EDGE" (Mark, 2026-11-27): the same Gold 200 negative printed on EDGE paper, the paper of many
  photo labs, from Kodak's E-7020 (EKTACOLOR EDGE Paper, revised 12-17; curves read from its vector paths,
  tools/digitize_datasheets.py 1.1, checked by overlaying the traces on Kodak's charts). EDGE's dyes match Endura's
  (peaks 445 / 550 / 650 nm); its tone curves are softer and longer (mid-scale contrast R / G / B 3.15 / 2.90 / 2.90 vs
  Endura's 3.55 / 3.57 / 3.75). Result: lighter shadows (display 0.2 -> 0.138, Endura 0.090), softer highlights (0.7 ->
  0.749, Endura 0.778), most colors 5-14 % less saturated with hue shifts of 1-3 degrees. Its own LUTs in sRGB,
  Display P3 and ProPhoto, and its own UUID.
- New grain presets "G200 EDGE Grain 35mm / 120" at 12 / 24 / 42 MP for the EDGE profile: same strength at middle gray,
  their own three masks, since EDGE's print keeps more grain at the ends (x0.56 at L* 90, x0.19 at L* 10; Endura x0.40,
  x0.09). Fit within 0.53 8-bit levels at the strongest (three positive masks reach 0.52 at best on this curve; four
  would reach 0.31; three kept so both sets work the same way). The Endura grain presets are unchanged (version text
  only).
- Gold 200 + Endura: profile and LUTs rebuilt with model.py 1.2. Kodak draws Gold's blue curve dipping 0.03 in the toe;
  through the print that reversed the blue response in the deepest shadows, which the gray balance could not map
  one-to-one (through EDGE, black printed with blue 0.0055 - found while building it). The film curves are now held
  non-decreasing. Endura's grays become more neutral (largest channel difference 0.0009 -> 0.0003; e.g. input gray
  0.0625 printed with no blue before); 529 of 35,937 table nodes move, by at most 0.0017 (0.44 8-bit levels), all in the
  deepest shadows (Oklab L under 0.06). Everything else identical.
- Trademark line names Ektacolor and Edge. README.txt: install and preset lists for both profiles, upgrade step deletes
  G200_*.xmp (a stray blank line removed). README.md: the two papers compared; the Print Grain Index note gives
  E-7022's wording too (four units just noticeable for 90 percent of observers); online photos of Gold are mostly scans.
- model.py 1.2 (GoldPrint(paper); 1.1 kept as old/model_1.1.py), presets.py 1.4 (1.3 kept as old/presets_1.3.py),
  tools/digitize_datasheets.py 1.1 and tools/fit_masks.py 1.1 (1.0 versions kept in old/tools/), build.py and check.py
  0.7.0. Gold 200 and Endura traces re-read by the 1.1 digitizer: byte-identical.

## 0.6.0 - 2026-11-27
- Profile and LUTs rebuilt with a better camera-to-film step (model.py 1.1). Mark saw skies shift to teal/cyan and
  strong reds darken. Tracing the chain: the sky's cyan lean comes from Gold's own spectral sensitivities (the red layer
  peaks at 655 nm, where blue sky has little light; on real sky spectra the film is slightly more cyan still); the red
  darkening was about two-thirds Endura's dyes (real) and one third an error of 0.1.0-0.5.1's 3x3 matrix, which
  under-exposed the red layer of saturated reds by 0.2-0.5 stop.
- The layers' exposures now come from a 2nd-order polynomial in chromaticity, fitted on the synthetic spectra plus
  saturated spectra (weight 0.5) and physically shaped leaves, skies and reds; neutral held exactly. Against the film's
  true exposure (print color, Oklab x100, median / p90; tools/compare_film_maps.py 1.0, test spectra never fitted):
  open natural reflectances 1.67 / 6.10 -> 1.71 / 4.75; leaves 1.64 / 3.43 -> 1.09 / 2.17; saturated reds 3.20 / 7.79 ->
  1.08 / 3.21; saturated greens and cyans 5.03 / 9.15 -> 4.71 / 8.55; blue skies 1.06 / 2.19 -> 1.31 / 2.22 (the one set
  not improved). Mark approved (2026-11-27: "lets do it").
- Effect on test colors (Oklab): strong red L -0.02 (was -0.07), chroma x1.08 (was x0.96); pale sky -17 deg toward cyan
  (was -14), deep sky -12 (was -5); foliage +8 deg toward blue-green and x1.08 (was 0 and x0.97); grass +4 deg (was -7);
  purple and magenta about 0.045 lighter; skin, orange, yellow, teal essentially unchanged. Monitor-primary greens and
  cyans (rarely seen in real scenes) come out softer and slightly yellower than before. Grays unchanged.
- Grain presets: settings unchanged (version text only).
- model.py 1.1 (1.0 kept as old/model_1.0.py); tools/compare_film_maps.py 1.0; build.py and check.py 0.6.0.

## 0.5.1 - 2026-11-27
- README.txt and README.md: upgrade step - delete the earlier Gold 200 files from Camera Raw's Settings folder before
  importing. Lightroom kept the 0.4.0 grain presets (six masks) when 0.5.0 was imported (Mark). Profile table, LUT
  values and preset settings unchanged (version text only).

## 0.5.0 - 2026-11-27
- Profile renamed "Gold 200 + Endura" (was "Gold 200 Print"; Mark); files now Gold200_Endura.xmp and
  Gold200_Endura*.cube. The profile keeps its internal ID, so photos using it keep it; delete the old
  Gold200_Print.xmp if you installed it by hand. Profile table and LUT values unchanged.
- Grain presets: three luminance-range masks ("Grain shadows", "Grain midtones", "Grain highlights") instead of six
  (Mark: "six seems excessive"); shapes fitted by tools/fit_masks.py 1.0. The tone curve, the strength at middle gray
  and the global Amount are unchanged; the masks follow the curve more closely (within 0.4 8-bit levels, was 0.75).
- presets.py 1.3 (1.2 kept as old/presets_1.2.py); build.py and check.py 0.5.0.

## 0.4.0 - 2026-11-27
- Grain now varies with tone (Mark: grain should "behave correctly based on the luminosity values"): each G200 Grain
  preset is a small global Amount plus six luminance-range masks ("Grain L* 20" ... "Grain L* 95") so print graininess
  follows the film and print - T-MAX's method (|d print / d negative density| x Selwyn's sqrt(density)) on Gold's own
  print model. Strongest around middle gray (x1.02 peak at input L* 56), x0.3 at L* 20, x0.4 at L* 90, almost none in
  the deepest shadows. Strength at middle gray unchanged from 0.3.0 (35 mm 56 / 76 / 91, 120 39 / 53 / 63); masks fit
  the curve within 0.75 8-bit levels. Lightroom's mask behavior as measured for T-MAX.
- Note: applied presets add masks. To change grain presets, delete the "Grain L*" masks in the Masking panel first;
  G200 Grain Off resets the global grain only.
- presets.py 1.2 (1.1 kept as old/presets_1.1.py); build.py and check.py 0.4.0.
- Profile and LUTs: unchanged except the version in their text.

## 0.3.0 - 2026-11-27
- Grain presets stronger and coarser (Size 70, was 14): G200 Grain 35mm 12MP / 24MP / 42MP = Amount 56 / 76 / 91 (was
  15 / 21 / 25); G200 Grain 120 = 39 / 53 / 63 (was 11 / 15 / 18). 0.2.0's level, anchored on Kodachrome 64's grain,
  was too weak (Mark: Gold's grain is "pretty visible at standard viewing distances. These, not so much"). The level now
  comes from Mark's measured visibility thresholds in Lightroom (grain just visible at Amount 60 / 50 / 40 / 35 / 28 for
  Size 14 / 25 / 40 / 55 / 70, 24 MP middle gray, full-screen view 19 in. wide at 25 in.) and Kodak's Print Grain Index
  scale (25 = visual threshold; Gold 200 59 for 35 mm and 47 for 120 at that view; 2 units per 6 % granularity), so
  35 mm is 2.73x and 120 1.88x the just-visible grain. Size 70 is a choice: Kodak gives no clump size, and smaller
  Sizes cannot reach Gold's grain within Lightroom's Amount limit of 100 at 42 MP.
- presets.py 1.1 (1.0 kept as old/presets_1.0.py); build.py and check.py 0.3.0.
- Profile and LUTs: unchanged except the version in their text.

## 0.2.0 - 2026-11-26
- New: grain presets in the preset group "Gold 200" - G200 Grain 35mm and G200 Grain 120, each in 12MP / 24MP / 42MP
  versions (Amount 15 / 21 / 25 and 11 / 15 / 18; Size 14, Frequency 50), and G200 Grain Off. Relative strengths come from
  Kodak's Print Grain Index (E-7022: 44 for 35 mm, 33 for 120 at 4x6; 2 units per 6 % granularity) and the file-size
  factors measured in Lightroom for T-MAX. The overall level is a choice: Kodak publishes no rms granularity for Gold 200,
  so 35 mm at 24 MP starts at the Kodachrome 64 grain measured in Lightroom (Mark, 2026-11-26), to be set by eye in testing.
- Profile and LUTs: unchanged except the version in their text (tables and LUT values identical to 0.1.0).
- presets.py 1.0; build.py and check.py 0.2.0 (presets rebuilt and compared, Amounts checked against the rule).

## Repository only (2026-11-26, no release)
- README.md: the paper note corrected - EDGE Paper (Kodak E-7020) also has published curves and dye spectra.
  Profile and LUTs unchanged; check.py reads the version from the first numbered entry.

## 0.1.0 - 2026-11-26
- First version (test build, not released): profile "Gold 200 Print" (group "Gold 200") and LUTs in sRGB, Display P3
  and ProPhoto. Model: Gold 200 negative (Kodak E-7022, revised 06-23) printed on Endura Premier paper (Kodak E-4070,
  revised 3-13); see README.md for the steps and the choices.
- data/: Kodak curves digitized from the data sheets' vector paths (tools/digitize_datasheets.py 1.0);
  adobe_standard_grayscale_measured.csv copied from tmax100/data (same measurement).
- check.py 0.1.0: rebuild comparison, Kodak-data sanity (ISO speed 195 from the curves; red density 0.92 at
  Log H Ref), neutral grays, profile/LUT agreement, version and privacy checks.
