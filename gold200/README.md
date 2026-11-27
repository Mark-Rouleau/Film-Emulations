# Color negative profile inspired by Kodak Gold 200 (Lightroom / Camera Raw) - v0.2.0

Test version (November 26, 2026): one profile, its LUTs and grain presets, for trying in Lightroom before a release.
A guide is not made yet.

## Where the files are
- release/ holds the shipped files: Profiles/Gold200_Print.xmp, Presets/ (grain), LUTs (cube)/ (sRGB; Display P3 and
  ProPhoto in subfolders), README.txt, CHANGELOG.md and the license files.
- Build: `python3 build.py` (writes release/). Check: `python3 check.py` (must end "ALL CHECKS OK").
- data/: the Kodak curves as CSV traces, read from the vector paths of Kodak's own data sheets by
  `tools/digitize_datasheets.py E7022.pdf E4070.pdf` (the PDFs are Kodak's and are not in the repository).

## What it is
A camera-independent Look profile: Gold 200 color negative film, printed optically on Endura Premier paper. Every
step comes from Kodak's data sheets - E-7022 (Gold 200, revised 06-23) and E-4070 (Endura Premier, revised 3-13):

1. Lightroom's rendering is taken back to scene values through the measured Adobe Standard grayscale curve (the
   same measurement the T-MAX profiles use), inverting the way the DNG specification applies a tone curve to color.
2. Each film layer's exposure comes from Kodak's spectral-sensitivity curves (fitted as a 3x3 matrix over 4,000
   synthetic reflectance spectra; neutrals expose all three layers alike).
3. Negative densities from Kodak's characteristic curves (Status M). 18% gray sits at Kodak's Log H Ref (-1.14),
   which gives a red density of 0.92, inside Kodak's normal gray-card range 0.85-1.05. The digitized curves give an
   ISO 5800 speed of 195 (box speed 200), a check on the digitizing.
4. Printing: each paper layer's exposure falls with the negative's density in its channel; the printer's color
   and density settings are solved so 18% gray prints neutral at display middle gray.
5. Print densities from Kodak's Endura characteristic curves (Status A); print colors from Kodak's Endura dye spectra.
6. Paper black -> display black, the print of Lightroom's white -> display white (as the T-MAX profiles do).

The profile table uses ProPhoto primaries: Endura's dyes make colors past sRGB and Display P3 (mostly cyans, greens
and blues), and the table keeps them. LUTs come in sRGB, Display P3 (33 points) and ProPhoto (65 points), as for
Kodachrome; a .cube has no color-space tag, so use the one that matches your document.

## Grain presets
"G200 Grain 35mm" and "G200 Grain 120", each for 12 MP / 24 MP / 42 MP files, and "G200 Grain Off" (preset group
"Gold 200"). Optional: the profile does not depend on them.
- From Kodak's data: 120 is finer than 35 mm by Kodak's Print Grain Index (33 vs 44 at 4x6, E-7022). On Kodak's
  perceptual scale 2 units are one just-noticeable difference and a 6 % change in granularity (E-58; Kodak patent
  US 5,629,769), so 120's grain is x0.726 of 35 mm's. File-size tiers use T-MAX's measurement of Lightroom.
- A choice: the overall level. Kodak publishes no rms granularity for Gold 200, and the Print Grain Index cannot be
  converted to Lightroom's scale without the ANSI/I3A IT2.37 method, so 35 mm at 24 MP starts at the Kodachrome 64 grain
  measured in Lightroom (Amount 21, Size 14), to be adjusted by eye in testing.
- Not modeled: grain size per format, how grain varies with tone (no granularity curve for Gold), colored dye-cloud grain
  (Lightroom's grain is monochrome).

## Choices (where the data do not decide)
- Paper: Endura Premier (Mark, 2026-11-26: "Yes to Endura"), one of the four papers Kodak's Gold 200 sheet lists.
  EDGE Paper, the consumer-lab paper on the same list, also has published curves and dye spectra (Kodak E-7020)
  and could be modeled the same way as a second print.
- Status M densities are taken as the paper's printing densities (Status M is defined to read negatives the way
  print materials see them); Gold's own dye spectra are published only as a neutral total, so the film's dyes are
  not modeled one by one.
- Status A print densities are turned into dye amounts at each dye's peak wavelength.
- Grays are kept neutral: the digitized typical curves leave a small crossover (film blue gamma 0.59 vs red 0.54,
  amplified by the paper), which would tint deep shadows yellow. Kodak designs film and paper to print a neutral
  scale; check.py reports the crossover's size.
- Where Kodak's sensitivity curves sit on the chart's floor they are read as one log unit below it.
- Viewing light: 5003 K (D50, ProPhoto's white), the same as the T-MAX profiles.

## Known limits
- The film's red layer is the hardest to predict from camera RGB: its sensitivity peaks at 655 nm and falls
  steeply (fit R2 0.92; green and blue layers 0.997 and 0.993). Typical error about 0.15 stop on that layer.
- Very saturated inputs (monitor-primary blues and greens) can render lighter or shift, as the film's layers see
  them; ordinary scene colors move modestly (Oklab chroma x0.9-1.25 on test colors).
- The look is that of a print from a lab that prints to Kodak's aims. Gold's reputation for warm prints came
  partly from consumer labs' printing choices, which no data sheet records.

## Install (test)
Lightroom Classic: copy release/Profiles/Gold200_Print.xmp and the files in release/Presets/ into Camera Raw's Settings
folder (Windows: %APPDATA%\Adobe\CameraRaw\Settings; macOS: ~/Library/Application Support/Adobe/CameraRaw/Settings) and
restart Lightroom, or use File > Import Develop Profiles and Presets on a zip of them. The profile is "Gold 200 Print"
in the profile group "Gold 200"; the grain presets are in the preset group "Gold 200".

## License
Code MIT (LICENSE); profile, presets and LUTs CC BY-NC 4.0 (LICENSE-CONTENT); data traces are facts from Kodak's data sheets,
offered with credit. See LICENSING.md.
Inspired by Kodak Gold 200 film. Kodak, Gold and Endura are trademarks of their respective owners. This independent
project is not affiliated with, sponsored or endorsed by Eastman Kodak Company or Kodak Alaris. Adobe, Lightroom and
Camera Raw are trademarks of Adobe; the profiles are independent and not made or endorsed by Adobe.
