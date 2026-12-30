#!/usr/bin/env python3
"""make_samples.py 2.0 (2026-12-30) - the comparison pictures in samples/, from Lightroom exports.

  python tools/make_samples.py cars EXPORT_FOLDER
  python tools/make_samples.py tulips EXPORT_FOLDER

EXPORT_FOLDER holds seven full-size sRGB JPEGs of one photo, exported from Lightroom Classic with the same exposure and white balance and
only the profile changed; no presets, grain or sharpness preset. The exports are not in the repository. All pictures of a set get the same
crop and are made smaller; the labels and a thin gray outline are added; nothing else is changed. Only pixels are written: no metadata of
the exports is kept. Photos, settings and licenses: samples/README.md.
2.0: two new photos (cars, tulips), one large picture per film; before / after one above the other. 1.0 (umbrellas) is in old/.
"""
import glob, os, sys
from PIL import Image, ImageDraw, ImageFont
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "samples")
# set: size of the exports, crop, "before" file key, then per film: file key, picture name, label; names of the film pages' pictures or None
SETS = {"cars": dict(size=(6000, 4000), crop=(200, 1640, 5840, 3800), before="standard", pages=True, films=(
    ("1939kc", "kodachrome", "Kodachrome 1939-1954"), ("gold200", "gold200", "Gold 200 Print"), ("ekta64", "ektachrome", "EKTACHROME 64 Slide"),
    ("technichrome", "tc", "Technicolor (TC-Print)"), ("tmax", "tmax100", "T-MAX 100"), ("kodalith", "kodalith", "Kodalith D-11 Scan"))),
        "tulips": dict(size=(4608, 3456), crop=(0, 60, 4608, 2560), before="standard", pages=False, films=(
    ("k641939", "kodachrome", "Kodachrome 1939-1954"), ("g200", "gold200", "Gold 200 Print"), ("e64", "ektachrome", "EKTACHROME 64 Slide"),
    ("technicolor", "tc", "Technicolor (TC-Print)"), ("tmaxred", "tmax100", "T-MAX 100, red filter"), ("kodalith", "kodalith", "Kodalith D-11 Scan")))}
BEFORE, HEAD, GAP = "Before: Adobe Standard", 46, 14

def load(folder, key, spec):
    f = [p for p in glob.glob(os.path.join(folder, "**", "*.jpg"), recursive=True) if key.lower() in os.path.basename(p).lower()]
    assert len(f) == 1, (key, f); im = Image.open(f[0]).convert("RGB"); assert im.size == spec["size"], im.size
    return im.crop(spec["crop"])

def sheet(tiles, size, name):
    """tiles: (picture, label, x, y, width, height)."""
    s = Image.new("RGB", size, "white"); d = ImageDraw.Draw(s); font = ImageFont.truetype("DejaVuSans-Bold.ttf", 28)
    for im, label, x, y, w, h in tiles:
        s.paste(im.resize((w, h), Image.LANCZOS), (x, y + HEAD)); d.rectangle((x, y + HEAD, x + w - 1, y + HEAD + h - 1), outline=(200, 200, 200))
        d.text((x + 2, y + 6), label, fill=(40, 40, 40), font=font)
    s.save(os.path.join(OUT, name), quality=88, optimize=True, progressive=True); print("written", name, size)

def main(name, folder):
    spec = SETS[name]; os.makedirs(OUT, exist_ok=True); old = load(folder, spec["before"], spec)
    new = [(load(folder, k, spec), stem, label) for k, stem, label in spec["films"]]
    W, r = 1800, old.height / old.width; w = (W - GAP) // 2; H, h = round(W * r), round(w * r); top = HEAD + H + GAP      # before on top, films in two columns
    tiles = [(old, BEFORE, 0, 0, W, H)] + [(im, label, i % 2 * (w + GAP), top + i // 2 * (HEAD + h + GAP), w, h) for i, (im, _, label) in enumerate(new)]
    sheet(tiles, (W, top + 3 * (HEAD + h) + 2 * GAP), "all_films_%s.jpg" % name)
    if spec["pages"]:
        for im, stem, label in new: sheet([(old, BEFORE, 0, 0, W, H), (im, label, 0, top, W, H)], (W, top + HEAD + H), stem + ".jpg")

if __name__ == "__main__": main(*sys.argv[1:])
