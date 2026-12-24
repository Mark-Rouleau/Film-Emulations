"""dye_bleach.py 1.2 (2026-12-24, Ektachrome 1.2; 1.0 and 1.1 in old/) - E64 Slide printed on a silver-dye bleach material.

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
6. (1.1) Strong reds keep the slide's detail. A saturated red passes almost no green or blue light, so the print's magenta and yellow
     stay at full density while its cyan runs out at about middle brightness: every brighter red prints as the same flat red. That is
     what an unmasked print does; printers made masks through a red filter against it. Here the redder a color is, the more its
     lightness (Oklab) is the slide's; hue and color strength stay the print's. "Redder" = the slide's green density minus its red
     density for that color at one fixed brightness (redness); no change up to RED_LO, all of the slide's lightness at sRGB red.
     RED_LO is the 75th percentile of NIST's 100 measured skin reflectances (tools/fit_red_limits.py), so skin does not visibly change (at most 0.14 Oklab x100).
     A PRINTING CHOICE, not a property of the material. Mark, 1.2, on a tower lit by red LEDs: "we are still holding detail".
7. (1.2) Greens. Dark leaves land at the bottom of the material's curves, where red and blue light run out together: yellow is lost, the hue jumps
     to blue-green, and stretching the print's black to display black then removes the gray that muted it. Leaves of a test photo (K64): hue
     128 -> 145, strength C/L 0.17 -> 0.28, "radioactive" (Mark). Now a green is the slide PROFILE's color times what this material does to that
     green - its change of strength and hue from the slide that exposes it - at the scene's brightness, but never darker than middle gray
     (GREEN_MID), where the print is balanced. So the material's own effect stays (middle gray: x1.10-1.14 stronger, 0-10 degrees bluer), and
     brighter greens keep it exactly. Lightness stays the print's. Band: ekta_model.green_weight; other colors are returned untouched.
     A PRINTING CHOICE. First tried: strength only (hue was the larger fault), then the slide's color alone, which lost the material's
     character. Mark on this one: "keeping the bold greens but losing the artificialness of the earlier version".
Not modeled: contrast masks for shadows; surface gloss; the paper base.
Kodachrome's dye-bleach prints (kodachrome/src/dye_bleach_print.py) use this material and steps 6-7.
"""
import numpy as np
from scipy.optimize import least_squares
import ekta_model as EM
G = EM.G
CONTRAST = (0.704 * 0.663) ** 0.5
RED_LO = 0.265                                # step 6: EKTACHROME 64; Kodachrome has its own
GREEN_MID = 0.18                              # step 7: scene luminance below which a green is treated as at this brightness
PIVOT = 1.85                                  # log exposure the stretch turns about (only shifts the printer settings)


def material(contrast=CONTRAST):
    _, c = EM._csv("dye_bleach_characteristic.csv"); return PIVOT + (c[:, 0] - PIVOT) / contrast, c[:, 1:4].T


_WL = np.asarray(EM.WL, float)
_RED = 1 / (1 + np.exp(-(_WL - 600) / 5.0)); _RED /= _RED.sum()                    # what a red filter passes to panchromatic film
_GREEN = np.exp(-0.5 * ((_WL - 540) / 20.0) ** 2); _GREEN /= _GREEN.sum()
SRGB_RED = np.linalg.inv(EM.PP_TO_S) @ np.array([1.0, 0.0, 0.0])


def redness(slide, scene, brightness=0.12):
    """Green density minus red density on the slide, the color set to one fixed scene luminance (so only its redness counts)."""
    scene = np.asarray(scene, float); e = np.maximum(slide.exposure(scene * brightness / np.maximum(scene @ EM.YW, 1e-9)[:, None]), 1e-9)
    T = 10 ** -(slide.dye_amounts(slide.density(slide.href + np.log10(e / 0.18))) @ slide.dyes)
    return np.log10(T @ _RED) - np.log10(T @ _GREEN)


def red_weight(slide, scene, lo):
    hi = float(redness(slide, np.maximum(SRGB_RED, 0)[None])[0]); t = np.clip((redness(slide, scene) - lo) / (hi - lo), 0, 1); return t * t * (3 - 2 * t)


