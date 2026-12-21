#!/usr/bin/env python3
"""build_test.py OUT_DIR - test build of the EKTACHROME 64 (1977) slide profile from ekta_model.py, for Mark's Lightroom
test. Not a release: test names, own UUIDs, no presets, no guide.

Writes OUT_DIR/Profiles/E64_Slide_as_shot_test_<v>.xmp (33-point table, ProPhoto primaries, sRGB curve, as TC / Gold 200) and
OUT_DIR/LUTs/E64_Slide_as_shot_test_<v>_ProPhoto.cube (65 points, ROMM gamma 1.8), plus a short README.txt.

Revision history
  0.1  2026-12-20  first version (model 0.1: Kodak's E-77 data, no corrections).
  0.2  2026-12-20  builds "E64 Slide as shot test 0.2" (model 0.2, keep_cast=True) only; the neutral profile is
                   unchanged from 0.1.
"""
import sys, os, hashlib, uuid
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(1, os.path.join(HERE, "..", "..", "gold200"))
import ekta_model as EM
import model as MD
import adobe_table as AT

TEST = "0.2"
FILM = "ektachrome64_1977"
NAME = f"E64 Slide as shot test {TEST}"
GROUP = "Ektachrome test"
COPYRIGHT = "(c) 2026 Mark Rouleau. Profiles licensed CC BY-NC 4.0"
INSPIRED = "Inspired by Kodak EKTACHROME 64 film (1977)"
DIV, PRIMARIES_PROPHOTO, GAMMA_SRGB, GAMUT_CLIP = 33, 2, 1, 0


def xml_esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def write_xmp(path, name, desc, binary, key):
    enc = AT.encode(binary); fid = hashlib.md5(binary).hexdigest().upper()
    pid = uuid.uuid5(uuid.NAMESPACE_URL, "ektachrome-test:" + key).hex.upper()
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
    open(path, "w", newline="\n", encoding="utf-8").write(xmp)


def romm_dec(v): return np.where(v < 16 / 512, v / 16, np.abs(v) ** 1.8)
def romm_enc(v): return np.where(v < 1 / 512, v * 16, np.abs(v) ** (1 / 1.8))


def main(out):
    m = EM.EktaSlide(FILM, keep_cast=True)
    model = lambda disp: MD.srgb_encode(np.maximum(m.render(disp), 0))
    os.makedirs(os.path.join(out, "Profiles"), exist_ok=True); os.makedirs(os.path.join(out, "LUTs"), exist_ok=True)
    g = np.linspace(0, 1, DIV); R, G_, B = np.meshgrid(g, g, g, indexing="ij")
    o = model(np.stack([R, G_, B], -1).reshape(-1, 3))
    over = int((o > 1).any(1).sum()); print(f"table nodes past ProPhoto white (clipped): {over} of {len(o)}")
    v = np.round(np.clip(o, 0, 1) * 65535).astype(int)
    binary = AT.build_binary([tuple(int(x) for x in r) for r in v], DIV, PRIMARIES_PROPHOTO, GAMMA_SRGB, GAMUT_CLIP, 0.0, 2.0)
    desc = (f"{INSPIRED}. TEST BUILD {TEST}, not a release. A fresh, unfaded EKTACHROME 64 slide from Kodak's 1977 data "
            "(E-77): spectral sensitivity, characteristic curves, dyes. Middle gray at Kodak's speed point for an average "
            "metered scene. Grays keep the film's own cool cast as Kodak's data give it (cyan-blue midtones); white stays white. No corrections. Wide color (ProPhoto table).")
    write_xmp(os.path.join(out, "Profiles", f"E64_Slide_as_shot_test_{TEST}.xmp"), NAME, desc, binary, f"E64_Slide_as_shot_{TEST}")
    n = 65; gg = np.linspace(0, 1, n); B_, G2, R_ = np.meshgrid(gg, gg, gg, indexing="ij")
    x = np.stack([R_.ravel(), G2.ravel(), B_.ravel()], 1)
    vals = romm_enc(np.clip(MD.srgb_decode(model(MD.srgb_encode(np.clip(romm_dec(x), 0, 1)))), 0, 1))
    with open(os.path.join(out, "LUTs", f"E64_Slide_as_shot_test_{TEST}_ProPhoto.cube"), "w", newline="\n") as f:
        f.write(f'TITLE "{NAME} (ProPhoto)"\n# {INSPIRED}. {COPYRIGHT}.\n# Input and output: ProPhoto RGB (ROMM, gamma 1.8). Test build.\n'
                f"LUT_3D_SIZE {n}\nDOMAIN_MIN 0.0 0.0 0.0\nDOMAIN_MAX 1.0 1.0 1.0\n")
        f.write("\n".join(f"{a:.6f} {b:.6f} {c:.6f}" for a, b, c in vals) + "\n")
    open(os.path.join(out, "README.txt"), "w", newline="\n").write(
        f"{NAME} - test build, not a release.\n\n"
        "Install: Lightroom Classic, Develop > Profile Browser (+) > Import Profiles, choose Profiles/E64_Slide_as_shot_test_*.xmp.\n"
        "It appears in the group \"Ektachrome test\".\n\nUse: set Exposure only (leave the other tone sliders at 0), white balance "
        "so grays are neutral, then pick the profile.\n\nModel 0.1: Kodak's 1977 data for EKTACHROME 64 Professional, "
        "no corrections, no grain, no fading.\n")


if __name__ == "__main__":
    main(sys.argv[1])
