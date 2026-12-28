# Gold 200 Scan: a color negative profile inspired by Kodak Gold 200 (Lightroom / Camera Raw)

- v1.0
- License: **CC BY-SA 4.0**, unlike the other films here (see [LICENSING.md](LICENSING.md))

A Gold 200 negative scanned and inverted, without paper. The print of the same film is "Gold 200 Lab Print" in [`../gold200/`](../gold200/).

## What you get
- Profile **Gold 200 Scan** (group "Gold 200"): strong reds, golden yellows, redder skin, slightly darker greens, soft cyans, deep shadows with full black.
- .cube LUTs in sRGB, Display P3 and ProPhoto RGB, and a guide.
- No presets. Gold 200's grain and sharpness presets come with Gold 200 for Lightroom and also work here.

## How to use it
Set white balance and Exposure, then pick the profile. For the brighter look of many lab scans, raise Exposure to about +0.5.

## How it was made
1. **Scene light.** Lightroom's default tone is undone, as in gold200.
2. **Layer exposures.** The geometric mean of two camera-to-film maps: gold200's own (Kodak's sensitivities, reds fitted to 649 Munsell chips) and one fitted on
   Adobe Standard's color for 46 cameras (data/camera_map.csv, tools/fit_camera_map.py).
3. **How the layers act on each other.** Kodak publishes nothing on it. Six numbers were fitted to real Gold 200 negatives of color charts (Athanor 2027), read as Kodak EDGE paper
   sees them. The effect is capped near the range seen on the charts.
4. **Inversion.** Each layer is read back through its own grays, and the three are shown as the sRGB primaries. Nothing pulls the result toward accurate color. Earlier tests did that,
   and came out nearly the same as Adobe Standard.
5. **Contrast.** Kodak's characteristic curves (E-7022) inverted with one constant contrast; black at the clear film base; middle gray kept.

Checked with tools/real_negatives.py. Median difference from the real negatives, in Oklab x100, where 2 is about a visible step:

| Charts | Without step 3 | As shipped | Fitted with this set left out |
|---|---|---|---|
| HR-1, LED light | 2.54 | 1.74 | 1.78 |
| ColorChecker SG, LED light | 2.63 | 1.63 | 1.62 |
| ColorChecker SG, sunlight, another roll | 2.82 | 2.41 | 2.43 |

These are measured at -1 to +2 stops, before the contrast curve and without a camera's own color errors.

## Choices (not set by data)
- Black at the clear film base. With the base left gray, the lifted blacks looked artificial.
- The sRGB primaries, as in a lab's scan files.
- Near black, the film color fades out and the curve is eased (never darker than 0.45 x Lightroom's value). Without the easing, dark colors step too abruptly.

## Known limits
- One plain inversion, not a particular scanner. Lab scanners change color and contrast per frame.
- Skies keep a natural blue hue. The cyan skies of many online scans depend on exposure and on the lab, and are not modeled.
- The dyes of Gold 200 are not published; gold200's stand-in dyes are used to read the negatives.
- The sunlit roll fits less well than the two sets shot under LED light.

## Files
build.py (builds release/), scan_model.py (the model), make_guide.py, check.py, data/camera_map.csv, tools/ (the two fits; they need outside data that is not included).
Uses gold200's film data, table format and LUT code.
