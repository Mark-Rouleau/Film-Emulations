Gold 200 for Lightroom - version 0.2.0 (November 26, 2026, test build). Inspired by Kodak Gold 200 film.

CONTENTS
 Profiles\      (group "Gold 200", 1)
                Gold 200 Print      Gold 200 negative printed on Endura Premier paper, from Kodak's data sheets;
                                    wide color (ProPhoto table)
 Presets\       (group "Gold 200", 7) optional grain
                G200 Grain 35mm 12MP / 24MP / 42MP   35 mm negative, by file size
                G200 Grain 120 12MP / 24MP / 42MP    120 negative (finer, by Kodak's Print Grain Index)
                G200 Grain Off                       grain back to default
                Relative strengths from Kodak's data; the overall level is a choice (equal to the Kodachrome 64
                grain for 35 mm at 24 MP), as Kodak publishes no rms granularity for Gold 200.
 LUTs (cube)\   Gold200_Print.cube (sRGB / Rec.709, 33 points); Display P3\ (33 points); ProPhoto\ (65 points).
                A .cube has no color-space tag: use the one that matches your document. Built on Lightroom's
                rendering; other apps can give different results.
 CHANGELOG.md, LICENSE, LICENSE-CONTENT, LICENSING.md (code MIT; profile, presets and LUTs CC BY-NC 4.0)

INSTALL (Lightroom Classic / Camera Raw)
 Copy Profiles\Gold200_Print.xmp and the Presets\ files into Camera Raw's Settings folder and restart Lightroom:
   Windows: %APPDATA%\Adobe\CameraRaw\Settings
   macOS:   ~/Library/Application Support/Adobe/CameraRaw/Settings
 Pick "Gold 200 Print" in the Profile Browser (group "Gold 200"). Set white balance so grays are neutral; the

 profile sets the look, no other settings are needed. Add a grain preset for your negative size and file size if
 you want grain.

Kodak, Gold and Endura are trademarks of their respective owners. This independent project is not affiliated with,
sponsored or endorsed by Eastman Kodak Company or Kodak Alaris. Adobe, Lightroom and Camera Raw are trademarks of
Adobe; the profiles are independent and not made or endorsed by Adobe.
Copyright 2026 Mark Rouleau. Profile, presets and LUTs: CC BY-NC 4.0. Build code: MIT. See LICENSING.md.
