"""Encode/decode Adobe Camera Raw RGBTable payloads (crs:Table_<id>).
Format notes cross-checked against the MIT-licensed mini-film decoder.
Original implementation."""
import struct, zlib, hashlib

ALPHA = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ.-:+=^!/*?`'|()[]{}@%$#"
DIG = {c: i for i, c in enumerate(ALPHA)}

def b85_decode(s):
    out = bytearray(); phase = 0; val = 0
    for ch in s:
        if ch not in DIG: continue
        val += DIG[ch] * 85 ** phase; phase += 1
        if phase == 5:
            out += struct.pack('<I', val & 0xFFFFFFFF); phase = 0; val = 0
    if phase > 1:
        out += struct.pack('<I', val)[:phase - 1]
    return bytes(out)

def b85_encode(b):
    out = []
    for i in range(0, len(b), 4):
        chunk = b[i:i + 4]; n = len(chunk)
        val = struct.unpack('<I', chunk + b'\0' * (4 - n))[0]
        digits = []
        for _ in range(5):
            digits.append(ALPHA[val % 85]); val //= 85
        out.append(''.join(digits[:5 if n == 4 else n + 1]))
    return ''.join(out)

def nop(div):
    return [(i * 0xFFFF + (div >> 1)) // (div - 1) for i in range(div)]

def build_binary(samples, div, primaries, gamma, gamut, min_amt, max_amt, flags=None):
    """samples: list of (r,g,b) uint16, ordered r outer, g, b inner."""
    hdr = struct.pack('<4I', 1, 1, 3, div)
    n = nop(div); body = bytearray(); k = 0
    for ri in range(div):
        for gi in range(div):
            for bi in range(div):
                r, g, b = samples[k]; k += 1
                body += struct.pack('<3H', (r - n[ri]) & 0xFFFF, (g - n[gi]) & 0xFFFF, (b - n[bi]) & 0xFFFF)
    tail = struct.pack('<3I2d', primaries, gamma, gamut, min_amt, max_amt)
    if flags is not None:
        tail += struct.pack('<I', flags)
    return hdr + bytes(body) + tail

def encode(binary):
    payload = struct.pack('<I', len(binary)) + zlib.compress(binary, 9)
    return b85_encode(payload)

def decode(s):
    c = b85_decode(s); L = struct.unpack('<I', c[:4])[0]
    d = zlib.decompress(c[4:]); assert len(d) == L, (len(d), L)
    return d

def parse(d):
    t, v, dims, div = struct.unpack_from('<4I', d, 0); off = 16
    n = nop(div); cnt = div ** 3 if dims == 3 else div; samples = []
    if dims == 3:
        for ri in range(div):
            for gi in range(div):
                for bi in range(div):
                    r, g, b = struct.unpack_from('<3H', d, off); off += 6
                    samples.append(((r + n[ri]) & 0xFFFF, (g + n[gi]) & 0xFFFF, (b + n[bi]) & 0xFFFF))
    prim, gam, gamut = struct.unpack_from('<3I', d, off); off += 12
    mn, mx = struct.unpack_from('<2d', d, off); off += 16
    flags = struct.unpack_from('<I', d, off)[0] if len(d) - off >= 4 else None
    return dict(type=t, version=v, dims=dims, div=div, samples=samples, primaries=prim,
                gamma=gam, gamut=gamut, min_amount=mn, max_amount=mx, flags=flags, trailing=len(d) - off)
