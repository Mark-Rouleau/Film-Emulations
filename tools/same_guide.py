#!/usr/bin/env python3
"""same_guide.py 1.0 (2026-12-30) - is a guide PDF the same guide as a fresh build, whatever machine built it?

  python tools/same_guide.py A.pdf B.pdf        prints what differs; exit code 1 if anything does
  python tools/same_guide.py --selftest

The films' checks compared their guide byte for byte. Two machines can pack the same pages into different bytes (compression
library), and two builds of the same matplotlib version can place a chart's lettering a few pixels apart. Identical bytes still
pass at once. Otherwise pdf_diff() asks for the same page count, page sizes and text, and the same pixels at 150 dpi everywhere
outside pictures; each picture is compared by image_diff(): every pixel must find its color in the other picture within REACH
pixels, both ways. A curve, label or line that is moved further, added, removed or recolored fails. Known limit: one digit of a
chart's lettering swapped for another can pass, because its strokes are within REACH; text outside pictures is compared exactly.
"""
import io, sys
import numpy as np
REACH = 5      # pixels in a 300 dpi chart: 0.4 mm. Lettering moved by at most this between the two builds seen
COLOR = 100     # of 255, largest channel: edge smoothing differs, colors do not
FEW = 20       # pixels allowed without a match (corners of smoothed letters; 14 seen)

def _unmatched(a, b):
    h, w = a.shape[:2]; best = np.full((h, w), 255, np.int16); pad = np.pad(b, ((REACH,) * 2, (REACH,) * 2, (0, 0)), mode="edge")
    for dy in range(2 * REACH + 1):
        for dx in range(2 * REACH + 1): np.minimum(best, np.abs(a - pad[dy:dy + h, dx:dx + w]).max(2), out=best)
    return int((best > COLOR).sum())

def image_diff(a, b):
    """'' if two pictures (paths, or RGB arrays) show the same, else what differs."""
    from PIL import Image
    a, b = (np.asarray(Image.open(x).convert("RGB")) if not isinstance(x, np.ndarray) else x for x in (a, b))
    if a.shape != b.shape: return f"size {a.shape[1]} x {a.shape[0]}, fresh {b.shape[1]} x {b.shape[0]}"
    if np.array_equal(a, b): return ""
    a, b = a.astype(np.int16), b.astype(np.int16); n = max(_unmatched(a, b), _unmatched(b, a))
    return f"{n} pixels without a match" if n > FEW else ""

def pdf_diff(a, b):
    """'' if two PDFs (bytes) are the same guide, else what differs."""
    if a == b: return ""
    import pymupdf
    from PIL import Image
    A, B = (pymupdf.open(stream=x, filetype="pdf") for x in (a, b)); out = []
    if len(A) != len(B): return f"{len(A)} pages, fresh {len(B)}"
    for i, (p, q) in enumerate(zip(A, B), 1):
        if p.rect != q.rect or p.get_text() != q.get_text(): out.append(f"page {i}: text or size"); continue
        ip, iq = (x.get_image_info(xrefs=True) for x in (p, q)); boxes = [[tuple(round(c, 1) for c in m["bbox"]) for m in x] for x in (ip, iq)]
        if boxes[0] != boxes[1]: out.append(f"page {i}: pictures"); continue
        px = []
        for x in (p, q):
            m = x.get_pixmap(dpi=150); v = np.frombuffer(m.samples, np.uint8).reshape(m.height, m.width, -1).copy()
            for x0, y0, x1, y1 in boxes[0]: v[max(int(y0 * 150 / 72) - 1, 0):int(y1 * 150 / 72) + 2, max(int(x0 * 150 / 72) - 1, 0):int(x1 * 150 / 72) + 2] = 0
            px.append(v)
        if not np.array_equal(*px): out.append(f"page {i}: drawing")
        for m, n in zip(ip, iq):
            d = image_diff(*(np.asarray(Image.open(io.BytesIO(D.extract_image(k["xref"])["image"])).convert("RGB")) for D, k in ((A, m), (B, n))))
            if d: out.append(f"page {i}: picture, {d}")
    return "; ".join(out)

def selftest():
    import os, pymupdf
    from PIL import Image, ImageDraw
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tmax100", "guide")
    raw = open(os.path.join(root, "TMax100_for_Lightroom_Guide.pdf"), "rb").read(); n = 0
    def pdf(change):
        d = pymupdf.open(stream=raw, filetype="pdf"); change(d); return d.tobytes()
    assert pdf_diff(raw, pdf(lambda d: None)) == "", "repacked guide must pass"
    for name, f in (("a word added", lambda d: d[2].insert_text((100, 100), "x")), ("a short line drawn", lambda d: d[4].draw_line((100, 100), (106, 100))),
                    ("a page removed", lambda d: d.delete_page(6)), ("a picture covered in part", lambda d: d[1].draw_rect((0, 0, 40, 40), fill=(1, 0, 0)))):
        assert pdf_diff(raw, pdf(f)), name; n += 1
    for fig in ("spectral", "tone", "grain"):
        p = Image.open(os.path.join(root, "fig", fig + ".png")).convert("RGB"); a = np.asarray(p)
        assert image_diff(a, np.roll(a, 3, 0)) == "", f"{fig}: 3 pixels must pass"
        q = p.copy(); ImageDraw.Draw(q).line((300, 200, 330, 200), fill=(17, 17, 17), width=3)
        c = a.copy(); c[100:480, 300:900] = np.roll(a, 7, 0)[100:480, 300:900]
        for name, m in (("curves moved 7 pixels", c), ("moved 12 pixels", np.roll(a, 12, 0)), ("a dash added", np.asarray(q)), ("recolored", np.where(a < 60, 160, a).astype(np.uint8))):
            assert image_diff(a, m), f"{fig}: {name}"; n += 1
    print(f"same_guide selftest: {n} of {n} changes found, repacked and 3-pixel copies pass")

if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]: selftest()
    else:
        d = pdf_diff(*(open(x, "rb").read() for x in sys.argv[1:3])); print(d or "same guide"); sys.exit(1 if d else 0)
