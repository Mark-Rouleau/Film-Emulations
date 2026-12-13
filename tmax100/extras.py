#!/usr/bin/env python3
"""1.2 (2026-12-13, preset naming normalized across films; Mark: "yes"): TMax100 No-AA Sharpening becomes "TMax100 Film
Sharpness No-AA" and is complete on its own - Texture +15 (the edge effect, as TMax100 Film Sharpness) plus Sharpening
12 / 1.0 / 25 - so cameras without an anti-aliasing filter need one click instead of stacking it on the former Acutance
preset (Mark: "TMax sharpness for AA and non-AA cameras"); internal ID kept (key "tmax-extra:TMax100 No-AA Sharpening").
File names follow the display names (TMax100_<Name>.xmp; were tmax100_<name>.xmp). The fill-flash mask is named
"Fill flash" (sentence case, as every other mask). Reset unchanged in settings. 1.1 kept as old/extras_1_1.py.
Extra presets (v0.15.0; fill flash v1.0; no-AA sharpening v1.1, 1.0 kept as old/extras_1_0.py): darkroom edge burn, a reset and a fill flash. All in the "TMax 100"
preset group. (0.18.0's version kept as old/extras_0_18_0.py.) 1.0 also: descriptions end "Version <version>." (was
"v<version>"), as Gold 200's.

TMax100 Fill Flash (v1.0) - Mark's fill-flash preset, as KC Fill Flash (Kodachrome 2.1) and G200 Fill Flash (Gold 200
    1.0): a Depth Range mask (near subjects) intersected with a large radial whose handles sit inside the frame;
    Exposure +0.77 = log2(1 + 2^-0.5), the light a flash half a stop under the ambient adds where the sun already falls,
    plus Shadows +85 for the shaded parts (judged by eye); Temperature 0 (on these profiles, which run with Treatment
    Color, a temperature shift would act like a color filter). Mark chose 0.5 stop from tests at 2, 1.5, 1 and 0.5.
    A photo technique, not film data. Written as a copy of Mark's Lightroom-saved preset
    (data/lrc_fill_flash_template.xmp.txt - .txt so the source zip holds no importable .xmp) with only names, IDs, these values, the radial and the description replaced.

TMax100 Film Sharpness No-AA (1.2; "TMax100 No-AA Sharpening" in 1.1) - for cameras without an anti-aliasing filter: global Sharpening 12 / 1.0 / 25 instead of
    Lightroom's raw default 40 / 1.0 / 25; used with TMax100 Acutance (Texture +15). Fitted to Kodak's T-MAX 100 MTF
    (data/tmax100_mtf.csv) divided by a modeled sensor, Kodachrome 2.3's method; Lightroom's responses measured (T-MAX's
    Texture / Sharpening exports, Kodachrome's sharpening and mask exports). No AA, Sharpening 12: within x1.047 / 1.041 /
    1.017 / 1.036 (rms log) at 12 / 14.6 / 24 / 42 MP; default 40: x1.14-1.22. With an AA filter the default 40 is
    already within 1 % of the best. Global, no mask (Mark: whole-image settings are global). Masking left alone.
    Project note claude/tmax-film-sharpness.md; Mark: "ship it" (2026-12-12).
TMax100 Edge Burn - darkroom practice, not film data (taste, labeled as such). Printers commonly gave the
    print's edges and corners extra exposure to hold the eye in the frame. Lightroom Post-Crop Vignette,
    Color Priority style (darkens multiplicatively, like added print exposure; shadows near black barely
    change, light areas gray down most), follows the crop as burning does. Amount slider scales it.
TMax100 Reset - returns what the TMax 100 presets set to Lightroom defaults: Texture 0, Grain 0 (Size 25,
    Roughness 50), Post-Crop Vignette 0, Sharpening 40 / 1.0 / 25 (Lightroom's raw default; 1.1). It cannot delete masks: Lightroom presets only add masks, and a
    same-ID mask does not replace an existing one (tested in Mark's Kodachrome project: a second mask was
    added). Delete the two grain masks in the Masking panel. Leaves the profile and all other settings.
"""
import os, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
GROUP = "TMax 100"
BURN = dict(PostCropVignetteAmount=-15, PostCropVignetteMidpoint=30, PostCropVignetteFeather=80,
            PostCropVignetteRoundness=0, PostCropVignetteStyle=2, PostCropVignetteHighlightContrast=0)
