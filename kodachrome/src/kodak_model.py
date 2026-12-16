"""kodak_model.py 1.2 - Kodachrome 25 and 64 rendered from Kodak's published data (E-55), with the methods of the
Gold 200 model (gold200/model.py), plus small measured corrections to the slide archives. Used by
make_kodak_tables.py to write the 1974-2010 KC Slide K25 / K64 tables.

Chain, for a profile-table input (Lightroom's Adobe Standard rendering: ProPhoto primaries, sRGB-curve encoded):
  1. display -> scene: inverse of the measured Adobe Standard grayscale curve, applied the DNG hue-preserving way
     (gold200 model.display_to_scene).
  2. scene -> layer exposures: Gold 200's local camera -> film fit (gold200 model.local_film_map) with Kodachrome's
     E-55 spectral sensitivities (data/kodachrome_e55.json, our own traces) under a 5003 K illuminant; neutrals expose
     the three layers equally.
  3. exposure -> Status A density: E-55 characteristic curves, held non-increasing (reversal film). 18 % gray placed so
     its slide luminance equals the 1956-2010 KC Slide's middle gray.
  4. Status A density -> dye amounts: data/kodachrome<film>_statusA_map.csv (tools/statusa_map.py 1.0: a polynomial
     fitted to exact solutions through the ANSI/ISO 5-3 Status A spectral products; within 0.0025 density).
  5. dyes -> color: E-55 spectral dye densities, transmittance under 5003 K -> linear ProPhoto (no dye = 1).
  6. gray balance: per channel, the neutral ramp mapped onto the 1956-2010 KC Slide's neutral ramp (tables/
     1956-2010_KC_Slide_P3.npy), so tone and grays match that profile (tone from Kodak's K64 data; black and white
     stretched to the display's - Mark's printing decision, 2026-12-02). Where the film saturates (clear film at the
     top, D max at the bottom) the plateau goes to the reference's white / black (1.1). Deep shadows (1.2): below
     Lightroom input 0.10 the target is the film's own E-55 neutral tone (stretched: D max -> black, clear film -> the
     reference white; exposure set so middle gray matches the reference), blended smoothly into the reference tone by
     input 0.20 - Kodachrome's harder toe (solid black about 5 stops under middle gray); midtones, highlights, black
     and white unchanged.
     Highlights (1.4): above input 0.466 the target follows the film's own tone again, with the scene read through
     Lightroom's measured highlight curve, reaching clear film (white, no detail) about +3.0 stops over middle gray (K25)
     / +3.7 (K64) - Kodachrome's limited latitude; Lightroom alone keeps detail to about +5.9 stops.
  No interlayer (interimage) effect: Kodak did not publish Kodachrome's; no grain, fading or projection flare.

Measured corrections (Oklab, after step 6; each a band in hue with a chroma ramp so grays are untouched). Fitted in
private research (2026-12-02) to slide archives - openly licensed Flickr Kodachrome scans, the Library of Congress
Margolies collection, Indiana University's Cushman collection - against Mark's raw photos; the archive images are not
redistributable and the fits are not rerun here, so the numbers are constants:
  greens  (hue 110-160, tapers to 90 / 180): saturation x0.822 (K64) / x0.837 (K25) - typical foliage to the archives'
          level (Kodak's data gave foliage ~15 % more saturation than every archive); refitted in 1.2 (was x0.869 /
          x0.885) so green C/L on Mark's photos matches the archives' .148 by the same measure as the archive.
  skin    (hue 25-60, tapers to 5 / 80; moderate saturation only, C .03-.12, none above .18): saturation x1.198 (K64) /
          x1.268 (K25) - skin to 110 hand-checked faces in the Flickr scans; K25 also hue -7.49 deg, to K64's (Kodak's
          K25 green-sensitive curve sits ~10 nm longer and turns skin yellow; no K25-specific skin data support it).
  yellows (hue 85-105, tapers to 70 / 118): hue -9.23 (K64) / -11.91 deg (K25) - toward orange, to the archives' yellow
          hue (Kodak's data moved yellows toward lemon, the archives' yellows sit more toward orange).
  blues   (hue 235-265, tapers to 180 / 295; 1.2, purple edge 1.3): hue -14.09 deg (both films), toward cyan - in the Library of
          Congress Margolies slides (one photographer, one scanner) the blue hue did not change from Kodachrome II
          (1972-73) to Kodachrome 25 (1975-85), while Kodak's data put K25's blues ~13 deg more violet than the
          1962-1973 KC Slide (Kodachrome II); fitted so K25's blue hue on Mark's photos matches that profile's plus the
          archive's step (+0.9 deg). K64 gets the same turn (keeps Kodak's K25 / K64 difference; a separate K64 fit
          closed it by only 1-2 deg). The wider cyan-side taper keeps the hue map monotonic. 1.3: the purple edge
          moved from full-to-290 / zero-at-320 to 265 / 295 - Margolies measured blues and skies, not purples, and the
          old band turned strong purples (Oklab hue ~285-305) by nearly the full 14 deg (Mark: "strong purple becomes
          bluish, but only in the 25/64 profiles"); purples now keep Kodak's hue (input 295 -> 291.7 deg, Kodak's data
          292.0; was 278.2) while the blue and sky hue medians on Mark's photos stay within 0.02 deg of 1.2's.
Output gamut: colors past the table's color space are moved to its edge at the same Oklab lightness and hue (chroma
reduced; not clipped per channel).

Revision history
  1.0  2026-12-02  first version (Kodachrome 2.0 work), from the private research model kc_kodak_model 0.1 and the
                   test builds v1 - v3 sent to Mark (the "v3" corrections). Status A by the fitted map instead of an
                   exact solve against the standard's table (which stays out of the repository); edge handling added.
  1.1  2026-12-06  gray balance (render): K25's clear film saturates just below Lightroom's white, and 1.0 kept the
                   FIRST point of that plateau, so every brighter value took the reference gray where the plateau
                   starts - K25's white was 0.9527 encoded (Oklab L 0.964), not the reference white. Plateaus in the
                   upper half of the ramp now keep their last point (clear film -> reference white), in the lower half
                   their first (D max -> black). K25 tables: 272 of 35,937 nodes change (highlights; white 0.9903 like
                   K64); K64 tables identical. Found by a private tone check (2026-12-06). 1.0 kept as kodak_model_v1.0.py.
  1.2  2026-12-07  Kodachrome 2.2: (a) blues hue -14.09 deg (new band, both films); (b) greens refit x0.822 / x0.837
                   (was x0.869 / x0.885); (c) film-true toe below Lightroom input 0.10 -> 0.20 (KCSlide._toe). Tested
                   privately as "KC K25 / K64 blue test" (2026-12-07), "greens test (v4)" and "hard toe test" (2026-12-06);
                   (b) and (c) were judged invisible and held until a visible change to these profiles. 1.1 kept as
                   kodak_model_v1.1.py.
  1.3  2026-12-12  Kodachrome 2.3: the blue band's purple edge 290 / 320 -> 265 / 295 (see blues above; private test
                   purple_fix 0.1). 1.2 kept as kodak_model_v1.2.py.
  1.4  2026-12-16  Kodachrome 2.5: limited latitude (KCSlide._latitude) - above middle gray the gray target follows the
                   film's own E-55 tone with the scene read through Lightroom's MEASURED highlight curve
                   (gold200/data/adobe_standard_grayscale_ramp.csv; Lightroom's white about +5.9 stops), blended from the
                   reference at input 0.466 to the film's tone by 0.60 (smoothstep); the film clears to white from input
                   0.945 = +3.0 stops over middle gray (K25) / 0.977 = +3.7 (K64); per channel, so bright colors whose
                   brightest layers clear lose those dyes. Shadows and midtones (input < 0.466), black and white unchanged.
                   Tested privately as "KC K25 / K64 latitude test" 0.2 (2026-12-13; Mark, 2026-12-15: "mild enough that
                   they don't blow out in a harsh way, and in some cases seems to recover some color in pale skies").
                   1.3 kept as kodak_model_v1.3.py.
"""
import json, os, sys
import numpy as np

