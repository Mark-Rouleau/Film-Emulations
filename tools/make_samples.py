#!/usr/bin/env python3
"""make_samples.py 1.0 (2026-12-30) - the before / after pictures in samples/, from Lightroom exports of one photo.

  python tools/make_samples.py EXPORT_FOLDER

EXPORT_FOLDER holds seven full-size sRGB JPEGs of the same photo (3456 x 5184), exported from Lightroom Classic with the same
exposure (0) and white balance (Daylight, 5500 K / +10) and only the profile changed; no presets, grain or sharpness preset.
The exports are not in the repository. Every picture gets the same crop (the large umbrellas at the top) and is made smaller;
nothing else is changed. The gray outline keeps the white sky apart from a white page. Only pixels are written: no metadata of the exports is kept. Photo and license: samples/README.md.
"""
import glob, os, sys
from PIL import Image, ImageDraw, ImageFont
CROP = (0, 0, 3240, 2160)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "samples")
BEFORE = ("Adobe", "Before: Adobe Standard")
FILMS = (("K64", "kodachrome", "Kodachrome 64"), ("goldprint", "gold200", "Gold 200 Print"), ("Ekta64", "ektachrome", "EKTACHROME 64 Slide"),
         ("technicolor", "tc", "Technicolor (TC-Print)"), ("Tmax", "tmax100", "T-MAX 100"), ("Kodalith", "kodalith", "Kodalith D-11 Scan"))

def load(folder, key):
    f = [p for p in glob.glob(os.path.join(folder, "**", "*.jpg"), recursive=True) if key.lower() in os.path.basename(p).lower()]
    assert len(f) == 1, (key, f); im = Image.open(f[0]).convert("RGB"); assert im.size == (3456, 5184), im.size
    return im.crop(CROP)

def sheet(tiles, size, name):
    """tiles: (picture, label, x, y, width, height)."""
    s = Image.new("RGB", size, "white"); d = ImageDraw.Draw(s); font = ImageFont.truetype("DejaVuSans-Bold.ttf", 20)
    for im, label, x, y, w, h in tiles:
        s.paste(im.resize((w, h), Image.LANCZOS), (x, y + 38)); d.rectangle((x, y + 38, x + w - 1, y + 37 + h), outline=(200, 200, 200)); d.text((x + 2, y + 8), label, fill=(40, 40, 40), font=font)
    s.save(os.path.join(OUT, name), quality=88, optimize=True, progressive=True); print("written", name, size)

def main(folder):
    os.makedirs(OUT, exist_ok=True); old = load(folder, BEFORE[0]); new = [(load(folder, k), stem, label) for k, stem, label in FILMS]
    w, h, g = 420, 280, 14; H = 2 * (h + 38) + g; bw = round((H - 38) * 1.5)
    sheet([(old, BEFORE[1], 0, 0, bw, H - 38)] + [(im, label, bw + g + i % 3 * (w + g), i // 3 * (h + 38 + g), w, h) for i, (im, _, label) in enumerate(new)],
          (bw + 3 * (w + g), H), "all_films.jpg")
    for im, stem, label in new: sheet([(old, BEFORE[1], 0, 0, 900, 600), (im, label, 914, 0, 900, 600)], (1814, 638), stem + ".jpg")

if __name__ == "__main__": main(sys.argv[1])
