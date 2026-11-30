"""make_ramp_dng.py 1.3 - synthetic raw DNG for measuring how Lightroom renders highlights (Gold 200 0.13.0 research).

Writes a Bayer (CFA, RGGB) DNG whose pixel values are known scene light: a gray step wedge from 6 stops under to 5 stops
over middle gray (1/6-stop steps), a smooth gray gradient over the same range, and three colored highlight ramps
(sky blue, skin, foliage; 1 stop under to 4.5 over, 1/4-stop steps). BaselineExposure places middle gray where
Lightroom renders a normally exposed 18% gray, leaving about 5.3 stops of headroom above it - more than Lightroom's
default rendering keeps (it reaches white at about +2.9 stops), so exports at different Whites settings show how
much of the scene each setting brings under white.

Tagged as an OM Digital Solutions OM-1 (with that camera's Adobe color matrices, read from its Adobe Standard DCP) so
Lightroom offers the Adobe Standard profile, which the Gold 200 profiles invert. Grays are exactly neutral in that
camera's space, so the color matrices do not affect the gray measurements; the colored ramps are approximate colors.

Usage: make_ramp_dng.py ADOBE_STANDARD_OM-1.dcp OUT.dng [OUT_LAYOUT.json] [--generic]
  --generic: camera named "Film-Emulations Ramp" instead of the OM-1 (fallback if an Adobe app refuses the OM-1 tag;
  Lightroom then offers only the embedded profile, so Whites 0 is compared with the Adobe Standard measurement).
  The DCP is Adobe's and is read only (not included in the repository). OUT_LAYOUT.json lists every patch's box and
  scene value, for tools/measure_ramp_exports.py.
Revisions: 1.0 2026-11-30 first version (LinearRaw, 3 samples per pixel) - Adobe Camera Raw would not open it (Mark).
           1.1 2026-11-30 Bayer CFA DNG instead (the layout cameras write): 1 sample per pixel, RGGB 2x2 pattern,
                          CFA tags per the DNG specification, Orientation, BlackLevelRepeatDim, DefaultCrop; same
                          patches and values (flat patches demosaic to their exact value inside each box); 16-row
                          strips; --generic option.
           1.2 2026-11-30 --headroom STOPS: raw white this many stops over middle gray (default 5.32); patches past
                          it clip at white, as in a camera (tests whether Lightroom's highlight curve depends on the
                          file's headroom).
           1.3 2026-11-30 reads the DCP with tools/dcp_read.py (moved into the repository; was a workspace-only
                          helper); title says 0.13.0 research (it said 0.14). Kept 1.2 as old/tools/make_ramp_dng_1.2.py.
"""
import json, os, sys
import numpy as np
import tifffile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # 1.3: tools/dcp_read.py (own DCP reader)

MID = 1.0 / 40.0                    # middle gray as a fraction of the raw white level (about 5.3 stops of headroom)
BASELINE_EV = float(np.log2(0.18 / MID))
SRGB_TO_XYZ = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
D65 = np.array([0.95047, 1.0, 1.08883])
COLORS = {"sky blue": (0.12, 0.20, 0.42), "skin": (0.45, 0.30, 0.23), "foliage": (0.10, 0.16, 0.05)}   # linear sRGB, Y ~0.18


def rational(x, signed=True, den=10000):
    n = int(round(float(x) * den))
    return (n, den)


