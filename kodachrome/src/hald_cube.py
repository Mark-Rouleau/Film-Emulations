#!/usr/bin/env python3
"""
hald_cube.py - Turn a film look into a .cube LUT via a HALD CLUT image.

In this project
  build.py calls write_xmp / write_cube to turn the measured look tables in tables/ into the shipped
  profiles and LUTs. The profiles are fitted to Kodak's published data and to scanned slides; they are
  not captured from another program's rendering, and the HALD commands below play no part in them.

HALD workflow (general tool: turn your own color grade into a LUT)
  1. python hald_cube.py make  hald_identity.tif
  2. Open hald_identity.tif in an image editor, apply ONLY the color adjustment you made yourself
     (no grain, vignette, lens or geometry corrections, crop), export as 16-bit TIFF in sRGB at the
     same pixel size.
  3. python hald_cube.py cube  hald_processed.tif  MyLook.cube --title "My look"
  4. python hald_cube.py xmp   MyLook.cube  MyLook.xmp --group "My looks"
     Copy the .xmp to %APPDATA%\\Adobe\\CameraRaw\\Settings (Windows) or
     ~/Library/Application Support/Adobe/CameraRaw/Settings (macOS) and restart
     Lightroom. (Alternative: Camera Raw > Create Profile > Color Lookup Table.)

Other commands
  python hald_cube.py xmp  any.cube  out.xmp [--name N] [--group G]
                                   # any sRGB 3D .cube -> Lightroom profile
  python hald_cube.py selftest     # verifies make -> cube round trip is identity

Requirements: Python 3.9+, numpy, tifffile, Pillow  (pip install numpy tifffile pillow)

Revision history
  1.5.0 notes revision 2026-11-25 (Release 1.31.2, Mark): usage notes describe this project's pipeline and
                     the HALD workflow for one's own grades; wording of comments and this history updated.
                     No code change. __version__ stays "1.5.0" on purpose: it is
                     written into wide-color profiles, which must stay byte-identical.
  1.5.0  2026-11-23  encode_rgb_table / write_xmp(..., primaries, gamma): RGB-table color space (DNG SDK dng_big_table.h:
                     primaries 0 sRGB, 1 Adobe RGB, 2 ProPhoto, 3 Display P3, 4 Rec.2020; gamma 0 linear, 1 sRGB, 2 1.8,
                     3 2.2, 4 Rec.2020). Defaults (0, 1) write byte-identical files (xmptk tag and .cube header stay "1.4.1").
                     Built on 1.4.1 (kept as hald_cube_1_4_1.py); the 1.5.0 of the wide-gamut test (on 1.4.0) is
                     hald_cube_1_5_0_candidate.py.
  1.4.0  2026-10-31  encode_rgb_table / write_xmp(..., gamut="extend"): DNG SDK
                     gamut extend (tail code 1), as in the Camera Raw-validated
                     RAWmakase corpus look synthetic-rgb-extend. Default "clip"
                     output is byte-identical to 1.3.0.
  1.3.0  2026-10-30  write_xmp(..., settings={...}): optional develop settings
                     stored inside the look (e.g. Texture, Clarity2012,
                     PostCropVignetteAmount), written as crs: attributes as in
                     Camera Raw-validated looks. With settings the profile UUID
                     is the MD5 of table + settings, so a variant never shares
                     a UUID with its plain profile. Without settings the output
                     is byte-identical to 1.2.0.
  1.2.0  2026-10-28  New: xmp command - writes a Lightroom / Camera Raw creative
                     profile (.xmp with embedded RGB table) from any sRGB 3D
                     .cube, no Photoshop needed. LUT resampled to 33^3 if
                     needed. Format verified byte-for-byte against 8 reference
                     profiles (RAWmakase corpus, Camera Raw-validated) and read
                     back by an independent decoder (CUBE-to-XMP).
                     - selftest: adds xmp layout/hash, channel order and
                       end-to-end checks.
                     make / cube unchanged.
  1.1.0  2026-10-24  Fixes from the first real run with an editor-processed HALD:
                     - make: no longer writes tifffile's JSON shape tag, which
                       the editor copied into exports and triggered "invalid shaped
                       series metadata" warnings on read.
                     - cube: reads TIFF pixels from the first page directly,
                       ignoring stale shape tags (silences the warning for
                       HALDs made with 1.0.0). Pixel results are unchanged.
                     - cube: adds .cube extension when the output name lacks one.
                     - cube: refuses to overwrite an existing file unless
                       --force is given.
                     - cube: reports how far the look moved from identity, and
                       warns when the image looks unprocessed.
                     - selftest: covers all of the above.
  1.0.0  2026-10-24  Initial release: make, cube, selftest. HALD level 8
                     (64^3 colours, 512x512) by default; LUT resampled to
                     33^3 by default with trilinear interpolation.
"""

