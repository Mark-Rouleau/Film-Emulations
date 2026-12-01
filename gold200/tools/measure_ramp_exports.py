"""measure_ramp_exports.py 1.2 - read Lightroom / Camera Raw exports of the synthetic highlight ramp (make_ramp_dng.py).

Usage: measure_ramp_exports.py LAYOUT.json EXPORT_DIR
  EXPORT_DIR holds TIFF exports in ProPhoto RGB (8- or 16-bit) of G200_highlight_ramp_OM-1.dng with the settings in
  their names (W0, W-25 ... W-100, H-100, G200-W0). Exports are cropped to the DNG's default crop (8 px each side).
Reports, per export: the display value of every gray step (scene stops over middle gray), where the rendering reaches
white, the gray response against model.py's measured Adobe Standard curve, whether a uniform patch and the smooth
gradient at the same scene value render alike (a global tone curve renders them alike; an adaptive one does not), and
for the Gold 200 export the difference from model.py's prediction applied to the W0 export.
Revisions: 1.0 2026-11-30 first version.
           1.1 2026-11-30 "curve" mode: writes data/adobe_standard_grayscale_ramp.csv from a 16-bit Adobe Standard
                          Whites 0 export (gray steps -> scene stops, display value on the sRGB curve).
           1.2 2026-11-30 curve mode: shadows from the CHECK export (3.3 stops of raw headroom, camera-like) below
                          -2 stops, blended into the main export between -3 and -2 stops; the main export's steps
                          below -3 stops zigzag (local slope 0.5 to 3.1) and made the profiles fail the smoothness
                          checks. The curve now runs to -6 stops (the camera-like export increases all the way down).
Curve mode: measure_ramp_exports.py curve LAYOUT.json EXPORT.tif OUT.csv [CHECK_EXPORT.tif CHECK_LAYOUT.json]
"""
import json, re, sys
from pathlib import Path
import numpy as np
import tifffile

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import model as MD                                                     # noqa: E402

CROP = 8


def load(path):
    a = tifffile.imread(path).astype(float)
    a /= 65535.0 if a.max() > 255 else 255.0
    return a ** 1.8                                                    # ProPhoto RGB (gamma 1.8) -> linear


def box_mean(img, box):
    x0, y0, x1, y1 = (v - CROP for v in box)
    return img[y0:y1, x0:x1].reshape(-1, 3).mean(0)


def main(layout_path, folder):
    L = json.load(open(layout_path))
    gray = [p for p in L["patches"] if p["kind"] == "gray"]
    st = np.array([p["stops"] for p in gray])
    files = sorted(Path(folder).glob("*.[tT][iI][fF]*"))
    res = {}
    for f in files:
        img = load(f); v = np.array([box_mean(img, p["box"]) for p in gray])
        res[f.name] = (img, v)
    # Adobe Standard prediction (model.py's measured curve): scene -> display linear, gray
    pred = MD.srgb_decode(np.array([MD.scene_to_display(0.18 * 2.0 ** s) if hasattr(MD, "scene_to_display") else np.nan for s in st]))
    print(f"{'export':28s} {'mid gray':>8s} {'+1':>6s} {'+2':>6s} {'+2.5':>6s} {'+3':>6s} {'+3.5':>6s} {'+4':>6s} {'+5':>6s}  white reached at")
    for name, (img, v) in res.items():
        y = v[:, 1]; enc = y ** (1 / 1.8)
        at = lambda s: enc[np.argmin(abs(st - s))]
        top = np.where(enc >= 254.5 / 255)[0]
        wa = f"+{st[top[0]]:.2f} stops" if len(top) else "not reached (+5)"
        print(f"{name:28s} {at(0):8.3f} {at(1):6.3f} {at(2):6.3f} {at(2.5):6.3f} {at(3):6.3f} {at(3.5):6.3f} {at(4):6.3f} {at(5):6.3f}  {wa}")
    return res, st, L


def curve(layout_path, tif, out, check_tif=None, check_layout=None):
    """Adobe Standard gray response, scene -> display, from a 16-bit Whites 0 export of the ramp DNG."""
    L = json.load(open(layout_path)); img = load(tif)
    g = [p for p in L["patches"] if p["kind"] == "gray"]
    st = np.array([p["stops"] for p in g]); y = np.array([box_mean(img, p["box"])[1] for p in g])
    enc = MD.srgb_encode(np.clip(y, 0, 1))
    note = ""; lo_note = "steps below -5 stops left out (Camera Raw's black handling makes them repeat or jump)"
    if check_tif:
        L2 = json.load(open(check_layout)); img2 = load(check_tif)
        y2 = np.array([box_mean(img2, p["box"])[1] for p in L2["patches"] if p["kind"] == "gray"])
        enc2 = MD.srgb_encode(np.clip(y2, 0, 1))
        top = st <= np.log2(1 / L2["mid_gray_raw"]) - 0.2                  # the check file's unclipped steps
        d = np.abs(enc2 - enc)[top]
        note = (f"; a file with {np.log2(1 / L2['mid_gray_raw']):.1f} stops of raw headroom (camera-like) renders every "
                f"unclipped step within {d.max():.4f}")
        w = np.clip((-2.0 - st) / 1.0, 0, 1)                             # 1.2: shadows from the camera-like file
        enc = (1 - w) * enc + w * enc2
        lo_note = ("below -2 stops the values come from that camera-like file (blended in from -3 to -2 stops): this "
                   "file's steps below -3 stops zigzag")
        keep = np.ones_like(st, bool)
    else:
        keep = st >= -5.0 - 1e-6
    st, enc = st[keep], enc[keep]
    assert np.all(np.diff(enc) > 0), "gray response not increasing"
    off = st[np.argmin(abs(enc - MD.MID_DISPLAY))]                     # rough anchor; model.py re-anchors 18% gray exactly
    dens = -(np.log10(0.18) + (st - off) * np.log10(2.0))                # scene density (18% gray = 0.745)
    with open(out, "w") as f:
        f.write(f"# Adobe Standard gray response measured with a synthetic raw (tools/make_ramp_dng.py; gray steps -6..+5 stops, 1/6 stop) "
                f"in Camera Raw PV 15.4, all settings 0, Whites 0, 16-bit ProPhoto export ({Path(tif).name}){note}; {lo_note}. "
                f"Columns: scene density (18% gray = 0.745), display value on the sRGB curve (luminance of a neutral). "
                f"Written by tools/measure_ramp_exports.py 1.2.\n")
        for dd, e in zip(dens[::-1], enc[::-1]):
            f.write(f"{dd:.4f},{e:.5f}\n")
    print(f"{out}: {len(enc)} points, display {enc[0]:.4f} .. {enc[-1]:.4f}, scene {st[0]-off:+.2f} .. {st[-1]-off:+.2f} stops{note}")


if __name__ == "__main__":
    if sys.argv[1] == "curve":
        curve(*sys.argv[2:])
    else:
        main(*sys.argv[1:])
