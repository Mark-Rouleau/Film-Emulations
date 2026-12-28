"""presets.py - Gold 200 grain presets (written into release/Presets/ by build.py).

Method (1.1, Mark 2026-11-27): Kodak's Print Grain Index (PGI) scale is anchored on a viewer's visibility threshold -
Kodak E-58: PGI 25 is "the approximate visual threshold for graininess", 2 units are one just-noticeable difference;
Kodak patent US 5,629,769: a 6 % change in granularity is 2 units. So grain that rates PGI p is 1.06 ** ((p - 25) / 2)
times the granularity that is just visible. Mark measured, in Lightroom, the Grain Amount at which grain just becomes
visible on a flat 24 MP middle-gray image at Fit (image 19 in. wide, viewed from 25 in.):
    Size 14: 60   Size 25: 50   Size 40: 40   Size 55: 35   Size 70: 28        (Frequency 50)
That view equals a print 19 x 14 / 25 = 10.6 in. wide at Kodak's 14 in. viewing distance: 7.5x for 35 mm (36 mm
long side), 4.8x for 120 (56 mm). Kodak E-7022's PGI for Gold 200, interpolated on log magnification:
    35 mm: 44 at 4.4x, 64 at 8.8x -> 59.4 at 7.5x -> 2.73 x threshold
    120:   33 at 2.6x, 44 at 4.4x, 64 at 8.8x -> 46.7 at 4.8x -> 1.88 x threshold
Lightroom's Grain Amount scales linearly with granularity (Kodachrome's measurement at Size 14,
kodachrome/src/make_presets.py 1.14) - assumed to hold at Size 70.
File-size tiers: T-MAX's measurement of Lightroom (tmax100/grain/mp_grain_measured.json), Amount x0.7328 at 12 MP and
x1.1905 at 42 MP (measured at Size 14; assumed to hold at Size 70).

1.5 (Mark 2026-11-28: "all the presets looked too strong"): the links above measured at Size 70 from Mark's Lightroom
exports of flat middle-gray files (tools/measure_grain_exports.py 1.0; numbers at Mark's Fit view, a 27 in. 4K screen,
image 3100 px wide, weighted by the eye's contrast sensitivity at 25 in.):
  - grain strength is exactly proportional to Amount, 0.1224 8-bit levels per unit (Amount 14-100), and every Amount
    uses the same grain pattern;
  - Lightroom scales the grain with the image, so at Fit 12 / 24 / 42 MP differ only in strength: to match 24 MP,
    12 MP needs x0.909 and 42 MP x1.050 (not x0.7328 / x1.1905);
  - local (mask) grain is a separate pattern with the same texture; per unit it is 1.42x global (full-size export
    of "G200 Grain 35mm 24MP" measured as Amount 86 instead of 76; Mark's match at Fit: 68 to 100).
  - the threshold: Mark's slider value 28 was well above two blind tests on the same grain at his Fit scale
    (tools/grain_threshold_test/, page 1.2): forced choice against a smooth patch, 75 % correct at Amount 9;
    yes / no with smooth catch patches (no false alarms in 48), seen half the time at Amount 13.1. The yes / no value
    - grain noticed on its own, as in a photo, closest to Kodak's "visual threshold for graininess" - is the anchor
    from 1.5. Kodak's own table supports the 6 % per 2 units scale (35 mm 4x6 -> 8x10 and 120 4.4x -> 8.8x: 20 units for
    twice the magnification, i.e. twice the print granularity: 7 % per 2 units).

Grain across tones (1.2, Mark 2026-11-27: grain should "behave correctly based on the luminosity values"): T-MAX's
method (tmax100/grain.py), on this film's own print model:
    print graininess(tone) ~ |d v_out / d D_neg| x sigma_D(D_neg),   sigma_D ~ sqrt(D_neg)   (Selwyn, as T-MAX)
with D_neg the green layer's density (Kodak E-58: green weighs most in visual granularity) and v_out the print's
display value from model.py. The paper's steep middle and flat ends make grain strongest around middle gray
(peak x1.02 at input L* 56), about 0.3x at L* 20 and 0.4x at L* 90, and almost none in the deepest shadows. The
curve's slope is smoothed over 0.1 log exposure (1/3 stop): the digitized curves are piecewise linear, so their raw
slope is jagged. Realized as in T-MAX: a global Amount plus overlapping luminance-range masks (LocalGrain) on input
L* (1.3: three masks - shadows, midtones, highlights - fitted by tools/fit_masks.py) (Lightroom's range masks read the image before the profile; grain is added after it), Lightroom behavior as
measured for T-MAX (local grain 1.25x global per unit; masks add; trapezoid feathers; b < c; ends at 0.005 / 0.995).
The Amounts below are the values at middle gray, where Mark's thresholds were measured.

Choices (no Kodak data): grain Size 70 - Kodak publishes no grain-clump size; Size 14 (Kodachrome's) cannot reach
Gold's grain within Lightroom's Amount limit of 100, Size 55 fails at 42 MP (Amount 114), Size 70 fits (91). The
reference view is Mark's full-screen view; smaller views show less grain, as smaller prints of real film do. Not
modeled: colored dye-cloud grain (Lightroom grain is
monochrome), different clump size for 120 (same Size; the Amount carries the difference). Kodak gives no
granularity curve for Gold, so sigma_D follows Selwyn's law, as for T-MAX.

Revision history
  1.0  2026-11-26  first version (Gold 200 0.2.0): level anchored on Kodachrome 64's grain (Amount 21, Size 14) - too
                   weak (Mark: Gold's grain is "pretty visible at standard viewing distances. These, not so much").
                   Kept as old/presets_1.0.py.
  1.1  2026-11-27  level from Mark's visibility thresholds and Kodak's PGI scale; Size 70 (Gold 200 0.3.0).
                   Kept as old/presets_1.1.py.
  1.2  2026-11-27  grain varies with tone (luminance-range masks); Gold 200 0.4.0. Kept as old/presets_1.2.py.
  1.3  2026-11-27  three masks instead of six (fit 0.34 levels, was 0.73); Gold 200 0.5.0. Kept as old/presets_1.3.py.
  1.4  2026-11-27  grain presets for the EDGE print too (Gold 200 0.7.0): the grain-vs-tone curve is computed per paper
                   (EDGE's softer print keeps more grain in the highlights and deep shadows: x0.56 vs x0.40 at L* 90,
                   x0.19 vs x0.09 at L* 10) with its own three fitted masks (tools/fit_masks.py 1.1); Endura's masks
                   fit EDGE only within 1.09 levels. Presets "G200 EDGE Grain <format> <size>". Same level at middle
                   gray (Kodak's PGI is not given per paper). Endura presets unchanged. Kept as old/presets_1.4.py.
  1.5  2026-11-28  Lightroom links measured at Size 70 and the threshold from Mark's blind yes / no test (13.1, was
                   the slider's 28): Amount at middle gray 35 mm 33 / 36 / 37, 120 22 / 25 / 26 (12 / 24 / 42 MP;
                   were 56 / 76 / 91 and 39 / 53 / 63); file-size factors x0.909 / x1.050; mask gain 1.42 (Gold 200 0.8.0).
                   Kept as old/presets_1.5.py.
  1.6  2026-11-29  EDGE presets only (Gold 200 0.13.0 ships the EDGE print and its warm version; the Endura profile is
                   dropped - Mark: "not sure people shooting Gold 200 are going for the fancy paper"). SHIPPED_PAPERS
                   selects them; the Endura masks and tone curve stay in the code (check.py compares against them). The
                   EDGE descriptions name the profiles "Gold 200 Lab Print" and its warm version (same print curve).
                   Kept as old/presets_1.6.py.
  1.7  2026-11-30  one preset per negative format instead of one per file size (Mark: "drop the megapixel variations as
                   being too close to each other to be worth having separate, and just go with a 35mm and 120 variant").
                   Data: the 12 MP and 42 MP strengths differ from 24 MP by -9 % and +5 % (x0.909 / x1.050, measured at
                   Size 70), below the ~15 % rms-granularity difference that is just noticeable in pictures (Zwick, SMPTE
                   Journal 86(6), 1977 - the rule used for Kodachrome's grain in 1.33). The 24 MP values are kept
                   (35 mm Amount 36, 120 Amount 25 at middle gray) with that preset's UUID and mask IDs, so the
                   preset is the former 24 MP one renamed "G200 EDGE Grain 35mm" / "G200 EDGE Grain 120". TIERS stays
                   as the record of the measurement; SHIPPED_TIER selects the one built. Descriptions name every Lab
                   Print profile (warm and bright too). On the bright prints (2/3 stop lighter) the masks follow the
                   normal print's grain-vs-tone curve: grain on the bright print peaks lower (input L* 40-50 instead
                   of 50-60; x0.54 vs x0.34 at L* 20, x0.27 vs x0.52 at L* 90), at most 1.29 8-bit levels from the
                   bright print's own curve with the 35 mm preset (1.8's two masks: 1.23 by the same measure as 1.38 for 1.7's three; mask-fit tolerance 0.55; T-MAX: Mark could not see
                   1.47) - one preset set kept (Mark had just cut the presets to two), recorded as a known limit.
                   Names "G200 Grain 35mm" / "G200 Grain 120" (Mark: "change the grain presets by removing the word
                   EDGE"; only one paper ships); UUIDs and mask IDs still from "G200 EDGE Grain <format> 24MP".
  1.8  2026-12-05  new G200 Fill Flash (Gold 200 1.0), the fill-flash preset Mark made in Lightroom and reviewed with
                   him (as KC Fill Flash, Kodachrome 2.1, and TMax100 Fill Flash, T-MAX 1.0): written as a copy of his
                   Lightroom-saved file (data/lrc_fill_flash_template.xmp) with names, IDs, values and description
                   replaced - see fill_flash_xmp. Grain presets unchanged. Kept as old/presets_1.7.py.
                   Also (preset review with Mark, same release): grain presets with two masks, "Grain midtones" and
                   "Grain highlights" (were three; see RANGES_BY_PAPER["edge"]) - one rule for every film: the fewest
                   masks that fit the grain-vs-tone curve within the tolerance at the shipped strength; G200 Grain Off has no Amount slider (SupportsAmount False,
                   as the other films' resets - a partial reset means nothing).
  1.9  2026-12-12  new G200 Film Sharpness (Gold 200 1.1): global Sharpening 0 / 1.0 / 25 + Texture +30, no mask - see
                   film_sharpness_xmp and tools/fit_film_sharpness.py 1.0. Grain and fill-flash presets unchanged.
                   Kept as old/presets_1.8.py (1.8's code; this file adds only the new preset).
  1.10 2026-12-13  preset names normalized across the films (Mark, 2026-12-13: "yes"; project note
                   claude/preset-normalization.md): G200 Grain Off becomes G200 Reset (same internal ID, key "G200 Grain Off")
                   and also resets Texture, Sharpening (40 / 1.0 / 25) and Post-Crop Vignette, so it undoes every Gold 200
                   preset's global settings; new G200 Edge Burn (TMax100 Edge Burn's settings, a printing technique, not film
                   data); new G200 Film Sharpness 120 AA (Sharpening 30 / 1.0 / 25 + Texture +28: 120 negatives on cameras with
                   an anti-aliasing filter, the one case where G200 Film Sharpness did worse than Lightroom's default -
                   tools/fit_film_sharpness.py 1.1 --120-aa); the fill-flash mask is named "Fill flash" (sentence case, as
                   every other mask). Global-setting presets share one writer, global_xmp (film_sharpness_xmp kept). presets()
                   now returns the grain presets only. Kept as old/presets_1.9.py.
  1.11 2026-12-23  (Gold 200 1.4) grain descriptions: the warm and bright profiles are gone. Settings, masks and IDs
                   unchanged. Kept as old/presets_1.10.py.
  1.12 2026-12-25  (Gold 200 1.5) finer and weaker grain: Size 25 (was 70), 35 mm Amount 38, 120 Amount 27 (were 36 / 25 at
                   Size 70). The method text above describes 1.11; what changed (Mark: 1.4's grain looked "more blotchy than
                   grainy" on skin):
                   - Size 25: Size 70 was a choice from when the Amount had to reach 91. White film grain through the modeled
                     enlarger (tools/fit_film_sharpness.py) has a neighboring-pixel correlation of 0.33-0.62 on a 24 MP file;
                     Lightroom's Size 25 measures 0.576. Still a choice guided by a model, not a measured Gold negative.
                   - Threshold 21.7 (95 % range 19.9-23.8): Mark's blind yes / no test on Size 25 grain, 1 false alarm in 24
                     (tools/grain_blind_test/). A new page, not the one of 1.5 of this file.
                   - Reference view: a 4x6 print at 14 in. (REFERENCE_MAG), where E-7022 prints the index itself: 44 (35 mm) and
                     33 (120). A CHOICE, made after Mark preferred that strength in test presets; the full-screen view of 1.1-1.11
                     would give 59 / 41.
                   - Links measured at Size 25: 0.1385 levels per Amount at Fit; mask gain 1.25 (measured 1.23-1.26 from an export
                     of the test preset); file size x0.7328 / x1.1905 (tmax100/grain/mp_grain_measured.json, whose exports
                     were Size 25), so file size matters again: 12 MP files show the preset about 37 % stronger, 42 MP
                     about 16 % weaker. One preset per format stays (Mark's rule); the description gives the preset Amount
                     to use instead (75 / 120). Masks, UUIDs and mask IDs unchanged. Kept as old/presets_1.11.py.
  1.13 2026-12-28  (Gold 200 2.0) grain descriptions name Gold 200 Print and Gold 200 Scan. Settings, masks and IDs unchanged: the new
                   print has Lab Print's gray scale. Kept as old/presets_1.12.py.
"""
import hashlib, math, os, sys
import numpy as np
from xml.etree import ElementTree as ET

