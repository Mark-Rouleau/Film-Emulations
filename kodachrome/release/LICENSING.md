# Licensing

Copyright 2026 Mark Rouleau.

| What | License | File |
|---|---|---|
| Build and check code (build.py, check.py, src/*.py) | MIT | LICENSE |
| Profiles, presets, recipes (.xmp), .cube LUTs, profile tables (tables/), the user guide (PDF and its source text) | Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0) | LICENSE-CONTENT |
| Data files in data/ | Our traces of curves in Kodak's published data sheets (E-55, E-88), and numbers fitted from them. Facts, offered as-is with credit to their sources (data/SOURCES.txt). | |

CC BY-NC 4.0 lets anyone use, share and adapt the profiles for non-commercial purposes with credit.
Using the profiles to edit your own photos, including photos you sell, is using them, not selling them.
Selling or bundling the profiles, presets, recipes or LUTs themselves needs separate permission from the copyright holder.

## Third-party data used in a fit
data/print_exposure_map_*.csv: the reds use reflectances of Munsell chips by OwlMightyCh, github.com/OwlMightyCh/film-scan-calibration,
licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/); changes: used in a fit, the reflectances themselves are not
included. The "adobe" maps also use published camera sensor data (Academy, github.com/ampas/rawtoaces-data) and measure how Adobe
Standard renders colors; no Adobe file is included.

## Trademarks
"Inspired by Kodak Kodachrome film": the film is named only to say what the profiles emulate.
Kodak, Kodachrome, Cibachrome and Ilfochrome are trademarks of their respective owners. This independent project is not affiliated with,
sponsored or endorsed by Eastman Kodak Company or Kodak Alaris.

## Not included
No images, settings or data from other film-emulation products or vendors are part of this
project or its repository. The measurement images (archive scans, museum print photos, family slides), Kodak's Q-60 K3
target data and Adobe's DNG SDK tone table were used during development and are not redistributed (see CREDITS.md).