__version__ = "1.5.0"   # 1.5.0 (2026-11-23, Release 1.30): RGB-table color space (primaries / gamma); notes revised 2026-11-25; see history
_TAG_SRGB = "1.4.1"     # tag written in sRGB profiles and in .cube headers: unchanged files stay byte-identical to 1.29.1
# 1.4.1 (2026-11-23, Release 1.29.1): write_xmp copyright=, write_cube comments=; output otherwise unchanged

import argparse
import sys
from pathlib import Path

import re
import numpy as np


# ---------------------------------------------------------------- image I/O

def _read_image(path: Path) -> np.ndarray:
    """Return float32 RGB array in 0..1, shape (H, W, 3)."""
    suffix = path.suffix.lower()
    if suffix in (".tif", ".tiff"):
        import logging
        import tifffile
        # Read the first page directly; stale "shaped" description tags
        # (e.g. copied by an editor from a 1.0.0 HALD) are irrelevant to the pixels.
        logging.getLogger("tifffile").setLevel(logging.ERROR)
        with tifffile.TiffFile(str(path)) as tf:
            arr = tf.pages[0].asarray()
    else:
        from PIL import Image
        arr = np.asarray(Image.open(path).convert("RGB"))

    if arr.ndim != 3 or arr.shape[2] < 3:
        sys.exit(f"ERROR: {path.name} is not an RGB image (shape {arr.shape}).")
    arr = arr[:, :, :3]

    if arr.dtype == np.uint8:
        return arr.astype(np.float32) / 255.0
    if arr.dtype == np.uint16:
        return arr.astype(np.float32) / 65535.0
    if np.issubdtype(arr.dtype, np.floating):
        return np.clip(arr.astype(np.float32), 0.0, 1.0)
    sys.exit(f"ERROR: unsupported pixel type {arr.dtype} in {path.name}.")


def _write_tiff16(path: Path, rgb01: np.ndarray) -> None:
    import tifffile
    data = np.round(np.clip(rgb01, 0, 1) * 65535.0).astype(np.uint16)
    # metadata=None: don't embed tifffile's JSON shape tag (some editors copy it).
    tifffile.imwrite(str(path), data, photometric="rgb", metadata=None)


# ---------------------------------------------------------------- HALD core

