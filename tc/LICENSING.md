# Licensing

Copyright 2026 Mark Rouleau.

| What | License | File |
|---|---|---|
| Build, check and tool code (*.py) | MIT | LICENSE |
| Profiles and presets (.xmp), .cube LUTs, the guide | Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0) | LICENSE-CONTENT |
| Data files in data/ | Curves read from historical sources (below). Facts, offered as-is with credit to their sources. | |

CC BY-NC 4.0 lets anyone use, share and adapt the profiles for non-commercial purposes with credit.
Using the profiles to edit your own photos, including photos you sell, is using them, not selling them.
Selling or bundling the profiles or LUTs themselves needs separate permission from the copyright holder.

## Sources of the data
- data/lrc_fill_flash_template.xmp (2.1): Mark Rouleau's own Lightroom-saved preset, the template of TC Fill Flash
  (the same file as the other films' fill-flash templates); CC BY-NC 4.0 as the presets.
- data/dyes_1938_standard.csv: Technicolor's 1938-39 standard production dye curves, read from the George Eastman
  Museum's scans. Cite: 49 - [Dyes, Miscellaneous], 1940, Box: AT-165, Folder: 49. Dr. John Andreas Collection,
  Technicolor collections, MID-SPP002. Moving Image Department. George Eastman Museum. The museum allows the use of
  the information with credit; the scans themselves are not part of this repository.
- The empirical corrections in build.py were fitted to the Munsell matches in a 1953 Technicolor Research Department
  report in the same collection (Box AT-109, Folder 27).
- data/wratten_1928_32_58.csv: Eastman Kodak Company, Wratten Light Filters, 9th ed., 1928.

## Trademarks
The profiles are named "TC". The Technicolor process is named only to say what the profiles are modeled on.
Technicolor is a trademark of its owner. This independent project is not affiliated with, sponsored or endorsed by
the owner of the Technicolor brand, or by the George Eastman Museum. Adobe, Lightroom and Camera Raw are trademarks of
Adobe; the profiles are independent and not made or endorsed by Adobe.

## Not included
The museum's scans, other archives' photographs of film frames and other researchers' measurements used only for
comparison during development are not part of this repository. No data, images or settings from other
film-emulation products or vendors are part of this project or its repository.
