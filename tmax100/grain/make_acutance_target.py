"""24 MP 16-bit sRGB sine-grating target for measuring Lightroom's frequency response (Texture,
Sharpening). 16 horizontal bands, each a vertical sine grating with an integer number of cycles
across 6000 px. Mean = sRGB-encoded 0.47 (mid gray), amplitude +/-0.08."""
import numpy as np, tifffile, json
from PIL import ImageCms
W, H = 6000, 4000
cycles = [30, 60, 120, 180, 270, 360, 480, 600, 750, 900, 1200, 1500, 1800, 2100, 2400, 2700]
bh = H // len(cycles)
x = np.arange(W)
img = np.zeros((H, W))
for i, n in enumerate(cycles):
    img[i * bh:(i + 1) * bh, :] = 0.47 + 0.08 * np.sin(2 * np.pi * n * x / W)
a16 = np.round(np.clip(img, 0, 1) * 65535).astype(np.uint16)
icc = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
tifffile.imwrite("acutance_target.tif", np.repeat(a16[..., None], 3, -1), photometric="rgb",
                 compression="zlib", extratags=[(34675, 7, len(icc), icc, True)])
json.dump({"W": W, "H": H, "band_height": bh, "cycles": cycles,
           "cycles_per_px": [n / W for n in cycles], "mean": 0.47, "amplitude": 0.08},
          open("acutance_target.json", "w"), indent=1)
print("bands (cycles/px):", [round(n / W, 4) for n in cycles])
