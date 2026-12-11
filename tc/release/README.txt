TC for Lightroom - version 1.1 (December 11, 2026). Modeled on the three-strip Technicolor dye-transfer process
(No. IV, 1932-1955).

CONTENTS
 Profiles\      (group "TC", 2)
                TC-Dense             a three-strip dye-transfer print with dense, rich midtones and a
                                     dye-transfer toe (half a stop denser than TC-Standard - a look choice)
                TC-Standard          the same print at the density Technicolor measured in 1953 (lighter midtones)
                Both: Technicolor's own 1938-39 standard dyes; blues, greens, saturation and lightness by hue
                matched to Technicolor's 1953 test of a three-strip print; grays neutral; wide color (ProPhoto table).
 TC_for_Lightroom_Guide.pdf   the guide: which profile to use, LUTs, installing, how it was made
 LUTs (cube)\   one per profile: sRGB / Rec.709 (33 points); Display P3\ (33 points); ProPhoto\ (ProPhoto RGB,
                gamma 1.8, 65 points). A .cube has no color-space tag: use the one that matches your document.
                Built on Lightroom's rendering; other apps can give different results.
 CHANGELOG.md, LICENSE, LICENSE-CONTENT, LICENSING.md (code MIT; profiles and LUTs CC BY-NC 4.0)

INSTALL (Lightroom Classic / Camera Raw)
 Copy the Profiles\ files into Camera Raw's Settings folder and restart Lightroom:
   Windows: %APPDATA%\Adobe\CameraRaw\Settings
   macOS:   ~/Library/Application Support/Adobe/CameraRaw/Settings
 UPGRADING: quit Lightroom and delete the earlier TC files from that folder first (TC*.xmp). 1.1 keeps the
 profile names and IDs, so photos already using TC-Dense or TC-Standard show the 1.1 look after the upgrade.

WHAT CHANGED IN 1.1
 Strong blues, blue-greens and greens print a little lighter (lightness by hue, fitted to Technicolor's 1953 chart;
 the lift grows with saturation, so pale colors, foliage, skin and grays barely change). LUTs and guide updated.
 Order of work: correct the exposure first with Lightroom's Exposure slider only (leave Contrast, Highlights,
 Shadows, Whites and Blacks at zero - the profile supplies the tone); then set white balance so grays are neutral;
 then pick "TC-Dense" or "TC-Standard" in the Profile Browser (group "TC").

Technicolor is a trademark of its owner. This independent project is not affiliated with, sponsored or endorsed by
the owner of the Technicolor brand, or by the George Eastman Museum. Adobe, Lightroom and Camera Raw are trademarks
of Adobe; the profiles are independent and not made or endorsed by Adobe.
Dye data: 49 - [Dyes, Miscellaneous], 1940, Box: AT-165, Folder: 49. Dr. John Andreas Collection, Technicolor
collections, MID-SPP002. Moving Image Department. George Eastman Museum.
Copyright 2026 Mark Rouleau. Profiles and LUTs: CC BY-NC 4.0. Build code: MIT. See LICENSING.md.
