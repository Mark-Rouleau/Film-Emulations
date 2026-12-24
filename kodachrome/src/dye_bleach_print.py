"""dye_bleach_print.py 1.1 (2026-12-24, Kodachrome 2.7; 1.0 kept as dye_bleach_print_v1.0.py) - Kodachrome slides printed directly on a silver-dye bleach material.

The material and the printing steps are the Ektachrome print's: ektachrome/src/dye_bleach.py 1.2 (curves, sensitivity and dyes published
by the maker, the contrast it published for medium-grade paper, neutral grays, full black and white, strong reds that keep the
slide's detail, greens that keep the material's character without going artificial in dark leaves). What is Kodachrome's here is the slide that exposes it.

Kodachrome 64 and 25 (film_print): Kodak's E-55 data, kodak_model.KCSlide. Two differences from the shipped slide profiles:
  - Without their archive corrections. Those corrections are measured on scans of slides, as colors; a print is exposed by the dyes, and dyes
    solved from the corrected colors turned skies teal in the print (hue 222; 235 without). Greens (1.1): the slide profile's own, archive correction included, times what the material does to them (step 7).
  - Color goes into the film as in Ektachrome 1.1: the mean of two exposure maps (tools/fit_print_exposure_maps.py), one with reds from
    measured paint chips, one as Adobe Standard renders the scene. The slide profiles keep their own map: their corrections were fitted on it.
  Middle gray prints as bright as the shipped slide shows it.
Kodachrome 1955-1973 (EarlyPrint): that slide profile comes from slide archives, and no dye data were published for the film. Its colors are
  taken apart with Kodachrome 64's dyes, a stand-in (Kodachrome 25's gave the same picture), and those dye amounts expose the print.
  Display P3, as its slide. No print of the earlier eras: the material was first shown in 1963 and sold to professionals from 1967.
RED_LO: ektachrome/tools/fit_red_limits.py. Not compared with real prints.
"""
import os, sys
import numpy as np
from scipy.optimize import least_squares
SRC = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(SRC); TOP = os.path.dirname(ROOT)
for _p in (os.path.join(TOP, "gold200"), os.path.join(TOP, "ektachrome", "src"), SRC):
    if _p not in sys.path: sys.path.insert(0, _p)
import model as G, kodak_model as KM, lut_spaces as LS, ekta_model as EM, dye_bleach as DB
YW = EM.YW
RED_LO = {"64": 0.354, "25": 0.270}
PP_FROM_S = LS.S_TO_PP.T; S_FROM_PP = LS.PP_TO_S.T


def _map(film, kind):
    """data/print_exposure_map_k<film>_<kind>.csv -> (grid axis, table, hull equations)."""
    p = os.path.join(ROOT, "data", f"print_exposure_map_k{film}_{kind}.csv")
    with open(p, encoding="utf-8") as f: head = [f.readline() for _ in range(4)]
    n = G.LOCAL_GRID; T = np.loadtxt(p, delimiter=",", comments="#").reshape(n, n, 3); ax = np.linspace(-0.1, 1.0, n)
    hull = np.array([[float(v) for v in q.split(",")] for q in head[3][len("# hull "):].split(";")])
    return ax, T * ((1 / 3) / G.bilinear(ax, T, np.full((1, 2), 1 / 3))[0]), hull


class PrintSlide(KM.KCSlide):
    """The slide as Kodak's data give it, exposed through the print's two maps."""
    def __init__(self, film):
        self.maps = [_map(film, k) for k in ("accurate", "adobe")]; super().__init__(film)

    def exposure(self, scene):
        rgb = np.maximum(np.asarray(scene, float), 0); s = rgb.sum(-1, keepdims=True); c = np.where(s > 1e-12, rgb / np.maximum(s, 1e-12), 1 / 3)[..., :2].reshape(-1, 2)
        e = [np.maximum(G.bilinear(ax, T, G.hull_project(c, h)), 1e-9) for ax, T, h in self.maps]; return s * np.sqrt(e[0] * e[1]).reshape(rgb.shape)


