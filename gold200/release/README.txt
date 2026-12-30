Gold 200 for Lightroom - version 2.0 (December 28, 2026). Inspired by Kodak Gold 200 film.

CONTENTS
 Profiles\      (group "Gold 200", 2)
                Gold 200 Print            the negative printed on Kodak EDGE paper, the everyday paper of most
                                          photo labs. Replaces Gold 200 Lab Print.
                Gold 200 Scan             the same negative scanned and inverted, without paper
 Recipes\       (group "Gold 200 Recipes", 3) one click for profile + grain + sharpness
                G200 35mm                 Gold 200 Print + G200 Grain 35mm + G200 Film Sharpness (any camera)
                G200 120 No-AA            Gold 200 Print + G200 Grain 120 + G200 Film Sharpness (camera
                                          without an anti-aliasing filter)
                G200 120 AA               Gold 200 Print + G200 Grain 120 + G200 Film Sharpness 120 AA
                                          (camera with one)
 Presets\       (group "Gold 200", 7) optional, for both profiles
                G200 Grain 35mm           35 mm negative
                G200 Grain 120            120 negative (finer)
                G200 Film Sharpness       35 mm with any camera; 120 with a camera without an AA filter
                G200 Film Sharpness 120 AA  120 with a camera that has an anti-aliasing filter
                G200 Fill Flash           an on-camera fill flash on near subjects (needs Depth Range masking)
                G200 Edge Burn            a printer's burned edges
                G200 Reset                grain, Texture, Sharpening and vignette back to default;
                                          masks are deleted by hand
                Grain is set for files of about 24 MP: set the preset's Amount slider to about 75 for 12 MP
                or 120 for 42 MP.
 LUTs (cube)\   both profiles for other apps: sRGB / Rec.709; Display P3\; ProPhoto\ (ProPhoto RGB, gamma 1.8).
                A .cube has no color-space tag: use the one that matches your document. Built on Lightroom's
                rendering; other apps can give different results.
 Gold200_for_Lightroom_Guide.pdf   the guide: how to use everything, and how it was made
 CHANGELOG.md, LICENSE, LICENSE-CONTENT, LICENSING.md

INSTALL
 Lightroom Classic (Develop module): File > Import Develop Profiles and Presets
 Lightroom (desktop):                File > Import Profiles & Presets
 Choose the zip you downloaded and click Import. If it is already unzipped, choose the .xmp files in
 Profiles\, Presets\ and Recipes\ instead (one folder at a time).
 Upgrading: quit Lightroom and delete the earlier G200_*.xmp files and Gold200_Scan.xmp from Camera Raw's
 Settings folder first (also inside subfolders). Lightroom can keep old versions when you import.
   Windows: %APPDATA%\Adobe\CameraRaw\Settings
   macOS:   ~/Library/Application Support/Adobe/CameraRaw/Settings
 KEEP Gold200_EDGE.xmp if you edited photos with Gold 200 Lab Print. Those photos do not change.
 Photos edited with Gold 200 Scan 1.0 take on the corrected greens (same internal ID).
 To change grain presets on a photo, delete its two "Grain ..." masks in the Masking panel first.

USE
 1. Set Exposure and white balance. Leave Contrast, Highlights, Shadows, Whites and Blacks at zero.
 2. Pick Gold 200 Print or Gold 200 Scan in the Profile Browser (group "Gold 200").
    For the brighter look of many lab scans, use the scan and raise Exposure to about +0.5.
 3. Optional: grain and sharpness presets, or a recipe.
 Leaves too yellow or too green with your camera? Use the Yellow and Green Hue sliders in the Color Mixer.

LICENSE: CC BY-SA 4.0, unlike the other films in this project. Free to use, share and adapt with credit, under the same license.
Film measurements by Paulo Cunha Martins - Alchemy Color (Athanor 2027), github.com/alchemy-color/athanor, CC BY-SA 4.0.
Paint-chip measurements from github.com/OwlMightyCh/film-scan-calibration, CC BY 4.0. Code: MIT. See LICENSING.md.

Kodak, Gold, Endura, Ektacolor, Edge and VISION3 are trademarks of their respective owners. This independent project is not affiliated with,
sponsored or endorsed by Eastman Kodak Company or Kodak Alaris. Adobe, Lightroom and Camera Raw are trademarks of
Adobe; the profiles are independent and not made or endorsed by Adobe.
Copyright 2026 Mark Rouleau.
