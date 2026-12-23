#!/usr/bin/env python3
"""build.py [OUT_DIR] - builds every shipped Gold 200 file from the Kodak traces in data/ (default OUT_DIR: release/).

  model.py (film + print model)  -> Profiles/Gold200_<Paper>.xmp    Lightroom / Camera Raw creative profiles, 33x33x33
                                                                    RGB table in ProPhoto primaries (holds every
                                                                    color the print model makes; the paper dyes reach
                                                                    past sRGB and Display P3), from 0.13.0:
                                                                    Gold200_EDGE ("Gold 200 Lab Print"; "Gold 200 + EDGE" 0.7.0-0.12.0),
                                                                    Gold200_EDGE_Warm ("Gold 200 Lab Print, warm");
                                                                    0.1.0-0.12.0 also Gold200_Endura ("Gold 200 + Endura")
                                 -> LUTs (cube)/Gold200_<Paper>.cube                        sRGB / Rec.709, 33 points
                                    LUTs (cube)/Display P3/Gold200_<Paper>_DisplayP3.cube   Display P3, 33 points
                                    LUTs (cube)/ProPhoto/Gold200_<Paper>_ProPhoto.cube      ProPhoto, 65 points
  presets.py                     -> Presets/G200_Grain_*.xmp         grain by negative format (35 mm, 120; 0.13.0: one per format),
                                                                    plus G200 Grain Off
  presets.py fill_flash_xmp       -> Presets/G200_Fill_Flash.xmp      Mark's fill-flash preset (1.0)
  presets.py film_sharpness_xmp   -> Presets/G200_Film_Sharpness.xmp  Texture +30, Sharpening 0 / 1.0 / 25 from Kodak's MTF (1.1)
  recipes.py write                -> Recipes/G200_35mm.xmp, G200_120_No-AA.xmp, G200_120_AA.xmp (1.3): profile + grain + sharpness
  presets.py write_global_presets -> Presets/G200_Film_Sharpness_120_AA.xmp, G200_Edge_Burn.xmp, G200_Reset.xmp (1.2; Reset was
                                     G200_Grain_Off.xmp)
  make_guide.py                  -> Gold200_for_Lightroom_Guide.pdf  the guide (0.13.0)
  LICENSE, LICENSE-CONTENT, LICENSING.md, CHANGELOG.md are copied in.
adobe_table.py is the same file as tmax100/adobe_table.py (RGBTable encoder, own implementation).
Requires Python 3.9+ and numpy. check.py rebuilds into a temporary folder and compares with release/.

Revision history
  0.1.0  2026-11-26  first version.
  0.2.0  2026-11-26  grain presets (presets.py 1.0); profile and LUTs unchanged except the version in their text.
  0.3.0  2026-11-27  grain presets from presets.py 1.1 (stronger, Size 70); profile and LUTs: version text only.
  0.4.0  2026-11-27  grain varies with tone (presets.py 1.2, luminance-range masks); profile and LUTs: version text only.
  0.5.0  2026-11-27  profile renamed "Gold 200 + Endura" (files Gold200_Endura*, same UUID); grain presets with three
                     masks (presets.py 1.3); profile table and LUT values unchanged.
  0.5.1  2026-11-27  upgrade note in the READMEs; shipped settings unchanged (version text only).
  0.6.0  2026-11-27  profile and LUTs from model.py 1.1 (chromaticity-polynomial film exposure); presets unchanged.
  0.7.0  2026-11-27  second profile "Gold 200 + EDGE" (model.py 1.2, Kodak E-7020 paper) with its three LUTs; Endura
                     profile and LUTs rebuilt with model.py 1.2 (deep-shadow neutrality fix); trademark line names
                     Ektacolor and Edge; presets unchanged.
  0.8.0  2026-11-28  grain presets weaker and recalibrated (presets.py 1.5); profiles and LUTs unchanged.
  1.0 2026-12-05  new preset G200 Fill Flash (presets.py 1.8; Mark's fill-flash preset, as in Kodachrome 2.1 and T-MAX
                     1.0); guide 1.2. Profiles, LUTs and grain presets: version stamp only.
  1.1 2026-12-12  new preset G200 Film Sharpness (presets.py 1.9; Texture +30, Sharpening 0 / 1.0 / 25, from Kodak's
                     Gold 200 MTF in publication 0087/00 with a modeled print stage, tools/fit_film_sharpness.py 1.0);
                     guide 1.3. Profiles, LUTs, grain and fill-flash presets: version stamp only.
  1.2 2026-12-13  preset names normalized across the films: G200 Grain Off -> G200 Reset (also Texture, Sharpening,
                     vignette); new G200 Edge Burn and G200 Film Sharpness 120 AA (presets.py 1.10,
                     tools/fit_film_sharpness.py 1.1); fill-flash mask "Fill flash"; guide 1.4. Profiles, LUTs and grain
                     presets: version stamp only.
  1.3 2026-12-13  three one-click recipes, group "Gold 200 Recipes" (recipes.py 1.0): G200 35mm, G200 120 No-AA, G200 120
                     AA; guide 1.5. Profiles, LUTs and presets: version stamp only.
  0.13.0 2026-11-29  profiles and LUTs from model.py 1.8 (0.11.0's color: Status M negative, interlayer off; EDGE table
                     identical to 0.11.0's); new "Gold 200 Lab Print, warm" (2.5 CC printer filtration, model 1.8 warm_cc);
                     Endura profile, LUTs and grain presets dropped (presets.py 1.6). PROFILES entries carry warm_cc;
                     make_model(stem) builds each profile's model. Profiles named "Gold 200 Lab Print" and "Gold 200 Lab
                     Print, warm" (Mark: most people don't know what EDGE is); files and UUIDs keep the EDGE keys
                     (Gold200_EDGE, Gold200_EDGE_Warm), so photos using "Gold 200 + EDGE" keep their profile.
                     "+1 stop" versions (printed one stop lighter in the model) were tried and left out: a print made
                     lighter flattens and clips its highlights against the paper's white (Mark: "the +1 exposures still
                     tend to clip, leading to ugliness").
                     2026-11-30: "Gold 200 Lab Print, bright" and "..., warm, bright" - the print 2/3 stop lighter (model
                     1.9 exposure_ev; Mark: "let's say bright. This seems to match the sunny vibe that 200 is known
                     for"); PROFILES entries carry print_ev (BRIGHT_EV). Kept the pre-bright build.py as
                     old/build_0.13.0_pre_bright.py. The guide (make_guide.py 1.0, Gold200_for_Lightroom_Guide.pdf) is
                     written with the release.
  0.12.0 2026-11-28  profiles and LUTs from model.py 1.7 (spectral negative with stand-in dyes; green interlayer 0.42); grain presets rebuilt on the new tone curve.
  0.11.0 2026-11-28  profiles and LUTs from model.py 1.6 (interlayer step off; about 14 % less saturated).
  0.10.0 2026-11-28  profiles and LUTs from model.py 1.5 (camera -> film step: local fit; bright greens no longer print yellow).
  0.9.1  2026-11-28  profiles and LUTs from model.py 1.4 (interlayer bug fix: neon-green artifacts in saturated greens).
  0.9.0  2026-11-28  profiles and LUTs from model.py 1.3 (Status A densitometry; interlayer effect at the patent minimum);
                     grain presets rebuilt on the new tone curve.
"""
import hashlib, os, shutil, sys, uuid
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import adobe_table as AT
import model as MD
import presets as PR

