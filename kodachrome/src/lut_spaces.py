"""lut_spaces.py 1.2 (2026-12-24, Kodachrome 2.7): a profile table may be ProPhoto (the K64 / K25 dye-bleach prints; ProPhoto primaries, sRGB
curve). Its ProPhoto LUT reads the table directly; its Display P3 LUT moves colors past P3 to the edge at the same Oklab lightness and hue,
so vivid reds keep their detail there too. sRGB and Display P3 tables: nothing changed (check.py compares their LUTs). 1.1 (2026-11-24; 1.1: sRGB <-> Display P3 matrix derived exactly from the primaries and the shared D65 white - the rounded
published matrices put white at P3 1.00013, outside the gamut, so the 1956-2010 ProPhoto cube's white node got the Oklab extend and a .017
tint; gamut tests use a 1e-6 tolerance; 1.0 kept as lut_spaces_1_0.py). 1.0 (2026-11-24) - Display P3 and ProPhoto versions of the Kodachrome LUTs (Release 1.31).
Mark: "yes [add Display P3 LUTs]. At that point is there any point in retaining the srgb cubes? Photo editors pretty much all live in color
spaces larger than Adobe". A .cube file has no color-space tag: the app feeds it the document's (or timeline's) RGB numbers, so the LUT must
be built for the space it is used in. Measured (lut_space_test.py / lut_space_test2.py, 37 test photos): the sRGB LUT used in a ProPhoto
document is off by Oklab dE x100 median 1.5-2.7, p99 5.4-7 (visible); in a Display P3 document median .15-.17, p99 1.6-2.1.
 - Display P3 (P3 primaries, D65, sRGB curve), 33 points. Node = what the release table does for that P3 color: sRGB tables with the DNG
   per-channel "extend" outside sRGB (median .06, p99 .38-.43 vs the sRGB LUT on sRGB images); a table that already is Display P3 (the
   1956-2010 profile, Release 1.30) is used as it is - so that LUT carries the profile's wide colors.
 - ProPhoto (ROMM: ProPhoto primaries, D50, gamma 1.8 with linear toe), 65 points (33 points: p99 1.0-1.2, max 3-4). Nodes outside the table's
   own gamut (sRGB, or P3 for a P3 table) are filled by "Oklab extend": pulled to the gamut edge at the same Oklab lightness and hue, the table
   applied there, the result's chroma scaled back out by the same factor. (The per-channel extend left near-black deep blues off by up to 11-14
   at 33 and 65 points; Oklab extend: median .045-.049, p99 .43-.54, max 1.8-2.2.)
Self-contained (numpy only) so build.py can use it. Nodes are computed with tetrahedral interpolation of the release table (as Lightroom
applies the profile); the cubes are measured applied both tetrahedrally and trilinearly (applications differ)."""
import numpy as np
__version__ = "1.2"
S_XYZ = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
P3_XYZ = np.array([[0.4865709, 0.2656677, 0.1982173], [0.2289746, 0.6917385, 0.0792869], [0.0, 0.0451134, 1.0439444]])
def _rgb_xyz(xy, w):   # RGB -> XYZ matrix from primaries xy and white xy
    P_ = np.array([[x / y, 1, (1 - x - y) / y] for x, y in xy]).T; W = np.array([w[0] / w[1], 1, (1 - w[0] - w[1]) / w[1]]); return P_ * np.linalg.solve(P_, W)