def main(dcp_path, out, layout_path=None):
    import dcp_read
    prof = dcp_read.read(dcp_path)
    cm2 = np.array(prof["ColorMatrix2"], float).reshape(3, 3)          # XYZ (D65 calibration) -> camera
    cm1 = np.array(prof["ColorMatrix1"], float).reshape(3, 3)
    neutral = cm2 @ D65; neutral = neutral / neutral.max()             # camera RGB of a D65 neutral (AsShotNeutral)
    W, cell = 1440, 120
    rows_gray = 6; stops = np.round(np.arange(-6.0, 5.0 + 1e-9, 1.0 / 6.0), 4)
    img = np.zeros((rows_gray * cell + 3 * 60 + 120, W, 3))
    layout = {"mid_gray_raw": MID, "baseline_exposure": float(np.log2(0.18 / MID)), "patches": []}
    for i, st in enumerate(stops):                                       # gray step wedge, 12 per row
        r, c = divmod(i, 12); y0, x0 = r * cell, c * cell
        img[y0:y0 + cell, x0:x0 + cell] = neutral * MID * 2 ** st
        layout["patches"].append({"kind": "gray", "stops": float(st), "box": [x0 + 20, y0 + 20, x0 + cell - 20, y0 + cell - 20]})
    y = rows_gray * cell
    for name, rgb in COLORS.items():                                     # colored highlight ramps
        xyz = SRGB_TO_XYZ @ np.array(rgb)
        cam = (cm2 @ xyz) / (cm2 @ D65).max() / xyz[1]                   # camera RGB per unit luminance (gray: neutral)
        for k, st in enumerate(np.arange(-1.0, 4.5 + 1e-9, 0.25)):
            x0 = k * 60
            v = cam * MID * 2 ** st
            img[y:y + 60, x0:x0 + 60] = v
            layout["patches"].append({"kind": name, "stops": float(round(st, 3)), "box": [x0 + 12, y + 12, x0 + 48, y + 48]})
        y += 60
    xs = np.linspace(-6.0, 5.0, W)                                       # smooth gray gradient (visual check)
    img[y:y + 120] = (neutral * MID)[None, None, :] * (2 ** xs)[None, :, None]
    layout["gradient"] = {"box": [0, y, W, y + 120], "stops_from": -6.0, "stops_to": 5.0}
    peak = img.max()
    if MID == 1.0 / 40.0:
        assert peak <= 0.995, f"raw values reach {peak:.3f} of white: lower MID"
    img = np.minimum(img, 1.0)                                           # --headroom: clip at white as a camera does
    H, Wd = img.shape[:2]
    cfa = np.empty((H, Wd))                                              # RGGB mosaic of the camera RGB image
    cfa[0::2, 0::2] = img[0::2, 0::2, 0]; cfa[0::2, 1::2] = img[0::2, 1::2, 1]
    cfa[1::2, 0::2] = img[1::2, 0::2, 1]; cfa[1::2, 1::2] = img[1::2, 1::2, 2]
    data = np.round(cfa * 65535).astype(np.uint16)
    extratags = [
        (50706, "B", 4, (1, 4, 0, 0), True),                           # DNGVersion
        (50707, "B", 4, (1, 1, 0, 0), True),                           # DNGBackwardVersion
        (50708, "s", 0, CAMERA or str(prof["UniqueCameraModel"]).strip("\x00"), True),     # UniqueCameraModel
        (274, "H", 1, (1,), True),                                      # Orientation
        (33421, "H", 2, (2, 2), True),                                  # CFARepeatPatternDim
        (33422, "B", 4, (0, 1, 1, 2), True),                            # CFAPattern RGGB
        (50710, "B", 3, (0, 1, 2), True),                               # CFAPlaneColor
        (50711, "H", 1, (1,), True),                                    # CFALayout (rectangular)
        (50713, "H", 2, (1, 1), True),                                  # BlackLevelRepeatDim
        (50714, "H", 1, (0,), True),                                    # BlackLevel
        (50717, "H", 1, (65535,), True),                                # WhiteLevel
        (50719, "H", 2, (8, 8), True),                                  # DefaultCropOrigin
        (50720, "H", 2, (Wd - 16, H - 16), True),                       # DefaultCropSize
        (50721, "2i", 9, tuple(v for x in cm1.ravel() for v in rational(x)), True),   # ColorMatrix1
        (50722, "2i", 9, tuple(v for x in cm2.ravel() for v in rational(x)), True),   # ColorMatrix2
        (50778, "H", 1, (int(np.ravel(prof["CalibrationIlluminant1"])[0]),), True),
        (50779, "H", 1, (int(np.ravel(prof["CalibrationIlluminant2"])[0]),), True),
        (50728, "2I", 3, tuple(v for x in neutral for v in rational(x, False)), True),  # AsShotNeutral
        (50730, "2i", 1, rational(np.log2(0.18 / MID)), True),          # BaselineExposure
        (50731, "2I", 1, (1, 1), True),                                 # BaselineNoise
        (50732, "2I", 1, (1, 1), True),                                 # BaselineSharpness
        (50734, "2I", 1, (1, 1), True),                                 # LinearResponseLimit
    ]
    tifffile.imwrite(out, data, photometric=32803, compression=None, rowsperstrip=16,
                     subfiletype=0, software="Film-Emulations make_ramp_dng.py 1.1",
                     extratags=([(271, "s", 0, "OM Digital Solutions", True), (272, "s", 0, "OM-1", True)] if not CAMERA else
                                [(271, "s", 0, "Film-Emulations", True), (272, "s", 0, "Ramp", True)]) + extratags,
                     metadata=None)
    if layout_path:
        json.dump(layout, open(layout_path, "w"), indent=1)
    print(f"{out}: {data.shape[1]}x{data.shape[0]} Bayer RGGB, middle gray at {MID:.4f} of white (BaselineExposure {np.log2(0.18 / MID):+.3f}), "
          f"raw peak {peak:.3f}, AsShotNeutral {neutral.round(4).tolist()}, {len(layout['patches'])} patches")


CAMERA = None
if __name__ == "__main__":
    argv = sys.argv[1:]
    if "--headroom" in argv:
        k = argv.index("--headroom"); MID = 2.0 ** -float(argv[k + 1]); del argv[k:k + 2]
    if "--generic" in argv: CAMERA = "Film-Emulations Ramp"; argv.remove("--generic")
    main(*argv)