GROUP = "Gold 200"
SHIPPED_PAPERS = ("edge",)       # 1.6: papers whose grain presets are built (1.4-1.5: endura, edge)
THRESHOLDS = {14: 60, 25: 50, 40: 40, 55: 35, 70: 28}           # Mark, 2026-11-27, slider (record only, not used from 1.5)
THRESHOLD = 21.7                # 1.12: Mark, 2026-12-25, yes / no test at Fit, Size 25: grain seen half the time (1.5-1.11: 13.1 at Size 70)
LEVELS_PER_AMOUNT = 0.1385      # 1.12: measured at Size 25 at Fit; 0.1224 at Size 70 (8-bit levels of grain per Amount unit)
VIEW_WIDTH_IN, VIEW_DISTANCE_IN, KODAK_DISTANCE_IN = 19.0, 25.0, 14.0
SIZE, FREQUENCY = 25, 50                                        # 1.12: was 70; see the revision history
REFERENCE_MAG = {"35mm": 4.4, "120": 2.6}                       # 1.12: a 4x6 print, magnifications of E-7022 (CHOICE)
PGI = {"35mm": (36.0, {4.4: 44, 8.8: 64}), "120": (56.0, {2.6: 33, 4.4: 44, 8.8: 64})}   # Kodak E-7022
TIERS = [("12MP", 0.7328, "files up to about 16 MP"), ("24MP", 1.0, "files of about 16-33 MP"),
         ("42MP", 1.1905, "files of about 33 MP and up")]      # 1.12: measured at Size 25 (0.909 / 1.050 at Size 70)
