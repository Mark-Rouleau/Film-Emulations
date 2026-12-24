#!/usr/bin/env python3
"""build.py [OUT_DIR] - builds the Ektachrome release folder (default: release/): the profile, its .cube LUTs in three
color spaces, the presets and the license / changelog files.

Profile "E64 Slide": a fresh, unfaded KODAK EKTACHROME 64 slide (first E-6 generation, 1977) rendered from Kodak's
published data (E-77, data sheet DS-14) by src/ekta_model.py 0.6: the film's own cast relative to films Kodak rated
neutral (keep_cast="relative"), sized to Kodak's own CC05Y advice for bluish slides (cast_scale=CC05_SCALE), and a
dark-blue hue correction fitted to stated-E64 slide scans (blues=True), greens at the strength Kodachrome's slide archives set (greens); see the model's notes. Wide color: a 33-point table in ProPhoto primaries with the sRGB curve,
written in Lightroom's RGBTable format by gold200/adobe_table.py, as Gold 200 and TC.

Profile "E64 Dye-Bleach Print" (1.1): that slide printed on a silver-dye bleach material, src/dye_bleach.py 1.2 (strong reds keep the slide's detail; greens as the material prints them at middle gray).
Profile "E64 Magazine Print" (1.1): that slide on a magazine page, src/magazine_page.py 1.0 (a preset in 1.0).

Revision history
  1.2  2026-12-24  E64 Dye-Bleach Print: strong reds keep the slide's detail, greens keep the material's character without going artificial (src/dye_bleach.py 1.2). E64 Slide, and so E64 Magazine Print: milder greens (src/ekta_model.py 0.6). 1.1 kept in old/.
  1.1  2026-12-23  E64 Dye-Bleach Print; E64 Magazine Print as a profile (was a preset); E64 Slide with real reds and Adobe Standard's own color (model 0.5). 1.0 kept in old/.
  0.1  2026-12-20  first version (test build, not released).
  0.2  2026-12-20  E64 Film Sharpness (presets.py 0.2).
  0.3  2026-12-20  model 0.4: CC05-sized relative cast and dark-blue correction (Mark: "significantly better").
  0.4  2026-12-21  E64 Magazine Print (presets.py 0.3).
  0.8  2026-12-21  CHANGELOG in the first person.
  1.0  2026-12-21  first release (Mark: "let's publish").
  0.7  2026-12-21  guide 1.1 (first person; two questions removed).
  0.6  2026-12-21  the guide (make_guide.py 1.0), written last from the files just built.
  0.5  2026-12-21  recipes (recipes.py 0.1): E64 Slide 35mm, E64 Magazine Print 35mm, written from the files just built.
"""
import sys, os, hashlib, uuid, shutil
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(1, os.path.join(HERE, "src")); sys.path.insert(2, os.path.join(HERE, "..", "gold200"))
import ekta_model as EM      # src/ekta_model.py
import dye_bleach as DB      # src/dye_bleach.py
import magazine_page as MP    # src/magazine_page.py
import model as MD           # gold200/model.py: sRGB curve, ProPhoto matrices
import adobe_table as AT     # gold200/adobe_table.py: Lightroom RGBTable encoder

VERSION = "1.2"
FILM = "ektachrome64_1977"
INSPIRED = "Inspired by Kodak EKTACHROME 64 film (1977)"
TM_NOTICE = ("Kodak and Ektachrome are trademarks of their respective owners. This independent project is not affiliated "
             "with, sponsored or endorsed by Eastman Kodak Company or Kodak Alaris.")