def make_hald(level: int) -> np.ndarray:
    """Identity HALD CLUT. Cube edge N = level^2, image is level^3 square.
    Pixels in row-major order; red varies fastest, then green, then blue."""
    n = level * level
    side = level ** 3
    idx = np.arange(side * side)
    r = idx % n
    g = (idx // n) % n
    b = idx // (n * n)
    rgb = np.stack([r, g, b], axis=1).astype(np.float32) / (n - 1)
    return rgb.reshape(side, side, 3)


def hald_to_lattice(img: np.ndarray) -> np.ndarray:
    """Processed HALD image -> lattice[b, g, r, channel]."""
    h, w, _ = img.shape
    if h != w:
        sys.exit(f"ERROR: image is {w}x{h}; a HALD must be square. "
                 "Check that nothing cropped or resized it on export.")
    level = round(h ** (1 / 3))
    if level ** 3 != h:
        sys.exit(f"ERROR: {w}x{h} is not a HALD size (expected e.g. 512, 1728). "
                 "The image was probably resized during export.")
    n = level * level
    return img.reshape(n, n, n, 3)  # row-major: [b][g][r]


def resample(lattice: np.ndarray, size: int) -> np.ndarray:
    """Trilinear resample lattice[b,g,r,c] to a new edge size."""
    n = lattice.shape[0]
    if size == n:
        return lattice
    t = np.linspace(0, n - 1, size)
    i0 = np.floor(t).astype(int)
    i1 = np.minimum(i0 + 1, n - 1)
    f = (t - i0).astype(np.float32)

    def lerp_axis(arr, axis):
        a = np.take(arr, i0, axis=axis)
        b = np.take(arr, i1, axis=axis)
        shape = [1] * arr.ndim
        shape[axis] = size
        w = f.reshape(shape)
        return a * (1 - w) + b * w

    out = lerp_axis(lattice, 0)
    out = lerp_axis(out, 1)
    out = lerp_axis(out, 2)
    return out


def write_cube(path: Path, lattice: np.ndarray, title: str, comments=()) -> None:
    size = lattice.shape[0]
    flat = lattice.reshape(-1, 3)  # [b][g][r] flattened -> red fastest, as .cube requires
    with open(path, "w", newline="\n") as fh:
        fh.write(f'TITLE "{title}"\n')
        fh.write(f"# Generated by hald_cube.py {_TAG_SRGB}\n")
        for c in comments:                       # 1.29.1: credit / trademark lines
            fh.write(f"# {c}\n")
        fh.write(f"LUT_3D_SIZE {size}\n")
        fh.write("DOMAIN_MIN 0.0 0.0 0.0\nDOMAIN_MAX 1.0 1.0 1.0\n")
        for r, g, b in flat:
            fh.write(f"{r:.6f} {g:.6f} {b:.6f}\n")


# ---------------------------------------------------------------- Adobe .xmp profiles
#
# Lightroom / Camera Raw creative profiles carry a 3D LUT as an "RGB table"
# (the DNG SDK's dng_rgb_table). Layout, little-endian:
#   uint32 1 (RGB table), uint32 1 (version), uint32 3 (dimensions), uint32 N
#   N^3 samples, red outermost then green then blue, each channel a uint16
#     stored as (round(v*65535) - grid(index)) mod 65536, where
#     grid(i) = (i*65535 + (N-1)//2) // (N-1)
#   uint32 primaries (0 = sRGB), uint32 gamma (1 = sRGB), uint32 gamut (0 = clip)
#   float64 min amount (0.0), float64 max amount (2.0)
# The bytes are named by their MD5 (crs:RGBTable / crs:Table_<MD5>) and stored as
# uint32 length + zlib stream, written in Adobe's base-85 alphabet.
# Matches Camera Raw's Create Profile for an sRGB LUT; cross-checked against two
# independent open-source implementations (RAWmakase, CUBE-to-XMP).

_B85 = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ.-:+=^!/*?`'|()[]{}@%$#"
_XMP_TABLE_SIZE = 33   # odd size: the grid formula has no rounding ambiguity


def _grid(n: int) -> np.ndarray:
    i = np.arange(n, dtype=np.int64)
    return ((i * 65535 + (n - 1) // 2) // (n - 1)).astype(np.int64)


def encode_rgb_table(lattice: np.ndarray, gamut: str = "clip", primaries: int = 0, gamma: int = 1) -> bytes:
    """lattice[b, g, r, channel] (0..1, .cube order) -> RGB-table bytes (sRGB).
    gamut "clip": colours outside sRGB are clipped before the lookup (Camera Raw's
    Create Profile default). "extend": the table acts on the clipped colour and the
    out-of-range part is added back afterwards (DNG SDK gamut extend), so
    saturated raw colours beyond sRGB keep their gradation; colours inside sRGB
    are unaffected."""
    import struct
    n = lattice.shape[0]
    rgb_outer = np.transpose(lattice, (2, 1, 0, 3))          # -> [r, g, b, c]
    vals = np.round(np.clip(rgb_outer, 0, 1) * 65535).astype(np.int64)
    g = _grid(n)
    nop = np.stack(np.meshgrid(g, g, g, indexing="ij"), axis=-1)  # [r,g,b] -> (gr,gg,gb)
    deltas = ((vals - nop) % 65536).astype("<u2")
    return (struct.pack("<4I", 1, 1, 3, n) + deltas.tobytes()
            + struct.pack("<3I", primaries, gamma, {"clip": 0, "extend": 1}[gamut]) + struct.pack("<2d", 0.0, 2.0))


def decode_rgb_table(data: bytes) -> np.ndarray:
    """RGB-table bytes -> lattice[b, g, r, channel]. Inverse of encode_rgb_table."""
    import struct
    kind, version, dims, n = struct.unpack("<4I", data[:16])
    if (kind, version, dims) != (1, 1, 3):
        raise ValueError(f"not a 3D RGB table (header {kind},{version},{dims})")
    end = 16 + n ** 3 * 6
    deltas = np.frombuffer(data[16:end], dtype="<u2").astype(np.int64).reshape(n, n, n, 3)
    g = _grid(n)
    nop = np.stack(np.meshgrid(g, g, g, indexing="ij"), axis=-1)
    rgb_outer = ((deltas + nop) % 65536) / 65535.0
    return np.transpose(rgb_outer, (2, 1, 0, 3)).astype(np.float32)


def b85_zlib_encode(data: bytes) -> str:
    import struct, zlib
    blob = struct.pack("<I", len(data)) + zlib.compress(data, 6)
    out = []
    for i in range(0, len(blob), 4):
        chunk = blob[i:i + 4]
        v = int.from_bytes(chunk + b"\0" * (4 - len(chunk)), "little")
        for _ in range(len(chunk) + 1):
            out.append(_B85[v % 85])
            v //= 85
    return "".join(out)


def b85_zlib_decode(text: str) -> bytes:
    import struct, zlib
    digits = [c for c in text if not c.isspace()]
    if len(digits) % 5 == 1:
        raise ValueError("truncated base-85 table")
    blob = bytearray()
    for i in range(0, len(digits), 5):
        chunk = digits[i:i + 5]
        v = sum(_B85.index(c) * 85 ** k for k, c in enumerate(chunk))
        blob += v.to_bytes(4, "little")[:len(chunk) - 1]
    size = struct.unpack("<I", bytes(blob[:4]))[0]
    data = zlib.decompress(bytes(blob[4:]))
    if len(data) != size:
        raise ValueError("table size mismatch")
    return data


def parse_cube(path: Path) -> tuple:
    """Read a 3D .cube -> (lattice[b, g, r, c], title)."""
    size, title, rows = None, None, []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        key = s.split()[0].upper()
        if key == "TITLE":
            title = s[5:].strip().strip('"')
        elif key == "LUT_3D_SIZE":
            size = int(s.split()[1])
        elif key == "LUT_1D_SIZE":
            sys.exit("ERROR: 1D .cube files are not supported.")
        elif key == "DOMAIN_MIN":
            if any(float(v) != 0 for v in s.split()[1:4]):
                sys.exit("ERROR: .cube domain must be 0..1 (as Camera Raw requires).")
        elif key == "DOMAIN_MAX":
            if any(float(v) != 1 for v in s.split()[1:4]):
                sys.exit("ERROR: .cube domain must be 0..1 (as Camera Raw requires).")
        elif key[0].isdigit() or key[0] in "-.":
            rows.append([float(v) for v in s.split()[:3]])
    if not size or len(rows) != size ** 3:
        sys.exit(f"ERROR: {path.name}: expected {size}^3 entries, found {len(rows)}.")
    return np.array(rows, np.float32).reshape(size, size, size, 3), title


def _xml_escape(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;"))


def write_xmp(path: Path, lattice: np.ndarray, name: str, group: str,
              description: str = "", settings: dict = None, gamut: str = "clip", copyright: str = "", primaries: int = 0, gamma: int = 1) -> str:
    """Write a Lightroom/Camera Raw creative profile. Returns the table MD5.
    settings: optional {crs attribute: value} develop settings kept in the look."""
    import hashlib
    if lattice.shape[0] != _XMP_TABLE_SIZE:
        lattice = resample(lattice, _XMP_TABLE_SIZE)
    table = encode_rgb_table(lattice, gamut, primaries, gamma)
    md5 = hashlib.md5(table).hexdigest().upper()
    text = b85_zlib_encode(table)
    uuid, extra = md5, ""
    if settings:
        for key, val in settings.items():
            if not re.fullmatch(r"[A-Za-z0-9]+", key):
                raise ValueError(f"bad setting name {key!r}")
            if isinstance(val, (int, float)) and not isinstance(val, bool):
                val = f"{val:g}"        # pass a string such as "+15" for signed sliders
            extra += f'\n   crs:{key}="{_xml_escape(str(val))}"'
        uuid = hashlib.md5(table + repr(sorted(settings.items())).encode()).hexdigest().upper()
    _tk = _TAG_SRGB if (primaries, gamma) == (0, 1) else __version__
    xmp = f"""<x:xmpmeta xmlns:x="adobe:ns:meta/" x:xmptk="hald_cube.py {_tk}">
 <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
  <rdf:Description rdf:about=""
    xmlns:crs="http://ns.adobe.com/camera-raw-settings/1.0/"
   crs:PresetType="Look"
   crs:Cluster=""
   crs:UUID="{uuid}"
   crs:SupportsAmount="True"
   crs:SupportsColor="True"
   crs:SupportsMonochrome="True"
   crs:SupportsHighDynamicRange="True"
   crs:SupportsNormalDynamicRange="True"
   crs:SupportsSceneReferred="True"
   crs:SupportsOutputReferred="True"
   crs:RequiresRGBTables="False"
   crs:CameraModelRestriction=""
   crs:Copyright="{_xml_escape(copyright)}"
   crs:ContactInfo=""
   crs:Version="14.3"
   crs:ProcessVersion="11.0"
   crs:ConvertToGrayscale="False"
   crs:RGBTable="{md5}"
   crs:Table_{md5}="{text}"{extra}
   crs:HasSettings="True">
   <crs:Name>
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{_xml_escape(name)}</rdf:li>
    </rdf:Alt>
   </crs:Name>
   <crs:Group>
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{_xml_escape(group)}</rdf:li>
    </rdf:Alt>
   </crs:Group>
   <crs:Description>
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{_xml_escape(description)}</rdf:li>
    </rdf:Alt>
   </crs:Description>
  </rdf:Description>
 </rdf:RDF>
</x:xmpmeta>
"""
    path.write_text(xmp, encoding="utf-8", newline="\n")
    return md5


def read_xmp_table(path: Path) -> np.ndarray:
    """Decode the RGB table embedded in a creative-profile .xmp -> lattice[b,g,r,c]."""
    import re
    text = path.read_text(encoding="utf-8")
    m = re.search(r'crs:RGBTable="([0-9A-Fa-f]{32})"', text)
    if not m:
        raise ValueError("no crs:RGBTable in file")
    t = re.search(r'crs:Table_' + m.group(1) + r'="([^"]*)"', text)
    if not t:
        raise ValueError("table attribute missing")
    return decode_rgb_table(b85_zlib_decode(t.group(1)))


# ---------------------------------------------------------------- commands

def cmd_make(args) -> None:
    out = Path(args.output)
    hald = make_hald(args.level)
    _write_tiff16(out, hald)
    side = hald.shape[0]
    print(f"Wrote {out}  ({side}x{side}, 16-bit, {args.level ** 2}^3 colours)")


def _cube_path(name: str) -> Path:
    out = Path(name)
    return out if out.suffix.lower() == ".cube" else out.with_name(out.name + ".cube")


def _identity_lattice(size: int) -> np.ndarray:
    g = np.linspace(0, 1, size, dtype=np.float32)
    b_, g_, r_ = np.meshgrid(g, g, g, indexing="ij")
    return np.stack([r_, g_, b_], axis=-1)


def cmd_cube(args) -> None:
    src = Path(args.input)
    out = _cube_path(args.output)
    if out.exists() and not args.force:
        sys.exit(f"ERROR: {out} already exists. Use a different name, or add --force to overwrite.")
    img = _read_image(src)
    lattice = hald_to_lattice(img)
    lattice = resample(lattice, args.size)
    title = args.title or out.stem
    write_cube(out, lattice, title)
    diff = np.abs(lattice - _identity_lattice(args.size))
    print(f"Wrote {out}  (LUT_3D_SIZE {args.size}, from {img.shape[0]}px HALD)")
    print(f"  Change from identity: mean {diff.mean():.4f}, max {diff.max():.4f}")
    if diff.max() < 0.002:
        print("  WARNING: this looks unprocessed - was the film rendering applied before export?")


def _xmp_path(name: str) -> Path:
    out = Path(name)
    return out if out.suffix.lower() == ".xmp" else out.with_name(out.name + ".xmp")


def cmd_xmp(args) -> None:
    src = Path(args.input)
    out = _xmp_path(args.output)
    if out.exists() and not args.force:
        sys.exit(f"ERROR: {out} already exists. Use a different name, or add --force to overwrite.")
    lattice, title = parse_cube(src)
    name = args.name or title or out.stem
    md5 = write_xmp(out, lattice, name, args.group, args.description or "")
    print(f'Wrote {out}  (profile "{name}" in group "{args.group}", table {md5[:8]}...)')


def cmd_selftest(_args) -> None:
    """Regression guard: identity HALD must convert to an identity LUT."""
    import tempfile
    failures = 0
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for level in (4, 8):
            tif = tmp / f"id{level}.tif"
            _write_tiff16(tif, make_hald(level))
            lattice = hald_to_lattice(_read_image(tif))
            for size in (lattice.shape[0], 17, 33):
                lut = resample(lattice, size)
                g = np.linspace(0, 1, size, dtype=np.float32)
                b_, g_, r_ = np.meshgrid(g, g, g, indexing="ij")
                expected = np.stack([r_, g_, b_], axis=-1)
                err = float(np.abs(lut - expected).max())
                ok = err < 2e-4
                failures += not ok
                print(f"  level {level}, size {size:>2}: max error {err:.2e}  {'PASS' if ok else 'FAIL'}")
            # .cube ordering check: first line black, second line steps red
            cube = tmp / "t.cube"
            write_cube(cube, resample(lattice, 17), "t")
            rows = [l for l in cube.read_text().splitlines()
                    if l and l[0].isdigit()]
            r1 = [float(v) for v in rows[1].split()]
            ok = r1[0] > 0 and r1[1] == 0 and r1[2] == 0
            failures += not ok
            print(f"  level {level}, .cube red-fastest order: {'PASS' if ok else 'FAIL'}")

        # 1.1.0: TIFF with a stale/mismatched shape tag (as some editors produce) reads cleanly
        import io, logging, tifffile
        stale = tmp / "stale.tif"
        data = np.round(make_hald(8) * 65535).astype(np.uint16)
        tifffile.imwrite(str(stale), data, photometric="rgb", metadata=None,
                         description='{"shape": [512, 512, 4]}')
        buf = io.StringIO()
        handler = logging.StreamHandler(buf)
        logging.getLogger("tifffile").addHandler(handler)
        try:
            got = _read_image(stale)
        finally:
            logging.getLogger("tifffile").removeHandler(handler)
        ok = got.shape == (512, 512, 3) and not buf.getvalue() and \
            float(np.abs(got - make_hald(8)).max()) < 1e-4
        failures += not ok
        print(f"  stale shape tag read silently and correctly: {'PASS' if ok else 'FAIL'}")

        # 1.1.0: make writes no tifffile JSON shape tag
        made = tmp / "made.tif"
        _write_tiff16(made, make_hald(4))
        with tifffile.TiffFile(str(made)) as tf:
            desc = tf.pages[0].description or ""
        ok = '"shape"' not in desc
        failures += not ok
        print(f"  make omits shape tag: {'PASS' if ok else 'FAIL'}")

        # 1.1.0: extension, overwrite guard, identity warning
        ok = (_cube_path("k25").name == "k25.cube"
              and _cube_path("k25.cube").name == "k25.cube"
              and _cube_path("k25.CUBE").name == "k25.CUBE")
        failures += not ok
        print(f"  .cube extension added when missing: {'PASS' if ok else 'FAIL'}")

        ns = argparse.Namespace(input=str(made), output=str(tmp / "dup"),
                                size=17, title=None, force=False)
        cmd_cube(ns)
        try:
            cmd_cube(ns)
            ok = False
        except SystemExit:
            ok = True
        ns.force = True
        cmd_cube(ns)
        failures += not ok
        print(f"  overwrite refused without --force: {'PASS' if ok else 'FAIL'}")

        # 1.2.0: Lightroom .xmp profiles
        import hashlib
        # (a) identity 17^3 must hash to the reference table name of an sRGB identity
        #     look as Camera Raw's Create Profile lays it out (RAWmakase corpus).
        ident17 = _identity_lattice(17)
        md5 = hashlib.md5(encode_rgb_table(ident17)).hexdigest().upper()
        ok = md5 == "D5536083C5B64084F45CB6FF124AA7E6"
        failures += not ok
        print(f"  xmp table layout matches reference identity hash: {'PASS' if ok else 'FAIL'}")
        # (b) channel orientation: out = (g, b, r); red in -> blue out
        swap = _identity_lattice(17)[..., [1, 2, 0]]
        back = decode_rgb_table(b85_zlib_decode(b85_zlib_encode(encode_rgb_table(swap))))
        ok = (np.allclose(back[0, 0, 16], [0, 0, 1], atol=1e-4)
              and np.allclose(back[0, 16, 0], [1, 0, 0], atol=1e-4)
              and float(np.abs(back - swap).max()) < 2e-5)
        failures += not ok
        print(f"  xmp encode/decode round trip and channel order: {'PASS' if ok else 'FAIL'}")
        # (c) .cube -> .xmp command end to end (resampled 17 -> 33), name from TITLE
        rng = np.random.default_rng(0)
        look = np.clip(_identity_lattice(17) * 0.9 + 0.05 + rng.normal(0, 0.01, (17, 17, 17, 3)), 0, 1)
        write_cube(tmp / "look.cube", look.astype(np.float32), "Self Test Look")
        cmd_xmp(argparse.Namespace(input=str(tmp / "look.cube"), output=str(tmp / "look"),
                                   name=None, group="Test", description=None, force=False))
        got = read_xmp_table(tmp / "look.xmp")
        text = (tmp / "look.xmp").read_text(encoding="utf-8")
        ok = (got.shape[0] == _XMP_TABLE_SIZE and "Self Test Look" in text
              and float(np.abs(got - resample(look, _XMP_TABLE_SIZE)).max()) < 2e-5)
        failures += not ok
        print(f"  .cube -> .xmp command end to end: {'PASS' if ok else 'FAIL'}")
    if failures:
        sys.exit(f"SELFTEST FAILED ({failures} check(s))")
    print("SELFTEST PASSED")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[1],
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="cmd", required=True)

    m = sub.add_parser("make", help="write an identity HALD CLUT (16-bit TIFF)")
    m.add_argument("output")
    m.add_argument("--level", type=int, default=8, choices=range(4, 17), metavar="4-16",
                   help="HALD level (default 8 = 512px, 64^3 colours; 12 = 1728px)")
    m.set_defaults(func=cmd_make)

    c = sub.add_parser("cube", help="convert a processed HALD into a .cube LUT")
    c.add_argument("input")
    c.add_argument("output")
    c.add_argument("--size", type=int, default=33,
                   help="LUT edge size in the .cube (default 33)")
    c.add_argument("--title", help="TITLE written into the .cube")
    c.add_argument("--force", action="store_true", help="overwrite an existing .cube")
    c.set_defaults(func=cmd_cube)

    x = sub.add_parser("xmp", help="convert a .cube into a Lightroom profile (.xmp)")
    x.add_argument("input")
    x.add_argument("output")
    x.add_argument("--name", help="profile name in Lightroom (default: .cube TITLE)")
    x.add_argument("--group", default="Film Emulation",
                   help='profile group in the Profile Browser (default "Film Emulation")')
    x.add_argument("--description", help="optional description")
    x.add_argument("--force", action="store_true", help="overwrite an existing .xmp")
    x.set_defaults(func=cmd_xmp)

    s = sub.add_parser("selftest", help="verify the round trip is lossless")
    s.set_defaults(func=cmd_selftest)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
