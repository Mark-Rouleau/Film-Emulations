"""Gold 200 film + print model (color negative -> optical print on Endura Premier or EDGE paper -> display).

Everything is computed from the Kodak traces in data/ (digitized by tools/digitize_datasheets.py from
Kodak publications E-7022, E-4070 and E-7020) plus standard colorimetry:
  * CIE 1931 2-degree observer: Wyman, Sloan & Shirley (2013) analytic fit (as tmax100/build.py)
  * Illuminant: Planck blackbody at 5003 K (approximately D50, ProPhoto's white), for taking and viewing
  * Training set: synthetic smooth reflectance spectra (own generator, as tmax100/build.py)
No data from other film-emulation products is used.

Chain, for a profile-table input value (ProPhoto primaries, sRGB-curve encoded, as Lightroom renders it):
  1. Display -> scene: the input is mapped back to scene values through the measured Adobe Standard
     grayscale curve (data/adobe_standard_grayscale_measured.csv, the same measurement the T-MAX profiles
     use), inverting the hue-preserving way the DNG specification applies a tone curve to RGB.
  2. Scene -> film exposure (1.1): each Gold 200 layer's exposure (Kodak's spectral-sensitivity curves x the
     illuminant) predicted from linear ProPhoto RGB as (R + G + B) x a 2nd-order polynomial in the chromaticity
     (r, g) = (R, G) / (R + G + B), fitted over the training spectra plus saturated spectra at half weight (so
     saturated greens, cyans and reds are not extrapolated) and physically shaped leaves, skies and reds, neutral
     held exactly (neutrals expose all three
     layers equally: the film's daylight balance). Exposure-scale invariant. 1.0 used a 3x3 matrix (kept as
     old/model_1.0.py). Against the film's true exposure, through this film + print (print color, Oklab x100,
     median / p90; tools/compare_film_maps.py, test spectra not used in the fit):
                              3x3 (1.0)      1.1
       Academy RAW-to-ACES 190  1.67 / 6.10   1.71 / 4.75   (open reflectances, Dyer et al. 2017)
       leaves                   1.64 / 3.43   1.09 / 2.17
       blue skies               1.06 / 2.19   1.31 / 2.22   (the one set not improved; median +0.25)
       saturated reds           3.20 / 7.79   1.08 / 3.21
       saturated greens, cyans  5.03 / 9.15   4.71 / 8.55
  3. Exposure -> negative density: Kodak's characteristic curves (Status M). 18% gray is placed at Kodak's
     Log H Ref (-1.14 lux-s), which gives a red density of 0.92 - inside Kodak's normal gray-card range
     0.85-1.05 (E-7022 "Judging negative exposures"). The digitized curves give an ISO 5800 speed of 195.
  4. Negative -> print exposure: each paper layer's log exposure = printer setting - the negative's Status M
     density in the matching channel (Status M is the densitometry made to read negatives as print
     materials see them). The three printer settings are solved so 18% gray prints neutral at display
     middle gray - the printer's color and density balance.
  5. Print exposure -> print density: the paper's characteristic curves (Status A) - Kodak's Endura Premier
     (E-4070) or EDGE (E-7020) curves (1.2: the paper is chosen by name, GoldPrint("endura") / GoldPrint("edge")).
  6. Print density -> color: dye amounts that reproduce the Status A densities as a densitometer reads them
     (1.3: ANSI/ISO 5-3 Status A spectral products, through data/<paper>_statusA_map.csv; 1.0-1.2 read the dye
     spectra at the dyes' peaks), the paper's dye spectra (Kodak's), viewed under the illuminant -> XYZ -> ProPhoto.
  7. Output: per channel, the print of the film's minimum density (paper black) -> 0 and the print of
     Adobe Standard white -> 1 (as the T-MAX profiles do), so grays stay neutral at black, middle gray and
     white, and Lightroom's exposure keeps its meaning.

Revision history
  1.0  2026-11-26  first version (Gold 200 0.1.0). Kept as old/model_1.0.py.
  1.1  2026-11-27  film exposure from a chromaticity polynomial instead of a 3x3 matrix (Mark: strong reds darken;
                   the matrix under-exposed the red layer for saturated reds by 0.2-0.5 stop); Gold 200 0.6.0.
                   Kept as old/model_1.1.py.
  1.2  2026-11-27  paper chosen by name: class GoldPrint(paper) with PAPERS "endura" (E-4070) and "edge" (E-7020);
                   GoldEndura() = GoldPrint("endura") (Gold 200 0.7.0). Output step 7
                   unchanged for EDGE: its paper black also maps to 0 (EDGE's black is lighter on paper - Oklab L
                   0.22 vs Endura's 0.18 - and that difference is not carried into the profile). Film density
                   held non-decreasing with exposure: Kodak's blue curve dips 0.03 in the toe, which made the
                   print's blue response reverse in the deepest shadows; the gray balance could not map that
                   one-to-one (EDGE black printed with blue 0.0055; Endura grays off by up to 0.0009). Endura's
                   table moves by at most 0.0017 (deep shadows) and its grays become more neutral (0.0003).
                   Kept as old/model_1.2.py.
  1.3  2026-11-28  (Gold 200 0.9.0, Mark: "yes to densitometer fix", interlayer "option 1")
                   - Status A: dye amounts from the print's Status A densities computed as the standard defines them
                     (spectral products of ANSI/ISO 5-3-1995 Table 3 x the print's spectral reflectance), through a
                     degree-3 polynomial per paper (data/<paper>_statusA_map.csv, tools/statusa_map.py 1.0; within
                     0.0013 density of the exact solve). Reading at the dye peaks made prints read up to 0.43 lower in
                     Status A than Kodak's curves (0.19 green on the gray scale at D 2.0). Equal-Status-A prints now
                     look neutral (Oklab chroma x100 0.3, was 1.1 greenish).
                   - Interlayer (interimage) effect: each layer's log exposure moves away from the mean of the other two
                     by INTERLAYER (cyan-forming 0.15, magenta-forming 0.25, yellow-forming 0.10): the gradation of a
                     single-color exposure rises by that fraction over a neutral one (the definition in patent
                     US 4,830,954; these are its minimum values, worked example 0.30 / 0.35 / 0.15). Kodak publishes no
                     value for Gold 200: a documented general value for color negative film, to be refitted if Gold 200
                     chart data become available. Neutrals unchanged (Kodak's curves are neutral exposures).
                   Kept as old/model_1.3.py.
  1.4  2026-11-28  (Gold 200 0.9.1) interlayer bug fix. Mark (Gold 200 + EDGE, grass): "weird green artifacting".
                   For very saturated greens the camera-to-film polynomial gives the blue-sensitive layer a negative
                   exposure, floored at 1e-7 (log -8 to -10); 1.3 fed that floor into the interlayer term, so the
                   other two layers jumped by up to about 1 log exposure wherever a pixel crossed the floor - speckles
                   and contours of neon green. The interlayer term now uses each layer's log exposure held at the
                   bottom of Kodak's characteristic curves (log H -2.95): below it a layer develops no density, so it
                   can neither inhibit nor be inhibited. Steps 3-7 unchanged; the layer's own exposure is unchanged.
                   Smoothness (largest Oklab step / input step along 300 rays from black through greens): 1.3 up
                   to 95 (EDGE) and 212 (Endura); 1.4 9.3 / 5.7; model 1.2 (no interlayer) 9.9 / 6.3.
"""
import os
import numpy as np

