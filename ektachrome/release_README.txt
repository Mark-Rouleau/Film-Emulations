Ektachrome for Lightroom {VERSION}

Three Lightroom / Camera Raw profiles inspired by Kodak EKTACHROME 64 slide film (1977), built from published data: the slide,
a dye-bleach print made from it, and the slide as a magazine printed it.

Contents
  Profiles/E64_Slide.xmp         profile "E64 Slide" (group "Ektachrome")
  Profiles/E64_Dye_Bleach_Print.xmp  profile "E64 Dye-Bleach Print": the slide printed on a silver-dye bleach material
  Profiles/E64_Magazine_Print.xmp    profile "E64 Magazine Print": the slide as a magazine printed it (offset on coated paper)
  Presets/E64_Film_Sharpness.xmp film sharpness from Kodak's MTF data
  Presets/E64_Grain_35mm.xmp     film grain from Kodak's measured granularity
  Recipes/E64_Slide_35mm.xmp     one click: E64 Slide + E64 Film Sharpness + E64 Grain 35mm
  Recipes/E64_Magazine_Print_35mm.xmp  E64 Magazine Print + E64 Film Sharpness + E64 Grain 35mm
  Recipes/E64_Dye_Bleach_Print_35mm.xmp  E64 Dye-Bleach Print + E64 Film Sharpness + E64 Grain 35mm
  Ektachrome_for_Lightroom_Guide.pdf  how to use it, and how it was made
  Presets/E64_Fill_Flash.xmp     fill flash
  LUTs (cube)/                   the profiles as .cube LUTs: sRGB, Display P3, ProPhoto

Install
  Lightroom Classic (Develop module): File > Import Develop Profiles and Presets
  Lightroom (desktop):                File > Import Profiles & Presets
  Choose the zip you downloaded and click Import. If it is already unzipped, choose the .xmp files in
  Profiles/, Presets/ and Recipes/ instead (one folder at a time).
  Upgrading: delete the old E64_*.xmp files from Lightroom first (Lightroom keeps old versions on import).
  Version 1.1 corrects the reds of E64 Slide under the same name: photos edited with 1.0 change a little in reds.
  Keep 1.0's E64_Slide.xmp instead if they should not.
  Version 1.2 keeps the names and changes colors. E64 Dye-Bleach Print: strong, vivid reds keep the slide's detail and come out darker;
  greens are less strong and less blue, most of all in dark leaves. E64 Slide, and E64 Magazine Print made from it: greens a little
  milder. Photos edited with 1.1 change with them; keep 1.1's profile files instead if they should not.
  From 1.0: E64 Magazine Print is a profile now. Delete the 1.0 preset and recipe of that name: the preset's blacks were too deep. Photos
  edited with them keep their settings; to use the profile on one, first set the tone curve to Linear and red and orange
  Saturation to 0.

Use
  1. Exposure slider only; leave the other tone sliders at 0.
  2. White-balance so grays are neutral; E64 Slide adds the film's slight cool cast.
  3. Pick "E64 Slide", "E64 Dye-Bleach Print" or "E64 Magazine Print". 4. Optional presets.
  In the print, open Shadows or dodge with a brush mask if dark areas block up.

Inspired by Kodak EKTACHROME 64 film. Kodak and Ektachrome are trademarks of their respective owners; this independent
project is not affiliated with, sponsored or endorsed by Eastman Kodak Company or Kodak Alaris. Adobe, Lightroom and
Camera Raw are trademarks of Adobe; the profiles are independent and not made or endorsed by Adobe.
The corrected reds were fitted with Munsell chip reflectances by OwlMightyCh (film-scan-calibration, CC BY 4.0).
Copyright 2026 Mark Rouleau. Profiles, presets and LUTs: CC BY-NC 4.0 (LICENSE-CONTENT). Code: MIT (LICENSE).
