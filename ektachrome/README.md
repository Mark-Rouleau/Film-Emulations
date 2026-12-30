# Slide profile inspired by Kodak EKTACHROME 64 (Lightroom / Camera Raw) - v1.2

![Two classic cars in Havana with E64 Slide; small below, with Adobe Standard](../samples/ektachrome.jpg)

*Large: the profile "E64 Slide". Small: the same photo with Adobe Standard; nothing else changed. Photo: [Franklin Aguilar Matos](https://discuss.pixls.us/t/cars-and-colors-in-havana-to-play-with/39870), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), cropped ([details](../samples/README.md)).*

Three Lightroom profiles. "E64 Slide" renders a photo the way a fresh, unfaded KODAK EKTACHROME 64 slide of the first
E-6 generation (1977) would have: built from Kodak's own published data for the film, not from memory of how it looked. "E64 Dye-Bleach
Print" is that slide printed directly on a silver-dye bleach material, from the maker's published data. "E64 Magazine Print" is the slide as a magazine printed it.

## What you get
- Profile **E64 Slide** (group "Ektachrome"): wide color (ProPhoto table).
- Profile **E64 Dye-Bleach Print** (same group): deeper shadows, brighter highlights, stronger reds that keep the slide's detail, bolder greens that stay natural in the shadows (1.2).
- Profile **E64 Magazine Print** (same group; a preset in 1.0): the page's lighter black, and only the colors its inks print.
- Presets: **E64 Film Sharpness** (the film's sharpness, from Kodak's MTF data), **E64 Grain 35mm** (the film's grain, from
  Kodak's measured granularity) and **E64 Fill Flash**.
- Recipes (group "Ektachrome Recipes", one click): **E64 Slide 35mm** = E64 Slide + E64 Film Sharpness + E64 Grain 35mm;
  **E64 Magazine Print 35mm** and
  **E64 Dye-Bleach Print 35mm** = those profiles + the same two presets. Built from the presets and profiles (recipes.py), so they
  always equal their parts; same masks as the presets, so applying a preset on top adds no second mask.
- .cube LUTs of the three profiles in sRGB, Display P3 and ProPhoto RGB.

## Install
For a first install, use **File > Import Develop Profiles and Presets** in Lightroom Classic (Develop module), or **File > Import Profiles & Presets**
in Lightroom, and choose the downloaded zip. [All steps](../README.md#installing).
If you have an earlier version, read the upgrade notes in [`release/README.txt`](release/README.txt) first.

## How to use it
1. Set exposure with Lightroom's Exposure slider only; leave Contrast, Highlights, Shadows, Whites and Blacks at 0 (the
   profile supplies the tone).
2. White-balance so grays are neutral. The profile adds the film's slight cool cast on top: if your white balance is
   already cool, the cast will look stronger, as it would on a real slide.
3. Pick a profile. 4. Optional: add the presets.
5. If dark areas block up in the dye-bleach print, open Shadows or dodge with a brush mask, as a printer would.

## How it was made
- **Data:** Kodak publication E-77 (December 1977), data sheet DS-14 for EKTACHROME 64 Professional (EPR; the consumer
  Ektachrome 64 shares its data). Its charts were traced from a page scan, corrected for the scan's slight skew and
  calibrated on each chart's own tick marks. Checks against numbers Kodak states separately: the ISO speed computed from
  the traced curves is 64.2 (box speed 64), and the dyes, normalized as Kodak drew them, give a visual density of 0.998
  under D50 (Kodak: 1.0).
- **The dyes** were also checked against Kodak's own measured colors of its Ektachrome target (Q-60E batch data,
  1993-2007): each single-dye scale matches our traced dye in hue within a few degrees.
- **The model** (src/ekta_model.py) undoes Lightroom's default tone to get back to scene light, exposes the film's three
  layers with Kodak's spectral sensitivities, develops them with Kodak's characteristic curves, and views the slide's
  dyes under D50. Middle gray sits where Kodak's speed point and a standard exposure meter put an average scene.
- **Camera to film (1.1):** two maps (tools/fit_exposure_maps.py), used half and half: from scene color, with reds fitted to
  measured paint chips instead of idealized spectra, and from the color Adobe Standard hands to a profile, over 46 cameras.
  Median error over the cameras on colors not used in the fit, 1.0 -> 1.1 (Oklab x100): Academy 190 2.21 -> 1.98 (its reds
  3.21 -> 2.51), matt Munsell reds 2.41 -> 1.62, leaves 1.99 -> 1.44, skies 0.73 -> 0.54; 42 of 46 cameras better on average, none
  worse by more than 0.14.
- **The dye-bleach print (1.1, src/dye_bleach.py):** the slide's spectrum exposes the print material's three layers (its
  published sensitivity), its curves and dyes make the print. The curves are of the maker's film version; the exposure axis is
  stretched to the contrast published for the medium-grade paper (midtone contrast 1.15, exposure range 2.05: the print has 1.12
  and 1.99). Since 1.2 strong reds take their lightness from the slide, keeping the print's hue and strength: the print's cyan runs
  out at about middle brightness, so without this every bright vivid red printed as the same flat red. A printing choice (printers
  used red-filter masks); measured skin tones move by 0.14 at most (Oklab x100, invisible). Greens (1.2): dark leaves
  fall to the bottom of the material's curves, where red and blue run out together, and turned blue-green and far too strong. A green is
  now the slide's color times what the material does to it, and below middle gray, what it does at middle gray: about 10 % stronger
  than the slide's. Also a printing choice. A tone curve and all 24 HSL sliders on 1.1's E64 Slide missed 1.1's print by 4.7 (90th percentile, Oklab x100).
- **Prints are profiles:** a print modeled on a real material or printing condition is a profile in this project. Lightroom runs a
  preset's tone curve and color sliders before the profile, so a preset cannot act on the finished slide.
- **The cast (measured, not straight from Kodak's curves):** run through this model, Kodak's curves give every film a cool
  cast - EKTACHROME 64 the most (Oklab chroma 3.45 x100 at middle gray), but also E100, which Kodak called "neutral color
  balance" (1.98), and Kodachrome 25 / 64 (1.20 / 1.57). The part they share is taken as a property of the curves or the
  chain, not of the film: the profile keeps EKTACHROME 64's cast relative to the mean of those three (tools/reference_cast.py),
  and at the size of Kodak's own 1977 advice for bluish slides, a CC05Y filter (about 0.9; the direction - cyan-blue - stays
  the data's). With the full cast, light skin lost up to half its color and identified EKTACHROME 64 scans looked far less
  cool; at this size, skies match those scans (hue 258.0 with Adobe Standard's skies as input, scans 249.9-261.3, median 257.9).
- **Dark blues (measured correction):** Kodak's data turn blues toward violet, more the darker they are (+14 deg drift
  from light to dark blues). In two identified EKTACHROME 64 slide scans (a blue wall; a street in 1990) dark blues stay
  within about 5 deg of light ones, so dark blues are turned back 12.9 deg (fitted per scan: 13.6 / 12.2; 11.1 before the 1.1 maps), fading out by
  mid-light tones. Skies, purples, skin and grays are unchanged. Two scans from unknown scanners - a small sample.
- **Greens (1.2, borrowed correction):** strength x0.83, lightness and hue kept. Kodak's data alone gave Kodachrome 64 and 25 stronger greens
  than slide archives show (x0.82, x0.84); the same chain is used here, but I have no archive of identified EKTACHROME 64 greens, so the
  factor is their mean. A judgment, not a measurement of this film.
- **Wide color:** the table is in ProPhoto primaries, so no color the film can show is clipped in the profile.

- **E64 Magazine Print (src/magazine_page.py):** the slide on a magazine page, offset on coated paper, from the published
  characterization of that printing (FOGRA39, ISO 12647-2; the data file is free from Fogra / the ICC registry, not included).
  The page's black is far lighter than the slide's (density 1.96 vs 2.98): black point compensation, as color-managed separations
  do, fits the slide's tones between it and paper white. Colors the inks cannot reach (data/magazine_page_gamut.csv, computed by
  tools/magazine_page_gamut.py) come to the edge of what they print at the same lightness and hue. Not one magazine or year.
  In 1.0 this was a preset, fitted as if its curve acted after the profile. By calculation its black came out at about 3 % in
  Lightroom's readout instead of 11 %, visible on 10-49 % of each of six test photos; midtones and highlights were right.

## Choices (not set by data)
- Tone anchor: an average metered scene (my choice over a gray-card reading, which would print about 0.85 stop darker).
- Grain strength follows the film's measured granularity, by Kodachrome's method; grain Size 14 is a choice.
- Film sharpness: Kodak's 1977 MTF curve (traced from a scan, tools/trace_e77_mtf.py), fitted with Kodachrome's model
  (tools/fit_film_sharpness.py) after putting it on the footing of Kodak's later sheets that Kodachrome 64's preset uses
  (Texture -7; -10 on the 1977 curve as drawn) - a choice, so the films compare on one scale.
- E64 Magazine Print: black point compensation stands in for the separation craft of the period, which varied and is not
  in the data.

## Known limits
- The cast's size and the dark-blue correction rest on a handful of identified EKTACHROME 64 scans online and on Kodak's
  CC05Y advice, not on measured slides. Skin is not corrected: like every film here run from Kodak's data alone it comes
  out slightly less colorful than Lightroom's default (light skin x0.77 with the cast); Kodachrome's skin correction was
  fitted to archive scans that EKTACHROME 64 lacks.
- The dye-bleach print rests on the maker's film version of the material, whose dyes it calls typical of the family. Contrast masks for shadows,
  surface gloss and the paper base are not modeled; shadows block up as in an unmasked print. It has not been compared
  with a real print of an EKTACHROME 64 slide.
- No interlayer effects (not published), no fading (on purpose).
- The darkest saturated reds step up from black a little more than in the other films (check.py records the ceiling).
- Very saturated dark reds and magentas with almost no green come out lighter than they go in (the film's
  sensitivity overlap; Kodachrome 25 / 64 share this).

## Files
build.py (builds release/), presets.py, src/ekta_model.py (the slide), src/dye_bleach.py (the print), src/magazine_page.py (the page), tools/statusa_map.py, data/ (traces and fits).

See LICENSING.md. Inspired by Kodak EKTACHROME 64 film. Kodak and Ektachrome are trademarks of their respective
owners; this independent project is not affiliated with, sponsored or endorsed by Eastman Kodak Company or Kodak Alaris.
