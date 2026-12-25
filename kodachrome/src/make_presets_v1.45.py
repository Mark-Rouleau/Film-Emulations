"""make_presets.py OUT_DIR - writes the KC develop presets (Release 2.7 = make_presets 1.45; 1.44 kept as make_presets_v1.44.py, 1.43 kept as make_presets_v1.43.py, 1.42 kept as make_presets_v1.42.py, 1.41 kept as make_presets_v1.41.py, 1.40 as make_presets_v1.40.py, 1.39 kept as make_presets_v1.39.py, 1.38 as make_presets_v1.38.py, 1.37 as make_presets_v1.37.py,
1.36 as make_presets_v1.36.py,
1.35 as make_presets_v1.35.py,
1.34 as make_presets_v1.34.py,
1.33 as make_presets_v1.33.py,
1.32 as make_presets_v1.32.py,
1.31 as make_presets_v1.31.py,
1.30 as make_presets_v1.30.py).
1.37 (2026-12-06): RELEASE "2.2" (2.1.1 was prepared but not released; its changes ship in 2.2 with the new 1962-1973
KC Slide); version stamp and generator label only.
1.45 (2026-12-24): RELEASE "2.7" (version stamp only; the dye-bleach prints are profiles).
1.44 (2026-12-19): RELEASE "2.6". KC Film Sharpness split into KC Film Sharpness K25 and KC Film Sharpness K64 (Mark: "two
presets please"): the same "Film sharpness" mask (Sharpness -51, the best for both films; same sync IDs, so they and the
recipes never stack a second mask) plus each film's Texture from Kodak's corrected E-55 MTF (tools/fit_film_sharpness.py 1.1):
K25 +35, K64 +7 - the K25 / K64 slide recipes' values (make_recipes 1.33). Applied alone, the mask without Texture is x1.39
off K25's medium detail (+35: x1.02) and x1.16 off K64 (+7: x1.13). KC Film Sharpness K64 keeps KC Film Sharpness's
internal ID (so Lightroom replaces it); K25 gets a new one. KC Reset All's description names both.
1.43 (2026-12-16): RELEASE "2.5.1" (version stamp only; the guide now reads RELEASE from this file - make_guide 1.68).
1.42 (2026-12-16): RELEASE "2.5" (version stamp only; the K25 / K64 slide recipes set Texture - make_recipes 1.32).
1.41 (2026-12-13): preset names normalized across the films (Mark, 2026-12-13: "yes"; project note
claude/preset-normalization.md): KC Grain becomes "KC Grain 35mm" (file KC_Grain_35mm.xmp; same internal and mask IDs -
LEGACY_UUID_NAME - so it replaces KC Grain on import; Kodachrome's grain data and the 24 MP strength are for a 35 mm frame, as
the other films' "Grain 35mm"); new KC Edge Burn in "Kodachrome Prints (KC)" (TMax100 Edge Burn's Post-Crop Vignette,
VIGNETTE layer: darkroom edge burning for the prints, a printing technique and a matter of taste, not film data); KC Reset Print
and KC Reset All also reset the post-crop vignette (their internal IDs pinned in PIN_UUID, since the ID is otherwise the MD5 of
name + settings); the fill-flash mask is named "Fill flash" (sentence case, as every other mask). RELEASE "2.4".
1.40 (2026-12-12): new KC Film Sharpness - a mask over every tone (Luminance Range 0-1, written from the Lightroom-saved
grain-mask template) with Sharpness -51: Kodak's E-55 MTF for Kodachrome 25 / 64 on a 35 mm frame across a ~24 MP file, fitted to
Mark's exports of the sharpness chart (fit_mask 0.1: rms error x1.07 K25 / x1.15 K64 vs x2.0-2.2 for Lightroom's default
sharpening; mask 0 to -50 only removes Lightroom's sharpening, below -50 it blurs by a fixed number of pixels). Tested by Mark as
"KC Film Sharpness test" ("works well with the grain preset to give a film-ish appearance"). Its correction's sync IDs are fixed
(FS_KEY), so the K25 / K64 slide recipes (make_recipes 1.30) carry the same mask and applying both does not add a second one
(Mark: "they do not stack"). KC Reset All's description names the mask. 1.39 kept as make_presets_v1.39.py.
1.39 (2026-12-11): RELEASE "2.3" (2.2 was built and withdrawn on 2026-12-08, so the number is skipped). KC Classic Slide
no longer sets Texture +10 / Clarity +5 (set by eye; Kodak's MTF data put Kodachrome on a 35 mm frame below a digital file
in fine detail, and no Lightroom slider lifts only the middle detail K25 lifts - Mark chose "1": remove them); KC Old Lens
Texture +5 -> -5 so it stays 5 softer than KC Classic Slide. 1.38 kept as make_presets_v1.38.py.
1.38 (2026-12-08): RELEASE "2.1.1" - 2.2 withdrawn before release (1962-1973 KC Slide merged back into 1955-1973);
version stamp and generator label only.
1.36 (2026-12-06): RELEASE "2.1.1" (the K25 white fix, kodak_model 1.1); descriptions' version stamp only - settings and
internal IDs unchanged.
1.35 (2026-12-05), also (preset review with Mark, same release): every preset and recipe description ends "Version <RELEASE>."
(as Gold 200's); KC Reset All and KC Reset Print have no Amount slider (SupportsAmount False, as TMax100 Reset - a partial reset means
nothing); KC Grain no longer sets Post-Crop Vignette (its Lightroom-saved template carried PostCropVignetteAmount 0 and
OverrideLookVignette False, so applying KC Grain cleared a vignette the user had set - both lines are dropped from the output, the
template file stays as Lightroom saved it); the files' generator label says make_presets.py 1.35 (it said 1.23 since 1.23); KC Grain's
description gives the measured file-size effect; KC Classic Slide, KC Old Lens and the print presets say which parts are choices;
KC Grain's mask is named "Grain highlights" (was Lightroom's default "Mask 1"), and so is the recipes' grain mask (was
"<recipe name> highlights"), as the other films' grain masks. It stays one mask:
the target is grain fading to ~45 % at Y .90 (grain_measure.py, a private research script), which one highlight mask meets; the full
grain-vs-tone curve is not in the repository, so the mask was not refitted by the other films' rule (fewest masks within 0.5 levels).
1.35 (2026-12-05): new KC Fill Flash (Mark's preset, reviewed): a depth range intersected with a large radial, Exposure +0.77 and
Shadows +85, neutral color. Written as an exact copy of Mark's Lightroom-saved preset (data/lrc_fill_flash_template.xmp), as the grain
template is; see fill_flash_xmp below. KC Reset All's description names the Fill Flash mask. Same function in gold200/presets.py and
tmax100/extras.py.
1.34 (2026-12-03): one grain preset again, KC Grain = the 1.32 KC Grain 24MP settings (Kodachrome 64, Amount 21, Size 14,
highlight mask LocalGrain -0.09) and its internal ID. Mark: "even though it's barely visible at 100%, it does add a kind of
analog effect that is missing from pure digital, but let's keep it simple-- k25 and k64 are too close together to bother with,
and let's just do one size, hovering around the 24 mp range." The 12 MP / 42 MP versions stay out.
1.33 (2026-11-27): no grain presets. Kodachrome's grain at its measured strength is below visibility at normal viewing (Mark's
threshold test: Size 14 grain needs Amount 60 to show at a full-screen view; KC grain was 21) - Mark: "let's just drop the grain.
even on really clean images it's essentially invisible". KC Reset All still clears grain (older releases' presets set it).
1.32 (2026-11-27): one grain preset per file size, KC Grain 12MP / 24MP / 42MP = Kodachrome 64's grain; K25 (RMS 9 vs 10, ~11 %
finer) dropped as a separate preset - below the ~15 % just-noticeable granularity difference for pictures (Zwick, SMPTE J. 86(6),
1977; 6 % for uniform areas). Mark: "the difference between the various kchrome grain settings is essentially invisible ...
collapsing 25 & 64 into the strongest setting." Internal IDs = the K64 versions' (so they replace them on upgrade).
1.31 also: KC Grain K64 / K25 in 12MP / 24MP / 42MP versions (Mark: "1" = file-size tiers, as T-MAX).
1.31 (2026-11-26): the print presets, KC Reset Print and the recipes no longer set the highlight color-grade wheel or Blending
(they set the defaults 0 / 0 / 50, unused since KC Gallery Print's paper-white tint was removed) - Mark: "That's the default state so
those presets shouldn't need to set it to anything." KC Reset All still clears them (older versions set them). New FADE layer: KC Projector Fading 20 min (renamed from KC Projected 20 min before release; projector fading, Wilhelm 1993 Table 6.3;
Color Grading, which Lightroom applies after the profile; fitted with test exports of a raw through 1956-2010 KC Slide).
Every preset writes only its own layer's sliders, and all of them, so presets in a layer replace each other:
  SLIDE  KC Classic Slide           Exposure, Highlights, Shadows, Whites, Blacks, Texture, Clarity, Dehaze
  PRINT  KC Gallery / Type R / Internegative Print, KC Reset Print   tone curve, Saturation, Vibrance, HSL
  OPTIC  KC Old Lens                lens distortion, vignetting, Texture / Clarity (mask-free), Glow (LrC 16)
  GRAIN  KC Grain (1.34; 1.32: 12MP / 24MP / 42MP) grain with a highlight luminance-range mask (written from a Lightroom-saved template)
  FADE   KC Projector Fading 20 min color grading: highlight + global wheels, highlight / midtone / global luminance (1.31)
KC Reset All resets every layer. No white balance, profile, crop or ProcessVersion. History: CHANGELOG.md."""
import sys, hashlib, xml.etree.ElementTree as ET
RELEASE = "2.7"          # 1.35: the Kodachrome release these presets ship in - every description ends "Version <RELEASE>."
LABEL = "make_presets.py 1.45"   # 1.45
RESETS = ("KC Reset All", "KC Reset Print")   # 1.35: no Amount slider
from pathlib import Path
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
G, GP = "Kodachrome (KC)", "Kodachrome Prints (KC)"
TONE = {"Exposure2012": "0.00", "Highlights2012": "0", "Shadows2012": "0", "Whites2012": "0", "Blacks2012": "0"}
LENS = {"Texture": "0", "Clarity2012": "0", "Dehaze": "0"}
PRINT = {"ToneCurveName2012": "Linear", "_curve": [(0, 0), (255, 255)], "Saturation": "0", "Vibrance": "0",
         "SaturationAdjustmentRed": "0", "SaturationAdjustmentOrange": "0", "SaturationAdjustmentBlue": "0",
         "LuminanceAdjustmentRed": "0", "LuminanceAdjustmentGreen": "0",
         "HueAdjustmentYellow": "0", "SaturationAdjustmentGreen": "0", "HueAdjustmentRed": "0"}
