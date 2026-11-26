"""24 MP 16-bit sRGB test target for measuring Lightroom grain vs. brightness.
Top 2/3: 21 flat patches, sRGB levels 0..255 in steps of 12.75 (7 x 3 grid, row-major, dark->light).
Bottom 1/3: smooth horizontal ramp 0 -> 1."""
import numpy as np, tifffile
from PIL import ImageCms
W, H = 6000, 4000
img = np.zeros((H, W), np.float64)
levels = np.linspace(0, 1, 21)
ph, pw = (2 * H // 3) // 3, W // 7
for i, v in enumerate(levels):
    r, c = divmod(i, 7)
    img[r * ph:(r + 1) * ph, c * pw:(c + 1) * pw] = v
img[3 * ph:, :] = np.linspace(0, 1, W)[None, :]
a16 = np.round(img * 65535).astype(np.uint16)
rgb = np.repeat(a16[..., None], 3, -1)
icc = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
tifffile.imwrite("grain_test_target.tif", rgb, photometric="rgb", compression="zlib",
                 extratags=[(34675, 7, len(icc), icc, True)])
print(rgb.shape, rgb.dtype, "patch size", ph, pw)