SRC = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(SRC)
sys.path.insert(0, os.path.join(ROOT, "..", "gold200"))
import model as G                                    # gold200/model.py (same repository)
sys.path.insert(0, SRC)
import lut_spaces as LS

WL = G.WL
E55 = json.load(open(os.path.join(ROOT, "data", "kodachrome_e55.json"), encoding="utf-8"))["films"]
SENS_KEYS = {"red": "cyan_forming(red)", "green": "magenta_forming(green)", "blue": "yellow_forming(blue)"}
DYE_KEYS = ("cyan", "magenta", "yellow")
N = 33
CORR = {"64": dict(green=0.822, skin=1.198, skin_hue=0.0, yellow_hue=-9.23, blue_hue=-14.09),     # 1.2: green, blue_hue
        "25": dict(green=0.837, skin=1.268, skin_hue=-7.49, yellow_hue=-11.91, blue_hue=-14.09)}
TOE = (0.10, 0.20)                                    # 1.2: film tone below input 0.10, reference above 0.20
LATITUDE = (0.466, 0.60)                              # 1.4: reference tone up to input 0.466, film tone from 0.60
_ramp = np.loadtxt(os.path.join(ROOT, "..", "gold200", "data", "adobe_standard_grayscale_ramp.csv"), delimiter=",", comments="#")


