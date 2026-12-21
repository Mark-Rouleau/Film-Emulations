# Slide profile inspired by Kodak EKTACHROME 64 (Lightroom / Camera Raw) - v1.0

One Lightroom profile, "E64 Slide", that renders a photo the way a fresh, unfaded KODAK EKTACHROME 64 slide of the first
E-6 generation (1977) would have: built from Kodak's own published data for the film, not from memory of how it looked.

## What you get
- Profile **E64 Slide** (group "Ektachrome"): wide color (ProPhoto table).
- Presets: **E64 Film Sharpness** (the film's sharpness, from Kodak's MTF data), **E64 Grain 35mm** (the film's grain, from
  Kodak's measured granularity), **E64 Magazine Print** (the slide as a magazine printed it) and **E64 Fill Flash**.
- Recipes (group "Ektachrome Recipes", one click): **E64 Slide 35mm** = E64 Slide + E64 Film Sharpness + E64 Grain 35mm;
  **E64 Magazine Print 35mm** = the same + E64 Magazine Print. Built from the presets and profile (recipes.py), so they
  always equal their parts; same masks as the presets, so applying a preset on top adds no second mask.
- .cube LUTs of the profile in sRGB, Display P3 and ProPhoto RGB.

## How to use it
1. Set exposure with Lightroom's Exposure slider only; leave Contrast, Highlights, Shadows, Whites and Blacks at 0 (the
   profile supplies the tone).
2. White-balance so grays are neutral. The profile adds the film's slight cool cast on top: if your white balance is
   already cool, the cast will look stronger, as it would on a real slide.
3. Pick the profile. 4. Optional: add the presets.

## How it was made
- **Data:** Kodak publication E-77 (December 1977), data sheet DS-14 for EKTACHROME 64 Professional (EPR; the consumer
  Ektachrome 64 shares its data). Its charts were traced from a page scan, corrected for the scan's slight skew and
  calibrated on each chart's own tick marks. Checks against numbers Kodak states separately: the ISO speed computed from
  the traced curves is 64.2 (box speed 64), and the dyes, normalized as Kodak drew them, give a visual density of 0.998
  under D50 (Kodak: 1.0).
- **The dyes** were also checked against Kodak's own measured colors of its Ektachrome target (Q-60E batch data,
  1993-2007): each single-dye scale matches our traced dye in hue within a few degrees.
- **The model** (src/ekta_model.py) undoes Lightroom's default tone to get back to scene light, exposes the film's three
  layers with Kodak's spectral sensitivities, develops them with Kodak's characteristic curves, and views the slide's
  dyes under D50. Middle gray sits where Kodak's speed point and a standard exposure meter put an average scene.
- **The cast (measured, not straight from Kodak's curves):** run through this model, Kodak's curves give every film a cool
  cast - EKTACHROME 64 the most (Oklab chroma 3.45 x100 at middle gray), but also E100, which Kodak called "neutral color
  balance" (1.98), and Kodachrome 25 / 64 (1.20 / 1.57). The part they share is taken as a property of the curves or the
  chain, not of the film: the profile keeps EKTACHROME 64's cast relative to the mean of those three (tools/reference_cast.py),
  and at the size of Kodak's own 1977 advice for bluish slides, a CC05Y filter (about 0.9; the direction - cyan-blue - stays
  the data's). With the full cast, light skin lost up to half its color and identified EKTACHROME 64 scans looked far less
  cool; at this size, skies match those scans (hue 260.6 vs 249.9-261.3).
- **Dark blues (measured correction):** Kodak's data turn blues toward violet, more the darker they are (+14 deg drift
  from light to dark blues). In two identified EKTACHROME 64 slide scans (a blue wall; a street in 1990) dark blues stay
  within about 5 deg of light ones, so dark blues are turned back 11.1 deg (fitted per scan: 11.6 / 10.5), fading out by
  mid-light tones. Skies, purples, skin and grays are unchanged. Two scans from unknown scanners - a small sample.
- **Wide color:** the table is in ProPhoto primaries, so no color the film can show is clipped in the profile.

- **E64 Magazine Print:** the slide reproduced in a magazine, offset on coated paper, from the published characterization
  of that printing (FOGRA39, ISO 12647-2; tools/fit_magazine_print.py - the data file is free from Fogra / the ICC registry,
  not included). The page's black is far lighter than the slide's (density 1.96 vs 2.98): black point compensation, as
  color-managed separations do, lifts it as a tone curve (paper white stays white). Reds and oranges lose color the inks
  cannot reach: Saturation -8 / -11, the values that bring natural colors closest to the page (90 % within 1.8 Oklab x100,
  against 3.0 with the curve alone). Not one magazine or year.

## Choices (not set by data)
- Tone anchor: an average metered scene (my choice over a gray-card reading, which would print about 0.85 stop darker).
- Grain strength follows the film's measured granularity, by Kodachrome's method; grain Size 14 is a choice.
- Film sharpness: Kodak's 1977 MTF curve (traced from a scan, tools/trace_e77_mtf.py), fitted with Kodachrome's model
  (tools/fit_film_sharpness.py) after putting it on the footing of Kodak's later sheets that Kodachrome 64's preset uses
  (Texture -7; -10 on the 1977 curve as drawn) - a choice, so the films compare on one scale.

- E64 Magazine Print: black point compensation stands in for the separation craft of the period, which varied and is not
  in the data; the most saturated purples, magentas and deep blues the slide can hold lose more on a real page than one
  hue-band slider can show; Lightroom's HSL Saturation taken as scaling color about linearly (to check on exports).

## Known limits
- The cast's size and the dark-blue correction rest on a handful of identified EKTACHROME 64 scans online and on Kodak's
  CC05Y advice, not on measured slides. Skin is not corrected: like every film here run from Kodak's data alone it comes
  out slightly less colorful than Lightroom's default (light skin x0.77 with the cast); Kodachrome's skin correction was
  fitted to archive scans that EKTACHROME 64 lacks.
- No interlayer effects (not published), no fading (on purpose).
- The darkest saturated reds step up from black a little more than in the other films (check.py records the ceiling).
- Very saturated dark reds and magentas with almost no green come out lighter than they go in (the film's
  sensitivity overlap; Kodachrome 25 / 64 share this).

## Files
build.py (builds release/), presets.py, src/ekta_model.py (the model), tools/statusa_map.py, data/ (traces and fits).

See LICENSING.md. Inspired by Kodak EKTACHROME 64 film. Kodak and Ektachrome are trademarks of their respective
owners; this independent project is not affiliated with, sponsored or endorsed by Eastman Kodak Company or Kodak Alaris.
