"""dye_bleach.py 1.0 (2026-12-23, Ektachrome 1.1) - E64 Slide printed on a silver-dye bleach material.

The slide is a color filter in front of the print material, so the print is a second photograph, not an adjustment of the slide:
  1. the slide's transmittance spectrum (ekta_model.EktaSlide: its dye amounts and Kodak's dye spectra);
  2. what the material's three layers receive through it (data/dye_bleach_sensitivity.csv), the printer's three color settings chosen
     so that middle gray prints neutral and as bright as it is on the slide;
  3. the material's curves (data/dye_bleach_characteristic.csv), Status A densities, direct positive: more light, less dye;
  4. Status A -> dye amounts (data/dye_bleach_statusA_map.csv) -> its dyes' color (data/dye_bleach_dyes.csv) under 5003 K;
  5. grays neutral, the print of the slide's maximum density -> black, clear slide -> white (the printing decision of every profile
     here); then the slide's dark-blue correction. The slide's own cool cast is not printed: a lab balances the print.
Contrast. The curves are those of the maker's film version of the material; the paper version was softer. The exposure axis is
stretched so that the neutral curve lands between the two figures Ilford published for its medium-grade paper: midtone contrast 1.15
(factor 0.704) and exposure range 2.05 (0.663). CONTRAST is their geometric mean. The two prints differ nowhere visibly on six photos.
Not modeled: contrast masks, which printers often used to hold shadows; surface gloss; the paper base.
The profile keeps every smoothness limit of the project (largest step between table nodes 14.8, limit 15).
"""
import numpy as np
from scipy.optimize import least_squares
import ekta_model as EM
G = EM.G
CONTRAST = (0.704 * 0.663) ** 0.5
PIVOT = 1.85                                  # log exposure the stretch turns about (only shifts the printer settings)


def material(contrast=CONTRAST):
    _, c = EM._csv("dye_bleach_characteristic.csv"); return PIVOT + (c[:, 0] - PIVOT) / contrast, c[:, 1:4].T


class DyeBleachPrint:
    def __init__(self, slide, contrast=CONTRAST):
        self.slide = slide; self.H, self.D = material(contrast)
        _, a = EM._csv("dye_bleach_sensitivity.csv"); S = 10 ** a[:, 1:4].T; self.S = S / S.sum(1, keepdims=True)
        _, a = EM._csv("dye_bleach_dyes.csv"); self.dyes = a[:, 1:4].T; self.terms, self.coef = EM._statusA_map("dye_bleach")
        W = self.color(np.zeros((1, 3)))[0]; mid = np.full((1, 3), 0.18); e = self.received(mid)[0]
        Y = lambda sc: float(slide.raw(sc)[0] @ EM.YW); want = Y(mid) / Y(np.full((1, 3), 1e3))
        self.printer = least_squares(lambda o: np.log(self.color(self.amounts((e + o)[None]))[0] / W / want), PIVOT - e).x
        v = np.linspace(0, 1, 257); r = self.raw(G.display_to_scene(np.repeat(G.srgb_decode(v)[:, None], 3, 1))); y = r @ EM.YW
        self.gray = r, np.maximum.accumulate(np.clip((y - y.min()) / (y[-1] - y.min()), 0, 1))

    def received(self, scene):
        s = self.slide; e = np.maximum(s.exposure(scene), 1e-9); D = s.density(s.href + np.log10(e / 0.18))
        return np.log10(10 ** -(s.dye_amounts(D) @ s.dyes) @ self.S.T)

    def amounts(self, H):
        D = np.stack([np.interp(H[..., i], self.H, self.D[i]) for i in range(3)], -1); q = D.reshape(-1, 3)
        F = np.stack([np.prod(q[:, list(t)], axis=1) if t else np.ones(len(q)) for t in self.terms], 1); return np.maximum(F @ self.coef, 0).reshape(D.shape)

    def color(self, a): return G.spectra_to_prophoto((10 ** -(a @ self.dyes)).reshape(-1, len(EM.WL))).reshape(a.shape)
    def raw(self, scene): return self.color(self.amounts(self.received(scene) + self.printer))

    def render(self, display_pp):
        s = self.slide; own = s.gray, s.blues
        try:                                      # the slide's finish step (gray balance, ends, dark blues) with the print's grays
            s.gray, s.blues = self.gray, True
            return s.finish(self.raw(G.display_to_scene(G.srgb_decode(display_pp))))
        finally:
            s.gray, s.blues = own

