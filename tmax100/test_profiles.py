#!/usr/bin/env python3
"""Regression tests + chart previews. Tests the shipped XMP files themselves (decode -> apply).

Usage: python3 test_profiles.py [chart.png]
Exit code is non-zero if any check fails, so a rebuild can't silently regress.
"""
import glob, json, os, re, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import adobe_table as AT
from build import srgb_decode, srgb_encode, FILTERS
import tone as TONE

FAIL = []
def check(cond, msg):
    print(("PASS  " if cond else "FAIL  ") + msg)
    if not cond:
        FAIL.append(msg)

def load_table(path):
    x = open(path).read()
    fid = re.search(r'crs:RGBTable="([0-9A-F]+)"', x).group(1)
    enc = re.search(r'crs:Table_%s="([^"]+)"' % fid, x).group(1)
    enc = enc.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"')
    binary = AT.decode(enc)
    import hashlib
    check(hashlib.md5(binary).hexdigest().upper() == fid, f"{os.path.basename(path)}: fingerprint matches payload")
    # 2026-12-30: the text encoding must match exactly; the compressed bytes depend on the machine's zlib, so what they unpack to is compared
    check(AT.b85_encode(AT.b85_decode(enc)) == enc and AT.decode(AT.encode(binary)) == binary, f"{os.path.basename(path)}: encoder round-trips exactly")
    p = AT.parse(binary)
    d = p["div"]
    lut = np.array(p["samples"], float).reshape(d, d, d, 3) / 65535.0
    name = re.search(r"<crs:Name>.*?<rdf:li[^>]*>([^<]*)<", x, re.S).group(1)
    return name, p, lut

def apply_lut(lut, img):
    """img: (...,3) encoded values 0..1; trilinear interpolation."""
    d = lut.shape[0]
    p = np.clip(img, 0, 1) * (d - 1)
    i0 = np.minimum(np.floor(p).astype(int), d - 2); t = p - i0
    out = 0
    for dr in (0, 1):
        for dg in (0, 1):
            for db in (0, 1):
                wgt = ((t[..., 0] if dr else 1 - t[..., 0]) * (t[..., 1] if dg else 1 - t[..., 1]) *
                       (t[..., 2] if db else 1 - t[..., 2]))
                out = out + wgt[..., None] * lut[i0[..., 0] + dr, i0[..., 1] + dg, i0[..., 2] + db]
    return out

# sRGB(D65) linear -> ProPhoto(D50) linear, Bradford-adapted
SRGB_TO_XYZ = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750],
                        [0.0193339, 0.1191920, 0.9503041]])
BRAD = np.array([[1.0478112, 0.0228866, -0.0501270], [0.0295424, 0.9904844, -0.0170491],
                 [-0.0092345, 0.0150436, 0.7521316]])
from build import XYZ_TO_PROPHOTO
SRGB_TO_PP = XYZ_TO_PROPHOTO @ BRAD @ SRGB_TO_XYZ

