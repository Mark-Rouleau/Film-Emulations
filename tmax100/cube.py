#!/usr/bin/env python3
"""Write each profile as .cube 3D LUTs for software other than Lightroom/Camera Raw.

cube.py 1.1 (0.18.0, 2026-12-01): LUTs in three color spaces, as the Kodachrome and Gold 200 releases. A .cube has
no color-space tag: the host app feeds it the document's RGB numbers, so each LUT must be built for the space it is
used in. Measured (0.18.0): the sRGB LUT in a ProPhoto document misplaces grays by up to ~4 L* (about 3 at 5 % and
18 % gray), and filtered colors shift too. (1.0, 0.13.0, kept as old/cube_1_0.py: sRGB only.)
  cubes/<name>.cube                        sRGB / Rec.709 (sRGB curve), 33 points - unchanged from 1.0
  cubes/Display P3/<name>_DisplayP3.cube   Display P3 (P3 primaries, D65, sRGB curve), 33 points
  cubes/ProPhoto/<name>_ProPhoto.cube      ProPhoto RGB as documents use it (ROMM: D50, gamma 1.8 with linear toe),
                                           65 points (33 points: Red filter up to 10 levels off between nodes,
                                           65 points: 5.7; trilinear vs the model, 20,000 random colors)

Same model as the profiles (spectral gray mix in linear ProPhoto, then the film + paper tone curve). Input is
converted to linear ProPhoto (D50; Bradford from D65) inside the LUT; output is the profile's gray, encoded in the
same space's curve (R = G = B). 33 or 65 points per axis, red fastest, values 0-1.
"""
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B, tone as T

__version__ = "1.1"
SIZE = 33                                           # sRGB and Display P3
SRGB_TO_XYZ = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750],
                        [0.0193339, 0.1191920, 0.9503041]])
P3_TO_XYZ = np.array([[0.4865709, 0.2656677, 0.1982173], [0.2289746, 0.6917385, 0.0792869],
                      [0.0, 0.0451134, 1.0439444]])
BRADFORD_D65_D50 = np.array([[1.0478112, 0.0228866, -0.0501270], [0.0295424, 0.9904844, -0.0170491],
                             [-0.0092345, 0.0150436, 0.7521316]])
SRGB_TO_PROPHOTO = B.XYZ_TO_PROPHOTO @ BRADFORD_D65_D50 @ SRGB_TO_XYZ
P3_TO_PROPHOTO = B.XYZ_TO_PROPHOTO @ BRADFORD_D65_D50 @ P3_TO_XYZ

def pp_dec(v):                                      # ROMM / ProPhoto RGB encoding (ISO 22028-2)
    v = np.asarray(v, float); return np.where(v < 16 / 512, v / 16, v ** 1.8)

def pp_enc(v):
    v = np.asarray(v, float); return np.where(v < 1 / 512, v * 16, np.maximum(v, 0) ** (1 / 1.8))

# space: (folder, file suffix, points, decode, to linear ProPhoto, encode of the output gray from linear Y, note)
SPACES = {
    "sRGB": ("", "", 33, T.srgb_decode, SRGB_TO_PROPHOTO, lambda y: T.srgb_encode(y),
             "Input and output: sRGB-encoded (sRGB / Rec.709 primaries). Use in sRGB documents and Rec.709 video."),
    "Display P3": ("Display P3", "_DisplayP3", 33, T.srgb_decode, P3_TO_PROPHOTO, lambda y: T.srgb_encode(y),
                   "Input and output: Display P3 (P3 primaries, D65, sRGB curve). Use in Display P3 documents."),
    "ProPhoto": ("ProPhoto", "_ProPhoto", 65, pp_dec, np.eye(3), pp_enc,
                 "Input and output: ProPhoto RGB (ROMM: D50, gamma 1.8). Use in ProPhoto RGB documents."),
}

def gray_from(rgb_enc, w, tone_fn, space="sRGB"):
    """Document-space RGB (encoded) -> the profile's gray, encoded in the same space."""
    _, _, _, dec, to_pp, enc, _ = SPACES[space]
    lin = dec(np.clip(rgb_enc, 0, 1)) @ to_pp.T
    lin = np.clip(lin, 0, None)                    # sRGB / P3 input is inside ProPhoto; guard rounding
    g = tone_fn(T.srgb_encode(np.maximum(lin @ w, 0.0)))          # the profile's output (sRGB-curve gray)
    return g if space != "ProPhoto" else enc(T.srgb_decode(g))

def gray_from_srgb(rgb_enc, w, tone_fn):           # 1.0 interface (sRGB), kept for callers
    return gray_from(rgb_enc, w, tone_fn, "sRGB")

def cube_text(title, w, tone_fn, space="sRGB"):
    n = SPACES[space][2]
    g = np.linspace(0, 1, n)
    B_, G_, R_ = np.meshgrid(g, g, g, indexing="ij")          # red fastest in the file
    rgb = np.stack([R_.ravel(), G_.ravel(), B_.ravel()], 1)
    y = gray_from(rgb, w, tone_fn, space)
    lines = [f'TITLE "{title}"', f"# {B.INSPIRED}. {B.COPYRIGHT}.", f"# {B.TM_NOTICE}",
             f"# {SPACES[space][6]} Model v{B.VERSION}." if space != "sRGB" else
             f"# Input and output: sRGB-encoded. Model v{B.VERSION}.",
             f"LUT_3D_SIZE {n}", "DOMAIN_MIN 0.0 0.0 0.0", "DOMAIN_MAX 1.0 1.0 1.0"]
    lines += [f"{v:.6f} {v:.6f} {v:.6f}" for v in y]
    return "\n".join(lines) + "\n"

def cube_path(name, space):
    folder, suffix = SPACES[space][0], SPACES[space][1]
    return os.path.join(HERE, "cubes", folder, name.replace(" ", "_") + suffix + ".cube")

def main():
    out = os.path.join(HERE, "cubes")
    for space in SPACES:
        d = os.path.join(out, SPACES[space][0]); os.makedirs(d, exist_ok=True)
        for f in os.listdir(d):
            if f.endswith(".cube"): os.remove(os.path.join(d, f))
    n = 0
    for fk in B.FILMS:                                   # same loop and full-precision fits as build.py
        film = B.load_film(fk)
        fits = {filt: B.fit(film, trans) for filt, (trans, _) in B.FILTERS.items()}
        for dkey, dsuffix, dlabel, curve, ei, group, dtext in B.DEVS:
            tone_fn = B.tone_for(dkey, curve, ei)
            for filt in B.FILTERS:
                name = f"{B.FILM_SHORT[fk]} {dlabel}{B.FILTER_LABELS[filt]}"
                for space in SPACES:
                    title = name if space == "sRGB" else f"{name} ({space})"
                    with open(cube_path(name, space), "w", newline="\n") as f:
                        f.write(cube_text(title, fits[filt][0], tone_fn, space))
                    n += 1
    print(f"{n} cubes written to cubes/ (sRGB, Display P3, ProPhoto)")

if __name__ == "__main__":
    main()
