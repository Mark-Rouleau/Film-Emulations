# Color negative profiles inspired by Kodak Gold 200 (Lightroom / Camera Raw) - v0.12.0

Test version (November 28, 2026): two profiles - the film printed on Endura Premier or on EDGE paper - their LUTs and
grain presets, for trying in Lightroom before a release. A guide is not made yet.

## Where the files are
- release/ holds the shipped files: Profiles/Gold200_Endura.xmp and Gold200_EDGE.xmp, Presets/ (grain), LUTs (cube)/
  (sRGB; Display P3 and ProPhoto in subfolders), README.txt, CHANGELOG.md and the license files.
- Build: `python3 build.py` (writes release/). Check: `python3 check.py` (must end "ALL CHECKS OK").
- data/: the Kodak curves as CSV traces, read from the vector paths of Kodak's own data sheets by
  `tools/digitize_datasheets.py E7022.pdf E4070.pdf E7020.pdf` (the PDFs are Kodak's and are not in the repository).

## What it is
Camera-independent Look profiles: Gold 200 color negative film, printed optically on Endura Premier paper ("Gold 200 +
Endura") or on EDGE paper ("Gold 200 + EDGE"). Every step comes from Kodak's data sheets - E-7022 (Gold 200, revised
06-23), E-4070 (Endura Premier, revised 3-13) and E-7020 (EKTACOLOR EDGE, revised 12-17):

1. Lightroom's rendering is taken back to scene values through the measured Adobe Standard grayscale curve (the
   same measurement the T-MAX profiles use), inverting the way the DNG specification applies a tone curve to color.
2. Each film layer's exposure comes from Kodak's spectral-sensitivity curves, predicted from the photo's color by a
   local fit (0.10.0): for each chromaticity, a linear fit to the reflectance spectra of similar color (synthetic
   spectra, saturated colors and physically shaped leaves, skies and reds; neutrals expose all three layers alike).
   Colors beyond any reflectance in the data (Lightroom can render greens more saturated than any surface) are moved
   toward white onto the edge of the data. Checked against the film's true exposure on spectra not used in the fit -
   open natural reflectances (the Academy RAW-to-ACES 190 set), a ColorChecker 24, leaves, skies, saturated reds,
   greens and cyans: print color error median 0.6-1.5 and p90 1.5-4.6 (Oklab x100) except narrow-band greens and
   cyans (2.5 / 6.1), which camera RGB cannot fully pin down (tools/compare_film_maps.py). The 2nd-order polynomial of
   0.6.0-0.9.1 was worse on every set (greens and cyans 4.5 / 9.3) and gave saturated greens up to 0.25-0.42 of their
   exposure on the red-sensitive layer where the film's data give 0.04-0.10, so bright greens printed yellow; the
   fit's two settings (radius 0.07, natural spectra weighted 7) were chosen on these test sets. The 3x3 matrix of
   0.1.0-0.5.1 gave p90 up to 8.6 and darkened saturated reds.
   Interlayer effect (0.12.0: green-sensitive layer only, 42 %): in color negative film each layer develops more
   strongly when only its own color is exposed than under neutral light (patent US 4,830,954 defines it as that rise
   in single-color gradation; Kodak's patents US 6,021,277 and 6,589,721 measure 1.15-2.18x for films made for optical
   printing, always highest in the green-sensitive layer, 1.42-2.18x). Part of the effect corrects the film's impure
   dyes, so it only makes sense with the impure dyes of step 3 (0.12.0). 1.42 is the lowest green value Kodak
   measured; the red- and blue-sensitive layers at 1.0 are a choice (Mark, 2026-11-28: impure dyes alone gave the
   right skies but dull greens; with the green layer at 1.42 "get closer"). 0.9.0-0.10.0 used 15 / 25 / 10 % on a
   pure-dye negative (too saturated); 0.11.0 had none.