COPYRIGHT = "(c) 2026 Mark Rouleau. Profiles licensed CC BY-NC 4.0"
GROUP = "Ektachrome"
DIV, PRIMARIES_PROPHOTO, GAMMA_SRGB, GAMUT_CLIP = 33, 2, 1, 0
PROFILES = {   # stem: (name, description)
    "E64_Slide": ("E64 Slide",
        "A fresh, unfaded EKTACHROME 64 slide of the first E-6 generation, from Kodak's 1977 data: the film's spectral "
        "sensitivities, characteristic curves and dyes, seen as a slide. Middle gray where Kodak's speed point puts an "
        "average metered scene. Grays keep a slight cool, cyan-blue cast - the film's own, relative to films Kodak rated "
        "neutral, sized to Kodak's 1977 advice for bluish slides (a CC05Y filter); white stays white and black stays "
        "black. Dark blues corrected toward blue to match identified EKTACHROME 64 slides. Greens at 0.83 of the strength the data alone give, a factor borrowed from Kodachrome's slide archives. Wide color (ProPhoto table)."),
    "E64_Dye_Bleach_Print": ("E64 Dye-Bleach Print",
        "The same EKTACHROME 64 slide printed directly on a silver-dye bleach material, the glossy, contrasty print of darkrooms and "
        "galleries: from the maker's published curves, sensitivity and dyes, at the contrast published for its medium-grade paper. "
        "Deeper shadows, brighter highlights, stronger reds that keep the slide's detail, and bolder greens that stay natural in the shadows (two printing choices). Neutral grays, full black and white. Wide color (ProPhoto table)."),
    "E64_Magazine_Print": ("E64 Magazine Print",
        "The same EKTACHROME 64 slide as a magazine printed it, offset on coated paper, from the published characterization of that "
        "printing (FOGRA39 / ISO 12647-2). The page's black is far lighter than the slide's (density 1.96 against 2.98), and colors "
        "its inks cannot reach lose saturation; paper white stays white. Not one magazine or year. Replaces the preset of the same "
        "name in version 1.0. Wide color (ProPhoto table)."),
}
UUID_KEY = {"E64_Slide": "E64_Slide", "E64_Dye_Bleach_Print": "E64_Dye_Bleach_Print", "E64_Magazine_Print": "E64_Magazine_Print"}

SRGB_TO_XYZ = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
P3_TO_XYZ = np.array([[0.4865709, 0.2656677, 0.1982173], [0.2289746, 0.6917385, 0.0792869], [0.0, 0.0451134, 1.0439444]])
BRADFORD_D65_D50 = np.array([[1.0478112, 0.0228866, -0.0501270], [0.0295424, 0.9904844, -0.0170491], [-0.0092345, 0.0150436, 0.7521316]])
TO_PROPHOTO = {"sRGB": MD.XYZ_TO_PROPHOTO @ BRADFORD_D65_D50 @ SRGB_TO_XYZ,
               "Display P3": MD.XYZ_TO_PROPHOTO @ BRADFORD_D65_D50 @ P3_TO_XYZ, "ProPhoto": np.eye(3)}
CUBE_SPACES = (("sRGB", 33, ""), ("Display P3", 33, "Display P3"), ("ProPhoto", 65, "ProPhoto"))


def romm_decode(v):
    v = np.asarray(v, float); return np.where(v < 16 / 512, v / 16, np.maximum(v, 0) ** 1.8)


def romm_encode(v):
    v = np.asarray(v, float); return np.where(v < 1 / 512, v * 16, np.maximum(v, 0) ** (1 / 1.8))


CURVE = {"sRGB": (MD.srgb_decode, MD.srgb_encode), "Display P3": (MD.srgb_decode, MD.srgb_encode), "ProPhoto": (romm_decode, romm_encode)}
SPACE_NOTE = {"sRGB": "Input and output: sRGB-encoded (sRGB / Rec.709 primaries). Colors past sRGB are clipped.",
              "Display P3": "Input and output: Display P3 (P3 primaries, D65, sRGB curve). Colors past P3 are clipped.",
              "ProPhoto": "Input and output: ProPhoto RGB (ROMM: D50, gamma 1.8), as ProPhoto RGB documents."}


MODEL_OPTS = dict(keep_cast="relative", cast_scale=EM.CC05_SCALE, blues=True, film_maps=True, greens=EM.GREEN["scale"])   # 1.1: film_maps; 1.2: greens


