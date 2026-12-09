"""TC process model: the three-strip camera, the dye-transfer print and its projection (model 1.0).

Chain: scene spectrum -> three camera records (beam-splitter prism, filters, emulsions) -> print density per record
(tone in build.py) -> gray-balanced dye amounts (a neutral gray prints neutral) -> transmission of the three dyes
under the projector light -> XYZ.

Sources:
- Camera: 2/3 of the light reflected to the bipack (blue and red records) through a Wratten No. 32 magenta filter,
  1/3 straight through a Wratten No. 58 tricolor green to the green record ("Explaining Technicolor 3-Color Process",
  American Cinematographer, Jan. 1935; Cornwell-Clyne, Colour Cinematography, 1951, pp. 129-131). Blue record on
  orthochromatic film (cut-off at 590 nm assumed - general ortho data); red record on panchromatic film behind a
  red-orange layer, red edge 680 nm (Huse and Chambers, JSMPE 17, 1931: Eastman Supersensitive Panchromatic).
  Filter curves: Kodak, Wratten Light Filters, 9th ed., 1928 (data/wratten_1928_32_58.csv).
- Dyes: Technicolor's own 1938-39 standard production dyes (data/dyes_1938_standard.csv; George Eastman Museum,
  Andreas papers, AT-165 F49), each normalized to its peak; amounts set by the gray balance.
- Projection: a 5400 K blackbody (carbon arc), the viewer adapted to the projected white of the clear film.

The model is the development model (private research model 0.5) reduced to what the profiles use; build.py's
regression check compares its tables with the development build.
"""
import os
import numpy as np
import colour
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
WL = np.arange(380, 735, 5.0)
_SHAPE = colour.SpectralShape(380, 730, 5)
CMF = colour.MSDS_CMFS["CIE 1931 2 Degree Standard Observer"].copy().align(_SHAPE).values

# camera and projection settings (development model BASE plus the documented camera values)
P = dict(r_lo=595.0, r_hi=680.0, b_hi=590.0, edge_w=8.0, mirror_share=2 / 3, mirror_tilt=0.3,
         tilt_b=0.0, tilt_g=0.0, tilt_r=0.0, proj_K=5400.0)
DMIN, DMAX = 0.05, 3.0


def rise(x, w):
    return 1.0 / (1.0 + np.exp(-x / w))


def _csv(name):
    rows = [l for l in open(os.path.join(HERE, "data", name)) if not l.startswith("#")][1:]
    return np.array([[float(x) for x in l.split(",")] for l in rows])


def _wratten():
    d = _csv("wratten_1928_32_58.csv"); w = d[:, 0]
    return {"w32": np.interp(WL, w, d[:, 1], right=d[-1, 1]) / 100.0,
            "w58": np.interp(WL, w, d[:, 2], right=d[-1, 2]) / 100.0}


WRATTEN = _wratten()


def camera_sens(p=P):
    """(3, 71): red, green, blue record sensitivities, 380-730 nm."""
    l, w = WL, p["edge_w"]
    lens = rise(l - 400, 6)                                                     # glass UV cut
    R = np.clip(p["mirror_share"] * (1 + p["mirror_tilt"] * (l - 550) / 200), 0, 1)   # reflected share
    T = 1 - R
    def slope(lo, hi, tilt):
        return np.clip(1 + tilt * (l - 0.5 * (lo + hi)) / (hi - lo), 0, None)
    w32 = WRATTEN["w32"]
    sb = lens * R * w32 * rise(p["b_hi"] - l, w) * slope(400, 490, p["tilt_b"])                         # bipack front
    sr = lens * R * w32 * rise(l - p["r_lo"], w) * rise(p["r_hi"] - l, w) * slope(600, 700, p["tilt_r"])  # bipack rear
    sg = lens * T * WRATTEN["w58"] * rise(p["r_hi"] - l, w) * slope(490, 600, p["tilt_g"])                # green record
    return np.stack([sr, sg, sb])


def dye_spectra():
    """(3, 71): cyan, magenta, yellow, each normalized to its peak (flat beyond the measured 400-700 nm)."""
    d = _csv("dyes_1938_standard.csv"); wl = d[:, 0]
    out = np.array([np.interp(WL, wl, d[:, i]) for i in (3, 2, 1)])           # file columns: yellow, magenta, cyan
    out = np.clip(out, 0, None)
    return out / out.max(axis=1, keepdims=True)


def proj_ill(p=P):
    return colour.sd_blackbody(p["proj_K"], _SHAPE).values


def xyz_of_trans(trans, ill):
    xyz = (ill * trans) @ CMF; white = ill @ CMF
    return xyz / white[1], white / white[1]


_CAT02 = np.array([[0.7328, 0.4296, -0.1624], [-0.7036, 1.6975, 0.0061], [0.0030, 0.0136, 0.9834]])
_D65 = colour.xy_to_XYZ(colour.CCS_ILLUMINANTS["CIE 1931 2 Degree Standard Observer"]["D65"])
OK1 = np.array([[0.8189330101, 0.3618667424, -0.1288597137], [0.0329845436, 0.9293118715, 0.0361456387],
                [0.0482003018, 0.2643662691, 0.6338517070]])
OK2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099],
                [0.0259040371, 0.7827717662, -0.8086757660]])


def to_oklab(xyz, white):
    """von Kries (CAT02) from the adapted white to D65, then Oklab."""
    M = np.linalg.inv(_CAT02) @ np.diag((_CAT02 @ _D65) / (_CAT02 @ white)) @ _CAT02
    return np.cbrt((np.asarray(xyz) @ M.T) @ OK1.T) @ OK2.T


class Print:
    """Dyes + projector: gray-balanced dye amounts for each neutral visual density (0 to 3.3)."""
    def __init__(self, p=P):
        self.D = dye_spectra(); self.ill = proj_ill(p); self.bad = 0
        self.levels, self.amounts = self._solve()

    def trans(self, amt):
        return 10 ** (-(amt @ self.D + DMIN))

    def _solve(self):
        levels = np.linspace(0.0, DMAX + 0.3, 67)
        out, x0 = [], np.zeros(3)
        _, white = xyz_of_trans(np.ones_like(WL), self.ill)
        for v in levels:
            def f(a):
                xyz, _ = xyz_of_trans(self.trans(a), self.ill)
                return to_oklab(xyz, white) - to_oklab(white * 10 ** (-(v + DMIN)), white)
            r = least_squares(f, np.clip(x0 + v * 0.5, 1e-4, 39.9), bounds=(0, 40))
            if np.abs(r.fun).max() > (1.5e-3 if v <= 2.0 else 6e-3):
                self.bad += 1                                # this level cannot be made exactly neutral
            x0 = r.x - v * 0.5
            out.append(r.x)
        return levels, np.array(out)