# 1.31: FADE layer (also what KC Reset All clears of Color Grading; older Gallery Print versions set the highlight wheel).
# Values: fit_fade_raw 1.1 gave 1 hour = hue 97, highlights / global sat 32 / 12, luminance highlights +44, global +28, midtones -4
# (confirmed by an export, verify_fade_final 1.0); shipped at 20 min = one third of that (Mark: default lower; Wilhelm's critical limit):
# 97 / 11 / 4 / +15 / +9 / -1. Blending 50, Balance 0 as measured. Amount scales every value (checked in an export): 200 ~ 40 min.
FADE = {"SplitToningHighlightHue": "0", "SplitToningHighlightSaturation": "0", "ColorGradeGlobalHue": "0", "ColorGradeGlobalSat": "0",
        "ColorGradeHighlightLum": "0", "ColorGradeGlobalLum": "0", "ColorGradeMidtoneLum": "0", "ColorGradeBlending": "50", "SplitToningBalance": "0"}
SLIDE = {**TONE, **LENS}
# 1.10: OLD LENS layer = lens-correction panel (manual distortion + lens vignetting, normally untouched by users)
# plus a full-frame linear-gradient MASK whose Texture/Clarity ADD to the photo's current sliders (relative).
OPTIC = {"LensManualDistortionAmount": "0", "VignetteAmount": "0", "VignetteMidpoint": "50"}
# 1.14: GRAIN layer. Values from grain_measure.py: Lightroom grain measured at 11 settings on a 24 MP test target and
# matched to the E-55-based simulation at mid-gray: Size 14 gives the simulated grain's fineness (lag-1 correlation
# .29 vs .27); Amount scales linearly (K64 21, K25 19). Global only - Lightroom grain stays nearly flat across tones,
# film grain fades in the highlights (to ~45% at Y .90); a highlight mask needs a Lightroom-saved example first.
GRAIN = {"GrainAmount": "0", "GrainSize": "25", "GrainFrequency": "50"}
# 1.41: VIGNETTE layer = Post-Crop Vignette (KC Edge Burn; reset by KC Reset Print and KC Reset All). Defaults as TMax100 Reset writes them.
VIGNETTE = {"PostCropVignetteAmount": "0", "PostCropVignetteMidpoint": "+50", "PostCropVignetteFeather": "+50",
            "PostCropVignetteRoundness": "0", "PostCropVignetteStyle": "+1", "PostCropVignetteHighlightContrast": "0"}
