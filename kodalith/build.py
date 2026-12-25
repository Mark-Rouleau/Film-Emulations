#!/usr/bin/env python3
"""build.py [OUT_DIR] - builds the Kodalith release folder (default: release/): two black-and-white profiles, their .cube
LUTs in three color spaces, presets, recipes, guide and license files. The model is src/kodalith_model.py; Lightroom's
table format, the profile writer's layout and the ProPhoto matrices are tmax100's.

Revision history
  1.0  2026-12-25  first release build. Tables identical to the private test profiles 0.1 / 0.2 that were tried in Lightroom.
"""
import hashlib, importlib.util, os, shutil, sys, uuid
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import kodalith_model as KM
TB, T, AT = KM.TB, KM.T, KM.TB.AT

VERSION = "1.0"
INSPIRED = "Inspired by Kodak Kodalith Ortho film"
TM_NOTICE = ("Kodak and Kodalith are trademarks of their respective owners. This independent project is not affiliated "
             "with, sponsored or endorsed by Eastman Kodak Company or Kodak Alaris.")
COPYRIGHT = "(c) 2026 Mark Rouleau. Profiles licensed CC BY-NC 4.0"
GROUP = "Kodalith"
DIV = 33
STANDIN = ("Color response from a sister Kodak orthochromatic film (EL Camera Film), because none was found for Kodalith itself: "
           "reds go black, oranges dark, greens and yellows light.")
PROFILES = {   # stem: (name, look, description)
    "Kodalith_D-11_Scan": ("Kodalith D-11 Scan", "scan",
        "High-contrast black and white: Kodalith developed in D-11 for 2 minutes, from Kodak's published curve, as a scan of the "
        "negative's whole density range. Deep blacks, clean whites, about 3 stops of gray between them. " + STANDIN),
    "Kodalith_D-11_Print": ("Kodalith D-11 Print", "print",
        "The same negative printed on ordinary grade 2 paper: nearly pure black and white, with about 1 stop of gray. A graphic "
        "look; small changes in Exposure decide what goes black or white. " + STANDIN),
}
SRGB_TO_XYZ = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
P3_TO_XYZ = np.array([[0.4865709, 0.2656677, 0.1982173], [0.2289746, 0.6917385, 0.0792869], [0.0, 0.0451134, 1.0439444]])
BRADFORD_D65_D50 = np.array([[1.0478112, 0.0228866, -0.0501270], [0.0295424, 0.9904844, -0.0170491], [-0.0092345, 0.0150436, 0.7521316]])
TO_PROPHOTO = {"sRGB": TB.XYZ_TO_PROPHOTO @ BRADFORD_D65_D50 @ SRGB_TO_XYZ,
               "Display P3": TB.XYZ_TO_PROPHOTO @ BRADFORD_D65_D50 @ P3_TO_XYZ, "ProPhoto": np.eye(3)}
CUBE_SPACES = (("sRGB", 33, ""), ("Display P3", 33, "Display P3"), ("ProPhoto", 65, "ProPhoto"))
def romm_decode(v):
    v = np.asarray(v, float); return np.where(v < 16 / 512, v / 16, np.maximum(v, 0) ** 1.8)
def romm_encode(v):
    v = np.asarray(v, float); return np.where(v < 1 / 512, v * 16, np.maximum(v, 0) ** (1 / 1.8))
CURVE = {"sRGB": (T.srgb_decode, T.srgb_encode), "Display P3": (T.srgb_decode, T.srgb_encode), "ProPhoto": (romm_decode, romm_encode)}
SPACE_NOTE = {"sRGB": "Input and output: sRGB-encoded (sRGB / Rec.709 primaries).",
              "Display P3": "Input and output: Display P3 (P3 primaries, D65, sRGB curve).",
              "ProPhoto": "Input and output: ProPhoto RGB (ROMM: D50, gamma 1.8), as ProPhoto RGB documents."}

def load(name, fn):                      # other films have files of the same names: load ours by path
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, fn)); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m); return m

def table_samples(model, look):
    g = np.linspace(0, 1, DIV); X = np.stack(np.meshgrid(g, g, g, indexing="ij"), -1).reshape(-1, 3)
    return [(int(a),) * 3 for a in np.round(model.render(X, look) * 65535)]

def write_profile(path, stem, model):
    name, look, text = PROFILES[stem]
    binary = AT.build_binary(table_samples(model, look), DIV, 2, 1, 0, 0.0, 2.0)
    TB.write_xmp(path, name, GROUP, f"{INSPIRED}. {text} Version {VERSION}.", COPYRIGHT, binary, uuid_key="")
    pid = uuid.uuid5(uuid.NAMESPACE_URL, "kodalith-profile:" + stem).hex.upper()        # stable across versions
    import re
    x = open(path, encoding="utf-8").read(); x, n = re.subn(r'crs:UUID="[^"]*"', f'crs:UUID="{pid}"', x); assert n == 1
    with open(path, "w", newline="\n", encoding="utf-8") as f: f.write(x)

def cube_values(model, look, space, n):
    g = np.linspace(0, 1, n); B_, G_, R_ = np.meshgrid(g, g, g, indexing="ij")          # red fastest
    x = np.stack([R_.ravel(), G_.ravel(), B_.ravel()], 1); dec, enc = CURVE[space]
    y = model.render(T.srgb_encode(np.clip(dec(x) @ TO_PROPHOTO[space].T, 0, 1)), look)
    return enc(T.srgb_decode(y))

def write_cube(path, title, vals, n, note):
    head = [f'TITLE "{title}"', f"# {INSPIRED}. {COPYRIGHT}.", f"# {TM_NOTICE}", f"# {note} Model v{VERSION}.",
            f"LUT_3D_SIZE {n}", "DOMAIN_MIN 0.0 0.0 0.0", "DOMAIN_MAX 1.0 1.0 1.0"]
    with open(path, "w", newline="\n") as f: f.write("\n".join(head + [f"{v:.6f} {v:.6f} {v:.6f}" for v in vals]) + "\n")

def main():
    out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "release"))
    for sub in ("Profiles", "LUTs (cube)", "Presets", "Recipes"):
        shutil.rmtree(os.path.join(out, sub), ignore_errors=True); os.makedirs(os.path.join(out, sub))
    model = KM.Kodalith()
    for stem, (name, look, _) in PROFILES.items():
        write_profile(os.path.join(out, "Profiles", f"{stem}.xmp"), stem, model)
        for space, n, sub in CUBE_SPACES:
            d = os.path.join(out, "LUTs (cube)", sub); os.makedirs(d, exist_ok=True)
            fn = f"{stem}.cube" if not sub else f"{stem}_{space.replace(' ', '')}.cube"
            write_cube(os.path.join(d, fn), name if not sub else f"{name} ({space})", cube_values(model, look, space, n), n, SPACE_NOTE[space])
    load("kodalith_presets", "presets.py").write(out, VERSION)
    for f in ("LICENSE", "LICENSE-CONTENT", "LICENSING.md", "CHANGELOG.md"): shutil.copy(os.path.join(HERE, f), os.path.join(out, f))
    with open(os.path.join(HERE, "release_README.txt"), encoding="utf-8") as f: txt = f.read().replace("{VERSION}", VERSION)
    with open(os.path.join(out, "README.txt"), "w", newline="\n", encoding="utf-8") as f: f.write(txt)
    MG = load("kodalith_guide", "make_guide.py"); MG.main(os.path.join(out, MG.OUT_NAME))
    print("built:", out)

if __name__ == "__main__": main()