D65 = (0.3127, 0.3290)
P3_TO_S = np.linalg.solve(_rgb_xyz([(0.64, 0.33), (0.30, 0.60), (0.15, 0.06)], D65), _rgb_xyz([(0.680, 0.320), (0.265, 0.690), (0.150, 0.060)], D65))   # 1.1: exact
S_TO_P3 = np.linalg.inv(P3_TO_S)
PP2XYZ = np.array([[0.7976749, 0.1351917, 0.0313534], [0.2880402, 0.7118741, 0.0000857], [0.0, 0.0, 0.8252100]])
XYZ2S_D50 = np.array([[3.1338561, -1.6168667, -0.4906146], [-0.9787684, 1.9161415, 0.0334540], [0.0719453, -0.2289914, 1.4052427]])   # Bradford D50 -> sRGB
PP_TO_S = XYZ2S_D50 @ PP2XYZ; S_TO_PP = np.linalg.inv(PP_TO_S)
M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566], [0.0883024619, 0.2817188376, 0.6299787005]])
M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]])
M1i, M2i = np.linalg.inv(M1), np.linalg.inv(M2)
def s_dec(v): a = np.abs(v); return np.sign(v) * np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def s_enc(v): a = np.abs(v); return np.sign(v) * np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)
def pp_dec(v): a = np.abs(v); return np.sign(v) * np.where(a < 16 / 512, a / 16, a ** 1.8)
def pp_enc(v): a = np.abs(v); return np.sign(v) * np.where(a < 1 / 512, a * 16, a ** (1 / 1.8))
def lin_ok(l): return np.cbrt(l @ M1.T) @ M2.T          # Oklab from linear sRGB (any values)
def ok_lin(o): return ((o @ M2i.T) ** 3) @ M1i.T
def tetrahedral(x, lat):
    """x: (..., 3) rgb in [0,1]; lat: [b, g, r, 3] lattice (as hald_cube). Tetrahedral interpolation, as the DNG SDK (and so Lightroom)
    applies RGB tables - used to compute the nodes, so each LUT reproduces what the profile does."""
    n = lat.shape[0]; p = np.clip(np.asarray(x, np.float64), 0, 1) * (n - 1); i0 = np.minimum(np.floor(p).astype(int), n - 2); f = p - i0
    r0, g0, b0 = i0[..., 0], i0[..., 1], i0[..., 2]; fr, fg, fb = f[..., 0], f[..., 1], f[..., 2]
    at = lambda dr, dg, db: lat[b0 + db, g0 + dg, r0 + dr]
    c000, c111 = at(0, 0, 0), at(1, 1, 1); out = np.empty(p.shape)
    conds = [(fr >= fg) & (fg >= fb), (fr >= fb) & (fb > fg), (fb > fr) & (fr >= fg), (fg > fr) & (fr >= fb), (fg >= fb) & (fb > fr), (fb > fg) & (fg > fr)]
    paths = [((1, 0, 0), (1, 1, 0), (fr, fg, fb)), ((1, 0, 0), (1, 0, 1), (fr, fb, fg)), ((0, 0, 1), (1, 0, 1), (fb, fr, fg)),
             ((0, 1, 0), (1, 1, 0), (fg, fr, fb)), ((0, 1, 0), (0, 1, 1), (fg, fb, fr)), ((0, 0, 1), (0, 1, 1), (fb, fg, fr))]
    for cond, (a, b, (w1, w2, w3)) in zip(conds, paths):
        ca, cb = at(*a), at(*b); val = c000 + w1[..., None] * (ca - c000) + w2[..., None] * (cb - ca) + w3[..., None] * (c111 - cb); out[cond] = val[cond]
    return out
def trilinear(x, lat):
    """Trilinear interpolation (what many applications use for .cube files) - for measuring only."""
    n = lat.shape[0]; p = np.clip(x, 0, 1) * (n - 1); i0 = np.clip(np.floor(p).astype(int), 0, n - 2); f = p - i0
    r0, g0, b0 = i0[..., 0], i0[..., 1], i0[..., 2]; fr, fg, fb = f[..., :1], f[..., 1:2], f[..., 2:3]; out = 0
    for db in (0, 1):
        for dg in (0, 1):
            for dr in (0, 1):
                w = (fr if dr else 1 - fr) * (fg if dg else 1 - fg) * (fb if db else 1 - fb); out = out + w * lat[b0 + db, g0 + dg, r0 + dr]
    return out
def grid(n):
    g = np.linspace(0, 1, n); B_, G_, R_ = np.meshgrid(g, g, g, indexing="ij"); return np.stack([R_, G_, B_], -1).reshape(-1, 3)