# 1.31 (Release 1.32): grain in file-size tiers, as T-MAX (Mark chose tiers over Amount guidance). Lightroom scales grain with image
# size only partly: at the same viewing size a setting looks x1.36 stronger at 12 MP and x0.84 at 42 MP than at 24 MP (T-MAX's
# measurement of Lightroom, tmax100/grain/mp_grain_measured.json; factors as tmax100/grain.py _tier_factor: 12 MP x0.7328,
# 42 MP x1.1905). Amount and the highlight mask's LocalGrain (which adds to Amount) scale together; Size stays as matched.
# The 24 MP tier keeps the old preset's internal ID (hash of the old name), so upgrading replaces it in place.
MP_TIERS = [("12MP", 0.7328, "files up to about 16 MP"), ("24MP", 1.0, "files of about 16-33 MP"), ("42MP", 1.1905, "files of about 33 MP and up")]
GRAIN_FILMS = [("K64", 21, -0.09, "Kodachrome 64", 10)]   # 1.32: K25 (19, -0.08, RMS 9) merged into K64 - see the docstring
LEGACY_UUID_NAME = {"KC Grain 24MP": "KC Grain K64", "KC Grain 12MP": "KC Grain K64 12MP", "KC Grain 42MP": "KC Grain K64 42MP"}   # 1.32: IDs of the K64 versions
LEGACY_UUID_NAME["KC Grain"] = "KC Grain K64"   # 1.34: the single preset keeps the 24 MP / K64 ID, so it replaces either on upgrade
LEGACY_UUID_NAME["KC Grain 35mm"] = "KC Grain K64"   # 1.41: renamed from KC Grain, same internal and mask IDs
GRAIN_TIERS = {}
for _f, _amt, _loc, _film, _rms in GRAIN_FILMS:
    for _t, _k, _range in MP_TIERS:
        _a, _l = round(_amt * _k), round(_loc * _k, 2)
        GRAIN_TIERS[f"KC Grain {_t}"] = ("Kodachrome (KC)",
            f"Kodachrome grain for {_range}, measured: matches Kodak's RMS granularity for {_film} ({_rms}, E-55) at mid-gray. Kodachrome 25 "
            f"(9) is about 11 % finer, below the smallest difference visible in a picture (about 15 %, Kodak research), so this preset covers both. Lightroom's grain looks "
            f"stronger on small files and weaker on large ones at the same setting (measured: x1.36 at 12 MP, x0.84 at 42 MP against "
            f"24 MP), so this file-size version uses Amount {_a}. A luminance-range mask fades the grain in the highlights as film "
            f"does (to about half in the brightest tones); applying a grain preset twice adds a second mask. Grain layer.",
            {"GrainAmount": str(_a), "GrainSize": "14", "GrainFrequency": "50", "_rangemask": ("0.660000 0.950000 1.000000 1.000000", f"{_l:.2f}")})
# 1.34: one preset, the 24 MP tier only (Mark: "just do one size, hovering around the 24 mp range")
GRAIN_ONE = {"KC Grain 35mm": ("Kodachrome (KC)",   # 1.41: was "KC Grain"
    "Kodachrome grain for a 35 mm slide, measured: matches Kodak's RMS granularity for Kodachrome 64 (10, E-55) at mid-gray on a file of about "
    "24 MP. Kodachrome 25 (9) is about 11 % finer, below the smallest difference visible in a picture (about 15 %, Kodak research), "
    "so this preset covers both. At this grain size Lightroom shows the same setting about 36 % stronger on a 12 MP file and 16 % "
    "weaker on a 42 MP file (measured); one preset for every file size is a choice for simplicity - use Amount 15 for 12 MP or 25 for 42 MP to match. A luminance-range mask fades the grain in the highlights as film does (to about half in the "
    "brightest tones); applying it twice adds a second mask. Subtle on purpose: at the film's real strength it is barely visible "
    "at 100 %. Optional - the profiles look right without it. KC Reset All sets grain back to 0 (delete the mask in the Masking panel). Named KC Grain before Release 2.4 (same internal ID). Grain layer.",
    GRAIN_TIERS["KC Grain 24MP"][2])}
# 1.29: GLOW layer (LrC 16). Off = amount 0; other values inert at amount 0.
GLOW = {"Glow": "0", "GlowRange": "50", "GlowSpread": "50", "GlowWarmth": "0", "GlowStyle": "0", "GlowDirection": "0", "GlowDirectionalSoftness": "50"}
LOCAL0 = ["LocalExposure2012", "LocalContrast2012", "LocalHighlights2012", "LocalShadows2012", "LocalWhites2012",
          "LocalBlacks2012", "LocalClarity2012", "LocalTexture", "LocalDehaze", "LocalSaturation",
          "LocalTemperature", "LocalTint", "LocalSharpness", "LocalLuminanceNoise", "LocalMoire", "LocalDefringe"]
