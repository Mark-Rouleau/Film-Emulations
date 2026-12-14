Gold 200 for Lightroom - version 1.3 (December 13, 2026). Inspired by Kodak Gold 200 film.

CONTENTS
 Profiles\      (group "Gold 200", 4)
                Gold 200 Lab Print        Gold 200 negative printed on Kodak EDGE paper (the everyday paper of
                                          most photo labs), from Kodak's data sheets; wide color (ProPhoto table)
                Gold 200 Lab Print, warm  the same print with a lab's warming (2.5 CC less yellow filtration):
                                          optional, a lab choice, not Kodak data
                Gold 200 Lab Print, bright         the print made 2/3 stop lighter, as a lab does when
                Gold 200 Lab Print, warm, bright   asked for a lighter print: brighter midtones, highlights
                                                   easing into the paper's white instead of clipping
                (Named "Gold 200 + EDGE" before 0.13.0; photos using it keep the profile.)
 Recipes\       (group "Gold 200 Recipes", 3) NEW in 1.3: one click for profile + grain + sharpness
                G200 35mm                 Lab Print + G200 Grain 35mm + G200 Film Sharpness (any camera)
                G200 120 No-AA            Lab Print + G200 Grain 120 + G200 Film Sharpness (camera without
                                          an anti-aliasing filter)
                G200 120 AA               Lab Print + G200 Grain 120 + G200 Film Sharpness 120 AA (camera
                                          with one)
                For the warm or bright print, switch the profile after applying. No edge burn or fill
                flash; no Amount slider.
 Presets\       (group "Gold 200", 7) optional, for any of the profiles
                G200 Film Sharpness       (1.1) Gold 200's crispness - Texture +30, Sharpening
                                          0 / 1.0 / 25 (Lightroom's raw default is 40). From Kodak's
                                          MTF for Gold 200 (published in Germany, 2000): the film's edge
                                          effect lifts medium-fine detail; a print softens the finest
                                          detail (estimated; no print data). Replaces your Texture and
                                          Sharpening; G200 Reset undoes it. For 35 mm with any
                                          camera, and 120 with a camera without an AA filter.
                G200 Film Sharpness 120 AA  NEW in 1.2: for 120 negatives on a camera WITH an
                                          anti-aliasing filter - Texture +28, Sharpening 30 / 1.0 / 25
                                          (fitted the same way; no sharpening fell short there).
                G200 Edge Burn            NEW in 1.2: a printer's burned edges (Post-Crop Vignette, the
                                          same setting as T-MAX 100's). A printing technique, not film
                                          data; use the Amount slider.
                G200 Fill Flash           (1.0) an on-camera fill flash on near subjects (a mask:
                                          Depth Range intersected with a radial; Exposure +0.77, Shadows +85,
                                          no color change). A photo technique, not film data; strength chosen
                                          in test photos. Needs a recent Lightroom with Depth Range masking.
                                          Flash power: the Fill flash mask's Amount slider.
                                          A starting point: move or rotate the radial, change the depth
                                          mask's feathering or widen the radial's feather to suit each photo.
                                          To remove it, delete its "Fill flash" mask in the Masking panel.
                Grain, for any file size:
                G200 Grain 35mm           35 mm negative
                G200 Grain 120            120 negative (finer)
                G200 Reset                NEW name in 1.2 (was G200 Grain Off, same internal ID): grain,
                                          Texture, Sharpening (40 / 1.0 / 25) and vignette back to
                                          default; masks are deleted by hand
                (Before 0.13.0 there was one preset per file size, 12 / 24 / 42 MP; they differed by
                under 10 %, less than a visible step. The new presets are the former 24 MP ones.)
                Strength from Kodak's Print Grain Index for Gold 200 at a full-screen view, set from a
                measured visibility threshold (blind test); grain size is a choice. Smaller views show
                less grain.
                Grain follows tone like the film's prints (strongest in midtones) through two masks
                ("Grain midtones / highlights"); to change grain presets, delete those masks in
                the Masking panel first.
 Gold200_for_Lightroom_Guide.pdf   the guide: which profile to use, grain, LUTs, installing, how it was made
 LUTs (cube)\   one per profile: sRGB / Rec.709 (33 points); Display P3\ (33 points);
                ProPhoto\ (ProPhoto RGB, gamma 1.8, 65 points; fixed in 0.13.1 - reinstall these if you use them).
                A .cube has no color-space tag: use the one that matches your document. Built on Lightroom's
                rendering; other apps can give different results.
 CHANGELOG.md, LICENSE, LICENSE-CONTENT, LICENSING.md (code MIT; profile, presets and LUTs CC BY-NC 4.0)

INSTALL (Lightroom Classic / Camera Raw)
 Copy the Profiles\ and Presets\ files into Camera Raw's Settings folder and restart Lightroom:
   Windows: %APPDATA%\Adobe\CameraRaw\Settings
   macOS:   ~/Library/Application Support/Adobe/CameraRaw/Settings
 UPGRADING: quit Lightroom and delete the earlier Gold 200 files from that folder first (Gold200_*.xmp and
 G200_*.xmp, also inside subfolders such as "Gold 200"); Lightroom can keep the old versions when you import.
 1.3 adds the Recipes folder (import it with the rest). 1.2 was built but not released; its changes are in 1.3.
 From 1.2: G200 Grain Off is now G200 Reset (same internal ID; delete G200_Grain_Off.xmp), and the fill-flash
 mask is named "Fill flash".
 From 0.13.0 there is no Endura print and no Endura grain presets; photos that used "Gold 200 + Endura" need
 another profile chosen.
 A grain preset should add exactly two masks: "Grain midtones", "Grain highlights" (0.13.x presets added three;
 delete those from photos before applying a new grain preset).
 Order of work: correct the exposure first with Lightroom's Exposure slider only (leave Contrast, Highlights,
 Shadows, Whites and Blacks at zero - the profile supplies the tone); then set white balance so grays are neutral;
 then pick "Gold 200 Lab Print" (or its warm or bright versions) in the Profile Browser (group "Gold 200"). The profile
 sets the look, no other settings are needed. Add a grain preset for your negative size if you want grain,
 and G200 Film Sharpness (120 on a camera with an AA filter: G200 Film Sharpness 120 AA) for the film's crispness.

Kodak, Gold, Endura, Ektacolor, Edge and VISION3 are trademarks of their respective owners. This independent project is not affiliated with,
sponsored or endorsed by Eastman Kodak Company or Kodak Alaris. Adobe, Lightroom and Camera Raw are trademarks of
Adobe; the profiles are independent and not made or endorsed by Adobe.
Copyright 2026 Mark Rouleau. Profile, presets and LUTs: CC BY-NC 4.0. Build code: MIT. See LICENSING.md.
