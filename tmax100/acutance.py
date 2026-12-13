#!/usr/bin/env python3
"""1.2 (2026-12-13, preset naming normalized across films; Mark: "TMax sharpness for AA and non-AA cameras"): the preset is
"TMax100 Film Sharpness" (was "TMax100 Acutance"; same internal ID, uuid5 key "tmax-acutance:TMax100 Acutance") in file
TMax100_Film_Sharpness.xmp, the setting for cameras WITH an anti-aliasing filter: Texture +15 plus Lightroom's raw default
Sharpening 40 / 1.0 / 25, so one click is complete (cameras without an AA filter: TMax100 Film Sharpness No-AA, extras.py).
No Amount slider, as G200 Film Sharpness (a slider would also scale the sharpening). 1.0 kept as old/acutance_1_0.py.
1.0 (2026-12-05): description ends "Version <version>." (was "v<version>"); 0.18.0 kept as old/acutance_0_18_0.py.
Acutance preset (v0.12.0): T-MAX 100's development edge effect as a global Texture setting.

Kodak F-4016 MTF (data/tmax100_mtf.csv) shows +4% at 2.5 c/mm rising to +13% at 10-25 c/mm.
Lightroom Texture measured (grain/acutance_measured.npy): pixel-fixed broad boost, linear-scaled from
Texture +50. Least-squares over the film's boost region gives +13.5 (12 MP), +15.2 (24 MP), +16.1 (42 MP),
max error 3-4%; the spread is ~1% of detail contrast, so ONE preset at +15 (Mark: no indistinguishable
variants). Global setting, no mask (Mark). Fine-detail softening is left to the camera's lens/sensor:
a blur mask would also cancel the raw file's capture sharpening.
"""
import os, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURE = 15
NAME, GROUP = "TMax100 Film Sharpness", "TMax 100"   # shared preset group with grain since 0.14.0; 1.2: was "TMax100 Acutance"
ID_KEY = "TMax100 Acutance"   # 1.2: internal ID kept from the Acutance preset
FILE = "TMax100_Film_Sharpness.xmp"
SHARPEN = dict(Sharpness=40, SharpenRadius="+1.0", SharpenDetail=25)   # Lightroom's raw default (AA cameras: within 1 % of the best)

def write(path, version):
    pid = uuid.uuid5(uuid.NAMESPACE_URL, "tmax-acutance:" + ID_KEY).hex.upper()
    desc = (f"T-MAX 100's sharpness for cameras WITH an anti-aliasing filter: the film's edge effect (Kodak's MTF shows up to "
            f"+13% response for medium-fine detail) as global Texture +{TEXTURE}, with Lightroom's raw default Sharpening "
            f"40 / 1.0 / 25, which with an AA filter is already within about 1% of Kodak's fine detail. Cameras without an AA "
            f"filter: use TMax100 Film Sharpness No-AA instead. Works at any resolution. Replaces your Texture and Sharpening "
            f"Amount, Radius and Detail; Masking is left alone. Optional - the profiles look right without it. Version {version}.")
    x = f'''<x:xmpmeta xmlns:x="adobe:ns:meta/" x:xmptk="Adobe XMP Core 7.0-c000 1.000000, 0000/00/00-00:00:00        ">
 <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
  <rdf:Description rdf:about=""
    xmlns:crs="http://ns.adobe.com/camera-raw-settings/1.0/"
   crs:PresetType="Normal"
   crs:Cluster=""
   crs:UUID="{pid}"
   crs:SupportsAmount2="False"
   crs:SupportsAmount="False"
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
   crs:Texture="+{TEXTURE}"
   crs:Sharpness="{SHARPEN['Sharpness']}"
   crs:SharpenRadius="{SHARPEN['SharpenRadius']}"
   crs:SharpenDetail="{SHARPEN['SharpenDetail']}"
   crs:HasSettings="True">
   <crs:Name>
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{NAME}</rdf:li>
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
     <rdf:li xml:lang="x-default">{desc}</rdf:li>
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
    write(os.path.join(HERE, "presets", FILE), VERSION)
    print(os.path.join("presets", FILE))