def range_mask_xml(name, lumrange, grain):
    """Luminance Range mask copied from a Lightroom-saved 'Grain Mask Test' preset (LrC, Version 18.7) - only the name,
    sync IDs, LumRange and LocalGrain differ. Measured (grain mask tests 1-2): local grain adds to the global Amount in
    units of ~1.3 x slider (-10 on Amount 21 -> 0.38 of the grain; -50 -> none); LumRange works on ~sRGB lightness."""
    g = lambda t: hashlib.md5((name + t).encode()).hexdigest().upper()
    return f'''
   <crs:MaskGroupBasedCorrections>
    <rdf:Seq>
     <rdf:li>
      <rdf:Description
       crs:What="Correction"
       crs:CorrectionAmount="1"
       crs:CorrectionActive="true"
       crs:CorrectionName="Grain highlights"
       crs:CorrectionSyncID="{g('c')}"
       crs:LocalExposure="0"
       crs:LocalHue="0"
       crs:LocalSaturation="0"
       crs:LocalContrast="0"
       crs:LocalClarity="0"
       crs:LocalSharpness="0"
       crs:LocalBrightness="0"
       crs:LocalToningHue="240"
       crs:LocalToningSaturation="0"
       crs:LocalExposure2012="0"
       crs:LocalContrast2012="0"
       crs:LocalHighlights2012="0"
       crs:LocalShadows2012="0"
       crs:LocalWhites2012="0"
       crs:LocalBlacks2012="0"
       crs:LocalClarity2012="0"
       crs:LocalDehaze="0"
       crs:LocalLuminanceNoise="0"
       crs:LocalMoire="0"
       crs:LocalDefringe="0"
       crs:LocalTemperature="0"
       crs:LocalTint="0"
       crs:LocalTexture="0"
       crs:LocalGrain="{grain}"
       crs:LocalCurveRefineSaturation="100">
      <crs:CorrectionMasks>
       <rdf:Seq>
        <rdf:li>
         <rdf:Description
          crs:What="Mask/RangeMask"
          crs:MaskActive="true"
          crs:MaskName="Luminance Range 1"
          crs:MaskBlendMode="0"
          crs:MaskInverted="false"
          crs:MaskSyncID="{g('m')}"
          crs:MaskValue="1">
         <crs:CorrectionRangeMask
          crs:Version="3"
          crs:Type="2"
          crs:Invert="false"
          crs:SampleType="0"
          crs:LumRange="{lumrange}"
          crs:LuminanceDepthSampleInfo="0 0.277344 0.498534"/>
         </rdf:Description>
        </rdf:li>
       </rdf:Seq>
      </crs:CorrectionMasks>
      </rdf:Description>
     </rdf:li>
    </rdf:Seq>
   </crs:MaskGroupBasedCorrections>'''
def mask_xml(name, local):
    local = dict(local); sync = local.pop("_sync", name); amount = local.pop("_amount", 1.0)
    g = lambda t: "{" + str(__import__("uuid").UUID(hashlib.md5((sync + t).encode()).hexdigest())).upper() + "}"
    vals = {k: 0.0 for k in LOCAL0}; vals.update(local)
    la = "\n".join(f'       crs:{k}="{v:.6f}"' for k, v in vals.items())
    # Gradient from Zero (y=-0.20) to Full (y=-0.10): both lines above the frame, so the whole frame lies
    # beyond the full line -> 100% effect everywhere (normalized image coordinates).
    return f'''
   <crs:MaskGroupBasedCorrections>
    <rdf:Seq>
     <rdf:li>
      <rdf:Description
       crs:What="Correction"
       crs:CorrectionAmount="{amount:.6f}"
       crs:CorrectionActive="true"
       crs:CorrectionName="{sync}"
       crs:CorrectionSyncID="{g('c')}"
{la}>
      <crs:CorrectionMasks>
       <rdf:Seq>
        <rdf:li
         crs:What="Mask/Gradient"
         crs:MaskActive="true"
         crs:MaskName="Full frame"
         crs:MaskBlendMode="0"
         crs:MaskInverted="false"
         crs:MaskSyncID="{g('m')}"
         crs:MaskValue="1.000000"
         crs:ZeroX="0.500000"
         crs:ZeroY="-0.200000"
         crs:FullX="0.500000"
         crs:FullY="-0.100000"/>
       </rdf:Seq>
      </crs:CorrectionMasks>
      </rdf:Description>
     </rdf:li>
    </rdf:Seq>
   </crs:MaskGroupBasedCorrections>'''   # 1.7: tone + lens merged into one slide layer
def layer(base, **kv):
    assert set(kv) <= set(base), set(kv) - set(base); return {**base, **kv}