def keep_red_detail(print_pp, slide_pp, w):
    """Step 6: lightness moves from the print's to the slide's by weight w; other colors (w = 0) are returned untouched. Linear ProPhoto."""
    out = np.array(print_pp, float); i = np.flatnonzero(w > 1e-9)
    if len(i):
        p, s = EM.pp_to_oklab(np.clip(out[i], 0, 1)), EM.pp_to_oklab(np.maximum(slide_pp[i], 0)); p[:, 0] += w[i] * (s[:, 0] - p[:, 0]); out[i] = EM.oklab_to_pp(p)
    return out


_V = np.linspace(0, 1, 4097); _SV = G.display_to_scene(np.repeat(G.srgb_decode(_V)[:, None], 3, 1))[:, 0]


def scene_to_display(scene):
    """Inverse of display_to_scene(srgb_decode(..)), the DNG hue-preserving way."""
    s = np.asarray(scene, float); hi, lo = s.max(1), s.min(1); f = lambda x: np.interp(x, _SV, G.srgb_decode(_V)); a, b = f(hi), f(lo)
    return np.clip(G.srgb_encode(b[:, None] + (a - b)[:, None] * ((s - lo[:, None]) / np.maximum(hi - lo, 1e-12)[:, None])), 0, 1)


def keep_green_character(print_pp, display_pp, shown_pp, print_of, slide_of):
    """Step 7. print_pp: the print so far; shown_pp: the slide profile's color; print_of, slide_of: display value -> the print, and the slide
    that exposes it. Linear ProPhoto."""
    out = np.array(print_pp, float); q = EM.oklab_signed(shown_pp); w = EM.green_weight(q); i = np.flatnonzero(w > 0)
    if not len(i): return out
    ab = lambda o: o[:, 1] + 1j * o[:, 2]
    s = G.display_to_scene(G.srgb_decode(np.asarray(display_pp, float)[i])); Y = np.maximum(s @ EM.YW, 1e-9)
    d = scene_to_display(s * (np.maximum(Y, GREEN_MID) / Y)[:, None]); a, b = EM.oklab_signed(print_of(d)), EM.oklab_signed(slide_of(d))
    den = ab(b) / np.maximum(b[:, 0], 1e-4); den = np.where(np.abs(den) < 1e-4, 1e-4, den); z = ab(a) / np.maximum(a[:, 0], 1e-4) / den
    z = np.clip(np.abs(z), .7, 1.5) * np.exp(1j * np.clip(np.angle(z), -np.radians(25), np.radians(25)))      # limits for near-grays only
    p, q, w = EM.oklab_signed(out[i]), q[i], w[i]; r = np.clip(p[:, 0] / np.maximum(q[:, 0], 1e-4), 0, 1.5)
    c = (1 - w) * ab(p) + w * ab(q) * r * z; new = np.maximum(EM.oklab_to_pp(np.c_[p[:, 0], c.real, c.imag]), 0)
    # a few near-white greens would pass white by up to 3 %: held at white, as the table does (at most 1.2 Oklab x100). Less chroma at the same
    # lightness instead was tried: it moved such greens by up to 7.
    out[i] = np.minimum(new, np.maximum(out[i].max(1), 1)[:, None]); return out


class DyeBleachPrint:
    def __init__(self, slide, contrast=CONTRAST, red_lo=RED_LO, greens=True):
        self.slide = slide; self.red_lo = red_lo; self.greens = greens; self.H, self.D = material(contrast)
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
        out = self._print(display_pp); s = self.slide
        if not self.greens: return out                                             # 1.1
        return keep_green_character(out, display_pp, s.render(display_pp), self._print, lambda d: s.render(d, greens=False))

    def _print(self, display_pp):
        s = self.slide; own = s.gray, s.blues
        try:                                      # the slide's finish step (gray balance, ends, dark blues) with the print's grays
            s.gray, s.blues = self.gray, True
            scene = G.display_to_scene(G.srgb_decode(np.asarray(display_pp, float))); out = s.finish(self.raw(scene))
        finally:
            s.gray, s.blues = own
        if self.red_lo is None: return out                                        # 1.0
        return keep_red_detail(out, s.render(display_pp, greens=False), red_weight(s, scene, self.red_lo))

