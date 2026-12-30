# B&W film profiles inspired by Kodak T-MAX 100 (Lightroom / Camera Raw) - v1.3

![Two classic cars in Havana with TMax100 D76 Normal; small below, with Adobe Standard](../samples/tmax100.jpg)

*Large: the profile "TMax100 D76 Normal". Small: the same photo with Adobe Standard; nothing else changed. Photo: [Franklin Aguilar Matos](https://discuss.pixls.us/t/cars-and-colors-in-havana-to-play-with/39870), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), cropped ([details](../samples/README.md)).*

## Where the files are (repository)
- profiles/, presets/, cubes/ and guide/TMax100_for_Lightroom_Guide.pdf are the shipped files, built from this folder's
  source. Build: python3 build.py; python3 grain.py; python3 acutance.py; python3 extras.py; python3 cube.py;
  (cd guide; python3 make_guide.py). Test: test_profiles.py, test_grain.py, test_cubes.py, test_repo.py (non-zero exit on failure).
  Package: python3 package.py -> dist/ (install zip and source zip).

## Install
For a first install, use **File > Import Develop Profiles and Presets** in Lightroom Classic (Develop module), or **File > Import Profiles & Presets**
in Lightroom, and choose the downloaded zip. [All steps](../README.md#installing).

The zip installs the 15 profiles (groups "TMax 100 Normal", "Pushed", "Soft"), the two
grain presets (35mm, 120), the two film sharpness presets (for cameras with and without an anti-aliasing filter, 1.2),
the edge burn, fill flash (1.0) and reset presets (all in the preset group "TMax 100"), and 12 one-click recipes
(group "TMax 100 Recipes", 1.3).
TMax100 Fill Flash lights near subjects like an on-camera fill flash half a stop under the ambient light (Depth Range
mask intersected with a radial; needs a recent Lightroom with Depth Range masking); it is a photo technique and a
starting point - the Fill flash mask's Amount slider sets the flash power; move or rotate the radial, change the depth mask's feathering or widen the radial's feather per photo. The guide PDF is in
the zip too. Upgrading: first delete tmax*.xmp from Camera Raw's Settings folder (1.2 renamed the preset files to
TMax100_<Name>.xmp, TMax100 Acutance to TMax100 Film Sharpness and TMax100 No-AA Sharpening to TMax100 Film Sharpness
No-AA, internal IDs kept; 1.0 replaced the 12MP / 24MP / 42MP grain presets with 35mm / 120; 0.18.0 retired the Push+1
profiles; keep tmax100_d76-ei200_*.xmp if you still want them).

## LUTs for other software
The cubes/ folder in the release zip: every profile as a .cube, same model, in three color spaces (0.18.0):
cubes/ sRGB (33 points), cubes/Display P3/ (33 points), cubes/ProPhoto/ (ProPhoto RGB, gamma 1.8, 65 points).
A .cube has no color-space tag: use the one that matches the document. Results depend on the app (the LUTs are
built on Lightroom's Adobe Standard rendering); see the guide.
Lightroom ignores the .cube files when importing the zip.

## Recipes (1.3)
Twelve one-click recipes (group "TMax 100 Recipes", recipes/, written by recipes.py): three looks (D76 Normal, Pushed,
Soft; no filter) x negative format (35mm, 120) x camera type (AA: with an anti-aliasing filter; No-AA: without), e.g.
"TMax100 Pushed 120 No-AA". Each recipe is built from the shipped files: the profile (embedded as Lightroom stores it),
the grain preset for its format with the same masks and IDs, and the film sharpness settings for its camera type;
test_grain.py checks every recipe against its parts. No edge burn or fill flash (taste, per photo); no Amount slider.
For a filter, apply the recipe and then pick the filtered profile. Mark, 2026-12-13: recipes "as a one-click
convenience".

## Grain and film sharpness presets (optional)
Grain by negative size (1.0): "TMax100 Grain 35mm" and "TMax100 Grain 120" (0.69x, finer), for any file size;
strength varies with tone via two luminance-range masks. Film sharpness by camera (1.2): "TMax100 Film Sharpness"
(cameras with an anti-aliasing filter: global Texture +15 for T-MAX's edge effect plus Lightroom's raw default Sharpening
40 / 1.0 / 25) and "TMax100 Film Sharpness No-AA" (cameras without one: Texture +15 and Sharpening 12 / 1.0 / 25).
Kodak's MTF divided by a modeled sensor, fitted to Lightroom's measured responses (Kodachrome 2.3's method; T-MAX
resolves more than a sensor, so no blur); the same two settings fit 120 negatives. Grain and sharpness work with every
profile and with each other.

## How it was made
A black-and-white profile has two jobs: decide how each color becomes a shade of gray, and set the tone. Both come
from Kodak's T-MAX 100 data sheet (F-4016), digitized. The gray conversion multiplies the film's published spectral
sensitivity by each filter's transmission (none, yellow, red, green, blue) under daylight, so a red filter darkens
blue skies by as much as the film and filter would; the filter factors Kodak lists were used only to check the result.
The tone follows Kodak's characteristic curves for D-76 development - normal, the two-stop push (Pushed) - printed on a
modeled grade-2 paper (grade 1 for Soft), with middle gray, black and white kept in place. Lightroom's own starting
rendering (Adobe Standard), measured from a chart, is undone first, so the profiles work the same for any camera.

The presets follow the same rule. Grain varies with tone as the film's does: Kodak's rms granularity of 8, scaled by
negative density (Selwyn's law) and by how steeply the print renders each tone, applied with luminance masks; 120 film
gets 0.69x the 35 mm grain (Kodak's Print Grain Index rule for a larger negative). The overall grain strength is a
choice and is labeled as one. The film sharpness presets reproduce the edge effect in Kodak's MTF curve (up to
+13 % for medium-fine detail) with Texture +15, matched to Lightroom's measured Texture response, and set the
sharpening for the camera type (with or without an anti-aliasing filter), fitted the same way from Kodak's MTF and a
modeled sensor. test_profiles.py, test_grain.py and test_cubes.py rebuild and
check every shipped file.

## What they are
Camera-independent Look profiles (no per-camera base profile). Each one turns the image to gray using
weights derived from the film's spectral sensitivity times a filter's transmission, under daylight.
Filters keep exposure (as if you compensated for the filter factor). Tone follows a T-MAX 100
negative (D-76) printed on normal grade-2 paper; middle gray, white and black stay anchored.

## Provenance (for licensing)
- CIE observer: Wyman/Sloan/Shirley 2013 analytic fit (published math). Illuminant: Planck 5003 K.
- Reflectances: synthetic, generated in build.py. Filters: parametric models defined in build.py.
- Table format: own encoder; format cross-checked against the MIT-licensed mini-film decoder.
- Film data: Kodak F-4016 spectral sensitivity curve (T-MAX 100), digitized; filter factors from the
  same sheet used only as calibration targets. No data from other film-emulation products.
- Tone: F-4016 D-76 characteristic curves (digitized); Adobe Standard tone measured from your own
  chart; paper model and printing choices are original (tone.py).
- Wording: "Inspired by Kodak T-MAX 100 film" (the film is named only to describe what is emulated);
  trademark notice in the guide, profiles' descriptions, cubes and LICENSING.md. Umbrella brand name: pending (Mark).
- previews/ (third-party comparison renders and test chart) is private and not in the source zip.

## License
Code MIT (LICENSE); profiles, presets, LUTs and guide CC BY-NC 4.0 (LICENSE-CONTENT). See LICENSING.md.

## Rebuild / test
    python3 build.py
    python3 test_profiles.py path/to/chart.png   # non-zero exit on any regression
    python3 test_repo.py                         # guide rebuilds the same; privacy / data scan; sharpness fit
    python3 package.py                           # builds and verifies both zips