TABLE_SPACE = {"sRGB": (lambda l: l, lambda l: l), "Display P3": (lambda l: l @ S_TO_P3.T, lambda l: l @ P3_TO_S.T),
               "ProPhoto": (lambda l: l @ S_TO_PP.T, lambda l: l @ PP_TO_S.T)}   # linear sRGB <-> table space
def _apply_table(lin_s, table, tspace, extend):
    """Linear sRGB in -> the table's result, linear sRGB out. extend: 'channel' (DNG per-channel) or 'oklab'."""
    to_t, from_t = TABLE_SPACE[tspace]; lt = to_t(lin_s)
    if extend == "channel":
        e = s_enc(lt); c = np.clip(e, 0, 1); return from_t(s_dec(tetrahedral(c, table) + (e - c)))
    res = from_t(s_dec(tetrahedral(np.clip(s_enc(lt), 0, 1), table)))
    out = ~(((lt >= -1e-6) & (lt <= 1 + 1e-6)).all(-1)) & (lin_s @ S_XYZ[1] > 1e-6)
    if out.any():
        o = lin_ok(lin_s[out]); lo, hi = np.zeros(len(o)), np.ones(len(o))
        for _ in range(28):
            mid = (lo + hi) / 2; t_ = to_t(ok_lin(np.c_[o[:, 0], o[:, 1:] * mid[:, None]])); ins = ((t_ >= -1e-6) & (t_ <= 1 + 1e-6)).all(-1)
            lo, hi = np.where(ins, mid, lo), np.where(ins, hi, mid)
        f = np.maximum(lo, 1e-3); inside = to_t(ok_lin(np.c_[o[:, 0], o[:, 1:] * f[:, None]]))
        t = lin_ok(from_t(s_dec(tetrahedral(np.clip(s_enc(inside), 0, 1), table)))); res[out] = ok_lin(np.c_[t[:, 0], t[:, 1:] / f[:, None]])
    return res
def _to_p3_edge(lin_s):
    """1.2: linear sRGB; colors past Display P3 -> its edge at the same Oklab lightness and hue."""
    inside = lambda q: ((lambda t: ((t >= -1e-7) & (t <= 1 + 1e-7)).all(-1))(ok_lin(q) @ S_TO_P3.T)); o = lin_ok(lin_s); o[:, 0] = np.clip(o[:, 0], 0, 1); out = ~inside(o)
    if not out.any(): return lin_s
    q = o[out]; lo, hi = np.zeros(len(q)), np.ones(len(q))
    for _ in range(40):
        mid = (lo + hi) / 2; k = inside(np.c_[q[:, 0], q[:, 1:] * mid[:, None]]); lo, hi = np.where(k, mid, lo), np.where(k, hi, mid)
    r = np.array(lin_s, float); r[out] = ok_lin(np.c_[q[:, 0], q[:, 1:] * lo[:, None]]); return r
def display_p3_lut(table, tspace="sRGB", n=33):
    if tspace == "Display P3" and table.shape[0] == n: return np.clip(table, 0, 1).astype(np.float64)    # already a Display P3 table
    x = grid(n); res = _apply_table(s_dec(x) @ P3_TO_S.T, table, tspace, "channel")
    if tspace == "ProPhoto": res = _to_p3_edge(res)                                                          # 1.2
    return np.clip(s_enc(res @ S_TO_P3.T), 0, 1).reshape(n, n, n, 3)
def prophoto_lut(table, tspace="sRGB", n=65):
    x = grid(n); res = _apply_table(pp_dec(x) @ PP_TO_S.T, table, tspace, "oklab")
    return np.clip(pp_enc(res @ S_TO_PP.T), 0, 1).reshape(n, n, n, 3)
SPACE_NOTE = {"Display P3": "Color space: Display P3 (P3 primaries, D65 white, sRGB curve) in and out - use in Display P3 documents.",
              "ProPhoto": "Color space: ProPhoto RGB (ROMM, D50 white, gamma 1.8) in and out - use in ProPhoto documents.",
              "sRGB": "Color space: sRGB / Rec.709 primaries (sRGB curve) in and out - use in sRGB documents and Rec.709 video."}
