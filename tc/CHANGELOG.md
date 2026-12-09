# Changelog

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
