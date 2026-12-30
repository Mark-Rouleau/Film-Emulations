# Color negative profiles inspired by Kodak Gold 200 (Lightroom / Camera Raw) - v2.0

![Two classic cars in Havana with Gold 200 Print; small below, with Adobe Standard](../samples/gold200.jpg)

*Large: the profile "Gold 200 Print". Small: the same photo with Adobe Standard; nothing else changed. Photo: [Franklin Aguilar Matos](https://discuss.pixls.us/t/cars-and-colors-in-havana-to-play-with/39870), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), cropped ([details](../samples/README.md)).*

- Version 2.0 (December 28, 2026)
- License: **CC BY-SA 4.0**, unlike the other films here (see [LICENSING.md](LICENSING.md)). Versions up to 1.5 stay under CC BY-NC 4.0.

## What you get
- **Gold 200 Print**: the negative printed on Kodak EDGE paper, the everyday paper of most photo labs. Replaces Gold 200 Lab Print (0.7.0-1.5).
- **Gold 200 Scan**: the same negative scanned and inverted, without paper. Until now a release of its own (1.0).
- Seven presets (grain for 35 mm and 120, film sharpness, fill flash, edge burn, reset) and three one-click recipes on Gold 200 Print.
- .cube LUTs of both profiles in sRGB, Display P3 and ProPhoto RGB, and a guide.

## Where the files are
- release/ holds the shipped files.
- Build: `python3 build.py` (writes release/, the guide included, reproducible byte for byte). Check: `python3 check.py` (must end "ALL CHECKS OK").
- negative_model.py: the film, the scan and the print. model.py: Kodak's film and paper data, the paper print and Lightroom's tone curve. Other films use model.py too,
  so 2.0 leaves it unchanged.
- data/: the Kodak curves as CSV traces, read from the vector paths of Kodak's own data sheets by
  `tools/digitize_datasheets.py E7022.pdf E4070.pdf E7020.pdf` (the PDFs are Kodak's and are not in the repository);
  Gold 200's MTF (data/farbwelt200_mtf.csv) by `tools/digitize_farbwelt.py` from Kodak publication 0087/00; data/camera_map.csv by tools/fit_camera_map.py.
- old/: earlier versions. old/README_1.5.md explains the print built from data sheets alone; old/gold200_scan_1.0/ holds the scan's first release.

## How it was made
The film steps are the same for both profiles.
1. **Scene light.** Lightroom's default tone is undone with the measured Adobe Standard curve, as the DNG specification applies a tone curve to color.
2. **Greens straightened (new in 2.0).** Adobe Standard turns leaves toward yellow, by a different amount for each camera. The weighted median turn of 46 cameras in daylight of
   5000 to 7500 K is taken out (it grows in cloudy light): up to 6.1 degrees of hue, only between Oklab hues 85 and 170, eased in and out (tools/fit_camera_map.py; glossy Munsell chips and modeled leaves). The film adds its own shift toward yellow, and with both, sunlit leaves
   turned gold.
3. **Layer exposures.** The geometric mean of two camera-to-film maps: one from Kodak's sensitivities and reflectance spectra, reds fitted to 649 Munsell chips (model.py, film_map "reds"), and one fitted
   on Adobe Standard's color for the 46 cameras (data/camera_map.csv).
4. **How the layers act on each other.** Kodak publishes nothing on it. Six numbers were fitted to real Gold 200 negatives of color charts (Athanor 2027), read as Kodak EDGE paper sees them. The effect is
   capped near the range seen on the charts. Nothing pulls the result toward accurate color.

**Gold 200 Print:** Kodak's characteristic curves (E-7022, Status M) with 18 % gray at Kodak's reference exposure; the printer balanced so 18 % gray prints neutral at middle gray; EDGE paper's curves (E-7020,
Status A, turned into dye amounts per ANSI/ISO 5-3-1995) and dye spectra under D50. Grays are neutral on the same gray scale as Lab Print. The paper's black is stretched to display black on brightness only.
Lab Print stretched each channel by itself, which also strengthened dark colors.
Last, greens take the hue and strength of Gold 200 Scan at the print's own lightness: full at Oklab hues 108 to 160 of the scan's color, gone at 88 and 185, faded out near black. The film without paper was checked on
real negatives; the paper model was never checked on a real print. On its own it makes shaded leaves nearly gray (a quarter to a half of Lightroom's color) and sunlit leaves about 23 % stronger than the scan.

**Gold 200 Scan:** each layer is read back through its own grays, and the three are shown as the sRGB primaries. Contrast is Kodak's film curve inverted with one constant contrast; black at the clear film
base; middle gray kept.

Checked with tools/real_negatives.py. Median difference between the film model (steps 3 and 4) and the real negatives, read as a scan, in Oklab x100, where 2 is about a visible step:

| Charts | Without step 4 | As shipped | Fitted with this set left out |
|---|---|---|---|
| HR-1, LED light | 2.54 | 1.74 | 1.78 |
| ColorChecker SG, LED light | 2.63 | 1.63 | 1.62 |
| ColorChecker SG, sunlight, another roll | 2.82 | 2.41 | 2.43 |

These are measured at -1 to +2 stops, before the contrast curve and without a camera's own color errors. Displayed values (in -> out, grays):

| In | 0.1 | 0.2 | 0.3 | 0.466 | 0.7 | 0.9 |
|---|---|---|---|---|---|---|
| Gold 200 Print | 0.032 | 0.129 | 0.247 | 0.466 | 0.756 | 0.951 |
| Gold 200 Scan | 0.052 | 0.175 | 0.285 | 0.466 | 0.696 | 0.901 |

## Grain presets
"G200 Grain 35mm" (Amount 38 at middle gray) and "G200 Grain 120" (Amount 27), and "G200 Reset" (1.2; was "G200 Grain Off")
(preset group "Gold 200"); Size 25, Roughness 50. (To 1.4: Amount 36 / 25 at Size 70.)
Optional: the profiles do not depend on them. The Endura grain presets (named "G200 Grain 35mm / 120 <size>MP" before 0.13.0) were dropped with the
Endura profile in 0.13.0.
- One preset per negative format (0.13.0; Mark: the file-size versions were "too close to each other to be worth having
  separate"), set for files of about 24 MP. At Size 25 file size does matter: Lightroom shows the same setting about 37 %
  stronger at 12 MP and 16 % weaker at 42 MP (x0.7328 / x1.1905 to match; tmax100/grain/mp_grain_measured.json, exports at
  Size 25), so the descriptions and the guide give a preset Amount of about 75 / 120. At Size 70 (to 1.4) it was -9 % / +5 %.
  Same names, internal IDs and mask IDs as before.
- Across tones: grain follows the film and print, as for T-MAX (tmax100/grain.py): print graininess ~ |d print value /
  d negative density| x sqrt(negative density) (Selwyn's law; Kodak gives no granularity curve for Gold), from this
  film's print model, green layer (E-58: green weighs most). Strongest around middle gray; the soft EDGE print keeps
  more grain at the ends (about x0.5 at L* 90, x0.2 at L* 10). Built as a small global Amount plus two
  luminance-range masks ("Grain midtones", "Grain highlights"; shapes fitted by tools/fit_masks.py; three masks
  before 1.0, needed only while the grain was stronger - see the CHANGELOG)
  that add LocalGrain; they read the image before the profile, as Lightroom's range masks do (check.py: fit within
  0.55 8-bit levels).
- Changing grain presets: Lightroom adds the masks of each preset you apply, so delete the "Grain ..." masks in the
  Masking panel before applying another grain preset. G200 Reset resets the global grain (and every other preset's
  global settings), not the masks.
- How the strength is set: Kodak's Print Grain Index (PGI) scale starts at the viewer - 25 is "the approximate visual
  threshold for graininess" and 2 units are one just-noticeable difference (Kodak E-58), a 6 % change in granularity
  (Kodak patent US 5,629,769). Kodak's Gold 200 sheet (E-7022) words it as a change of four units being just
  noticeable for 90 percent of observers; the strength rests on the patent's 6 % per 2 units either way, and
  Kodak's own table supports it (20 units for twice the magnification, i.e. twice the print granularity: 7 % per 2
  units). For a 4x6 in. print at 14 in. E-7022 gives 44 for 35 mm and 33 for 120, so the presets are 1.74x and 1.26x the
  Amount at which grain is just noticeable. (To 1.4 the reference was a full-screen view, 59 / 47 by interpolation, 2.73x /
  1.88x; at Size 25 that would be Amount 59 / 41.)
- The threshold (1.5): measured blind by Mark at his full-screen scale on Lightroom's own Size 25 grain
  (tools/grain_blind_test/; one viewer): grain noticed half the time at Amount 21.7 (95 % range 19.9-23.8; yes / no, 1 false
  alarm in 24 smooth patches). The value for Size 70, used to 1.4, was 13.1 (another test page, not in the repository).
- Lightroom measured at Size 25 (1.5, Mark's exports of flat gray, tools/measure_grain_exports.py's method): 0.169 8-bit
  levels per Amount at full size, 0.1385 at the full-screen view; neighboring-pixel correlation 0.576; mask grain 1.23-1.26x
  global grain per unit (1.25 used; an export of a test preset designed for Amount 41 measured 40.1). At Size 70:
  0.1224 at the full-screen view, mask grain 1.42x.
- Choices: the grain Size and the reference view. Size 70 (to 1.4) dated from when the grain had to reach Amount 91, and
  looked "more blotchy than grainy" on skin (Mark). White film grain through the modeled enlarger of
  tools/fit_film_sharpness.py has a neighboring-pixel correlation of 0.33 (excellent enlarger), 0.45 (good) or 0.62 (minilab)
  on a 24 MP file; Size 25 is close. It is a model, not a measurement of a Gold print. The 4x6 view was chosen after Mark
  preferred that strength in test presets.
- Not modeled: colored dye-cloud grain (Lightroom's grain is monochrome), a different clump size for 120.

## Film sharpness preset (1.1)
G200 Film Sharpness sets Texture +30 and Sharpening 0 / 1.0 / 25 (Lightroom's raw default is 40 / 1.0 / 25). Optional.
- Data: Kodak's US data sheet E-7022 has no MTF curve (so 1.0 had no sharpness preset). Kodak publication 0087/00,
  "KODAK FARBWELT Film" (Technische Information, KODAK GmbH, May 2000), has one for KODAK FARBWELT 200 Klassik - Gold 200
  as sold in Germany and Austria (T-Grain, DIR couplers, edge print FB 200-6). Read from the PDF's vector path
  (tools/digitize_farbwelt.py, data/farbwelt200_mtf.csv): 116 % at 3 c/mm, 138 % at 15, 100 % at 40, 85 % at 50, 66 % at
  70. The axis reads "Linien/mm", taken as cycles/mm (the chart is the one in Kodak's English sheets, which say cycles/mm).
  The sheet's sharpness ranking of its 100 / 200 / 400 films matches their curves. It is a 2000 emulsion; Kodak updated
  Gold 100 / 200 in 2007 (Print Grain Index 47 then, 44 now).
- Fit (tools/fit_film_sharpness.py 1.0; 1.1 adds the 120 frame), the method of Kodachrome 2.3 and T-MAX 1.1: target = film MTF / a modeled
  sensor (pixel aperture, demosaic, with or without an anti-aliasing filter), the 35 mm frame across the file width,
  12 / 14.6 / 24 / 42 MP; Lightroom's Texture and Sharpening responses as measured on T-MAX's exported test charts.
  Gold's edge effect is the opposite of Kodachrome's sharpness: medium-fine detail sits about 1.4x above a plain digital
  file, so the fit raises Texture and lowers Sharpening (KC Film Sharpness, a blur, is the worst setting for Gold).
  Negative alone: Sharpening 6 + Texture +46.
- Print stage (no data; modeled): an enlarger at f/8 (diffraction-limited) times a Gaussian for aberrations, focus,
  film flatness and paper, at 0.85 / 0.70 / 0.55 of the negative's response at 40 c/mm. It mostly removes the finest
  detail and keeps the edge effect: best Sharpening 0 with Texture +35 (excellent enlarger) to +10-30 (good). Mark
  chose Texture +30 from test presets at S6 / T+46 and S0 / T+30 ("+30 I think is more believable"; no halos at +46).
  Against Lightroom's default sharpening it lowers the mean error in every case (negative x1.234 -> 1.185, excellent
  enlarger 1.210 -> 1.131, good 1.269 -> 1.162, minilab 1.386 -> 1.256; check.py).
- Limits: the print stage is a model; a softer print (minilab) would want the finest detail blurred, which Texture +
  Sharpening cannot do at the same time as the edge lift. Global settings, no mask: the preset replaces the user's Texture
  and Sharpening Amount / Radius / Detail (G200 Reset undoes it).
- 120 with an anti-aliasing filter (1.2, G200 Film Sharpness 120 AA: Texture +28, Sharpening 30 / 1.0 / 25). Scored for
  a 6x6 negative (56 mm across the file width), the 35 mm setting fits 120 on cameras without an AA filter (good
  enlarger, worst x1.112; best Sharpening 0 + Texture +31, 1.111) but not with one: worst x1.326 against Lightroom's
  default 1.227. Best there by worst case: Sharpening 30 + Texture +28, worst x1.105 (tools/fit_film_sharpness.py 1.1
  --120-aa); its mean error is below the default and the 35 mm setting in every print case (check.py). Mark: add it
  "only if it's noticeably different": its Lightroom response differs from the 35 mm setting by x1.53 / 1.24 / 1.05 at
  3.3 / 6.5 / 15 px, about as much as T-MAX's AA / No-AA pair (x1.42 / 1.22 / 1.06).

## Recipes (1.3)
Three one-click recipes (group "Gold 200 Recipes", release/Recipes, written by recipes.py from the shipped files):
G200 35mm (Gold 200 Print + G200 Grain 35mm + G200 Film Sharpness, any camera), G200 120 No-AA (+ G200 Grain 120 + G200 Film
Sharpness) and G200 120 AA (+ G200 Grain 120 + G200 Film Sharpness 120 AA). Each embeds the profile as Lightroom stores
it and keeps the grain preset's masks and IDs; check.py checks every recipe against its parts. No edge burn or fill
flash (taste, per photo); no Amount slider. Mark,
2026-12-13: recipes "as a one-click convenience".

## Edge burn and reset (1.2)
G200 Edge Burn is TMax100 Edge Burn's Post-Crop Vignette (Amount -15, Midpoint 30, Feather 80, Roundness 0, Color
Priority): darkroom edge burning, a printing technique and a matter of taste, not film data; Amount slider. G200
Reset (G200 Grain Off's internal ID) sets Grain, Texture, Sharpening (40 / 1.0 / 25) and the post-crop vignette back to
Lightroom's defaults; check.py checks that it covers every global setting the other presets set. Masks are deleted by
hand (presets cannot remove them).

## Fill flash preset (1.0)
G200 Fill Flash is Mark's preset, reviewed with him and shared with Kodachrome (KC Fill Flash, 2.1) and T-MAX 100
(TMax100 Fill Flash, 1.0). Its mask intersects Lightroom's Depth Range (the nearest ~47 % of each photo's depth,
fading out by ~72 %) with a large feathered radial whose handles sit just inside the frame. Settings come from a model
of added light: a flash u stops under the ambient light raises sunlit parts by log2(1 + 2^-u) stops and shaded parts
more, so the preset uses Exposure log2(1 + 2^-u) plus a local Shadows lift. Mark chose u = 0.5 from test presets at 2,
1.5, 1 and 0.5 stops (2 was "overly subtle"): Exposure +0.77, Shadows +85 (Shadows judged by eye, not measured). No
color change: flash on daylight film is neutral (Mark's draft had a warm Temperature +20). A photo technique, not film
data, and a starting point: the Fill flash mask's Amount slider (named "Fill Flash" before 1.2) sets the flash power, and users can move or rotate the radial, change the depth mask's feathering or widen the
radial's feather for each photo (Mark). presets.py 1.8 writes it as a copy of Mark's Lightroom-saved file (data/lrc_fill_flash_template.xmp) with only
names, IDs, these values, the radial and the description replaced; check.py checks the values and that only those 16
lines differ.

## Choices (where the data do not decide)
- Paper: EDGE, one of the papers Kodak's Gold 200 sheet lists.
- Print black: the paper's dark gray black becomes display black, by brightness only.
- Scan: black at the clear film base (with the base left gray, the lifted blacks looked artificial); the sRGB primaries, as in a lab's scan files; near black, the film color fades out and the curve is eased,
  never darker than 0.45 x Lightroom's value, for smooth steps.
- Grays are kept neutral. The digitized typical curves leave a small crossover, which check.py reports.
- Viewing light: 5003 K (D50, ProPhoto's white).

## Known limits
- One profile cannot follow each camera's own rendering of foliage. With some cameras leaves stay a little too yellow or too green; Lightroom's Yellow and Green Hue sliders correct it.
- The print's greens depart from the paper model on purpose (see above). Kodak's paper data alone would give quieter dark greens and stronger bright ones.
- The print was not checked against a real Gold print, only its film stage against real negatives.
- The dyes of Gold 200 are not published; stand-in dyes are used to read the negatives.
- The sunlit roll fits less well than the two sets shot under LED light.
- The scan is one plain inversion, not a particular scanner. Lab scanners change color and contrast per frame. The cyan skies of many online scans are not modeled.
- The film's red layer is the hardest to predict from camera RGB. A few unusual spectra (sharp absorption bands) can differ clearly from the film whatever the method.
- Overexposure printed normally is not offered: at +3 stops it changes the print by about 1 Oklab unit (x100).

## Install
For a first install, use **File > Import Develop Profiles and Presets** in Lightroom Classic (Develop module), or **File > Import Profiles & Presets**
in Lightroom, and choose the downloaded zip. [All steps](../README.md#installing).

When upgrading, first quit Lightroom and delete the earlier G200_*.xmp files and Gold200_Scan.xmp from Camera Raw's Settings folder (Windows:
%APPDATA%\Adobe\CameraRaw\Settings; macOS: ~/Library/Application Support/Adobe/CameraRaw/Settings; also in subfolders): Lightroom can keep old
versions on import. Keep Gold200_EDGE.xmp if photos use Gold 200 Lab Print.
A grain preset should add exactly two masks.

## License
Code MIT (LICENSE); profiles, presets, recipes, LUTs and guide CC BY-SA 4.0 (LICENSE-CONTENT). Film measurements by Paulo Cunha Martins - Alchemy Color (Athanor 2027),
https://github.com/alchemy-color/athanor, CC BY-SA 4.0; Munsell chip measurements from github.com/OwlMightyCh/film-scan-calibration (CC BY 4.0). See [LICENSING.md](LICENSING.md).
Inspired by Kodak Gold 200 film. Kodak, Gold, Endura, Ektacolor, Edge and VISION3 are trademarks of their respective owners. This independent
project is not affiliated with, sponsored or endorsed by Eastman Kodak Company or Kodak Alaris. Adobe, Lightroom and
Camera Raw are trademarks of Adobe; the profiles are independent and not made or endorsed by Adobe.
