Kodachrome for Lightroom - Release 2.7 (December 25, 2026). Inspired by Kodak Kodachrome film.
Everything current in one package.

CONTENTS
 Profiles\  (group "Kodachrome", 8)
            1939-1954 KC Slide                       35 mm slide, original Kodachrome era
            1938-1951 KC Sheet                       4x5 Kodachrome Professional sheet film
            1955-1973 KC Slide                       Kodachrome (K-11 process), II, X - wide color (Display P3)
            1967-1973 KC Slide Dye-Bleach Print      1955-1973 KC Slide printed on a silver-dye bleach material, sold from 1967 (P3)
            1974-2010 KC Slide K25                   Kodachrome 25, from Kodak's data - wide color (Display P3)
            1974-2010 KC Slide K25 Dye-Bleach Print  that slide as the same kind of print - wide color (ProPhoto)
            1974-2010 KC Slide K64                   Kodachrome 64, from Kodak's data - wide color (Display P3)
            1974-2010 KC Slide K64 Dye-Bleach Print  that slide as the same kind of print - wide color (ProPhoto)
 Presets\   "Kodachrome (KC)" (8): KC Classic Slide, KC Old Lens, KC Grain 35mm, KC Film Sharpness K25 and K64,
            KC Projector Fading 20 min, KC Fill Flash, KC Reset All
            "Kodachrome Prints (KC)" (4): KC Type R Print, KC Internegative Print, KC Edge Burn, KC Reset Print
 Recipes\   "Kodachrome Recipes (KC)" (11): one-click era looks (profile + presets), see the guide's Era recipes section
 Kodachrome_for_Lightroom_Guide.pdf, LUTs (cube) (sRGB; Display P3 and ProPhoto
 in subfolders - see the guide's section on the LUTs),
 CHANGELOG.md (changes per release)
 LICENSE, LICENSE-CONTENT, LICENSING.md (code MIT; profiles, presets, recipes, LUTs, guide CC BY-NC 4.0)

INSTALL (first time)
  Lightroom Classic (Develop module): File > Import Develop Profiles and Presets
  Lightroom (desktop):                File > Import Profiles & Presets
  Choose the zip you downloaded and click Import. If it is already unzipped, choose the .xmp files in
  Profiles\, Presets\ and Recipes\ instead (one folder at a time).
 Then pick a profile in the Profile Browser, group "Kodachrome", or click a recipe in "Kodachrome Recipes (KC)".
 KC Old Lens, KC Reset All and the recipes need Lightroom Classic 16; KC Fill Flash needs Depth Range masking.
 LUTs (cube)\ is for other software; Lightroom does not import it.
 Have an earlier release? Follow the UPGRADING steps below instead.

CHANGED SINCE 2.6
 * NEW: three dye-bleach print profiles - the 1955-1973, K25 and K64 slides printed directly on a silver-dye bleach material, the
   glossy, contrasty print best known as Cibachrome, later Ilfochrome. From the maker's published curves, sensitivity and
   dyes. Deeper shadows, brighter highlights and stronger colors than the slides, with neutral grays. LUTs included.
   They are finished prints: don't add a print preset. If dark areas block up, open Shadows a little or dodge with a brush mask.
   The 1967-1973 print turns blue skies toward cyan. Strong reds keep the slide's detail, and dark greens stay natural; those are
   printing choices (see the guide). I have not compared them with real prints.
 * NEW recipes: KC 1960s-70s Dye-Bleach Print, KC 1970s Dye-Bleach Print K25, KC 1970s Dye-Bleach Print K64.
 * RETIRED: KC Gallery Print and its recipes, KC 1970s Gallery Print K25 and K64. The dye-bleach prints take their place.
 * Guide 1.73. Descriptions end "Version 2.7." Every other profile, LUT, preset and recipe setting unchanged.

UPGRADING FROM 2.6
 1. Import the three *_Dye_Bleach_Print.xmp files from Profiles\ and the three *_Dye-Bleach_Print*.xmp files from Recipes\.
    Everything else you have stays as it is; replace the guide.
 2. In the Presets panel, delete KC Gallery Print, KC 1970s Gallery Print K25 and KC 1970s Gallery Print K64 - or keep them if you
    use them; they still work. Photos already edited with them do not change.
 3. Optional: import every file in Presets\ and Recipes\ again (replace when asked) to update the version line.
 FROM 2.5.1: also follow the 2.6 steps below.

---- Release 2.6 notes ----
CHANGED SINCE 2.5.1
 * KC Film Sharpness is now two presets, KC Film Sharpness K25 and KC Film Sharpness K64. Both keep the same mask
   (Sharpness -51) and now also set Texture for the film: +35 for Kodachrome 25, +7 for Kodachrome 64. Texture is set,
   not added - it replaces your Texture. The mask advice for other file sizes (-50 up to about 16 MP, -52 for about
   42 MP) is unchanged.
 * CHANGED KC 1974-2010 K25 Slide and K64 Slide: Texture +35 (K25) and +7 (K64), were +8 / -10. Kodak's sharpness
   (MTF) curves had been misread: every value came out about 20 % low. Read correctly they agree with Kodak's 1977
   data sheets and show both films lifting medium detail - the size of small objects in a 24 MP file - through
   development edge effects, Kodachrome 25 by about 26-38 %, Kodachrome 64 by about 13-22 %. Texture restores that
   lift. The sharpness mask itself is unchanged: the corrected curves confirm it.
 * Guide 1.69: the Sharpness paragraph, the presets table and the K25 / K64 recipe rows. Descriptions end
   "Version 2.6." Profiles, LUTs and every other preset and recipe setting unchanged.

UPGRADING FROM 2.5.1
 1. In Lightroom's Presets panel, right-click KC Film Sharpness and choose Delete (KC Film Sharpness K64 has the same
    internal ID, but a different name and file).
 2. Import every file in Presets\ and Recipes\ again (replace when asked) and replace the guide. Profiles and LUTs:
    nothing to do. Photos already edited keep their settings; apply a recipe or preset again to get the new Texture.
 FROM 2.5: also follow the 2.5.1 steps below.

