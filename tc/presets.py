"""presets.py - TC presets (written into release/Presets/ by build.py).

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
"""
import hashlib, math, os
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


def write_presets(folder, version):
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, FILL_NAME.replace(" ", "_") + ".xmp"), "w", newline="\n", encoding="utf-8") as f:
        f.write(fill_flash_xmp(version))
