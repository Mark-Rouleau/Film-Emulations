"""TC for Lightroom - build the profiles and LUTs.

Modeled on the three-strip dye-transfer (imbibition) process of Technicolor No. IV (1932-1955).

    python build.py [out]     -> out/Profiles/*.xmp, out/LUTs (cube)/..., out/Presets/*.xmp (2.1), out/Recipes/*.xmp (2.2), license files, CHANGELOG, guide

Chain for each profile (Lightroom's table input = Adobe Standard rendering, ProPhoto, sRGB curve):
  1. display -> scene: Gold 200's measured Adobe Standard curve, inverted (gold200/model.py, same repository).
  2. scene -> three camera records: Gold 200's local camera -> film fit onto process.py's record sensitivities.
  3. records -> print density: a logistic print curve, overall gamma 1.85, with a dye-transfer toe that prints the
     midtones denser (TOE_MID_EV) and fades out toward the highlights (TOE_ANCHOR); both values fitted (2.0) to
     Technicolor's 1953 report, Table IV - the print's gray scale measured relative to its own white
     (data/technicolor_1953_gray_scale.csv): mean value error N9-N4 0.11 Munsell steps.
  4. density -> gray-balanced amounts of the 1938-39 standard dyes -> 5400 K projection -> ProPhoto (CAT02).
  5. Lightroom's black and white -> 0 and 1 per channel; per-channel gray balance onto the green channel.
  6. Four empirical corrections in Oklab, fitted to Technicolor's own 1953 Munsell-chart test of a three-strip
     print (Andreas papers, George Eastman Museum, AT-109 F27, Table VII): blues rotated toward violet, greens
     toward yellow, chroma scaled by hue - a boost is never carried past what the dyes can make - and (1.1)
     lightness scaled by hue for saturated colors, the lift growing with saturation (neutrals untouched).
  7. "TC-Theater" only (2.0): the print as an audience saw it - each color's CIECAM02 appearance (lightness J,
     chroma C, hue h; viewer adapted) on a 55 cd/m2 (16 fL) screen in a dark room (SMPTE 196M), turned into the color
     with the same appearance on a monitor in a dim room (100 cd/m2 assumed). Black and white unchanged, grays neutral.

History: 1.0  2026-12-09  first release (development builder 0.14, profile "Q", with the blue correction refitted
to the 1953 chart; research notes revisions 1-92).
         1.1  2026-12-11  lightness by hue (LIGHT_ADJ, lightness_scale), fitted to the Munsell values of the 1953 chart
                          (research notes revisions 102-108; 1.0 kept as old/build_1_0.py).
         2.0  2026-12-12  profiles "TC-Print" (the former TC-Dense, same UUID, tone refitted to Table IV: TOE_MID_EV
                          -0.5 -> -0.6, TOE_ANCHOR 0.80 -> 0.95) and "TC-Theater" (new; theater viewing step);
                          TC-Standard retired; UUID_KEY; theater_view (own CIECAM02, research notes revisions 111-117;
                          1.1 kept as old/build_1_1.py).
         2.1  2026-12-13  presets: TC Fill Flash (presets.py 1.0), the other films' fill flash; profiles and LUTs:
                          version stamp only (2.0 kept as old/build_2_0.py).
         2.2  2026-12-15  presets: TC Film Sharpness and TC Grain (presets.py 1.1); profiles and LUTs: version stamp only
                          (2.1 kept as old/build_2_1.py).
         2.2  2026-12-15  (before release; the first 2.2 build kept as old/build_2_2a.py) TC Grain renamed TC Grain 35mm
                          (presets.py 1.2, naming rule); new folder Recipes/ with TC Print 35mm and TC Theater 35mm
                          (recipes.py 1.0: profile + TC Film Sharpness + TC Grain 35mm, built from the files just written).
         2.3  2026-12-19  TC Film Sharpness refitted on Kodachrome 25's corrected E-55 MTF (Kodachrome 2.6), the yardstick
                          of tools/fit_film_sharpness.py 0.4: Sharpness -54 (was -55), per size -52 / -53 / -57 for about
                          12 / 16 / 42 MP (were -53 up to 16 MP, -59), Texture -30 kept (presets.py 1.3, recipes.py 1.1);
                          profiles and LUTs: version stamp only (2.2 kept as old/build_2_2.py).
"""
import sys, os, hashlib, uuid, shutil
import numpy as np
from scipy.optimize import brentq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(1, os.path.join(HERE, "..", "gold200"))
import process as T          # tc/process.py
import model as MD           # gold200/model.py: Adobe Standard curve, local camera fit, helpers
import adobe_table as AT     # gold200/adobe_table.py: Lightroom RGBTable encoder

