# Changelog

## Repository only (2026-12-12, no release)
- README.md: new section "How it was made" - the method in two paragraphs (the three-strip camera and dye-transfer
  print modeled from period sources and Technicolor's 1938-39 dye curves; the four labeled corrections fitted to the
  1953 chart test, with the hold-out result; TC-Dense as a look choice). Profiles, presets, LUTs and guide unchanged;
  release/CHANGELOG.md gets this entry too (check.py requires it to match this file). The published 1.1 zip is unaffected.
- Top-level README.md: the TC row said 3-page guide; the 1.1 guide has 4 pages.

## 1.1 - 2026-12-11
- Both profiles (UUIDs unchanged, so photos using them pick up the change): a fourth empirical correction from
  Technicolor's 1953 Munsell-chart test - lightness by hue for saturated colors. The lift grows with saturation (full at
  C/L 0.25), so pale colors, foliage and skin change little while strong blues and blue-violets (up to about +10 %),
  blue-greens (+6-8 %) and greens (+4-6 %) gain lightness; neutrals, reds and yellows are essentially unchanged. Chart
  value error 0.57 -> 0.47 Munsell steps (0.49 with each chip left out of the fit); hue and chroma errors unchanged.
- LUTs rebuilt from the new profiles; guide 1.1 (corrections, choices table, tried-and-not-added: a purple correction
  that scrambled neighboring purples).
- check.py 1.1: the hue rotations must keep hue order (no fold); the lightness step must leave neutrals unchanged.
- build.py, check.py and make_guide.py 1.0 kept in old/.

## 1.0 - 2026-12-09
- First release. Two Look profiles in the group "TC": **TC-Dense** (dense, rich midtones with a dye-transfer toe) and
  **TC-Standard** (middle gray at the density Technicolor's 1953 report measured), with .cube LUTs in sRGB,
  Display P3 and ProPhoto, and a guide (TC_for_Lightroom_Guide.pdf).
- Model: three-strip camera records (2/3 of the light to the bipack through a Wratten No. 32, 1/3 through a No. 58 green;
  blue record on orthochromatic film), a logistic print curve (overall gamma 1.85), Technicolor's own 1938-39 standard
  production dyes (George Eastman Museum, Andreas papers), projection at 5400 K.
- Three empirical corrections fitted to Technicolor's 1953 Munsell-chart test of a three-strip print: blues toward
  violet (up to 20 degrees), greens toward yellow (up to 20 degrees; the chart's best fit was 30, 20 was
  chosen in testing so foliage does not look sickly - within the chart's precision), saturation by hue (yellows +35 %, oranges / skin
  and yellow-greens +17 %, blue-violets and purples +17-20 %, grass greens -18 %, reds -9 %), never past what the dyes
  can print.
- Development history (profiles B to Q, December 5-8, 2026) is summarized in the guide's background section.
