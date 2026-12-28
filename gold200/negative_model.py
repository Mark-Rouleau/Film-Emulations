"""negative_model.py 2.2 (2026-12-28) - Gold 200 from measured negatives: Lightroom rendering in, scan or print out. Replaces
gold200_scan/scan_model.py 1.0 (kept in old/gold200_scan_1.0/). Kodak's film and paper data and Lightroom's tone curve come from model.py,
which is unchanged (other films use it too).

The negative (class Negative), the same for the scan and the print; scene colors are linear ProPhoto, 18 % gray = 0.18
  1. Lightroom's tone is undone (model.display_to_scene).
  2. NEW in 2.0: Adobe Standard's average hue lean in yellow-greens and greens is taken out (LEAN: median of 46 cameras in daylight
     of 5000-7500 K, up to 6.1 degrees; tools/fit_camera_map.py). Without it sunlit leaves could turn gold. One profile cannot follow each camera; this is the average.
  3. Exposure of the film's three layers: the geometric mean of model.py's camera -> film map (film_map "reds") and a second map fitted on
     Adobe Standard's color for the same cameras (data/camera_map.csv).
  4. The layers' effect on each other: six numbers fitted to real Gold 200 negatives (LAYER), limited to the range seen on the charts
     (LIMIT). Grays do not change.
The scan (class Scan)
  5. The negative is read as photo paper reads it and inverted through its own grays; the three layers are shown as the sRGB primaries (a choice).
  6. Tone: Lightroom's default, then a gray curve from Kodak's E-7022 characteristic curves: inverted with one constant contrast, the black
     point at the clear film base (a choice), middle gray kept. Near black: FADE, the film color fades out; EASE, output never darker than
     0.45 x input (choices, for smooth steps).
The print (class Print)
  5. model.py's print on Kodak EKTACOLOR EDGE paper (E-7020), with the gray scale of the former Gold 200 Lab Print.
  6. The paper's gray black is stretched to full black on BRIGHTNESS only, one factor for all three channels (a choice). Lab Print stretched
     each channel by itself, which also strengthens dark colors.
  7. GREENS take the scan's hue and strength at the print's own lightness (a choice): the film without paper was checked on real negatives,
     the paper model never on a real print. On its own it makes shaded leaves nearly gray and sunlit leaves about 23 % stronger than the scan.

2.1 against 2.0 (a test build, never released): LEAN measured in 5000-7500 K light instead of 5000 K only (up to 5.5 degrees), because Adobe
Standard's lean grows in cloudy light. Greens turn about 1 degree further from yellow; nothing else changes.

2.2 against 2.1 (a test build, never released): step 7 of the print. The scan is unchanged.

Layer effect fitted to measurements by Paulo Cunha Martins - Alchemy Color (Athanor 2027), CC BY-SA 4.0. This file: MIT.
"""
import importlib.util, json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); GOLD = HERE
def load(name, path):                    # films have files of the same names: load by path
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
MD = load("gold200_model", os.path.join(GOLD, "model.py"))
E, D = MD.srgb_encode, MD.srgb_decode

LAYER = np.array([[0, .129, .323], [-.064, 0, -.164], [-.044, .271, 0]])      # row: layer affected (red, green, blue); column: layer acting
LIMIT = np.array([[.14634, .06426, .08297], [.16056, .05351, .05888]])         # largest shift down / up per layer, log exposure
FADE = (.002, .0125)                                                           # scene light: film color off below, full above
EASE, EASE_END = .45, (.25, .40)                                               # display input where the easing ends
GREEN = (88, 108, 160, 185)                                                    # step 7: hue of the scan's color where it starts, is full, starts to end, ends
GREEN_L = (6, 20)                                                              # and the print's Oklab lightness (x100): off below, full above
MID = 119 / 255                                                                # Lightroom's middle gray, kept
_PP = np.array([[0.7976749, 0.1351917, 0.0313534], [0.2880402, 0.7118741, 0.0000857], [0, 0, 0.8252100]])
_BR = np.array([[1.0478112, .0228866, -.0501270], [.0295424, .9904844, -.0170491], [-.0092345, .0150436, .7521316]])
_S = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
SRGB_TO_PP = np.linalg.inv(_PP) @ _BR @ _S
# Oklab x100 (ProPhoto's white adapted, so grays have no hue)
_M1 = np.array([[0.8189330101, 0.3618667424, -0.1288597137], [0.0329845436, 0.9293118715, 0.0361456387], [0.0482003018, 0.2643662691, 0.6338517070]])
_M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]])
_TO = (np.linalg.inv(_BR) @ _PP).T @ _M1.T; _FROM1, _FROM2 = np.linalg.inv(_M2.T), np.linalg.inv(_TO)
def oklab(lin): return np.cbrt(np.maximum(np.asarray(lin, float) @ _TO, 0)) @ _M2.T * 100
hue = lambda q: np.degrees(np.arctan2(q[..., 2], q[..., 1])) % 360
chroma = lambda q: np.hypot(q[..., 1], q[..., 2])
LEAN_HUES = np.arange(85, 171, 5.)       # Oklab hue as Adobe Standard shows it -> degrees to turn it back, eased in and out over 15 degrees
LEAN = np.array([1.3, 2.4, 3.5, 4.5, 5.5, 6.1, 5.7, 4.5, 3.5, 3.0, 2.8, 2.5, 2.3, 2.2, 1.9, 1.1, .2, -.6])
_v = np.linspace(0, 1, 4001); _l = MD.display_to_scene_log(_v)