3. The negative (0.12.0) is a spectrum: Gold's minimum density (Kodak's) plus three dye amounts times stand-in dye
   spectra. Kodak publishes Gold 200's dyes only as a midscale-neutral total; its motion-picture sheets give the dyes
   one by one. The stand-ins are Kodak's KODAK VISION3 250D dyes (data/vision3_250d_dyes.csv), shifted by cyan +14,
   magenta +1, yellow +5 nm so that they add up to Gold 200's own published neutral within 0.016 density rms
   (data/gold200_standin_dyes.csv; tools/standin_dyes.py; check: VISION3's own neutral is the sum of its dyes within
   0.003). Each layer's dye amount follows Kodak's curve for that layer: the amounts are solved so a neutral negative
   reads Kodak's Status M curves exactly (data/gold200_layer_dye_amounts.csv; ANSI/ISO 5-3-1995 Table 4 spectral
   products, the table not included). Kodak's curves are held non-decreasing: Kodak draws the blue curve
   dipping 0.03 in the toe, which would make the deepest shadows print with a reversed blue response that the gray
   balance cannot map (0.7.0). 18% gray sits at Kodak's Log H Ref (-1.14),
   which gives a red density of 0.92, inside Kodak's normal gray-card range 0.85-1.05. The digitized curves give an
   ISO 5800 speed of 195 (box speed 200), a check on the digitizing.