VERSION = "1.3"
INSPIRED = "Inspired by Kodak Gold 200 film"
TM_NOTICE = ("Kodak, Gold, Endura, Ektacolor and Edge are trademarks of their respective owners. This independent project is not "
             "affiliated with, sponsored or endorsed by Eastman Kodak Company or Kodak Alaris.")
COPYRIGHT = "(c) 2026 Mark Rouleau. Profiles licensed CC BY-NC 4.0"
GROUP = "Gold 200"
# 0.5.0: renamed from "Gold 200 Print" / Gold200_Print (Mark, 2026-11-27); the UUID keeps the old key so Lightroom treats
# it as the same profile (photos using it keep it).
UUID_KEYS = {"Gold200_Endura": "Gold200_Print"}
BRIGHT_EV = 2 / 3   # 0.13.0: "bright" profiles - the print made 2/3 stop lighter (Mark, 2026-11-30)
PROFILES = {   # file stem: (display name, model paper, description, warm_cc, print_ev)   (0.13.0: warm_cc, print_ev; Endura dropped)
    "Gold200_EDGE": ("Gold 200 Lab Print", "edge",
                     "Color negative film printed on Kodak EKTACOLOR EDGE paper (the everyday paper of most photo labs and minilabs), built from Kodak's data "
                     "sheets (E-7022 film curves, spectral sensitivities; E-7020 paper curves, dye spectra): the film's "
                     "own color response, EDGE's softer, longer-scaled print contrast and its dye colors. 18% gray at "
                     "Kodak's reference exposure, printed neutral at middle gray; grays neutral throughout. Wide color "
                     "(ProPhoto table): print colors past sRGB are kept.", 0.0, 0.0),
    "Gold200_EDGE_Warm": ("Gold 200 Lab Print, warm", "edge",
                          "The Gold 200 Lab Print with a lab's warming: the printer's yellow filtration reduced by "
                          "2.5 CC (Kodak color-compensating units), as a lab warms a print with its filter pack. Grays "
                          "carry the warm cast; a choice offered as an option, not Kodak data. Otherwise the same as "
                          "Gold 200 Lab Print (Kodak E-7022 film, E-7020 EDGE paper). Wide color (ProPhoto table).", 2.5, 0.0),
    "Gold200_EDGE_Bright": ("Gold 200 Lab Print, bright", "edge",
                            "The Gold 200 Lab Print printed 2/3 stop lighter, as a lab does when asked for a lighter print: "
                            "the paper gets more light through the same negative, so midtones and shadows lighten (middle "
                            "gray at L* 66 instead of 50) and the highlights ease into the paper's white instead of "
                            "clipping. The amount is a choice; the tones follow Kodak's film and EDGE paper curves "
                            "(E-7022, E-7020). Wide color (ProPhoto table).", 0.0, BRIGHT_EV),
    "Gold200_EDGE_Warm_Bright": ("Gold 200 Lab Print, warm, bright", "edge",
                                 "The warm Gold 200 Lab Print (2.5 CC less yellow printer filtration) printed 2/3 stop "
                                 "lighter: midtones and shadows lighten (middle gray at L* 66), highlights ease into the "
                                 "paper's white. Warmth and lightness are choices; the tones follow Kodak's film and EDGE "
                                 "paper curves (E-7022, E-7020). Wide color (ProPhoto table).", 2.5, BRIGHT_EV),
}


