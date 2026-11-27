# Color negative profile inspired by Kodak Gold 200 (Lightroom / Camera Raw) - v0.6.0

Test version (November 26, 2026): one profile, its LUTs and grain presets, for trying in Lightroom before a release.
A guide is not made yet.

## Where the files are
- release/ holds the shipped files: Profiles/Gold200_Endura.xmp, Presets/ (grain), LUTs (cube)/ (sRGB; Display P3 and
  ProPhoto in subfolders), README.txt, CHANGELOG.md and the license files.
- Build: `python3 build.py` (writes release/). Check: `python3 check.py` (must end "ALL CHECKS OK").
- data/: the Kodak curves as CSV traces, read from the vector paths of Kodak's own data sheets by
  `tools/digitize_datasheets.py E7022.pdf E4070.pdf` (the PDFs are Kodak's and are not in the repository).

## What it is
A camera-independent Look profile: Gold 200 color negative film, printed optically on Endura Premier paper. Every
step comes from Kodak's data sheets - E-7022 (Gold 200, revised 06-23) and E-4070 (Endura Premier, revised 3-13):

1. Lightroom's rendering is taken back to scene values through the measured Adobe Standard grayscale curve (the
   same measurement the T-MAX profiles use), inverting the way the DNG specification applies a tone curve to color.
2. Each film layer's exposure comes from Kodak's spectral-sensitivity curves, predicted from the photo's color by a
   2nd-order polynomial in chromaticity, fitted over synthetic reflectance spectra plus saturated colors and
   physically shaped leaves, skies and reds (neutrals expose all three layers alike). Checked against the film's true
   exposure on spectra never used in the fit - open natural reflectances (the Academy RAW-to-ACES 190 set), leaves,
   skies, saturated reds, greens and cyans: print color error median 1.1-1.7 and p90 2.2-4.8 (Oklab x100) except
   narrow-band greens and cyans (4.7 / 8.6), which camera RGB cannot pin down. The 3x3 matrix of 0.1.0-0.5.1 gave p90
   up to 7.8 and darkened saturated reds (tools/compare_film_maps.py).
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

| Preset | 12 MP | 24 MP | 42 MP |
|---|---|---|---|
| G200 Grain 35mm | 56 | 76 | 91 |
| G200 Grain 120 | 39 | 53 | 63 |

(Grain Amount at middle gray; Size 70, Roughness 50.)
- Across tones: grain follows the film and print, as for T-MAX (tmax100/grain.py): print graininess ~ |d print value /
  d negative density| x sqrt(negative density) (Selwyn's law; Kodak gives no granularity curve for Gold), from this
  film's print model, green layer (E-58: green weighs most). Strongest around middle gray, about 0.3x at L* 20 and
  0.4x at L* 90, almost none in the deepest shadows (the paper's flat ends). Built as a small global Amount plus three
  luminance-range masks ("Grain shadows", "Grain midtones", "Grain highlights", shapes fitted by tools/fit_masks.py)
  that add LocalGrain; they read the image before the profile, as Lightroom's range masks do. Fit within 0.4 8-bit
  levels.
- Changing grain presets: Lightroom adds the masks of each preset you apply, so delete the three "Grain ..." masks in the
  Masking panel before applying another grain preset. G200 Grain Off resets only the global grain.
- How the strength is set: Kodak's Print Grain Index (PGI) scale starts at the viewer - 25 is "the approximate visual
  threshold for graininess" and 2 units are one just-noticeable difference (Kodak E-58), a 6 % change in granularity
  (Kodak patent US 5,629,769). Mark measured where Lightroom's grain becomes just visible on a flat 24 MP middle gray at a
  full-screen view (19 in. wide at 25 in., like a 10.6 in. print at Kodak's 14 in.). Kodak's PGI for Gold 200 at that
  view is 59 for 35 mm and 47 for 120 (E-7022, interpolated by magnification), so the presets are 2.73x and 1.88x the
  just-visible Amount. File-size tiers use T-MAX's measurement of Lightroom.
- Choices: the grain Size (70; Kodak gives no clump size, and smaller Sizes cannot reach Gold's grain within Lightroom's
  Amount limit at 42 MP) and the reference view (full screen). Smaller views show less grain, as smaller prints of real
  film do. Assumed: Lightroom's Amount scales linearly with granularity and the file-size factors hold at Size 70 (both
  measured at Size 14).
- Not modeled: colored dye-cloud grain (Lightroom's grain is monochrome), a different clump size for 120.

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
  steeply. Typical error about 0.15 stop on that layer; a few unusual spectra (sharp absorption bands) reach a print
  error of about 15 (Oklab x100) whatever the method, since camera RGB cannot tell them apart.
- Skies lean teal/cyan: this is the film's data (its red layer sees little of a blue sky's light), not an error.
- Monitor-primary greens and cyans (neon-like, rare in scenes) render softer and slightly yellower: colors that
  saturated are the hardest to trace back to the film.
- Very saturated inputs (monitor-primary blues and greens) can render lighter or shift, as the film's layers see
  them; ordinary scene colors move modestly (Oklab chroma x0.9-1.12 on test colors).
- The look is that of a print from a lab that prints to Kodak's aims. Gold's reputation for warm prints came
  partly from consumer labs' printing choices, which no data sheet records.

## Install (test)
Lightroom Classic: copy release/Profiles/Gold200_Endura.xmp and the files in release/Presets/ into Camera Raw's Settings
folder (Windows: %APPDATA%\Adobe\CameraRaw\Settings; macOS: ~/Library/Application Support/Adobe/CameraRaw/Settings) and
restart Lightroom, or use File > Import Develop Profiles and Presets on a zip of them. The profile is "Gold 200 + Endura"
in the profile group "Gold 200"; the grain presets are in the preset group "Gold 200".
Upgrading: quit Lightroom and delete the earlier Gold 200 files (Gold200_*.xmp, G200_Grain_*.xmp, including in
subfolders) from that folder first - Lightroom can keep the old versions on import (seen with 0.4.0 -> 0.5.0: the
old six-mask presets stayed). A grain preset should add exactly three masks.

## License
Code MIT (LICENSE); profile, presets and LUTs CC BY-NC 4.0 (LICENSE-CONTENT); data traces are facts from Kodak's data sheets,
offered with credit. See LICENSING.md.
Inspired by Kodak Gold 200 film. Kodak, Gold and Endura are trademarks of their respective owners. This independent
project is not affiliated with, sponsored or endorsed by Eastman Kodak Company or Kodak Alaris. Adobe, Lightroom and
Camera Raw are trademarks of Adobe; the profiles are independent and not made or endorsed by Adobe.
