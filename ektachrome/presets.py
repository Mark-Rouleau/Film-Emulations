"""presets.py 0.3 - EKTACHROME presets (written into release/Presets/ by build.py).

0.3 (2026-12-21, test build): E64 Magazine Print - the slide reproduced in a magazine, offset on coated paper (FOGRA39,
  ISO 12647-2): black lifted to the darkest the page prints (black point compensation, Y 0.0111 of paper white) as a point
  curve, red / orange Saturation -8 / -11 where the page cannot hold the slide's color (tools/fit_magazine_print.py). Mark asked
  for a magazine-print preset - named generically (no magazine name in the repository, the names decision).
0.2 (2026-12-20, test build): E64 Film Sharpness - a mask over every tone with Sharpness -51 and Texture -7, fitted by
  tools/fit_film_sharpness.py (Kodachrome's model) to Kodak's E-77 MTF curve, put on E-55's footing through Kodachrome 64
  (Mark: "lets do -7"; -10 on the 1977 trace as it stands). Its own mask IDs (as TC's).

0.1 (2026-12-20, test build): from TC's presets.py 1.3 (same Lightroom-saved templates, byte-identical copies in data/).
- E64 Fill Flash: the fill-flash preset of every other film (KC / G200 / TMax100 / TC Fill Flash; Mark's own Lightroom-saved
  preset, data/lrc_fill_flash_template.xmp): Exposure +0.77 (a flash half a stop under the ambient light), Shadows +85,
  neutral color (the profile is a daylight film), radial 2 % inside each edge. A photo technique, not film data.
- E64 Grain 35mm: Kodachrome's grain method, scaled by Kodak's rms granularity. KC Grain 35mm matches Kodachrome 64's rms
  granularity 10 with Amount 21, Size 14, Frequency 50 and a highlight mask ("Grain highlights", LumRange 0.66 0.95 1 1,
  LocalGrain -0.09); Kodachrome 25 (rms 9) was 19 / -0.08 - in proportion. EKTACHROME 64 Professional's rms granularity is
  12 (E-77 DS-14, read at diffuse density 1.0, 48-micrometre aperture), so Amount 25 and LocalGrain -0.11 (x1.2), same
  Size, Frequency and mask. 12 vs 10 is above the ~15 % just-noticeable step (Zwick 1977). For any file size (Kodachrome's
  rule). As Kodachrome's, the strength follows the film's measured granularity, not visibility: subtle at a full-screen view.
- (0.1) No film-sharpness preset yet: the E-77 MTF curve of EKTACHROME 64 was not traced. No reset: a reset can only undo global
  settings; E64 Grain 35mm's global Amount is the only one any preset sets (its description says to set it to 0).
"""
import hashlib
import numpy as np, math, os, re
from xml.etree import ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
GROUP = "Ektachrome"
FILL_NAME = "E64 Fill Flash"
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
    return hashlib.md5(("ektachrome-preset:" + s).encode()).hexdigest().upper()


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


TEMPLATE = os.path.join(HERE, "data", "lrc_grain_mask_template.xmp")

GR_NAME, GR_AMOUNT, GR_LOCAL, GR_SIZE, GR_FREQ = "E64 Grain 35mm", 25, -0.11, 14, 50
GR_RMS, KC_RMS, KC_AMOUNT, KC_LOCAL = 12, 10, 21, -0.09
assert GR_AMOUNT == round(KC_AMOUNT * GR_RMS / KC_RMS) and GR_LOCAL == round(KC_LOCAL * GR_RMS / KC_RMS, 2)
GR_RANGE = "0.660000 0.950000 1.000000 1.000000"
GR_DESC = ("Film grain of EKTACHROME 64 (Kodak's rms granularity 12, 1977): Amount 25, Size 14, with a little less grain in the "
           "highlights (mask 'Grain highlights'). Scaled from Kodachrome 64's grain preset by the two films' measured granularity "
           "(12 vs 10), so it is subtle at a full-screen view, as the film was. For a 35 mm frame, any file size. Optional - the "
           "profile looks right without it. To remove it, delete the Grain highlights mask in the Masking panel and set Grain "
           "Amount to 0.")
ID_KEY = {}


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




def grain_xmp(version):
    return _template_preset(GR_NAME, GR_DESC, version, [
        ('crs:GrainAmount="21"', f'crs:GrainAmount="{GR_AMOUNT}"'), ('crs:GrainSize="14"', f'crs:GrainSize="{GR_SIZE}"'),
        ('crs:GrainFrequency="50"', f'crs:GrainFrequency="{GR_FREQ}"'),
        ('crs:CorrectionName="Mask 1"', 'crs:CorrectionName="Grain highlights"'),
        ('crs:LocalGrain="-0.5"', f'crs:LocalGrain="{GR_LOCAL}"'),
        ('crs:LumRange="0.000000 0.000000 0.638298 0.638298"', f'crs:LumRange="{GR_RANGE}"')])