P = {
  "KC Classic Slide": (G, "Kodachrome slide habit on top of the profile's measured tone: a third of a stop under (the common practice for dense, saturated slides - a shooting habit, not film data). No added sharpness: measured against Kodak's MTF curves, Kodachrome on a 35 mm frame holds less fine detail than a digital file, and Lightroom's Texture / Clarity / Sharpening cannot reproduce that without side effects (Release 2.3: Texture +10 / Clarity +5 removed). No extra highlight/shadow shaping: the profile's tone is measured. Slide layer.",
      layer(SLIDE, Exposure2012="-0.33")),
  "KC Old Lens": (G, "Old lens character: slight barrel distortion (-4) and gentle natural corner falloff (lens vignetting -15) in the Lens Corrections panel, plus a soft glow around bright areas (Effects > Glow, Diffusion 30, range 25: the veiling flare of an uncoated lens; needs Lightroom Classic 16), and slightly softer detail: Texture -5, Clarity 0 (5 softer than KC Classic Slide, which adds none since Release 2.3 - apply KC Old Lens after KC Classic Slide; it sets these two sliders rather than adjusting them). Lens character, not Kodachrome data: the amounts are a choice for a typical uncoated lens. KC Reset All undoes it.",
      {**layer(OPTIC, LensManualDistortionAmount="-4", VignetteAmount="-15"), **layer(GLOW, Glow="30", GlowRange="25", GlowSpread="75"), "Texture": "-5", "Clarity2012": "0"}),
  # 1.33: **GRAIN_TIERS removed (no grain presets); GRAIN stays in KC Reset All and the recipes (they set grain to 0)
  **GRAIN_ONE,   # 1.34: one grain preset (24 MP settings)
  "KC Projector Fading 20 min": (G, "Projector fading: a Kodachrome slide after about 20 minutes of total projection - Wilhelm's limit of acceptable change for critical viewing (Wilhelm 1993, ch. 6, Table 6.3). The magenta dye fades first and most in the lightest areas, so light tones turn slightly green, pale skies lean teal and light skin turns a little yellow-green, while shadows barely change; the slide also gets a little lighter. The fading is close to linear in projection time and Amount scales every setting in proportion, so Amount sets the time: Amount = minutes / 20 x 100 - 50 = about 10 minutes (where the change starts to show side by side), 150 = about 30, 200 = about 40. Settings fitted to Wilhelm's numbers with test exports of a raw photo through 1956-2010 KC Slide. Color Grading, which Lightroom applies after the profile. Optional: the profiles show unfaded slides. KC Reset All undoes it.",
      layer(FADE, SplitToningHighlightHue="97", SplitToningHighlightSaturation="11", ColorGradeGlobalHue="97", ColorGradeGlobalSat="4",
            ColorGradeHighlightLum="+15", ColorGradeGlobalLum="+9", ColorGradeMidtoneLum="-1")),
  "KC Reset All": (G, "Everything any KC preset (any version) has set, back to default: grain, glow, lens distortion and lens vignetting, post-crop vignette (KC Edge Burn), exposure, highlights, shadows, whites, blacks, texture, clarity, dehaze, tone curve, saturation, vibrance, HSL used, color grading (KC Projected and older highlight grades). Also clears your own edits to these sliders. It cannot remove masks: delete a KC Grain 35mm, KC Fill Flash or KC Film Sharpness K25 / K64 mask in the Masking panel. Profile and white balance untouched.", {**SLIDE, **PRINT, **FADE, **OPTIC, **GRAIN, **GLOW, **VIGNETTE}),
  "KC Gallery Print": (GP, "Exhibition print from a Kodachrome slide: a generic gallery-print look, not one specific material. Deep but open blacks, firm mid-tones, a gentle shoulder, neutral paper white; colors as the slide apart from a slight saturation lift (a judgment). Tone curve fitted to scans of 203 museum prints (161 dye transfers, 42 Cibachromes), so it includes how museums photograph prints. Ilford's published figures for Ilfochrome point to a print closer to the slide than this. Print layer.",
      layer(PRINT, ToneCurveName2012="Custom", _curve=[(0, 11), (16, 16), (32, 28), (64, 54), (96, 89), (128, 133), (160, 174), (192, 204), (224, 225), (240, 240), (255, 249)],
            Saturation="+5")),
  "KC Type R Print": (GP, "Type R: direct reversal color print from the slide on chromogenic (Ektachrome-type) paper, the standard lab print from slides from 1954. Contrasty like a straight Cibachrome but shorter Dmax (~2.2) and ordinary color-print dyes: slightly orange yellow that muddies greens. Curve from print_model.py (gamma 1.2); the color tweaks are a judgment. Print layer.",
      layer(PRINT, ToneCurveName2012="Custom", _curve=[(0, 37), (16, 37), (32, 38), (64, 55), (96, 91), (128, 128), (160, 165), (192, 202), (224, 229), (240, 245), (255, 255)],
            Saturation="+2", HueAdjustmentYellow="-6", SaturationAdjustmentGreen="-8")),
  "KC Internegative Print": (GP, "Drugstore/lab C-print from a slide via an internegative: low contrast (gamma ~0.85), muddy lifted shadows, dull highlights, muted color, orange-leaning yellow muddying greens (color tweaks a judgment). Curve hand-set around print_model.py gamma 0.85 (the model can't hold mid-gray and paper white together at that gamma). Print layer.",
      layer(PRINT, ToneCurveName2012="Custom", _curve=[(0, 43), (32, 56), (64, 79), (96, 112), (128, 141), (160, 170), (192, 198), (224, 219), (255, 239)],
            Saturation="-12", HueAdjustmentYellow="-6", SaturationAdjustmentGreen="-10")),
  # 1.41: KC Edge Burn - TMax100 Edge Burn's setting (tmax100/extras.py BURN), for the prints
  "KC Edge Burn": (GP, "Darkroom edge burning for a print: edges and corners a little darker, following the crop (Post-Crop Vignette, Color Priority, so hues hold), as printers gave a print's borders extra exposure to hold the eye in the frame. The same setting as TMax100 Edge Burn and G200 Edge Burn. A printing technique and a matter of taste, not film data; use the Amount slider. Replaces your post-crop vignette; KC Reset Print undoes it. Print layer.",
      layer(VIGNETTE, PostCropVignetteAmount="-15", PostCropVignetteMidpoint="+30", PostCropVignetteFeather="+80", PostCropVignetteStyle="+2")),
  "KC Reset Print": (GP, "Print layer back to default: tone curve Linear, Saturation, Vibrance, HSL used, post-crop vignette (KC Edge Burn). Also clears your own edits to these. Profile untouched.", {**PRINT, **VIGNETTE}),
}
# 1.39 (Release 2.3): presets and recipes whose settings changed keep their 2.1.1 internal IDs, so Lightroom replaces them on
# import instead of adding a second copy (the ID is otherwise the MD5 of name + settings).
PIN_UUID = {"KC Classic Slide": "109A5C4DED1FBE6E68A93514C1EA260A", "KC Old Lens": "13A91E96C9934BA8926663D4CC684D41",
            "KC 1940s Slide": "5915C55B98E3D5BD32977507A667AE58", "KC 1950s Slide": "8E880447CFB15BFC92B5FA93013B5F17",
            "KC 1955-1973 Slide": "10314C9E0EB6838F02CBC2ACC20ACD02", "KC 1974-2010 K25 Slide": "87E228C54078F7408731B9A14978823D",
            "KC 1974-2010 K64 Slide": "ABFE5EA4ED6D8E29DAEFEF70B2F6D460",
            "KC Reset All": "04C01F33CAAC6505D6F9936F75EC594C", "KC Reset Print": "8CD5848629DF36856C7EB0DA9E55B5E5"}   # 1.41: settings gained the vignette
