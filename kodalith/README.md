# Black-and-white profiles inspired by Kodak Kodalith Ortho film (Lightroom / Camera Raw) - v1.0

![Two classic cars in Havana with Kodalith D-11 Scan; small below, with Adobe Standard](../samples/kodalith.jpg)

*Large: the profile "Kodalith D-11 Scan". Small: the same photo with Adobe Standard; nothing else changed. Photo: [Franklin Aguilar Matos](https://discuss.pixls.us/t/cars-and-colors-in-havana-to-play-with/39870), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), cropped ([details](../samples/README.md)).*

Two high-contrast black-and-white profiles. Kodalith Ortho was a graphic-arts film, made to turn artwork into pure black and
white. Developed in KODAK D-11 instead of its own developer it stays very hard but keeps some gray, and because it is blind to red,
reds go black. "Kodalith D-11 Scan" is that negative scanned; "Kodalith D-11 Print" is the same negative printed on ordinary paper.

## What you get
- Profile **Kodalith D-11 Scan** (group "Kodalith"): the main look. Deep blacks, clean whites, about 3 stops of gray between them.
- Profile **Kodalith D-11 Print** (same group): nearly pure black and white, about 1 stop of gray. A graphic look, hard on faces.
- Presets: **Kodalith Film Sharpness 35mm** (any camera), **Kodalith Film Sharpness 4x5 No-AA** (cameras without an anti-aliasing
  filter) and **Kodalith Reset**.
- Recipes (group "Kodalith Recipes", one click): **Kodalith D-11 Scan 35mm** and **Kodalith D-11 Print 35mm** = the profile + Film
  Sharpness 35mm.
- .cube LUTs of both profiles in sRGB, Display P3 and ProPhoto RGB.

## Install
For a first install, use **File > Import Develop Profiles and Presets** in Lightroom Classic (Develop module), or **File > Import Profiles & Presets**
in Lightroom, and choose the downloaded zip. [All steps](../README.md#installing).

## How to use it
1. White-balance so grays are neutral, then pick a profile.
2. Set **Exposure** by eye. It is the main control: with a film this steep it decides what goes black and what goes white. On the
   print a third of a stop is a visible step.
3. Optional: a sharpness preset. Work from raw files: the steep curve also enlarges noise and 8-bit banding.

## How it was made
- **Tone (data):** Kodak Polychrome Graphics data sheet TI1105 (2001) prints characteristic curves for Kodalith Ortho Type 3 in KODAK
  D-11 at 2, 2 1/2 and 3 minutes. They were traced from the sheet's images, to about 0.01 in log exposure and 0.02 in density. The
  profiles use 2 minutes, the softest: slope 4.4, against about 9 in Kodalith developer and about 0.6 for an ordinary film.
- **Color response (stand-in):** the same sheet marks Kodalith's spectral sensitivity "To be Supplied", and none was found elsewhere.
  The profiles use KODAK EL Camera Film (TI2104), an orthochromatic Kodak film whose sheet lists the same developers, D-11 and
  Kodalith. It is strongest in green, about 1.7 stops weaker in blue, and nearly blind past about 580 nm. A second sister film, KODAK
  Camera 2000 (TI1995), gives nearly the same result except in oranges and strong reds.
- **From your camera to the film:** Lightroom's default tone is undone to get back to scene light, and three weights turn the
  color into one exposure (red -0.18, green 0.73, blue 0.45). Checked on measured colors not used in the fit
  (tools/holdout_test.py), median / 90th percentile error in stops: 100 skin tones 0.04 / 0.05, 1,600 glossy Munsell chips
  0.04 / 0.10, the strong reds among them 0.14 / 0.32. That tests scene colors; a camera profile's own color errors come on top.
- **Scan:** the negative's whole density range, from clear film to the end of Kodak's curve, in a straight line to display brightness.
- **Print:** the generic grade 2 paper of the T-MAX 100 profiles.
- **Sharpness (data):** Kodalith Type 3's optical MTF was measured in eight runs by Glen C. Elie (thesis, Rochester Institute of
  Technology, 1977). Set against a modeled camera sensor and Lightroom's measured sharpening, as for the other films
  (tools/fit_film_sharpness.py): on a 35 mm frame the film holds less fine detail than a digital file, so sharpening is off; on a 4x5
  sheet the best setting is 10 without an anti-aliasing filter, and Lightroom's default with one.

## Choices (not set by data)
- The straight line from density to brightness in the scan; a real scan depends on its operator.
- 18 % gray stays at Lightroom's middle gray; in the print it sits at film density 0.75 (lower, on the curve's gentler foot, would print a little softer).
- D-11 at 2 minutes rather than 2 1/2 or 3, which are a little harder.

## Known limits
- The color response is another film's. Kodalith's own speed ratings hint that it may be somewhat more sensitive to blue; that is
  weak evidence, and it is not corrected. The stand-in's chart starts at 431 nm; below that it is held flat.
- The MTF was measured on undeveloped film in red light: edge effects from development are not in it.
- **No grain preset.** No granularity figure for Kodalith was found. In the scan the same film grain would show at roughly a
  quarter of its strength in a T-MAX 100 print, because the scan spreads a very large density range over the picture.
- **No softer version.** Photographers also developed Kodalith in softer developers such as D-76. No measured curve for that was
  found, so it is not included.
- Not compared with a real Kodalith photograph.

## Files
build.py (builds release/), src/kodalith_model.py (the model), presets.py (presets and recipes), make_guide.py, check.py, data/ (traces and
measurements), tools/ (sharpness fit, holdout test, tracing record). Uses tmax100's paper model, Lightroom curve and table writer.

See LICENSING.md. Inspired by Kodak Kodalith Ortho film. Kodak and Kodalith are trademarks of their respective owners; this independent
project is not affiliated with, sponsored or endorsed by Eastman Kodak Company or Kodak Alaris.
