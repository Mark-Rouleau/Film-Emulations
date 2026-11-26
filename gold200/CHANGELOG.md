# Changelog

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
