# Color negative profiles inspired by Kodak Gold 200 (Lightroom / Camera Raw) - v1.3

Version 1.3 (December 13, 2026; 0.13.0 of November 30 was the first release, 0.13.1 corrected the ProPhoto LUTs, 1.0 added a fill-flash preset, 1.1 a film-sharpness preset, 1.2 normalizes the preset names across the films and adds an edge burn, a 120 sharpness setting for cameras with an anti-aliasing filter and a full reset, 1.3 adds three one-click recipes): the film printed on EDGE paper, plus optional warm and bright
versions of that print, their LUTs, grain presets, fill-flash, film-sharpness, edge-burn and reset presets, three recipes, and a guide (Gold200_for_Lightroom_Guide.pdf,
make_guide.py). (0.1.0-0.12.0 were test builds and also had a
print on Endura Premier paper; see the CHANGELOG.)

## Where the files are
- release/ holds the shipped files: Profiles/Gold200_EDGE.xmp, Gold200_EDGE_Warm.xmp, Gold200_EDGE_Bright.xmp and
  Gold200_EDGE_Warm_Bright.xmp, Presets/ (grain, fill flash, film sharpness), Gold200_for_Lightroom_Guide.pdf, LUTs (cube)/
  (sRGB; Display P3 and ProPhoto in subfolders), README.txt, CHANGELOG.md and the license files.
