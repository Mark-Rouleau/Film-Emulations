# Changelog

## Repository only (2026-12-30, no release)
- README.md and release_README.txt (README.txt in the zip): one set of install steps for every film, the File menu's import in Lightroom Classic and in Lightroom. The
  published zip is unchanged; the new README.txt goes out with the next release, and the guide's install text follows then.
- README.md shows a before / after picture (../samples/). No shipped file changed.
- test_repo.py 1.4 (1.3 kept as old/test_repo_1_3.py): the guide and its three figures no longer fail when another machine packs them
  into different bytes. If the bytes differ, the new ../tools/same_guide.py 1.0 must find the same pages, text and drawing, and the
  same pictures within 5 pixels (0.4 mm). Its self-test finds 16 of 16 deliberate changes. The two-builds check is unchanged.
- test_profiles.py (the earlier one kept as old/test_profiles_1_3.py): the encoder check compares the unpacked table, not its compressed bytes, which
  depend on the machine's zlib. The fingerprint check of every shipped table is unchanged.
- The packages the scripts need are listed in the new ../requirements.txt, and GitHub runs every film's checks on each push
  (../.github/workflows/checks.yml). No shipped file changed.

## Repository only (2026-12-16, no release)
- Housekeeping from a cross-film review (Gold 200 and TC already had these). Profiles, presets, recipes and cubes
  unchanged; the guide's text is unchanged.
- Guide rebuilds byte for byte: make_guide.py 1.16.1 (1.16 kept as old/make_guide_1_16.py) uses reportlab's invariant
  mode (fixed creation date and document ID). The committed PDF was rebuilt once that way; its text is identical to
  1.3's (7 pages), only the PDF bytes differ.
- New test_repo.py 1.0: the guide built twice is byte-identical and equals the committed PDF and figures (the committed
  files are restored after the test); a privacy / data scan (no e-mail addresses; binary files only the guide, its
  figures and the grain measurement files under grain/; no previews/ folder). Mutation-tested: the 1.3 PDF, an extra
  image and an e-mail address in a new file each fail it.
- The install zip will also hold README.txt (contents, install, upgrading; from the new release_README.txt, whose first
  line names the release) and CHANGELOG.md, as the other films' zips do. package.py (1.3 kept as old/package_1_3.py)
  copies both and checks that README.txt names VERSION and that CHANGELOG.md's first release entry is VERSION. Ships
  with the next T-MAX release; the published 1.3 zip is unchanged.
- New fit_film_sharpness.py 1.0 (the 1.1 / 1.2 fits lived in a session workspace only; rebuilt from their record) and
  test_repo.py 1.1 check 3: Kodak's F-4016 MTF against Lightroom's measured response reproduces the shipped presets,
  read from presets/ - TMax100 Film Sharpness (Sharpening 40 + Texture +15) within 2 % of the best setting with an AA
  filter at 12 / 14.6 / 24 / 42 MP (x1.091 / 1.084 / 1.064 / 1.051) and better than Lightroom's default; TMax100 Film
  Sharpness No-AA (Sharpening 12, same Texture) within 3 of the best Sharpening without an AA filter (13; x1.041 / 1.035 /
  1.017 / 1.031). Mutation-tested (No-AA at Sharpening 30 fails). package.py puts it in the source zip.
- test_repo.py 1.2 check 4: a name sweep of tmax100/ (text files, XMP text outside encoded tables - the regression
  baselines included - and the guide's text) by the shared ../tools/name_sweep.py 1.0 (SHA-256 fingerprints only).
- test_repo.py 1.3 check 5: the top-level README's film table now has a download link per film (Mark: one-click
  downloads in place of an all-films bundle); the new shared ../tools/readme_downloads.py 1.0 checks that the T-MAX row
  links tmax100-v<VERSION>/TMax100_for_Lightroom_<VERSION>.zip and nothing else, so a release whose row is not updated
  fails the check. Self-test: 24 of 24 mutations fail. No shipped file changed.