__version__ = "1.4"
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
WL = np.arange(380, 731, 5, dtype=float)
MID_DISPLAY = 0.466            # sRGB-encoded 18% gray (L* ~ 50), as tmax100/tone.py
LOGH_REF = -1.14               # Kodak E-7022 characteristic-curve Log H Ref: 18% gray exposure (lux-s)
BELOW_CHART_LOG = -1.0         # sensitivity where Kodak's curve sits on the chart floor (log 0.0): "below the chart"
LAYERS = ("red", "green", "blue")                         # film layer order = channel order (R, G, B)
FILM_SENS = {"red": "cyan_forming", "green": "magenta_forming", "blue": "yellow_forming"}
PAPER_DYES = ("cyan", "magenta", "yellow")                # dye formed by the paper's red-, green-, blue-sensitive layer
PAPERS = {"endura": "Kodak E-4070, ENDURA Premier Paper", "edge": "Kodak E-7020, EKTACOLOR EDGE Paper"}   # data/<key>_*.csv
INTERLAYER = np.array([0.15, 0.25, 0.10])    # 1.3: R, G, B layers; patent US 4,830,954 minimum (see revision history)


# ---------------------------------------------------------------- data
def read_csv(name):
    rows = [l for l in open(os.path.join(DATA, name), encoding="utf-8") if not l.startswith("#")]
    cols = rows[0].strip().split(",")
    a = np.array([[float(x) for x in r.split(",")] for r in rows[1:]])
    return {c: a[:, i] for i, c in enumerate(cols)}