for name, (grp, desc, s) in P.items():
    ks = set(s) - {"_mask", "_rangemask"}
    assert len(name) <= 30 and ks in (set(SLIDE), set(PRINT), set(OPTIC), set(GRAIN), set(SLIDE) | set(PRINT) | set(OPTIC), set(SLIDE) | set(PRINT) | set(OPTIC) | set(GRAIN), set(OPTIC) | set(GLOW), set(OPTIC) | set(GLOW) | {'Texture', 'Clarity2012'}, set(SLIDE) | set(PRINT) | set(OPTIC) | set(GRAIN) | set(GLOW), set(SLIDE) | set(PRINT) | set(FADE) | set(OPTIC) | set(GRAIN) | set(GLOW), set(FADE),
                                      set(VIGNETTE), set(PRINT) | set(VIGNETTE), set(SLIDE) | set(PRINT) | set(FADE) | set(OPTIC) | set(GRAIN) | set(GLOW) | set(VIGNETTE)), name   # 1.31: recipes keep the first, Reset All the second
    assert len(name) <= 30
    uuid = PIN_UUID.get(name) or hashlib.md5((name + repr(sorted(s.items()))).encode()).hexdigest().upper()
    s = dict(s); curve = s.pop("_curve", None); mk = s.pop("_mask", None); rm = s.pop("_rangemask", None)
    seq_mask = mask_xml(name, mk) if mk else range_mask_xml(name, *rm) if rm else ""
    # 1.17: a range mask needs the process/version context Lightroom wrote in its own saved preset; without it Lightroom
    # applied the mask to the whole frame (export 3: grain 0.43x in every tone = 21 - 1.3x9 everywhere).
    ver = '18.7"\n   crs:CompatibleVersion="251920384"\n   crs:ProcessVersion="15.4' if rm else "15.0"
    if "Glow" in s:   # 1.29: Glow keys -> the header of a LrC 16-saved preset (with ProcessVersion 15.4 too when a range mask is present)
        ver = '19.0"\n   crs:CompatibleVersion="302383104' + ('"\n   crs:ProcessVersion="15.4' if rm else "")
    attrs = "\n".join(f'   crs:{k}="{v}"' for k, v in s.items())
    seq = "" if not curve else ("\n   <crs:ToneCurvePV2012>\n    <rdf:Seq>\n" + "".join(f"     <rdf:li>{a}, {b}</rdf:li>\n" for a, b in curve) + "    </rdf:Seq>\n   </crs:ToneCurvePV2012>")
    x = f'''<x:xmpmeta xmlns:x="adobe:ns:meta/" x:xmptk="{LABEL}">
 <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
  <rdf:Description rdf:about=""
    xmlns:crs="http://ns.adobe.com/camera-raw-settings/1.0/"
   crs:PresetType="Normal"
   crs:Cluster=""
   crs:UUID="{uuid}"
   crs:SupportsAmount="{'False' if name in RESETS else 'True'}"
   crs:SupportsColor="True"
   crs:SupportsMonochrome="True"
   crs:SupportsHighDynamicRange="True"
   crs:SupportsNormalDynamicRange="True"
   crs:SupportsSceneReferred="True"
   crs:SupportsOutputReferred="True"
   crs:CameraModelRestriction=""
   crs:Copyright=""
   crs:ContactInfo=""
   crs:Version="{ver}"
{attrs}
   crs:HasSettings="True">
   <crs:Name>
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{name}</rdf:li>
    </rdf:Alt>
   </crs:Name>
   <crs:Group>
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{grp}</rdf:li>
    </rdf:Alt>
   </crs:Group>
   <crs:Description>
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{desc} Version {RELEASE}.</rdf:li>
    </rdf:Alt>
   </crs:Description>{seq}{seq_mask}
  </rdf:Description>
 </rdf:RDF>
</x:xmpmeta>
'''
    ET.fromstring(x)
    (out / f"{name.replace(' ', '_')}.xmp").write_text(x, encoding="utf-8", newline="\n")
    print(f"{len(name):2} {name:20} {s}")

# 1.18 (2026-11-07): presets with a range mask are written as an exact copy of a Lightroom-saved preset
# (data/lrc_grain_mask_template.xmp) with only name, group, description, UUID, sync IDs, grain values, LumRange and
# LocalGrain replaced. 1.16/1.17 (own header) made Lightroom apply the mask to the whole frame; the template worked (test 2).
import re as _re
def _from_template(name, grp, desc, st, rm):
    t = (Path(__file__).parent / "data/lrc_grain_mask_template.xmp").read_text(encoding="utf-8")
    h = lambda k: hashlib.md5((LEGACY_UUID_NAME.get(name, name) + k + "1.18").encode()).hexdigest().upper()   # 1.31: 24 MP tiers keep the old IDs
    t = _re.sub(r'crs:UUID="[0-9A-F]{32}"', f'crs:UUID="{h("u")}"', t, count=1)
    for k in ("GrainAmount", "GrainSize", "GrainFrequency"): t = _re.sub(rf'crs:{k}="[^"]*"', f'crs:{k}="{st[k]}"', t)
    t = t.replace('<rdf:li xml:lang="x-default">Grain Mask Test</rdf:li>', f'<rdf:li xml:lang="x-default">{name}</rdf:li>')
    t = t.replace('<crs:Group>\n    <rdf:Alt>\n     <rdf:li xml:lang="x-default"/>', f'<crs:Group>\n    <rdf:Alt>\n     <rdf:li xml:lang="x-default">{grp}</rdf:li>')
    t = t.replace('<crs:Description>\n    <rdf:Alt>\n     <rdf:li xml:lang="x-default"/>', f'<crs:Description>\n    <rdf:Alt>\n     <rdf:li xml:lang="x-default">{desc} Version {RELEASE}.</rdf:li>')
    t = t.replace('crs:CorrectionName="Mask 1"', 'crs:CorrectionName="Grain highlights"')   # 1.35: named by role, as the other films' grain masks
    for line in ('   crs:PostCropVignetteAmount="0"\n', '   crs:OverrideLookVignette="False"\n'):   # 1.35: grain must not clear the user's vignette
        assert t.count(line) == 1, line; t = t.replace(line, "")
    t = t.replace('crs:CorrectionSyncID="59A9B8DA4C3A6242A8623B83E3F3B95B"', f'crs:CorrectionSyncID="{h("c")}"').replace('crs:MaskSyncID="044B815D9B6AE346A061A794877F2C2B"', f'crs:MaskSyncID="{h("m")}"')
    t = t.replace('crs:LocalGrain="-0.5"', f'crs:LocalGrain="{rm[1]}"').replace('crs:LumRange="0.000000 0.000000 0.638298 0.638298"', f'crs:LumRange="{rm[0]}"')
    ET.fromstring(t); return t
