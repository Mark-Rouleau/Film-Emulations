"""presets.py - Gold 200 grain presets (written into release/Presets/ by build.py).

Method (1.1, Mark 2026-11-27): Kodak's Print Grain Index (PGI) scale is anchored on a viewer's visibility threshold -
Kodak E-58: PGI 25 is "the approximate visual threshold for graininess", 2 units are one just-noticeable difference;
Kodak patent US 5,629,769: a 6 % change in granularity is 2 units. So grain that rates PGI p is 1.06 ** ((p - 25) / 2)
times the granularity that is just visible. Mark measured, in Lightroom, the Grain Amount at which grain just becomes
visible on a flat 24 MP middle-gray image at Fit (image 19 in. wide, viewed from 25 in.):
    Size 14: 60   Size 25: 50   Size 40: 40   Size 55: 35   Size 70: 28        (Frequency 50)
That view equals a print 19 x 14 / 25 = 10.6 in. wide at Kodak's 14 in. viewing distance: 7.5x for 35 mm (36 mm
long side), 4.8x for 120 (56 mm). Kodak E-7022's PGI for Gold 200, interpolated on log magnification:
    35 mm: 44 at 4.4x, 64 at 8.8x -> 59.4 at 7.5x -> 2.73 x threshold
    120:   33 at 2.6x, 44 at 4.4x, 64 at 8.8x -> 46.7 at 4.8x -> 1.88 x threshold
Lightroom's Grain Amount scales linearly with granularity (Kodachrome's measurement at Size 14,
kodachrome/src/make_presets.py 1.14) - assumed to hold at Size 70.
File-size tiers: T-MAX's measurement of Lightroom (tmax100/grain/mp_grain_measured.json), Amount x0.7328 at 12 MP and
x1.1905 at 42 MP (measured at Size 14; assumed to hold at Size 70).

Choices (no Kodak data): grain Size 70 - Kodak publishes no grain-clump size; Size 14 (Kodachrome's) cannot reach
Gold's grain within Lightroom's Amount limit of 100, Size 55 fails at 42 MP (Amount 114), Size 70 fits (91). The
reference view is Mark's full-screen view; smaller views show less grain, as smaller prints of real film do. Not
modeled: grain varying with tone (Kodak gives no granularity curve for Gold), colored dye-cloud grain (Lightroom grain is
monochrome), different clump size for 120 (same Size; the Amount carries the difference).

Revision history
  1.0  2026-11-26  first version (Gold 200 0.2.0): level anchored on Kodachrome 64's grain (Amount 21, Size 14) - too
                   weak (Mark: Gold's grain is "pretty visible at standard viewing distances. These, not so much").
                   Kept as old/presets_1.0.py.
  1.1  2026-11-27  level from Mark's visibility thresholds and Kodak's PGI scale; Size 70 (Gold 200 0.3.0).
"""
import hashlib, math, os
from xml.etree import ElementTree as ET

GROUP = "Gold 200"
THRESHOLDS = {14: 60, 25: 50, 40: 40, 55: 35, 70: 28}           # Mark, 2026-11-27: Amount at which grain is just visible
VIEW_WIDTH_IN, VIEW_DISTANCE_IN, KODAK_DISTANCE_IN = 19.0, 25.0, 14.0
SIZE, FREQUENCY = 70, 50                                        # CHOICE (see above)
PGI = {"35mm": (36.0, {4.4: 44, 8.8: 64}), "120": (56.0, {2.6: 33, 4.4: 44, 8.8: 64})}   # Kodak E-7022
TIERS = [("12MP", 0.7328, "files up to about 16 MP"), ("24MP", 1.0, "files of about 16-33 MP"),
         ("42MP", 1.1905, "files of about 33 MP and up")]
GRAIN_KEYS = ("GrainAmount", "GrainSize", "GrainFrequency")


def magnification(fmt):
    return VIEW_WIDTH_IN * KODAK_DISTANCE_IN / VIEW_DISTANCE_IN * 25.4 / PGI[fmt][0]


def pgi_at(fmt, m):
    tab = PGI[fmt][1]; ks = sorted(tab)
    lo = max([k for k in ks[:-1] if k <= m] or [ks[0]]); hi = ks[ks.index(lo) + 1]
    return tab[lo] + (tab[hi] - tab[lo]) * math.log(m / lo) / math.log(hi / lo)


def factor(fmt):
    """granularity of Gold at the reference view, in multiples of the just-visible granularity"""
    return 1.06 ** ((pgi_at(fmt, magnification(fmt)) - 25) / 2)


def presets():
    """{name: (description, settings)}"""
    out = {}
    for fmt, label in (("35mm", "35 mm"), ("120", "120 (6x6)")):
        f, p = factor(fmt), pgi_at(fmt, magnification(fmt))
        for tier, k, rng in TIERS:
            amt = round(THRESHOLDS[SIZE] * f * k)
            assert amt <= 100, (fmt, tier, amt)
            desc = (f"Gold 200 grain, {label} negative, for {rng} (Amount {amt}, Size {SIZE}). Strength from Kodak's Print "
                    f"Grain Index for Gold 200 (E-7022) at a full-screen view (like a {VIEW_WIDTH_IN * KODAK_DISTANCE_IN / VIEW_DISTANCE_IN:.1f} in. wide print "
                    f"at 14 in.): {p:.0f}, {f:.2f}x the grain that is just visible, set from a measured visibility threshold. "
                    "Grain size is a choice (Kodak gives none). Smaller views show less grain, as smaller prints do. Even "
                    "across tones. Grain layer.")
            out[f"G200 Grain {fmt} {tier}"] = (desc, {"GrainAmount": str(amt), "GrainSize": str(SIZE),
                                                      "GrainFrequency": str(FREQUENCY)})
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