def log_sensitivity(name):
    """Kodak trace on WL; floor values -> BELOW_CHART_LOG; ends extended with the last 15 nm slope."""
    d = read_csv(name); x, y = d["wavelength_nm"], d["log_sensitivity"].copy()
    if name.startswith("gold200"):
        y[y <= 0.0] = BELOW_CHART_LOG
    out = np.interp(WL, x, y)
    lo_s = (y[3] - y[0]) / (x[3] - x[0]); hi_s = (y[-1] - y[-4]) / (x[-1] - x[-4])
    out = np.where(WL < x[0], y[0] + (WL - x[0]) * lo_s, out)
    out = np.where(WL > x[-1], y[-1] + (WL - x[-1]) * hi_s, out)
    return np.maximum(out, BELOW_CHART_LOG if name.startswith("gold200") else -3.0)


# ---------------------------------------------------------------- colorimetry (as tmax100/build.py)
def _g(x, mu, s1, s2):
    s = np.where(x < mu, s1, s2)
    return np.exp(-0.5 * ((x - mu) / s) ** 2)


def cmfs(wl):
    x = 1.056 * _g(wl, 599.8, 37.9, 31.0) + 0.362 * _g(wl, 442.0, 16.0, 26.7) - 0.065 * _g(wl, 501.1, 20.4, 26.2)
    y = 0.821 * _g(wl, 568.8, 46.9, 40.5) + 0.286 * _g(wl, 530.9, 16.3, 31.1)
    z = 1.217 * _g(wl, 437.0, 11.8, 36.0) + 0.681 * _g(wl, 459.0, 26.0, 13.8)
    return np.stack([x, y, z], 1)


def planck(wl, T):
    l = wl * 1e-9
    return 1.0 / (l ** 5 * (np.exp(1.4388e-2 / (l * T)) - 1.0))


PROPHOTO_TO_XYZ = np.array([[0.7976749, 0.1351917, 0.0313534],
                            [0.2880402, 0.7118741, 0.0000857],
                            [0.0,       0.0,       0.8252100]])
XYZ_TO_PROPHOTO = np.linalg.inv(PROPHOTO_TO_XYZ)
ILLUM = planck(WL, 5003.0)
CMF = cmfs(WL)
WHITE_RGB = (ILLUM @ CMF) @ XYZ_TO_PROPHOTO.T


def spectra_to_prophoto(refl):
    """(N, len(WL)) reflectances -> (N, 3) linear ProPhoto, perfect white -> (1, 1, 1)."""
    return ((refl * ILLUM) @ CMF) @ XYZ_TO_PROPHOTO.T / WHITE_RGB


def srgb_decode(v):
    v = np.asarray(v, float)
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def srgb_encode(v):
    v = np.clip(v, 0, 1)
    return np.where(v <= 0.0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - 0.055)


# ---------------------------------------------------------------- training set (as tmax100/build.py)
def training_spectra(n=4000, seed=7):
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        k = rng.integers(1, 4)
        s = np.full_like(WL, rng.uniform(0.02, 0.25))
        for _ in range(k):
            kind = rng.integers(0, 3)
            a = rng.uniform(0.1, 0.8)
            if kind == 0:
                s += a * np.exp(-0.5 * ((WL - rng.uniform(400, 700)) / rng.uniform(15, 70)) ** 2)
            elif kind == 1:
                s += a / (1 + np.exp(-(WL - rng.uniform(450, 650)) / rng.uniform(5, 30)))
            else:
                s += a / (1 + np.exp((WL - rng.uniform(420, 560)) / rng.uniform(5, 30)))
        out.append(np.clip(s, 0.005, 0.98))
    return np.array(out)


