#!/usr/bin/env python3
"""0.19.0 (2026-12-05): description ends "Version <version>." (was "v<version>"); 0.18.0 kept as old/acutance_0_18_0.py.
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
NAME, GROUP = "TMax100 Acutance", "TMax 100"   # shared preset group with grain since 0.14.0
FILE = "tmax100_acutance.xmp"

def write(path, version):
    pid = uuid.uuid5(uuid.NAMESPACE_URL, "tmax-acutance:" + NAME).hex.upper()
    desc = (f"T-MAX 100 edge effect: Kodak MTF shows up to +13% response for medium-fine detail. Sets global "
            f"Texture to +{TEXTURE} (replaces the photo's Texture value). Works at any resolution. Version {version}.")
    x = f'''<x:xmpmeta xmlns:x="adobe:ns:meta/" x:xmptk="Adobe XMP Core 7.0-c000 1.000000, 0000/00/00-00:00:00        ">
 <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
  <rdf:Description rdf:about=""
    xmlns:crs="http://ns.adobe.com/camera-raw-settings/1.0/"
   crs:PresetType="Normal"
   crs:Cluster=""
   crs:UUID="{pid}"
   crs:SupportsAmount2="True"
   crs:SupportsAmount="True"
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
