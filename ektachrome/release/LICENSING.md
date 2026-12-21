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
- data/*_statusA_map.csv: numbers fitted by tools/statusa_map.py through the Status A spectral products of
  ANSI/ISO 5-3-1995 (the standard's table is not part of this repository).
- data/lrc_fill_flash_template.xmp and data/lrc_grain_mask_template.xmp: Mark Rouleau's own Lightroom-saved presets (the
  same files as the other films' templates); CC BY-NC 4.0 as the presets.

## Trademarks
"Inspired by Kodak EKTACHROME 64 film": the film is named only to say what the profile emulates.
Kodak and Ektachrome are trademarks of their respective owners. This independent project is not affiliated with,
sponsored or endorsed by Eastman Kodak Company or Kodak Alaris. Adobe, Lightroom and Camera Raw are trademarks of
Adobe; the profiles are independent and not made or endorsed by Adobe.

## Not included
Kodak's publications, the standards' tables, other people's slide scans and target data used only for comparison
during development are not part of this repository. No data, images or settings from other film-emulation products
or vendors are part of this project or its repository.