def saturated_spectra(n=2000, seed=8):
    """1.1: saturated reflectances (narrow bands, steep edges, dark base) - the main set rarely reaches the chroma of
    saturated greens, cyans and reds, where a polynomial would otherwise extrapolate."""
    rng = np.random.default_rng(seed); out = []
    for _ in range(n):
        kind = rng.integers(0, 3); b = rng.uniform(0.005, 0.06); a = rng.uniform(0.3, 0.9)
        if kind == 0:
            s = b + a * np.exp(-0.5 * ((WL - rng.uniform(420, 680)) / rng.uniform(8, 40)) ** 2)
        elif kind == 1:
            s = b + a / (1 + np.exp(-(WL - rng.uniform(480, 660)) / rng.uniform(4, 20)))
        else:
            s = b + a / (1 + np.exp((WL - rng.uniform(440, 600)) / rng.uniform(4, 20)))
        out.append(np.clip(s, 0.003, 0.98))
    return np.array(out)


def natural_spectra(seed=1):
    """1.1: physically shaped reflectances the main set lacks - leaves (chlorophyll green peak, red absorption, the
    near-infrared rise), blue skies (scattering lambda^-p with haze) and saturated reds (steep long-pass edges); 400
    each. Parameters drawn at random; tools/compare_film_maps.py tests on fresh draws (other seeds)."""
    rng = np.random.default_rng(seed); out = []
    for _ in range(400):
        peak, base = rng.uniform(0.06, 0.25), rng.uniform(0.02, 0.06)
        out.append(base + (peak - base) * np.exp(-0.5 * ((WL - rng.uniform(540, 565)) / rng.uniform(20, 40)) ** 2)
                   + rng.uniform(0.3, 0.6) / (1 + np.exp(-(WL - rng.uniform(690, 720)) / rng.uniform(7, 15))))
    for _ in range(400):
        s = (WL / 550.0) ** -rng.uniform(1.5, 4.5); s = s / s.max(); haze = rng.uniform(0, 0.5)
        out.append(rng.uniform(0.3, 0.8) * ((1 - haze) * s + haze))
    for _ in range(400):
        out.append(rng.uniform(0.01, 0.06) + rng.uniform(0.4, 0.85) / (1 + np.exp(-(WL - rng.uniform(575, 630)) / rng.uniform(6, 30))))
    return np.clip(np.array(out), 0.003, 0.98)


SATURATED_WEIGHT, NATURAL_WEIGHT = 0.5, 1.0   # 1.1: weights in the polynomial fit (tools/compare_film_maps.py)


# ---------------------------------------------------------------- step 1: display -> scene
_gs = np.loadtxt(os.path.join(DATA, "adobe_standard_grayscale_measured.csv"), delimiter=",", comments="#")
_gs_logR, _gs_v = -_gs[:, 0], _gs[:, 1]
_o = np.argsort(_gs_v); _gs_v, _gs_logR = _gs_v[_o], _gs_logR[_o]
_shift = np.log10(0.18) - np.interp(MID_DISPLAY, _gs_v, _gs_logR)


def display_to_scene_log(v):
    """Adobe Standard display value (sRGB-encoded) -> scene log10 reflectance (18% gray -> log10 0.18)."""
    v = np.asarray(v, float)
    lo_s = (_gs_logR[1] - _gs_logR[0]) / (_gs_v[1] - _gs_v[0])
    hi_s = (_gs_logR[-1] - _gs_logR[-2]) / (_gs_v[-1] - _gs_v[-2])
    out = np.interp(v, _gs_v, _gs_logR)
    out = np.where(v < _gs_v[0], _gs_logR[0] + (v - _gs_v[0]) * lo_s, out)
    out = np.where(v > _gs_v[-1], _gs_logR[-1] + (v - _gs_v[-1]) * hi_s, out)
    return out + _shift


