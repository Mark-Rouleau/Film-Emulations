TMax 100 for Lightroom - Release 1.3. Inspired by Kodak T-MAX 100 film.
Black-and-white profiles, presets, recipes and .cube LUTs. Everything current in one package.

CONTENTS
 profiles\  15 profiles in three groups: "TMax 100 Normal", "TMax 100 Pushed" (+2 stops), "TMax 100 Soft";
            each with no filter or a yellow, red, green or blue filter
 presets\   group "TMax 100": TMax100 Grain 35mm, TMax100 Grain 120, TMax100 Film Sharpness (cameras with an
            anti-aliasing filter), TMax100 Film Sharpness No-AA (cameras without one), TMax100 Edge Burn,
            TMax100 Fill Flash, TMax100 Reset
 recipes\   group "TMax 100 Recipes": 12 one-click recipes (Normal, Pushed, Soft x 35mm / 120 x AA / No-AA)
 cubes\     the profiles as .cube LUTs for other software: sRGB (top), Display P3 and ProPhoto (subfolders) -
            see cubes\README.txt
 TMax100_for_Lightroom_Guide.pdf  how to use everything, and how it was made
 CHANGELOG.md                     changes per release, newest first
 LICENSE, LICENSE-CONTENT, LICENSING.md  (code MIT; profiles, presets, recipes, LUTs, guide CC BY-NC 4.0)

INSTALL
 Lightroom Classic (Develop module): File > Import Develop Profiles and Presets
 Lightroom (desktop):                File > Import Profiles & Presets
 Choose the zip you downloaded and click Import. If it is already unzipped, choose the .xmp files in
 profiles\, presets\ and recipes\ instead (one folder at a time).
 Quick start (the guide has the details): set exposure with the Exposure slider only (leave Contrast, Highlights,
 Shadows, Whites and Blacks at zero - the profile supplies the tone), set white balance so grays are neutral, pick a
 profile, then add the optional presets.

UPGRADING
 Close Lightroom and delete every file starting with "tmax" from Camera Raw's Settings folder
 (Windows: %APPDATA%\Adobe\CameraRaw\Settings; Mac: ~/Library/Application Support/Adobe/CameraRaw/Settings),
 restart, then import this zip. Photos already edited keep their look: profiles and presets keep their internal IDs.
 What changed in each release: CHANGELOG.md.
