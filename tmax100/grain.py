#!/usr/bin/env python3
"""1.2 (2026-12-13): file names follow the display names, TMax100_Grain_35mm.xmp / TMax100_Grain_120.xmp (were
tmax100_grain_all_35mm.xmp / _120.xmp), as every film's presets now are; settings, names and IDs unchanged. 1.0 kept as
old/grain_1_0.py.
Grain presets: Lightroom grain shaped by luminance-range masks so print graininess follows the film.
1.0 (2026-12-05, preset review with Mark): descriptions end "Version <VERSION>." (as Gold 200's; was "v<VERSION>") and say
the overall strength (PEAK_AMOUNT) is a choice; masks named by role, "Grain midtones" / "Grain highlights" (were
"Grain L* 60" / "Grain L* 95"), as Gold 200's. Settings and mask IDs unchanged. 0.18.0's file kept as old/grain_0_18_0.py.

Model (per development variant):
  print graininess(v_out) ~ |d v_out / d D_neg| * sigma_D(D_neg)
  sigma_D(D) = sigma_1 * sqrt(D / (1 + fog))      Selwyn/Nutting; sigma_1 from Kodak RMS 8 at net D 1.0
  v_out(D_neg) from tone.Tone (Kodak characteristic curve + grade-2 paper model).
Pushes: data-only (no extra development-clumping factor) - Mark's choice, 2026-11-08.
Variants are grouped into two presets (GRAIN_GROUPS) because within-group differences are invisible.

Lightroom behavior, measured on LR Classic 15.6 exports of grain/grain_test_target.tif
(plus a diagnostic preset, 2026-11-08):
  * a mask with b == c (no plateau) is applied to the whole image -> all masks use a plateau
  * masks add (two +0.2 masks == one +0.4 mask); trapezoid feathers roughly linear, ~1.5 L* offset
  * local grain ~1.25 x global per unit in the linear range; saturates near a combined ~100+
  * grain std is constant across output levels; std = 0.1692 * Amount (8-bit levels), linear in Amount
  * range masks read L* (0..1) of the image BEFORE the profile; LumRange = (a, b, c, d) trapezoid
  * grain is added after the profile, in output space
So for each variant: target amount A(L*_in) = scale * graininess(tone(v_in)), realized as a global
amount plus overlapping triangular masks (a partition of unity in L*), i.e. piecewise-linear in L*.
"""
import json, os, uuid
import numpy as np
import tone as T
from build import DEVS, RETIRED_DEVS, VERSION

HERE = os.path.dirname(os.path.abspath(__file__))
SIGMA_1 = 0.008
LR_STD_PER_AMOUNT = 0.1692          # 8-bit levels per Amount unit (measured)
LR_LOCAL_GAIN = 1.25                # local LocalGrain (x100) vs global, linear range (diagnostic export, 0.30 -> 6.35 levels)
PLATEAU = 0.02                      # every mask needs b < c: a zero-width plateau (b == c) makes Lightroom apply it to the whole image
PEAK_AMOUNT = 35.0                  # D-76 Normal peak, Mark's choice ("moderate")
GRAIN_SIZE, GRAIN_ROUGHNESS = 25, 50
KNOTS = np.array([0.05, 0.60, 0.95])   # L* knots: shadows / midtone peak / highlights (v0.9.0)
MASK_NAMES = ("Grain shadows", "Grain midtones", "Grain highlights")   # 1.0: named by role as Gold 200's (were "Grain L* 5 / 60 / 95"); mask IDs unchanged
# Fit error vs mask count for the single preset (max, 8-bit levels): 3 masks 0.47, 9 masks 0.18; the
# shadow mask fits to ~0 and is dropped (MIN_LOCAL), leaving 2 masks. Lightroom prediction error on
# validation exports is ~0.3 levels and Mark could not see a 1.47-level difference, so 2-3 suffice.
MIN_LOCAL = 0.01
# Lightroom also applies a mask to the whole image when it touches L* 0 or 100 and/or has a very thin
# plateau (v0.7.1 validation: the 0.97-1.0 mask with a 0.009 plateau acted globally). So end masks stop
# at 0.005 / 0.995 and every plateau is >= 0.02. Below/above that only the global amount applies.
END_LO, END_HI = 0.005, 0.995

