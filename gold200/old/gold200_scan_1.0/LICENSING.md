# Licensing

Copyright 2026 Mark Rouleau.

**This folder differs from the other films.** Its color was fitted to measurements published under CC BY-SA 4.0, so the profile, the LUTs and the
guide carry that license too. It allows commercial use, resale included, if credit is given and the same license is kept.

| What | License | File |
|---|---|---|
| Build, check and tool code (*.py) | MIT | LICENSE |
| Profile (.xmp), .cube LUTs, the guide, and the fitted film numbers in scan_model.py (LAYER, LIMIT) | Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0) | LICENSE-CONTENT |
| data/camera_map.csv | Fitted by this project from Adobe Standard's rendering, published camera sensitivities, Kodak's film sensitivities and paint-chip reflectances (sources below). The sources themselves are not included. | |

If you share the profile or something made from it, credit Mark Rouleau and Paulo Cunha Martins - Alchemy Color (Athanor 2027), link to
https://creativecommons.org/licenses/by-sa/4.0/, say what you changed, and keep the same license. Photos you edit with the profile are yours.

## Credits
- **Film measurements:** Paulo Cunha Martins - Alchemy Color, Athanor 2027, https://github.com/alchemy-color/athanor (CC BY-SA 4.0): camera densities of color
  charts on Gold 200, chart reflectances, light and camera spectra. Changes: a correction for how the film's layers act on each other
  was fitted to them. The measurements are not included.
- **Paint chips:** Munsell reflectances from https://github.com/OwlMightyCh/film-scan-calibration (CC BY 4.0). Changes: reds were fitted to them.
- **Camera sensitivities:** Academy Software Foundation, rawtoaces-data (Apache-2.0).
- **Film curves and sensitivities, paper sensitivities:** Kodak publications E-7022 and E-7020, as traced in ../gold200/data.

## Trademarks
"Inspired by Kodak Gold 200 film": the film is named only to say what the profile emulates.
Kodak, Gold, Ektacolor and Edge are trademarks of their respective owners. This independent project is not affiliated with, sponsored or endorsed by
Eastman Kodak Company or Kodak Alaris. Adobe, Lightroom and Camera Raw are trademarks of Adobe; the profile is independent and not made or
endorsed by Adobe.

## Not included
No data, images or settings from other film-emulation products or vendors are part of this folder.