---- Release 2.5.1 notes ----
CHANGED SINCE 2.5
 * Guide 1.68: its first page now says the right release (2.5 said "Release 2.4"). Text otherwise unchanged.
 * Descriptions end "Version 2.5.1." Profiles, LUTs and every preset and recipe setting unchanged.

UPGRADING FROM 2.5
 Replace the guide. Optional: import every file in Presets\ and Recipes\ again (replace when asked) to update the
 version line in their descriptions. Profiles and LUTs: nothing to do.
 FROM 2.4: also follow the 2.5 steps below.

---- Release 2.5 notes ----
CHANGED SINCE 2.4
 * CHANGED 1974-2010 KC Slide K25 and K64: limited latitude, as the film had. A slide has no detail beyond clear film -
   about 3 stops over middle gray for Kodachrome 25, 3.7 for Kodachrome 64 - while Lightroom keeps highlight detail to
   almost 6 stops. The brightest areas now clear to white where the slide's did, and bright colors whose lightest
   layers clear lose those dyes; shadows, midtones, black and white are unchanged. Mild, most visible in bright scenes
   with K25. Highlights pulled back with the Highlights or Exposure sliders reach the profile below the film's limit,
   so it cannot clip them. Rebuilt with it: their LUTs and the four K25 / K64 recipes.
 * CHANGED KC 1974-2010 K25 Slide and K64 Slide: with KC Film Sharpness they now set Texture, from the same Kodak
   sharpness data: +8 for K25 (Kodachrome 25's development edge effects lifted medium detail by about 8 %), -10 for
   K64 (which held that detail a little below a digital file). KC Film Sharpness itself is unchanged.
 * Guide 1.67: the latitude paragraph and the recipes' Texture. Everything else unchanged; descriptions end
   "Version 2.5."

UPGRADING FROM 2.4
 1. Close Lightroom. In your Camera Raw Settings folder DELETE 1974-2010_KC_Slide_K25.xmp and
    1974-2010_KC_Slide_K64.xmp (they changed and have new internal IDs, so the old ones would stay as duplicates).
 2. Start Lightroom, import those two profiles from Profiles\, and import every file in Presets\ and Recipes\ again
    (replace when asked). Photos edited with the K25 / K64 profiles: select the profile again (to keep a photo's old
    look, keep a copy of the old file under another name instead). Replace the K25 / K64 LUTs if you use them, and the
    guide.
 FROM 2.3: also follow the 2.4 steps below.

---- Release 2.4 notes ----
CHANGED SINCE 2.3
 * Preset names now follow one pattern across the four films in this project (prefix, role, then format or camera):
   KC Grain is now KC Grain 35mm (same settings and internal ID - Lightroom replaces it; file KC_Grain_35mm.xmp). The
   recipes name it in their descriptions; their settings and IDs are unchanged.
 * NEW KC Edge Burn (group "Kodachrome Prints (KC)"): darkroom edge burning for a print - edges and corners a little
   darker, following the crop (Post-Crop Vignette, Color Priority). The same setting as T-MAX 100's and Gold 200's edge
   burn. A printing technique and a matter of taste, not film data; use its Amount slider.
 * KC Reset Print and KC Reset All also reset the post-crop vignette (KC Edge Burn); same internal IDs.
 * KC Fill Flash's mask is now named "Fill flash" (as the other masks: "Grain highlights", "Film sharpness").
 * Guide 1.66: the new names and the KC Edge Burn row; its subtitle now says the right release.
 * Profiles, LUTs and every other preset and recipe setting unchanged; descriptions end "Version 2.4."

UPGRADING FROM 2.3
 1. Close Lightroom. In your Camera Raw Settings folder DELETE KC_Grain.xmp (KC Grain 35mm replaces it).
 2. Start Lightroom and import every file in Presets\ and Recipes\ again (replace when asked). Profiles and LUTs:
    nothing to do. Replace the guide.
 FROM 2.1.1: also follow the 2.3 steps below.

---- Release 2.3 notes ----
CHANGED SINCE 2.1.1 (2.2 was built and withdrawn before release, so the number is skipped)
 * CHANGED 1955-1973 KC Slide: colors below the midtones keep their saturation as they darken, as Kodak's film data
   shows - slide film makes a color darker by adding dye, so a red in shade stays a deep red. In 2.1.1 this profile let
   darks gray out like Lightroom's default rendering; the other four profiles already kept them. Shaded greens and dark
   blues change most; grays, midtones and highlights are unchanged. Subtle, and most visible in shade and dim
   interiors. Rebuilt with it: its three LUTs and the recipes KC 1955-1973 Slide and KC 1960s-70s Lab Print.
 * CHANGED KC Classic Slide: no longer adds Texture +10 / Clarity +5 (now 0 / 0; still Exposure -0.33). Measured against
   Kodak's sharpness (MTF) data, Kodachrome on a 35 mm frame holds less fine detail than a digital file, and Lightroom's
   Texture / Clarity / Sharpening cannot reproduce that without side effects - the old values made photos crisper than
   the film. KC Old Lens: Texture -5 (was +5), so it stays slightly softer than KC Classic Slide. The recipes that use
   them follow (KC 1940s Slide, KC 1950s Slide, KC 1955-1973 Slide, KC 1974-2010 K25 / K64 Slide).
 * CHANGED 1974-2010 KC Slide K25 and K64: strong purples (a purple shirt, violets, lilac) keep their purple. In 2.1.1
   the turn that moved blues and skies toward cyan also caught them and made them bluish. Blues and skies are
   unchanged. Rebuilt with it: their LUTs and the four K25 / K64 recipes.
 * NEW preset KC Film Sharpness: Kodachrome 25 / 64's sharpness on a 35 mm frame, from Kodak's MTF data - removes
   Lightroom's digital sharpening and softens the finest detail slightly, as the film did (a mask over every tone with
   Sharpness -51). Made for files of about 24 MP; for files up to about 16 MP set the mask's Sharpness to -50, for about
   42 MP to -52 (Masking panel). Goes well with KC Grain. Optional. The recipes KC 1974-2010 K25 Slide and K64 Slide now
   include it; applying the preset on top of them does not add a second mask. To remove it, delete the Film sharpness
   mask. No sharpness data exist for earlier Kodachrome, so the other recipes do not include it.
 * 1939-1954 KC Slide and 1938-1951 KC Sheet are unchanged, and so are their LUTs.
 * Guide: the 1955-1973 profile row, the preset rows, and two paragraphs under Principles - "Darks keep their color"
   and "Sharpness" (what the film's sharpness was and how KC Film Sharpness matches it), the KC Film Sharpness row and
   the K25 / K64 recipe rows.
 * Every preset and recipe description ends "Version 2.3." Presets and recipes keep their internal IDs.

UPGRADING FROM 2.1.1
 1. Close Lightroom. In your Camera Raw Settings folder (Settings subfolder) DELETE 1955-1973_KC_Slide.xmp,
    1974-2010_KC_Slide_K25.xmp and 1974-2010_KC_Slide_K64.xmp (they changed and have new internal IDs, so the old ones
    would stay as duplicates). Then start Lightroom and import those three files from Profiles\. Photos you edited with
    them: select the profile again; to keep a photo's old look, keep a copy of the old file under another name instead.
    1939-1954 KC Slide and 1938-1951 KC Sheet: nothing to do.
 2. Import every file in Presets\ and Recipes\ again (replace when asked) - same internal IDs; KC Film Sharpness is
    new. Photos already edited with KC Classic Slide keep their Texture / Clarity until you apply it again.
 3. Replace the 1955-1973, K25 and K64 LUTs if you use them, and the guide.
 FROM 2.1: also follow the 2.1.1 steps below. FROM 2.0: also the 2.1 steps. FROM 1.35 OR OLDER: also the 2.0 steps.

---- Release 2.1.1 notes ----
CHANGED SINCE 2.1
 * FIX 1974-2010 KC Slide K25: its whites now reach white. In 2.0 and 2.1 the brightest tones stopped at a light gray
   (243 of 255 in an 8-bit file), so clouds, snow and white shirts came out slightly dull.
 * CHANGED 1974-2010 KC Slide K25 and K64: blues and skies turned 14 degrees toward cyan. In John Margolies' slides at
   the Library of Congress (one photographer, ASA 25 Kodachrome from 1972, one scanning) the blue hue is the same on
   Kodachrome II (1972-73) and Kodachrome 25, while Kodak's data had put K25's blues more violet than Kodachrome II's.
   Seen mostly in skies and strong blues (a royal-blue shirt turns a little deeper and less violet); reds, skin and
   grays are unchanged. Also, below what most photos show: greens slightly less saturated (to the slide archives'
   level) and the deepest shadows following each film's own curve (solid black about five stops under middle gray).
   Rebuilt with these: the K25 / K64 LUTs and the four K25 / K64 recipes.
 * 1939-1954 KC Slide, 1938-1951 KC Sheet and 1955-1973 KC Slide are unchanged, and so are their LUTs.
 * Guide: white balance in the quick start - neutral grays for pleasing results, or Lightroom's Daylight setting
   (5500 K, Tint +10; raw files) for authentic ones: Kodachrome was daylight film, so shade came out blue, late sun gold
   and indoor light orange. The K25 / K64 section explains the changes above, and the FAQ explains why Kodachrome II
   and X have no profile of their own (one was built and tested, and was too close to 1955-1973 to keep).
 * Every preset and recipe description ends "Version 2.1.1." (settings unchanged).

UPGRADING FROM 2.1 (or 2.0)
 1. Close Lightroom. In your Camera Raw Settings folder (Settings subfolder) DELETE 1974-2010_KC_Slide_K25.xmp and
    1974-2010_KC_Slide_K64.xmp (both changed and have new internal IDs, so the old ones would stay as duplicates).
    Then start Lightroom and import 1974-2010_KC_Slide_K25.xmp and 1974-2010_KC_Slide_K64.xmp from Profiles\.
    Photos you edited with K25 or K64: select the profile again. Other profiles: nothing to do.
 2. Import every file in Presets\ and Recipes\ again (replace when asked) - same internal IDs, so photos keep their
    settings.
 3. Replace the K25 / K64 LUTs if you use them, and the guide.
 FROM 2.0: also follow the 2.1 steps below. FROM 1.35 OR OLDER: also the 2.0 steps.

---- Release 2.1 notes ----
CHANGED SINCE 2.0
 * NEW preset KC Fill Flash: light from an on-camera fill flash on near subjects, falling off toward the frame edges
   (a mask: Lightroom's Depth Range intersected with a large radial). Exposure +0.77 - what a flash half a stop under
   the ambient light adds - plus Shadows +85, because added light lifts the shaded parts of a subject most. No color
   change. A photo technique, not film data; the strength was chosen in test photos. Needs a recent Lightroom with
   Depth Range masking. Flash power: the Fill Flash mask's Amount slider (Masking panel). It is a starting point: move or rotate the radial, change the depth mask's feathering or
   widen the radial's feather to suit each photo. To remove it, delete its mask in the Masking panel.
 * KC Reset All's description and the guide's mask tip mention the new mask. Guide 1.56 (Presets table).
 * Guide quick start in a new order: correct the exposure first with the Exposure slider only (leave Contrast,
   Highlights, Shadows, Whites and Blacks at zero - the profile supplies the tone), then white balance, then the
   profile and the optional presets.
   Profiles and LUTs unchanged.
 * Preset fixes: KC Grain no longer clears a post-crop vignette you have set; KC Reset All and KC Reset Print have no
   Amount slider; every preset and recipe description ends with its version; KC Grain gives the Amounts for 12 MP (15)
   and 42 MP (25) files; choices that are not film data are labeled. Settings otherwise unchanged.

UPGRADING FROM 2.0
 1. Import every file in Presets\ and Recipes\ again (replace when asked) - descriptions changed, and KC Grain and
    the resets were fixed. Same internal IDs, so photos keep their settings.
 2. Replace your copy of the guide.
 FROM 1.35 OR OLDER: first follow the 2.0 steps below, using this release's files.

---- Release 2.0 notes ----
CHANGED SINCE 1.35
 * Five profiles. The later Kodachrome is now three: 1955-1973 KC Slide (Kodachrome, II and X) and two profiles built
   from Kodak's published data, 1974-2010 KC Slide K25 and 1974-2010 KC Slide K64, with small corrections measured
   against slide archives. These three often look almost identical - that is what the data show. 1939-1955 KC Slide
   is now called 1939-1954 KC Slide (same profile). 1938-1951 KC Sheet is unchanged.
 * 1956-2010 KC Slide is no longer included (1955-1973 carries its color, with lighter foliage).
 * Recipes: KC 1955-1973 Slide, KC 1974-2010 K25 Slide and KC 1974-2010 K64 Slide replace KC 1960s-2000s Slide;
   KC 1970s Gallery Print K25 and K64 replace KC 1970s Gallery Print; KC 1960s-70s Lab Print now uses 1955-1973.
 * Grain is back as one optional preset, KC Grain: Kodachrome's measured grain for files of about 24 MP (the former
   KC Grain 24MP, same settings and internal ID). Barely visible at 100 %, it adds a little analog texture; raise
   its Amount for more. Kodachrome 25 and 64 are too close to need separate grain. Every recipe includes it.
 * Guide 1.55: the new profiles, recipes and grain preset, the corrected era explanation, and how the K25 / K64
   profiles were made. The other presets and the 1938-1951 KC Sheet LUTs unchanged.

UPGRADING FROM 1.35 (and earlier)
 1. Close Lightroom. In your Camera Raw Settings folder (Settings subfolder) DELETE 1939-1955_KC_Slide.xmp - the new
    1939-1954 KC Slide has the same internal ID, so both cannot be installed.
    1956-2010 KC Slide: KEEP its file if you have photos edited with it and want them to keep their look; it stays in
    Lightroom alongside the new profiles. Otherwise delete it.
 2. Start Lightroom. Import all five files in Profiles\ (Profile Browser > Import Profiles).
 3. Delete the group "Kodachrome Recipes (KC)" and import all ten files in Recipes\.
 4. Import KC Grain from Presets\ (into "Kodachrome (KC)"). If you still have KC Grain 12MP, 24MP or 42MP from
    Release 1.32 or 1.33, delete them first (the new KC Grain replaces KC Grain 24MP). Other presets: nothing to do.
 5. Replace your copy of the guide and, if you use them, the LUTs.
 Photos edited with 1939-1955 KC Slide switch to 1939-1954 KC Slide automatically (same profile).
 FROM 1.34 OR OLDER: also follow the earlier upgrade steps below for presets, using this release's files.

---- Release 1.35 notes ----
CHANGED SINCE 1.34 - guide only
 * Guide 1.51: an introduction page ("Kodachrome: my white whale") at the front and an FAQ at the end of Part 1. Profiles,
   LUTs, presets and recipes unchanged.

---- Release 1.34 notes ----
CHANGED SINCE 1.33
 * Grain presets removed (KC Grain 12MP / 24MP / 42MP). Kodachrome was famously fine-grained: at its measured strength
   (Kodak E-55) the grain stays below what can be seen at normal viewing sizes - in a visibility test it needed about
   three times that strength to show at a full-screen view - so the presets added nothing. Add Lightroom grain
   yourself if you want a visible texture. KC Reset All still clears grain set by earlier releases.
 * Guide 1.50 (also clearer quick-start wording). Profiles, LUTs, the other presets and the recipes unchanged.

UPGRADING FROM 1.33
 1. In Lightroom, delete the presets KC Grain 12MP, KC Grain 24MP and KC Grain 42MP (right-click > Delete), or delete
    their files from your Camera Raw Settings folder with Lightroom closed. Nothing to import.
 2. Replace your copy of the guide.
 FROM OLDER RELEASES: also follow the upgrade steps below, using this release's files; skip any grain presets they
 mention (delete them instead).

---- Release 1.33 notes ----
CHANGED SINCE 1.32
 * Grain: one preset per file size - KC Grain 12MP, 24MP and 42MP, with Kodachrome 64's grain. Kodachrome 25's grain is
   about 11% finer, less than the smallest grain difference people see in a picture (about 15%; Kodak research, Zwick
   1977), so the separate K25 presets are gone. The new presets are the former KC Grain K64 versions, renamed (same
   settings and internal IDs).
 * Recipe KC 1974-2010 K25 removed: without its own grain it was KC 1960s-2000s Slide plus grain. For Kodachrome 25
   slides use KC 1960s-2000s Slide and add the KC Grain preset for your file size.
 * Guide 1.49. Profiles, LUTs, the other presets and recipes unchanged.

UPGRADING FROM 1.32
 1. Close Lightroom. In your Camera Raw Settings folder DELETE the six KC Grain K64 / K25 presets (12MP, 24MP, 42MP)
    and the recipe KC 1974-2010 K25.
 2. Start Lightroom and import KC Grain 12MP, 24MP and 42MP from Presets\. Nothing else changed.
 3. Replace your copy of the guide.
 FROM OLDER RELEASES: also follow the upgrade steps below (1.32), using this release's files; in the 1.32 steps, the
 grain presets to import are now KC Grain 12MP / 24MP / 42MP and there are seven recipes.

---- Release 1.32 notes ----
CHANGED SINCE 1.31.2
 * NEW preset KC Projector Fading 20 min (group "Kodachrome (KC)"): fading caused by projection. Projector light fades
   Kodachrome's magenta dye first and most in the lightest areas (Wilhelm 1993), so light tones turn green, pale skies
   teal and light skin yellow-green while shadows barely change. The default is 20 minutes of total projection. The
   effect is linear in projection time, so the Amount slider sets other times: 50 = about 10 minutes, 150 = about 30,
   200 = about 40. Optional - the profiles show unfaded slides.
 * Grain by file size: KC Grain K64 and K25 now come in 12MP (files up to about 16 MP), 24MP (about 16-33 MP) and
   42MP (above) versions. Lightroom's grain looks stronger on small files and weaker on large ones at the same setting
   (measured: x1.36 at 12 MP, x0.84 at 42 MP), so each version has its own Amount (K64 15 / 21 / 25, K25 14 / 19 / 23).
   The 24MP versions are the previous KC Grain K64 / K25, renamed.
 * KC Reset All also clears the fading preset. The print presets, KC Reset Print and the recipes no longer set the highlight
   color-grading wheel or Blending (they only set the defaults, so nothing looks different).
 * Guide 1.48: the new preset in the Presets table and a note on fading. Profiles and LUTs unchanged.

UPGRADING FROM 1.31 / 1.31.x
 1. Close Lightroom. In your Camera Raw Settings folder DELETE KC Gallery Print, KC Type R Print, KC Internegative Print,
    KC Reset Print, KC Reset All (new internal IDs) and KC Grain K64, KC Grain K25 (renamed - the new 24MP versions
    share their internal IDs).
 2. Start Lightroom. Import those presets, the four new grain versions and KC Projector Fading 20 min from Presets\
    (or simply all of Presets\). Delete the group
    "Kodachrome Recipes (KC)" and import all eight files in Recipes\.
 3. Replace your copy of the guide. Profiles and LUTs: nothing to do.
 FROM OLDER RELEASES: also follow the upgrade steps of the releases in between (below), using this release's files.

---- Release 1.31.2 notes ----
CHANGED SINCE 1.31.1 - text only
 * Wording updates in LICENSING.md and in the guide's section on using the LUTs in other apps, which is now
   shorter and more general. Guide 1.47.
 * Profiles, LUTs, presets and recipes are unchanged - nothing to reinstall. Replace your copy of the guide if you like.

---- Release 1.31.1 notes ----
CHANGED SINCE 1.31 - guide only
 * Guide 1.46: a warning at the top of the LUT section - results depend on the app. A LUT changes whatever picture the
   app hands it, and every raw editor renders raw files its own way; the LUTs were built on Lightroom's rendering, so
   other apps can give different - sometimes interesting - results. Nothing else changed - nothing to reinstall.

---- Release 1.31 notes ----
CHANGED SINCE 1.30.3
 * LUTs in three color spaces. A .cube file cannot say which color space it is in - the app feeds it the document's
   numbers - so each look now comes as sRGB (top of LUTs (cube), also right for Rec.709 video, unchanged), Display P3
   (LUTs (cube)\Display P3, 33 points) and ProPhoto (LUTs (cube)\ProPhoto, 65 points). Use the one that matches the
   document: the sRGB LUT in a ProPhoto document is clearly off. The Display P3 and ProPhoto LUTs of 1956-2010 KC Slide
   carry its wide colors. Accuracy against the profiles: median 0.04-0.06, 99% of pixels under 0.5 (Oklab x100).
 * Guide 1.45: the LUT section says which version to use. Profiles, presets and recipes unchanged.

---- Release 1.30.3 notes ----
CHANGED SINCE 1.30.2 - guide only
 * Guide 1.44: cleaner layout (contents list with page numbers, numbered quick start, indented bullets, headings kept
   with their text) and a new section "Using the LUTs in other apps": what the LUTs expect (a neutral sRGB rendering,
   correct white balance, lens correction first), how to apply them in Photoshop, Affinity Photo, raw editors and video
   tools, and what they leave out. 9 pages. Profiles, presets, recipes and LUTs unchanged - nothing to reinstall.

---- Release 1.30.2 notes ----
CHANGED SINCE 1.30.1 - guide only
 * Guide 1.43: quick start corrected - set the white balance so that grays are neutral (the profiles assume a properly
   balanced slide); there is no need to choose Adobe Standard first, Lightroom sets the base rendering when you pick a
   Kodachrome profile. Nothing else changed - nothing to reinstall.

---- Release 1.30.1 notes ----
CHANGED SINCE 1.30 - guide only
 * Guide 1.42 reorganized into two parts. Part 1 "Using it": quick start, how profile / presets / recipes fit
   together, profiles, presets, era recipes, print presets, tips and known limits. Part 2 "Background": Kodachrome
   history, how the profiles were made, printing in depth, sources. The text is the same, moved; new are the headings
   and one short "how the pieces fit together" paragraph. 8 pages.
 * Profiles, presets, recipes and LUTs are unchanged - nothing to reinstall.

---- Release 1.30 notes ----
CHANGED SINCE 1.29.1
 * Wide color: 1956-2010 KC Slide is now a Display P3 table. Inside sRGB it renders as before (differences far below
   what the eye can see); colors that reach the edge of sRGB may go further, as far as Kodak's own Kodachrome data
   reach (the Q-60 K3 target made on the film and our film model built from Kodak's datasheets), never past Display P3.
   On typical photos this is a fraction of a percent of the pixels (painted metal, flowers, signs) and shows only on
   wide-gamut displays and in Display P3 / ProPhoto exports. 1939-1955 KC Slide and 1938-1951 KC Sheet stay sRGB (no
   measurements of the earlier dyes) and are unchanged.
 * The four recipes built on 1956-2010 KC Slide regenerated (they embed the profile); settings unchanged. Presets and
   LUTs unchanged.
 * Guide 1.41: "Wide color" paragraph; LUT note: the LUTs are sRGB and other apps must correct lens vignetting first.

UPGRADING FROM 1.29 / 1.29.1
 1. Close Lightroom. In your Camera Raw Settings folder DELETE the profile 1956-2010 KC Slide and the test profile
    "1956-2010 KC Slide wide P3" (group "Kodachrome wide gamut test" - it shares the new profile's internal ID). Then ADD
    1956-2010_KC_Slide.xmp from Profiles\. The other two profiles: nothing to do.
 2. Start Lightroom. Delete the group "Kodachrome Recipes (KC)" and import all eight files in Recipes\.
 3. Replace your copy of the guide.
 Photos you already edited with 1956-2010 KC Slide may show the profile as missing - pick 1956-2010 KC Slide again.
 FROM OLDER RELEASES: follow the 1.29 steps below, using this release's files.

---- Release 1.29.1 notes ----
CHANGED SINCE 1.29 - wording and licensing only
 * License: profiles, presets, recipes, LUTs and guide CC BY-NC 4.0 (free to use and share with credit, not to sell);
   build code MIT. See LICENSING.md.
 * Profile descriptions start "Inspired by Kodak Kodachrome film" and carry a copyright line; LUT headers too.
 * Guide 1.40: subtitle, trademark notice and license line. No other text changed.
 * Profile tables, internal IDs, LUT values, presets and recipes are unchanged.

UPGRADING FROM 1.29
 Nothing to do: the look is identical. To see the new descriptions in Lightroom, close it, replace the three profile
 files in your Camera Raw Settings folder with the ones in Profiles\ (same names and internal IDs, so no duplicates),
 and replace your copy of the guide.
 FROM OLDER RELEASES: follow the 1.29 steps below, using this release's files.

---- Release 1.29 notes ----
CHANGED SINCE 1.28.1
 * Deeper reds: strong reds in 1939-1955 KC Slide and 1956-2010 KC Slide are darker at the same saturation and hue (Oklab
   lightness -0.01 / -0.03). Releases 1.11 and 1.19 had left them lighter than the camera records them; Kodak's film data,
   the Spektrafilm model and red-against-white on flags and stop signs in slides all render them darker. Saturation is
   unchanged (a version cut to the pooled archive average was tested and looked washed out). Lips, skin, pink / brick reds
   and every other color are unchanged. 1938-1951 KC Sheet is unchanged (its reds were already there).
 * Recipes regenerated (they embed the profiles); settings unchanged. Presets unchanged.
 * Guide 1.39: new paragraph "Reds a little deeper".

UPGRADING FROM 1.28 / 1.28.1
 1. Close Lightroom. In your Camera Raw Settings folder DELETE the profiles 1939-1955 KC Slide and 1956-2010 KC Slide
    (the new ones have new internal IDs, so the old ones would stay as duplicates) and every test profile (group
    "Kodachrome deep red test"). Then ADD the two files 1939-1955_KC_Slide.xmp and 1956-2010_KC_Slide.xmp from Profiles\.
    1938-1951 KC Sheet: nothing to do.
 2. Start Lightroom. Delete the group "Kodachrome Recipes (KC)" and import all eight files in Recipes\.
 3. Replace your copy of the guide.
 Photos you already edited keep their earlier look until you re-pick the profile (they may show the profile as
 missing - choose the matching era profile).
 FROM OLDER RELEASES: follow 1.28's steps (presets, recipes), then the above.
GOING BACK: reinstall Release 1.28.1's two slide profiles and its recipes (delete the 1.29 ones first).
