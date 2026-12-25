# Licensing

Copyright 2026 Mark Rouleau.

| What | License | File |
|---|---|---|
| Build, check and tool code (*.py) | MIT | LICENSE |
| Profiles, presets and recipes (.xmp), .cube LUTs, the guide | Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0) | LICENSE-CONTENT |
| Data files in data/ | Curves read from Kodak's published data sheets and measurements from a published thesis (below). Facts, offered as-is with credit to their sources. | |

CC BY-NC 4.0 lets anyone use, share and adapt the profiles for non-commercial purposes with credit.
Using the profiles to edit your own photos, including photos you sell, is using them, not selling them.
Selling or bundling the profiles or LUTs themselves needs separate permission from the copyright holder.

## Sources of the data
- data/kodalith_characteristic.csv: our own traces of Kodak Polychrome Graphics TI1105, KODALITH Ortho Films 2556, 6556, Type 3 (revised 7-01).
- data/el_camera_sensitivity.csv: our own trace of Kodak Polychrome Graphics TI2104, KODAK EL Camera Film (revised 7-01).
- data/camera2000_sensitivity.csv: our own trace of Kodak Polychrome Graphics TI1995, KODAK Camera 2000 Film (revised 7-01). Comparison only.
- data/kodalith_mtf.csv: numbers from Tables 1-8 of G. C. Elie, "Direct Measurement of the Optical Modulation Transfer Function of
  Non-Developed Emulsions", thesis, Rochester Institute of Technology, June 1977 (repository.rit.edu).
- tools/holdout_test.py reads, but this repository does not include, reflectances from github.com/OwlMightyCh/film-scan-calibration (CC BY 4.0):
  Munsell chips measured at the University of Eastern Finland, and the NIST Reference Data Set of Human Skin Reflectance (Cooksey, Allen and
  Tsai, 2017, doi 10.6028/jres.122.026).

## Trademarks
"Inspired by Kodak Kodalith Ortho film": the film is named only to say what the profiles emulate.
Kodak, Kodalith and T-MAX are trademarks of their respective owners. This independent project is not affiliated with, sponsored or endorsed
by Eastman Kodak Company or Kodak Alaris. Adobe, Lightroom and Camera Raw are trademarks of Adobe; the profiles are independent
and not made or endorsed by Adobe.

## Not included
Kodak's data sheets, the thesis, the reflectance data and the photographs used for testing are not part of this repository. No data, images
or settings from other film-emulation products or vendors are part of this project or its repository.