- Build: `python3 build.py` (writes release/, the guide included: make_guide.py, reproducible byte for byte). Check: `python3 check.py` (must end "ALL CHECKS OK").
- data/: the Kodak curves as CSV traces, read from the vector paths of Kodak's own data sheets by
  `tools/digitize_datasheets.py E7022.pdf E4070.pdf E7020.pdf` (the PDFs are Kodak's and are not in the repository);
  Gold 200's MTF (data/farbwelt200_mtf.csv) by `tools/digitize_farbwelt.py` from Kodak publication 0087/00 (1.1).

## How it was made
Gold 200 is a color negative film, so the look people remember is a print, not the negative. The profiles model the
whole chain a lab ran: the photo's light exposes the film's three layers (Kodak's spectral sensitivities), develops
into negative densities (Kodak's characteristic curves), and is printed through a printer balanced so 18 % gray prints
neutral, onto Kodak EDGE paper (its own curves and dye spectra), viewed under D50 light. The curves were read directly
from the vector paths in Kodak's data-sheet PDFs (E-7022 for the film, E-7020 for the paper), not traced by hand, and
checked against figures Kodak states separately: the traced film curves give an ISO speed of 195 against the box speed
of 200, and a gray-card density inside Kodak's normal range. Lightroom's starting rendering is undone first, and the
step from a photo's color to the film's exposure was chosen by its error on test colors never used to fit it.

Where Kodak publishes nothing, the model leaves it out and says so: no interlayer effect, no scanner look, no halation.
Gold 200's sharpness comes from the one MTF curve Kodak published for it, in a German edition of 2000 (1.1). Two such additions were tried (an interlayer strength from a
patent, dyes borrowed from a sister film) and reverted when they made colors worse against every reference. The warm
and bright versions are labeled choices made with a lab's own tools - 2.5 CC less yellow filtration, and a print 2/3
stop lighter, the most that still passes every smoothness check. Kodak gives Gold's grain only as a Print Grain Index,
so the grain strength is anchored on a blind visibility test and scaled by Kodak's index for 35 mm and 120 negatives,
varying with tone as the print does. check.py rebuilds every shipped file and fails on grays that are not neutral or
not steadily increasing, and on abrupt color steps. The numbered steps below give the details.

## What it is
Camera-independent Look profiles: Gold 200 color negative film, printed optically on EDGE paper ("Gold 200 Lab Print"),
the same print with a lab's warming ("Gold 200 Lab Print, warm"), and both printed 2/3 stop lighter ("..., bright",
"..., warm, bright"). (Named "Gold 200 + EDGE" in 0.7.0-0.12.0; renamed in 0.13.0 - Mark: most people don't know
what EDGE is. The internal ID is kept, so photos using it keep their profile.) Every step comes from Kodak's data sheets -
E-7022 (Gold 200, revised 06-23) and E-7020 (EKTACOLOR EDGE, revised 12-17); the model can also print on Endura
Premier (E-4070, revised 3-13), which is no longer shipped:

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
   Interlayer effect: off (0.11.0, and again from 0.13.0). In color negative film each layer develops more strongly
   when only its own color is exposed than under neutral light (patent US 4,830,954 defines it as that rise in
   single-color gradation; Kodak's patents measure 1.3-2.2x for films made for optical printing). Part of that effect
   exists to correct the film's own impure dyes. This model's negative has pure dyes (Kodak publishes Gold's dye
   densities only as a neutral total), so adding the effect double-counted: 0.9.0-0.10.0 used the patent's minimum
   (15 / 25 / 10 %, red- / green- / blue-sensitive) and came out more saturated than every reference Mark compared.
   The step stays in the code at zero, so a measured Gold 200 value can be set if chart data become available.
3. Negative densities from Kodak's characteristic curves (Status M), held non-decreasing: Kodak draws the blue curve
   dipping 0.03 in the toe, which would make the deepest shadows print with a reversed blue response that the gray
   balance cannot map (0.7.0). 18% gray sits at Kodak's Log H Ref (-1.14),
   which gives a red density of 0.92, inside Kodak's normal gray-card range 0.85-1.05. The digitized curves give an
   ISO 5800 speed of 195 (box speed 200), a check on the digitizing.
4. Printing: each paper layer's exposure falls with the negative's density in its channel; the printer's color
   and density settings are solved so 18% gray prints neutral at display middle gray.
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

0.12.0 tried a spectral negative instead of steps 3-4 (stand-in dyes from Kodak's VISION3 250D brochure, shifted to fit
Gold's neutral; the paper exposed through the negative's spectrum; a green-layer interlayer of 42 %). Mark compared it
with 0.11.0 and with other test builds on EDGE against online Gold 200 scans and chose 0.11.0's color ("own model v.11
is mostly right"; "I find thin evidence for the neon greens"), so 0.13.0 prints as 0.11.0 did: model.py 1.8 gives
0.11.0's EDGE table exactly (check.py compares model 1.8 with model 1.6 at every table node). The spectral negative
stays in the code (model.NEGATIVE = "spectral", tools/standin_dyes.py and its data files) but is not used.

## The paper: EDGE
EDGE (Kodak E-7020) is the paper of many photo labs and one of the four papers Kodak's Gold 200 sheet lists. Against
Endura Premier its dyes are practically the same (peaks 445 / 550 / 650 nm, same widths); its tone curve is softer and
longer-scaled: mid-scale contrast (Status A, R / G / B) 3.15 / 2.90 / 2.90 against Endura's 3.55 / 3.57 / 3.75, top
densities 2.27 / 2.36 / 2.15 against 2.76 / 2.52 / 2.44. Kodak calls EDGE's tone scale "wide"; its curves agree. EDGE's
black on paper is lighter than Endura's (Oklab L 0.22 against 0.18); the profiles map the paper's black to display
black, so that difference is not in the profiles. The Endura profile was dropped in 0.13.0 (Mark, 2026-11-29: "not
sure people shooting Gold 200 are going for the fancy paper").

In the profiles (display value in -> out, green channel; middle gray fixed):

| In | 0.1 | 0.2 | 0.3 | 0.466 | 0.7 | 0.9 |
|---|---|---|---|---|---|---|
| Gold 200 Lab Print | 0.032 | 0.129 | 0.247 | 0.466 | 0.756 | 0.951 |
| Gold 200 Lab Print, warm | 0.032 | 0.129 | 0.246 | 0.466 | 0.755 | 0.951 |

## The warm version (optional)
"Gold 200 Lab Print, warm" is the same print with the printer's yellow filtration reduced by 2.5 CC (Kodak
color-compensating units; 0.01 log more blue exposure per CC on the paper's yellow-forming layer), the way a lab
warms a print with its filter pack. It is a choice, offered as an option, not Kodak data: Gold's reputation for warm
prints came partly from consumer labs' printing, which no data sheet records. Mark (2026-11-29) asked for the warmth to
be optional because it "makes the greens yellower than I would expect from Gold", and chose 2.5 CC. The filtration is
applied after the neutral printer and gray balance, so grays carry the cast as in a lab print: middle gray Oklab
b +1.15 x100 (a yellow cast; a -0.3, lightness within 0.2) - blue channel at middle gray 0.435 instead of 0.466.
Against the neutral profile (Lightroom-default renderings of natural colors): light skin about 9 degrees warmer,
greens about 2 degrees toward yellow, blue sky about 6 degrees toward cyan. Use the neutral profile with a warmer white
balance instead if you want warmth in a different amount.

## The bright versions (optional)
"Gold 200 Lab Print, bright" and "Gold 200 Lab Print, warm, bright" are the same prints made 2/3 stop lighter, as a lab
does when asked for a lighter print: the paper gets 2/3 stop more light through the same negative (model.py
exposure_ev), so tones move up the paper's own curve. Mark (2026-11-30): "This seems to match the sunny vibe that 200
is known for." The amount is a choice: 2/3 stop is the most that keeps every smoothness check within its limit
(all hues 9.94 / 9.96 against 10; a full stop reached 10.9 and looked clipped).

| Lightroom L* | 5 | 10 | 20 | 30 | 50 | 70 | 85 | 90 | 95 |
|---|---|---|---|---|---|---|---|---|---|
| Gold 200 Lab Print | 0.4 | 2.7 | 11.4 | 23.0 | 50.0 | 74.7 | 90.7 | 94.9 | 98.0 |
| Gold 200 Lab Print, bright | 0.9 | 5.6 | 20.4 | 36.6 | 66.0 | 85.8 | 95.5 | 97.6 | 99.0 |

Highlight separation (print difference / Lightroom difference) at L* 70-80 / 80-90 / 90-95: x1.12 / x0.90 / x0.63
normal, x0.70 / x0.48 / x0.28 bright - the highlights ease into the paper's white instead of clipping. Against the
neutral profile with Lightroom's Exposure at +2/3 (simulated with the curve the profiles assume), midtones and colors
are within 1-2 L*, but Lightroom's slider renders everything it puts above about 0.9 as pure white, while the bright
print keeps those tones apart.

## Grain presets
"G200 Grain 35mm" (Amount 36 at middle gray) and "G200 Grain 120" (Amount 25), and "G200 Reset" (1.2; was "G200 Grain Off")
(preset group "Gold 200"), for every profile (the warm version has the same print curve; on the bright versions see
Known limits); Size 70, Roughness 50.
Optional: the profiles do not depend on them. The Endura grain presets (named "G200 Grain 35mm / 120 <size>MP" before 0.13.0) were dropped with the
Endura profile in 0.13.0.
- One preset per negative format, for any file size (0.13.0; Mark: the file-size versions were "too close to each
  other to be worth having separate"). At the full-screen view, 12 MP and 42 MP files would need -9 % and +5 % of the
  24 MP Amount (35 mm 32 / 37, 120 22 / 26) - under the ~15 % difference in grain that is just noticeable in pictures
  (Zwick, SMPTE Journal 86(6), 1977; the rule used for Kodachrome's grain). The 24 MP values are used; the presets are
  the former "... 24MP" presets renamed (same settings, masks and internal IDs). Before 0.8.0 the 35 mm presets were
  56 / 76 / 91 and the 120 presets 39 / 53 / 63 (12 / 24 / 42 MP).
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
  x1.1905, were used before; from 0.13.0 the difference is left out, see above); mask grain is 1.42x global grain per unit (1.25 at Size 14). Exports and the screen can
  differ for mask grain: a full-size export of G200 Grain 35mm 24MP measured as Amount 86 against 76 designed, a
  1500-pixel JPEG export as about 68 (0.7.0 presets).
- Choices: the grain Size (70; Kodak gives no clump size; Mark, 2026-11-27: "size 70 looks ok") and the reference
  view (full screen; Kodak's 4x6 print at 14 in. would give 35 mm 24 MP Amount 23). Smaller views show less grain, as
  smaller prints of real film do.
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
G200 35mm (Lab Print + G200 Grain 35mm + G200 Film Sharpness, any camera), G200 120 No-AA (+ G200 Grain 120 + G200 Film
Sharpness) and G200 120 AA (+ G200 Grain 120 + G200 Film Sharpness 120 AA). Each embeds the profile as Lightroom stores
it and keeps the grain preset's masks and IDs; check.py checks every recipe against its parts. No edge burn or fill
flash (taste, per photo); no Amount slider; for the warm or bright print, switch the profile after applying. Mark,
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
- Paper: EDGE (Mark, 2026-11-27 added it; 2026-11-29 kept it alone). The EDGE traces are from E-7020 revised 12-17;
  Kodak's site also has a 04-19 revision of the same paper. Endura Premier (Mark, 2026-11-26) was shipped 0.1.0-0.12.0.
- The warm version's 2.5 CC (Mark, 2026-11-29) - a lab choice, see "The warm version".
- The bright versions' 2/3 stop (Mark, 2026-11-30) - see "The bright versions".
- No "+1 stop" print (tried in 0.13.0): a print made one stop lighter squeezes the highlights against the paper's
  white and looks clipped (Mark); Lightroom's Exposure slider clips at about +2.9 stops over middle gray before the
  profile, while film on EDGE keeps separating tones to about +4, so neither gives film's overexposed rolloff.
- No scan profile: lab scanners apply their own color and tone processing, for which no
  measurements are published - only lab descriptions in words - so a scan look would be matched by eye (Mark,
  2026-11-29: left out).
- Grays are kept neutral (neutral profile): the digitized typical curves leave a small crossover (film blue gamma
  0.59 vs red 0.54, amplified by the paper), which would tint deep shadows yellow. Kodak designs film and paper to print
  a neutral scale; check.py reports the crossover's size.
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
  them. Against Lightroom's default rendering: ColorChecker saturation x1.03 (median); greens of natural reflectances
  x1.00 with no hue change (the print adds no green boost: sunlit greens stay vivid because they are vivid in the
  scene). Bright colors already compress toward the paper's white when overexposed (x0.97 at +1 stop, x0.77 at +2).
- Grain on the bright versions: the grain presets' masks follow the normal print's grain-vs-tone curve. The lighter
  print's grain peaks lower (input L* 40-50 instead of 50-60); with the 35 mm preset the difference is at most 1.29
  8-bit levels (the masks fit the normal print within 0.55; on T-MAX, Mark could not see 1.47), so one preset set
  serves all four profiles.
- Overexposure printed normally (the lab correcting the printer) is not offered: at +3 stops it changes the print by
  about 1 Oklab unit (Mark: "very subtle -- only noticeable in bright blue skies"); Kodak's latitude hides it.
- Very dark deep blues just above black step by about 2.5 Oklab units (barely visible; check.py tests smoothness
  away from black: 7.7 against a limit of 10).
- The look is that of a print from a lab that prints to Kodak's aims (or, in the warm version, a lab that prints
  warmer). Many photos of Gold seen online are scans, not prints: a scan skips the paper's curve and the lab scanner
  applies its own color and tone settings, so scans are usually lighter and softer than the print.
- Ways to measure the interlayer strength and a lab-scan look to Gold 200 (none in hand yet): permission to measure
  published lab scans of a color chart on Gold 200 (requested 2026-11-28), or a chart shot on Gold 200 and scanned by
  labs (ideally on more than one scanner type) alongside a digital shot of the same chart.

## Install (test)
Lightroom Classic: copy release/Profiles/*.xmp and the files in release/Presets/ into Camera Raw's Settings
folder (Windows: %APPDATA%\Adobe\CameraRaw\Settings; macOS: ~/Library/Application Support/Adobe/CameraRaw/Settings) and
restart Lightroom, or use File > Import Develop Profiles and Presets on a zip of them. The profiles are "Gold 200 Lab
Print", "Gold 200 Lab Print, warm", "Gold 200 Lab Print, bright" and "Gold 200 Lab Print, warm, bright" in the profile
group "Gold 200"; the grain presets are in the preset group "Gold 200". The guide (Gold200_for_Lightroom_Guide.pdf)
covers using them. Upgrading: quit Lightroom and delete the earlier Gold 200 files (Gold200_*.xmp, G200_*.xmp, including in
subfolders) from that folder first - Lightroom can keep the old versions on import (seen with 0.4.0 -> 0.5.0: the
old six-mask presets stayed). Photos that used "Gold 200 + Endura" need another profile chosen. A grain preset should
add exactly two masks.

## License
Code MIT (LICENSE); profile, presets and LUTs CC BY-NC 4.0 (LICENSE-CONTENT); data traces are facts from Kodak's data sheets,
offered with credit. See LICENSING.md.
Inspired by Kodak Gold 200 film. Kodak, Gold, Endura, Ektacolor, Edge and VISION3 are trademarks of their respective owners. This independent
project is not affiliated with, sponsored or endorsed by Eastman Kodak Company or Kodak Alaris. Adobe, Lightroom and
Camera Raw are trademarks of Adobe; the profiles are independent and not made or endorsed by Adobe.