VERSION = "2.3"
INSPIRED = "Modeled on the three-strip Technicolor dye-transfer process (No. IV, 1932-1955)"
TM_NOTICE = ("Technicolor is a trademark of its owner. This independent project is not affiliated with, sponsored or "
             "endorsed by the owner of the Technicolor brand.")
COPYRIGHT = "(c) 2026 Mark Rouleau. Profiles licensed CC BY-NC 4.0"
GROUP = "TC"
MID = MD.MID_DISPLAY
DIV, PRIMARIES_PROPHOTO, GAMMA_SRGB, GAMUT_CLIP = 33, 2, 1, 0

# ---------------------------------------------------------------- empirical corrections (fitted to the 1953 chart)
BLUE_ROT = dict(theta=20.0, center=245.0, half=45.0, c_ramp=0.06)     # revision 96: the chart fits 20 as well as 30 (2.49 vs 2.50
                                                                      # with the shipped green and chroma); 20 puts the blue band on the
                                                                      # archive prints' 264 deg and skies at Lightroom's own hue
GREEN_ROT = dict(theta=-20.0, center=150.0, half=45.0, c_ramp=0.06)   # revision 95: Mark's choice (chart fit -30, revision 80;
                                                                      # -20 is within the chart's precision; foliage less olive)
CHROMA_ADJ = dict(centers=[0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330],   # revision 91 (fit_chroma_adj 0.2)
                  amps=[-0.0914, -0.0354, 0.1736, 0.353, 0.1665, -0.1771, -0.1126, -0.0633, 0.0582, 0.1711, 0.1659, 0.1968],
                  c_ramp=0.06)
LIGHT_ADJ = dict(centers=[0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330],   # 1.1, revision 105 (fit_lightness_sat 0.1):
                 amps=[0.0079, 0.0268, 0.0305, 0.0393, 0.0553, 0.0619, 0.0757,          # Munsell values of the 1953 chart; mean value
                       0.1003, 0.1061, 0.0847, 0.0464, 0.0180],                         # error 0.57 -> 0.47 (0.49 with each chip held out)
                 c_ramp=0.25)                                                           # the lift grows with saturation up to C/L 0.25
GAMMA = 1.85

TOE_MID_EV, TOE_ANCHOR = -0.6, 0.95        # 2.0: fitted to Table IV of the 1953 report (research notes revision 113)
PROFILES = {   # stem: (name, theater viewing, description)
    "TC_Print": ("TC-Print", False,
           "A three-strip dye-transfer print: three camera records (green filter and bipack behind the prism) printed "
           "with Technicolor's own 1938-39 standard dyes. Tone fitted to Technicolor's own 1953 measurement of a print's gray "
           "scale: dense midtones with a dye-transfer toe. Blues, greens, saturation and lightness by hue matched to "
           "Technicolor's 1953 test of a three-strip print. Grays neutral. Wide color (ProPhoto table)."),
    "TC_Theater": ("TC-Theater", True,
           "The same print as an audience saw it: TC-Print's colors as they appear on a 16 fL theater screen in a dark room, "
           "turned into the colors that look the same on a monitor in a dim room (CIECAM02). Lighter shadows and midtones than "
           "TC-Print, the same hues and saturation, black and white unchanged. Grays neutral. Wide color (ProPhoto table)."),
}
UUID_KEY = {"TC_Print": "TC_Dense", "TC_Theater": "TC_Theater"}   # TC-Print keeps TC-Dense's UUID (2.0)
THEATER = dict(screen_cd=55.0, monitor_cd=100.0, yb=20.0, la_share=0.2)   # SMPTE 196M screen; monitor value assumed

