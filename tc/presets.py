"""presets.py 1.2 - TC presets (written into release/Presets/ by build.py).

1.0 (2026-12-13, TC 2.1): TC Fill Flash, the fill-flash preset of the other films (KC Fill Flash, Kodachrome 2.1; G200 Fill
Flash, Gold 200 1.0; TMax100 Fill Flash, T-MAX 1.0), replicated for TC (Mark, 2026-12-13: "yes" to the preset normalization -
project note claude/preset-normalization.md). Mark made the preset in Lightroom Classic (KC_Flash_Photography.xmp, kept
unchanged as data/lrc_fill_flash_template.xmp, byte-identical to the other films' copies): a Depth Range mask (nearest ~47 %
of each photo's depth, fading out by ~72 %) intersected with a large feathered radial (Lightroom stores Intersect as
Subtract + Invert: MaskBlendMode 1, MaskInverted true). Light model reviewed with Mark for the other films: Exposure =
log2(1 + 2^-u) for a flash u stops under the ambient light (Mark chose u = 0.5: +0.77) plus Shadows +85 (judged by eye);
no color change (TC's profiles are balanced to daylight, as Technicolor balanced its photography, so a daylight flash is
neutral); radial centered and 2 % inside each edge (Mark: "the outer handles should sit within the frame when possible").
A photo technique, not process data. The mask is named "Fill flash" (sentence case, as every film's masks from 2026-12-13).
No TC Reset: a reset could only undo global settings, and TC Fill Flash sets none - its mask is removed in the Masking panel
(Lightroom presets cannot delete masks).

1.1 (2026-12-15, TC 2.2): TC Film Sharpness and TC Grain (Mark, 2026-12-15: "4 widths, and 2x seems about right, gives it that
slightly soft film glow"). Both are written from the Lightroom-saved grain-mask template Kodachrome uses
(data/lrc_grain_mask_template.xmp, byte-identical to kodachrome/src/data/), with only names, IDs, values, ranges and the
description replaced (each replacement must match exactly once), as KC Film Sharpness and KC Grain are.
- TC Film Sharpness: one mask "Film sharpness" over every tone with Sharpness -55 and Texture -30 - the dye-transfer print's
  definition from Technicolor's 1949 readings (data/technicolor_1949_definition.csv; Isham to Dearing, April 30, 1949, Table
  II: the IB transfer resolved 38 / 30 / 21 lines/mm in its magenta record at 1000:1 / 8:1 / 2:1, about a third of its
  matrix; Overhage, Nov. 14, 1939: the production dyes W-142 / W-141 transferred by machine at 27 / 22 lines/mm), fitted by
  tools/fit_film_sharpness.py 0.2 for a 35 mm print seen from 4 screen widths (14 degrees; classic seating ran from 2 to 6
  screen widths) at a full-screen view, ~24 MP file, best over two MTF shapes that both reproduce the readings. The seat
  distance is a viewing choice (Mark, from tests at 41.6 / 36 / 30 degrees and 3 / 4 widths). Lightroom's blur is fixed in
  pixels: -53 for files up to ~16 MP, -59 for ~42 MP (Texture -30 in all; in the description). (1.3: -54; -52 / -53 / -57.)
- TC Grain: global Amount 6 plus one mask "Grain light tones" (LocalGrain 0.1408, LumRange 0.57 0.73 0.83 0.95 on input
  lightness), Size 70, Frequency 50: about Amount 26 in light tones - twice Mark's measured just-visible level at a
  full-screen view (Amount 13.1 at Size 70, Gold 200's blind test) - and a quarter of that in darker tones. Shape from
  Andreas to Conant, 1942 (AT-106 F35; dated 3-24-42 or 5-24-42, the scan is unclear): the matrix grain was worst at print densities 0.2-0.4 and much smoother in denser
  areas; on TC-Print those densities come from input lightness 73-83 (full) fading to 57 (density ~0.75) and 95 (0.05).
  Strength, Size and the dark-tone share are choices: no grain strength survives in Technicolor's records (research notes
  revisions 125-132). Gold 200's file-size factors at Size 70 (x0.909 / x1.050 for 12 / 42 MP) are under a visible step,
  so one preset. Lightroom adds the grain after the blur, so it stays crisp; a dye-transfer print's grain was softened in
  the transfer - a known difference, and part of why the grain restores some apparent sharpness (Kurihara et al. 2011:
  noise raises perceived sharpness in texture).

1.3 (2026-12-19, TC 2.3; 1.2 kept as old/presets_1_2.py): TC Film Sharpness refitted - its yardstick, Kodachrome 25's MTF
(kodachrome/data/kodachrome_e55.json), was about 20 % low until Kodachrome 2.6 corrected it. Same method, seat (4 screen
widths) and Texture -30 (tools/fit_film_sharpness.py 0.4): Sharpness -54 at ~24 MP (was -55); per size -52 / -53 / -57 for
~12 / ~16 / ~42 MP (was -53 up to ~16 MP, -59 for ~42). 12 and 14.6 MP now differ (-52 / -53; -53 at 12 MP x1.635 worst
error vs x1.468), so the description gives both. Mark (2026-12-19): "update technicolor with the new sharpening values".
1.2 (2026-12-15, TC 2.2 before release; 1.1 kept as old/presets_1_1.py): naming rule of 2026-12-13 ("<Prefix> <Role> [Format]
[Camera]", project note claude/preset-normalization.md section 7; Mark, 2026-12-15: "make sure the naming convention follows
the normalization"): TC Grain -> TC Grain 35mm (file TC_Grain_35mm.xmp), as KC Grain 35mm - the grain is a 35 mm release
print's. Its preset and mask IDs stay those of "TC Grain" (ID_KEY), so a test install is replaced, not duplicated. TC Film
Sharpness keeps its name (as KC Film Sharpness). Descriptions: why the sharpness preset softens (Mark: a note on why film
sharpness adds blur) and the recipes that include both. Settings unchanged. Still no TC Reset: presets cannot delete masks,
and TC Grain 35mm's global Amount 6 is the only global setting any TC preset sets - its description says to set it to 0.
"""
import hashlib, math, os, re
from xml.etree import ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
GROUP = "TC"
FILL_NAME = "TC Fill Flash"
FILL_U, FILL_EXP, FILL_SHADOWS = 0.5, 0.77, 85
FILL_RADIAL = (0.02, 0.02, 0.98, 0.98)   # Top, Left, Bottom, Right
assert abs(math.log2(1 + 2 ** -FILL_U) - FILL_EXP) < 0.005
FILL_DESC = ("Fill flash: light added to near subjects, falling off toward the frame edges, like an on-camera flash about half a stop "
             "under the ambient light. Exposure +0.77 is what that light adds where the sun already falls; Shadows +85 lifts the shaded "
             "parts of the subject more, as added light does. No color change: the profiles are balanced to daylight, so a daylight "
             "flash is neutral. A photo technique, not process data; strength chosen in test photos. The mask intersects Depth Range "
             "(the nearest part of each photo's depth, so on a scene with no near subject the foreground gets the light) with a large "
             "radial; needs a recent Lightroom with Depth Range masking (made in Lightroom Classic 16). Flash power: the Fill flash "
             "mask's Amount slider in the Masking panel (lower for a weaker flash, higher for a stronger one). A starting point: move or "
             "rotate the radial, change the depth mask's feathering or widen the radial's feather to suit each photo. To remove it, "
             "delete the Fill flash mask in the Masking panel.")


