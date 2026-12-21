"""ekta_model.py 0.2 - EKTACHROME slides rendered from Kodak's published data: EKTACHROME 64 Professional of 1977 (Kodak E-77,
data sheet DS-14) and EKTACHROME E100 of 2018 (Kodak E-4000). Fresh, unfaded film, viewed as a slide.

Chain (kodachrome/src/kodak_model.py's reversal chain, itself built on gold200/model.py), for a profile-table input
(Lightroom's Adobe Standard rendering: ProPhoto primaries, sRGB-curve encoded):
  1. display -> scene: inverse of the measured Adobe Standard grayscale curve, applied the DNG hue-preserving way
     (gold200 model.display_to_scene).
  2. scene -> layer exposures: Gold 200's local camera -> film fit (gold200 model.local_film_map) with the film's own
     spectral sensitivities (data/<film>_sensitivity.csv) under a 5003 K illuminant; neutrals expose the three layers
     equally. Outside Kodak's plotted range a layer is taken as practically insensitive (log S -4).
  3. exposure -> Status A density: Kodak's characteristic curves (data/<film>_characteristic.csv), held non-increasing.
     Tone anchor (Mark, 2026-12-20: "average scene metered"): 18 % gray is exposed at Kodak's speed point as an
     ISO 2720 meter places it on an average scene - log H(18 %) = log Hm + log10(0.8125) + 0.15, where Hm is the
     geometric mean of the exposures at D-min + 0.2 and D-min + 2.0 on the green curve (S = 10 / Hm: 64.2 / 99.0 from
     the traces, box 64 / 100), 0.8125 = q K / 10 (q 0.65, K 12.5) and 0.15 log puts an 18 % card above the average
     scene the meter constant assumes.
  4. Status A density -> dye amounts: data/<film>_statusA_map.csv (tools/statusa_map.py 0.1).
  5. dyes -> color: the film's spectral dye densities (data/<film>_dyes.csv), transmittance under 5003 K -> linear
     ProPhoto (no dye = 1).
  6. gray balance: per channel, the neutral ramp mapped onto the film's own neutral luminance tone, with D max -> black
     and clear film -> white (the printing decision, 2026-12-02). The scene is read through Lightroom's chart-based
     curve up to middle gray and through its measured highlight curve above (blend 0.466 -> 0.60, as Kodachrome 1.4),
     so highlights clear at the film's own latitude. Grays are neutral; the film's raw gray cast is reported
     (EktaSlide.gray_cast), not kept.
  No interlayer (interimage) effect (not published), no grain, no fading, no projection flare. No empirical corrections.

Revision history
  0.1  2026-12-20  first version (research build, not released).
  0.2  2026-12-20  option keep_cast (EktaSlide(film, keep_cast=True)): the neutral target keeps the film's own color
                   for each gray level instead of neutral - the raw slide color of a neutral scene, seen with the eye
                   adapted to clear film (Bradford, clear film -> D50), scaled to the same luminance tone. EKTACHROME 64:
                   cyan-blue through the midtones (Oklab hue ~220, chroma ~3.5 x100 from -2 to +1.5 stops), fading at
                   both ends; faded to neutral over input 0.95-1.0 so white stays white. Default False (0.1 behavior, grays neutral).
  0.3  2026-12-20  keep_cast="relative": the film's own cast divided by the reference cast (data/reference_gray_cast.csv,
                   tools/reference_cast.py: the mean cast of E100, Kodachrome 25 and 64 through this chain - films Kodak
                   rated neutral or nobody remembers as blue), luminance 1, faded to neutral at white as before. E64 at
                   18 % gray: chroma 3.45 -> about 2.1 (Mark: "the first option"). keep_cast=True unchanged (0.2 kept in old/).
"""
import os, sys
import numpy as np

SRC = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(SRC)
sys.path.insert(0, os.path.join(ROOT, "..", "gold200"))
import model as G                                    # gold200/model.py (same repository)