def film_slide(film): return PrintSlide(film)


def shipped_slide(film):
    """The slide profile's color (kodak_model with its archive corrections) for an encoded ProPhoto input, before Display P3's edge; linear ProPhoto."""
    m = KM.KCSlide(film); return lambda disp: np.maximum(LS.ok_lin(KM.correct(LS.lin_ok(m.render(disp) @ S_FROM_PP), film)) @ PP_FROM_S, 0)


def _through_grays(src, dst, r):
    """Each channel through the print's own gray curve: grays neutral, ends to black and white. Repeated values at the ends are stepped over."""
    o = np.empty_like(r)
    for c in range(3):
        i = np.argsort(src[:, c], kind="stable"); x, y = src[i, c], dst[i]; g = np.r_[0, np.cumsum(np.diff(x) > 1e-9)]
        a = np.r_[0, np.flatnonzero(np.diff(g)) + 1]; b = np.r_[a[1:] - 1, len(x) - 1]; o[:, c] = np.interp(r[:, c], x[a], y[np.where(a >= len(x) // 2, b, a)])
    return o


class FilmPrint(DB.DyeBleachPrint):
    """Kodachrome 64 or 25 on the dye-bleach material."""
    def __init__(self, film):
        m = self.slide = PrintSlide(film); self.film = film; self.red_lo = RED_LO[film]; self.H, self.D = DB.material(); self.shown = shipped_slide(film)
        _, a = EM._csv("dye_bleach_sensitivity.csv"); S = 10 ** a[:, 1:4].T; self.S = S / S.sum(1, keepdims=True)
        _, a = EM._csv("dye_bleach_dyes.csv"); self.dyes = a[:, 1:4].T; self.terms, self.coef = EM._statusA_map("dye_bleach"); W = self.color(np.zeros((1, 3)))[0]
        v = np.linspace(0, 1, 257); want = float(np.interp(G.MID_DISPLAY, v, m.gray[1]) / m.gray[1][-1])
        e, ec = self.received(np.full((1, 3), .18))[0], self.received(np.full((1, 3), 1e3))[0]

        def miss(o):                     # printer settings: middle gray neutral, and as bright against the clear slide's print as on the slide
            c, w = [self.color(self.amounts((q + o)[None]))[0] / W for q in (e, ec)]; return np.r_[np.log(c / c[1])[[0, 2]] * 3, np.log((c @ YW) / (w @ YW) / want)]
        self.printer = least_squares(miss, DB.PIVOT - e).x
        r = self.raw(G.display_to_scene(np.repeat(G.srgb_decode(v)[:, None], 3, 1))); y = r @ YW
        self.gray = r, np.maximum.accumulate(np.clip((y - y.min()) / (y[-1] - y.min()), 0, 1))

    def render(self, display_pp, greens=True):
        d = np.asarray(display_pp, float); out = self._print(d)
        return DB.keep_green_character(out, d, self.shown(d), self._print, self.slide.render) if greens else out

    def _print(self, display_pp, reds=True):
        d = np.asarray(display_pp, float); scene = G.display_to_scene(G.srgb_decode(d)); out = _through_grays(*self.gray, self.raw(scene))
        return DB.keep_red_detail(out, self.shown(d), DB.red_weight(self.slide, scene, self.red_lo)) if reds else out


class EarlyPrint:
    """The 1955-1973 KC Slide profile on the same material and printer settings as Kodachrome 64."""
    def __init__(self):
        self.p = p = FilmPrint("64"); m = p.slide; base = KM.KCSlide("64"); self.dyes = m.dyes; self.table = np.load(os.path.join(ROOT, "tables", "1955-1973_KC_Slide_P3.npy"))
        # printer settings and gray scale from the shipped K64 slide's grays (their dyes solved, as every color here)
        self.film_curve = self._curves(base.gray); W = p.color(np.zeros((1, 3)))[0]; v = np.linspace(0, 1, 257); want = float(np.interp(G.MID_DISPLAY, v, base.gray[1]) / base.gray[1][-1])
        e, ec = (self._received(base.raw(np.full((1, 3), q)))[0] for q in (.18, 1e3))

        def miss(o):
            c, w = [p.color(p.amounts((q + o)[None]))[0] / W for q in (e, ec)]; return np.r_[np.log(c / c[1])[[0, 2]] * 3, np.log((c @ YW) / (w @ YW) / want)]
        self.printer = least_squares(miss, DB.PIVOT - e).x
        r = self._through(base.raw(G.display_to_scene(np.repeat(G.srgb_decode(v)[:, None], 3, 1)))); y = r @ YW
        self.first = self._curves((r, np.maximum.accumulate(np.clip((y - y.min()) / (y[-1] - y.min()), 0, 1))))
        r = self._unbalanced(np.repeat(v[:, None], 3, 1)); y = r @ YW; y = np.maximum.accumulate((y - y[0]) / (y[-1] - y[0])); self.balance = []
        for c in range(3): a, i = np.unique(np.maximum.accumulate(r[:, c]), return_index=True); self.balance.append((a, np.r_[y[i[:-1]], 1.0]))

    @staticmethod
    def _curves(gray):
        src, dst = gray; out = []
        for c in range(3):
            o = np.argsort(src[:, c], kind="stable"); x, y = src[o, c], dst[o]; first = np.r_[0, np.flatnonzero(np.diff(x) > 1e-9) + 1]
            last = np.r_[first[1:] - 1, len(x) - 1]; out.append((x[first], y[np.where(first >= len(x) // 2, last, first)]))
        return out

    def slide(self, display_pp):
        return np.maximum(LS._apply_table(G.srgb_decode(np.asarray(display_pp, float)) @ S_FROM_PP, self.table, "Display P3", "channel") @ PP_FROM_S, 0)

    def dye_amounts(self, raw):
        """The amounts of Kodachrome 64's dyes that make a color (linear ProPhoto), by Newton steps on log color."""
        t = np.log10(np.maximum(raw, 1e-5)); a = np.clip(-t, 0, 4); f = lambda q: np.log10(np.maximum(G.spectra_to_prophoto(10 ** -(q @ self.dyes)), 1e-7))
        for _ in range(25):
            b = f(a); J = np.stack([(f(a + np.eye(3)[k] * 1e-3) - b) / 1e-3 for k in range(3)], -1)
            a = np.clip(a - np.clip(np.linalg.solve(J - 1e-6 * np.eye(3), (b - t)[..., None])[..., 0], -.4, .4), 0, 5)
        return a

    def _received(self, raw): return np.log10(10 ** -(self.dye_amounts(raw) @ self.dyes) @ self.p.S.T)
    def _through(self, raw): return self.p.color(self.p.amounts(self._received(raw) + self.printer))

    def _unbalanced(self, display_pp):
        pp = self.slide(display_pp); r = self._through(np.stack([np.interp(pp[:, c], y, x) for c, (x, y) in enumerate(self.film_curve)], 1))
        return np.stack([np.interp(r[:, c], *self.first[c]) for c in range(3)], 1)

    def render(self, display_pp, greens=True):
        d = np.asarray(display_pp, float); out = self._print(d); return DB.keep_green_character(out, d, self.slide(d), self._print, self.slide) if greens else out

    def _print(self, display_pp, reds=True):
        d = np.asarray(display_pp, float); r = self._unbalanced(d); out = np.stack([np.interp(r[:, c], *self.balance[c]) for c in range(3)], 1)
        if not reds: return out
        return DB.keep_red_detail(out, self.slide(d), DB.red_weight(self.p.slide, G.display_to_scene(G.srgb_decode(d)), self.p.red_lo))
