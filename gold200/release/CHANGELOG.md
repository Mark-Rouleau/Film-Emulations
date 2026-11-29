# Changelog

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
