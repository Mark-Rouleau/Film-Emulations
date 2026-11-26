"""Film + paper tone model.  Maps an Adobe Standard display value (sRGB-encoded, neutral) to the
display value of a print made from a T-MAX negative.

Chain:  display v --(inverse of measured Adobe Standard curve)--> scene log exposure
        --(Kodak characteristic curve for the chosen developer/time, F-4016)--> negative density
        --(generic grade-2 paper model, own definition)--> print reflectance --> display.

Camera exposure: metered at the chosen EI.  18% gray at EI 100 sits 1.1 log above the ISO speed
point of the D-76 6.5 min curve (ISO 6 relation H_g/H_m = 12.5); each doubling of EI gives the film
0.301 log less exposure.  So a push shows Kodak's real shadow loss, a stronger developer real gain.

Printing (own model): normal grade-2 paper; film base+fog prints as maximum black ("minimum time for
maximum black"); Adobe Standard white prints as white; print exposure puts 18% gray at display
middle gray, so Lightroom exposure keeps its meaning.
"""
import os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MID_DISPLAY = 0.466            # sRGB-encoded 18% gray (L* ~ 50)
PAPER_DMIN, PAPER_DMAX, PAPER_ISO_RANGE = 0.07, 2.10, 1.10   # generic grade-2 RC glossy
REFERENCE_CURVE = "tmax100_d76_6p5min.csv"

def _csv(name):
    return np.loadtxt(os.path.join(HERE, "data", name), delimiter=",", comments="#")

def srgb_decode(v):
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)

def srgb_encode(v):
    v = np.clip(v, 0, 1)
    return np.where(v <= 0.0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - 0.055)

# --- inverse Adobe Standard: display -> scene log reflectance (18% -> log10 .18)
_gs = _csv("adobe_standard_grayscale_measured.csv")            # density, display
_gs_logR, _gs_v = -_gs[:, 0], _gs[:, 1]
_o = np.argsort(_gs_v); _gs_v, _gs_logR = _gs_v[_o], _gs_logR[_o]
_shift = np.log10(0.18) - np.interp(MID_DISPLAY, _gs_v, _gs_logR)

def display_to_scene_log(v):
    v = np.asarray(v, float)
    lo_s = (_gs_logR[1] - _gs_logR[0]) / (_gs_v[1] - _gs_v[0])
    hi_s = (_gs_logR[-1] - _gs_logR[-2]) / (_gs_v[-1] - _gs_v[-2])
    out = np.interp(v, _gs_v, _gs_logR)
    out = np.where(v < _gs_v[0], _gs_logR[0] + (v - _gs_v[0]) * lo_s, out)
    out = np.where(v > _gs_v[-1], _gs_logR[-1] + (v - _gs_v[-1]) * hi_s, out)
    return out + _shift

# --- paper: logistic in log exposure, slope set by ISO range (Dmin+0.04 .. 0.9*Dmax)
_dD = PAPER_DMAX - PAPER_DMIN
_a, _b = 0.04 / _dD, (0.9 * PAPER_DMAX - PAPER_DMIN) / _dD
def paper_k(iso_range):
    return iso_range / (np.log(_b / (1 - _b)) - np.log(_a / (1 - _a)))

PAPER_K = paper_k(PAPER_ISO_RANGE)
GRADE1_ISO_RANGE = 1.30          # softer print (0.16.0, Soft profiles); same paper model, lower contrast

def paper_density(x, k=None):
    return PAPER_DMIN + _dD / (1 + np.exp(-x / (PAPER_K if k is None else k)))

def _print_display(neg_d, x0, k=None):
    D = paper_density(x0 - neg_d, k)
    R, Rw, Rk = 10 ** -D, 10 ** -PAPER_DMIN, 10 ** -PAPER_DMAX
    return (R - Rk) / (Rw - Rk)

def speed_point(curve):
    c = _csv(curve); fog = c[:3, 1].mean()
    return float(np.interp(fog + 0.1, c[:, 1], c[:, 0]))

LOGH_MID_EI100 = speed_point(REFERENCE_CURVE) + 1.1

class Tone:
    def __init__(self, curve=REFERENCE_CURVE, ei=100, paper_iso_range=None):
        c = _csv(curve)
        self.k = None if paper_iso_range is None else paper_k(paper_iso_range)   # None = grade 2 (unchanged)
        self.logE, self.D = c[:, 0], c[:, 1]
        self.fog = float(self.D[:3].mean())
        self.ei = ei
        self.speed_point = speed_point(curve)
        self.logh_mid = LOGH_MID_EI100 - np.log10(ei / 100.0)
        self.dmid = float(self.neg_density(self.logh_mid))
        self.dwhite = float(self.neg_density(self.logh_mid + display_to_scene_log(1.0) - np.log10(0.18)))
        target = float(srgb_decode(MID_DISPLAY))
        lo, hi = -5.0, 5.0
        for _ in range(80):
            m = (lo + hi) / 2
            if self._norm_print(self.dmid, m) < target: hi = m   # too dark -> less print exposure
            else: lo = m
        self.x0 = (lo + hi) / 2

    def neg_density(self, logH):
        hi_slope = (self.D[-1] - self.D[-5]) / (self.logE[-1] - self.logE[-5])
        d = np.interp(logH, self.logE, self.D)
        return np.where(logH > self.logE[-1], self.D[-1] + (logH - self.logE[-1]) * hi_slope, d)

    def _norm_print(self, neg_d, x0):
        k = _print_display(self.fog, x0, self.k)
        return np.clip((_print_display(neg_d, x0, self.k) - k) / (_print_display(self.dwhite, x0, self.k) - k), 0, None)

    def __call__(self, v):
        s = display_to_scene_log(v)
        logH = self.logh_mid + (s - np.log10(0.18))
        out = srgb_encode(self._norm_print(self.neg_density(logH), self.x0))
        return np.where(np.asarray(v) <= 0, 0.0, out)

    @property
    def shadow_stops_vs_box(self):
        """Effective film speed implied by the curve vs. the EI used, in stops (+ = more shadow room)."""
        return float(np.log2((0.8 / 10 ** self.speed_point) / self.ei))

tone = Tone()            # default: D-76 6.5 min at EI 100 (v0.3.0 behavior)
SPEED_POINT, LOGH_MID = tone.speed_point, tone.logh_mid

if __name__ == "__main__":
    import sys
    pairs = [("tmax100_d76_6p5min.csv", 100), ("tmax100_d76_6p5min.csv", 200), ("tmax100_d76_8p25min.csv", 400),
             ("tmax100_tmaxdev_7p5min.csv", 100), ("tmax100_tmaxdev_12p25min.csv", 400)]
    ts = [Tone(c, e) for c, e in pairs]
    print("input " + " ".join(f"{c.split('_')[1][:6]}{c.split('_')[2][:5]}@{e:<4d}" for c, e in pairs))
    print("shadow" + " ".join(f"{t.shadow_stops_vs_box:+15.2f}" for t in ts))
    for v in [10, 20, 30, 40, 57, 80, 108, 119, 140, 160, 185, 210, 230, 255]:
        print(f"{v:5d} " + " ".join(f"{float(t(v / 255)) * 255:15.1f}" for t in ts))