def _inv_curve(x):
    """Display-linear value -> scene-linear value (18% gray -> 0.18), through the measured curve."""
    return 10 ** display_to_scene_log(srgb_encode(np.maximum(x, 0)))


def display_to_scene(lin):
    """Linear (decoded) Adobe Standard ProPhoto RGB -> scene-linear ProPhoto RGB (18% gray = 0.18).
    Inverse of the hue-preserving RGB tone application described in the DNG specification / SDK
    (largest and smallest channel through the curve, middle channel interpolated between them so the
    ratio (mid - min) / (max - min) is kept): the largest and smallest channels are mapped back through
    the measured curve and the middle one is placed with the same ratio. Own implementation."""
    lin = np.maximum(np.asarray(lin, float), 0)
    hi, lo = lin.max(-1), lin.min(-1)
    shi, slo = _inv_curve(hi), _inv_curve(lo)
    slo = np.where(lo <= 0, 0.0, slo)
    span = hi - lo
    ok = (span > 1e-12)[..., None]
    t = np.where(ok, (lin - lo[..., None]) / np.where(ok, span[..., None], 1.0), 0.0)
    return slo[..., None] + t * (shi - slo)[..., None]


def chroma_features(rgb):
    """(R + G + B, [1, r, g, r^2, r g, g^2]) with r, g the ProPhoto chromaticity (1.1)."""
    s = rgb.sum(-1, keepdims=True); c = rgb / np.maximum(s, 1e-12); r, g = c[..., 0], c[..., 1]
    return s, np.stack([np.ones_like(r), r, g, r * r, r * g, g * g], -1)