SHIPPED_TIER = "24MP"            # 1.7: one preset per format; 1.12: 12 / 42 MP need x0.73 / x1.19, given in the description
GRAIN_KEYS = ("GrainAmount", "GrainSize", "GrainFrequency")


def magnification(fmt):
    """of the full-screen reference view of 1.1-1.11 (record; 1.12 uses REFERENCE_MAG)"""
    return VIEW_WIDTH_IN * KODAK_DISTANCE_IN / VIEW_DISTANCE_IN * 25.4 / PGI[fmt][0]


def pgi_at(fmt, m):
    tab = PGI[fmt][1]; ks = sorted(tab)
    lo = max([k for k in ks[:-1] if k <= m] or [ks[0]]); hi = ks[ks.index(lo) + 1]
    return tab[lo] + (tab[hi] - tab[lo]) * math.log(m / lo) / math.log(hi / lo)


def factor(fmt):
    """granularity of Gold at the reference view, in multiples of the just-visible granularity"""
    return 1.06 ** ((pgi_at(fmt, REFERENCE_MAG[fmt]) - 25) / 2)


# ---------------------------------------------------------------- grain across tones
LR_LOCAL_GAIN = 1.25            # 1.12: Size 25, measured 1.23-1.26 (Mark's export of the test preset); 1.42 at Size 70
PLATEAU, END_LO, END_HI = 0.02, 0.005, 0.995                      # tmax100/grain.py: Lightroom mask rules
# 1.3: three masks with free trapezoids (tools/fit_masks.py 1.0) instead of 1.2's six on a fixed L* grid (Mark: "six
# seems excessive"). Worst fit error 0.34 8-bit levels at the strongest preset (1.2: 0.73). (name, LumRange a b c d)
RANGES_BY_PAPER = {
    "endura": [("Grain shadows", (0.049, 0.152, 0.413, 0.675)),
               ("Grain midtones", (0.152, 0.471, 0.660, 0.973)),
               ("Grain highlights", (0.445, 0.764, 0.990, 0.995))],
    # 1.4: fitted to the EDGE print's curve (tools/fit_masks.py 1.1, "3 edge"); the broad mask carries most of it
    # 1.8 (Gold 200 1.0, mask normalization with Mark: "go ahead"): two masks, as T-MAX. The three masks of 1.4 were
    # needed when the grain was strong (0.7.0: Amount 91 at middle gray, two masks 0.95 levels off); at 0.8.0's strength
    # (Amount 36 / 25) two masks fit within 0.25 levels (35 mm; the 0.55 tolerance stays). Fitted with tools/fit_masks.py
    # 1.2 "2 edge" (c <= 0.994 so every mask has a falloff, like 1.4's highlight mask). 1.4's three masks:
    # shadows (0.171, 0.408, 0.602, 0.707), midtones (0.005, 0.437, 0.735, 0.995), highlights (0.429, 0.779, 0.994, 0.995).
    "edge": [("Grain midtones", (0.005, 0.537, 0.635, 0.981)),
             ("Grain highlights", (0.628, 0.953, 0.974, 0.995))],
}
RANGES = RANGES_BY_PAPER["endura"]
PAPER_LABEL = {"endura": "Endura", "edge": "EDGE"}
SMOOTH_LOG = 0.1
_CURVES = {}