def _id(s):
    return hashlib.md5(("tc-preset:" + s).encode()).hexdigest().upper()


def fill_flash_xmp(version):
    """Mark's Lightroom-saved preset with only names, IDs, the reviewed values, the radial and the description replaced
    (16 lines; each replacement must match exactly once)."""
    with open(os.path.join(HERE, "data", "lrc_fill_flash_template.xmp"), encoding="utf-8") as f:
        t = f.read()
    h = lambda k: _id(FILL_NAME + " " + k)
    for a, b in [('crs:UUID="B2430C73F5DB0A44883A7A46F3239345"', f'crs:UUID="{_id(FILL_NAME)}"'),
                 ('crs:CorrectionSyncID="B96D569CACD9334FB02B52621499E7BB"', f'crs:CorrectionSyncID="{h("c")}"'),
                 ('crs:MaskSyncID="0D4EF552D075C349ADE321FFE45EB3E9"', f'crs:MaskSyncID="{h("d")}"'),
                 ('crs:MaskSyncID="B38575C835E91B40A73D12F5A7A57757"', f'crs:MaskSyncID="{h("r")}"'),
                 ('>KC Flash Photography<', f'>{FILL_NAME}<'), ('>Kodachrome (KC)<', f'>{GROUP}<'),
                 ('crs:CorrectionAmount="1.33"', 'crs:CorrectionAmount="1"'),
                 ('crs:CorrectionName="Flash Photography"', 'crs:CorrectionName="Fill flash"'),
                 ('crs:LocalExposure2012="0.25"', f'crs:LocalExposure2012="{FILL_EXP / 4:.6f}"'),
                 ('crs:LocalShadows2012="0"', f'crs:LocalShadows2012="{FILL_SHADOWS / 100:.2f}"'),
                 ('crs:LocalTemperature="0.2"', 'crs:LocalTemperature="0"'),
                 ('crs:Top="-0.049021"', f'crs:Top="{FILL_RADIAL[0]:.6f}"'), ('crs:Left="-0.183945"', f'crs:Left="{FILL_RADIAL[1]:.6f}"'),
                 ('crs:Bottom="1.031279"', f'crs:Bottom="{FILL_RADIAL[2]:.6f}"'), ('crs:Right="1.106377"', f'crs:Right="{FILL_RADIAL[3]:.6f}"'),
                 ('<crs:Description>\n    <rdf:Alt>\n     <rdf:li xml:lang="x-default"/>',
                  f'<crs:Description>\n    <rdf:Alt>\n     <rdf:li xml:lang="x-default">{FILL_DESC} Version {version}.</rdf:li>')]:
        assert t.count(a) == 1, a
        t = t.replace(a, b)
    ET.fromstring(t)
    return t


