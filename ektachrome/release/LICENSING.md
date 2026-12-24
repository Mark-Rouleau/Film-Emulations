# Licensing

Copyright 2026 Mark Rouleau.

| What | License | File |
|---|---|---|
| Build, check and tool code (*.py) | MIT | LICENSE |
| Profiles and presets (.xmp), .cube LUTs, the guide | Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0) | LICENSE-CONTENT |
| Data files in data/ | Curves read from Kodak's published data sheets (below). Facts, offered as-is with credit to their sources. | |

CC BY-NC 4.0 lets anyone use, share and adapt the profiles for non-commercial purposes with credit.
Using the profiles to edit your own photos, including photos you sell, is using them, not selling them.
Selling or bundling the profiles or LUTs themselves needs separate permission from the copyright holder.

## Sources of the data
- data/ektachrome64_1977_*.csv: our own traces of Kodak publication E-77 "Kodak Color Films" (December 1977), data sheet
  DS-14, KODAK EKTACHROME 64 Professional Film (Daylight), EPR: characteristic curves, spectral sensitivity, spectral dye
  density. Kodak's publication is not part of this repository.
- data/e100_*.csv: our own traces of Kodak Alaris publication E-4000, KODAK PROFESSIONAL EKTACHROME Film E100 (August
  2018), read from the PDF's vector paths. Research data; no shipped file uses them.
- data/dye_bleach_characteristic.csv, _sensitivity.csv, _dyes.csv: our own traces of Ilford, "Technical Information ILFOCHROME
  MICROGRAPHIC" (undated). Ilford's publication is not part of this repository.
- data/film_exposure_map_accurate.csv, _adobe.csv: numbers fitted by tools/fit_exposure_maps.py. The reds use reflectances of
  Munsell chips by OwlMightyCh, github.com/OwlMightyCh/film-scan-calibration, licensed CC BY 4.0
  (https://creativecommons.org/licenses/by/4.0/); changes: used in a fit, the reflectances themselves are not included. The
  second map also uses published camera sensor data (Academy, github.com/ampas/rawtoaces-data) and measures how Adobe Standard
  renders colors; no Adobe file is included. data/adobe_sky_colors.csv: the same measurement for daylight skies.
- src/dye_bleach.py, RED_LO: one number read from the NIST Reference Data Set of Human Skin Reflectance (Cooksey, Allen and Tsai, 2017,
  doi 10.6028/jres.122.026) by tools/fit_red_limits.py; the data set is not part of this repository.
- data/magazine_page_gamut.csv: numbers computed by tools/magazine_page_gamut.py from Fogra's FOGRA39 characterization data (December 2006,
  ISO 12647-2:2004/Amd 1). Fogra's data file is not part of this repository.
- data/*_statusA_map.csv: numbers fitted by tools/statusa_map.py and tools/dye_bleach_data.py through the Status A spectral products of
  ANSI/ISO 5-3-1995 (the standard's table is not part of this repository).
- data/lrc_fill_flash_template.xmp and data/lrc_grain_mask_template.xmp: Mark Rouleau's own Lightroom-saved presets (the
  same files as the other films' templates); CC BY-NC 4.0 as the presets.

## Trademarks
"Inspired by Kodak EKTACHROME 64 film": the film is named only to say what the profile emulates.
Kodak, Ektachrome, Cibachrome and Ilfochrome are trademarks of their respective owners. This independent project is not affiliated with,
sponsored or endorsed by Eastman Kodak Company or Kodak Alaris. Adobe, Lightroom and Camera Raw are trademarks of
Adobe; the profiles are independent and not made or endorsed by Adobe.

## Not included
Kodak's and Ilford's publications, the standards' tables, Adobe's camera profiles, other people's slide scans and target data used only for comparison
during development are not part of this repository. No data, images or settings from other film-emulation products
or vendors are part of this project or its repository.