def lstar(v):
    import model as MD
    y = MD.srgb_decode(np.asarray(v, float))
    return np.where(y > 0.008856, 116 * np.cbrt(y) - 16, 903.3 * y) / 100


def tone_curve(paper="endura"):
    """(input L* grid, graininess relative to middle gray) from the film + print model on `paper`."""
    if paper not in _CURVES:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import model as MD
        m = MD.GoldPrint(paper)
        s = np.linspace(np.log10(0.18) - 3.2, m.white_logR, 3000)                # scene log reflectance, neutral
        Dn = m.film_density(np.repeat((MD.LOGH_REF + s - np.log10(0.18))[:, None], 3, 1))[:, 1]
        vout = MD.srgb_encode(m.from_scene(np.repeat(10 ** s[:, None], 3, 1)))[:, 1]
        grid = np.linspace(0, 1, 20001)
        vin = np.interp(s, MD.display_to_scene_log(grid), grid)
        with np.errstate(divide="ignore", invalid="ignore"):
            g = np.nan_to_num(np.abs(np.gradient(vout) / np.gradient(Dn))) * np.sqrt(Dn)
        n = int(4 * SMOOTH_LOG / (s[1] - s[0])); k = np.exp(-0.5 * (np.arange(-n, n + 1) * (s[1] - s[0]) / SMOOTH_LOG) ** 2)
        g = np.convolve(np.pad(g, n, mode="edge"), k / k.sum(), mode="valid")
        r = g / np.interp(MD.MID_DISPLAY, vin, g)
        L = lstar(vin); o = np.argsort(L)
        _CURVES[paper] = (L[o], r[o])
    return _CURVES[paper]


def _w(i, L, paper="endura"):
    a, b, c, d = RANGES_BY_PAPER[paper][i][1]
    return np.interp(L, [a, b, c, d], [0, 1, 1, 0], left=0, right=0)


def _mid_display():
    import model as MD
    return MD.MID_DISPLAY


def target(mid_amount, L, paper="endura"):
    Lc, rc = tone_curve(paper)
    return mid_amount * np.interp(L, Lc, rc)


def design(mid_amount, paper="endura"):
    """Global Amount 1 + LocalGrain per mask (least squares over input L* 0.02-0.98, middle gray held)."""
    L = np.linspace(0.02, 0.98, 400); want = target(mid_amount, L, paper); base = 1.0
    L = np.r_[L, float(lstar(_mid_display()))]; want = np.r_[want, mid_amount]
    wt = np.r_[np.ones(len(L) - 1), 200.0]
    H = np.stack([_w(i, L, paper) for i in range(len(RANGES_BY_PAPER[paper]))], 1) * 100 * LR_LOCAL_GAIN
    local, *_ = np.linalg.lstsq(H * wt[:, None], (want - base) * wt, rcond=None)
    return base, np.round(np.clip(local, -1, 1), 4)


def effective(base, local, L, paper="endura"):
    tot = np.full_like(np.asarray(L, float), base)
    for i, c in enumerate(local):
        tot = tot + c * 100 * LR_LOCAL_GAIN * _w(i, L, paper)
    return tot


