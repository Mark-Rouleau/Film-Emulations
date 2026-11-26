"""Resolution test targets: top 40% flat mid gray (grain measurement), bottom 60% sine bands at the
same cycles-per-px as acutance_target.tif. 12 MP (4240x2832) and 42 MP (7952x5304), 16-bit sRGB."""
import numpy as np, tifffile, json
from PIL import ImageCms
icc = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
fpx = [0.005, 0.01, 0.02, 0.03, 0.045, 0.06, 0.08, 0.1, 0.125, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45]
meta = {}
for name, W, H in [("mp12", 4240, 2832), ("mp42", 7952, 5304)]:
    img = np.full((H, W), 0.47)
    top = int(H * 0.4); bh = (H - top) // len(fpx); x = np.arange(W); cyc = []
    for i, f in enumerate(fpx):
        n = int(round(f * W)); cyc.append(n)
        img[top + i * bh: top + (i + 1) * bh, :] = 0.47 + 0.08 * np.sin(2 * np.pi * n * x / W)
    a16 = np.round(np.clip(img, 0, 1) * 65535).astype(np.uint16)
    tifffile.imwrite(f"target_{name}.tif", np.repeat(a16[..., None], 3, -1), photometric="rgb",
                     compression="zlib", extratags=[(34675, 7, len(icc), icc, True)])
    meta[name] = dict(W=W, H=H, top=top, band_height=bh, cycles=cyc)
json.dump(meta, open("mp_targets.json", "w"), indent=1)
print(meta)
