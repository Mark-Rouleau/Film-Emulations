# Changelog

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