def make_model(stem):
    """Profile function: Adobe Standard display value (ProPhoto primaries, sRGB curve) -> output in the same encoding."""
    m = EM.EktaSlide(FILM, **MODEL_OPTS)
    if stem == "E64_Dye_Bleach_Print":
        m = DB.DyeBleachPrint(m)
    if stem == "E64_Magazine_Print":
        m = MP.MagazinePage(m)
    return lambda disp: MD.srgb_encode(np.maximum(m.render(np.asarray(disp, float)), 0))


def xml_esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def table_samples(model):
    g = np.linspace(0, 1, DIV)
    R, G, B = np.meshgrid(g, g, g, indexing="ij")
    out = model(np.stack([R, G, B], -1).reshape(-1, 3))
    v = np.round(np.clip(out, 0, 1) * 65535).astype(int)
    return [tuple(int(x) for x in row) for row in v], out


def write_xmp(path, name, desc, binary, key):
    enc = AT.encode(binary)
    fid = hashlib.md5(binary).hexdigest().upper()
    pid = uuid.uuid5(uuid.NAMESPACE_URL, "ektachrome-profile:" + key).hex.upper()   # stable across versions
    alt = lambda t: f'\n    <rdf:Alt>\n     <rdf:li xml:lang="x-default">{xml_esc(t)}</rdf:li>\n    </rdf:Alt>\n   '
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
    M = TO_PROPHOTO[space]; dec, enc = CURVE[space]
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
    for sub in ("Profiles", "LUTs (cube)", "Presets"):
        shutil.rmtree(os.path.join(out, sub), ignore_errors=True)
        os.makedirs(os.path.join(out, sub))
    for stem, (name, text) in PROFILES.items():
        model = make_model(stem)
        samples, _ = table_samples(model)
        binary = AT.build_binary(samples, DIV, PRIMARIES_PROPHOTO, GAMMA_SRGB, GAMUT_CLIP, 0.0, 2.0)
        write_xmp(os.path.join(out, "Profiles", f"{stem}.xmp"), name, f"{INSPIRED}. {text} Version {VERSION}.", binary, UUID_KEY[stem])
        for space, n, sub in CUBE_SPACES:
            d = os.path.join(out, "LUTs (cube)", sub); os.makedirs(d, exist_ok=True)
            fn = f"{stem}.cube" if not sub else f"{stem}_{space.replace(' ', '')}.cube"
            title = name if not sub else f"{name} ({space})"
            write_cube(os.path.join(d, fn), title, cube_values(model, space, n), n, SPACE_NOTE[space])
    import importlib.util                               # gold200/ and tc/ also have presets.py: load ours by path
    spec = importlib.util.spec_from_file_location("ektachrome_presets", os.path.join(HERE, "presets.py"))
    PR = importlib.util.module_from_spec(spec); spec.loader.exec_module(PR)
    PR.write_presets(os.path.join(out, "Presets"), VERSION)
    spec = importlib.util.spec_from_file_location("ektachrome_recipes", os.path.join(HERE, "recipes.py"))   # 0.5
    RC = importlib.util.module_from_spec(spec); spec.loader.exec_module(RC)
    RC.write(VERSION, out)
    for f in ("LICENSE", "LICENSE-CONTENT", "LICENSING.md", "CHANGELOG.md"):
        if os.path.exists(os.path.join(HERE, f)):
            shutil.copy(os.path.join(HERE, f), os.path.join(out, f))
    with open(os.path.join(HERE, "release_README.txt"), encoding="utf-8") as f:
        txt = f.read().replace("{VERSION}", VERSION)
    with open(os.path.join(out, "README.txt"), "w", newline="\n", encoding="utf-8") as f:
        f.write(txt)
    spec = importlib.util.spec_from_file_location("ektachrome_guide", os.path.join(HERE, "make_guide.py"))   # 0.6
    MG = importlib.util.module_from_spec(spec); spec.loader.exec_module(MG)
    MG.main(os.path.join(out, MG.OUT_NAME))
    print("built:", out)


if __name__ == "__main__":
    main()