# 1.1: TC Film Sharpness and TC Grain from the Lightroom-saved grain-mask template
TEMPLATE = os.path.join(HERE, "data", "lrc_grain_mask_template.xmp")
FS_NAME, FS_SHARP, FS_TEXTURE = "TC Film Sharpness", -54, -30   # 1.3: -54 (1.1-1.2: -55)
FS_BY_SIZE = {"~12 MP": -52, "~16 MP": -53, "~24 MP": -54, "~42 MP": -57}   # 1.3 (1.1-1.2: -53 up to ~16 MP, -55, -59)
FS_DESC = ("The softness of a three-strip dye-transfer print, from Technicolor's own definition readings (1949; the 1939 production "
           "dyes agree). 'Sharpness' is the print's, not a sharpening effect: a print held much less fine detail than a digital file, "
           "so matching it means taking detail away. It removes Lightroom's digital sharpening and softens fine detail, as a 35 mm print looked from four screen "
           "widths back in a theater (a mask over every tone with Sharpness -54 and Texture -30). Made for files of about 24 MP: "
           "Lightroom's blur is a fixed number of pixels, so set the mask's Sharpness to -52 for files of about 12 MP, -53 for about 16 MP "
           "and -57 for about 42 MP (Masking panel). The seat distance is a viewing choice; the print data are Technicolor's. Optional - "
           "the profiles look right without it. Pairs with TC Grain 35mm; both are in the recipes TC Print 35mm and TC Theater 35mm. To remove it, delete the Film sharpness mask in the Masking panel.")
GR_NAME, GR_GLOBAL, GR_LIGHT, GR_SIZE, GR_FREQ = "TC Grain 35mm", 6, 26, 70, 50   # 1.2: was "TC Grain"
GR_GAIN = 1.42                       # Lightroom mask grain per unit vs global, measured at Size 70 (Gold 200 0.8.0)
GR_LOCAL = round((GR_LIGHT - GR_GLOBAL) / (100 * GR_GAIN), 4)
GR_RANGE = "0.570000 0.730000 0.830000 0.950000"
GR_DESC = ("Grain for the TC profiles: about Amount 26 in light tones and 6 in darker ones (Size 70). Technicolor found the grain of "
           "its prints worst in light areas such as skies (print densities 0.2-0.4) and much smoother in denser ones (1942); one "
           "mask, 'Grain light tones', follows that. The strength - twice the just-visible level at a full-screen view - and the "
           "grain size are choices: Technicolor's records give no grain strength. For any file size. Optional; pairs with TC Film "
           "Sharpness (both are in the recipes TC Print 35mm and TC Theater 35mm). To remove it, delete the Grain light tones mask in the Masking panel and set Grain Amount to 0.")