def span(x, f):
    """Apply a curve to the largest and smallest channel and keep the middle one's place between them (as Lightroom's tone does)."""
    hi, lo = x.max(-1), x.min(-1); a, b = f(hi), f(lo); d = hi - lo
    t = np.where((d > 1e-12)[..., None], (x - lo[..., None]) / np.maximum(d, 1e-12)[..., None], 0); return b[..., None] + t * (a - b)[..., None]

def tone(lin):
    """Scene light -> display light with Lightroom's default tone (the inverse of model.display_to_scene)."""
    return span(np.maximum(lin, 0), lambda x: D(np.interp(np.log10(np.maximum(x, 1e-9)), _l, _v)))

smooth = lambda t: (lambda c: c * c * (3 - 2 * c))(np.clip(t, 0, 1))
_turn = LEAN * smooth((LEAN_HUES - 85) / 15) * smooth((170 - LEAN_HUES) / 15)

def undo_lean(x):
    """Turn greens back by Adobe Standard's average lean; lightness and chroma stay."""
    x = np.maximum(np.asarray(x, float), 0); q = oklab(x); a = np.radians(np.interp(hue(q), LEAN_HUES, _turn, left=0, right=0)); c, s = np.cos(a), np.sin(a)
    return np.maximum(((np.stack([q[..., 0], q[..., 1] * c - q[..., 2] * s, q[..., 1] * s + q[..., 2] * c], -1) / 100) @ _FROM1) ** 3 @ _FROM2, 0)

def camera_map():
    p = os.path.join(HERE, "data", "camera_map.csv"); head = {}
    for line in open(p, encoding="utf-8"):
        if line.startswith("# ") and " = " in line: k, v = line[2:].split(" = ", 1); head[k] = v
    n = int(head["grid"]); T = np.loadtxt(p, delimiter=",", comments="#", skiprows=sum(1 for l in open(p, encoding="utf-8") if l.startswith("#")) + 1).reshape(n, n, 3)
    return np.linspace(-.1, 1, n), T, np.array(json.loads(head["corr"])), np.array(json.loads(head["hull"]))

class Negative:
    def __init__(self, layer=LAYER, limit=LIMIT, lean=True):
        self.g = MD.GoldPrint("edge", film_map="reds"); self.layer, self.limit, self.lean = np.asarray(layer), limit, lean; self.map = camera_map()

    def exposure(self, scene):
        r = undo_lean(scene) if self.lean else np.maximum(np.asarray(scene, float), 0); t = r.sum(-1, keepdims=True); c = np.where(t > 1e-12, r / np.maximum(t, 1e-12), 1 / 3)[..., :2]
        ax, T, corr, hull = self.map; e = t * MD.bilinear(ax, T, MD.hull_project(c.reshape(-1, 2), hull)).reshape(r.shape) * corr
        return np.where(t > 1e-12, np.sqrt(np.maximum(self.g.film_exposure(r), 1e-9) * np.maximum(e, 1e-9)), 0)

    def _place(self, L):                 # position (0-1) of each layer on its own Kodak curve
        g = self.g; return np.stack([(np.interp(L[..., j], g.f_logH, g.f_D[j]) - g.f_dmin[j]) / (g.f_D[j, -1] - g.f_dmin[j]) for j in range(3)], -1)

    def layers(self, L):
        """log exposure (..., 3) -> log exposure that gives the same density on a neutral scale, with the layers acting on each other."""
        own = self._place(L); o = np.stack([(self._place(np.repeat(L[..., i:i + 1], 3, -1)) - own) @ self.layer[i] for i in range(3)], -1)
        if self.limit is None: return L + o
        m = np.where(o >= 0, self.limit[1], self.limit[0]); return L + m * np.tanh(o / m)