NOAA = dict(Texture=15, Sharpness=12, SharpenRadius="+1.0", SharpenDetail=25)   # 1.2: Texture +15 included
RESET = dict(Texture=0, GrainAmount=0, GrainSize=25, GrainFrequency=50, Sharpness=40, SharpenRadius="+1.0", SharpenDetail=25,
             PostCropVignetteAmount=0, PostCropVignetteMidpoint=50, PostCropVignetteFeather=50,
             PostCropVignetteRoundness=0, PostCropVignetteStyle=1, PostCropVignetteHighlightContrast=0)
PRESETS = [   # (file, name, settings, Amount slider, description[, internal-ID key if not the name])
    ("TMax100_Edge_Burn.xmp", "TMax100 Edge Burn", BURN, True,
     "Darkroom edge burning: edges and corners a little darker, following the crop (Post-Crop Vignette, "
     "Color Priority). A printing technique and a matter of taste, not film data; use the Amount slider."),
    ("TMax100_Film_Sharpness_No-AA.xmp", "TMax100 Film Sharpness No-AA", NOAA, False,
     "T-MAX 100's sharpness for cameras WITHOUT an anti-aliasing filter: the film's edge effect as global Texture +15 "
     "(Kodak's MTF shows up to +13% response for medium-fine detail) and Sharpening 12 / 1.0 / 25 instead of Lightroom's "
     "raw default 40, so fine detail matches Kodak's T-MAX 100 MTF. Cameras with an AA filter: use TMax100 Film Sharpness "
     "instead. Replaces your Texture and Sharpening Amount, Radius and Detail; Masking is left alone. Optional - the "
     "profiles look right without it.", "TMax100 No-AA Sharpening"),
    ("TMax100_Reset.xmp", "TMax100 Reset", RESET, False,
     "Sets Texture, Grain, Post-Crop Vignette and Sharpening (raw default 40 / 1.0 / 25) back to Lightroom defaults. Presets cannot delete masks: "
     "remove the two grain masks and the Fill flash mask in the Masking panel. Profile and other settings are left alone."),
]

NO_PLUS = {"Sharpness", "SharpenDetail"}          # Lightroom writes these without a sign (1.1)
def _fmt(v, k=""):
    return f"+{v}" if isinstance(v, int) and v > 0 and k not in NO_PLUS else str(v)

def write(path, name, settings, amount, desc, version, id_key=None):
    pid = uuid.uuid5(uuid.NAMESPACE_URL, "tmax-extra:" + (id_key or name)).hex.upper()
    attrs = "\n".join(f'   crs:{k}="{_fmt(v, k)}"' for k, v in settings.items())
    x = f'''<x:xmpmeta xmlns:x="adobe:ns:meta/" x:xmptk="Adobe XMP Core 7.0-c000 1.000000, 0000/00/00-00:00:00        ">
 <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
  <rdf:Description rdf:about=""
    xmlns:crs="http://ns.adobe.com/camera-raw-settings/1.0/"
   crs:PresetType="Normal"
   crs:Cluster=""
   crs:UUID="{pid}"
   crs:SupportsAmount2="{amount}"
   crs:SupportsAmount="{amount}"
   crs:SupportsColor="True"
   crs:SupportsMonochrome="True"
   crs:SupportsHighDynamicRange="True"
   crs:SupportsNormalDynamicRange="True"
   crs:SupportsSceneReferred="True"
   crs:SupportsOutputReferred="True"
   crs:RequiresRGBTables="False"
   crs:ShowInPresets="True"
   crs:ShowInQuickActions="False"
   crs:CameraModelRestriction=""
   crs:Copyright=""
   crs:ContactInfo=""
   crs:Version="18.7"
{attrs}
   crs:HasSettings="True">
   <crs:Name>
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{name}</rdf:li>
    </rdf:Alt>
   </crs:Name>
   <crs:ShortName>
    <rdf:Alt>
     <rdf:li xml:lang="x-default"/>
    </rdf:Alt>
   </crs:ShortName>
   <crs:SortName>
    <rdf:Alt>
     <rdf:li xml:lang="x-default"/>
    </rdf:Alt>
   </crs:SortName>
   <crs:Group>
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{GROUP}</rdf:li>
    </rdf:Alt>
   </crs:Group>
   <crs:Description>
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{desc} Version {version}.</rdf:li>
    </rdf:Alt>
   </crs:Description>
  </rdf:Description>
 </rdf:RDF>
</x:xmpmeta>
'''
    with open(path, "w", newline="\n") as f:
        f.write(x)