WL = G.WL
FILMS = ("ektachrome64_1977", "e100")
DYE_KEYS = ("cyan", "magenta", "yellow")
LATITUDE = (0.466, 0.60)
_ramp = np.loadtxt(os.path.join(ROOT, "..", "gold200", "data", "adobe_standard_grayscale_ramp.csv"), delimiter=",", comments="#")
YW = G.PROPHOTO_TO_XYZ[1] / G.PROPHOTO_TO_XYZ[1].sum()


def _csv(name):
    rows = [l.strip().split(",") for l in open(os.path.join(ROOT, "data", name), encoding="utf-8") if not l.startswith("#")]
    return rows[0], np.array(rows[1:], float)


def _statusA_map(film):
    rows = [l.strip().split(",") for l in open(os.path.join(ROOT, "data", f"{film}_statusA_map.csv"), encoding="utf-8")
            if not l.startswith("#")][1:]
    terms = [() if r[0] == "1" else tuple("RGB".index(c) for c in r[0].split("*")) for r in rows]
    return terms, np.array([[float(x) for x in r[1:]] for r in rows])


def speed_point(H, Dg):
    """log Hm (ISO 2240-style) from a non-increasing green curve."""
    dmin = Dg.min(); h = lambda D: np.interp(-D, -Dg, H)
    return (h(dmin + 0.2) + h(dmin + 2.0)) / 2