# Grain presets: variants whose predicted grain differs by <= ~0.6 levels share one preset (Mark: no
# indistinguishable choices). Between groups the curves differ by ~1.5 levels (highlights).
# v0.9.0: one preset. Mark's exports of the two 0.8.0 presets measured as predicted (mean err 0.28
# levels) but differed by at most 1.47 levels, which he could not see. Members are within ~1.1 levels
# of the shared curve.
# One preset group for grain and acutance (0.14.0, Mark).
PRESET_GROUP = "TMax 100"

# Fit members are tone curves, not shipped profiles: d76-ei200 (Push+1, retired in 0.18.0) stays in the fit so the
# grain presets are unchanged (byte-identical apart from the version stamp).
GRAIN_GROUPS = [
    ("all", "TMax100 Grain", ["d76-ei100", "d76-ei200", "d76-ei400"],
     "all TMax100 profiles"),
]
# Variants covered by a preset without being part of its fit (keeps 0.15.0 grain presets unchanged).
# Tests require each to stay within the same visibility tolerance as the fitted members.
GRAIN_ALSO_COVERS = {"all": ["d76-soft"]}
# Megapixel tiers (v0.11.0). Lightroom scales grain with image size, but only partly: at the same
# viewing size, Amount 50 looks x1.36 stronger at 12 MP and x0.84 at 42 MP than at 24 MP (measured,
# grain/mp_grain_measured.json; identical ratios at 1500 and 3000 px viewing width). Amount factors
# equalize frame-relative grain, as film grain is fixed relative to the frame. Names sort in order.
def _tier_factor(k):
    import json as _j
    m = _j.load(open(os.path.join(HERE, "grain", "mp_grain_measured.json")))
    a = np.mean([m["view_std_1500px"]["24mp"] / m["view_std_1500px"][k],
                 m["view_std_3000px"]["24mp"] / m["view_std_3000px"][k]])
    return float(a)
# 1.0 (Mark, 2026-12-05: "collapse the number of tmax grains to 35 and 120 film", then "Tmax100 grain 35mm, not 24mp"):
# one preset per negative format, as Gold 200. "TMax100 Grain 35mm" = the former 24 MP preset (same settings, UUID from
# "TMax100 Grain"); "TMax100 Grain 120" = the same at x0.690: a 6x6 negative (56 mm long side) is enlarged 36/56 as much
# for the same picture, and Kodak's Print Grain Index scale gives 20 units per doubling of magnification at ~6 % per 2
# units (the rule of gold200/presets.py; it gives Gold 200's own 35mm / 120 ratio, 0.690). The 12 / 42 MP presets are
# retired. Open (recorded, not measured): the file-size effect at Size 25. At Size 14 it is x1.36 / x0.84 (12 / 42 MP,
# above the ~15 % just-noticeable step), at Size 70 x1.10 / x0.95 (below); Mark's Size 25 exports will say which applies.
# GRAIN_TIERS stays as the record of the Size 14 measurement (tests check it), GRAIN_FORMATS selects what is built.
import math as _m
PGI_FACTOR_120 = 1.06 ** ((20 * _m.log2(36 / 56)) / 2)
GRAIN_FORMATS = [   # (key, name suffix, tier whose settings scale, factor, description, legacy name for UUID)
    ("35mm", " 35mm", "24mp", 1.0, "a 35 mm negative", "TMax100 Grain"),
    ("120", " 120", "24mp", PGI_FACTOR_120, "a 120 (6x6) negative - finer, as the bigger negative is enlarged less "
     f"(x{PGI_FACTOR_120:.2f}, Kodak's Print Grain Index scale)", None),
]
GRAIN_TIERS = [   # (key, name suffix, reference width px, description, legacy name for UUID)
    ("12mp", " 12MP", 4240, "files up to about 16 MP", None),
    ("24mp", " 24MP", 6000, "files of about 16-33 MP", "TMax100 Grain"),
    ("42mp", " 42MP", 7952, "files of about 33 MP and up", None),
]

def lstar(v):
    y = T.srgb_decode(np.asarray(v, float))
    return np.where(y > 0.008856, 116 * np.cbrt(y) - 16, 903.3 * y) / 100

def graininess_curve(tone):
    """Return (v_out grid, relative graininess) for a Tone instance."""
    logH = np.linspace(tone.logh_mid - 3.0, tone.logh_mid + 2.0, 6001)
    Dn = tone.neg_density(logH)
    v = T.srgb_encode(tone._norm_print(Dn, tone.x0))
    with np.errstate(divide="ignore", invalid="ignore"):
        dv = np.gradient(v); dD = np.gradient(Dn)
        slope = np.where(np.abs(dD) > 1e-9, np.abs(dv / dD), 0.0)
    sig = SIGMA_1 * np.sqrt(np.maximum(Dn, 1e-6) / (1 + tone.fog))
    g = slope * sig
    o = np.argsort(v)
    return v[o], g[o]