ID_KEY = {"TC Grain 35mm": "TC Grain"}   # 1.2: renamed presets keep their preset and mask IDs


def preset_id(name):
    return _id(ID_KEY.get(name, name))


def _template_preset(name, desc, version, reps):
    with open(TEMPLATE, encoding="utf-8") as f:
        t = f.read()
    h = lambda k: _id(ID_KEY.get(name, name) + " " + k)
    reps = [('crs:UUID="B1922E0D642F8E49B53228508E11215D"', f'crs:UUID="{preset_id(name)}"'),
            ('<rdf:li xml:lang="x-default">Grain Mask Test</rdf:li>', f'<rdf:li xml:lang="x-default">{name}</rdf:li>'),
            ('<crs:Group>\n    <rdf:Alt>\n     <rdf:li xml:lang="x-default"/>', f'<crs:Group>\n    <rdf:Alt>\n     <rdf:li xml:lang="x-default">{GROUP}</rdf:li>'),
            ('<crs:Description>\n    <rdf:Alt>\n     <rdf:li xml:lang="x-default"/>', f'<crs:Description>\n    <rdf:Alt>\n     <rdf:li xml:lang="x-default">{desc} Version {version}.</rdf:li>'),
            ('crs:CorrectionSyncID="59A9B8DA4C3A6242A8623B83E3F3B95B"', f'crs:CorrectionSyncID="{h("c")}"'),
            ('crs:MaskSyncID="044B815D9B6AE346A061A794877F2C2B"', f'crs:MaskSyncID="{h("m")}"'),
            ('   crs:PostCropVignetteAmount="0"\n', ''), ('   crs:OverrideLookVignette="False"\n', '')] + reps
    for a, b in reps:
        assert t.count(a) == 1, a
        t = t.replace(a, b)
    ET.fromstring(t)
    return t


def film_sharpness_xmp(version):
    return _template_preset(FS_NAME, FS_DESC, version, [
        ('   crs:GrainAmount="21"\n   crs:GrainSize="14"\n   crs:GrainFrequency="50"\n', ''),
        ('crs:CorrectionName="Mask 1"', 'crs:CorrectionName="Film sharpness"'),
        ('crs:LocalSharpness="0"', f'crs:LocalSharpness="{FS_SHARP / 100:.2f}"'),
        ('crs:LocalTexture="0"', f'crs:LocalTexture="{FS_TEXTURE / 100:.2f}"'),
        ('crs:LocalGrain="-0.5"', 'crs:LocalGrain="0"'),
        ('crs:LumRange="0.000000 0.000000 0.638298 0.638298"', 'crs:LumRange="0.000000 0.000000 1.000000 1.000000"')])


def grain_xmp(version):
    return _template_preset(GR_NAME, GR_DESC, version, [
        ('crs:GrainAmount="21"', f'crs:GrainAmount="{GR_GLOBAL}"'), ('crs:GrainSize="14"', f'crs:GrainSize="{GR_SIZE}"'),
        ('crs:GrainFrequency="50"', f'crs:GrainFrequency="{GR_FREQ}"'),
        ('crs:CorrectionName="Mask 1"', 'crs:CorrectionName="Grain light tones"'),
        ('crs:LocalGrain="-0.5"', f'crs:LocalGrain="{GR_LOCAL}"'),
        ('crs:LumRange="0.000000 0.000000 0.638298 0.638298"', f'crs:LumRange="{GR_RANGE}"')])


def write_presets(folder, version):
    os.makedirs(folder, exist_ok=True)
    for name, xmp in ((FILL_NAME, fill_flash_xmp), (FS_NAME, film_sharpness_xmp), (GR_NAME, grain_xmp)):   # 1.1: + 2 presets
        with open(os.path.join(folder, name.replace(" ", "_") + ".xmp"), "w", newline="\n", encoding="utf-8") as f:
            f.write(xmp(version))
