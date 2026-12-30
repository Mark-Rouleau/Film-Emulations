# Kodachrome for Lightroom

![Two classic cars in Havana with 1939-1954 KC Slide; small below, with Adobe Standard](../samples/kodachrome.jpg)

*Large: the profile "1939-1954 KC Slide". Small: the same photo with Adobe Standard; nothing else changed. Photo: [Franklin Aguilar Matos](https://discuss.pixls.us/t/cars-and-colors-in-havana-to-play-with/39870), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), cropped ([details](../samples/README.md)).*

*Inspired by Kodak Kodachrome film.* Kodak and Kodachrome are trademarks of their respective owners; this independent
project is not affiliated with, sponsored or endorsed by Eastman Kodak Company or Kodak Alaris.

Camera profiles and develop presets for Adobe Lightroom Classic that render digital photos the way Kodachrome
slides look, built from measurements of real slides rather than from memory of how Kodachrome "should" look.

**Current release: 2.7 (December 25, 2026).** Everything a Lightroom user needs is in [`release/`](release/):

| Folder | What it is |
|---|---|
| `release/Profiles/` | 8 camera profiles (group "Kodachrome"): **1939-1954 KC Slide**, **1938-1951 KC Sheet**, **1955-1973 KC Slide**, **1974-2010 KC Slide K25** and **1974-2010 KC Slide K64** (the last three Display P3: they hold colors beyond sRGB). 1955-1973, K25 and K64 often look almost identical, because the data say they should. New in 2.7, the same slides printed on a silver-dye bleach material: **1967-1973 KC Slide Dye-Bleach Print**, **1974-2010 KC Slide K25 Dye-Bleach Print** and **1974-2010 KC Slide K64 Dye-Bleach Print** |
| `release/Presets/` | 12 presets: KC Classic Slide, KC Old Lens, KC Grain 35mm, KC Film Sharpness K25 and K64, KC Projector Fading 20 min, KC Fill Flash, the print looks, KC Edge Burn for prints, and resets |
| `release/Recipes/` | 11 one-click era looks (profile + presets), e.g. KC 1940s Slide, KC 1955-1973 Slide, KC 1970s Dye-Bleach Print K64 |
| `release/LUTs (cube)/` | the same eight looks as .cube LUTs for other software: sRGB / Rec.709 (top level), `Display P3/` and `ProPhoto/` - use the one that matches the document; results vary by host app, see the guide's section on the LUTs |
| `release/Kodachrome_for_Lightroom_Guide.pdf` | 14-page guide: Part 1 how to use the profiles, presets, recipes and LUTs; Part 2 what the data show |

## Install

For a first install in Lightroom Classic:

1. Download and unzip the [current release](https://github.com/Mark-Rouleau/Film-Emulations#film-emulations) (the Download link in the table).
2. Profiles: Develop > Profile Browser (the four-squares icon) > **+** > Import Profiles > choose all files in `Profiles/`.
3. Presets and recipes: Develop > Presets panel > **+** > Import Presets > choose all files in `Presets/`, then the same for `Recipes/`.
4. Pick a profile in the Profile Browser, group "Kodachrome", or click a recipe in "Kodachrome Recipes (KC)".

The LUTs are for other software; Lightroom does not import them. If you have an earlier release, follow the upgrade steps in
[`release/README.txt`](release/README.txt) instead.

KC Old Lens, KC Reset All and the recipes need
Lightroom Classic 16 (they use the Glow panel); KC Fill Flash needs a recent Lightroom with Depth Range masking (made in
Lightroom Classic 16); the profiles and the other presets work in earlier versions.

## Kodachrome: my white whale

After discovering hundreds of Kodachrome slides, I became obsessed with capturing the film's unique look in Lightroom.
Unfortunately, the presets and profiles I found often fell short: they ended up looking either like a parody of the
beloved film or something so far removed it was unrecognizable.

Look: film is chemistry and digital is physics, and film is affected by things that don't bother digital sensors. The
film's age and how it was stored - especially heat - can change its look dramatically. Then there is printing:
Cibachrome, dye transfer and internegatives all changed the look again.

Worse, while Kodachrome's dyes are remarkably stable in the dark, they fade surprisingly quickly in a projector. The
magenta dye goes first, most in the lightest areas, so after enough slide shows pale skies shift toward teal and light
tones toward green - a matter of minutes of projection, not years.

And once the digital era overlapped, there were scanners: different scanners and scanning methods each add their own
color, and slides posted on photo-sharing sites such as Flickr may have been edited as well.

So: pretty much impossible.

But as someone who doesn't like giving up, I tried a different approach. Using Kodak's published data sheets, my own
slides, and slides from the Library of Congress and other archives, I worked with Claude, an AI model, to build
Kodachrome profiles from measured color data rather than memory - aiming for the film's signature colors without
exaggerating them.

*- Mark Rouleau*

## FAQ

**Why is there a profile for Kodachrome 25 and 64, but not for Kodachrome II or Kodachrome X?**
Because the profiles follow what the data can tell apart. Kodachrome 25 and 64 (1974-2010) are the only Kodachromes
Kodak published full data for, so each has its own profile built from that data. For the earlier films there are only
the slides themselves: one photographer's slides from 1940 to 1969 (the Cushman collection) show one clear change, in
the mid-1950s - mainly richer skies - most likely the K-11 process of 1955, not a new film. Kodachrome II and X (1961-62)
were measured too, and a profile for them was built and then withdrawn before release (2.1.1): most of their paler
skies came from lighter scans of a film with lighter blacks, not from different color; a shift of reds toward crimson
was not borne out; and what remained differed from 1955-1973 less than K25 differs from K64 - below what shows in a
photo. So 1955-1973 covers Kodachrome, Kodachrome II and X; their blue hue did carry into the K25 and K64 profiles. Hence 1939-1954, 1955-1973, K25 and K64, plus the 4x5 sheet film used for portraits
and studio work. The three later profiles often look almost identical, because the data says they should.

**Why are the skies different from what I see in online scans?**
Most online scans differ from the slide in at least one way: faded by projection (which turns light skies teal), the
scanner's own color, or edited before posting. The profiles follow Kodak's film data and archive measurements instead:
a typical clear sky sits slightly toward violet compared with a modern camera, and turns teal only as the sky gets
brighter, as the film did. If you want the faded-slide look, use KC Projector Fading 20 min.

**Why is the grain so subtle?**
Kodachrome was famously fine-grained. KC Grain 35mm sets the grain at its measured strength (Kodak's data, for a file of
about 24 MP), which is barely visible at 100 % - in testing it needed about three times that strength to show at a
full-screen view. It still adds a little analog texture that a clean digital file lacks. If you want visible grain,
raise the preset's Amount.

**I like the projector-fading look, but I want more or less than 20 minutes of projection.**
Use the preset's Amount slider. The effect scales linearly with projection time: Amount 50 = about 10 minutes,
150 = about 30 minutes, and 200 (the maximum) = about 40 minutes.

**Why do the KC Film Sharpness K25 / K64 presets make fine detail more blurry?**
Kodak's published data and MTF curves show that K25 and K64 could not resolve fine details to the level of modern digital cameras, and a slight blurring using a negative sharpening mask matched the data Kodak published. I don't have data for earlier versions of Kodachrome, so any sharpening settings would be a guess.

## How it was made

Kodachrome can no longer be bought or processed, and Kodak published full data only for its last versions, so the
profiles draw on two kinds of evidence. The earlier eras are 33×33×33 look tables fitted to color statistics measured
on real Kodachrome slides: Library of Congress FSA/OWI (1939-45) and John Margolies (1974-2008) slides, the Indiana
University Charles W. Cushman collection, about 200 Creative Commons scans, and a private collection of family slides.
1939-1954 KC Slide is fitted to the FSA/OWI slides and Cushman's 1946-55 slides; 1938-1951 KC Sheet shares its color
with the denser tone of the OWI 4x5 transparencies; 1955-1973 KC Slide weighs three archives equally, with its tone
from Kodak's Kodachrome 64 data. Where the eras split was measured, not assumed: Cushman photographed on Kodachrome
from 1940 to 1969, so a change in his slides is the film's (or its processing's), not a new photographer's - and
1,300 of his slides put the clearest change in the mid-1950s skies.

Kodachrome 25 and 64 (1974-2010) are built from Kodak's own data (E-55) through the film model used for Gold 200,
then given small corrections measured against the slide archives (greens, skin, yellows, blues), each labeled as such,
because Kodak's curves alone disagreed with the slides in consistent ways. Tone and grain come from Kodak's published
datasheets (E-55, E-88); KC Film Sharpness K25 / K64 from Kodak's MTF data; KC Projector Fading from published fading
measurements (Wilhelm, 1993). Changes are now measured on a set of 53 test photos before they are tried in
Lightroom; a change too small to see is held rather than shipped on its own. The guide explains the main findings: how the slide eras were set, how the K25 / K64 profiles are built from Kodak's data, how skies,
oranges and yellows shift with exposure, and what was tested and left out.

The dye-bleach prints (2.7) are a second photograph: the slide's own dye spectra expose a model of the silver-dye bleach material
built on the curves, sensitivity and dyes Ilford published for it (src/dye_bleach_print.py; the material itself is shared with
EKTACHROME 64's print, ektachrome/src/dye_bleach.py). The K25 and K64 prints start from Kodak's data without the slide profiles'
archive corrections, because those are colors measured on scans, not dyes a print could be exposed through. The 1967-1973 print (the material went on sale in 1967) takes the 1955-1973 slide profile apart with Kodachrome 64's dyes, a stand-in, as none were
published for those films. Two printing choices: strong reds take their lightness from the slide, because in an unmasked print every
bright vivid red comes out the same; measured skin tones do not visibly change. And
one for greens: dark leaves fall to the bottom of the material's curves and would turn blue-green and far too strong, so a green is the slide
profile's color times what the material does to it, held in the shadows at what it does at middle gray. Contrast masks, gloss and paper base are not modeled, and I have
not compared the prints with real ones. There is no such print for the earlier eras: the material was sold from 1967.

Design rules the files are checked against: grays stay neutral and monotonic, no hue reversals, no vignette or grain
in the profiles, colors follow the slide data, and colors beyond sRGB only where Kodak's measurements of the film reach
(1955-1973, K25 and K64; Kodak's Q-60 K3 target and datasheets) or the print material's dyes do.

## Repository layout

```
release/   the shipped Lightroom files (what users download)
tables/    the profile tables (float32 .npy) + names and descriptions (profiles.json) - the source of the profiles; *_P3.npy
           are Display P3 profile tables (sRGB LUTs are built from the sRGB tables, Display P3 and ProPhoto LUTs from the P3
           tables). 1956-2010_KC_Slide*.npy is no longer shipped (Release 2.0); it is the source of 1955-1973 and of the
           K25 / K64 tone. 1955-1973 tables: src/make_middle_tables.py; K25 / K64: src/make_kodak_tables.py
           (src/make_k2_tables.py: retired in 2.1.1 with the unreleased 1962-1973 profile)
           Dye-bleach prints (*_PP.npy are ProPhoto profile tables): src/make_print_tables.py from src/dye_bleach_print.py
           (src/kodak_model.py, Kodak's E-55 data, data/kodachrome*_statusA_map.csv from tools/statusa_map.py)
src/       generators: hald_cube.py (xmp / cube writer), lut_spaces.py (Display P3 / ProPhoto LUTs), make_presets.py,
           make_recipes.py, make_guide.py, notice.py
tools/     compare_release.py (wording-only release check)
data/      our traces of Kodak's published Kodachrome curves and the prints' fitted exposure maps (see data/SOURCES.txt)
build.py   rebuilds every file in release/ from tables/ and src/
check.py   rebuilds and compares with release/ (tables value for value), plus license, name, privacy, release-number and shape checks (grays, smoothness, hue order), the film sharpness fit (tools/fit_film_sharpness.py) and the visibility tool's self-test
```

## Building and checking

```
pip install -r ../requirements.txt
python check.py          # builds into build/ and compares with release/ - must end with "ALL CHECKS OK"
```

Any change to a table, preset or recipe shows up in `check.py` as a differing file; update `release/` only on purpose,
and record the change in [CHANGELOG.md](CHANGELOG.md).

## What is not here

The measurement images (archive scans, museum print photos, family slides) are not included: they were used for color
statistics only, and most are not ours to redistribute. Kodak's Q-60 K3 target data and Adobe's DNG SDK tone table were
used during development and are not redistributed either. See [CREDITS.md](CREDITS.md).

## License

Copyright 2026 Mark Rouleau. Build code: MIT ([LICENSE](LICENSE)). Profiles, presets, recipes, LUTs, tables and the
guide: CC BY-NC 4.0 ([LICENSE-CONTENT](LICENSE-CONTENT)) - free to use, share and adapt with credit, not to sell.
Editing your own photos with them, including photos you sell, is fine. Details: [LICENSING.md](LICENSING.md).

Kodak, Kodachrome, Cibachrome and Ilfochrome are trademarks of their respective owners. This independent project is not affiliated with, sponsored
or endorsed by Eastman Kodak Company or Kodak Alaris. Adobe, Lightroom and Camera Raw are trademarks of Adobe; the profiles are independent and not made or endorsed by Adobe.
