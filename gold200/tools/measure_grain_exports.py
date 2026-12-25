"""measure_grain_exports.py DIR - measure Lightroom's grain in exports of flat middle-gray test files (Gold 200 0.8.0).

Test files: flat sRGB 119 (Lightroom middle gray), 16-bit, 12 / 24 / 42 MP (4242 x 2828, 6000 x 4000, 7938 x 5292).
Exports (TIFF, sRGB, not resized; a central crop is fine), named <MP>_A<Amount>-1.tif (Mark's 42 MP export came as
142_A56-1.tif and was renamed) for global grain at Size 70,
Frequency 50 (24_A0, 24_A14, 24_A28, 24_A56, 24_A76, 24_A100, 12_A56, 42_A56) and 24_P35-1.tif for the 24 MP file with
"G200 Grain 35mm 24MP" (0.7.0) applied. The exports themselves are not in the repository.

Measured at Mark's Fit view: 27 in. 4K screen (163.2 ppi), image 19 in. wide (3100 px), seen from 25 in.; strength is
the standard deviation of the green channel after weighting by the eye's contrast sensitivity (Mannos-Sakrison) up
to the display's Nyquist frequency. Prints: strength per Amount, file-size factors, the preset's equivalent Amount
(-> mask gain), and test_field() writes the threshold-test grain field (tools/grain_threshold_test/grain_a100_x3.png).

Results (Mark's exports, 2026-11-28): 0.122 8-bit levels per Amount as plain standard deviation at the Fit scale
(0.094 eye-weighted; 14-100, proportional); every Amount the same pattern
(correlation 0.999); 12 MP x0.909, 42 MP x1.050 to match 24 MP; G200 Grain 35mm 24MP (designed 76 with mask gain 1.25)
measures as 86.3 -> mask gain 1.42.

Revision history
  1.0  2026-11-28  first version (Gold 200 0.8.0).
  1.1  2026-12-25  text only: Size 25 results used by Gold 200 1.5, read with this file's eye_weighted_std and plain std from
                   Mark's exports 24_S25 (Amount 56) and 24_C (test preset): 0.1692 levels per Amount full size, 0.1385 at
                   Fit, 0.0751 eye-weighted, mask gain 1.23-1.26. 1.0 kept as old/tools/measure_grain_exports_1.0.py.
"""
import os, sys
import numpy as np
import tifffile
from PIL import Image

PPI = float(np.hypot(3840, 2160) / 27)
DISPLAY_PX = 19 * PPI
DISTANCE_IN = 25.0
WIDTH = {"12": 4242, "24": 6000, "42": 7938}


def load(d, name):
    a = tifffile.imread(os.path.join(d, name + "-1.tif"))[..., 1].astype(float)[50:-50, 50:-50]
    return a - a.mean()


def csf(f):
    return 2.6 * (0.0192 + 0.114 * f) * np.exp(-(0.114 * f) ** 1.1)


def eye_weighted_std(g, mp):
    h, w = g.shape
    k = WIDTH[mp] / DISPLAY_PX * PPI * DISTANCE_IN * np.tan(np.radians(1))     # image px per degree
    R = np.hypot(*np.meshgrid(np.fft.fftfreq(h), np.fft.fftfreq(w), indexing="ij")) * k
    nyq = 0.5 * (DISPLAY_PX / WIDTH[mp]) * k
    return float(np.real(np.fft.ifft2(np.fft.fft2(g) * csf(R) * (R <= nyq))).std())


def test_field(d, out_png):
    g = (tifffile.imread(os.path.join(d, "24_A100-1.tif"))[..., 1].astype(np.float32)[20:-20, 20:-20] - 119.0)
    s = DISPLAY_PX / WIDTH["24"]; h, w = g.shape
    r = np.asarray(Image.fromarray(g, mode="F").resize((round(w * s), round(h * s)), Image.LANCZOS))
    Image.fromarray(np.clip(np.round(128 + 3 * r), 0, 255).astype(np.uint8), mode="L").save(out_png, optimize=True)


def main(d):
    A = [14, 28, 56, 76, 100]
    raw = {a: load(d, f"24_A{a}") for a in A}
    V = np.array([eye_weighted_std(raw[a], "24") for a in A])
    print("levels per Amount (eye-weighted, 24 MP):", (V / np.array(A)).round(4))
    print("native std per Amount:", np.array([raw[a].std() / a for a in A]).round(4))
    for a in (14, 28, 56, 76):
        print(f"pattern correlation A{a} vs A100: {np.corrcoef(raw[a].ravel(), raw[100].ravel())[0, 1]:.4f}")
    for mp in ("12", "42"):
        eq = float(np.interp(eye_weighted_std(load(d, f"{mp}_A56"), mp), V, A))
        print(f"{mp} MP Amount 56 looks like 24 MP Amount {eq:.1f}: factor x{56 / eq:.3f}")
    if os.path.exists(os.path.join(d, "24_P35-1.tif")):
        eq = float(np.interp(eye_weighted_std(load(d, "24_P35"), "24"), V, A))
        print(f"G200 Grain 35mm 24MP (0.7.0) looks like Amount {eq:.1f}: mask gain {1.25 * (eq - 1) / (76.31 - 1):.3f}")


if __name__ == "__main__":
    main(sys.argv[1])
