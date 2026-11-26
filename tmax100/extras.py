#!/usr/bin/env python3
"""Extra presets (v0.15.0): darkroom edge burn and a reset. Both in the "TMax 100" preset group.

TMax100 Edge Burn - darkroom practice, not film data (taste, labeled as such). Printers commonly gave the
    print's edges and corners extra exposure to hold the eye in the frame. Lightroom Post-Crop Vignette,
    Color Priority style (darkens multiplicatively, like added print exposure; shadows near black barely
    change, light areas gray down most), follows the crop as burning does. Amount slider scales it.
TMax100 Reset - returns what the TMax 100 presets set to Lightroom defaults: Texture 0, Grain 0 (Size 25,
    Roughness 50), Post-Crop Vignette 0. It cannot delete masks: Lightroom presets only add masks, and a
    same-ID mask does not replace an existing one (tested in Mark's Kodachrome project: a second mask was
    added). Delete the two grain masks in the Masking panel. Leaves the profile and all other settings.
"""
import os, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
GROUP = "TMax 100"
BURN = dict(PostCropVignetteAmount=-15, PostCropVignetteMidpoint=30, PostCropVignetteFeather=80,
            PostCropVignetteRoundness=0, PostCropVignetteStyle=2, PostCropVignetteHighlightContrast=0)
RESET = dict(Texture=0, GrainAmount=0, GrainSize=25, GrainFrequency=50,
             PostCropVignetteAmount=0, PostCropVignetteMidpoint=50, PostCropVignetteFeather=50,
             PostCropVignetteRoundness=0, PostCropVignetteStyle=1, PostCropVignetteHighlightContrast=0)
PRESETS = [
    ("tmax100_edge_burn.xmp", "TMax100 Edge Burn", BURN, True,
     "Darkroom edge burning: edges and corners a little darker, following the crop (Post-Crop Vignette, "
     "Color Priority). A printing technique and a matter of taste, not film data; use the Amount slider."),
    ("tmax100_reset.xmp", "TMax100 Reset", RESET, False,
     "Sets Texture, Grain and Post-Crop Vignette back to Lightroom defaults. Presets cannot delete masks: "
     "remove the two grain masks in the Masking panel. Profile and other settings are left alone."),
]

def _fmt(v):
    return f"+{v}" if isinstance(v, int) and v > 0 else str(v)

def write(path, name, settings, amount, desc, version):
    pid = uuid.uuid5(uuid.NAMESPACE_URL, "tmax-extra:" + name).hex.upper()
    attrs = "\n".join(f'   crs:{k}="{_fmt(v)}"' for k, v in settings.items())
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
     <rdf:li xml:lang="x-default">{desc} v{version}</rdf:li>
    </rdf:Alt>
   </crs:Description>
  </rdf:Description>
 </rdf:RDF>
</x:xmpmeta>
'''
    with open(path, "w", newline="\n") as f:
        f.write(x)

if __name__ == "__main__":
    import sys
    sys.path.insert(0, HERE)
    from build import VERSION
    os.makedirs(os.path.join(HERE, "presets"), exist_ok=True)
    for fn, name, settings, amount, desc in PRESETS:
        write(os.path.join(HERE, "presets", fn), name, settings, "True" if amount else "False", desc, VERSION)
        print(os.path.join("presets", fn))
