# Changelog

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
