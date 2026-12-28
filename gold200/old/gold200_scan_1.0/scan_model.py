"""scan_model.py 1.0 (2026-12-27) - Gold 200 as a scanned negative: Lightroom rendering in, scan out. Uses gold200/model.py for Kodak's
film data and Lightroom's tone curve; nothing here changes that file.

Steps (display and scene colors are linear ProPhoto; 18 % gray = 0.18)
  1. Lightroom's tone is undone (model.display_to_scene).
  2. Exposure of the film's three layers: the geometric mean of gold200's own camera -> film map (film_map "reds") and a second map
     fitted on Adobe Standard's color for 46 cameras (data/camera_map.csv, tools/fit_camera_map.py).
  3. The layers' effect on each other: six numbers fitted to real Gold 200 negatives (LAYER), limited to the range seen on the
     charts (LIMIT). Grays do not change.
  4. The negative is read as photo paper reads it and inverted through its own grays. The three layers are shown as the sRGB
     primaries (a choice). Nothing pulls the result toward accurate color.
  5. Tone: Lightroom's default, then a gray curve from Kodak's E-7022 characteristic curves: the negative inverted with one constant
     contrast, the scanner's black point set at the clear film base (a choice), middle gray kept.
Near black two easings keep the steps smooth (choices): FADE, the film color fades out; EASE, output is never darker than 0.45 x input.

Layer effect fitted to measurements by Paulo Cunha Martins - Alchemy Color (Athanor 2027), CC BY-SA 4.0. This file: MIT.
"""
import importlib.util, json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); GOLD = os.path.join(os.path.dirname(HERE), "gold200")
def load(name, path):                    # films have files of the same names: load by path
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
MD = load("gold200_model", os.path.join(GOLD, "model.py"))
E, D = MD.srgb_encode, MD.srgb_decode

LAYER = np.array([[0, .129, .323], [-.064, 0, -.164], [-.044, .271, 0]])      # row: layer affected (red, green, blue); column: layer acting
LIMIT = np.array([[.14634, .06426, .08297], [.16056, .05351, .05888]])         # largest shift down / up per layer, log exposure
FADE = (.002, .0125)                                                           # scene light: film color off below, full above
EASE, EASE_END = .45, (.25, .40)                                               # display input where the easing ends
MID = 119 / 255                                                                # Lightroom's middle gray, kept
_PP = np.array([[0.7976749, 0.1351917, 0.0313534], [0.2880402, 0.7118741, 0.0000857], [0, 0, 0.8252100]])
_BR = np.array([[1.0478112, .0228866, -.0501270], [.0295424, .9904844, -.0170491], [-.0092345, .0150436, .7521316]])
_S = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
SRGB_TO_PP = np.linalg.inv(_PP) @ _BR @ _S
_v = np.linspace(0, 1, 4001); _l = MD.display_to_scene_log(_v)

def span(x, f):
    """Apply a curve to the largest and smallest channel and keep the middle one's place between them (as Lightroom's tone does)."""
    hi, lo = x.max(-1), x.min(-1); a, b = f(hi), f(lo); d = hi - lo
    t = np.where((d > 1e-12)[..., None], (x - lo[..., None]) / np.maximum(d, 1e-12)[..., None], 0); return b[..., None] + t * (a - b)[..., None]

def tone(lin):
    """Scene light -> display light with Lightroom's default tone (the inverse of model.display_to_scene)."""
    return span(np.maximum(lin, 0), lambda x: D(np.interp(np.log10(np.maximum(x, 1e-9)), _l, _v)))

smooth = lambda t: (lambda c: c * c * (3 - 2 * c))(np.clip(t, 0, 1))

def camera_map():
    p = os.path.join(HERE, "data", "camera_map.csv"); head = {}
    for line in open(p, encoding="utf-8"):
        if line.startswith("# ") and " = " in line: k, v = line[2:].split(" = ", 1); head[k] = v
    n = int(head["grid"]); T = np.loadtxt(p, delimiter=",", comments="#", skiprows=sum(1 for l in open(p, encoding="utf-8") if l.startswith("#")) + 1).reshape(n, n, 3)
    return np.linspace(-.1, 1, n), T, np.array(json.loads(head["corr"])), np.array(json.loads(head["hull"]))

class Scan:
    def __init__(self, layer=LAYER, limit=LIMIT):
        self.g = MD.GoldPrint("edge", film_map="reds"); self.layer, self.limit = np.asarray(layer), limit; self.map = camera_map(); self._gray_curve()

    def exposure(self, scene):
        r = np.maximum(np.asarray(scene, float), 0); t = r.sum(-1, keepdims=True); c = np.where(t > 1e-12, r / np.maximum(t, 1e-12), 1 / 3)[..., :2]
        ax, T, corr, hull = self.map; e = t * MD.bilinear(ax, T, MD.hull_project(c.reshape(-1, 2), hull)).reshape(r.shape) * corr
        return np.where(t > 1e-12, np.sqrt(np.maximum(self.g.film_exposure(r), 1e-9) * np.maximum(e, 1e-9)), 0)

    def _place(self, L):                 # position (0-1) of each layer on its own Kodak curve
        g = self.g; return np.stack([(np.interp(L[..., j], g.f_logH, g.f_D[j]) - g.f_dmin[j]) / (g.f_D[j, -1] - g.f_dmin[j]) for j in range(3)], -1)

    def layers(self, L):
        """log exposure (..., 3) -> log exposure that gives the same density on a neutral scale, with the layers acting on each other."""
        own = self._place(L); o = np.stack([(self._place(np.repeat(L[..., i:i + 1], 3, -1)) - own) @ self.layer[i] for i in range(3)], -1)
        if self.limit is None: return L + o
        m = np.where(o >= 0, self.limit[1], self.limit[0]); return L + m * np.tanh(o / m)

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