# ---------------------------------------------------------------- Oklab helpers (ProPhoto D50 <-> Oklab D65, Bradford)
_BR50_65 = np.array([[0.9555766, -0.0230393, 0.0631636], [-0.0282895, 1.0099416, 0.0210077], [0.0122982, -0.0204830, 1.3299098]])
_PP2XYZ65 = _BR50_65 @ MD.PROPHOTO_TO_XYZ
D50 = MD.PROPHOTO_TO_XYZ @ np.ones(3)


def pp_to_oklab(pp):
    return np.cbrt(np.asarray(pp) @ _PP2XYZ65.T @ T.OK1.T) @ T.OK2.T


def oklab_to_pp(lab):
    return ((np.asarray(lab) @ np.linalg.inv(T.OK2).T) ** 3) @ np.linalg.inv(T.OK1).T @ np.linalg.inv(_PP2XYZ65).T


def rotate_hue(lab, r):
    """Oklab hue += theta x raised-cosine(hue; center, half) x smoothstep(C/L; 0, c_ramp); C and L kept."""
    lab = np.array(lab, float); L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    C = np.hypot(a, b); h = np.degrees(np.arctan2(b, a))
    d = (h - r["center"] + 180) % 360 - 180
    w = np.where(np.abs(d) < r["half"], 0.5 * (1 + np.cos(np.pi * d / r["half"])), 0.0)
    t = np.clip(C / np.maximum(np.abs(L), 1e-6) / r["c_ramp"], 0, 1); w = w * t * t * (3 - 2 * t)
    hr = np.radians(h + r["theta"] * w)
    lab[..., 1] = C * np.cos(hr); lab[..., 2] = C * np.sin(hr)
    return lab