REF = None
def target_amount(tone, v_in):
    """Desired effective LR grain amount at Adobe Standard input level v_in."""
    global REF
    if REF is None:
        v, g = graininess_curve(T.Tone())          # D-76 Normal reference
        REF = g.max()
    v, g = graininess_curve(tone)
    vout = tone(np.asarray(v_in, float))
    return PEAK_AMOUNT * np.interp(vout, v, g) / REF

def v_in_for_lstar(L):
    grid = np.linspace(0, 1, 4001)
    return np.interp(L, lstar(grid), grid)

def group_tones(members):
    from build import tone_for
    d = {k: (c, e) for k, _, _, c, e, _, _ in DEVS + RETIRED_DEVS}
    return [tone_for(m, *d[m]) for m in members]

def group_target(tones, v_in):
    """Mean target amount over the variants sharing a preset."""
    return np.mean([target_amount(t, v_in) for t in tones], 0)

def design(tones, factor=1.0):
    """Global amount + per-knot local grain (LocalGrain units, -1..1), least-squares over the tonal
    range that is not clipped (input 0.015..0.985; pure black/white carry no grain in LR anyway)."""
    v = np.linspace(0.015, 0.985, 400)
    L = lstar(v); want = group_target(tones, v) * factor
    base = max(1.0, float(np.floor(want.min())))   # keep global grain on: Size/Roughness are global
    H = np.stack([_hat_weight(i, L) for i in range(len(KNOTS))], 1) * 100 * LR_LOCAL_GAIN
    local, *_ = np.linalg.lstsq(H, want - base, rcond=None)
    keep = np.abs(local) >= MIN_LOCAL                  # drop masks that would do (almost) nothing
    local = np.zeros_like(local)
    sol, *_ = np.linalg.lstsq(H[:, keep], want - base, rcond=None)
    local[keep] = sol
    local = np.clip(local, -1, 1)
    Ltargets = np.array([float(group_target(tones, v_in_for_lstar(k))) * factor for k in KNOTS])
    return base, local, Ltargets

def _hat_weight(i, L):
    a, b, c, d = hat(i)
    return np.interp(L, [a, b, c, d], [0, 1, 1, 0], left=0, right=0)

def hat(i):
    """Trapezoid for knot i with a small plateau; neighbors cross-fade so all masks sum to 1.
    All four values strictly increase (Lightroom treats b == c as 'whole image')."""
    p = PLATEAU / 2
    k = KNOTS
    if i == 0:
        return (END_LO, END_LO + 0.01, k[0] + p, k[1] - p)
    if i == len(k) - 1:
        return (k[-2] + p, k[-1] - p, END_HI - 0.01, END_HI)
    return (k[i - 1] + p, k[i] - p, k[i] + p, k[i + 1] - p)

def lr_effective_amount(base, local, L):
    """Predicted effective amount, assuming linear feathering and additive masks."""
    tot = np.full_like(np.asarray(L, float), base)
    for i, c in enumerate(local):
        tot = tot + c * 100 * LR_LOCAL_GAIN * _hat_weight(i, L)
    return tot

def _id(s):
    return uuid.uuid5(uuid.NAMESPACE_URL, "tmax-grain:" + s).hex.upper()