## 1.3 - 2026-12-13
- New: 12 one-click recipes, group "TMax 100 Recipes" (recipes/; Mark, 2026-12-13: recipes "as a one-click
  convenience", "let's just do tmax, pushed, and soft, no filters"). Three looks (TMax100 D76 Normal, Pushed, Soft; no
  filter) x negative format (35mm, 120) x camera type (AA / No-AA): "TMax100 35mm AA" ... "TMax100 Soft 120 No-AA".
  Each recipe = the profile (embedded as a Look: the profile's UUID, name, group and table, unchanged) + the grain
  preset for its format (its text kept: grain settings and both masks with the same correction and mask IDs) + the
  film sharpness settings for its camera type. No edge burn or fill flash; no Amount slider.
- recipes.py 1.0 (new; writes and verifies the recipes). test_grain.py 1.3 (1.2 kept in old/): every recipe equals its
  parts. package.py (1.2 kept in old/): recipes/ in the install zip (12 checked), recipes.py in the source zip.
  Guide 1.16 (1.15 kept in old/): a "Recipes" section; quick start steps 2 and 6.
- Profiles, presets and cubes: version stamp only. 1.2 was built but not released; its changes ship in 1.3.

## 1.2 - 2026-12-13
- Preset names normalized across the four films (Mark, 2026-12-13: "yes" to the naming rule "<prefix> <role> [format]
  [camera]"; project note claude/preset-normalization.md). Internal IDs kept, so Lightroom replaces the old presets and
  photos keep them:
  - "TMax100 Acutance" -> "TMax100 Film Sharpness", for cameras WITH an anti-aliasing filter: global Texture +15 (as
    before) plus Lightroom's raw default Sharpening 40 / 1.0 / 25, so it is complete in one click; no Amount slider
    (as G200 Film Sharpness; it would also scale the sharpening).
  - "TMax100 No-AA Sharpening" -> "TMax100 Film Sharpness No-AA", for cameras WITHOUT one: Sharpening 12 / 1.0 / 25
    as before plus Texture +15, so it no longer has to be stacked on the AA preset (Mark: "TMax sharpness for AA and
    non-AA cameras"). The two differ only in Sharpening (40 vs 12).
  - Settings fit 120 too: scored as Kodak's MTF over a 56 mm frame, AA x1.078-1.115 (best Sharpening 40 + Texture +14,
    worst 1.115), no AA x1.029-1.055 (best Sharpening 24 + Texture +7, worst 1.025), at 12 / 14.6 / 24 / 42 MP.
  - Preset files named after the presets: TMax100_Edge_Burn.xmp, TMax100_Fill_Flash.xmp, TMax100_Film_Sharpness.xmp,
    TMax100_Film_Sharpness_No-AA.xmp, TMax100_Grain_35mm.xmp, TMax100_Grain_120.xmp, TMax100_Reset.xmp (were
    tmax100_*.xmp; tmax100_grain_all_*.xmp lost the "all"). The upgrade note (delete tmax*.xmp first) covers both.
  - The fill-flash mask is named "Fill flash" (sentence case, as every other mask); TMax100 Reset's description also
    names it.
- acutance.py, extras.py, grain.py, test_grain.py, guide/make_guide.py updated (earlier versions kept as
  old/acutance_1_0.py, old/extras_1_1.py, old/grain_1_0.py, old/test_grain_1_1.py, old/make_guide_1_14.py).
  test_grain.py checks both film sharpness presets (settings, no mask, no Amount slider, internal IDs from 1.1, differ
  only in Sharpening) and that every file is named after its preset.
- Guide 1.15: quick start step 6 ("Grain and sharpness"), the section "Film sharpness" (was "Acutance"; 120 note),
  upgrade note, sources row "Edge effect", tips.
- Unchanged: profiles, cubes, grain, edge burn, fill flash (mask name and description only) and reset (description
  only) presets apart from the version stamp; compared with tmax100-v1.1 file by file.

## Repository only (2026-12-12, no release)
- README.md: new section "How it was made" - the method in two paragraphs (gray conversion from F-4016's spectral
  sensitivity and filters, tone from the D-76 curves and the paper model, grain, acutance and no-AA sharpening from
  Kodak's granularity and MTF; what is a choice). Top-level README.md: new section "How the films were made" (the shared
  method and one line per film). Nothing in the install zip changed; README.md is also packed into the source zip,
  so the next source zip carries the new section (the 1.1 source zip on GitHub does not).

## 1.1 - 2026-12-12
- New preset TMax100 No-AA Sharpening (Mark: "for cameras without, we could just preset change the default sharpening
  to 5/1/25", then "ship it"): global Sharpening 12 / 1.0 / 25 instead of Lightroom's raw default 40, for cameras without
  an anti-aliasing filter; used with TMax100 Acutance (Texture +15). Method (Kodachrome 2.3's film-sharpness work):
  Kodak's F-4016 MTF (35 mm frame = file width) divided by a modeled sensor (pixel aperture, demosaic, with / without
  an AA filter), compared with Lightroom's measured responses (T-MAX's Texture / Sharpening exports in grain/,
  Kodachrome's sharpening and mask exports). T-MAX 100 resolves more than a sensor (97 % at 54 c/mm, 71 % at 90), so
  unlike Kodachrome it needs no blur. Rms log error with Acutance, no AA, at 12 / 14.6 / 24 / 42 MP: Sharpening 40 (the
  default) x1.14 / 1.15 / 1.17 / 1.22; 12: x1.05 / 1.04 / 1.02 / 1.04 (5: 1.09 / 1.09 / 1.06 / 1.03; 15: 1.03 / 1.03 /
  1.02 / 1.06). With an AA filter the default 40 is within 1 % of the best (24 MP x1.079), so the preset is for no-AA
  cameras only. One preset for both kinds (best: mask -7 + Texture +9) only traded one against the other (worst x1.15
  vs today's 1.22). Global, no mask (Mark's rule for whole-image settings); Masking left alone; no Amount slider. The
  sensor model is an assumption; the Lightroom responses are measured. Research: project note
  claude/tmax-film-sharpness.md (fit scripts not in the repo).
- TMax100 Reset also sets Sharpening back to Lightroom's raw default 40 / 1.0 / 25.
- extras.py (1.0 kept as old/extras_1_0.py): NOAA settings; Sharpness and SharpenDetail written without a sign, as
  Lightroom does. test_grain.py (1.0 kept in old/): the new preset's settings, no mask, no Amount slider; Reset's
  sharpening; group order. package.py now finds 7 presets (count from extras.PRESETS).
- Guide 1.14 (1.13 kept as old/make_guide_1_13.py): Acutance section (no blur for T-MAX; sharpening by camera type),
  quick start step 6, Reset, a Sharpening row in the sources table, tips.
- Unchanged: profiles, cubes, grain, acutance, edge burn and fill flash presets (version stamp only).

## 1.0 - 2026-12-05
- Version 1.0 (Mark, 2026-12-05: "normalize the versions"): the first full release, numbered like Kodachrome
  (two-part, 2.1). This release was built as 0.19.0; nothing else about it differs.
- New preset TMax100 Fill Flash (Mark's preset, reviewed and tested with him; also KC Fill Flash in Kodachrome 2.1 and
  G200 Fill Flash in Gold 200 1.0): a mask of Lightroom's Depth Range (near subjects) intersected with a large
  radial whose handles sit 2 % inside the frame (Mark: "the outer handles should sit within the frame when possible"),
  Exposure +0.77 and Shadows +85, Temperature 0. Light model: a flash u stops under the ambient light adds
  log2(1 + 2^-u) stops where the sun already falls and lifts shaded parts more; Mark chose u = 0.5 from test presets at
  2, 1.5, 1 and 0.5 stops (2 was "overly subtle"); Shadows +85 judged by eye, not measured. Mark's draft (Exposure +1.00
  at mask Amount 133, Temperature +20 - on these Treatment-Color profiles a color filter) changed to the above. Its
  description, the guide and README.md call it a starting point: move or rotate the radial, change the depth mask's
  feathering or widen the radial's feather (Mark); flash power is the Fill Flash mask's Amount slider (Mark). extras.py writes it from Mark's Lightroom-saved file
  (data/lrc_fill_flash_template.xmp.txt - .txt so the source zip holds no importable .xmp; 0.18.0's extras.py kept as
  old/extras_0_18_0.py); test_grain.py checks its values, mask and that only 16 lines differ; package.py expects 7
  presets.
- Grain presets per negative format, as Gold 200 (Mark: "collapse the number of tmax grains to 35 and 120 film", then
  "Tmax100 grain 35mm, not 24mp"): "TMax100 Grain 35mm" (the former "TMax100 Grain 24MP": same settings, masks, UUID and
  mask IDs, file tmax100_grain_all_35mm.xmp) and the new "TMax100 Grain 120" at x0.690 (a 6x6 negative is enlarged 36/56
  as much; Kodak's Print Grain Index scale, 20 units per doubling of magnification - the rule and the ratio of Gold 200's
  35mm / 120 presets; peak Amount 24 vs 35). "TMax100 Grain 12MP" and "42MP" retired. Not yet measured: Lightroom's
  file-size effect at grain Size 25 (at Size 14 it is x1.36 / x0.84 for 12 / 42 MP, at Size 70 x1.10 / x0.95); Mark's
  flat-gray exports will show whether one preset per format is within the ~15 % visible step; descriptions and guide say
  to fine-tune with Amount meanwhile. grain.py: GRAIN_FORMATS (GRAIN_TIERS kept as the record of the Size 14
  measurement); test_grain.py checks the two presets, the 0.690 factor and that 35mm equals 0.18.0's 24 MP preset
  (old/tmax100_grain_all_24mp_0_18_0.xmp) apart from name and description; package.py expects 6 presets.
  0.18.0 copies of test_grain.py and package.py in old/.
- Guide 1.13 (1.12 kept as old/make_guide_1_12.py): section "Edge burn, fill flash and reset"; mask tip. Quick start reordered (Mark): correct the exposure first with the Exposure slider only and leave the other tone sliders
  (Contrast, Highlights, Shadows, Whites, Blacks) at zero, then set white balance, then pick the profile and the optional presets.
  White balance is a new step: on the filter profiles a warm or cool balance acts like an extra color filter.
- Preset review (Mark: "make sure they are normalized and consistent"): preset descriptions end "Version 1.0."
  (as Gold 200's and Kodachrome's; they ended "v0.18.0"); the grain presets' description says the overall strength
  (peak Amount 35) is a choice, while its shape across tones comes from Kodak's data. Grain masks named by role,
  "Grain midtones" and "Grain highlights" (were "Grain L* 60" / "Grain L* 95"), as Gold 200's; still two - the fewest that
  fit (the shadow mask fits to about zero), the rule Gold 200 now follows too. grain.py and acutance.py 0.18.0
  copies kept in old/. Settings and IDs unchanged.
- Compared with 0.18.0: the 15 profiles and the 45 cubes identical apart from the version stamp; acutance, edge burn and
  reset differ only in their descriptions; TMax100 Grain 35mm = the former 24MP apart from name, description and mask
  names; all tests 0 failures; package.py passes.

## 0.18.0 - 2026-12-01
From the review against the Gold 200 methodology (Mark: "do 2 and 4").
- Push+1 profiles retired (5 profiles and their cubes). Kodak gives EI 200 the same D-76 time as EI 100, so Push+1
  was the Normal negative one stop under, printed normally: at most 3.7 levels from Normal (-3.3 at input 50, +2.3
  at 220). Same reasoning as the T-MAX Developer profiles (0.10.0) and Gold 200's underexposure test. Moved to
  build.RETIRED_DEVS; tests check they are not shipped. The grain presets keep d76-ei200 in their fit (tone curve
  only), so their settings are unchanged. Upgrade note: keep tmax100_d76-ei200_*.xmp if you still want them.
  Push+2 (8.25 min, up to 16.5 levels from Normal) stays. 15 profiles in three groups: Normal, Pushed, Soft.
- Push+2 renamed "Pushed" (Mark: "let's change push+2 to just pushed"), now the only push: profiles "TMax100 D76
  Pushed" [+ filter], group "TMax 100 Pushed", cubes TMax100_D76_Pushed*.cube. Same files (tmax100_d76-ei400_*.xmp),
  tables and UUIDs, so photos edited with Push+2 keep their look; the guide says it is two stops (EI 400).
- LUTs in three color spaces (cube.py 1.1; 1.0 kept as old/cube_1_0.py), as Kodachrome and Gold 200: cubes/ sRGB
  (33 points, values unchanged), cubes/Display P3/ (33 points) and cubes/ProPhoto/ (ProPhoto RGB as documents use it:
  ROMM, gamma 1.8; 65 points - at 33 points the Red filter was up to 10 levels off between nodes, at 65 points 5.7).
  Reason: a .cube has no color-space tag, and the sRGB LUT in a ProPhoto document misplaces grays by up to ~4 L*.
  test_cubes.py 1.1 (1.0 in old/): each new LUT matches the model across its whole space, grays follow the tone curve
  in that space's encoding, and it agrees with the sRGB LUT on sRGB colors (Display P3 / ProPhoto p99 at most 1.9 /
  1.1 levels). package.py checks 45 cubes.
- Guide 1.12: three groups; the Push+1 rows removed; LUT section with a boxed "Results depend on the app" warning
  (project decision: LUTs stay built on Lightroom's rendering) and a table of the three spaces; upgrade note.
- Compared with 0.17.2: the 15 remaining profiles, the 6 presets and the 15 sRGB cubes are identical apart from the
  version stamp and the Pushed names (tables, UUIDs, settings and cube values unchanged); all tests 0 failures.

## Repository only (2026-11-28, no release)
- Top-level README: a license line near the top (profiles, presets, LUTs and guides CC BY-NC 4.0; code MIT; GitHub's
  "MIT" label covers the code only). The top-level LICENSE was briefly renamed LICENSE-CODE (ddc3e99) and renamed
  back: GitHub still read it as the repository's license. Shipped files unchanged.

## Repository only (2026-11-26, no release)
- data/film_tmax400.csv removed: a placeholder that was never digitized from Kodak data or built (build.py comment
  and README updated). Top-level README and LICENSING.md name Adobe's trademarks. Shipped files unchanged.

## 0.17.2 - 2026-11-26
- Text only. Wording updates in the guide's provenance note (guide 1.11), LICENSING.md, the README, build.py's and
  package.py's comments, the header comment of data/adobe_standard_grayscale_measured.csv (values unchanged) and two
  older entries below.
- Profiles, presets, cubes: version stamp only. Tables, UUIDs, cube values and settings identical to 0.17.1;
  all tests pass. Nothing to reinstall.

## 0.17.1 - 2026-11-25
- First version in the GitHub repository Mark-Rouleau/Film-Emulations (folder tmax100/; one repo, folder per film).
- Fix: the six presets shipped in 0.17.0 still carried "v0.16.0" in their descriptions (presets were not
  regenerated for 0.17.0). Rebuilt from source they now read "v0.17.1". Settings identical.
- Profiles, cubes and guide: version stamp only (profile descriptions, cube headers, guide text). Tables, UUIDs,
  cube values and all other text identical to 0.17.0 (compared file by file); all tests pass; package.py passes.
- Guide 1.10 (version number only).
- Not in the repository: grain/target_mp24.tif and target_mp42.tif (large; regenerate with
  grain/make_mp_targets.py; only needed to re-measure grain) and dist/ (built by package.py).
- Nothing to reinstall: the look is identical to 0.17.0.

## 0.17.0 - 2026-11-13
- Licensing (Mark): build code MIT (LICENSE); profiles, presets, .cube LUTs and the guide CC BY-NC 4.0
  (LICENSE-CONTENT, full text from SPDX). LICENSING.md explains the split; all three files ship in both zips.
- "Inspired by" wording (Mark, for this and the Kodachrome project): profile descriptions start with
  "Inspired by Kodak T-MAX 100 film"; profiles carry a copyright line; cubes and guide carry the trademark
  notice, now naming both Eastman Kodak and Kodak Alaris (T-MAX was renamed Ektapan in March 2026 amid
  their split, so "trademarks of their respective owners").
- Source zip no longer includes previews/: it held third-party comparison renders and a third-party test chart. package.py
  now fails if previews/ or the license files are wrong.
- Guide 1.9: subtitle and license note. Profile names, groups, UUIDs and tables unchanged (regression
  tests); presets unchanged. Umbrella brand name and GitHub layout (one repo, folder per film) still to do.

## 0.16.0 - 2026-11-11
- New: TMax100 D76 Soft profiles (5, with filters): the Normal negative (D-76 6.5 min, EI 100)
  printed on grade-1 paper (same paper model, ISO range 1.30 vs grade 2's 1.10). Opens shadows and
  lower midtones (e.g. 57 -> 46 vs Normal's 39), calms highlights (185 -> 192 vs 199), same middle gray.
- Considered and rejected (Mark asked for EI 64 and Pull-1/EI 50 previews): on T-MAX's straight-line
  curve they differ from Normal by only 1-3 levels, because the printer re-anchors middle gray and black.
- Profiles now in one group per set (Mark): "TMax 100 Normal", "TMax 100 Push+1", "TMax 100 Push+2",
  "TMax 100 Soft" (Lightroom's alphabetical group order matches). Names and UUIDs of the 15 existing
  profiles unchanged; tables bit-identical to 0.3.0/0.4.0.
- tone.Tone(curve, ei, paper_iso_range): default (None) is exactly the previous grade-2 computation.
  build.tone_for() picks the paper per set; used by build, cubes, grain and the guide.
- Grain presets unchanged: Soft is covered without refitting (GRAIN_ALSO_COVERS). Soft's grain target
  differs from the shared preset by at most 1.35 levels (24 MP-equivalent view), above the 1.25 limit for
  fitted members but under the 1.47 Mark measured as invisible; covered-only variants are tested against
  1.47. Refitting with Soft included was evaluated and rejected: it would move the presets by 0.34 levels
  and push Push+2 to 1.41 (from 1.10). 20 profiles, 20 cubes, 6 presets.
- Tests: Soft opens shadows, calms highlights, keeps middle gray; the four groups. Guide 1.8.
- Guide: headings kept with their section (no headings stranded at the foot of a page); date corrected.

## 0.15.0 - 2026-11-11
- New presets in the "TMax 100" group (extras.py):
  * TMax100 Edge Burn: Post-Crop Vignette -15, midpoint 30, feather 80, roundness 0, Color Priority.
    Darkroom edge burning; taste, not film data (labeled so); Amount slider.
  * TMax100 Reset: Texture 0, Grain 0 (Size 25, Roughness 50), Post-Crop Vignette defaults; no Amount
    slider. Cannot delete masks: in Mark's Kodachrome project a same-ID mask was added as a second
    mask, not matched, so grain masks must be deleted by hand (guide and description say so).
- Group order: Acutance, Edge Burn, Grain 12MP/24MP/42MP, Reset.
- Tests: edge burn sets only Post-Crop Vignette; no masks on edge burn/reset; reset covers every
  setting the other presets set; group order. package.py expects 6 presets.
- Guide 1.7: "Edge burn and reset" section; limits note on masks when switching grain presets.
- Profiles, grain/acutance presets and cubes unchanged.

## 0.14.0 - 2026-11-11
- Grain and acutance presets now share one preset group, "TMax 100" (Mark). Order in the group:
  TMax100 Acutance, TMax100 Grain 12MP / 24MP / 42MP. Preset names, settings and UUIDs unchanged.
- Tests: all presets in one group; group order. Guide 1.6. Profiles and cubes unchanged.
- Build note: a first attempt aborted midway and re-packaged under 0.13.1 with the new group names;
  those local zips were replaced by this release and never delivered. The delivered 0.13.1 zip is
  unaffected.

## 0.13.1 - 2026-11-10
- Packaging: the .cube LUTs moved into the main zip (cubes/ folder). Mark confirmed Lightroom's
  importer ignores .cube files; the separate TMax100_LUTs zip is gone. package.py checks the main
  zip holds 15 profiles, 4 presets, 15 cubes, cubes/README.txt and the guide, nothing else.
- Guide 1.5: LUT section and quick start point to the cubes folder in the release zip.
- Profiles, presets and cubes unchanged (version string only).

## 0.13.0 - 2026-11-10
- New: .cube LUTs, one per profile (15), in TMax100_LUTs_v0.13.0.zip (separate from the Lightroom
  zip so its importer never sees them). cube.py: same full-precision fits and tone model as
  build.py; input/output sRGB-encoded (sRGB D65 -> linear ProPhoto D50, Bradford, inside the LUT);
  33 points, red fastest.
- test_cubes.py: one cube per profile, header/size, pure-gray 0..1 output, agreement with the
  shipped profile on 4,000 sRGB colors (max 0.3 levels of 255), grays follow the tone curve. 91 checks.
- Profiles and presets unchanged (version string in descriptions only). Guide 1.4: LUT section.

## 0.12.0 - 2026-11-09
- New: "TMax100 Acutance" preset (group "TMax 100 Acutance"): global Texture +15, no mask (Mark),
  no other settings. Reproduces T-MAX 100's development edge effect (Kodak MTF up to +13% for
  medium-fine detail) within ~4-5% at any resolution.
- Measured: whole-frame masked local Sharpness -50 = no change (cancels sharpening only); -75 =
  gentle Gaussian softening (sigma ~0.22 px; -15% at 0.45 cycles/px); -100 = heavy blur (sigma
  ~3.2 px). Texture + a -73..-80 blur mask would fit Kodak's whole curve within 3-4%, but on raw
  files the mask also cancels capture sharpening, so it was not used (Mark chose option A).
- Texture-only fits per tier: +13.5 (12 MP), +15.2 (24 MP), +16.1 (42 MP): spread ~1% of detail
  contrast, so one preset (+15) instead of tiers.
- ONE install zip (Mark): TMax100_for_Lightroom_v0.12.0.zip = profiles/ (15) + presets/ (3 grain
  tiers + acutance) + the guide PDF. Install: File > Import Develop Profiles and Presets.
  Source zip unchanged in role (no .xmp).
- Grain presets and profiles unchanged. Tests: acutance preset sets only Texture, has no mask;
  grain presets don't touch Texture. package.py verifies the combined zip contents.
- Guide 1.3: one-step install, acutance section, build table row, limits.

## 0.11.0 - 2026-11-09
- Grain presets by file size (3 tiers; names sort in order): "TMax100 Grain 12MP" (files up to
  ~16 MP), "TMax100 Grain 24MP" (~16-33 MP), "TMax100 Grain 42MP" (~33 MP and up).
- Measured (Mark's exports of target_mp12/mp42, Grain 50/25/50, vs the 24 MP grain export):
  Lightroom grain scales with image size only partly. At equal viewing size, grain is x1.36 at
  12 MP and x0.84 at 42 MP relative to 24 MP (same ratios at 1500 and 3000 px viewing width).
  Tier amounts are scaled x0.73 / x1.00 / x1.19 so grain looks the same relative to the frame,
  as film grain does. Size stays 25 (Lightroom already scales grain size with the image).
- Texture is pixel-fixed (identical response per cycle/px at 12, 24, 42 MP), so acutance will need
  its own per-resolution presets; per Mark, acutance stays separate from the grain presets.
- "TMax100 Grain 24MP" keeps the UUID of "TMax100 Grain" (0.9/0.10) and replaces it; its masks and
  amounts are unchanged from 0.10.0.
- Tests: tier order, frame-relative equality within 5% (measured), tolerances expressed at the
  24 MP-equivalent viewing scale. Profiles unchanged.
- Guide 1.2: grain tiers.
- Measured: a whole-frame mask with local Sharpness -50 changes nothing measurable (<= -0.8% at
  0.40-0.45 cycles/px): -1..-50 only cancels sharpening. Blur range (-75, -100) to be measured.

## 0.10.0 - 2026-11-09
- RETIRED: the T-MAX Developer profiles (TMDev Normal, TMDev Push+2; 10 profiles). Mark: in use they
  are indistinguishable from the D-76 profiles. Now 15 profiles, one group ("TMax 100 D-76").
  Definitions kept as build.RETIRED_DEVS; tests check they are not shipped. Delete
  tmax100_tmd-*.xmp from the Settings folder (a clean install removes them).
- D-76 profiles unchanged: tables + UUIDs bit-identical to 0.3.0 / 0.4.0 (20 regression checks).
- Grain preset refit to the three remaining developments: max change 0.32 levels (invisible); same
  name and UUID, so it replaces 0.9.0's.
- Guide 1.1: T-MAX Developer rows, figure curves and text removed.
- User guide 1.0 (guide/make_guide.py -> TMax100_for_Lightroom_Guide.pdf, 5 pages, reportlab): quick
  start, how the pieces fit, choosing a development and a filter, grain, about T-MAX 100, how the
  profiles were built, known limits, sources, trademark note. Figures drawn from project data only
  (tone curves, spectral sensitivity + filters, grain vs tone). Included in the source zip.
- Kodak MTF digitized (data/tmax100_mtf.csv): +4% at 2.5 c/mm, +13% at 10-25, 100% at ~50,
  71% at 90, 39% at 150 c/mm (D-76; adjacency/edge effect, no low-frequency loss = no glow).
- Lightroom response measured (LR exports of grain/acutance_target.tif, 24 MP): baseline identical;
  Texture +50 = broad boost (+4% at 0.005, +29% at 0.02, +35-49% from 0.06 to 0.45 cycles/px);
  Sharpening 50/1.0/25 = fine-detail boost only (+8% at 0.06, +92% at 0.30). Sharpening is the
  wrong shape for film; Texture fits at 12 MP (+13.5, max miss 4%) but not at 42 MP, where the film
  softens the finest detail (-35% at 0.45 c/px). Next: measure masked negative Sharpness, and
  whether LR grain Size and Texture scale with image resolution (12/42 MP targets).

## 0.9.0 - 2026-11-08
- Validation of 0.8.0 (Mark's exports, test target, no profile): both grain presets matched
  predictions (mean error 0.28 levels, max 0.62; no constant offset). Measured difference between
  them: max 1.47 levels (highlights), which Mark could not see.
- So: ONE grain preset, "TMax100 Grain", for all profiles; fit to the mean of all five developments.
  Each development is within 1.07 levels of it (below the measured-invisible 1.47).
- Simplified to 2 luminance masks (midtone peak L* 6-94, highlight roll-off L* 61-99.5) + global 1.
  Fit error vs mask count: 3 masks 0.47, 9 masks 0.18 levels; the shadow mask fit to ~0 and was
  dropped. Final fit: max 0.46 levels from target.
- Tests: <= 3 masks; members within 1.25 levels; any future second preset must differ by > 1.5.
- "TMax100 Grain" keeps 0.8.0's name and UUID, so it replaces that preset; delete the 0.8.0
  "TMax100 Grain Push+2" preset, which is retired.
- Profiles unchanged.

## 0.8.0 - 2026-11-08
- Grain presets consolidated from 5 to 2 (Mark: don't offer indistinguishable choices):
    "TMax100 Grain"        for D76 Normal, D76 Push+1, TMDev Normal (members within 0.56 levels)
    "TMax100 Grain Push+2" for D76 Push+2, TMDev Push+2 (members within 0.26 levels)
  The two differ by up to ~1.5 levels (mostly highlights). Each is fit to its members' mean.
- FIX: 0.7.1 validation (D76 Normal on the test target) matched the predicted shape but added a
  constant ~1.9 levels everywhere. Cause: the end mask (L* 0.97-1.0, plateau 0.009) was applied to
  the whole image. End masks now stop at L* 0.005 / 0.995 and all plateaus are >= 0.02.
- Tests: LumRange inside 0.005..0.995 with plateau >= 0.02; every development has exactly one
  grain preset; members within 0.75 levels of their preset; the two presets differ by > 1 level.
- New preset UUIDs (new names): delete the 0.7.x grain presets before importing.
- Profiles unchanged.

## 0.7.1 - 2026-11-08
- FIX: grain presets. 0.7.0 presets did not work (all ~Amount 100 flat; indistinguishable).
  Cause, found with a diagnostic preset: Lightroom applies a luminance mask whose two middle
  LumRange values are equal (a "triangle", no plateau) to the WHOLE image. All ten 0.7.0 masks were
  triangles, so all applied everywhere and stacked (+106..+153) into Lightroom's saturation.
- Masks are now trapezoids with a 0.02 plateau that cross-fade with their neighbors (sum = 1).
- Measured and applied: masks add linearly (two +0.2 == one +0.4); local grain = 1.25 x global per
  unit in the linear range (was 1.17 from one saturated point); grain saturates near a combined ~100.
- New tests: every LumRange strictly increasing; combined amount <= 55 everywhere. 83 grain checks.
- Profiles unchanged.

## 0.7.0 - 2026-11-08
- New: 5 grain presets ("TMax 100 Grain" group), one per development, e.g. "TMax100 Grain D76 Normal".
  Use with the matching profile. Separate zip for Presets > Import Presets.
- Grain strength follows print graininess: Kodak RMS granularity 8 (D-76, net D 1.0), sigma ~ sqrt(D),
  times the print's tone slope from the tone model. Peaks in light midtones, fades in shadows/white.
- Overall strength: D-76 Normal peak = Amount 35 (Mark's choice, "moderate"; a strict per-pixel
  scaling gives ~130, beyond Lightroom's range). Size 25, Roughness 50 (Lightroom defaults).
- Pushes: data-only (Mark's choice); no extra development-clumping factor. Result: pushes peak
  slightly lower but carry relatively more grain in shadows.
- Lightroom behavior measured from Mark's exports (LR Classic 15.6): grain std constant across
  levels and linear in Amount (0.169 levels/unit); range masks read pre-profile L*; local grain
  counts ~1.17x global (one data point). Masks: 10 overlapping luminance ranges, least-squares fit,
  predicted within 1.6 Amount units of target. Assumes masks add and feathers are linear: to verify.
- Global grain kept >= 1 (Size/Roughness are global settings).
- Profiles unchanged (tables + UUIDs identical to 0.6.0). Tests: 371 profile + 78 grain checks.
- Sample preset from Lightroom stored as .xmp.sample so the source zip stays non-importable.

## 0.6.0 - 2026-11-08
- Names simplified: numbers removed. Format: TMax100 <D76|TMDev> <Normal|Push+1|Push+2> [Filter],
  e.g. "TMax100 D76 Push+1 Red". Sort order: development, then unfiltered first, then filters A-Z
  (Blue, Green, Red, Yellow).
- UUIDs, groups and tables unchanged; regression suite checks table + UUID against 0.3.0 and 0.4.0.

## 0.5.1 - 2026-11-08
- Packaging fix: Lightroom's Import Profiles imports every .xmp in a zip, so 0.5.0's zip also
  installed the regression baselines (old names, old "Film B&W" group, duplicate UUIDs).
  Now two zips: *_LIGHTROOM.zip holds only the 25 profiles; *_source.zip holds everything else
  and contains no .xmp files. Baselines renamed to *.xmp.baseline.
- Install zip is made with the standard zip tool, profiles inside a profiles/ folder (same layout
  as 0.5.0). A first 0.5.1 build made with Python's zipfile and top-level files was rejected by
  Lightroom ("there are no items to be imported").
- package.py builds both zips and fails if the install zip holds anything but the expected
  profiles or the source zip holds any .xmp.
- Profiles: tables and UUIDs unchanged (description text carries the new version number).
  371 checks, 0 failures.

## 0.5.0 - 2026-11-08
- Renamed profiles so Lightroom's alphabetical order is the logical order:
    TMax100 <developer> <Normal | Push+1 | Push+2> [1 Yellow | 2 Red | 3 Green | 4 Blue]
  e.g. "TMax100 D76 Push+2 2 Red". EI 200 is Push+1 and EI 400 is Push+2. No pull variants:
  Kodak publishes no pull times for T-MAX 100.
- UUIDs are now derived from each profile's original name, so all 25 profiles keep the UUID they
  had in 0.3.0/0.4.0; Lightroom should treat the renamed profiles as the same ones.
- Rendering unchanged: tables bit-identical to 0.4.0 (and the D-76 Normal set to 0.3.0).
- Tests: alphabetical-order check per group; regression now checks table + UUID against both
  0.3.0 and 0.4.0. 371 checks, 0 failures.

## 0.4.0 - 2026-11-08
- Added development variants (each with all 5 filters; 25 profiles total), using Kodak F-4016
  small-tank times at 20 C and characteristic curves digitized from the PDF:
    D-76 6.5 min at EI 100 (unchanged from 0.3.0) and EI 200 (Kodak gives the same time)
    D-76 8.25 min push, EI 400 (interpolated 7.5/10 min curves)
    T-MAX Developer 1:4 7.5 min, EI 100 (interpolated 7/10 min curves)
    T-MAX Developer 12.25 min push, EI 400 (12 min curve + 0.25 min trend; the 12 min curve is
      clipped at D=3.0 by the graph frame and was extended at its last slope)
- Exposure now follows the EI: each doubling gives 0.301 log less exposure, referenced to the
  D-76 EI 100 placement, so shadow loss on pushes comes from Kodak's curves.
- Implied shadow speed vs EI used: D-76 EI100 -0.14 stop, EI200 -1.14, EI400 push -1.80;
  T-MAX Dev EI100 +0.52, EI400 push -0.46.
- Groups: "TMax 100 D-76" and "TMax 100 T-MAX Dev" (were "Film B&W"). File names now include the
  development (tmax100_d76-ei100_red.xmp). Profile names and tables of the 0.3.0 set are unchanged;
  verified bit-identical by the regression suite.
- Tone model refactored into tone.Tone(curve, ei); default reproduces 0.3.0 exactly.
- Tests: per-profile tone check against its own curve, variant behavior checks (pushes add
  contrast, T-MAX Dev holds shadows), unique names, v0.3.0 regression. 294 checks, 0 failures.
- Paper toning dropped from the roadmap (Lightroom's own toning presets cover it).

## 0.3.0 - 2026-11-08
- Added film tone (all 5 profiles). Chain: Adobe Standard display value -> scene exposure (inverse of
  Adobe Standard's curve, measured on the Kodak Gray Scale in a published studio test-chart raw, Olympus) ->
  T-MAX 100 negative density (F-4016 D-76 small-tank curves, digitized from vector paths,
  interpolated to Kodak's 6.5 min / 20 C starting time) -> print on a generic grade-2 paper model.
- Exposure placement: 18% gray at 1.1 log above the ISO speed point (digitized curve gives ISO 91).
- Printing choices (own model, documented in tone.py): normal grade 2 (ISO range 1.10); film
  base+fog prints as maximum black (min-time-for-max-black); Lightroom white prints as white;
  print exposure keeps 18% gray at display middle gray.
- Result: midtones unchanged, highlights open up (160->170, 185->199), deep shadows go to black
  about 4 stops under middle gray (Zone I), as T-MAX at box speed does.
- Behavior change vs 0.2.0: 0.2.0 kept Adobe Standard tone exactly.
- Tests: neutral ramp now checked against the tone curve, plus middle gray / white / black anchors
  and monotonicity (tolerance 1/2 level; red shows a 0.001-level dip at black from interpolation).
  58 checks, 0 failures.

## 0.2.0 - 2026-11-08
- Film data: T-MAX 100 spectral sensitivity digitized from Kodak F-4016 (2018), "0.3 greater than
  D-min" curve, extracted from the PDF's vector path (no hand tracing). Replaces placeholder.
- TMax 400 removed from the build until its data sheet (F-4043) is digitized; placeholder kept unused.
- Filters recalibrated to Kodak's published daylight filter factors for T-MAX 100:
  red 3.00 stops (Kodak 3), green 2.59 (Kodak 2 2/3), blue 3.00 (Kodak 3), yellow 0.92 (Kodak 2/3;
  kept at a realistic 465 nm cut-on instead of forcing the rounded factor - documented deviation).
  The red model independently lands at a 598 nm cut-on, consistent with a No. 25 filter.
- Group renamed "Film B&W". New regression checks on filter factors. 43 checks, 0 failures.
- Behavior change vs 0.1.0: unfiltered mix is bluer (R .32 / G .12 / B .56) because the real curve
  is ~0.4-0.5 log more sensitive at 400-450 nm than at 500-600 nm.

## 0.1.0 - 2026-11-08
- First build: TMax 100 and TMax 400, each with No filter / Yellow / Red / Green / Blue (10 profiles).
- Spectral method: least-squares fit of film x filter x 5003 K illuminant response to linear ProPhoto RGB
  over 4,000 synthetic reflectance spectra; weights normalized so neutrals are unchanged.
- Encoded as 33-point 3D RGBTable, ProPhoto primaries, sRGB-curve encoding, Amount 0-200%.
- Film sensitivity curves are PROVISIONAL placeholders (not yet digitized from Kodak F-4016).
- Tone: none added; profiles change only how colors map to gray (base tone = Adobe Standard).
- Regression suite (test_profiles.py): 82 checks; 0 failures. Known limit: up to 0.07 lifted black
  where a strong filter drives a saturated color to zero (interpolation across the clip).