class Scan(Negative):
    def __init__(self, layer=LAYER, limit=LIMIT, lean=True): super().__init__(layer, limit, lean); self._gray_curve()

    def film_tone(self, light):
        """Neutral scene light -> what an inversion with one constant contrast makes of Kodak's curve (toe, film base and shoulder stay in)."""
        return .18 * 10 ** np.interp(np.log10(np.maximum(light, 1e-9) / .18), self._cx, self._cy)

    def _gray_curve(self):
        g = self.g; x = np.linspace(g.href - 3.5, g.href + 3.2, 3000); d = g.film_density(np.repeat(x[:, None], 3, 1)); k = (x > g.href - .3) & (x < g.href + 1.2); n = []
        self.slopes = []
        for i in range(3): a = np.polyfit(x[k], d[k, i], 1); n.append((d[:, i] - a[1]) / a[0] - g.href); self.slopes.append(float(a[0]))
        r = np.mean(n, 0); self._cx = x - g.href; self._cy = r - np.interp(0, self._cx, r)
        v = np.linspace(0, 1, 4097); s = MD.display_to_scene(D(np.repeat(v[:, None], 3, 1)), black_is_zero=False)[:, 1]
        show = lambda q: tone(np.repeat(self.film_tone(q)[:, None], 3, 1))[:, 1]; self.base = float(show(np.array([1e-9]))[0])
        def curve(ev): y = show(s * 2 ** ev); return E(np.clip((y - self.base) / (y[-1] - self.base), 0, 1))
        a, b = -.5, .5
        for _ in range(60): m = (a + b) / 2; a, b = (m, b) if np.interp(MID, v, curve(m)) < MID else (a, m)
        self.shift = (a + b) / 2; y = np.maximum.accumulate(curve(self.shift)); y[0] = 0
        w = smooth((v - EASE_END[0]) / (EASE_END[1] - EASE_END[0])); e = np.maximum.accumulate((y ** 6 + (EASE * v) ** 6) ** (1 / 6))
        self.gv, self.gy = v, np.maximum.accumulate(e * (1 - w) + y * w)

    def __call__(self, enc):
        """Profile-table input (ProPhoto, sRGB-encoded) -> output (same encoding)."""
        x = MD.display_to_scene(D(np.clip(np.asarray(enc, float), 0, 1)), black_is_zero=False); h = self.g.href
        L = h + np.log10(np.maximum(self.exposure(x), 1e-7) / .18); o = np.maximum(.18 * 10 ** (self.layers(L) - h) @ SRGB_TO_PP.T, 1e-9)
        x = np.maximum(x, 1e-9); w = smooth(np.log(x.max(-1, keepdims=True) / FADE[0]) / np.log(FADE[1] / FADE[0])); o = o ** w * x ** (1 - w)
        return np.clip(span(E(np.clip(tone(o), 0, 1)), lambda q: np.interp(q, self.gv, self.gy)), 0, 1)

class Print(MD.GoldPrint):
    def __init__(self, lean=True, greens=True):
        self.scan = Scan(lean=lean) if greens else None
        self.neg = Negative(lean=False); self.full = False; super().__init__("edge", film_map="reds")      # grays: solved as model.py does
        g = np.repeat(np.logspace(-4.5, 1.2, 900)[:, None], 3, 1); self.gray_out = super().from_scene(g) @ _PP[1]        # Lab Print's gray scale
        raw = self._paper(g); self.gray_raw = raw / self.white; self.gray_y = raw @ _PP[1] / (self.white @ _PP[1]); self.neg.lean = lean; self.full = True

    def logH_from_scene(self, scene):
        return self.neg.layers(self.href + np.log10(np.maximum(self.neg.exposure(scene), 1e-7) / .18))

    def _paper(self, scene): return self.print_rgb(self.printing_density(self.logH_from_scene(np.asarray(scene, float))), self.printer)

    def from_scene(self, scene):
        if not self.full: return super().from_scene(scene)
        rising = lambda v: np.r_[True, np.diff(np.maximum.accumulate(v)) > 1e-9]
        r = self._paper(scene) / self.white; o = np.empty_like(r)
        for c in range(3): i = rising(self.gray_raw[:, c]); o[..., c] = np.interp(r[..., c], self.gray_raw[i, c], self.gray_y[i])       # grays neutral
        y = o @ _PP[1]; i = rising(self.gray_y); return o * (np.interp(y, self.gray_y[i], self.gray_out[i]) / np.maximum(y, 1e-9))[..., None]

    def __call__(self, enc):
        p = super().__call__(enc)
        if self.scan is None: return p
        a, b = oklab(D(p)), oklab(D(self.scan(enc))); h, L = hue(b), a[..., 0]; g = GREEN
        w = smooth((h - g[0]) / (g[1] - g[0])) * smooth((g[3] - h) / (g[3] - g[2])) * smooth((L - GREEN_L[0]) / (GREEN_L[1] - GREEN_L[0]))
        r = np.minimum(L / np.maximum(b[..., 0], 1e-6), 1.3)                  # strength in proportion to lightness
        o = np.stack([L] + [a[..., i] * (1 - w) + b[..., i] * r * w for i in (1, 2)], -1)
        return np.where((w > 0)[..., None], E(np.clip(((o / 100) @ _FROM1) ** 3 @ _FROM2, 0, 1)), p)