for _n, (_g, _d, _s) in P.items():
    if isinstance(_s, dict) and "_rangemask" in _s and set(_s) - {"_rangemask"} == set(GRAIN):
        (out / f"{_n.replace(' ', '_')}.xmp").write_text(_from_template(_n, _g, _d, _s, _s["_rangemask"]), encoding="utf-8", newline="\n")
        print("template-built", _n)

# 1.35 (2026-12-05): KC Fill Flash. Mark made the preset in Lightroom Classic (KC_Flash_Photography.xmp, kept unchanged as
# data/lrc_fill_flash_template.xmp): a Depth Range mask (nearest ~47 % of each photo's depth, fading out by ~72 %) intersected with a
# large feathered radial (Lightroom stores Intersect as Subtract + Invert: MaskBlendMode 1, MaskInverted true). Reviewed and tested
# with Mark (test 0.1, 0.2): his Exposure +1.00 at mask Amount 133 (stored 0.25 = EV / 4 - confirmed by Mark's slider readout of
# test 0.1) and a warm Temperature +20 became: light model of added light - Exposure = log2(1 + 2^-u) for a flash u stops under the
# ambient light (the gain where the ambient light already falls) plus a local Shadows lift for the shaded parts, which added light
# raises most; no color shift (flash on daylight film is neutral). Mark chose u = 0.5 of 1.5 / 1.0 / 0.5 ("the .5 fill flash looks
# best"; 0.1's u = 2 was "overly subtle"): Exposure +0.77, Shadows +85 (Shadows judged by eye, not measured). Radial centered
# and inside the frame (FILL_RADIAL; Mark's reached past every edge, centered at x 0.46). Amount 100.
FILL_U, FILL_EXP, FILL_SHADOWS = 0.5, 0.77, 85
FILL_RADIAL = (0.02, 0.02, 0.98, 0.98)   # Top, Left, Bottom, Right: Mark (2026-12-05): "the radial gradient is also a little too large-- the
# outer handles should sit within the frame when possible" - his ellipse reached past every edge; now 2 % inside each edge
assert abs(__import__("math").log2(1 + 2 ** -FILL_U) - FILL_EXP) < 0.005
FILL_DESC = ("Fill flash: light added to near subjects, falling off toward the frame edges, like an on-camera flash about half a stop "
             "under the ambient light. Exposure +0.77 is what that light adds where the sun already falls; Shadows +85 lifts the shaded "
             "parts of the subject more, as added light does. No color change: flash on daylight film is neutral. A photo technique, not "
             "film data; strength chosen in test photos. The mask intersects Depth Range (the nearest part of each photo's depth, so on a "
             "scene with no near subject the foreground gets the light) with a large radial; needs a recent Lightroom "
             "with Depth Range masking (made in Lightroom Classic 16). Flash power: the Fill flash mask's Amount slider in the Masking panel (lower for a weaker flash, higher for a stronger one). A starting point: move or rotate the radial, change the depth mask's feathering or widen the radial's feather to suit each photo. To remove it, delete the Fill flash mask in the Masking panel.")
def fill_flash_xmp(name, grp, desc, key):
    """Mark's Lightroom-saved preset with only name, group, description, IDs, mask Amount, local Exposure / Shadows / Temperature and
    the radial's Left / Right replaced (each replacement must match exactly once)."""
    t = (Path(__file__).parent / "data/lrc_fill_flash_template.xmp").read_text(encoding="utf-8")
    h = lambda k: hashlib.md5((key + k + "fill 1.0").encode()).hexdigest().upper()
    for a, b in [('crs:UUID="B2430C73F5DB0A44883A7A46F3239345"', f'crs:UUID="{h("u")}"'),
                 ('crs:CorrectionSyncID="B96D569CACD9334FB02B52621499E7BB"', f'crs:CorrectionSyncID="{h("c")}"'),
                 ('crs:MaskSyncID="0D4EF552D075C349ADE321FFE45EB3E9"', f'crs:MaskSyncID="{h("d")}"'),
                 ('crs:MaskSyncID="B38575C835E91B40A73D12F5A7A57757"', f'crs:MaskSyncID="{h("r")}"'),
                 ('>KC Flash Photography<', f'>{name}<'), ('>Kodachrome (KC)<', f'>{grp}<'),
                 ('crs:CorrectionAmount="1.33"', 'crs:CorrectionAmount="1"'),
                 ('crs:CorrectionName="Flash Photography"', 'crs:CorrectionName="Fill flash"'),   # 1.41: sentence case
                 ('crs:LocalExposure2012="0.25"', f'crs:LocalExposure2012="{FILL_EXP / 4:.6f}"'),
                 ('crs:LocalShadows2012="0"', f'crs:LocalShadows2012="{FILL_SHADOWS / 100:.2f}"'),
                 ('crs:LocalTemperature="0.2"', 'crs:LocalTemperature="0"'),
                 ('crs:Top="-0.049021"', f'crs:Top="{FILL_RADIAL[0]:.6f}"'), ('crs:Left="-0.183945"', f'crs:Left="{FILL_RADIAL[1]:.6f}"'),
                 ('crs:Bottom="1.031279"', f'crs:Bottom="{FILL_RADIAL[2]:.6f}"'), ('crs:Right="1.106377"', f'crs:Right="{FILL_RADIAL[3]:.6f}"'),
                 ('<crs:Description>\n    <rdf:Alt>\n     <rdf:li xml:lang="x-default"/>',
                  f'<crs:Description>\n    <rdf:Alt>\n     <rdf:li xml:lang="x-default">{desc} Version {RELEASE}.</rdf:li>')]:
        assert t.count(a) == 1, a; t = t.replace(a, b)
    ET.fromstring(t); return t