class EktaSlide:
    def __init__(self, film, keep_cast=False):
        self.film = film; self.keep_cast = keep_cast
        h, s = _csv(f"{film}_sensitivity.csv"); sens = []
        for l in ("red", "green", "blue"):
            y = s[:, h.index(l)]; ok = ~np.isnan(y)
            sens.append(10 ** np.interp(WL, s[ok, 0], y[ok], left=-4.0, right=-4.0))
        self.film_sens = np.array(sens)
        h, c = _csv(f"{film}_characteristic.csv")
        self.H = c[:, 0]; self.D = np.minimum.accumulate(c[:, 1:4].T, axis=1)
        h, d = _csv(f"{film}_dyes.csv")
        self.dyes = np.array([np.interp(WL, d[:, 0], d[:, h.index(k)]) for k in DYE_KEYS])
        self.terms, self.coef = _statusA_map(film)
        self.log_hm = speed_point(self.H, self.D[1]); self.speed = 10 / 10 ** self.log_hm
        self.href = self.log_hm + np.log10(0.8125) + 0.15
        self.gray = None
        v = np.linspace(0, 1, 257)
        tone = self._tone(v)
        if keep_cast:
            tone = tone[:, None] * self._cast(v)
        self.gray = (self.raw(G.display_to_scene(np.repeat(G.srgb_decode(v)[:, None], 3, 1))), tone)

    def _tone(self, v):
        """Neutral target: the film's own luminance, D max -> 0, clear film -> 1 (module notes, step 6)."""
        Ymin = self.raw(np.full((1, 3), 1e3))[0] @ YW; Ymax = self.raw(np.full((1, 3), 1e-6))[0] @ YW
        chart = G.display_to_scene(np.repeat(G.srgb_decode(v)[:, None], 3, 1))
        rl, rv = -_ramp[:, 0], _ramp[:, 1]; o = np.argsort(rv); rv, rl = rv[o], rl[o]
        shift = np.log10(0.18) - np.interp(G.MID_DISPLAY, rv, rl)
        meas = np.repeat((10 ** (np.interp(v, rv, rl) + shift))[:, None], 3, 1)
        f = lambda sc: np.clip((self.raw(sc) @ YW - Ymax) / (Ymin - Ymax), 0, 1)
        t = np.clip((v - LATITUDE[0]) / (LATITUDE[1] - LATITUDE[0]), 0, 1); w = t * t * (3 - 2 * t)
        return np.maximum.accumulate((1 - w) * f(chart) + w * f(meas))

    def _cast(self, v):
        """0.2: per gray level, the film's own neutral color (linear ProPhoto, luminance 1), adapted to clear film."""
        W = self.raw(np.full((1, 3), 1e3))[0] @ G.PROPHOTO_TO_XYZ.T
        D50 = np.array([0.9642, 1.0, 0.8251])
        B = np.array([[0.8951, 0.2664, -0.1614], [-0.7502, 1.7135, 0.0367], [0.0389, -0.0685, 1.0296]])
        M = np.linalg.inv(B) @ np.diag((B @ D50) / (B @ (W / W[1]))) @ B
        raw = self.raw(G.display_to_scene(np.repeat(G.srgb_decode(v)[:, None], 3, 1)))
        pp = (raw @ G.PROPHOTO_TO_XYZ.T) @ M.T @ np.linalg.inv(G.PROPHOTO_TO_XYZ).T
        cast = pp / np.maximum(pp @ YW, 1e-12)[:, None]
        if self.keep_cast == "relative":   # 0.3
            ref = np.loadtxt(os.path.join(ROOT, "data", "reference_gray_cast.csv"), delimiter=",", comments="#", skiprows=2)
            cast = cast / np.stack([np.interp(v, ref[:, 0], ref[:, c]) for c in (1, 2, 3)], 1)
            cast = cast / np.maximum(cast @ YW, 1e-12)[:, None]
        t = np.clip((v - 0.95) / 0.05, 0, 1)[:, None]; w = t * t * (3 - 2 * t)      # white stays white (printing decision)
        return (1 - w) * cast + w

    def exposure(self, scene):
        rgb = np.maximum(np.asarray(scene, float), 0)
        s = rgb.sum(-1, keepdims=True); c = rgb / np.maximum(s, 1e-12)
        L = G.local_film_map(self.film_sens)
        c2 = G.hull_project(c[..., :2].reshape(-1, 2), L["hull"])
        return s * (G.bilinear(L["ax"], L["T"], c2) * L["corr"]).reshape(c.shape)

    def density(self, logH):
        out = np.empty_like(logH)
        for i in range(3):
            out[..., i] = np.interp(logH[..., i], self.H, self.D[i])
        return out

    def dye_amounts(self, D):
        Df = D.reshape(-1, 3)
        F = np.stack([np.prod(Df[:, list(t)], axis=1) if t else np.ones(len(Df)) for t in self.terms], 1)
        return (F @ self.coef).reshape(D.shape)

    def raw(self, scene):
        e = np.maximum(self.exposure(scene), 1e-9)
        D = self.density(self.href + np.log10(e / 0.18))
        T = 10 ** -(self.dye_amounts(D) @ self.dyes)
        return G.spectra_to_prophoto(T.reshape(-1, len(WL))).reshape(D.shape)

    def gray_cast(self):
        """The film's raw slide color for 18 % gray (before gray balance): Oklab a, b x100 and CIE xy."""
        r = self.raw(np.full((1, 3), 0.18))[0]
        XYZ = G.PROPHOTO_TO_XYZ @ r
        return XYZ, XYZ[:2] / XYZ.sum()

    def render(self, display_pp):
        """Adobe Standard display value (ProPhoto primaries, sRGB curve) -> linear ProPhoto output."""
        r = self.raw(G.display_to_scene(G.srgb_decode(display_pp)))
        src, dst = self.gray; out = np.empty_like(r)
        for c in range(3):
            o = np.argsort(src[:, c], kind="stable"); x, y = src[o, c], (dst if dst.ndim == 1 else dst[:, c])[o]
            grp = np.r_[0, np.cumsum(np.diff(x) > 1e-9)]
            first = np.r_[0, np.flatnonzero(np.diff(grp)) + 1]; last = np.r_[first[1:] - 1, len(x) - 1]
            pick = np.where(first >= len(x) // 2, last, first)
            out[..., c] = np.interp(r[..., c], x[first], y[pick])
        return out