def presets():
    """{name: (description, settings)}; settings may hold "_local" (LocalGrain per knot)."""
    out = {}
    for paper in SHIPPED_PAPERS:
        for fmt, label in (("35mm", "35 mm"), ("120", "120 (6x6)")):
            f, p = factor(fmt), pgi_at(fmt, REFERENCE_MAG[fmt])
            for tier, k, rng in TIERS:
                if tier != SHIPPED_TIER:                    # 1.7
                    continue
                mid = THRESHOLD * f * k
                base, local = design(mid, paper)
                assert round(mid) <= 100, (fmt, tier, mid)
                use = "" if paper == "endura" else " Made for Gold 200 Print; also works with Gold 200 Scan."
                desc = (f"Gold 200 grain, {label} negative (Amount {mid:.0f} at middle gray, Size {SIZE}), set for files of about 24 MP.{use} Lightroom shows it "
                        "stronger on small files and weaker on large ones: set this preset's Amount slider to about 75 for 12 MP or 120 for 42 MP. Strength from "
                        f"Kodak's Print Grain Index for Gold 200 (E-7022) for a 4x6 in. "
                        f"print seen from 14 in.: {p:.0f}, {f:.2f}x the grain "
                        "that is just noticeable, set from a measured visibility threshold (blind test). Across tones it follows the film and print "
                        f"{'' if paper == 'endura' else 'on EDGE paper '}(strongest in the midtones, fading in highlights and deep shadows) through {len(RANGES_BY_PAPER[paper])} luminance-range masks "
                        f"({', '.join(repr(n) for n, _ in RANGES_BY_PAPER[paper])}). Grain size is a choice (Kodak gives none), guided by a model of film grain in a print. To change grain presets, delete those masks in "
                        "the Masking panel first (applied presets add masks). Grain layer.")
                legacy = f"G200 Grain {fmt}" if paper == "endura" else f"G200 EDGE Grain {fmt}"
                name = f"G200 Grain {fmt}"                  # 1.7: "EDGE" dropped from the name (Mark, 2026-11-30)
                key = f"{legacy} {tier}"                    # 1.7: IDs kept from the former 24 MP preset
                out[name] = (desc, {"GrainAmount": f"{base:.0f}", "GrainSize": str(SIZE),
                                    "GrainFrequency": str(FREQUENCY), "_local": local, "_mid": round(mid, 2), "_paper": paper,
                                    "_key": key})
    return out                                      # 1.10: G200 Grain Off became G200 Reset (GLOBAL_PRESETS)


def _id(s):
    return hashlib.md5(("gold200-preset:" + s).encode()).hexdigest().upper()


def _mask_xml(name, local, paper="endura"):
    out = []
    ranges = RANGES_BY_PAPER[paper]
    for i, c in enumerate(local):
        if abs(c) < 0.0005:
            continue
        a, b, cc, d = ranges[i][1]
        out.append(f'''     <rdf:li>
      <rdf:Description
       crs:What="Correction"
       crs:CorrectionAmount="1"
       crs:CorrectionActive="true"
       crs:CorrectionName="{ranges[i][0]}"
       crs:CorrectionSyncID="{_id(name + 'c' + str(i))}"
       crs:LocalExposure="0"
       crs:LocalHue="0"
       crs:LocalSaturation="0"
       crs:LocalContrast="0"
       crs:LocalClarity="0"
       crs:LocalSharpness="0"
       crs:LocalBrightness="0"
       crs:LocalToningHue="0"
       crs:LocalToningSaturation="0"
       crs:LocalExposure2012="0"
       crs:LocalContrast2012="0"
       crs:LocalHighlights2012="0"
       crs:LocalShadows2012="0"
       crs:LocalWhites2012="0"
       crs:LocalBlacks2012="0"
       crs:LocalClarity2012="0"
       crs:LocalDehaze="0"
       crs:LocalLuminanceNoise="0"
       crs:LocalMoire="0"
       crs:LocalDefringe="0"
       crs:LocalTemperature="0"
       crs:LocalTint="0"
       crs:LocalTexture="0"
       crs:LocalGrain="{c:.4f}"
       crs:LocalCurveRefineSaturation="100">
      <crs:CorrectionMasks>
       <rdf:Seq>
        <rdf:li>
         <rdf:Description
          crs:What="Mask/RangeMask"
          crs:MaskActive="true"
          crs:MaskName="Luminance Range {i + 1}"
          crs:MaskBlendMode="0"
          crs:MaskInverted="false"
          crs:MaskSyncID="{_id(name + 'm' + str(i))}"
          crs:MaskValue="1">
         <crs:CorrectionRangeMask
          crs:Version="3"
          crs:Type="2"
          crs:Invert="false"
          crs:SampleType="0"
          crs:LumRange="{a:.6f} {b:.6f} {cc:.6f} {d:.6f}"
          crs:LuminanceDepthSampleInfo="0 0.468750 0.832845"/>
         </rdf:Description>
        </rdf:li>
       </rdf:Seq>
      </crs:CorrectionMasks>
      </rdf:Description>
     </rdf:li>''')
    return out