def make_model(stem):
    """0.13.0: the model behind one profile (paper, optional warm_cc printer filtration, optional lighter print)."""
    _, paper, _, warm, ev = PROFILES[stem]
    return MD.GoldPrint(paper, warm_cc=warm, exposure_ev=ev)


DIV, PRIMARIES_PROPHOTO, GAMMA_SRGB, GAMUT_CLIP = 33, 2, 1, 0

# ---------------------------------------------------------------- color spaces for the LUTs
SRGB_TO_XYZ = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750],
                        [0.0193339, 0.1191920, 0.9503041]])
P3_TO_XYZ = np.array([[0.4865709, 0.2656677, 0.1982173], [0.2289746, 0.6917385, 0.0792869],
                      [0.0, 0.0451134, 1.0439444]])
BRADFORD_D65_D50 = np.array([[1.0478112, 0.0228866, -0.0501270], [0.0295424, 0.9904844, -0.0170491],
                             [-0.0092345, 0.0150436, 0.7521316]])
TO_PROPHOTO = {"sRGB": MD.XYZ_TO_PROPHOTO @ BRADFORD_D65_D50 @ SRGB_TO_XYZ,
               "Display P3": MD.XYZ_TO_PROPHOTO @ BRADFORD_D65_D50 @ P3_TO_XYZ,
               "ProPhoto": np.eye(3)}
