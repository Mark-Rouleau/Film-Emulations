"""kodalith_model.py 1.0 (2026-12-25) - Kodalith Ortho Type 3 in D-11, scanned or printed.

Chain: Lightroom's Adobe Standard value -> scene light, channel by channel (inverse of tmax100's measured Adobe Standard
curve) -> one exposure, with weights fitted to an orthochromatic sensitivity under D50 -> Kodak's D-11 characteristic
curve (TI1105, 2 min) -> SCAN: density, base to the curve's end, mapped in a straight line to display brightness; or
PRINT: the generic grade 2 paper of tmax100/tone.py. 18 % gray stays at display middle gray in both.

Data: the tone curve. Stand-in: the color response is KODAK EL Camera Film's (TI2104), a sister film made for the same
developers; no curve for Kodalith itself was found. Choices: the scan's straight line, and the print's middle gray at
film density 0.75.

The weights are a least-squares fit in RELATIVE error over tmax100/build.py's 4,000 synthetic spectra: a film this steep
turns ratios, not differences, into tone. (T-MAX 100 fits absolute error.)
"""
import csv, importlib.util, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.dirname(HERE)
TMAX = os.path.join(FILM, "..", "tmax100")
sys.path.insert(0, TMAX)
def _load(name, fn):
    spec = importlib.util.spec_from_file_location(name, os.path.join(TMAX, fn)); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m); return m
TB = _load("tmax100_build", "build.py"); T = _load("tmax100_tone", "tone.py")
MID = T.MID_DISPLAY
FLOOR = 0.18 * 2 ** -9          # least exposure: nine stops under middle gray (deep black in both profiles)
PRINT_MID_DENSITY = 0.75
CURVE = "d11_2.0"

def rows(fn):
    with open(os.path.join(FILM, "data", fn), encoding="utf-8") as f:
        return list(csv.DictReader(l for l in f if not l.startswith("#")))

def sensitivity(fn="el_camera_sensitivity.csv", violet=0.0):
    """Linear sensitivity on tmax100's wavelengths; flat below the chart, its last slope continued above it."""
    r = rows(fn); w = np.array([float(a["wavelength_nm"]) for a in r]); s = np.array([float(a["log_sensitivity"]) for a in r])
    q = np.interp(TB.WL, w, s); m = TB.WL > w[-1]
    q[m] = s[-1] + (s[-1] - s[-2]) / (w[-1] - w[-2]) * (TB.WL[m] - w[-1])
    return 10 ** (q + violet * np.clip((440 - TB.WL) / 30, 0, 1))

def true_exposure(refl, sens):
    k = sens * TB.ILLUM; return (refl * k).sum(1) / k.sum()

def fit_weights(sens):
    resp = true_exposure(TB.TRAIN, sens); e = 1 / np.maximum(resp, .03)
    w, *_ = np.linalg.lstsq(TB.TRAIN_RGB * e[:, None], resp * e, rcond=None)
    return w / w.sum()

class Kodalith:
    def __init__(self, sens=None, curve=CURVE):
        self.w = fit_weights(sensitivity() if sens is None else sens)
        r = [a for a in rows("kodalith_characteristic.csv") if a["curve"] == curve]
        self.h = np.array([float(a["rel_logH"]) for a in r]); self.d = np.array([float(a["density"]) for a in r])
        self.fog = self.d[:3].mean(); self.dmax = self.d[-1]
        self.scan_mid = self.fog + MID * (self.dmax - self.fog)
        lo, hi = -5, 5                                   # print exposure that puts 18 % gray at display middle gray
        for _ in range(60):
            m = (lo + hi) / 2
            lo, hi = (lo, m) if self._norm(PRINT_MID_DENSITY, m) < T.srgb_decode(MID) else (m, hi)
        self.x0 = (lo + hi) / 2
    def density(self, logh): return np.interp(logh, self.h, self.d)
    def logh_at(self, D): return np.interp(D, self.d + np.arange(len(self.d)) * 1e-9, self.h)
    def _norm(self, D, x0):
        p = lambda q: T._print_display(q, x0)
        return (p(D) - p(self.fog)) / (p(self.dmax) - p(self.fog))
    def scan(self, dl):                                  # dl: log10 exposure over 18 % gray
        return np.clip((self.density(self.logh_at(self.scan_mid) + dl) - self.fog) / (self.dmax - self.fog), 0, 1)
    def print_(self, dl):
        return T.srgb_encode(self._norm(self.density(self.logh_at(PRINT_MID_DENSITY) + dl), self.x0))
    def exposure(self, disp):
        """disp: ProPhoto primaries, sRGB curve (Lightroom's table space) -> log10 exposure over 18 % gray."""
        return np.log10(np.maximum(10 ** T.display_to_scene_log(np.asarray(disp, float)) @ self.w, FLOOR) / 0.18)
    def render(self, disp, look):
        """One gray per color, sRGB curve; black pinned to 0 and white to 1."""
        f = {"scan": self.scan, "print": self.print_}[look]
        y = lambda v: np.clip(f(self.exposure(v)), 0, 1)
        k, w = y(np.zeros((1, 3)))[0], y(np.ones((1, 3)))[0]
        return np.clip((y(disp) - k) / (w - k), 0, 1)
