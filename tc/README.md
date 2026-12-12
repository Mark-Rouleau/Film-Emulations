# TC - three-strip dye-transfer profiles (Lightroom / Camera Raw) - v1.1

Version 1.1 (December 11, 2026): two Look profiles modeled on the three-strip Technicolor dye-transfer process
(No. IV, 1932-1955), their LUTs and a guide (TC_for_Lightroom_Guide.pdf, make_guide.py).

## Where the files are
- release/ holds the shipped files: Profiles/TC_Dense.xmp and TC_Standard.xmp, LUTs (cube)/ (sRGB; Display P3 and ProPhoto in
  subfolders), TC_for_Lightroom_Guide.pdf, README.txt, CHANGELOG.md and the license files.
- Build: `python3 build.py` (writes release/, the guide included). Check: `python3 check.py` (must end "ALL CHECKS OK").
- process.py: camera, dyes, print gray balance and projection. build.py imports Gold 200's model.py and adobe_table.py
  (gold200/, same repository) for Lightroom's Adobe Standard curve, the camera fit and the table encoder.
- data/: the 1938-39 dye curves (with the museum's citation) and the 1928 Wratten filter tables.
- old/: the 1.0 versions of build.py, check.py and make_guide.py (records; not run).
- tools/: digitize.py and clean_traces.py, which read the dye curves from the museum's scans (not included).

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
half its gain. TC-Standard prints at the density the 1953 report measured; TC-Dense's denser midtones are a look
choice. check.py rebuilds every shipped file and checks gray balance, smoothness, hue order and the LUTs.

## What it is
1. Lightroom's rendering is taken back to scene values (Gold 200's measured Adobe Standard curve).
2. Three camera records: a beam-splitter prism sends 2/3 of the light through a Wratten No. 32 magenta filter to a
   bipack (blue record on orthochromatic film, red record on panchromatic film behind a red-orange layer) and 1/3
   through a No. 58 green filter to the green record (American Cinematographer, Jan. 1935; Cornwell-Clyne 1951;
   Kodak's 1928 Wratten tables; Eastman Supersensitive Panchromatic, Huse and Chambers 1931). The ortho cut-off (590 nm)
   is a typical value, not a Technicolor measurement.
3. A logistic print curve per record, overall gamma 1.85. TC-Standard puts display middle gray at middle gray
   (a mid-gray chip prints at visual density about 0.92, as Technicolor's 1953 report measured). TC-Dense prints the
   midtones half a stop denser with a sharper toe and leaves the upper tones alone (a look choice).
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

## Checks
`check.py`: rebuild identical (tables, LUTs, guide), data citations and traced peaks, gray neutrality, middle gray,
smoothness limits (Gold 200's), hue rotations keep hue order (1.1), the lightness step leaves neutrals alone, table = model, every LUT vs the profile in its own space, version and names, privacy
scan. Informational: colors past sRGB / Display P3 (the dyes print colors past sRGB; P3 and ProPhoto LUTs keep them).
