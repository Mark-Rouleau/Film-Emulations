# Film Emulations

Camera profiles, presets and LUTs for Adobe Lightroom Classic / Camera Raw (and .cube LUTs for other software) that
emulate classic films. Each film is built from published film data and measurements, not from memory of how the film
"should" look, and each folder carries the code that rebuilds its files and the checks that guard against regressions.

**License:** free to use, not to sell. Profiles, presets, recipes, LUTs and guides are CC BY-NC 4.0
([LICENSE-CONTENT](LICENSE-CONTENT)); the build and test code is MIT ([LICENSE](LICENSE)). GitHub labels the
repository "MIT" from the code license file; that label covers the code only. Details under
[License](#license).

| Film | Folder | Current release | What you get |
|---|---|---|---|
| Inspired by Kodak T-MAX 100 (B&W) | [`tmax100/`](tmax100/) | 1.1 (December 12, 2026) | 15 profiles (Normal, Pushed (+2 stops), Soft; each with no filter or a yellow, red, green or blue filter), grain presets for 35 mm and 120 negatives, acutance, no-AA sharpening, edge burn, fill flash and reset presets, .cube LUTs in sRGB, Display P3 and ProPhoto, 7-page guide |
| Inspired by Kodak Kodachrome (color slide) | [`kodachrome/`](kodachrome/) | 2.3 (December 12, 2026) | 5 era profiles (1939-1954 slide, 1938-1951 sheet film, 1955-1973 slide, Kodachrome 25 and 64 from Kodak's data), 11 presets (one grain, a fill flash, film sharpness), 10 era recipes, .cube LUTs in sRGB, Display P3 and ProPhoto, 13-page guide |
| Inspired by Kodak Gold 200 (color negative, printed on EDGE paper) | [`gold200/`](gold200/) | 0.14.0 (December 5, 2026) | 4 profiles "Gold 200 Lab Print" with warm, bright and warm-bright versions (wide color), 3 grain presets (35 mm, 120, off; tone-dependent), a fill-flash preset, .cube LUTs in sRGB, Display P3 and ProPhoto, 6-page guide |
| TC: modeled on the three-strip Technicolor dye-transfer process (No. IV) | [`tc/`](tc/) | 1.1 (December 11, 2026) | 2 profiles "TC-Dense" and "TC-Standard" (wide color), built on Technicolor's own 1938-39 dye curves, .cube LUTs in sRGB, Display P3 and ProPhoto, 3-page guide |

## Installing

- **T-MAX 100:** the shipped files are in `tmax100/profiles/`, `tmax100/presets/` and `tmax100/cubes/`; the guide is
  `tmax100/guide/TMax100_for_Lightroom_Guide.pdf`. Install steps: [`tmax100/README.md`](tmax100/README.md).
- **Kodachrome:** everything is in [`kodachrome/release/`](kodachrome/release/); install steps in
  [`kodachrome/release/README.txt`](kodachrome/release/README.txt).
- **Gold 200:** everything is in [`gold200/release/`](gold200/release/); install steps in
  [`gold200/release/README.txt`](gold200/release/README.txt).
- **TC:** everything is in [`tc/release/`](tc/release/); install steps in
  [`tc/release/README.txt`](tc/release/README.txt).

## Repository layout

```
tmax100/      T-MAX 100: build code, Kodak data traces, tests, shipped profiles / presets / cubes, guide
kodachrome/   Kodachrome: build code, profile tables, data traces, check.py, release/ (shipped files)
gold200/      Gold 200: film + print model, Kodak data traces, check.py, release/ (shipped files)
tc/           TC: three-strip camera + dye-transfer print model, 1938-39 dye data, check.py, release/ (shipped files)
LICENSE       MIT - all build and test code
LICENSE-CONTENT  CC BY-NC 4.0 - profiles, presets, recipes, LUTs, tables, guides
LICENSING.md  which license covers what, and the trademark notice
```

Each film keeps its own version number and CHANGELOG.md. Before a change is committed, the film's own checks must
pass: `tmax100/test_profiles.py`, `test_grain.py`, `test_cubes.py`; `kodachrome/check.py`, `gold200/check.py` and `tc/check.py` (each must end "ALL CHECKS OK").

## License

Copyright 2026 Mark Rouleau. Build and test code: MIT ([LICENSE](LICENSE)). Profiles, presets, recipes, LUTs, tables
and guides: Creative Commons Attribution-NonCommercial 4.0 ([LICENSE-CONTENT](LICENSE-CONTENT)) - free to use, share
and adapt with credit, not to sell. Editing your own photos with them, including photos you sell, is fine.
See [LICENSING.md](LICENSING.md).

## Trademarks

The films are named only to say what the profiles emulate. Kodak, T-MAX, Kodachrome, Gold, Endura, Ektacolor, Edge and VISION3 are trademarks of their
respective owners. This independent project is not affiliated with, sponsored or endorsed by Eastman Kodak Company or
Kodak Alaris. Technicolor is a trademark of its owner; the TC profiles are an independent model of the historical
process, not affiliated with, sponsored or endorsed by the owner of the Technicolor brand. Adobe, Lightroom and Camera Raw are trademarks of Adobe; the profiles are independent and not made or endorsed by Adobe.