def write_preset(folder, name, desc, settings, version):
    """Header and mask format as tmax100/grain.py (validated in Lightroom Classic exports, T-MAX 0.7-0.9)."""
    settings = dict(settings); local = settings.pop("_local", None); settings.pop("_mid", None)
    paper = settings.pop("_paper", "endura"); key = settings.pop("_key", name)       # 1.7: IDs from key
    assert len(name) <= 30 and set(settings) == set(GRAIN_KEYS), name
    masks = _mask_xml(key, local, paper) if local is not None else []
    attrs = "\n".join(f'   crs:{k}="{v}"' for k, v in settings.items())
    ver = ('   crs:Version="18.7"\n   crs:CompatibleVersion="251920384"\n   crs:ProcessVersion="15.4"' if masks
           else '   crs:Version="15.0"')
    # masked presets: the header fields of tmax100/grain.py's presets, as Lightroom saved them (validated for masks)
    amount2 = '\n   crs:SupportsAmount2="True"' if masks else ""
    shows = ('\n   crs:RequiresRGBTables="False"\n   crs:ShowInPresets="True"\n   crs:ShowInQuickActions="False"'
             if masks else "")
    mg = ("\n   <crs:MaskGroupBasedCorrections>\n    <rdf:Seq>\n" + "\n".join(masks) +
          "\n    </rdf:Seq>\n   </crs:MaskGroupBasedCorrections>") if masks else ""
    x = f'''<x:xmpmeta xmlns:x="adobe:ns:meta/" x:xmptk="gold200 presets.py {version}">
 <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
  <rdf:Description rdf:about=""
    xmlns:crs="http://ns.adobe.com/camera-raw-settings/1.0/"
   crs:PresetType="Normal"
   crs:Cluster=""
   crs:UUID="{_id(key)}"{amount2}
   crs:SupportsAmount="True"
   crs:SupportsColor="True"
   crs:SupportsMonochrome="True"
   crs:SupportsHighDynamicRange="True"
   crs:SupportsNormalDynamicRange="True"
   crs:SupportsSceneReferred="True"
   crs:SupportsOutputReferred="True"{shows}
   crs:CameraModelRestriction=""
   crs:Copyright=""
   crs:ContactInfo=""
{ver}
{attrs}
   crs:HasSettings="True">
   <crs:Name>
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{name}</rdf:li>
    </rdf:Alt>
   </crs:Name>
   <crs:Group>
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{GROUP}</rdf:li>
    </rdf:Alt>
   </crs:Group>
   <crs:Description>
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{desc} Version {version}.</rdf:li>
    </rdf:Alt>
   </crs:Description>{mg}
  </rdf:Description>
 </rdf:RDF>
</x:xmpmeta>
'''
    ET.fromstring(x)
    with open(os.path.join(folder, name.replace(" ", "_") + ".xmp"), "w", newline="\n", encoding="utf-8") as f:
        f.write(x)


# 1.8 (2026-12-05): G200 Fill Flash. Mark made the preset in Lightroom Classic (KC_Flash_Photography.xmp, kept unchanged as
# data/lrc_fill_flash_template.xmp): a Depth Range mask (nearest ~47 % of each photo's depth, fading out by ~72 %) intersected
# with a large feathered radial (Lightroom stores Intersect as Subtract + Invert: MaskBlendMode 1, MaskInverted true).
# Reviewed and tested with Mark (test 0.1, 0.2): his Exposure +1.00 at mask Amount 133 (stored 0.25 = EV / 4, confirmed by
# Mark's slider readout) and warm Temperature +20 became a model of added light: Exposure = log2(1 + 2^-u) for a flash u stops
# under the ambient light, plus a local Shadows lift for the shaded parts, which added light raises most; no color shift (flash
# on daylight film - Gold 200 is daylight-balanced - is neutral). Mark chose u = 0.5 ("the .5 fill flash looks best"; u = 2
# was "overly subtle"): Exposure +0.77, Shadows +85 (Shadows judged by eye, not measured). Radial centered and inside the
# frame (FILL_RADIAL; Mark's reached past every edge). Amount 100.
FILL_U, FILL_EXP, FILL_SHADOWS = 0.5, 0.77, 85
FILL_RADIAL = (0.02, 0.02, 0.98, 0.98)   # Top, Left, Bottom, Right: Mark (2026-12-05): "the radial gradient is also a little too large-- the
# outer handles should sit within the frame when possible" - his ellipse reached past every edge; now 2 % inside each edge
FILL_NAME = "G200 Fill Flash"
assert abs(math.log2(1 + 2 ** -FILL_U) - FILL_EXP) < 0.005
FILL_DESC = ("Fill flash: light added to near subjects, falling off toward the frame edges, like an on-camera flash about half a stop "
             "under the ambient light. Exposure +0.77 is what that light adds where the sun already falls; Shadows +85 lifts the shaded "
             "parts of the subject more, as added light does. No color change: flash on daylight film is neutral. A photo technique, not "
             "film data; strength chosen in test photos. The mask intersects Depth Range (the nearest part of each photo's depth, so on a "
             "scene with no near subject the foreground gets the light) with a large radial; needs a recent Lightroom with Depth Range "
             "masking (made in Lightroom Classic 16). Flash power: the Fill flash mask's Amount slider in the Masking panel (lower for a weaker flash, higher for a stronger one). A starting point: move or rotate the radial, change the depth mask's feathering or widen the radial's feather to suit each photo. To remove it, delete the Fill flash mask in the Masking panel.")


