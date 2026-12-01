#!/usr/bin/env python3
"""Write each profile as a .cube 3D LUT (v0.13.0) for software other than Lightroom/Camera Raw.

Same model as the profiles (spectral gray mix in linear ProPhoto, then the film + paper tone curve),
but the LUT's input and output are sRGB-encoded (the usual convention for .cube LUTs in Photoshop,
Affinity, Capture One, DaVinci Resolve, etc.). Input sRGB (D65) is converted to linear ProPhoto (D50,
Bradford) inside the LUT. 33 points per axis, red fastest, values 0-1.
"""
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B, tone as T

SIZE = 33
SRGB_TO_XYZ = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750],
                        [0.0193339, 0.1191920, 0.9503041]])
BRADFORD_D65_D50 = np.array([[1.0478112, 0.0228866, -0.0501270], [0.0295424, 0.9904844, -0.0170491],
                             [-0.0092345, 0.0150436, 0.7521316]])
SRGB_TO_PROPHOTO = B.XYZ_TO_PROPHOTO @ BRADFORD_D65_D50 @ SRGB_TO_XYZ

def gray_from_srgb(rgb_enc, w, tone_fn):
    lin = T.srgb_decode(np.clip(rgb_enc, 0, 1)) @ SRGB_TO_PROPHOTO.T
    lin = np.clip(lin, 0, None)                    # sRGB input is inside ProPhoto; guard rounding
    return tone_fn(T.srgb_encode(np.maximum(lin @ w, 0.0)))

def cube_text(title, w, tone_fn):
    g = np.linspace(0, 1, SIZE)
    B_, G_, R_ = np.meshgrid(g, g, g, indexing="ij")          # red fastest in the file
    rgb = np.stack([R_.ravel(), G_.ravel(), B_.ravel()], 1)
    y = gray_from_srgb(rgb, w, tone_fn)
    lines = [f'TITLE "{title}"', f"# {B.INSPIRED}. {B.COPYRIGHT}.", f"# {B.TM_NOTICE}",
             f"# Input and output: sRGB-encoded. Model v{B.VERSION}.", f"LUT_3D_SIZE {SIZE}",
             "DOMAIN_MIN 0.0 0.0 0.0", "DOMAIN_MAX 1.0 1.0 1.0"]
    lines += [f"{v:.6f} {v:.6f} {v:.6f}" for v in y]
    return "\n".join(lines) + "\n"

def main():
    out = os.path.join(HERE, "cubes"); os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.endswith(".cube"): os.remove(os.path.join(out, f))
    n = 0
    for fk in B.FILMS:                                   # same loop and full-precision fits as build.py
        film = B.load_film(fk)
        fits = {filt: B.fit(film, trans) for filt, (trans, _) in B.FILTERS.items()}
        for dkey, dsuffix, dlabel, curve, ei, group, dtext in B.DEVS:
            tone_fn = B.tone_for(dkey, curve, ei)
            for filt in B.FILTERS:
                name = f"{B.FILM_SHORT[fk]} {dlabel}{B.FILTER_LABELS[filt]}"
                with open(os.path.join(out, name.replace(" ", "_") + ".cube"), "w", newline="\n") as f:
                    f.write(cube_text(name, fits[filt][0], tone_fn))
                n += 1
    print(f"{n} cubes written to cubes/")

if __name__ == "__main__":
    main()