def chroma_scale(lab, p, cmax):
    """Oklab chroma x (1 + sum_k a_k w_k(hue)), cos^2 kernels 30 deg apart (summing to 1), gated by
    smoothstep(C/L; 0, c_ramp); hue and L kept. A boost may not carry chroma past max(the dyes' ceiling for that
    hue, the chroma before the boost) - soft knee from 90 %."""
    lab = np.asarray(lab, float); shp = lab.shape; l = lab.reshape(-1, 3)
    L = l[:, 0]; C = np.hypot(l[:, 1], l[:, 2]); h = np.degrees(np.arctan2(l[:, 2], l[:, 1])) % 360
    d = (h[:, None] - np.asarray(p["centers"], float)[None, :] + 180) % 360 - 180
    w = np.where(np.abs(d) < 30, np.cos(np.radians(d) * 3) ** 2, 0.0)
    x = np.clip(C / np.maximum(L, 1e-6) / p["c_ramp"], 0, 1); g = x * x * (3 - 2 * x)
    sc = 1 + g * (w @ np.asarray(p["amps"], float))
    Cn = C * sc; lim = np.maximum(np.asarray(cmax)[(h // 5).astype(int) % 72], C); k = 0.9 * lim
    Cn = np.where(Cn > k, k + (lim - k) * np.tanh((Cn - k) / np.maximum(lim - k, 1e-9)), Cn)
    sc = np.where(C > 1e-9, Cn / np.maximum(C, 1e-9), sc)
    out = l.copy(); out[:, 1] *= sc; out[:, 2] *= sc
    return out.reshape(shp)


def lightness_scale(lab, p):
    """Oklab L x (1 + g sum_k a_k w_k(hue)), the same cos^2 kernels as chroma_scale, g = smoothstep(C/L; 0, c_ramp):
    neutrals are untouched and the lift grows with saturation; hue and chroma kept (1.1)."""
    lab = np.asarray(lab, float); shp = lab.shape; l = lab.reshape(-1, 3).copy()
    C = np.hypot(l[:, 1], l[:, 2]); h = np.degrees(np.arctan2(l[:, 2], l[:, 1])) % 360
    d = (h[:, None] - np.asarray(p["centers"], float)[None, :] + 180) % 360 - 180
    w = np.where(np.abs(d) < 30, np.cos(np.radians(d) * 3) ** 2, 0.0)
    x = np.clip(C / np.maximum(l[:, 0], 1e-6) / p["c_ramp"], 0, 1); g = x * x * (3 - 2 * x)
    l[:, 0] *= 1 + g * (w @ np.asarray(p["amps"], float))
    return l.reshape(shp)


# ---------------------------------------------------------------- CIECAM02 (CIE 159:2004), full adaptation (2.0, TC-Theater)
_M02 = np.array([[0.7328, 0.4296, -0.1624], [-0.7036, 1.6975, 0.0061], [0.0030, 0.0136, 0.9834]])
_MHPE = np.array([[0.38971, 0.68898, -0.07868], [-0.22981, 1.18340, 0.04641], [0.0, 0.0, 1.0]])
SURROUND = {"dark": (0.8, 0.525, 0.8), "dim": (0.9, 0.59, 0.9)}   # F, c, N_c

def _cam_setup(white, la, yb, surround):
    F, c, Nc = SURROUND[surround]
    k = 1 / (5 * la + 1); FL = 0.2 * k ** 4 * 5 * la + 0.1 * (1 - k ** 4) ** 2 * np.cbrt(5 * la)
    n = yb / white[1]; Nbb = 0.725 * n ** -0.2; z = 1.48 + np.sqrt(n)
    Dw = white[1] / (_M02 @ white)                       # D = 1: the viewer is adapted (as the print model assumes)
    post = lambda xyz: _post(np.einsum("ij,...j->...i", _MHPE @ np.linalg.inv(_M02), Dw * np.einsum("ij,...j->...i", _M02, xyz)), FL)
    Aw = (np.array([2, 1, 0.05]) @ post(white) - 0.305) * Nbb
    return dict(c=c, Nc=Nc, FL=FL, n=n, Nbb=Nbb, z=z, Dw=Dw, Aw=Aw, post=post)

def _post(r, FL):
    x = (FL * np.abs(r) / 100) ** 0.42
    return np.sign(r) * 400 * x / (27.13 + x) + 0.1

def cam02_forward(xyz, white, la, yb, surround):
    p = _cam_setup(white, la, yb, surround); ra = p["post"](xyz)
    a = ra[..., 0] - 12 * ra[..., 1] / 11 + ra[..., 2] / 11; b = (ra[..., 0] + ra[..., 1] - 2 * ra[..., 2]) / 9
    h = np.arctan2(b, a); A = (2 * ra[..., 0] + ra[..., 1] + ra[..., 2] / 20 - 0.305) * p["Nbb"]
    J = 100 * np.clip(A / p["Aw"], 0, None) ** (p["c"] * p["z"])
    et = 0.25 * (np.cos(h + 2) + 3.8)
    t = 50000 / 13 * p["Nc"] * p["Nbb"] * et * np.hypot(a, b) / np.maximum(ra[..., 0] + ra[..., 1] + 21 / 20 * ra[..., 2], 1e-12)
    C = t ** 0.9 * np.sqrt(J / 100) * (1.64 - 0.29 ** p["n"]) ** 0.73
    return J, C, h

def cam02_inverse(J, C, h, white, la, yb, surround):
    p = _cam_setup(white, la, yb, surround)
    t = (C / np.maximum(np.sqrt(J / 100) * (1.64 - 0.29 ** p["n"]) ** 0.73, 1e-12)) ** (1 / 0.9)
    A = p["Aw"] * (J / 100) ** (1 / (p["c"] * p["z"]))
    et = 0.25 * (np.cos(h + 2) + 3.8); p2 = A / p["Nbb"] + 0.305; p3 = 21 / 20
    with np.errstate(divide="ignore", invalid="ignore"):
        p1 = 50000 / 13 * p["Nc"] * p["Nbb"] * et / t
        sh, ch = np.sin(h), np.cos(h); big = np.abs(sh) >= np.abs(ch)
        b1 = p2 * (2 + p3) * (460 / 1403) / (p1 / sh + (2 + p3) * (220 / 1403) * (ch / sh) - 27 / 1403 + p3 * 6300 / 1403)
        a2 = p2 * (2 + p3) * (460 / 1403) / (p1 / ch + (2 + p3) * (220 / 1403) - (27 / 1403 - p3 * 6300 / 1403) * (sh / ch))
        a = np.where(big, b1 * ch / sh, a2); b = np.where(big, b1, a2 * sh / ch)
    zero = ~np.isfinite(p1) | (t == 0); a = np.where(zero, 0, a); b = np.where(zero, 0, b)
    ra = np.stack([(460 * p2 + 451 * a + 288 * b) / 1403, (460 * p2 - 891 * a - 261 * b) / 1403, (460 * p2 - 220 * a - 6300 * b) / 1403], -1)
    x = np.abs(ra - 0.1); rp = np.sign(ra - 0.1) * 100 / p["FL"] * (27.13 * x / (400 - x)) ** (1 / 0.42)
    rgbc = np.einsum("ij,...j->...i", _M02 @ np.linalg.inv(_MHPE), rp)
    return np.einsum("ij,...j->...i", np.linalg.inv(_M02), rgbc / p["Dw"])

_W50 = MD.PROPHOTO_TO_XYZ @ np.ones(3) * 100

def theater_view(lin, th=THEATER):
    """ProPhoto linear (white 1) seen on a theater screen -> ProPhoto linear with the same J, C, h on a monitor.
    Exact round trip for every color TC-Print prints (check.py); deep ProPhoto blues outside the print's range (CIECAM02
    achromatic response below zero) are not in its input."""
    xyz = np.einsum("ij,...j->...i", MD.PROPHOTO_TO_XYZ, np.clip(lin, 0, None)) * 100
    J, C, h = cam02_forward(xyz, _W50, th["screen_cd"] * th["la_share"], th["yb"], "dark")
    out = cam02_inverse(J, C, h, _W50, th["monitor_cd"] * th["la_share"], th["yb"], "dim")
    return np.einsum("ij,...j->...i", MD.XYZ_TO_PROPHOTO, np.where(np.isfinite(out), out, 0.0)) / 100


def von_kries(xyz, src_white, dst_white):
    M = np.linalg.inv(T._CAT02) @ np.diag((T._CAT02 @ dst_white) / (T._CAT02 @ src_white)) @ T._CAT02
    return xyz @ M.T


class TCPrint:
    """One profile: display (sRGB-encoded ProPhoto) -> display."""
    def __init__(self, toe_mid_ev=None, toe_anchor=0.8, gamma=GAMMA, blue_rot=BLUE_ROT, green_rot=GREEN_ROT,
                 chroma_adj=CHROMA_ADJ, light_adj=LIGHT_ADJ, theater=False):
        self.gamma, self.blue_rot, self.green_rot, self.chroma_adj = gamma, blue_rot, green_rot, chroma_adj
        self.light_adj, self.theater = light_adj, theater
        self.sens = T.camera_sens()
        assert self.sens.shape[1] == len(MD.WL)
        pr = T.Print()
        self.D, self.ill, self.levels, self.amounts, self.bad = pr.D, pr.ill, pr.levels, pr.amounts, pr.bad
        wxyz = self.ill @ T.CMF; self.proj_white = wxyz / wxyz[1]
        self._cmax = None; self.gb = None; self.ev = 0.0; self.fade = None
        self.d18 = brentq(lambda d: self._raw(np.full((1, 3), MID), d)[0, 1] - MD.srgb_decode(MID), 0.3, 2.5)
        if toe_mid_ev is not None:     # denser midtones, shift faded out (smoothstep in log exposure) by toe_anchor
            pts = MD.display_to_scene(MD.srgb_decode(np.array([[MID] * 3, [toe_anchor] * 3])), black_is_zero=False)
            xm, xa = np.log10(np.clip(self.exposure(pts)[:, 1], 1e-6, None))
            self.ev = float(toe_mid_ev); self._gray_balance()
            target = float(self(np.full((1, 3), MID))[0, 1]); self.ev = 0.0
            def mid_at(sh):
                self.fade = (float(xm), float(xa), float(sh)); self._gray_balance()
                return float(self(np.full((1, 3), MID))[0, 1]) - target
            sh = brentq(mid_at, 2 * toe_mid_ev * np.log10(2), -1e-4)
            self.fade = (float(xm), float(xa), float(sh))
            assert abs(sh) * 1.5 / (xa - xm) < 1, "fade too steep: curve would not be monotone"
        self._gray_balance()
        self.mid_target = float(MD.srgb_encode(np.clip(self._raw(np.full((1, 3), MID), self.d18), 0, 1))[0, 1]) if self.fade is not None else MID
        if theater:   # grays go through the theater step as grays
            self.mid_target = float(MD.srgb_encode(np.clip(theater_view(MD.srgb_decode(np.full((1, 3), self.mid_target))), 0, None))[0, 1])

    def exposure(self, scene):
        rgb = np.maximum(scene, 0); s = rgb.sum(-1, keepdims=True); c = rgb / np.maximum(s, 1e-12)
        L = MD.local_film_map(self.sens)
        c2 = MD.hull_project(c[..., :2].reshape(-1, 2), L["hull"])
        return s * (MD.bilinear(L["ax"], L["T"], c2) * L["corr"]).reshape(c.shape)

    def tone(self, E, d18):
        x = np.log10(np.clip(E, 1e-6, None))
        if self.fade is not None:
            xm, xa, sh = self.fade
            t = np.clip((x - xm) / (xa - xm), 0, 1); x = x + sh * (1 - t * t * (3 - 2 * t))
        k = 4 * self.gamma / (T.DMAX - T.DMIN)
        frac = (d18 - T.DMIN) / (T.DMAX - T.DMIN)
        x0 = np.log10(0.18) + np.log(frac / (1 - frac)) / k
        return (T.DMAX - T.DMIN) / (1 + np.exp(k * (x - x0)))

    def print_prophoto(self, v):
        amt = np.stack([np.interp(v[..., i], self.levels, self.amounts[:, i]) for i in range(3)], -1)
        trans = 10 ** (-(amt @ self.D + T.DMIN))
        xyz = (trans * self.ill) @ T.CMF / (self.ill @ T.CMF)[1]
        return von_kries(xyz, self.proj_white, D50 / D50[1]) @ MD.XYZ_TO_PROPHOTO.T

    def _raw(self, disp, d18):
        k = 2.0 ** self.ev
        scene = MD.display_to_scene(MD.srgb_decode(np.asarray(disp, float)), black_is_zero=False)
        lin = self.print_prophoto(self.tone(self.exposure(scene * k if self.ev else scene), d18))
        ends_scene = MD.display_to_scene(MD.srgb_decode(np.array([[0.0] * 3, [1.0] * 3])), black_is_zero=False)
        ends = self.print_prophoto(self.tone(self.exposure(ends_scene * k if self.ev else ends_scene), d18))
        return (lin - ends[0]) / (ends[1] - ends[0])

    def _gray_balance(self):
        t = np.linspace(0, 1, 2049)
        g = self._raw(np.repeat(t[:, None], 3, 1), self.d18)
        self.raw_crossover = float(np.abs(MD.srgb_encode(np.clip(g, 0, 1)) - MD.srgb_encode(np.clip(g[:, 1:2], 0, 1))).max())
        self.gb = [(np.maximum.accumulate(g[:, i]), np.maximum.accumulate(g[:, 1])) for i in range(3)]

    def dye_cmax(self):
        """Most saturated Oklab chroma the dyes can make per 5-deg hue (amounts 0-3, 41^3 grid, projector light,
        white = clear film), widened by one bin each side."""
        if self._cmax is None:
            g = np.linspace(0, 3.0, 41); A = np.stack(np.meshgrid(g, g, g, indexing="ij"), -1).reshape(-1, 3)
            xyz = (self.ill * 10 ** (-(A @ self.D + T.DMIN))) @ T.CMF
            w = (self.ill * 10 ** (-T.DMIN)) @ T.CMF
            lab = T.to_oklab(xyz / w[1], w / w[1])
            C = np.hypot(lab[:, 1], lab[:, 2]); h = (np.degrees(np.arctan2(lab[:, 2], lab[:, 1])) % 360 // 5).astype(int)
            cm = np.zeros(72); np.maximum.at(cm, h, C)
            self._cmax = np.maximum(np.maximum(cm, np.roll(cm, 1)), np.roll(cm, -1))
        return self._cmax

    def __call__(self, disp):
        lin = self._raw(disp, self.d18)
        out = np.empty_like(lin)
        for i, (src, dst) in enumerate(self.gb):
            lo, hi = src[0], src[-1]
            inside = np.interp(lin[..., i], src, dst)
            sl0 = (dst[8] - dst[0]) / max(src[8] - src[0], 1e-12); sl1 = (dst[-1] - dst[-9]) / max(src[-1] - src[-9], 1e-12)
            out[..., i] = np.where(lin[..., i] < lo, dst[0] + (lin[..., i] - lo) * sl0,
                                   np.where(lin[..., i] > hi, dst[-1] + (lin[..., i] - hi) * sl1, inside))
        lab = pp_to_oklab(out)
        if self.blue_rot is not None: lab = rotate_hue(lab, self.blue_rot)
        if self.green_rot is not None: lab = rotate_hue(lab, self.green_rot)
        if self.chroma_adj is not None: lab = chroma_scale(lab, self.chroma_adj, self.dye_cmax())
        if self.light_adj is not None: lab = lightness_scale(lab, self.light_adj)
        out = np.clip(oklab_to_pp(lab), 0, None)
        if self.theater: out = np.clip(theater_view(out), 0, None)
        return MD.srgb_encode(out)


def make_model(stem):
    return TCPrint(toe_mid_ev=TOE_MID_EV, toe_anchor=TOE_ANCHOR, theater=PROFILES[stem][1])


# ---------------------------------------------------------------- Lightroom profile and LUT files (Gold 200's format)
SRGB_TO_XYZ = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
P3_TO_XYZ = np.array([[0.4865709, 0.2656677, 0.1982173], [0.2289746, 0.6917385, 0.0792869], [0.0, 0.0451134, 1.0439444]])
BRADFORD_D65_D50 = np.array([[1.0478112, 0.0228866, -0.0501270], [0.0295424, 0.9904844, -0.0170491], [-0.0092345, 0.0150436, 0.7521316]])
TO_PROPHOTO = {"sRGB": MD.XYZ_TO_PROPHOTO @ BRADFORD_D65_D50 @ SRGB_TO_XYZ,
               "Display P3": MD.XYZ_TO_PROPHOTO @ BRADFORD_D65_D50 @ P3_TO_XYZ, "ProPhoto": np.eye(3)}
CUBE_SPACES = (("sRGB", 33, ""), ("Display P3", 33, "Display P3"), ("ProPhoto", 65, "ProPhoto"))


def romm_decode(v):
    v = np.asarray(v, float); return np.where(v < 16 / 512, v / 16, v ** 1.8)


def romm_encode(v):
    v = np.asarray(v, float); return np.where(v < 1 / 512, v * 16, np.maximum(v, 0) ** (1 / 1.8))


CURVE = {"sRGB": (MD.srgb_decode, MD.srgb_encode), "Display P3": (MD.srgb_decode, MD.srgb_encode), "ProPhoto": (romm_decode, romm_encode)}
SPACE_NOTE = {"sRGB": "Input and output: sRGB-encoded (sRGB / Rec.709 primaries). Colors past sRGB are clipped.",
              "Display P3": "Input and output: Display P3 (P3 primaries, D65, sRGB curve). Colors past P3 are clipped.",
              "ProPhoto": "Input and output: ProPhoto RGB (ROMM: D50, gamma 1.8), as ProPhoto RGB documents."}


def xml_esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def table_samples(model):
    g = np.linspace(0, 1, DIV)
    R, G, B = np.meshgrid(g, g, g, indexing="ij")
    out = model(np.stack([R, G, B], -1).reshape(-1, 3))
    v = np.round(np.clip(out, 0, 1) * 65535).astype(int)
    return [tuple(int(x) for x in row) for row in v], out


def write_xmp(path, name, desc, binary, key):
    enc = AT.encode(binary)
    fid = hashlib.md5(binary).hexdigest().upper()
    pid = uuid.uuid5(uuid.NAMESPACE_URL, "tc-profile:" + key).hex.upper()   # stable across versions
    alt = lambda t: f"""
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{xml_esc(t)}</rdf:li>
    </rdf:Alt>
   """
    xmp = f'''<x:xmpmeta xmlns:x="adobe:ns:meta/" x:xmptk="Adobe XMP Core 7.0-c000 1.000000, 0000/00/00-00:00:00        ">
 <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
  <rdf:Description rdf:about=""
    xmlns:crs="http://ns.adobe.com/camera-raw-settings/1.0/"
   crs:PresetType="Look"
   crs:Cluster=""
   crs:UUID="{pid}"
   crs:SupportsAmount="True"
   crs:SupportsColor="True"
   crs:SupportsMonochrome="False"
   crs:SupportsHighDynamicRange="True"
   crs:SupportsNormalDynamicRange="True"
   crs:SupportsSceneReferred="True"
   crs:SupportsOutputReferred="True"
   crs:CameraModelRestriction=""
   crs:Copyright="{xml_esc(COPYRIGHT)}"
   crs:ContactInfo=""
   crs:Version="14.0"
   crs:ProcessVersion="11.0"
   crs:ConvertToGrayscale="False"
   crs:RGBTable="{fid}"
   crs:Table_{fid}="{xml_esc(enc)}"
   crs:HasSettings="True">
   <crs:Name>{alt(name)}</crs:Name>
   <crs:ShortName>{alt(name)}</crs:ShortName>
   <crs:SortName>{alt(name)}</crs:SortName>
   <crs:Group>{alt(GROUP)}</crs:Group>
   <crs:Description>{alt(desc)}</crs:Description>
  </rdf:Description>
 </rdf:RDF>
</x:xmpmeta>
'''
    with open(path, "w", newline="\n", encoding="utf-8") as f:
        f.write(xmp)


def cube_values(model, space, n):
    """LUT in `space`: input image in that space (that space's curve) -> output in that space."""
    g = np.linspace(0, 1, n)
    B_, G_, R_ = np.meshgrid(g, g, g, indexing="ij")                # red fastest in the file
    x = np.stack([R_.ravel(), G_.ravel(), B_.ravel()], 1)
    M = TO_PROPHOTO[space]; dec, enc = CURVE[space]
    pp = dec(x) @ M.T
    out = MD.srgb_decode(model(MD.srgb_encode(np.clip(pp, 0, 1)))) @ np.linalg.inv(M).T
    return enc(np.clip(out, 0, 1))


def write_cube(path, title, vals, n, note):
    lines = [f'TITLE "{title}"', f"# {INSPIRED}. {COPYRIGHT}.", f"# {TM_NOTICE}", f"# {note} Model v{VERSION}.",
             f"LUT_3D_SIZE {n}", "DOMAIN_MIN 0.0 0.0 0.0", "DOMAIN_MAX 1.0 1.0 1.0"]
    lines += [f"{a:.6f} {b:.6f} {c:.6f}" for a, b, c in vals]
    with open(path, "w", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


def main():
    out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "release"))
    for sub in ("Profiles", "LUTs (cube)", "Presets", "Recipes"):   # 2.2: Recipes
        shutil.rmtree(os.path.join(out, sub), ignore_errors=True)
        os.makedirs(os.path.join(out, sub))
    for stem, (name, _theater, text) in PROFILES.items():
        model = make_model(stem)
        samples, _ = table_samples(model)
        binary = AT.build_binary(samples, DIV, PRIMARIES_PROPHOTO, GAMMA_SRGB, GAMUT_CLIP, 0.0, 2.0)
        write_xmp(os.path.join(out, "Profiles", f"{stem}.xmp"), name, f"{INSPIRED}. {text} Version {VERSION}.", binary, UUID_KEY[stem])
        for space, n, sub in CUBE_SPACES:
            d = os.path.join(out, "LUTs (cube)", sub); os.makedirs(d, exist_ok=True)
            fn = f"{stem}.cube" if not sub else f"{stem}_{space.replace(' ', '')}.cube"
            title = name if not sub else f"{name} ({space})"
            write_cube(os.path.join(d, fn), title, cube_values(model, space, n), n, SPACE_NOTE[space])
    import presets as PR                                # 2.1
    PR.write_presets(os.path.join(out, "Presets"), VERSION)
    import recipes as RC                                # 2.2: one-click recipes from the files just written
    RC.write(VERSION, out)
    for f in ("LICENSE", "LICENSE-CONTENT", "LICENSING.md", "CHANGELOG.md"):
        if os.path.exists(os.path.join(HERE, f)):
            shutil.copy(os.path.join(HERE, f), os.path.join(out, f))
    if os.path.exists(os.path.join(HERE, "make_guide.py")):
        import make_guide
        make_guide.main(os.path.join(out, make_guide.OUT_NAME))
    print("built:", out)


if __name__ == "__main__":
    main()
