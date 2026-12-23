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
     1.5: replaced by a local fit (the polynomial is kept for reports, GoldPrint.film_exposure_poly): for each
     chromaticity, a linear fit to the training spectra near it (Gaussian weights, radius 0.07 in r, g; natural
     families at weight 7), tabulated on a 97 x 97 grid; chromaticities beyond every training spectrum (colors no
     surface reflects, which Lightroom's rendering can still hand over) move toward white onto the edge of the
     training data (its convex hull). The polynomial gave the red-sensitive layer up to 0.25-0.42 of the exposure of
     saturated greens where the film's data give 0.04-0.10; bright saturated greens printed yellow. (1.5 results:
     Academy 1.46 / 4.60, leaves 0.93 / 2.23, skies 0.59 / 1.49, reds 1.16 / 2.93, greens + cyans 2.45 / 6.07,
     ColorChecker 24 0.91 / 3.22 - all better than 1.4's 1.82 / 4.95, 1.14 / 2.39, 1.36 / 2.24, 1.19 / 3.41,
     4.50 / 9.34, 1.49 / 3.42 with the 1.3+ print stage; radius 0.07 and natural weight 7 chosen on these sets.)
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
                   Kept as old/model_1.4.py.
  1.5  2026-11-28  (Gold 200 0.10.0 test) camera -> film step: local fit instead of the chromaticity polynomial (step 2).
                   Mark (0.9.1, EDGE): "still clipping or doing something weird with the brightest greens". The
                   polynomial bends back for saturated greens and gave the red-sensitive layer far too much exposure
                   (true share 0.04-0.10, polynomial 0.25-0.42): bright greens printed yellow, and the interlayer step
                   then pushed green past white (table clip). Better on every test set (see step 2).
                   Kept as old/model_1.5.py.
  1.6  2026-11-28  (Gold 200 0.11.0) interlayer step off: INTERLAYER = 0 (the step and its floor stay, so a measured
                   Gold 200 value can be set later). Mark: overall saturation too high against every reference he
                   checked; test profiles without the step "move slightly in the right direction". Reason: in real
                   film the interlayer (interimage) effect partly corrects the film's own impure dyes (Kodak patents);
                   this model's negative has pure dyes, so the step double-counted. ColorChecker saturation vs
                   Lightroom's default: Endura x1.30 -> x1.12, EDGE x1.21 -> x1.03.
                   Kept as old/model_1.6.py.
  1.7  2026-11-28  (Gold 200 0.12.0) spectral negative with stand-in dyes. Mark (regroup): "if we can't extract the
                   character and signature colors/tones of Gold 200, this is kind of a futile exercise"; 0.11.0 was
                   close to Adobe Standard. The negative is now a spectrum: Gold's minimum density + three dye amounts x
                   stand-in dye spectra (Kodak's VISION3 250D dyes, shifted to fit Gold 200's published neutral within
                   0.016 density rms; tools/standin_dyes.py). Each layer's dye amount follows Kodak's curve for that
                   layer (amounts solved so neutral negatives read Kodak's Status M curves exactly). The paper is
                   exposed through the negative's spectrum with its own spectral sensitivities (Kodak E-4070 / E-7020)
                   under a 3200 K printer lamp (a choice) - the impure dyes now act as in a real print. Interlayer on
                   the green-sensitive layer only, 0.42 (the lowest green value Kodak measured on a conventional film;
                   red and blue at 0 are a choice: Mark - impure dyes alone gave the right skies but dull greens; green
                   0.42 "get closer"). film_density() stays Status M (grain, reports); printing uses negative().
                   Kept as old/model_1.7.py.
  1.8  2026-11-29  (Gold 200 0.13.0) back to 1.6's color: Mark, after comparing 0.11.0, 0.12.0 and spectrafilm-based
                   test profiles on EDGE with online Gold 200 scans: "own model v.11 is mostly right" ("I find thin
                   evidence for the neon greens"). NEGATIVE = "status_m" prints through Kodak's Status M curves as 1.6
                   did (the 1.7 spectral negative stays available as NEGATIVE = "spectral"); INTERLAYER = 0 as 1.6.
                   Output identical to 1.6 (check.py compares the EDGE table with 0.11.0's). New: GoldPrint(paper,
                   warm_cc) - an optional lab warming as printer filtration: warm_cc Kodak CC less yellow filtration
                   (0.01 log more blue printer exposure per CC on the paper's yellow-forming layer), applied after the
                   neutral printer balance and gray balance, so it prints as a warm cast the way a lab's filter pack
                   does (Mark: warmth optional, 2.5 CC). printing_density() dispatches between the two negatives.
                   Kept as old/model_1.8.py.
  1.9  2026-11-30  step 1's Adobe Standard curve measured with a synthetic raw (data/adobe_standard_grayscale_ramp.csv;
                   tools/make_ramp_dng.py, tools/measure_ramp_exports.py; Mark's Camera Raw exports): the earlier curve
                   (from a chart raw's Q-13 gray scale, brightest patch near +2.3 stops) matched Lightroom from -1 to
                   +1.9 stops but read Lightroom's highlights far too low - Lightroom keeps rolling off to about
                   +5.8 stops over middle gray, and the old curve placed everything above about +2.4 into +2.2..+2.9 -
                   and its deep shadows about a stop too low (chart flare). TONE_CURVE = "ramp" (1.9) or "chart"
                   (1.0-1.8). Lightroom applies a Look exactly to the Adobe Standard rendering (Gold 200 export vs this
                   model on the Whites 0 export: median 0.06 8-bit levels), and its curve barely depends on the raw's
                   headroom (5.3 vs 3.3 stops: every step within 0.011).
                   GoldPrint(..., exposure_ev): optional exposure offset, the print made exposure_ev stops lighter -
                   the film sees that much more light while the printer keeps its normal setting; the print of
                   Lightroom's white becomes display white again and the gray balance is redone. (Tried in 1.8 with
                   the chart curve, which squeezed Lightroom's highlights into paper white: Mark, "the +1 exposures
                   still tend to clip"; retried with the measured curve.)
                   Used from 0.13.0 (2026-11-30) at 2/3 stop for the "bright" profiles (build.BRIGHT_EV; the most that
                   keeps every smoothness check within its limit: all hues 9.94 / 9.96 against 10).
                   Curve file rewritten by measure_ramp_exports.py 1.2: below -2 stops it takes the camera-like export
                   (3.3 stops of raw headroom; blended in from -3 to -2), whose steps increase smoothly to -6 stops; the
                   5-stop export's steps below -3 zigzag (local slope 0.5 to 3.1) and failed the step-off-black check
                   (3.41, limit 3). Above -2 stops the curve is unchanged.
                   GoldPrint(..., film_ev): the film overexposed (or, negative, underexposed) by film_ev stops and the
                   printer re-solved so middle gray prints at middle gray again - a lab printing an overexposed negative
                   normally (Kodak E-7022: latitude -2 / +3 stops). 18% gray sits at log H = Log H Ref + film_ev x 0.301
                   on Kodak's curves; the rest of the chain is unchanged. film_ev = 0 is identical to before.
                   Default set back to "chart" (Mark, 2026-11-30, test profiles in Lightroom: "very negligible difference
                   except that in one test photo, the bright white sky turned cyan"). Cause: Lightroom squeezes scene
                   +3.8..+6.4 stops into its top 2%; undoing that sends a channel at Lightroom's ceiling to +6.4 stops
                   while the others stay near +4, so a near-white sky (Lightroom 0.95, 0.97, 1.0) prints as cyan
                   (Oklab L 80, C 23; "chart": L 99, C 4). The all-hue smoothness check had flagged it (17.9, limit 10).
                   With "chart" the model equals 1.8 / 1.6 exactly; "ramp" stays available for research.
                   Kept as old/model_1.9.py.
  1.10 2026-12-23  (Gold 200 1.4) GoldPrint(..., film_map="reds"): step 2 with the reds refitted to measured paint chips
                   (data/film_exposure_map_reds.csv, tools/fit_red_map.py). 1.5-1.9 learned reds from idealized spectra
                   and gave real reds 0.2-0.5 stop too much on the red-sensitive layer; dark reds printed too strong and
                   too orange. Off by default: without film_map the model equals 1.9 exactly, and local_film_map, which
                   the TC profiles use, is unchanged.
"""
import os
import numpy as np

__version__ = "1.10"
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
INTERLAYER = np.array([0.0, 0.0, 0.0])       # 1.8: off as 1.6 (1.7: green 0.42; 1.3-1.5: 0.15 / 0.25 / 0.10, patent minimum)
NEGATIVE = "status_m"                         # 1.8: "status_m" (1.0-1.6 printing path) or "spectral" (1.7 stand-in dyes)
PRINTER_LAMP_K = 3200.0                       # 1.7: printer lamp for exposing the paper through the negative (a choice)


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
LOCAL_RADIUS, LOCAL_NATURAL_WEIGHT, LOCAL_GRID = 0.07, 7.0, 97   # 1.5: local fit (tools/compare_film_maps.py 1.1)
_LOCAL = {}                                   # 1.5: the local-fit table, computed once per process


# ---------------------------------------------------------------- step 1: display -> scene
TONE_CURVE = "chart"                          # 1.9: "chart" (1.0-1.8, shipped) or "ramp" (synthetic-raw measurement; not used - see notes)
_gs = np.loadtxt(os.path.join(DATA, "adobe_standard_grayscale_ramp.csv" if TONE_CURVE == "ramp" else
                              "adobe_standard_grayscale_measured.csv"), delimiter=",", comments="#")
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


def display_to_scene(lin, black_is_zero=True):
    """Linear (decoded) Adobe Standard ProPhoto RGB -> scene-linear ProPhoto RGB (18% gray = 0.18).
    Inverse of the hue-preserving RGB tone application described in the DNG specification / SDK
    (largest and smallest channel through the curve, middle channel interpolated between them so the
    ratio (mid - min) / (max - min) is kept): the largest and smallest channels are mapped back through
    the measured curve and the middle one is placed with the same ratio. Own implementation."""
    lin = np.maximum(np.asarray(lin, float), 0)
    hi, lo = lin.max(-1), lin.min(-1)
    shi, slo = _inv_curve(hi), _inv_curve(lo)
    if black_is_zero:                       # 1.0-1.8 and every profile with film_ev = 0 (unchanged)
        slo = np.where(lo <= 0, 0.0, slo)
    # 1.9, film_ev != 0: a channel at 0 is Lightroom's black - the curve's darkest value (about -7.1 stops), not zero
    # light. With the film overexposed, -7 stops lands on the film's toe, and treating 0 as zero light made the first
    # step off black jump (+3: 7.2 Oklab units, limit 3). At film_ev = 0 the toe is flat there either way for grays,
    # but saturated colors with a zero channel move by up to 0.02, so the released color keeps the old rule.
    span = hi - lo
    ok = (span > 1e-12)[..., None]
    t = np.where(ok, (lin - lo[..., None]) / np.where(ok, span[..., None], 1.0), 0.0)
    return slo[..., None] + t * (shi - slo)[..., None]


def chroma_features(rgb):
    """(R + G + B, [1, r, g, r^2, r g, g^2]) with r, g the ProPhoto chromaticity (1.1)."""
    s = rgb.sum(-1, keepdims=True); c = rgb / np.maximum(s, 1e-12); r, g = c[..., 0], c[..., 1]
    return s, np.stack([np.ones_like(r), r, g, r * r, r * g, g * g], -1)


# ---------------------------------------------------------------- 1.5: local camera -> film map
def bilinear(ax, T, p):
    """T (n, n, k) on the grid ax x ax, at points p (m, 2) (clamped to the grid)."""
    n = len(ax); h = ax[1] - ax[0]
    u = np.clip((p - ax[0]) / h, 0, n - 1 - 1e-9); i = u.astype(int); f = u - i
    a, b = i[:, 0], i[:, 1]; fa, fb = f[:, :1], f[:, 1:]
    return ((1 - fa) * (1 - fb) * T[a, b] + fa * (1 - fb) * T[a + 1, b] + (1 - fa) * fb * T[a, b + 1]
            + fa * fb * T[a + 1, b + 1])


def hull_project(c2, eq):
    """Chromaticities (m, 2) outside the convex hull (facet equations eq: n.x + d <= 0 inside) move along the line
    to white (1/3, 1/3) onto the hull; points inside are unchanged."""
    w = np.full(2, 1 / 3); d = c2 - w
    num = -(eq[:, :2] @ w + eq[:, 2]); den = d @ eq[:, :2].T
    with np.errstate(divide="ignore", invalid="ignore"):
        t = np.where(den > 1e-12, num / den, np.inf).min(1)
    return w + d * np.minimum(t, 1.0)[:, None]


def local_film_map(film_sens):
    """Local linear fit of layer exposure / (R + G + B) on chromaticity: for each grid point, weighted least squares
    over the training spectra (model.py's three families) with Gaussian weights of radius LOCAL_RADIUS."""
    key = film_sens.tobytes()
    if key in _LOCAL:
        return _LOCAL[key]
    from scipy.spatial import ConvexHull
    sp = np.vstack([training_spectra(), saturated_spectra(), natural_spectra()])
    w = np.r_[np.ones(len(sp) - 3200), np.full(2000, SATURATED_WEIGHT), np.full(1200, LOCAL_NATURAL_WEIGHT)]
    rgb = spectra_to_prophoto(sp); s = rgb.sum(1, keepdims=True); c = (rgb / s)[:, :2]
    y = ((sp * ILLUM) @ film_sens.T / (ILLUM @ film_sens.T)) / s
    ax = np.linspace(-0.1, 1.0, LOCAL_GRID)
    P = np.stack(np.meshgrid(ax, ax, indexing="ij"), -1).reshape(-1, 2)
    T = np.empty((len(P), 3))
    for k0 in range(0, len(P), 512):
        p = P[k0:k0 + 512]
        dx = c[None, :, :] - p[:, None, :]                                   # (m, N, 2)
        k = w[None, :] * np.exp(-0.5 * (dx ** 2).sum(-1) / LOCAL_RADIUS ** 2)
        A = np.concatenate([np.ones(dx.shape[:2] + (1,)), dx], -1)           # (m, N, 3)
        AtA = np.einsum("mn,mni,mnj->mij", k, A, A); Aty = np.einsum("mn,mni,nk->mik", k, A, y)
        T[k0:k0 + 512] = np.linalg.solve(AtA + 1e-12 * np.eye(3), Aty)[:, 0, :]
    T = T.reshape(len(ax), len(ax), 3)
    corr = (1 / 3) / bilinear(ax, T, np.full((1, 2), 1 / 3))[0]                # neutral exactly
    _LOCAL[key] = {"ax": ax, "T": T, "corr": corr, "hull": ConvexHull(c).equations}
    return _LOCAL[key]


_FITTED = {}
def fitted_film_map(name):
    """1.10: a stored camera -> film map (data/film_exposure_map_<name>.csv) on local_film_map's grid."""
    if name not in _FITTED:
        T = np.loadtxt(os.path.join(DATA, f"film_exposure_map_{name}.csv"), delimiter=",", comments="#",
                       skiprows=6).reshape(LOCAL_GRID, LOCAL_GRID, 3)
        _FITTED[name] = {"T": T, "corr": (1 / 3) / bilinear(np.linspace(-0.1, 1.0, LOCAL_GRID), T, np.full((1, 2), 1 / 3))[0]}
    return _FITTED[name]


# ---------------------------------------------------------------- the model
class GoldPrint:
    def __init__(self, paper="endura", warm_cc=0.0, exposure_ev=0.0, film_ev=0.0, film_map=None):
        if paper not in PAPERS:
            raise ValueError(f"unknown paper {paper!r}; one of {sorted(PAPERS)}")
        self.paper = paper
        self.film_map = None if film_map is None else fitted_film_map(film_map)   # 1.10: "reds"
        self.film_ev = float(film_ev)                   # 1.9: film overexposed this many stops, printer corrected
        self.href = LOGH_REF + self.film_ev * np.log10(2.0)     # 18% gray's log exposure on the film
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
        # 1.7: spectral negative (stand-in dyes) and the paper's spectral sensitivities under the printer lamp
        sd = read_csv("gold200_standin_dyes.csv")
        self.neg_dyes = np.stack([np.interp(WL, sd["wavelength_nm"], sd[k]) for k in ("cyan", "magenta", "yellow")])
        dm = read_csv("gold200_dye_minimum_density.csv")
        self.neg_dmin = np.interp(WL, dm["wavelength_nm"], dm["diffuse_density"])
        la = read_csv("gold200_layer_dye_amounts.csv")
        self.layer_logH = la["log_exposure_lux_s"]; self.layer_amt = np.stack([la[k] for k in ("cyan", "magenta", "yellow")])
        lamp = planck(WL, PRINTER_LAMP_K); ps = []
        for l in ("cyan", "magenta", "yellow"):
            c = read_csv(f"{paper}_sensitivity_{l}_forming.csv")
            ps.append(10 ** np.interp(WL, c["wavelength_nm"], c["log_sensitivity"], left=-9, right=-9) * lamp)
        ps = np.array(ps); self.print_sens = ps / ps.sum(1, keepdims=True)
        self.neg_floor = self.negative(np.full(3, self.f_logH[0] - 1.0))        # unexposed film (minimum density)
        # step 7 + printer balance
        self.white_logR = float(display_to_scene_log(1.0))
        self.print_shift = np.zeros(3)                  # 1.8: neutral while the printer and gray balance are solved
        self.ev = 0.0                                   # 1.9: normal exposure while the printer is solved
        self._solve_printer()
        if exposure_ev:                                 # 1.9: printed lighter: same printer, brighter exposure
            self.ev = float(exposure_ev)
            self.black, self.white = self._ends(self.printer)
            self._gray_balance()
        self.warm_cc = float(warm_cc)                   # 1.8: optional lab warming (Kodak CC less yellow filtration)
        self.print_shift = np.array([0.0, 0.0, 0.01 * self.warm_cc])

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

    def film_exposure_poly(self, scene_rgb):
        """1.1-1.4 camera -> film step (chromaticity polynomial), kept for reports."""
        ssum, F = chroma_features(np.maximum(np.asarray(scene_rgb, float), 0))
        return ssum * (F @ self.W)

    def film_exposure(self, scene_rgb):
        """1.5: (R + G + B) x the local-fit table at the chromaticity, held inside the training data's hull."""
        rgb = np.maximum(np.asarray(scene_rgb, float), 0)
        s = rgb.sum(-1, keepdims=True); c = rgb / np.maximum(s, 1e-12)
        L = local_film_map(self.film_sens)
        if self.film_map is not None:                   # 1.10: refitted reds, same grid and hull
            L = dict(L, T=self.film_map["T"], corr=self.film_map["corr"])
        c2 = hull_project(c[..., :2].reshape(-1, 2), L["hull"])
        return s * (bilinear(L["ax"], L["T"], c2) * L["corr"]).reshape(c.shape)

    def logH_from_scene(self, scene_rgb):
        e = np.maximum(self.film_exposure(scene_rgb), 1e-7)
        L = self.href + np.log10(e / 0.18)
        Lc = np.maximum(L, self.f_logH.min())           # 1.4: no development below the curve, no interlayer term
        m = Lc.mean(-1, keepdims=True)                  # 1.3: interlayer effect; zero for neutrals
        return L + INTERLAYER * (Lc - (3 * m - Lc) / 2)

    def dye_amounts(self, Dp):
        """Status A print densities (..., 3) -> dye amounts (..., 3) (1.3)."""
        F = np.prod(Dp[..., None, :] ** self.sa_exp, axis=-1)          # (..., terms)
        return F @ self.sa_coef

    def dye_amounts_neg(self, logH):
        """1.7: logH (..., 3) per layer -> stand-in dye amounts (cyan, magenta, yellow) along Kodak's curves."""
        logH = np.asarray(logH, float); out = np.empty_like(logH)
        for i in range(3):
            x, a = self.layer_logH, self.layer_amt[i]
            hi = (a[-1] - a[-5]) / (x[-1] - x[-5])
            out[..., i] = np.where(logH[..., i] > x[-1], a[-1] + (logH[..., i] - x[-1]) * hi, np.interp(logH[..., i], x, a))
        return out

    def negative(self, logH):
        """1.7: logH (..., 3) -> printing density of the negative for this paper (paper cyan- / magenta- / yellow-forming
        layers): the negative's spectrum (minimum density + dye amounts x stand-in dyes) through the paper's spectral
        sensitivities under the printer lamp."""
        T = 10 ** -(self.neg_dmin + self.dye_amounts_neg(logH) @ self.neg_dyes)
        return -np.log10(np.maximum(T @ self.print_sens.T, 1e-12))

    def printing_density(self, logH):
        """1.8: the negative's density as the paper sees it - Kodak's Status M curves (NEGATIVE "status_m", as 1.0-1.6) or
        1.7's spectral negative through the paper's sensitivities (NEGATIVE "spectral")."""
        return self.film_density(logH) if NEGATIVE == "status_m" else self.negative(logH)

    def _ends(self, printer):
        floor = self.f_dmin.copy() if NEGATIVE == "status_m" else self.neg_floor.copy()
        black = self.print_rgb(floor, printer)
        white = self.print_rgb(self.printing_density(np.full(3, self.href + self.white_logR - np.log10(0.18)
                                                             + self.ev * np.log10(2.0))), printer)
        return black, white

    def _norm(self, rgb, printer):
        black, white = self._ends(printer)
        return (rgb - black) / (white - black)

    def _solve_printer(self):
        target = float(srgb_decode(MID_DISPLAY))
        dmid = self.printing_density(np.full(3, self.href))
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
        neg = self.printing_density(self.logH_from_scene(np.asarray(scene_rgb, float) * 2.0 ** self.ev))
        return (self.print_rgb(neg, self.printer + self.print_shift) - self.black) / (self.white - self.black)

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
        out = self.from_scene(display_to_scene(lin, black_is_zero=(self.film_ev == 0)))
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
