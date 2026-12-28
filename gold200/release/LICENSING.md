# Licensing

Copyright 2026 Mark Rouleau.

**This folder differs from the other films.** From version 2.0 its film color is fitted to measurements published under CC BY-SA 4.0, so the release
carries that license too. It allows commercial use, resale included, if credit is given and the same license is kept.
Versions up to 1.5 did not use those measurements and stay under CC BY-NC 4.0 (their files are in the releases gold200-v1.5 and earlier).

| What | License | File |
|---|---|---|
| Build, check and tool code (*.py) | MIT | LICENSE |
| Profiles, presets and recipes (.xmp), .cube LUTs, the guide, and the fitted film numbers in negative_model.py (LAYER, LIMIT) | Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0) | LICENSE-CONTENT |
| data/film_exposure_map_reds.csv | Fitted by this project from Kodak's sensitivity curves and Munsell chip reflectances (CC BY 4.0, below). The reflectances are not included. | |
| data/camera_map.csv | Fitted by this project from Adobe Standard's rendering, published camera sensitivities, Kodak's film sensitivities and paint-chip reflectances (below). The sources are not included. | |
| Other data files in data/ | Curves digitized from Kodak's published data sheets (E-7022, E-4070, E-7020, 0087/00) and measurements of Lightroom. Facts, offered as-is with credit to their sources. | |

If you share the profiles or something made from them, credit Mark Rouleau and Paulo Cunha Martins - Alchemy Color (Athanor 2027), link to
https://creativecommons.org/licenses/by-sa/4.0/, say what you changed, and keep the same license. Photos you edit with the profiles are yours.

## Credits
- **Film measurements:** Paulo Cunha Martins - Alchemy Color, Athanor 2027, https://github.com/alchemy-color/athanor (CC BY-SA 4.0): camera densities of color
  charts on Gold 200, chart reflectances, light and camera spectra. Changes: a correction for how the film's layers act on each other
  was fitted to them. The measurements are not included.
- **Paint chips:** Munsell reflectances from https://github.com/OwlMightyCh/film-scan-calibration (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/).
  Changes: reds were fitted to them, and the average hue error of greens was measured with them.
- **Camera sensitivities:** Academy Software Foundation, rawtoaces-data (Apache-2.0).

## Trademarks
"Inspired by Kodak Gold 200 film": the film is named only to say what the profiles emulate.
Kodak, Gold, Endura, Ektacolor and Edge are trademarks of their respective owners. This independent project is not affiliated with,
sponsored or endorsed by Eastman Kodak Company or Kodak Alaris. Adobe, Lightroom and Camera Raw are trademarks of
Adobe; the profiles are independent and not made or endorsed by Adobe.

## Not included
Kodak's data sheets themselves are not part of the repository (only the curves read from them). No data, images or
settings from other film-emulation products or vendors are part of this project or its repository.