CUBE_SPACES = (("sRGB", 33, ""), ("Display P3", 33, "Display P3"), ("ProPhoto", 65, "ProPhoto"))
# 0.13.1: the ProPhoto LUT is encoded as ProPhoto RGB documents are (ROMM / ISO 22028-2: gamma 1.8 with a linear toe),
# as the Kodachrome and T-MAX ProPhoto LUTs; 0.13.0 used the sRGB curve (Lightroom's internal encoding), which a
# Photoshop / other-app ProPhoto document does not use.
def romm_decode(v):
    v = np.asarray(v, float); return np.where(v < 16 / 512, v / 16, v ** 1.8)
def romm_encode(v):
    v = np.asarray(v, float); return np.where(v < 1 / 512, v * 16, np.maximum(v, 0) ** (1 / 1.8))
CURVE = {"sRGB": (MD.srgb_decode, MD.srgb_encode), "Display P3": (MD.srgb_decode, MD.srgb_encode),
         "ProPhoto": (romm_decode, romm_encode)}
SPACE_NOTE = {"sRGB": "Input and output: sRGB-encoded (sRGB / Rec.709 primaries). Colors past sRGB are clipped.",
              "Display P3": "Input and output: Display P3 (P3 primaries, D65, sRGB curve). Colors past P3 are clipped.",
              "ProPhoto": "Input and output: ProPhoto RGB (ROMM: D50, gamma 1.8), as ProPhoto RGB documents."}


def xml_esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def table_samples(model):
    g = np.linspace(0, 1, DIV)
    R, G, B = np.meshgrid(g, g, g, indexing="ij")                  # r outer, b inner
    out = model(np.stack([R, G, B], -1).reshape(-1, 3))
    v = np.round(np.clip(out, 0, 1) * 65535).astype(int)
    return [tuple(int(x) for x in row) for row in v], out


def write_xmp(path, name, desc, binary, key):
    enc = AT.encode(binary)
    fid = hashlib.md5(binary).hexdigest().upper()
    pid = uuid.uuid5(uuid.NAMESPACE_URL, "gold200-profile:" + key).hex.upper()   # stable across versions
    alt = lambda t: f"""
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{xml_esc(t)}</rdf:li>
    </rdf:Alt>
   """
    xmp = f'''<x:xmpmeta xmlns:x="adobe:ns:meta/" x:xmptk="Adobe XMP Core 7.0-c000 1.000000, 0000/00/00-00:00:00        ">
 <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
  <rdf:Description rdf:about=""
    xmlns:crs="http://ns.adobe.com/camera-raw-settings/1.0/"
   crs:PresetType="Look"
   crs:Cluster=""
   crs:UUID="{pid}"
   crs:SupportsAmount="True"
   crs:SupportsColor="True"
   crs:SupportsMonochrome="False"
   crs:SupportsHighDynamicRange="True"
   crs:SupportsNormalDynamicRange="True"
   crs:SupportsSceneReferred="True"
   crs:SupportsOutputReferred="True"
   crs:CameraModelRestriction=""
   crs:Copyright="{xml_esc(COPYRIGHT)}"
   crs:ContactInfo=""
   crs:Version="14.0"
   crs:ProcessVersion="11.0"
   crs:ConvertToGrayscale="False"
   crs:RGBTable="{fid}"
   crs:Table_{fid}="{xml_esc(enc)}"
   crs:HasSettings="True">
   <crs:Name>{alt(name)}</crs:Name>
   <crs:ShortName>{alt(name)}</crs:ShortName>
   <crs:SortName>{alt(name)}</crs:SortName>
   <crs:Group>{alt(GROUP)}</crs:Group>
   <crs:Description>{alt(desc)}</crs:Description>
  </rdf:Description>
 </rdf:RDF>
</x:xmpmeta>
'''
    with open(path, "w", newline="\n", encoding="utf-8") as f:
        f.write(xmp)