FS_NAME, FS_SHARP, FS_TEXTURE = "E64 Film Sharpness", -0.51, "-7"   # tools/fit_film_sharpness.py (check.py refits it)
FS_DESC = ("EKTACHROME 64's sharpness on a 35 mm frame, from Kodak's MTF data (E-77, 1977): removes Lightroom's digital "
           "sharpening and softens the finest detail slightly, as the film did (a mask over every tone with Sharpness -51), and "
           "sets Texture -7 - the film has only a small lift in medium detail from development edge effects and loses detail "
           "sooner than Kodachrome 64 (whose preset sets +7). Made for files of about 24 MP: Lightroom's blur is a fixed number "
           "of pixels, so set the mask's Sharpness to -50 for files up to about 16 MP and -52 for about 42 MP (Masking panel). "
           "Texture is set, not added - it replaces your Texture. Optional - the profile looks right without it. To remove it, "
           "delete the Film sharpness mask in the Masking panel and set Texture to 0.")


def film_sharpness_xmp(version):
    return _template_preset(FS_NAME, FS_DESC, version, [
        ('   crs:GrainAmount="21"\n   crs:GrainSize="14"\n   crs:GrainFrequency="50"\n', ''),
        ('   crs:ProcessVersion="15.4"\n', f'   crs:ProcessVersion="15.4"\n   crs:Texture="{FS_TEXTURE}"\n'),
        ('crs:CorrectionName="Mask 1"', 'crs:CorrectionName="Film sharpness"'),
        ('crs:LocalSharpness="0"', f'crs:LocalSharpness="{FS_SHARP:.2f}"'),
        ('crs:LocalGrain="-0.5"', 'crs:LocalGrain="0"'),
        ('crs:LumRange="0.000000 0.000000 0.638298 0.638298"', 'crs:LumRange="0.000000 0.000000 1.000000 1.000000"')])


MP_NAME, MP_BLACK_Y, MP_RED, MP_ORANGE = "E64 Magazine Print", 0.0111, -8, -11   # tools/fit_magazine_print.py (FOGRA39)
MP_X = (0, 8, 16, 32, 48, 64, 96, 128, 160, 192, 224, 255)
MP_DESC = ("An EKTACHROME 64 slide as a magazine printed it, offset on coated paper (the published characterization of that "
           "printing, FOGRA39 / ISO 12647-2): the page's black is far lighter than the slide's (density 1.96 vs 2.98), so blacks "
           "open up as color-managed separations make them (black point compensation; paper white stays white); reds and "
           "oranges lose a little color the inks cannot reach (Saturation -8 / -11, fitted to natural colors). Not one "
           "magazine or year: separation craft varied and is not in the data. Sets the tone curve and red / orange "
           "saturation - your own settings for those are replaced; to remove it, set the tone curve to Linear and those two "
           "sliders to 0.")


def magazine_curve():
    enc = lambda v: np.where(v <= 0.0031308, 12.92 * v, 1.055 * np.power(np.maximum(v, 0), 1 / 2.4) - 0.055)
    dec = lambda v: np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
    x = np.array(MP_X, float) / 255
    return [(int(a), int(round(255 * float(enc(MP_BLACK_Y + (1 - MP_BLACK_Y) * dec(b)))))) for a, b in zip(MP_X, x)]


def magazine_print_xmp(version):
    pts = "\n".join(f"     <rdf:li>{a}, {b}</rdf:li>" for a, b in magazine_curve())
    t = f"""<x:xmpmeta xmlns:x="adobe:ns:meta/" x:xmptk="ektachrome presets.py">
 <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
  <rdf:Description rdf:about=""
    xmlns:crs="http://ns.adobe.com/camera-raw-settings/1.0/"
   crs:PresetType="Normal"
   crs:Cluster=""
   crs:UUID="{preset_id(MP_NAME)}"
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
   crs:ToneCurveName2012="Custom"
   crs:SaturationAdjustmentRed="{MP_RED}"
   crs:SaturationAdjustmentOrange="{MP_ORANGE}"
   crs:HasSettings="True">
   <crs:Name>
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{MP_NAME}</rdf:li>
    </rdf:Alt>
   </crs:Name>
   <crs:Group>
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{GROUP}</rdf:li>
    </rdf:Alt>
   </crs:Group>
   <crs:Description>
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{MP_DESC} Version {version}.</rdf:li>
    </rdf:Alt>
   </crs:Description>
   <crs:ToneCurvePV2012>
    <rdf:Seq>
{pts}
    </rdf:Seq>
   </crs:ToneCurvePV2012>
  </rdf:Description>
 </rdf:RDF>
</x:xmpmeta>
"""
    ET.fromstring(t)
    return t


def write_presets(folder, version):
    os.makedirs(folder, exist_ok=True)
    for name, xmp in ((FILL_NAME, fill_flash_xmp), (GR_NAME, grain_xmp), (FS_NAME, film_sharpness_xmp), (MP_NAME, magazine_print_xmp)):
        with open(os.path.join(folder, name.replace(" ", "_") + ".xmp"), "w", newline="\n", encoding="utf-8") as f:
            f.write(xmp(version))