# ---------------------------------------------------------------- the model
class GoldPrint:
    def __init__(self, paper="endura"):
        if paper not in PAPERS:
            raise ValueError(f"unknown paper {paper!r}; one of {sorted(PAPERS)}")
        self.paper = paper
        # step 2: film exposure - chromaticity polynomial (1.1); the 3x3 matrix of 1.0 is kept for reports
        self.film_sens = np.stack([10 ** log_sensitivity(f"gold200_sensitivity_{FILM_SENS[l]}.csv") for l in LAYERS])
        train = training_spectra()
        rgb = spectra_to_prophoto(train)
        resp = (train * ILLUM) @ self.film_sens.T / (ILLUM @ self.film_sens.T)     # white = 1 per layer
        M = np.zeros((3, 3)); self.fit_r2 = []
        A = np.c_[rgb[:, :2] - rgb[:, 2:3]]          # row sums to 1: e = rgb_b + a*(r-b) + c*(g-b)
        for i in range(3):
            coef, *_ = np.linalg.lstsq(A, resp[:, i] - rgb[:, 2], rcond=None)
            M[i] = [coef[0], coef[1], 1 - coef.sum()]
        self.M = M
        extra = np.vstack([saturated_spectra(), natural_spectra()])
        rgb2 = np.vstack([rgb, spectra_to_prophoto(extra)])
        resp2 = np.vstack([resp, (extra * ILLUM) @ self.film_sens.T / (ILLUM @ self.film_sens.T)])
        sw = np.sqrt(np.r_[np.ones(len(rgb)), np.full(2000, SATURATED_WEIGHT), np.full(1200, NATURAL_WEIGHT)])[:, None]
        ssum2, F2 = chroma_features(rgb2); Fn = chroma_features(np.ones((1, 3)))[1]
        ssum, F = chroma_features(rgb)
        self.W = np.zeros((F.shape[1], 3))
        for i in range(3):
            self.W[:, i], *_ = np.linalg.lstsq(np.vstack([F2 * sw, 1e3 * Fn]), np.r_[resp2[:, i] / ssum2[:, 0] * sw[:, 0], 1e3 / 3], rcond=None)
            self.W[:, i] /= 3 * float(Fn[0] @ self.W[:, i])          # neutral exactly (the weighted row leaves ~1e-4)
            pred = (ssum * (F @ self.W))[:, i]
            self.fit_r2.append(float(1 - ((resp[:, i] - pred) ** 2).sum() / ((resp[:, i] - resp[:, i].mean()) ** 2).sum()))
        # step 3: film curves
        c = read_csv("gold200_characteristic.csv")
        self.f_logH = c["log_exposure_lux_s"]
        self.f_D = np.stack([c[f"density_{l}"] for l in LAYERS])
        # 1.2: density held non-decreasing with exposure. Kodak's blue curve dips 0.03 below its starting density in
        # the toe (logH -2.95..-2.45, drawn so in E-7022), so the print's blue response reversed in the deepest
        # shadows and the gray balance could not map it one-to-one (EDGE: black printed with blue 0.0055).
        self.f_D = np.maximum.accumulate(self.f_D, axis=1)
        self.f_dmin = self.f_D[:, :3].mean(1)
        # step 5: paper curves
        p = read_csv(f"{paper}_characteristic.csv")
        self.p_logE = p["log_exposure_lux_s"]
        self.p_D = np.stack([p[f"density_{l}"] for l in LAYERS])
        # step 6: paper dyes (peak-normalized by Kodak); Status A read as density at each dye's peak
        self.dyes = np.stack([np.interp(WL, *self._dye(d)) for d in PAPER_DYES])
        peaks = [self._dye(d)[0][np.argmax(self._dye(d)[1])] for d in PAPER_DYES]
        self.peaks = peaks
        self.A = np.stack([[np.interp(pk, WL, self.dyes[k]) for k in range(3)] for pk in peaks])   # 1.0-1.2 method
        self.Ainv = np.linalg.inv(self.A)
        m = read_csv(f"{paper}_statusA_map.csv")                     # 1.3: Status A -> dye amounts
        self.sa_exp = np.stack([m["a"], m["b"], m["c"]], 1).astype(int)
        self.sa_coef = np.stack([m["cyan"], m["magenta"], m["yellow"]], 1)
        # step 7 + printer balance
        self.white_logR = float(display_to_scene_log(1.0))
        self._solve_printer()

    def _dye(self, name):
        d = read_csv(f"{self.paper}_dye_{name}.csv")
        return d["wavelength_nm"], d["diffuse_density"]

    # --- pieces
    def film_density(self, logH):
        """logH (..., 3) per layer -> Status M density (..., 3). Toe flat below the chart; shoulder extended."""
        out = np.empty_like(logH)
        for i in range(3):
            x, D = self.f_logH, self.f_D[i]
            hi = (D[-1] - D[-5]) / (x[-1] - x[-5])
            d = np.interp(logH[..., i], x, D)
            out[..., i] = np.where(logH[..., i] > x[-1], D[-1] + (logH[..., i] - x[-1]) * hi, d)
        return out

    def paper_density(self, logE):
        out = np.empty_like(logE)
        for i in range(3):
            out[..., i] = np.interp(logE[..., i], self.p_logE, self.p_D[i])
        return out

    def print_rgb(self, neg_D, printer):
        """Negative Status M densities (..., 3) -> print color, linear ProPhoto (perfect white = 1)."""
        Dp = self.paper_density(printer - neg_D)
        conc = self.dye_amounts(Dp)
        refl = 10 ** -(conc @ self.dyes)
        return spectra_to_prophoto(refl.reshape(-1, len(WL))).reshape(Dp.shape)

    def film_exposure(self, scene_rgb):
        ssum, F = chroma_features(np.maximum(np.asarray(scene_rgb, float), 0))
        return ssum * (F @ self.W)

    def logH_from_scene(self, scene_rgb):
        e = np.maximum(self.film_exposure(scene_rgb), 1e-7)
        L = LOGH_REF + np.log10(e / 0.18)
        Lc = np.maximum(L, self.f_logH.min())           # 1.4: no development below the curve, no interlayer term
        m = Lc.mean(-1, keepdims=True)                  # 1.3: interlayer effect; zero for neutrals
        return L + INTERLAYER * (Lc - (3 * m - Lc) / 2)

    def dye_amounts(self, Dp):
        """Status A print densities (..., 3) -> dye amounts (..., 3) (1.3)."""
        F = np.prod(Dp[..., None, :] ** self.sa_exp, axis=-1)          # (..., terms)
        return F @ self.sa_coef

    def _ends(self, printer):
        black = self.print_rgb(self.f_dmin.copy(), printer)
        white = self.print_rgb(self.film_density(np.full(3, LOGH_REF + self.white_logR - np.log10(0.18))), printer)
        return black, white

    def _norm(self, rgb, printer):
        black, white = self._ends(printer)
        return (rgb - black) / (white - black)

    def _solve_printer(self):
        target = float(srgb_decode(MID_DISPLAY))
        dmid = self.film_density(np.full(3, LOGH_REF))
        # start: each paper layer at its log exposure for density 0.8 under the mid-gray negative
        P0 = dmid + np.array([np.interp(0.8, self.p_D[i], self.p_logE) for i in range(3)])
        P = P0.copy()
        for _ in range(40):                         # Gauss-Seidel: each channel's printer setting by bisection
            for i in range(3):
                lo, hi = P0[i] - 1.0, P0[i] + 1.0   # +-1 log exposure (10x) around the start
                for _ in range(50):
                    m = (lo + hi) / 2; Q = P.copy(); Q[i] = m
                    v = self._norm(self.print_rgb(dmid, Q), Q)[i]
                    if v < target: hi = m       # too dark -> less print exposure
                    else: lo = m
                P[i] = (lo + hi) / 2
        self.printer = P
        self.black, self.white = self._ends(P)
        self.mid_check = self._norm(self.print_rgb(dmid, P), P)
        self._gray_balance()

    def _gray_balance(self):
        """Neutral gray scale: per-channel curves that put each channel's gray response on the green
        channel's (a choice: Kodak designs the film and paper to print a neutral scale; the digitized
        typical curves leave a small crossover - film blue gamma 0.59 vs red 0.54 - see check.py)."""
        s = np.linspace(-4.5, 1.2, 400)                                       # scene log10 reflectance
        raw = self.from_scene_raw(np.repeat(10 ** s[:, None], 3, 1))
        enc = srgb_encode(raw)
        self.gray_raw = raw
        self.balance = []
        for i in range(3):
            x, keep = enc[:, i], np.r_[True, np.diff(enc[:, i]) > 1e-7]
            self.balance.append((x[keep], enc[keep, 1]))

    # --- public
    def from_scene_raw(self, scene_rgb):
        """Scene-linear ProPhoto (18% gray = 0.18) -> display-linear ProPhoto (print, normalized), no gray balance."""
        neg = self.film_density(self.logH_from_scene(np.asarray(scene_rgb, float)))
        return (self.print_rgb(neg, self.printer) - self.black) / (self.white - self.black)

    def from_scene(self, scene_rgb):
        """As from_scene_raw, then the gray-balance curves (grays neutral at every level)."""
        raw = self.from_scene_raw(scene_rgb)
        enc = srgb_encode(raw)
        out = np.empty_like(enc)
        for i, (x, y) in enumerate(self.balance):
            out[..., i] = np.interp(enc[..., i], x, y)
        return srgb_decode(out)

    def __call__(self, enc):
        """Profile-table input (ProPhoto, sRGB-encoded) -> output (ProPhoto, sRGB-encoded)."""
        enc = np.asarray(enc, float)
        lin = srgb_decode(np.clip(enc, 0, 1))
        out = self.from_scene(display_to_scene(lin))
        return srgb_encode(np.clip(out, 0, 1))


def GoldEndura():
    """Gold 200 printed on Endura Premier (the 0.1.0-0.6.0 model; same numbers as model 1.1)."""
    return GoldPrint("endura")


if __name__ == "__main__":
    import sys
    m = GoldPrint(sys.argv[1] if len(sys.argv) > 1 else "endura")
    np.set_printoptions(precision=4, suppress=True)
    print("film polynomial (rows R, G, B layer):\n", m.W.T, "\nfit R2", np.round(m.fit_r2, 4))
    print("printer settings", m.printer, "mid gray check", m.mid_check, "target", float(srgb_decode(MID_DISPLAY)))
    print("paper dye peaks", m.peaks, "white logR", round(m.white_logR, 3))
    for v in (0.0, 0.05, 0.1, 0.2, 0.3, 0.466, 0.6, 0.7, 0.8, 0.9, 1.0):
        print(f"gray {v:.3f} -> {m(np.full(3, v))}")
