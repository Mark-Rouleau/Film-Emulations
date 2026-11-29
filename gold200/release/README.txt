Gold 200 for Lightroom - version 0.12.0 (November 28, 2026, test build). Inspired by Kodak Gold 200 film.

CONTENTS
 Profiles\      (group "Gold 200", 2)
                Gold 200 + Endura   Gold 200 negative printed on Endura Premier paper, from Kodak's data sheets;
                                    wide color (ProPhoto table)
                Gold 200 + EDGE     the same negative printed on EDGE paper (the paper of many photo labs):
                                    softer, lighter shadows, slightly less saturated
 Presets\       (group "Gold 200", 13) optional grain
                G200 Grain 35mm 12MP / 24MP / 42MP        35 mm negative, by file size  } for Gold 200
                G200 Grain 120 12MP / 24MP / 42MP         120 negative (finer)          } + Endura
                G200 EDGE Grain 35mm 12MP / 24MP / 42MP   35 mm negative, by file size  } for Gold 200
                G200 EDGE Grain 120 12MP / 24MP / 42MP    120 negative (finer)          } + EDGE
                G200 Grain Off                            grain back to default
                Strength from Kodak's Print Grain Index for Gold 200 at a full-screen view, set from a
                measured visibility threshold (blind test; 0.8.0 presets are about half as strong as
                before); grain size is a choice. Smaller views show less grain.
                Grain follows tone like the film's prints (strongest in midtones) through three masks
                ("Grain shadows / midtones / highlights"); to change grain presets, delete those masks in
                the Masking panel first.
 LUTs (cube)\   Gold200_Endura.cube and Gold200_EDGE.cube (sRGB / Rec.709, 33 points); Display P3\ (33 points);
                ProPhoto\ (65 points).
                A .cube has no color-space tag: use the one that matches your document. Built on Lightroom's
                rendering; other apps can give different results.
 CHANGELOG.md, LICENSE, LICENSE-CONTENT, LICENSING.md (code MIT; profile, presets and LUTs CC BY-NC 4.0)

INSTALL (Lightroom Classic / Camera Raw)
 Copy the Profiles\ and Presets\ files into Camera Raw's Settings folder and restart Lightroom:
   Windows: %APPDATA%\Adobe\CameraRaw\Settings
   macOS:   ~/Library/Application Support/Adobe/CameraRaw/Settings
 UPGRADING: quit Lightroom and delete the earlier Gold 200 files from that folder first (Gold200_*.xmp and
 G200_*.xmp, also inside subfolders such as "Gold 200"); Lightroom can keep the old versions when you import.
 A grain preset should add exactly three masks: "Grain shadows", "Grain midtones", "Grain highlights".
 Pick "Gold 200 + Endura" or "Gold 200 + EDGE" in the Profile Browser (group "Gold 200"). Set white balance so
 grays are neutral; the profile sets the look, no other settings are needed. Add a grain preset for your profile,
 negative size and file size if you want grain (the EDGE presets for Gold 200 + EDGE).

Kodak, Gold, Endura, Ektacolor, Edge and VISION3 are trademarks of their respective owners. This independent project is not affiliated with,
sponsored or endorsed by Eastman Kodak Company or Kodak Alaris. Adobe, Lightroom and Camera Raw are trademarks of
Adobe; the profiles are independent and not made or endorsed by Adobe.
Copyright 2026 Mark Rouleau. Profile, presets and LUTs: CC BY-NC 4.0. Build code: MIT. See LICENSING.md.
