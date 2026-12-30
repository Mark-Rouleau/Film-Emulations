# Film Emulations

Camera profiles, presets and LUTs for Adobe Lightroom Classic / Camera Raw (and .cube LUTs for other software) that
emulate classic films. Each film is built from published film data and measurements, not from memory of how the film
"should" look, and each folder carries the code that rebuilds its files and the checks that guard against regressions.

![Two classic cars in Havana, with six film profiles: Kodachrome 1939-1954, Gold 200, EKTACHROME 64, Technicolor, T-MAX 100 and Kodalith; small below them, with Lightroom's Adobe Standard profile](samples/all_films_cars.jpg)

*One photo, seven Lightroom exports with the same exposure and white balance (Daylight). Only the profile changes; no presets are used.
Photo: [Franklin Aguilar Matos](https://discuss.pixls.us/t/cars-and-colors-in-havana-to-play-with/39870), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), cropped and exported with these profiles ([details](samples/README.md)).*

**License:** free to use, not to sell. Profiles, presets, recipes, LUTs and guides are CC BY-NC 4.0
([LICENSE-CONTENT](LICENSE-CONTENT)); the build and test code is MIT ([LICENSE](LICENSE)). One exception: Gold 200
is CC BY-SA 4.0, like the measurements it was fitted to ([gold200/LICENSING.md](gold200/LICENSING.md)). GitHub labels the
repository "MIT" from the code license file; that label covers the code only. Details under
[License](#license).

| Film | Folder | Current release | What you get |
|---|---|---|---|
| Inspired by Kodak T-MAX 100 (B&W) | [`tmax100/`](tmax100/) | 1.3 (December 13, 2026)<br>[Download (zip)](https://github.com/Mark-Rouleau/Film-Emulations/releases/download/tmax100-v1.3/TMax100_for_Lightroom_1.3.zip) | 15 profiles: Normal, Pushed (+2 stops) and Soft, each with no filter or a yellow, red, green or blue one. 7 presets, 12 recipes, 7-page guide |
| Inspired by Kodak Kodachrome (color slide) | [`kodachrome/`](kodachrome/) | 2.7 (December 25, 2026)<br>[Download (zip)](https://github.com/Mark-Rouleau/Film-Emulations/releases/download/kodachrome-v2.7/Kodachrome_for_Lightroom_2.7.zip) | 8 profiles: 5 slides (1938 to 2010, with Kodachrome 25 and 64) and 3 dye-bleach prints (1967-1973, K25, K64). 12 presets, 11 recipes, 14-page guide |
| Inspired by Kodak Gold 200 (color negative) | [`gold200/`](gold200/) | 2.0 (December 28, 2026)<br>[Download (zip)](https://github.com/Mark-Rouleau/Film-Emulations/releases/download/gold200-v2.0/Gold200_for_Lightroom_2.0.zip) | 2 profiles: Gold 200 Print and Gold 200 Scan. 7 presets, 3 recipes, 7-page guide. License: CC BY-SA 4.0 |
| Inspired by Kodak EKTACHROME 64 (color slide, 1977) | [`ektachrome/`](ektachrome/) | 1.2 (December 24, 2026)<br>[Download (zip)](https://github.com/Mark-Rouleau/Film-Emulations/releases/download/ektachrome-v1.2/Ektachrome_for_Lightroom_1.2.zip) | 3 profiles: E64 Slide, E64 Dye-Bleach Print and E64 Magazine Print. 3 presets, 3 recipes, 5-page guide |
| Inspired by Kodak Kodalith Ortho (high-contrast B&W) | [`kodalith/`](kodalith/) | 1.0 (December 25, 2026)<br>[Download (zip)](https://github.com/Mark-Rouleau/Film-Emulations/releases/download/kodalith-v1.0/Kodalith_for_Lightroom_1.0.zip) | 2 profiles: Kodalith D-11 Scan (some gray) and Kodalith D-11 Print (nearly pure black and white). 3 presets, 2 recipes, 3-page guide |
| Technicolor (TC): modeled on the three-strip Technicolor dye-transfer process (No. IV, 1932-1955) | [`tc/`](tc/) | 2.3 (December 19, 2026)<br>[Download (zip)](https://github.com/Mark-Rouleau/Film-Emulations/releases/download/tc-v2.3/TC_for_Lightroom_2.3.zip) | 2 profiles: TC-Print and TC-Theater. 3 presets, 2 recipes, 6-page guide |

Every film also has .cube LUTs in sRGB, Display P3 and ProPhoto. Recipes are one-click looks: a profile plus its presets. Each film's folder has the full list.

Preset names follow one pattern in every film (December 13, 2026): prefix (KC, G200, TMax100, TC, E64, Kodalith), role (Fill Flash,
Grain, Film Sharpness, Edge Burn, Reset), then the negative format (35mm, 120, 4x5) or camera type (No-AA, AA) where a
preset depends on it, e.g. "G200 Grain 120", "TMax100 Film Sharpness No-AA". Preset files are named after their presets.

![Tulips against a blue sky, with Kodachrome 1939-1954, Gold 200, EKTACHROME 64, Technicolor, T-MAX 100 with red filter and Kodalith; small below them, with Adobe Standard](samples/all_films_tulips.jpg)

*The films on blue sky and green leaves. Same method as above; T-MAX 100 is shown with its red filter profile, which darkens the sky.
Photo: [Mattes](https://discuss.pixls.us/t/flowers-in-sunshine/48637), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), cropped and exported with these profiles ([details](samples/README.md)).*

## How the films were made

Every film here follows one rule: decisions come from data, not from memory of how a film "should" look or from
taste. Where the manufacturer published the film's data (spectral sensitivities, characteristic curves, dye spectra,
granularity, sharpness), those curves were digitized and checked against figures the data sheet states separately,
such as the film's ISO speed. The model then sends the light of a photo through the film the way the real process
did: Lightroom's own starting rendering is undone to get back to scene light, the film's layers are exposed and
developed, the result is printed or projected, and the final colors are written into a camera-independent Lightroom
profile. Where no data exist, the gap is left out and said so rather than filled by eye; where a choice had to be
made (a print's warmth, how strong the grain looks), it is labeled as a choice in the README and the guide. Every
folder has a check script that rebuilds each shipped file and tests it (neutral grays, smooth color transitions,
LUTs matching their profiles), so a change cannot slip in unnoticed.

- **T-MAX 100:** black-and-white conversion weights from the film's published spectral sensitivity times each
  filter's transmission; tone from Kodak's D-76 development curves printed on a modeled paper; grain and edge
  sharpness from Kodak's granularity and MTF data. [More](tmax100/README.md#how-it-was-made)
- **Kodachrome:** the film can no longer be processed, so it was measured on slides: the early eras are fitted to
  color statistics from Library of Congress, Indiana University and other slide archives; Kodachrome 25 and 64 come
  from Kodak's own data, with small corrections measured against the archives; print profiles on silver-dye bleach material from its maker's published data. [More](kodachrome/README.md#how-it-was-made)
- **Gold 200:** Kodak's data sheets for the film and for EDGE paper; how the film's layers act on each other was fitted to measurements of real Gold 200
  negatives by Paulo Cunha Martins - Alchemy Color (Athanor 2027, CC BY-SA 4.0), and reds to measured paint chips; grain set from Kodak's Print Grain Index and a blind
  visibility test; sharpness from Kodak's MTF for Gold 200 (published in Germany, 2000) with an estimated print stage.
  [More](gold200/README.md#how-it-was-made)
- **EKTACHROME 64:** Kodak's 1977 data for the first E-6 generation - sensitivities, curves, dyes - through the same
  slide model as Kodachrome 25 / 64; the film's cast kept at the size of Kodak's own advice for bluish slides, dark
  blues fitted to identified E64 slide scans, a magazine-page profile from published offset-printing data, and a print profile on silver-dye bleach material from
  its maker's published curves, sensitivity and dyes.
  [More](ektachrome/README.md)
- **Kodalith Ortho:** a graphic-arts film developed in D-11, from Kodak's published curve; its color response is a sister Kodak film's, because
  Kodak's sheet leaves Kodalith's out; sharpness from MTF measurements of Kodalith made at RIT in 1977.
  [More](kodalith/README.md#how-it-was-made)
- **Technicolor (TC):** a model of the three-strip Technicolor camera and dye-transfer print, built on Technicolor's own 1938-39 dye curves
  and checked against Technicolor's 1953 test of a print against a color chart. [More](tc/README.md#how-it-was-made)

## Installing

The steps are the same for every film:

1. Download the film's zip from the **Download** link in the table above. You don't need to unzip it.
2. Open the import window:
   - **Lightroom Classic:** in the Develop module, **File > Import Develop Profiles and Presets**
   - **Lightroom (desktop):** **File > Import Profiles & Presets**
3. Choose the zip and click Import. If your browser already unzipped it, choose the .xmp files in the
   `Profiles`, `Presets` and `Recipes` folders instead (one folder at a time).
4. Pick a profile in the Profile Browser, or click a recipe in the Presets panel.

**Already have an earlier version?** Read the film's upgrade notes first (links below): some old files have to be deleted, because Lightroom can keep them.

**Phone and tablet:** Adobe says that profiles and presets imported into Lightroom on a computer
[sync to Lightroom mobile](https://helpx.adobe.com/lightroom/desktop/kb/faq-install-presets-profiles.html). The films are built and tested in Lightroom Classic.

The LUTs are for other software; Lightroom does not import them.

All releases, with their notes: [Releases](https://github.com/Mark-Rouleau/Film-Emulations/releases). The same files are in each film's folder:

- **T-MAX 100:** the shipped files are in `tmax100/profiles/`, `tmax100/presets/` and `tmax100/cubes/`; the guide is
  `tmax100/guide/TMax100_for_Lightroom_Guide.pdf`. Upgrade notes: [`tmax100/README.md`](tmax100/README.md).
- **Kodachrome:** everything is in [`kodachrome/release/`](kodachrome/release/); upgrade notes in
  [`kodachrome/release/README.txt`](kodachrome/release/README.txt).
- **Gold 200:** everything is in [`gold200/release/`](gold200/release/); upgrade notes in
  [`gold200/release/README.txt`](gold200/release/README.txt).
- **Technicolor (TC):** everything is in [`tc/release/`](tc/release/); upgrade notes in
  [`tc/release/README.txt`](tc/release/README.txt).
- **EKTACHROME 64:** everything is in [`ektachrome/release/`](ektachrome/release/); upgrade notes in
  [`ektachrome/release/README.txt`](ektachrome/release/README.txt).
- **Kodalith Ortho:** everything is in [`kodalith/release/`](kodalith/release/); upgrade notes in
  [`kodalith/release/README.txt`](kodalith/release/README.txt).

## Repository layout

```
tmax100/      T-MAX 100: build code, Kodak data traces, tests, shipped profiles / presets / cubes, guide
kodachrome/   Kodachrome: build code, profile tables, data traces, check.py, release/ (shipped files)
gold200/      Gold 200: film model fitted to real negatives, print and scan, Kodak data traces, check.py, release/ (shipped files; CC BY-SA 4.0)
tc/           Technicolor (TC): three-strip camera + dye-transfer print model, 1938-39 dye data, check.py, release/ (shipped files)
ektachrome/   EKTACHROME 64: slide model on Kodak's 1977 data traces, check.py, release/ (shipped files)
kodalith/     Kodalith Ortho: film model on Kodak's data traces (uses tmax100's paper and table code), check.py, release/ (shipped files)
samples/      before / after pictures for these pages (photos by Franklin Aguilar Matos and Mattes, CC BY-SA 4.0)
tools/        shared development tools: visibility.py (would a candidate profile look different? used before any test is sent),
              name_sweep.py (no third-party product names; holds only SHA-256 fingerprints; every film's check runs it)
              same_guide.py (is a rebuilt guide the same guide, on any machine? pages, text and pixels)
              make_samples.py (the pictures in samples/, from Lightroom exports)
              readme_downloads.py (the download links in the table above name each film's current release; every film's check runs it)
requirements.txt  the Python packages the build and check scripts need, at the versions they were tested with
LICENSE       MIT - all build and test code
LICENSE-CONTENT  CC BY-NC 4.0 - profiles, presets, recipes, LUTs, tables, guides (gold200/ has its own, CC BY-SA 4.0)
LICENSING.md  which license covers what, and the trademark notice
```

Each film keeps its own version number and CHANGELOG.md. Before a change is committed, the film's own checks must
pass: `tmax100/test_profiles.py`, `test_grain.py`, `test_cubes.py`, `test_repo.py`; `kodachrome/check.py`, `gold200/check.py`, `tc/check.py`, `ektachrome/check.py` and `kodalith/check.py` (each must end "ALL CHECKS OK").
They need Python 3.13 and the packages in [`requirements.txt`](requirements.txt); T-MAX's guide also needs the DejaVu fonts. GitHub runs
all of them on every push ([`.github/workflows/checks.yml`](.github/workflows/checks.yml)).

## License

Copyright 2026 Mark Rouleau. Build and test code: MIT ([LICENSE](LICENSE)). Profiles, presets, recipes, LUTs, tables
and guides: Creative Commons Attribution-NonCommercial 4.0 ([LICENSE-CONTENT](LICENSE-CONTENT)) - free to use, share
and adapt with credit, not to sell. Editing your own photos with them, including photos you sell, is fine.
Gold 200 is the exception from version 2.0: CC BY-SA 4.0, which allows any use with credit under the same license.
The pictures in [samples/](samples/) use photos by Franklin Aguilar Matos and Mattes and are CC BY-SA 4.0. See [LICENSING.md](LICENSING.md).

## Trademarks

The films are named only to say what the profiles emulate. Kodak, T-MAX, Kodachrome, Ektachrome, Kodalith, Gold, Endura, Ektacolor, Edge, VISION3, Cibachrome and Ilfochrome are trademarks of their
respective owners. This independent project is not affiliated with, sponsored or endorsed by Eastman Kodak Company or
Kodak Alaris. Technicolor is a trademark of its owner; the TC profiles are an independent model of the historical
process, not affiliated with, sponsored or endorsed by the owner of the Technicolor brand. Adobe, Lightroom and Camera Raw are trademarks of Adobe; the profiles are independent and not made or endorsed by Adobe.