def cube_values(model, space, n):
    """LUT in `space`: input image in that space (that space's curve) -> output in that space."""
    g = np.linspace(0, 1, n)
    B_, G_, R_ = np.meshgrid(g, g, g, indexing="ij")                # red fastest in the file
    x = np.stack([R_.ravel(), G_.ravel(), B_.ravel()], 1)
    M = TO_PROPHOTO[space]
    dec, enc = CURVE[space]
    pp = dec(x) @ M.T
    out = MD.srgb_decode(model(MD.srgb_encode(np.clip(pp, 0, 1)))) @ np.linalg.inv(M).T
    return enc(np.clip(out, 0, 1))


def write_cube(path, title, vals, n, note):
    lines = [f'TITLE "{title}"', f"# {INSPIRED}. {COPYRIGHT}.", f"# {TM_NOTICE}", f"# {note} Model v{VERSION}.",
             f"LUT_3D_SIZE {n}", "DOMAIN_MIN 0.0 0.0 0.0", "DOMAIN_MAX 1.0 1.0 1.0"]
    lines += [f"{a:.6f} {b:.6f} {c:.6f}" for a, b, c in vals]
    with open(path, "w", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


def main():
    out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "release"))
    for sub in ("Profiles", "LUTs (cube)", "Presets", "Recipes"):
        shutil.rmtree(os.path.join(out, sub), ignore_errors=True)
        os.makedirs(os.path.join(out, sub))
    for stem, (name, paper, text, _, _ev) in PROFILES.items():
        model = make_model(stem)
        samples, _ = table_samples(model)
        binary = AT.build_binary(samples, DIV, PRIMARIES_PROPHOTO, GAMMA_SRGB, GAMUT_CLIP, 0.0, 2.0)
        write_xmp(os.path.join(out, "Profiles", f"{stem}.xmp"), name, f"{INSPIRED}. {text} Version {VERSION}.", binary, UUID_KEYS.get(stem, stem))
        for space, n, sub in CUBE_SPACES:
            d = os.path.join(out, "LUTs (cube)", sub); os.makedirs(d, exist_ok=True)
            fn = f"{stem}.cube" if not sub else f"{stem}_{space.replace(' ', '')}.cube"
            title = name if not sub else f"{name} ({space})"
            write_cube(os.path.join(d, fn), title, cube_values(model, space, n), n, SPACE_NOTE[space])
    for name, (desc, settings) in PR.presets().items():
        PR.write_preset(os.path.join(out, "Presets"), name, desc, settings, VERSION)
    PR.write_fill_flash(os.path.join(out, "Presets"), VERSION)   # 1.0: Mark's fill-flash preset (presets.py 1.8)
    PR.write_global_presets(os.path.join(out, "Presets"), VERSION)   # 1.1: G200 Film Sharpness (presets.py 1.9); 1.2: + 120 AA, Edge Burn, Reset (1.10)
    import recipes                                      # 1.3: three one-click recipes from the files just written
    recipes.write(VERSION, out)
    for f in ("LICENSE", "LICENSE-CONTENT", "LICENSING.md", "CHANGELOG.md"):
        if os.path.exists(os.path.join(HERE, f)):
            shutil.copy(os.path.join(HERE, f), os.path.join(out, f))
    import make_guide                                   # 0.13.0: the guide (reproducible PDF)
    make_guide.main(os.path.join(out, make_guide.OUT_NAME))
    print("built:", out)


if __name__ == "__main__":
    main()