def write_preset(path, name, group, desc, base, local, uuid_key=None, sync_key=None):
    masks = []
    for i, c in enumerate(local):
        if abs(c) < 0.0005:
            continue
        a, b, cc, d = hat(i)
        masks.append(f'''     <rdf:li>
      <rdf:Description
       crs:What="Correction"
       crs:CorrectionAmount="1"
       crs:CorrectionActive="true"
       crs:CorrectionName="{MASK_NAMES[i]}"
       crs:CorrectionSyncID="{_id((sync_key or name) + 'c' + str(i))}"
       crs:LocalExposure="0"
       crs:LocalHue="0"
       crs:LocalSaturation="0"
       crs:LocalContrast="0"
       crs:LocalClarity="0"
       crs:LocalSharpness="0"
       crs:LocalBrightness="0"
       crs:LocalToningHue="0"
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
       crs:LocalGrain="{c:.4f}"
       crs:LocalCurveRefineSaturation="100">
      <crs:CorrectionMasks>
       <rdf:Seq>
        <rdf:li>
         <rdf:Description
          crs:What="Mask/RangeMask"
          crs:MaskActive="true"
          crs:MaskName="Luminance Range {i + 1}"
          crs:MaskBlendMode="0"
          crs:MaskInverted="false"
          crs:MaskSyncID="{_id((sync_key or name) + 'm' + str(i))}"
          crs:MaskValue="1">
         <crs:CorrectionRangeMask
          crs:Version="3"
          crs:Type="2"
          crs:Invert="false"
          crs:SampleType="0"
          crs:LumRange="{a:.6f} {b:.6f} {cc:.6f} {d:.6f}"
          crs:LuminanceDepthSampleInfo="0 0.468750 0.832845"/>
         </rdf:Description>
        </rdf:li>
       </rdf:Seq>
      </crs:CorrectionMasks>
      </rdf:Description>
     </rdf:li>''')
    x = f'''<x:xmpmeta xmlns:x="adobe:ns:meta/" x:xmptk="Adobe XMP Core 7.0-c000 1.000000, 0000/00/00-00:00:00        ">
 <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
  <rdf:Description rdf:about=""
    xmlns:crs="http://ns.adobe.com/camera-raw-settings/1.0/"
   crs:PresetType="Normal"
   crs:Cluster=""
   crs:UUID="{_id(uuid_key or name)}"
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
   crs:CompatibleVersion="251920384"
   crs:ProcessVersion="15.4"
   crs:GrainAmount="{base:.0f}"
   crs:GrainSize="{GRAIN_SIZE}"
   crs:GrainFrequency="{GRAIN_ROUGHNESS}"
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
     <rdf:li xml:lang="x-default">{group}</rdf:li>
    </rdf:Alt>
   </crs:Group>
   <crs:Description>
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{desc}</rdf:li>
    </rdf:Alt>
   </crs:Description>
   <crs:MaskGroupBasedCorrections>
    <rdf:Seq>
{chr(10).join(masks)}
    </rdf:Seq>
   </crs:MaskGroupBasedCorrections>
  </rdf:Description>
 </rdf:RDF>
</x:xmpmeta>
'''
    with open(path, "w", newline="\n") as f:
        f.write(x)

def main():
    out = os.path.join(HERE, "presets"); os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if (f.startswith("tmax100_grain_") or f.startswith("TMax100_Grain_")) and f.endswith(".xmp"): os.remove(os.path.join(out, f))
    report = []
    for gkey, gname, members, used_with in GRAIN_GROUPS:
        tones = group_tones(members)
        for tkey, tsuffix, tier, fmt_factor, tdesc, legacy in GRAIN_FORMATS:      # 1.0: per format, not file size
            factor = _tier_factor(tier) * fmt_factor
            base, local, targets = design(tones, factor)
            name = gname + tsuffix
            assert len(name) <= 30, name
            desc = (f"Grain for {used_with}, {tdesc}, for any file size (one preset per format, as Gold 200; Lightroom shows "
                    f"the same setting somewhat stronger on small files and weaker on large ones - use Amount to fine-tune). "
                    f"How grain changes across tones follows print graininess from Kodak RMS 8 and the tone model; the overall "
                    f"strength (peak Amount {PEAK_AMOUNT:.0f} for 35 mm) is a choice. Masks read pre-profile L*. Version {VERSION}.")
            fn = name.replace(" ", "_") + ".xmp"   # 1.2: was f"tmax100_grain_{gkey}_{tkey}.xmp"
            write_preset(os.path.join(out, fn), name, PRESET_GROUP, desc, base, local,
                         uuid_key=legacy, sync_key=gname + " 24MP" if tkey == "35mm" else None)   # 1.0: 35mm keeps the 24 MP preset's mask IDs
            report.append(dict(file=fn, name=name, group=gkey, tier=tkey, factor=round(factor, 4),
                               members=members, base=base, local=[round(float(c), 4) for c in local],
                               knot_targets=[round(float(t), 2) for t in targets]))
            print(f"{name:24s} x{factor:.2f} global {base:3.0f}  targets at L* "
                  f"{'/'.join(str(round(k*100,1)) for k in KNOTS)}: " + " ".join(f"{t:5.1f}" for t in targets))
    with open(os.path.join(HERE, "grain_report.json"), "w") as f:
        json.dump(report, f, indent=1)

if __name__ == "__main__":
    main()
