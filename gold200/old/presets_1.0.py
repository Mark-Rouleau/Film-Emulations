"""presets.py - Gold 200 grain presets (written into release/Presets/ by build.py).

What is data and what is a choice (Mark, 2026-11-26: "3 for now is what is most practical"):
  * Data - relative grain. Kodak E-7022 gives Gold 200's Print Grain Index (PGI) at 4x6 in.: 44 from 35 mm (4.4x),
    33 from 120 (2.6x). Kodak E-58 (2000): perceived graininess follows the logarithm of granularity, 2 PGI units = one
    just-noticeable difference; Kodak patent US 5,629,769: a 6 % change in granularity = 2 grain-index units. So 120's
    11 units less = granularity x 1.06 ** (-11 / 2) = x0.726 of 35 mm's. Lightroom's Grain Amount scales linearly with
    granularity (Kodachrome's measurement, kodachrome/src/make_presets.py 1.14), so Amount scales the same way.
  * Data - file-size tiers: T-MAX's measurement of Lightroom (tmax100/grain/mp_grain_measured.json): at the same viewing
    size a setting looks x1.36 stronger at 12 MP and x0.84 at 42 MP than at 24 MP -> Amount x0.7328 / x1.1905.
  * CHOICE - the absolute level. Kodak publishes no rms granularity for Gold 200 and the PGI cannot be converted without
    the paid ANSI/I3A IT2.37 method, so 35 mm at 24 MP starts at the Kodachrome 64 grain measured in Lightroom
    (Amount 21, Size 14, Frequency 50: Kodak rms granularity 10, E-55). To be set by eye in testing (Mark).
  * Not modeled: grain size per format (Size stays 14), how grain varies with tone (Kodak gives no granularity curve for
    Gold, so no luminance mask), the color of dye-cloud grain (Lightroom grain is monochrome).

Revision history
  1.0  2026-11-26  first version (Gold 200 0.2.0).
"""
import hashlib, os
from xml.etree import ElementTree as ET

GROUP = "Gold 200"
ANCHOR = {"amount": 21, "size": 14, "frequency": 50}           # CHOICE: Kodachrome 64's measured Lightroom grain at 24 MP
PGI_4X6 = {"35mm": 44, "120": 33}                               # Kodak E-7022, 4x6 in. prints
STEP = 1.06 ** 0.5                                              # granularity ratio per PGI unit (6 % per 2 units)
TIERS = [("12MP", 0.7328, "files up to about 16 MP"), ("24MP", 1.0, "files of about 16-33 MP"),
         ("42MP", 1.1905, "files of about 33 MP and up")]
GRAIN_KEYS = ("GrainAmount", "GrainSize", "GrainFrequency")


def format_factor(fmt):
    return STEP ** (PGI_4X6[fmt] - PGI_4X6["35mm"])


def presets():
    """{name: (description, settings)}"""
    out = {}
    for fmt, label in (("35mm", "35 mm"), ("120", "120 (6x6)")):
        f = format_factor(fmt)
        for tier, k, rng in TIERS:
            amt = round(ANCHOR["amount"] * f * k)
            desc = (f"Gold 200 grain, {label} negative, for {rng} (Amount {amt}). Relative strengths from Kodak's data: "
                    f"Print Grain Index {PGI_4X6[fmt]} at 4x6 (Kodak E-7022)"
                    + (f", x{f:.3f} of 35 mm on Kodak's perceptual scale" if fmt != "35mm" else "")
                    + "; file-size factor measured in Lightroom. The overall level is a choice (Kodak publishes no rms "
                      "granularity for Gold 200): 35 mm at 24 MP equals the Kodachrome 64 grain. Even across tones. Grain layer.")
            out[f"G200 Grain {fmt} {tier}"] = (desc, {"GrainAmount": str(amt), "GrainSize": str(ANCHOR["size"]),
                                                      "GrainFrequency": str(ANCHOR["frequency"])})
    out["G200 Grain Off"] = ("Grain back to default (Amount 0). Also clears your own grain settings. Profile untouched.",
                             {"GrainAmount": "0", "GrainSize": "25", "GrainFrequency": "50"})
    return out


def write_preset(folder, name, desc, settings, version):
    assert len(name) <= 30 and set(settings) == set(GRAIN_KEYS), name
    uuid = hashlib.md5(("gold200-preset:" + name).encode()).hexdigest().upper()        # stable across versions
    attrs = "\n".join(f'   crs:{k}="{v}"' for k, v in settings.items())
    x = f'''<x:xmpmeta xmlns:x="adobe:ns:meta/" x:xmptk="gold200 presets.py {version}">
 <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
  <rdf:Description rdf:about=""
    xmlns:crs="http://ns.adobe.com/camera-raw-settings/1.0/"
   crs:PresetType="Normal"
   crs:Cluster=""
   crs:UUID="{uuid}"
   crs:SupportsAmount="True"
   crs:SupportsColor="True"
   crs:SupportsMonochrome="True"
   crs:SupportsHighDynamicRange="True"
   crs:SupportsNormalDynamicRange="True"
   crs:SupportsSceneReferred="True"
   crs:SupportsOutputReferred="True"
   crs:CameraModelRestriction=""
   crs:Copyright=""
   crs:ContactInfo=""
   crs:Version="15.0"
{attrs}
   crs:HasSettings="True">
   <crs:Name>
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{name}</rdf:li>
    </rdf:Alt>
   </crs:Name>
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
    ET.fromstring(x)
    with open(os.path.join(folder, name.replace(" ", "_") + ".xmp"), "w", newline="\n", encoding="utf-8") as f:
        f.write(x)