# 1.40 (2026-12-12): KC Film Sharpness - see the docstring. FS_SHARP = the mask's Sharpness / 100 (Lightroom stores -51 as -0.51).
FS_KEY, FS_SHARP = "KC Film Sharpness fs 1.0", -0.51   # FS_KEY: the mask's sync IDs and K64's preset UUID (1.40's KC Film Sharpness)
FS_TEXTURE = {"25": "+35", "64": "+7"}                 # 1.44: each film's Texture with the mask (= make_recipes FS_TEXTURE)
FS_LIFT = {"25": "about 26-38 %", "64": "about 13-22 %"}
def FS_DESC(film):
    return (f"Kodachrome {film}'s sharpness on a 35 mm frame, from Kodak's MTF data (E-55): removes Lightroom's digital sharpening "
            f"and softens the finest detail slightly, as the film did (a mask over every tone with Sharpness -51), and sets Texture "
            f"{FS_TEXTURE[film]} for the film's lift in medium detail ({FS_LIFT[film]} above a digital file, from development edge effects). "
            "Made for files of about 24 MP: Lightroom's blur is a fixed number of pixels, so set the mask's Sharpness to -50 for files "
            "up to about 16 MP and -52 for about 42 MP (Masking panel). Texture is set, not added - it replaces your Texture. No "
            "sharpness data exist for earlier Kodachrome. Optional - the profiles look right without it. The K25 / K64 slide recipes "
            "and the other film's preset use the same mask; applying another does not add a second one. To remove it, delete the "
            "Film sharpness mask in the Masking panel.")
FS_PRESETS = {"25": "KC Film Sharpness K25", "64": "KC Film Sharpness K64"}
def film_sharpness_xmp(name, grp, desc, texture=None, ukey=""):
    """The Lightroom-saved grain-mask template with grain removed, the mask over every tone (LumRange 0-1), LocalSharpness
    FS_SHARP, LocalGrain 0, the correction named "Film sharpness" and fixed IDs (each replacement must match exactly once)."""
    t = (Path(__file__).parent / "data/lrc_grain_mask_template.xmp").read_text(encoding="utf-8")
    h = lambda k: hashlib.md5((FS_KEY + k).encode()).hexdigest().upper()
    t = _re.sub(r'crs:UUID="[0-9A-F]{32}"', f'crs:UUID="{h("u" + ukey)}"', t, count=1)   # 1.44: ukey "" = 1.40's ID (K64)
    if texture is not None:   # 1.44: the film's Texture, a global setting beside the mask
        a = '   crs:ProcessVersion="15.4"\n'; assert t.count(a) == 1; t = t.replace(a, a + f'   crs:Texture="{texture}"\n')
    for a, b in [('   crs:GrainAmount="21"\n   crs:GrainSize="14"\n   crs:GrainFrequency="50"\n   crs:PostCropVignetteAmount="0"\n', ''),
                 ('   crs:OverrideLookVignette="False"\n', ''),
                 ('<rdf:li xml:lang="x-default">Grain Mask Test</rdf:li>', f'<rdf:li xml:lang="x-default">{name}</rdf:li>'),
                 ('<crs:Group>\n    <rdf:Alt>\n     <rdf:li xml:lang="x-default"/>', f'<crs:Group>\n    <rdf:Alt>\n     <rdf:li xml:lang="x-default">{grp}</rdf:li>'),
                 ('<crs:Description>\n    <rdf:Alt>\n     <rdf:li xml:lang="x-default"/>', f'<crs:Description>\n    <rdf:Alt>\n     <rdf:li xml:lang="x-default">{desc} Version {RELEASE}.</rdf:li>'),
                 ('crs:CorrectionName="Mask 1"', 'crs:CorrectionName="Film sharpness"'),
                 ('crs:CorrectionSyncID="59A9B8DA4C3A6242A8623B83E3F3B95B"', f'crs:CorrectionSyncID="{h("c")}"'),
                 ('crs:MaskSyncID="044B815D9B6AE346A061A794877F2C2B"', f'crs:MaskSyncID="{h("m")}"'),
                 ('crs:LocalSharpness="0"', f'crs:LocalSharpness="{FS_SHARP:.2f}"'),
                 ('crs:LocalGrain="-0.5"', 'crs:LocalGrain="0"'),
                 ('crs:LumRange="0.000000 0.000000 0.638298 0.638298"', 'crs:LumRange="0.000000 0.000000 1.000000 1.000000"')]:
        assert t.count(a) == 1, a; t = t.replace(a, b)
    assert "GrainAmount" not in t and "PostCropVignette" not in t
    ET.fromstring(t); return t
def film_sharpness_correction():
    """The mask's correction (<rdf:li> ... </rdf:li> inside MaskGroupBasedCorrections) - the recipes insert this exact text."""
    m = _re.search(r"<crs:MaskGroupBasedCorrections>\n    <rdf:Seq>\n(     <rdf:li>.*?\n     </rdf:li>)\n    </rdf:Seq>", film_sharpness_xmp(FS_PRESETS["64"], G, FS_DESC("64")), _re.S)
    return m.group(1)
if __name__ != "recipes":   # make_recipes.py execs this file's preset loop and everything after it (as __name__ "recipes")
    (out / "KC_Fill_Flash.xmp").write_text(fill_flash_xmp("KC Fill Flash", G, FILL_DESC, "KC Fill Flash"), encoding="utf-8", newline="\n")
    print("template-built KC Fill Flash")
    for _f, _n in FS_PRESETS.items():   # 1.44: one per film (1.40-1.43: KC Film Sharpness, mask only)
        (out / f"{_n.replace(' ', '_')}.xmp").write_text(film_sharpness_xmp(_n, G, FS_DESC(_f), FS_TEXTURE[_f], "" if _f == "64" else " K25"),
                                                        encoding="utf-8", newline="\n")
        print("template-built", _n)