4. Printing (0.12.0): the paper is exposed through the negative's spectrum with the paper's own spectral
   sensitivities (Kodak's) under a 3200 K printer lamp, so the impure dyes act as in a real print; the printer's
   color and density settings are solved so 18% gray prints neutral at display middle gray. (0.1.0-0.11.0 used the
   negative's Status M densities as printing densities.)
5. Print densities from the paper's characteristic curves (Status A); print colors from the paper's dye spectra
   (Kodak's). Kodak's Status A densities are turned into dye amounts the way a densitometer reads them (0.9.0): the
   Status A spectral products of ANSI/ISO 5-3-1995 (Table 3) applied to the print's spectral reflectance, through a
   small fitted map per paper (data/<paper>_statusA_map.csv, tools/statusa_map.py; within 0.0013 density of the exact
   solution; the standard's table is not included). Before 0.9.0 the dyes were read at their peak wavelengths, which
   made prints read up to 0.43 lower in Status A than Kodak's curves; equal Status A densities now print neutral
   (Oklab chroma x100 0.3, was 1.1).
6. Paper black -> display black, the print of Lightroom's white -> display white (as the T-MAX profiles do).

The profile tables use ProPhoto primaries: the paper dyes make colors past sRGB and Display P3 (mostly cyans, greens
and blues), and the table keeps them. LUTs come in sRGB, Display P3 (33 points) and ProPhoto (65 points), as for
Kodachrome; a .cube has no color-space tag, so use the one that matches your document.

## Endura or EDGE
The two papers' dyes are practically the same (peaks 445 / 550 / 650 nm, same widths); the difference is their tone
curves. EDGE, the paper of many photo labs, is softer and longer-scaled: mid-scale contrast (Status A, R / G / B)
3.15 / 2.90 / 2.90 against Endura's 3.55 / 3.57 / 3.75, top densities 2.27 / 2.36 / 2.15 against 2.76 / 2.52 / 2.44.
In the profiles (display value in -> out, middle gray fixed):

| In | 0.1 | 0.2 | 0.3 | 0.466 | 0.7 | 0.9 |
|---|---|---|---|---|---|---|
| Gold 200 + Endura | 0.010 | 0.084 | 0.211 | 0.466 | 0.784 | 0.963 |
| Gold 200 + EDGE | 0.032 | 0.129 | 0.247 | 0.466 | 0.756 | 0.951 |

EDGE opens the shadows and softens the highlights; colors come out 3-10 % less saturated than on Endura (median 7 %
on a color chart, 0.9.0) with hue shifts under 2 degrees. Kodak calls
EDGE's tone scale "wide"; its curves agree. EDGE's black on paper is also lighter (Oklab L 0.22 against 0.18); both
profiles map the paper's black to display black, so that difference is not in the profiles.

## Grain presets
"G200 Grain 35mm" and "G200 Grain 120" (for Gold 200 + Endura) and "G200 EDGE Grain 35mm" and "G200 EDGE Grain
120" (for Gold 200 + EDGE), each for 12 MP / 24 MP / 42 MP files, and "G200 Grain Off" (preset group "Gold 200").
Optional: the profiles do not depend on them. Both sets have the same strength at middle gray (Kodak gives one Print
Grain Index for the film); they differ across tones because the papers do.

| Preset | 12 MP | 24 MP | 42 MP |
|---|---|---|---|
| G200 Grain 35mm | 32 | 36 | 37 |
| G200 Grain 120 | 22 | 25 | 26 |

(Grain Amount at middle gray; Size 70, Roughness 50. Before 0.8.0: 56 / 76 / 91 and 39 / 53 / 63.)
- Across tones: grain follows the film and print, as for T-MAX (tmax100/grain.py): print graininess ~ |d print value /
  d negative density| x sqrt(negative density) (Selwyn's law; Kodak gives no granularity curve for Gold), from this
  film's print model, green layer (E-58: green weighs most). Strongest around middle gray, about 0.3x at L* 20 and
  0.4x at L* 90, almost none in the deepest shadows (the paper's flat ends). Built as a small global Amount plus three
  luminance-range masks ("Grain shadows", "Grain midtones", "Grain highlights", shapes fitted by tools/fit_masks.py)
  that add LocalGrain; they read the image before the profile, as Lightroom's range masks do. Fit within 0.13 8-bit
  levels. On EDGE the softer print keeps more grain at the ends (x0.56 at L* 90, x0.19 at L* 10; Endura x0.40 and
  x0.09), so the EDGE presets have their own three masks (fit within 0.18 levels at 0.8.0's strengths).
- Changing grain presets: Lightroom adds the masks of each preset you apply, so delete the three "Grain ..." masks in the
  Masking panel before applying another grain preset. G200 Grain Off resets only the global grain.
- How the strength is set: Kodak's Print Grain Index (PGI) scale starts at the viewer - 25 is "the approximate visual
  threshold for graininess" and 2 units are one just-noticeable difference (Kodak E-58), a 6 % change in granularity
  (Kodak patent US 5,629,769). Kodak's Gold 200 sheet (E-7022) words it as a change of four units being just
  noticeable for 90 percent of observers; the strength rests on the patent's 6 % per 2 units either way, and
  Kodak's own table supports it (20 units for twice the magnification, i.e. twice the print granularity: 7 % per 2
  units). Kodak's PGI for Gold 200 at a full-screen view (19 in. wide at 25 in., like a 10.6 in. print at Kodak's 14 in.)
  is 59 for 35 mm and 47 for 120 (E-7022, interpolated by magnification), so the presets are 2.73x and 1.88x the
  Amount at which grain is just noticeable.
- The threshold (0.8.0): measured blind by Mark at his full-screen scale on Lightroom's own Size 70 grain
  (tools/grain_threshold_test/): grain noticed on its own half the time at Amount 13.1 (yes / no test with smooth
  patches mixed in; no false alarms); picked against a smooth patch 75 % of the time at Amount 9. The yes / no value
  is used - it matches "noticing grain in a photo". 0.3.0-0.7.0 used Mark's slider estimate, 28 (Mark, 2026-11-28: all
  presets "too strong"). The page shows the same grain as Lightroom at Fit (Mark matched Amount 28 to 28).
- Lightroom measured at Size 70 (0.8.0, tools/measure_grain_exports.py, Mark's exports of flat gray): grain strength
  is proportional to Amount (0.122 8-bit levels per unit at the full-screen view); Lightroom scales grain with the
  image, so 12 MP files need x0.909 and 42 MP files x1.050 of the 24 MP Amount (T-MAX's Size 14 values, x0.7328 and
  x1.1905, were used before); mask grain is 1.42x global grain per unit (1.25 at Size 14). Exports and the screen can
  differ for mask grain: a full-size export of G200 Grain 35mm 24MP measured as Amount 86 against 76 designed, a
  1500-pixel JPEG export as about 68 (0.7.0 presets).
- Choices: the grain Size (70; Kodak gives no clump size; Mark, 2026-11-27: "size 70 looks ok") and the reference
  view (full screen; Kodak's 4x6 print at 14 in. would give 35 mm 24 MP Amount 23). Smaller views show less grain, as
  smaller prints of real film do.
- Not modeled: colored dye-cloud grain (Lightroom's grain is monochrome), a different clump size for 120.

## Choices (where the data do not decide)
- Papers: Endura Premier (Mark, 2026-11-26: "Yes to Endura") and, from 0.7.0, EDGE (Mark, 2026-11-27), two of the
  four papers Kodak's Gold 200 sheet lists. The EDGE traces are from E-7020 revised 12-17; Kodak's site also has a
  04-19 revision of the same paper.
- Stand-in dyes (0.12.0): Kodak's VISION3 250D dye spectra, shifted to fit Gold 200's own neutral, because Kodak does
  not publish Gold's dyes one by one (What it is, step 3). Printer lamp 3200 K (a typical printer lamp; the printer
  balance absorbs most of its effect).
- Interlayer on the green-sensitive layer only (What it is, step 2; Mark, 2026-11-28).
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
- Colors past every reflectance in the data (monitor-primary greens and cyans, some of Lightroom's most saturated
  grass greens) are traced back as the most saturated real color of the same hue. Narrow-band yellow-green near
  570 nm still gives the red-sensitive layer too much exposure (0.37 of the total; the film's data 0.13).
- Very saturated inputs (monitor-primary blues and greens) can render lighter or shift, as the film's layers see
  them. Against Lightroom's default rendering (ColorChecker, median): Endura x1.07, EDGE x0.97 (0.12.0; 0.11.0
  x1.12 / x1.03; 0.9.0-0.10.0 x1.30 / x1.21); leaves x1.18 / x1.00; blue skies 14-15 degrees toward cyan, oranges
  7-9 degrees golden, light skin 9-11 degrees rosier (the impure dyes). Bright colors compress toward the paper's
  white when overexposed.
- The dyes are a sister film's (VISION3 250D), fitted to Gold's neutral total; Gold's own dyes may differ in ways
  the neutral cannot show.
- Very dark deep blues just above black step by about 2.5 Oklab units (barely visible; check.py tests smoothness
  away from black).
- The look is that of a print from a lab that prints to Kodak's aims. Gold's reputation for warm prints came
  partly from consumer labs' printing choices, which no data sheet records. Many photos of Gold seen online are
  scans, not prints: a scan skips the paper's curve and the lab scanner applies its own color and tone settings, so
  scans are usually lighter, softer and warmer than either profile. (Mark, 2026-11-28: other Gold 200 emulations can
  be approached by setting white balance warmer and less magenta, consistent with a lab's warm printing or scanning
  balance rather than the film's data.)
- Ways to measure the interlayer strength and a lab-scan look to Gold 200 (none in hand yet): permission to measure
  published lab scans of a color chart on Gold 200 (requested 2026-11-28), a chart shot on Gold 200 and scanned by a
  lab alongside a digital shot of the same chart, or openly licensed lab scans for typical warmth and tone.

## Install (test)
Lightroom Classic: copy release/Profiles/*.xmp and the files in release/Presets/ into Camera Raw's Settings
folder (Windows: %APPDATA%\Adobe\CameraRaw\Settings; macOS: ~/Library/Application Support/Adobe/CameraRaw/Settings) and
restart Lightroom, or use File > Import Develop Profiles and Presets on a zip of them. The profiles are "Gold 200 +
Endura" and "Gold 200 + EDGE" in the profile group "Gold 200"; the grain presets are in the preset group "Gold 200".
Upgrading: quit Lightroom and delete the earlier Gold 200 files (Gold200_*.xmp, G200_*.xmp, including in
subfolders) from that folder first - Lightroom can keep the old versions on import (seen with 0.4.0 -> 0.5.0: the
old six-mask presets stayed). A grain preset should add exactly three masks.

## License
Code MIT (LICENSE); profile, presets and LUTs CC BY-NC 4.0 (LICENSE-CONTENT); data traces are facts from Kodak's data sheets,
offered with credit. See LICENSING.md.
Inspired by Kodak Gold 200 film. Kodak, Gold, Endura, Ektacolor, Edge and VISION3 are trademarks of their respective owners. This independent
project is not affiliated with, sponsored or endorsed by Eastman Kodak Company or Kodak Alaris. Adobe, Lightroom and
Camera Raw are trademarks of Adobe; the profiles are independent and not made or endorsed by Adobe.