def main():
    files = sorted(glob.glob(os.path.join(HERE, "profiles", "*.xmp")))
    from build import FILMS, KODAK_FACTOR_STOPS, DEVS
    nexp = len(FILTERS) * len(DEVS) * len(FILMS)
    check(len(files) == nexp, f"{nexp} profiles present ({len(files)})")
    report = json.load(open(os.path.join(HERE, "build_report.json")))
    wmap = {p["file"]: np.array(p["weights"]) for p in report["profiles"]}
    tmap = {p["file"]: TONE.Tone(p["curve"], p["ei"], p.get("paper")) for p in report["profiles"]}
    names = [p["name"] for p in report["profiles"]]
    check(len(set(names)) == len(names), "profile names are unique")
    tables = {}
    for f in files:
        name, p, lut = load_table(f)
        b = os.path.basename(f); tables[b] = (name, lut)
        check(len(name) <= 30, f"{b}: name '{name}' fits Profile Browser (<=30 chars)")
        check(p["dims"] == 3 and p["primaries"] == 2 and p["gamma"] == 1, f"{b}: 3D, ProPhoto, sRGB-curve")
        # neutrals follow the film tone curve; anchors hold
        ramp = np.linspace(0, 1, 101)[:, None].repeat(3, 1)
        out = apply_lut(lut, ramp)
        want_t = tmap[b](ramp[:, 0])
        check(np.abs(out[:, 0] - want_t).max() < 0.02, f"{b}: gray ramp follows tone curve (max err {np.abs(out[:, 0] - want_t).max():.4f})")
        check(np.all(np.diff(out[:, 0]) >= -0.5 / 255), f"{b}: gray ramp monotonic (within 1/2 level)")
        mid = apply_lut(lut, np.array([[TONE.MID_DISPLAY] * 3]))[0, 0]
        check(abs(mid - TONE.MID_DISPLAY) < 0.01, f"{b}: middle gray held ({mid*255:.1f} vs {TONE.MID_DISPLAY*255:.1f})")
        wk = apply_lut(lut, np.array([[1.0] * 3, [0.0] * 3]))[:, 0]
        check(wk[0] > 0.98 and wk[1] < 0.005, f"{b}: white stays white, black stays black ({wk[0]*255:.0f}/{wk[1]*255:.0f})")
        check(np.abs(out[:, 0] - out[:, 2]).max() < 1e-9, f"{b}: output is pure gray")
        # LUT matches its fitted weights
        rng = np.random.default_rng(1); rgb = rng.random((2000, 3))
        lin = srgb_decode(rgb); want = tmap[b](srgb_encode(np.maximum(lin @ wmap[b], 0)))
        e = np.abs(apply_lut(lut, rgb)[:, 0] - want)
        # Worst case is a slightly lifted black where a filter drives a saturated color to 0
        # (interpolation across the clip). Limits are the v0.1.0 measured values + margin.
        check(np.percentile(e, 99) < 0.03 and e.max() < 0.08,
              f"{b}: LUT matches weights (p99 {np.percentile(e, 99):.4f}, max {e.max():.4f})")

    # physical behavior checks with pure-ish primaries (ProPhoto, encoded)
    def gray_of(b, rgb_lin):
        return apply_lut(tables[b][1], srgb_encode(np.array(rgb_lin, float)))[0]
    sky = [0.10, 0.18, 0.45]; foliage = [0.10, 0.22, 0.05]; brick = [0.40, 0.12, 0.06]
    # filter factors vs Kodak's published daylight values (yellow documented at +1/3 stop)
    for p in report["profiles"]:
        f = p["filter"]
        if f in KODAK_FACTOR_STOPS:
            tol = 0.4 if f == "yellow" else 0.05
            check(abs(p["filter_factor_stops"] - KODAK_FACTOR_STOPS[f]) <= tol,
                  f"{p['file']}: filter factor {p['filter_factor_stops']} stops vs Kodak {KODAK_FACTOR_STOPS[f]}")
    for film in FILMS:
        n = lambda f: f"{film}_d76-ei100_{f}.xmp"
        check(gray_of(n("red"), sky) < gray_of(n("yellow"), sky) < gray_of(n("none"), sky) < gray_of(n("blue"), sky),
              f"{film}: sky darkens blue < none < yellow < red order")
        check(gray_of(n("green"), foliage) > gray_of(n("none"), foliage) > gray_of(n("red"), foliage),
              f"{film}: green filter lightens foliage, red darkens it")
        check(gray_of(n("red"), brick) > gray_of(n("none"), brick) > gray_of(n("blue"), brick),
              f"{film}: red filter lightens brick, blue darkens it")


    # development variants: Kodak's direction of change
    def ramp_of(b, v):
        return float(apply_lut(tables[b][1], np.array([[v] * 3]))[0, 0])
    for film in FILMS:
        f = lambda d: f"{film}_{d}_none.xmp"
        check(ramp_of(f("d76-ei400"), 57 / 255) < ramp_of(f("d76-ei100"), 57 / 255) and
              ramp_of(f("d76-ei400"), 185 / 255) > ramp_of(f("d76-ei100"), 185 / 255),
              f"{film}: D-76 push to EI 400 raises contrast (darker shadows, brighter highlights)")
        from build import RETIRED_DEVS
        for r in RETIRED_DEVS:
            gone = not glob.glob(os.path.join(HERE, "profiles", f"{film}_{r[0]}_*.xmp"))
            check(gone, f"{film}: retired development {r[0]} is not shipped")
        check(ramp_of(f("d76-soft"), 57 / 255) > ramp_of(f("d76-ei100"), 57 / 255) + 4 / 255 and
              ramp_of(f("d76-soft"), 185 / 255) < ramp_of(f("d76-ei100"), 185 / 255) - 4 / 255 and
              abs(ramp_of(f("d76-soft"), 0.466) - ramp_of(f("d76-ei100"), 0.466)) < 1 / 255,
              f"{film}: Soft opens shadows, calms highlights, keeps middle gray")
    groups = sorted({p["group"] for p in report["profiles"]})
    check(groups == ["TMax 100 Normal", "TMax 100 Pushed", "TMax 100 Soft"],
          f"profile groups, in Lightroom's order: {groups}")

    # name order: within each group, alphabetical order must equal the intended order
    from build import DEVS as _D, FILTERS as _F
    for grp in sorted({p["group"] for p in report["profiles"]}):
        forder = ["none"] + sorted(f for f in _F if f != "none")      # unfiltered first, then A-Z
        intended = [p["name"] for d in _D for f in forder for p in report["profiles"]
                    if p["group"] == grp and p["dev"] == d[0] and p["filter"] == f]
        check(sorted(intended) == intended, f"group '{grp}': alphabetical order is the logical order")

    # regression: earlier releases' profiles must render identically and keep their Lightroom UUID
    def uuid_of(path):
        return re.search(r'crs:UUID="([0-9A-F]+)"', open(path).read()).group(1)
    for tag, base, mapper in [
            ("v0.3.0", os.path.join(HERE, "regress_v030", "profiles"),
             lambda fn: f"tmax100_d76-ei100_{fn.split('_')[1][:-4]}.xmp"),
            ("v0.4.0", os.path.join(HERE, "regress_v040", "profiles"), lambda fn: fn)]:
        if not os.path.isdir(base):
            continue
        from build import RETIRED_DEVS
        retired = [r[0] for r in RETIRED_DEVS]
        for old in sorted(glob.glob(os.path.join(base, "*.xmp.baseline"))):
            new = mapper(os.path.basename(old)[:-len(".baseline")])
            if any(f"_{k}_" in new for k in retired):
                continue                                  # retired on purpose (see CHANGELOG 0.10.0)
            _, _, olut = load_table(old)
            same = new in tables and np.array_equal(olut, tables[new][1]) and \
                uuid_of(old) == uuid_of(os.path.join(HERE, "profiles", new))
            check(same, f"regression: {new} identical to {tag} {os.path.basename(old)} (table + UUID)")

    # chart previews
    if len(sys.argv) > 1:
        from PIL import Image, ImageDraw
        im = Image.open(sys.argv[1]).convert("RGB")
        im = im.resize((1152, 864), Image.LANCZOS)
        a = np.asarray(im, float) / 255.0
        pp = srgb_encode(np.clip(srgb_decode(a) @ SRGB_TO_PP.T, 0, 1))
        y = srgb_encode(srgb_decode(a) @ SRGB_TO_XYZ[1])
        panels = [("Original (Adobe Standard)", a), ("Plain luminance, for reference", np.repeat(y[..., None], 3, -1))]
        for f in ("none", "yellow", "red", "green", "blue"):
            for film in FILMS:
                name, lut = tables[f"{film}_d76-ei100_{f}.xmp"]
                panels.append((name, apply_lut(lut, pp)))
        os.makedirs(os.path.join(HERE, "previews"), exist_ok=True)
        cols, W, H = 2, 1152, 864
        sheet = Image.new("RGB", (cols * W, ((len(panels) + 1) // 2) * (H + 40)), (255, 255, 255))
        dr = ImageDraw.Draw(sheet)
        for i, (lab, arr) in enumerate(panels):
            tile = Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8))
            x, yy = (i % cols) * W, (i // cols) * (H + 40)
            sheet.paste(tile, (x, yy + 40)); dr.text((x + 12, yy + 12), lab, fill=(0, 0, 0))
            tile.save(os.path.join(HERE, "previews", re.sub(r"[^A-Za-z0-9]+", "_", lab).strip("_") + ".png"))
        sheet.save(os.path.join(HERE, "previews", "contact_sheet.png"))
        print("previews written")

    print(f"\n{len(FAIL)} failure(s)")
    sys.exit(1 if FAIL else 0)

if __name__ == "__main__":
    main()
