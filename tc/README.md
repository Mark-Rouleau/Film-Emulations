# TC - three-strip dye-transfer profiles (Lightroom / Camera Raw) - v1.0

Version 1.0 (December 9, 2026): two Look profiles modeled on the three-strip Technicolor dye-transfer process
(No. IV, 1932-1955), their LUTs and a guide (TC_for_Lightroom_Guide.pdf, make_guide.py).

## Where the files are
- release/ holds the shipped files: Profiles/TC_Dense.xmp and TC_Standard.xmp, LUTs (cube)/ (sRGB; Display P3 and ProPhoto in
  subfolders), TC_for_Lightroom_Guide.pdf, README.txt, CHANGELOG.md and the license files.
- Build: `python3 build.py` (writes release/, the guide included). Check: `python3 check.py` (must end "ALL CHECKS OK").
- process.py: camera, dyes, print gray balance and projection. build.py imports Gold 200's model.py and adobe_table.py
  (gold200/, same repository) for Lightroom's Adobe Standard curve, the camera fit and the table encoder.
- data/: the 1938-39 dye curves (with the museum's citation) and the 1928 Wratten filter tables.
- tools/: digitize.py and clean_traces.py, which read the dye curves from the museum's scans (not included).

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
6. Three corrections in Oklab, fitted to Technicolor's 1953 Munsell-chart test of a three-strip print (Andreas papers,
   AT-109 F27, Table VII): blues rotated toward violet, greens toward yellow, saturation scaled by hue. They are
   empirical: the model without them renders blues too cyan, grass greens too blue-green and yellows and blue-violets
   too pale compared with that print. Hue error on the 31 chart chips 3.3 -> 2.5 Munsell steps, chroma error
   1.34 -> 0.78 steps. The green rotation is 20 degrees, less than the chart's best fit (30), chosen in testing so foliage
   does not look olive; the difference is within the chart's precision (visual matches in 2.5-5-step increments).

## Checks
`check.py`: rebuild identical (tables, LUTs, guide), data citations and traced peaks, gray neutrality, middle gray,
smoothness limits (Gold 200's), table = model, every LUT vs the profile in its own space, version and names, privacy
scan. Informational: colors past sRGB / Display P3 (the dyes print colors past sRGB; P3 and ProPhoto LUTs keep them).