def fill_flash_xmp(version):
    """Mark's Lightroom-saved preset with only name, group, description (+ version stamp), IDs, mask Amount, local Exposure /
    Shadows / Temperature and the radial's Left / Right replaced (each replacement must match exactly once)."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "lrc_fill_flash_template.xmp"), encoding="utf-8") as f:
        t = f.read()
    h = lambda k: _id(FILL_NAME + " " + k)
    for a, b in [('crs:UUID="B2430C73F5DB0A44883A7A46F3239345"', f'crs:UUID="{_id(FILL_NAME)}"'),
                 ('crs:CorrectionSyncID="B96D569CACD9334FB02B52621499E7BB"', f'crs:CorrectionSyncID="{h("c")}"'),
                 ('crs:MaskSyncID="0D4EF552D075C349ADE321FFE45EB3E9"', f'crs:MaskSyncID="{h("d")}"'),
                 ('crs:MaskSyncID="B38575C835E91B40A73D12F5A7A57757"', f'crs:MaskSyncID="{h("r")}"'),
                 ('>KC Flash Photography<', f'>{FILL_NAME}<'), ('>Kodachrome (KC)<', f'>{GROUP}<'),
                 ('crs:CorrectionAmount="1.33"', 'crs:CorrectionAmount="1"'),
                 ('crs:CorrectionName="Flash Photography"', 'crs:CorrectionName="Fill flash"'),   # 1.10: sentence case
                 ('crs:LocalExposure2012="0.25"', f'crs:LocalExposure2012="{FILL_EXP / 4:.6f}"'),
                 ('crs:LocalShadows2012="0"', f'crs:LocalShadows2012="{FILL_SHADOWS / 100:.2f}"'),
                 ('crs:LocalTemperature="0.2"', 'crs:LocalTemperature="0"'),
                 ('crs:Top="-0.049021"', f'crs:Top="{FILL_RADIAL[0]:.6f}"'), ('crs:Left="-0.183945"', f'crs:Left="{FILL_RADIAL[1]:.6f}"'),
                 ('crs:Bottom="1.031279"', f'crs:Bottom="{FILL_RADIAL[2]:.6f}"'), ('crs:Right="1.106377"', f'crs:Right="{FILL_RADIAL[3]:.6f}"'),
                 ('<crs:Description>\n    <rdf:Alt>\n     <rdf:li xml:lang="x-default"/>',
                  f'<crs:Description>\n    <rdf:Alt>\n     <rdf:li xml:lang="x-default">{FILL_DESC} Version {version}.</rdf:li>')]:
        assert t.count(a) == 1, a
        t = t.replace(a, b)
    ET.fromstring(t)
    return t


def write_fill_flash(folder, version):
    with open(os.path.join(folder, FILL_NAME.replace(" ", "_") + ".xmp"), "w", newline="\n", encoding="utf-8") as f:
        f.write(fill_flash_xmp(version))


# 1.9 (2026-12-12): G200 Film Sharpness. Kodak's only Gold 200 MTF is in publication 0087/00 "Farbwelt Film" (May 2000,
# KODAK FARBWELT 200 Klassik = Gold 200 for Germany / Austria; data/farbwelt200_mtf.csv, tools/digitize_farbwelt.py): the
# film's development edge effect lifts medium-fine detail to 138 % at 15 c/mm, 100 % at 40, 85 % at 50 - the opposite of
# Kodachrome (KC Film Sharpness blurs). tools/fit_film_sharpness.py 1.0 fits Lightroom's measured Texture / Sharpening
# responses (T-MAX's exports) to film / modeled sensor over 12-42 MP, with and without an anti-aliasing filter: negative
# alone Sharpening 6 + Texture +46 (an upper bound - Mark: "+46 texture is an upper boundary"); with a modeled print stage
# (enlarger + paper; no data) Sharpening 0 + Texture +35 (excellent enlarger) to +10-30 (good). Mark chose Sharpening 0 +
# Texture +30 from test presets at S6 / T+46 and S0 / T+30 ("+30 I think is more believable"). Against Lightroom's default
# sharpening the shipped setting lowers the mean error in every print case (negative x1.234 -> 1.185, excellent 1.210 ->
# 1.131, good 1.269 -> 1.162, minilab 1.386 -> 1.256). Global settings, no mask, as TMax100 No-AA Sharpening (T-MAX 1.1);
# Lightroom writes Sharpness and SharpenDetail without a sign.
FS_NAME = "G200 Film Sharpness"
FS_SETTINGS = (("Sharpness", "0"), ("SharpenRadius", "+1.0"), ("SharpenDetail", "25"), ("Texture", "+30"))
FS_DESC = ("Gold 200's crispness: the film's edge effect makes medium-fine detail stand out (Kodak's MTF for Gold 200, published "
           "in Germany in 2000, peaks at 138 % at 15 cycles/mm), while a print softens the finest detail. Sets Texture +30 and "
           "Sharpening 0 / 1.0 / 25 (Lightroom's raw default is 40): Texture from Kodak's MTF with an estimated print stage (no "
           "print data; chosen between the negative's +46 and the estimate's range in test photos), no digital sharpening on "
           "the finest detail. For 12-42 MP files: 35 mm negatives with any camera, 120 negatives with a camera without an "
           "anti-aliasing filter (120 with an AA filter: G200 Film Sharpness 120 AA). Replaces your Texture and "
           "Sharpening Amount, Radius and Detail; Masking is left alone. Optional - the profiles look right without it. "
           "G200 Reset undoes it.")


# 1.10 (2026-12-13): the other global-setting presets. G200 Film Sharpness 120 AA - a 120 (6x6) negative is enlarged 36/56 as
# much, so its fine detail lies further above the sensor's; with an anti-aliasing filter the camera has lost more, and the
# 35 mm setting (no sharpening) then does worse than Lightroom's default (good enlarger, 12-42 MP: worst x1.33 vs 1.23).
# Best by worst case there: Sharpening 30 + Texture +28, worst x1.105 (tools/fit_film_sharpness.py 1.1 --120-aa); its mean
# error is below both the default and the 35 mm setting in every print case. Its Lightroom response differs from the 35 mm
# setting by x1.53 / 1.24 / 1.05 at 3.3 / 6.5 / 15 px, about as much as T-MAX's AA / No-AA pair (x1.42 / 1.22 / 1.06), a
# split Mark already uses; Mark: add it "only if it's noticeably different".
FS120_NAME = "G200 Film Sharpness 120 AA"
FS120_SETTINGS = (("Sharpness", "30"), ("SharpenRadius", "+1.0"), ("SharpenDetail", "25"), ("Texture", "+28"))
FS120_DESC = ("Gold 200's crispness for 120 (6x6) negatives on a camera WITH an anti-aliasing filter: Texture +28 and Sharpening "
              "30 / 1.0 / 25. A 120 negative is enlarged less than 35 mm, so it holds more fine detail than the AA camera "
              "recorded; some digital sharpening brings it back. Fitted like G200 Film Sharpness (Kodak's MTF for Gold 200 with "
              "an estimated print stage, 12-42 MP). Every other case (35 mm, or 120 without an AA filter): G200 Film Sharpness. "
              "Replaces your Texture and Sharpening Amount, Radius and Detail; Masking is left alone. Optional - the profiles "
              "look right without it. G200 Reset undoes it.")
BURN_NAME = "G200 Edge Burn"
BURN_SETTINGS = (("PostCropVignetteAmount", "-15"), ("PostCropVignetteMidpoint", "+30"), ("PostCropVignetteFeather", "+80"),
                 ("PostCropVignetteRoundness", "0"), ("PostCropVignetteStyle", "+2"), ("PostCropVignetteHighlightContrast", "0"))
BURN_DESC = ("Darkroom edge burning: edges and corners a little darker, following the crop (Post-Crop Vignette, Color Priority, "
             "so hues hold), as printers gave a print's borders extra exposure to hold the eye in the frame. The same setting "
             "as TMax100 Edge Burn. A printing technique and a matter of taste, not film data; use the Amount slider. Replaces "
             "your post-crop vignette; G200 Reset undoes it.")
RESET_NAME, RESET_KEY = "G200 Reset", "G200 Grain Off"      # internal ID kept from G200 Grain Off (1.0-1.1)
RESET_SETTINGS = (("GrainAmount", "0"), ("GrainSize", "25"), ("GrainFrequency", "50"), ("Texture", "0"), ("Sharpness", "40"),
                  ("SharpenRadius", "+1.0"), ("SharpenDetail", "25"), ("PostCropVignetteAmount", "0"),
                  ("PostCropVignetteMidpoint", "+50"), ("PostCropVignetteFeather", "+50"), ("PostCropVignetteRoundness", "0"),
                  ("PostCropVignetteStyle", "+1"), ("PostCropVignetteHighlightContrast", "0"))
RESET_DESC = ("Everything the Gold 200 presets set, back to Lightroom's defaults: Grain (Amount 0), Texture 0, Sharpening 40 / "
              "1.0 / 25 (the raw default) and Post-Crop Vignette 0. Also clears your own edits to these. It cannot remove masks: "
              "delete the 'Grain ...' masks and the Fill flash mask in the Masking panel. Profile and white balance untouched. "
              "Replaces G200 Grain Off (same internal ID).")
# (name, settings, description, Amount slider, internal-ID key), in writing order
GLOBAL_PRESETS = [(FS_NAME, FS_SETTINGS, FS_DESC, False, FS_NAME), (FS120_NAME, FS120_SETTINGS, FS120_DESC, False, FS120_NAME),
                  (BURN_NAME, BURN_SETTINGS, BURN_DESC, True, BURN_NAME), (RESET_NAME, RESET_SETTINGS, RESET_DESC, False, RESET_KEY)]


def global_xmp(name, settings, desc, amount, key, version):
    """Global settings only, header as tmax100/extras.py 1.1. 1.10: one writer for every global-setting preset."""
    assert len(name) <= 30, name
    attrs = "\n".join(f'   crs:{k}="{v}"' for k, v in settings)
    a = "True" if amount else "False"
    x = f'''<x:xmpmeta xmlns:x="adobe:ns:meta/" x:xmptk="gold200 presets.py {version}">
 <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
  <rdf:Description rdf:about=""
    xmlns:crs="http://ns.adobe.com/camera-raw-settings/1.0/"
   crs:PresetType="Normal"
   crs:Cluster=""
   crs:UUID="{_id(key)}"
   crs:SupportsAmount2="{a}"
   crs:SupportsAmount="{a}"
   crs:SupportsColor="True"
   crs:SupportsMonochrome="True"
   crs:SupportsHighDynamicRange="True"
   crs:SupportsNormalDynamicRange="True"
   crs:SupportsSceneReferred="True"
   crs:SupportsOutputReferred="True"
   crs:RequiresRGBTables="False"
   crs:ShowInPresets="True"
   crs:ShowInQuickActions="False"
   crs:CameraModelRestriction=""
   crs:Copyright=""
   crs:ContactInfo=""
   crs:Version="18.7"
{attrs}
   crs:HasSettings="True">
   <crs:Name>
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{name}</rdf:li>
    </rdf:Alt>
   </crs:Name>
   <crs:Group>
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{GROUP}</rdf:li>
    </rdf:Alt>
   </crs:Group>
   <crs:Description>
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{desc} Version {version}.</rdf:li>
    </rdf:Alt>
   </crs:Description>
  </rdf:Description>
 </rdf:RDF>
</x:xmpmeta>
'''
    ET.fromstring(x)
    return x


def film_sharpness_xmp(version):
    """G200 Film Sharpness (no Amount slider: a partial strength means nothing here)."""
    return global_xmp(FS_NAME, FS_SETTINGS, FS_DESC, False, FS_NAME, version)


def write_film_sharpness(folder, version):
    with open(os.path.join(folder, FS_NAME.replace(" ", "_") + ".xmp"), "w", newline="\n", encoding="utf-8") as f:
        f.write(film_sharpness_xmp(version))


def write_global_presets(folder, version):
    """1.10: G200 Film Sharpness, G200 Film Sharpness 120 AA, G200 Edge Burn, G200 Reset."""
    for name, settings, desc, amount, key in GLOBAL_PRESETS:
        with open(os.path.join(folder, name.replace(" ", "_") + ".xmp"), "w", newline="\n", encoding="utf-8") as f:
            f.write(global_xmp(name, settings, desc, amount, key, version))