def _arr(v):
    return np.array([np.nan if x is None else x for x in v], float)


def _statusA_map(film):
    rows = [l.strip().split(",") for l in open(os.path.join(ROOT, "data", f"kodachrome{film}_statusA_map.csv"), encoding="utf-8")
            if not l.startswith("#")][1:]
    terms = [() if r[0] == "1" else tuple("RGB".index(c) for c in r[0].split("*")) for r in rows]
    return terms, np.array([[float(x) for x in r[1:]] for r in rows])


def reference_ramp(v):
    """The 1956-2010 KC Slide's neutral output (linear ProPhoto) for neutral display inputs v (sRGB curve)."""
    T = np.load(os.path.join(ROOT, "tables", "1956-2010_KC_Slide_P3.npy"))
    lin_s = np.repeat(G.srgb_decode(v)[:, None], 3, 1) @ LS.PP_TO_S.T
    return LS._apply_table(lin_s, T, "Display P3", "channel") @ LS.S_TO_PP.T


class KCSlide:
    def __init__(self, film):
        f = E55[film]; self.film = film
        sw = np.array(f["sens_wavelength_nm"], float); sens = []
        for l in ("red", "green", "blue"):
            y = _arr(f["log_sensitivity"][SENS_KEYS[l]]); ok = ~np.isnan(y)
            sens.append(10 ** np.interp(WL, sw[ok], y[ok], left=-4.0, right=-4.0))   # outside Kodak's plot: ~no sensitivity
        self.film_sens = np.array(sens)
        H = np.array(f["logH"], float); D = np.stack([_arr(f["statusA"][c]) for c in "RGB"])
        ok = ~np.isnan(D).any(0); self.H = H[ok]; self.D = np.minimum.accumulate(D[:, ok], axis=1)
        wl = np.array(f["wavelength_nm"], float); dyes = []
        for k in DYE_KEYS:
            y = _arr(f["dye_density"][k]); ok = ~np.isnan(y); dyes.append(np.interp(WL, wl[ok], y[ok]))
        self.dyes = np.array(dyes)
        self.terms, self.coef = _statusA_map(film)
        v = np.linspace(0, 1, 257); ref = reference_ramp(v)
        Ymid = float(np.interp(G.MID_DISPLAY, v, ref.mean(1)))
        lo, hi = -3.0, 1.0                                            # 18 % gray: slide luminance = reference mid gray
        for _ in range(50):
            self.href = (lo + hi) / 2; self.gray = None
            y = self.raw(np.full((1, 3), 0.18))[0] @ G.PROPHOTO_TO_XYZ[1] / G.PROPHOTO_TO_XYZ[1].sum()
            lo, hi = (self.href, hi) if y < Ymid else (lo, self.href)  # more exposure -> lighter slide
        self.href = (lo + hi) / 2
        self.gray = (self.raw(G.display_to_scene(np.repeat(G.srgb_decode(v)[:, None], 3, 1))), self._toe(v, ref.mean(1)))
        self.gray = (self.gray[0], self._latitude(v, self.gray[1]))                         # 1.4

    def _latitude(self, v, ref):
        """1.4: gray target above middle gray - the film's own neutral tone with the scene read through Lightroom's
        measured highlight curve (module notes); the film's clear-film white is the reference white."""
        Yw = G.PROPHOTO_TO_XYZ[1] / G.PROPHOTO_TO_XYZ[1].sum()
        rl, rv = -_ramp[:, 0], _ramp[:, 1]; o = np.argsort(rv); rv, rl = rv[o], rl[o]
        shift = np.log10(0.18) - np.interp(G.MID_DISPLAY, rv, rl)
        scene = np.repeat((10 ** (np.interp(v, rv, rl) + shift))[:, None], 3, 1)
        Ymin = self.raw(np.full((1, 3), 1e3))[0] @ Yw; Ymax = self.raw(np.full((1, 3), 1e-6))[0] @ Yw
        i46 = int(np.argmin(abs(v - G.MID_DISPLAY)))
        film = lambda e: (self.raw(scene * 2.0 ** e) @ Yw - Ymax) / (Ymin - Ymax) * ref[-1]
        lo, hi = -3.0, 3.0
        for _ in range(40):
            m = (lo + hi) / 2; lo, hi = (m, hi) if film(m)[i46] < ref[i46] else (lo, m)
        F = np.minimum(np.maximum.accumulate(film((lo + hi) / 2)), ref[-1])
        t = np.clip((v - LATITUDE[0]) / (LATITUDE[1] - LATITUDE[0]), 0, 1); w = t * t * (3 - 2 * t)   # 0 = reference
        return np.maximum.accumulate((1 - w) * ref + w * F)

    def _toe(self, v, ref):
        """1.2: gray target - the film's own neutral tone (E-55) in the deep shadows, the reference above (module notes)."""
        Yw = G.PROPHOTO_TO_XYZ[1] / G.PROPHOTO_TO_XYZ[1].sum()
        scene = G.display_to_scene(np.repeat(G.srgb_decode(v)[:, None], 3, 1))
        Ymin = self.raw(np.full((1, 3), 1e3))[0] @ Yw; Ymax = self.raw(np.full((1, 3), 1e-6))[0] @ Yw
        i46 = int(np.argmin(abs(v - G.MID_DISPLAY)))
        film = lambda e: (self.raw(scene * 2.0 ** e) @ Yw - Ymax) / (Ymin - Ymax) * ref[-1]
        lo, hi = -3.0, 3.0
        for _ in range(40):
            m = (lo + hi) / 2; lo, hi = (m, hi) if film(m)[i46] < ref[i46] else (lo, m)
        F = np.maximum.accumulate(np.clip(film((lo + hi) / 2), 0, None))
        t = np.clip((v - TOE[0]) / (TOE[1] - TOE[0]), 0, 1); w = t * t * (3 - 2 * t)      # 0 = film, 1 = reference
        return (1 - w) * F + w * ref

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

    def render(self, display_pp):
        """Adobe Standard display value (ProPhoto primaries, sRGB curve) -> linear ProPhoto output (before corrections)."""
        r = self.raw(G.display_to_scene(G.srgb_decode(display_pp)))
        src, dst = self.gray; out = np.empty_like(r)
        for c in range(3):
            o = np.argsort(src[:, c], kind="stable"); x, y = src[o, c], dst[o]
            grp = np.r_[0, np.cumsum(np.diff(x) > 1e-9)]                  # runs of (near-)equal film response
            first = np.r_[0, np.flatnonzero(np.diff(grp)) + 1]; last = np.r_[first[1:] - 1, len(x) - 1]
            pick = np.where(first >= len(x) // 2, last, first)            # 1.1: top plateau -> white, bottom -> black
            out[..., c] = np.interp(r[..., c], x[first], y[pick])
        return out


def _taper(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return 0.5 - 0.5 * np.cos(np.pi * t)


def _hc(o):
    return np.degrees(np.arctan2(o[:, 2], o[:, 1])) % 360, np.hypot(o[:, 1], o[:, 2])


def _rot_scale(o, w, S=1.0, DH=0.0):
    h = np.arctan2(o[:, 2], o[:, 1]) + np.radians(DH) * w; Cc = np.hypot(o[:, 1], o[:, 2]) * (1 + (S - 1) * w)
    return np.c_[o[:, 0], Cc * np.cos(h), Cc * np.sin(h)]


def correct(o, film):
    """Measured corrections (see the module notes), Oklab in -> Oklab out."""
    p = CORR[film]
    h, Cc = _hc(o)                                                     # greens
    w = np.where(h < 110, _taper(h, 90, 110), np.where(h > 160, _taper(h, 180, 160), 1.0)) * _taper(Cc, .01, .03)
    o = _rot_scale(o, w, p["green"])
    h, Cc = _hc(o)                                                     # skin
    hb = np.where(h < 25, _taper(h, 5, 25), np.where(h > 60, _taper(h, 80, 60), 1.0)); hb = np.where(h > 80, 0.0, hb)
    o = _rot_scale(o, hb * _taper(Cc, .01, .03) * _taper(Cc, .18, .12), p["skin"], p["skin_hue"])
    h, Cc = _hc(o)                                                     # yellows
    hb = np.where(h < 85, _taper(h, 70, 85), np.where(h > 105, _taper(h, 118, 105), 1.0))
    o = _rot_scale(o, hb * _taper(Cc, .01, .03), 1.0, p["yellow_hue"])
    h, Cc = _hc(o)                                                     # blues (1.2)
    hb = np.where((h >= 180) & (h < 235), _taper(h, 180, 235), np.where((h >= 235) & (h <= 265), 1.0,      # 1.3: 265 / 295
                  np.where((h > 265) & (h < 295), _taper(h, 295, 265), 0.0)))
    return _rot_scale(o, hb * _taper(Cc, .01, .03), 1.0, p["blue_hue"])


def to_gamut(o, to_space):
    """Oklab -> encoded RGB in the table's space; colors outside it moved to its edge at the same Oklab lightness and
    hue (chroma reduced by bisection), not clipped per channel."""
    M = LS.S_TO_P3 if to_space == "Display P3" else np.eye(3)
    o = o.copy(); o[:, 0] = np.clip(o[:, 0], 0, 1)
    inside = lambda q: ((lambda t: ((t >= -1e-7) & (t <= 1 + 1e-7)).all(-1))(LS.ok_lin(q) @ M.T))
    out = ~inside(o)
    if out.any():
        q = o[out]; lo, hi = np.zeros(len(q)), np.ones(len(q))
        for _ in range(40):
            mid = (lo + hi) / 2; ok = inside(np.c_[q[:, 0], q[:, 1:] * mid[:, None]])
            lo, hi = np.where(ok, mid, lo), np.where(ok, hi, mid)
        o[out] = np.c_[q[:, 0], q[:, 1:] * lo[:, None]]
    return np.clip(LS.s_enc(LS.ok_lin(o) @ M.T), 0, 1), int(out.sum())


def table(film, space):
    """33-point look table for a profile / LUT: nodes are encoded inputs in `space` ("Display P3" or "sRGB"),
    lattice [b, g, r] as lut_spaces.grid; returns (table, number of nodes moved to the gamut edge)."""
    m = KCSlide(film)
    x = LS.grid(N); lin_s = LS.s_dec(x) @ (LS.P3_TO_S.T if space == "Display P3" else np.eye(3))
    disp_pp = G.srgb_encode(np.maximum(lin_s @ LS.S_TO_PP.T, 0))
    o = correct(LS.lin_ok(m.render(disp_pp) @ LS.PP_TO_S.T), film)
    t, moved = to_gamut(o, space)
    return t.reshape(N, N, N, 3), moved