FILL_FILE, FILL_NAME = "TMax100_Fill_Flash.xmp", "TMax100 Fill Flash"
FILL_U, FILL_EXP, FILL_SHADOWS = 0.5, 0.77, 85
FILL_RADIAL = (0.02, 0.02, 0.98, 0.98)   # Top, Left, Bottom, Right (Mark: "the outer handles should sit within the frame when possible")
FILL_DESC = ("Fill flash: light added to near subjects, falling off toward the frame edges, like an on-camera flash about half a "
             "stop under the ambient light. Exposure +0.77 is what that light adds where the sun already falls; Shadows +85 lifts "
             "the shaded parts of the subject more, as added light does. Temperature unchanged (it would act like a color filter "
             "on these profiles). A photo technique, not film data; strength chosen in test photos. The mask intersects Depth "
             "Range (the nearest part of each photo's depth, so on a scene with no near subject the foreground gets the light) "
             "with a large radial; needs a recent Lightroom with Depth Range masking (made in Lightroom Classic 16). "
             "Flash power: the Fill flash mask's Amount slider in the Masking panel (lower for a weaker flash, higher for a stronger one). A starting point: move or rotate the radial, change the depth mask's feathering or widen the radial's feather to suit each photo. To remove it, delete the Fill flash mask in the Masking panel.")

def fill_flash_xmp(version):
    with open(os.path.join(HERE, "data", "lrc_fill_flash_template.xmp.txt"), encoding="utf-8") as f:
        t = f.read()
    h = lambda k: uuid.uuid5(uuid.NAMESPACE_URL, "tmax-extra:" + FILL_NAME + k).hex.upper()
    for a, b in [('crs:UUID="B2430C73F5DB0A44883A7A46F3239345"', f'crs:UUID="{h("")}"'),
                 ('crs:CorrectionSyncID="B96D569CACD9334FB02B52621499E7BB"', f'crs:CorrectionSyncID="{h(":c")}"'),
                 ('crs:MaskSyncID="0D4EF552D075C349ADE321FFE45EB3E9"', f'crs:MaskSyncID="{h(":d")}"'),
                 ('crs:MaskSyncID="B38575C835E91B40A73D12F5A7A57757"', f'crs:MaskSyncID="{h(":r")}"'),
                 ('>KC Flash Photography<', f'>{FILL_NAME}<'), ('>Kodachrome (KC)<', f'>{GROUP}<'),
                 ('crs:CorrectionAmount="1.33"', 'crs:CorrectionAmount="1"'),
                 ('crs:CorrectionName="Flash Photography"', 'crs:CorrectionName="Fill flash"'),   # 1.2: sentence case
                 ('crs:LocalExposure2012="0.25"', f'crs:LocalExposure2012="{FILL_EXP / 4:.6f}"'),
                 ('crs:LocalShadows2012="0"', f'crs:LocalShadows2012="{FILL_SHADOWS / 100:.2f}"'),
                 ('crs:LocalTemperature="0.2"', 'crs:LocalTemperature="0"'),
                 ('crs:Top="-0.049021"', f'crs:Top="{FILL_RADIAL[0]:.6f}"'), ('crs:Left="-0.183945"', f'crs:Left="{FILL_RADIAL[1]:.6f}"'),
                 ('crs:Bottom="1.031279"', f'crs:Bottom="{FILL_RADIAL[2]:.6f}"'), ('crs:Right="1.106377"', f'crs:Right="{FILL_RADIAL[3]:.6f}"'),
                 ('<crs:Description>\n    <rdf:Alt>\n     <rdf:li xml:lang="x-default"/>',
                  f'<crs:Description>\n    <rdf:Alt>\n     <rdf:li xml:lang="x-default">{FILL_DESC} Version {version}.</rdf:li>')]:
        assert t.count(a) == 1, a
        t = t.replace(a, b)
    return t

if __name__ == "__main__":
    import sys
    sys.path.insert(0, HERE)
    from build import VERSION
    os.makedirs(os.path.join(HERE, "presets"), exist_ok=True)
    for fn, name, settings, amount, desc, *key in PRESETS:
        write(os.path.join(HERE, "presets", fn), name, settings, "True" if amount else "False", desc, VERSION, *key)
        print(os.path.join("presets", fn))
    with open(os.path.join(HERE, "presets", FILL_FILE), "w", newline="\n", encoding="utf-8") as f:   # 1.0
        f.write(fill_flash_xmp(VERSION))
    print(os.path.join("presets", FILL_FILE))
