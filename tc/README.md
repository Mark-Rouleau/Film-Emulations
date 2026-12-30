# TC - Technicolor three-strip dye-transfer profiles (Lightroom / Camera Raw) - v2.3

![Two classic cars in Havana with TC-Print; small below, with Adobe Standard](../samples/tc.jpg)

*Large: the profile "TC-Print". Small: the same photo with Adobe Standard; nothing else changed. Photo: [Franklin Aguilar Matos](https://discuss.pixls.us/t/cars-and-colors-in-havana-to-play-with/39870), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), cropped ([details](../samples/README.md)).*

Profiles that emulate the look of a Technicolor print - the three-strip dye-transfer process of the 1930s-50s - for
Lightroom and Camera Raw. "TC" is the short name the profiles and presets carry in Lightroom.

Version 2.3 (December 19, 2026; TC Film Sharpness refitted): two Look profiles, TC-Print and TC-Theater, modeled on the three-strip Technicolor dye-transfer process
(No. IV, 1932-1955), their LUTs, three presets (TC Fill Flash, 2.1; TC Film Sharpness and TC Grain 35mm, 2.2), two one-click recipes (TC Print 35mm and TC Theater 35mm, 2.2) and a guide (TC_for_Lightroom_Guide.pdf, make_guide.py).

## Where the files are
- release/ holds the shipped files: Profiles/TC_Print.xmp and TC_Theater.xmp, Presets/TC_Fill_Flash.xmp (2.1), TC_Film_Sharpness.xmp and TC_Grain_35mm.xmp (2.2), Recipes/TC_Print_35mm.xmp and TC_Theater_35mm.xmp (2.2), LUTs (cube)/ (sRGB; Display P3 and ProPhoto in
  subfolders), TC_for_Lightroom_Guide.pdf, README.txt, CHANGELOG.md and the license files.
- Build: `python3 build.py` (writes release/, the guide included). Check: `python3 check.py` (must end "ALL CHECKS OK").
- process.py: camera, dyes, print gray balance and projection. build.py imports Gold 200's model.py and adobe_table.py
  (gold200/, same repository) for Lightroom's Adobe Standard curve, the camera fit and the table encoder.
- data/: the 1938-39 dye curves (with the museum's citation), the 1928 Wratten filter tables and Technicolor's 1953
  gray-scale measurement of a print (Table IV, with its citation).
- old/: the 1.0 and 1.1 versions of build.py, check.py and make_guide.py (records; not run).
- tools/: digitize.py and clean_traces.py, which read the dye curves from the museum's scans (not included).

## Install
For a first install, use **File > Import Develop Profiles and Presets** in Lightroom Classic (Develop module), or **File > Import Profiles & Presets**
in Lightroom, and choose the downloaded zip. [All steps](../README.md#installing).
If you have an earlier version, read the upgrade notes in [`release/README.txt`](release/README.txt) first.

## How it was made
Three-strip Technicolor was a camera and a printing process rather than a film you could buy: a beam-splitter camera
exposed three black-and-white negatives through color filters, and the print was made by transferring yellow, magenta
and cyan dyes, one per negative, onto a blank film. The profiles model that process step by step. The camera's optics
and filters come from period publications and Kodak's 1928 Wratten filter tables. The print's dyes are Technicolor's
own 1938-39 production standards, traced from the spectrophotometer sheets in the George Eastman Museum's Andreas
collection; the print curve and gray balance follow, and the print is viewed as projected at 5400 K. Where no source
gives a value (the cut-off of the blue record's orthochromatic film), a typical value is used and labeled as such.

The model on its own rendered some colors differently from Technicolor's own 1953 test of a three-strip print against
a Munsell color chart, so four corrections were fitted to that chart - blue hue, green hue, saturation by hue and
lightness by hue - with neutrals untouched, each labeled as an empirical correction. The errors before and after are
published, including a test leaving each chip out of the fit, which shows the saturation correction keeps only about
half its gain. TC-Print's tone is fitted to Technicolor's 1953 measurement of a print's gray scale; TC-Theater shows
that print as it looked in a dark theater (CIECAM02). check.py rebuilds every shipped file and checks gray balance,
smoothness, hue order, the 1953 gray scale and the LUTs.

## What it is
1. Lightroom's rendering is taken back to scene values (Gold 200's measured Adobe Standard curve).
2. Three camera records: a beam-splitter prism sends 2/3 of the light through a Wratten No. 32 magenta filter to a
   bipack (blue record on orthochromatic film, red record on panchromatic film behind a red-orange layer) and 1/3
   through a No. 58 green filter to the green record (American Cinematographer, Jan. 1935; Cornwell-Clyne 1951;
   Kodak's 1928 Wratten tables; Eastman Supersensitive Panchromatic, Huse and Chambers 1931). No source names the
   production camera's green filter; No. 58 is supported by L. T. Troland's diary for June 13, 1931 (Technicolor
   notebooks collection, George Eastman Museum): Technicolor's research director shot three-color test negatives
   through Wratten No. 47, No. 58 (B2) and F filters while the camera was being designed, with good exposure balance. The ortho cut-off (590 nm)
   is a typical value, not a Technicolor measurement.
3. A logistic print curve per record, overall gamma 1.85, with a dye-transfer toe that prints the midtones denser and
   fades out toward the highlights. Its two settings (-0.6 EV, fading at display 0.95) were fitted (2.0) to
   Technicolor's 1953 report, Table IV - the visual density of each Munsell gray on a three-strip print, relative to its
   white: mean error N9-N4 0.11 Munsell value steps (1.1's TC-Dense 0.23; the retired TC-Standard 0.53, about a value
   step too light in the midtones - the 1.0 / 1.1 docs said TC-Standard matched the report; that compared an absolute
   density without the print's own white and was wrong). The deepest grays (N3-N2) printed lighter on the real print,
   whose black sat above true black; the profiles keep a full black for printing.
4. Each record's density becomes an amount of one of Technicolor's 1938-39 standard dyes, gray-balanced so a neutral
   prints neutral; the print is viewed under a 5400 K projector, the eye adapted to the clear film.
5. Lightroom's black and white map to 0 and 1; grays are balanced onto the green channel.
6. Four corrections in Oklab, fitted to Technicolor's 1953 Munsell-chart test of a three-strip print (Andreas papers,
   AT-109 F27, Table VII): blues rotated toward violet, greens toward yellow, saturation scaled by hue and (1.1)
   lightness scaled by hue for saturated colors, the lift growing with saturation. They are empirical: the model
   without them renders blues too cyan, grass greens too blue-green, yellows and blue-violets too pale and strong
   blues, blue-greens and greens too dark compared with that print. Hue error on the 31 chart chips 3.3 -> 2.5 Munsell
   steps, chroma error 1.34 -> 0.78 steps, value error 0.57 -> 0.47 steps. With each chip left out of the fit in turn,
   the lightness correction still gives 0.49; the saturation correction keeps about half its gain (1.39 -> about 1.2),
   so the chroma figure is optimistic. The green rotation is 20 degrees, less than the chart's best fit (30), chosen in testing so foliage
   does not look olive; the difference is within the chart's precision (visual matches in 2.5-5-step increments).
7. TC-Theater only (2.0): a dark theater makes a print look lighter and softer than its densities (release prints
   were made contrasty for it). Each TC-Print color's CIECAM02 appearance (lightness, chroma, hue; eyes adapted) on a
   55 cd/m2 (16 fL) screen in a dark room (SMPTE 196M) becomes the color with the same appearance on a monitor in a
   dim room (100 cd/m2, assumed; 80-160 change grays by 0.001). Black and white unchanged, grays neutral.

## Checks
`check.py`: rebuild identical (tables, LUTs, guide), data citations and traced peaks, gray neutrality, middle gray,
smoothness limits (Gold 200's), hue rotations keep hue order (1.1), the lightness step leaves neutrals alone, TC-Print's
gray scale against the 1953 measurement and the CIECAM02 step (2.0), table = model, every LUT vs the profile in its own space, version and names, the presets (2.1-2.2: values, templates, the sharpness fit reproduced), privacy
scan. Informational: colors past sRGB / Display P3 (the dyes print colors past sRGB; P3 and ProPhoto LUTs keep them).

## Fill flash preset (2.1)
TC Fill Flash is the fill-flash preset of the other films (KC Fill Flash, G200 Fill Flash, TMax100 Fill Flash), replicated
for TC when the preset names were normalized across the films (Mark, 2026-12-13). It is Mark's Lightroom-saved preset
(data/lrc_fill_flash_template.xmp, byte-identical to the other films' copies) with only names, IDs, the reviewed values,
the radial and the description replaced (presets.py; check.py checks the 16 lines): a Depth Range mask intersected with a
centered radial 2 % inside the frame, Exposure +0.77 (a flash half a stop under the ambient light) and Shadows +85, no
color change (the profiles are balanced to daylight). A photo technique, not process data. The mask is named "Fill
flash"; its Amount slider sets the flash power. No reset preset: TC Fill Flash sets no global setting, and presets
cannot delete masks.

## Film sharpness and grain presets (2.2)
**Why a sharpness preset adds blur.** The name means the print's sharpness, not sharpening. A digital file holds far
more fine detail than a dye-transfer print did: Technicolor's own 1949 readings put the print at about a third of the
detail of the matrix it was printed from - 21 to 38 lines per millimeter on the 35 mm frame, depending on contrast - while
a 24 MP file can record up to about 140, and Lightroom sharpens raw files on top of that. Matching the print therefore means
removing detail, and more than KC Film Sharpness removes, because a dye-transfer print was much softer than a Kodachrome
slide. Lightroom can remove detail only with a mask's Sharpness below -50 (which blurs) and negative Texture; the blur is
fixed in pixels, hence the values by file size below. The preset matches the print as seen from a theater seat, so it is
gentler than the print looks under a magnifier. TC Grain 35mm puts crisp grain over the softer image, which brings back much
of the impression of sharpness, as grain did on the screen.

TC Film Sharpness: one mask over every tone with Sharpness -54 and Texture -30, the softness of a dye-transfer print from
Technicolor's own definition readings - data/technicolor_1949_definition.csv (C. L. Isham to L. M. Dearing, April 30,
1949, Table II: the IB transfer resolved 38 / 30 / 21 lines/mm in its magenta record at 1000:1 / 8:1 / 2:1, about a third
of its matrix); C. F. J. Overhage, November 14, 1939, read the 1939 production dyes W-142 / W-141 at 27 / 22 lines/mm by
machine transfer. tools/fit_film_sharpness.py 0.4 turns the readings into a print MTF (threshold model calibrated on
Kodachrome 25's own MTF and resolving power; two MTF shapes that reproduce the readings, a third that does not is dropped),
divides by a modeled sensor and fits Lightroom's measured mask blur and Texture over 12 / 14.6 / 24 / 42 MP files with
and without an anti-aliasing filter. The print is seen from 4 screen widths in a theater (14 degrees; classic seating ran
from 2 to 6 widths), matched at a full-screen view - Mark's choice after tests at 41.6 / 36 / 30 degrees and 3 widths.
Lightroom's blur is fixed in pixels: -52 for ~12 MP, -53 for ~16 MP, -57 for ~42 MP (in the description). 2.3 refitted
these on Kodachrome 25's corrected MTF (Kodachrome 2.6); 2.2 had -55 and -53 / -59. Negative Texture is
Lightroom's measured +50 response extended (not measured).
TC Grain 35mm (named by the preset naming rule, as KC Grain 35mm; it keeps the IDs of the earlier test name "TC Grain"): global Amount 6 plus one mask "Grain light tones" (input lightness 57-95, full 73-83) to about Amount 26, Size 70 -
twice Mark's measured just-visible level at a full-screen view (Gold 200's blind test). The shape follows J. M. Andreas
(1942, AT-106 F35): print grain worst at densities 0.2-0.4 (skies), much smoother in denser areas. Strength, size and the
dark-tone share are choices: no grain strength survives in Technicolor's digitized records. Both presets are written from
the Lightroom-saved grain-mask template Kodachrome uses (data/lrc_grain_mask_template.xmp, byte-identical).

## Recipes (2.2)
TC Print 35mm and TC Theater 35mm (group "TC Recipes"): the profile plus TC Film Sharpness and TC Grain 35mm in one click
(Mark, 2026-12-15). recipes.py 1.0 builds each one from the shipped files - the grain preset's text and mask, TC Film
Sharpness's mask added with the same correction and mask IDs (so a preset applied on top does not stack a second mask, as
Kodachrome 2.3 found), and the profile embedded as a Look the way Lightroom saves one - and check.py verifies that every
recipe equals its parts. Named as Gold 200's recipes: prefix, look, format. No fill flash (per photo); no Amount slider.
