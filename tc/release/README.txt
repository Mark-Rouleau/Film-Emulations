TC for Lightroom - version 2.3 (December 19, 2026). Modeled on the three-strip Technicolor dye-transfer process
(No. IV, 1932-1955).

CONTENTS
 Profiles\      (group "TC", 2)
                TC-Print             the print as measured: a three-strip dye-transfer print whose gray scale
                                     matches Technicolor's own 1953 measurement of a print
                TC-Theater           the same print as an audience saw it in a dark theater, shown for a monitor:
                                     lighter shadows and midtones, same hues and saturation
                Both: Technicolor's own 1938-39 standard dyes; blues, greens, saturation and lightness by hue
                matched to Technicolor's 1953 test of a three-strip print; grays neutral; wide color (ProPhoto table).
 Presets\       (group "TC", 3) optional
                TC Film Sharpness    2.2, values updated in 2.3: the softness of a dye-transfer print, from Technicolor's own
                                     definition readings (1949; the 1939 dyes agree), as seen from four screen
                                     widths in a theater (a mask: Sharpness -54, Texture -30). For ~24 MP files;
                                     set the mask's Sharpness to -52 for ~12 MP, -53 for ~16 MP, -57 for ~42 MP.
                                     Why it blurs: "sharpness" is the print's. A print held far less fine detail
                                     than a digital file (21-38 lines/mm vs up to ~140 for 24 MP on a 35 mm
                                     frame), so matching it means taking detail away; grain brings back crispness.
                TC Grain 35mm        NEW in 2.2: grain where Technicolor saw it in its prints - mostly in light
                                     tones such as skies (a mask "Grain light tones"; about Amount 26 there, 6
                                     elsewhere, Size 70). Strength and size are choices: no measured strength
                                     survives. Pairs with TC Film Sharpness. To remove: delete the masks, Grain 0.
                TC Fill Flash        2.1: an on-camera fill flash on near subjects (a mask: Depth Range
                                     intersected with a radial; Exposure +0.77, Shadows +85, no color change).
                                     A photo technique, not process data. Needs a recent Lightroom with Depth
                                     Range masking. Flash power: the Fill flash mask's Amount slider; move or
                                     rotate the radial to suit each photo. To remove it, delete the mask.
 Recipes\       (group "TC Recipes", 2) NEW in 2.2: one click for profile + TC Film Sharpness + TC Grain 35mm
                TC Print 35mm        TC-Print with the print's softness and grain
                TC Theater 35mm      TC-Theater with the print's softness and grain
                                     Same settings and masks as the presets. To undo: delete the two masks, Grain 0.
 TC_for_Lightroom_Guide.pdf   the guide: which profile to use, LUTs, installing, how it was made
 LUTs (cube)\   one per profile: sRGB / Rec.709 (33 points); Display P3\ (33 points); ProPhoto\ (ProPhoto RGB,
                gamma 1.8, 65 points). A .cube has no color-space tag: use the one that matches your document.
                Built on Lightroom's rendering; other apps can give different results.
 CHANGELOG.md, LICENSE, LICENSE-CONTENT, LICENSING.md (code MIT; profiles, presets and LUTs CC BY-NC 4.0)

INSTALL
 Lightroom Classic (Develop module): File > Import Develop Profiles and Presets
 Lightroom (desktop):                File > Import Profiles & Presets
 Choose the zip you downloaded and click Import. If it is already unzipped, choose the .xmp files in
 Profiles\, Presets\ and Recipes\ instead (one folder at a time).
 UPGRADING: quit Lightroom and delete the earlier TC files (TC*.xmp) from Camera Raw's Settings folder first
 (Windows: %APPDATA%\Adobe\CameraRaw\Settings; macOS: ~/Library/Application Support/Adobe/CameraRaw/Settings) - but keep
 TC_Standard.xmp if photos edited with TC-Standard should keep their look (it is retired in 2.0). TC-Print keeps
 TC-Dense's ID, so photos edited with TC-Dense use TC-Print after the upgrade (slightly denser midtones).

WHAT CHANGED IN 2.3
 TC Film Sharpness and the two recipes: Sharpness -54 (was -55); for other file sizes -52 (~12 MP), -53 (~16 MP),
 -57 (~42 MP) (were -53 up to ~16 MP, -59). Texture -30 unchanged. The fit is measured against Kodachrome 25's
 sharpness curve, which had been misread about 20 % low (corrected in Kodachrome 2.6); refitted on the corrected curve,
 the print comes out slightly less soft. Guide 2.3. Profiles, LUTs, TC Grain 35mm and TC Fill Flash unchanged apart
 from the version stamp. Upgrade: replace TC_Film_Sharpness.xmp and the two recipes (or all TC*.xmp files, as below).
 Photos already edited keep their mask's -55 until you apply the preset or recipe again or set the mask by hand.

WHAT CHANGED IN 2.2
 New presets TC Film Sharpness and TC Grain 35mm; new recipes TC Print 35mm and TC Theater 35mm. Profiles, LUTs and TC Fill Flash unchanged apart from the version stamp.

WHAT CHANGED IN 2.1
 New preset TC Fill Flash (the fill flash of the other films in this project). The guide cites the 1931 source for
 the camera's green filter. Profiles and LUTs unchanged apart from the version stamp.

WHAT CHANGED IN 2.0
 TC-Dense is now TC-Print, its tone fitted to Technicolor's 1953 measurement of a print's gray scale (midtones a
 little denser, reaching higher into the light tones). New TC-Theater: that print as it looked in a dark theater.
 TC-Standard retired: it printed lighter than Technicolor measured (earlier notes said otherwise; corrected).
 Order of work: correct the exposure first with Lightroom's Exposure slider only (leave Contrast, Highlights,
 Shadows, Whites and Blacks at zero - the profile supplies the tone); then set white balance so grays are neutral;
 then pick "TC-Print" or "TC-Theater" in the Profile Browser (group "TC"); optionally add TC Film Sharpness and TC Grain 35mm (or use a recipe), or TC Fill Flash.

Technicolor is a trademark of its owner. This independent project is not affiliated with, sponsored or endorsed by
the owner of the Technicolor brand, or by the George Eastman Museum. Adobe, Lightroom and Camera Raw are trademarks
of Adobe; the profiles are independent and not made or endorsed by Adobe.
Dye data: 49 - [Dyes, Miscellaneous], 1940, Box: AT-165, Folder: 49; 1953 test: Box AT-109, Folder 27. Dr. John
Andreas Collection, Technicolor collections, MID-SPP002. Moving Image Department. George Eastman Museum.
Copyright 2026 Mark Rouleau. Profiles and LUTs: CC BY-NC 4.0. Build code: MIT. See LICENSING.md.
