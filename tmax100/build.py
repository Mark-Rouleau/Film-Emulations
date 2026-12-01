#!/usr/bin/env python3
"""Build black-and-white film Look profiles (Lightroom / Camera Raw) from spectral data.

Everything here is computed from first principles plus the film sensitivity CSVs in data/:
  * CIE 1931 2-degree observer: Wyman, Sloan & Shirley (2013) analytic fit
  * Illuminant: Planck blackbody at 5003 K (approximately D50, ProPhoto's white)
  * Training set: synthetic smooth reflectance spectra (no third-party chart data)
  * Filters: parametric models defined in this file (generic yellow/red/green/blue)
No data from other film-emulation products is used.

Method: for each film+filter, fit linear weights w so that, over the training spectra,
film exposure  ~=  w . (linear ProPhoto RGB of the same spectrum).  Weights are normalized
so neutrals are unchanged (equivalent to applying the filter factor). The weights are baked
into a 3D RGBTable applied in ProPhoto primaries with sRGB-curve encoding.
"""
import csv, hashlib, json, os, sys, uuid
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import adobe_table as AT
import tone as TONE

VERSION = "0.18.0"
# Public wording (0.17.0, Mark): the film is named only to say what the profiles emulate ("Inspired by").
INSPIRED = "Inspired by Kodak T-MAX 100 film"
TM_NOTICE = ("Kodak and T-MAX are trademarks of their respective owners. This independent project is not "
             "affiliated with, sponsored or endorsed by Eastman Kodak Company or Kodak Alaris.")
COPYRIGHT = "(c) 2026 Mark Rouleau. Profiles licensed CC BY-NC 4.0"
HERE = os.path.dirname(os.path.abspath(__file__))
WL = np.arange(380, 731, 5, dtype=float)

# ---------------------------------------------------------------- colorimetry
def _g(x, mu, s1, s2):
    s = np.where(x < mu, s1, s2)
    return np.exp(-0.5 * ((x - mu) / s) ** 2)

def cmfs(wl):
    x = 1.056 * _g(wl, 599.8, 37.9, 31.0) + 0.362 * _g(wl, 442.0, 16.0, 26.7) - 0.065 * _g(wl, 501.1, 20.4, 26.2)
    y = 0.821 * _g(wl, 568.8, 46.9, 40.5) + 0.286 * _g(wl, 530.9, 16.3, 31.1)
    z = 1.217 * _g(wl, 437.0, 11.8, 36.0) + 0.681 * _g(wl, 459.0, 26.0, 13.8)
    return np.stack([x, y, z], 1)

def planck(wl, T):
    l = wl * 1e-9
    return 1.0 / (l ** 5 * (np.exp(1.4388e-2 / (l * T)) - 1.0))

PROPHOTO_TO_XYZ = np.array([[0.7976749, 0.1351917, 0.0313534],
                            [0.2880402, 0.7118741, 0.0000857],
                            [0.0,       0.0,       0.8252100]])
XYZ_TO_PROPHOTO = np.linalg.inv(PROPHOTO_TO_XYZ)

ILLUM = planck(WL, 5003.0)
CMF = cmfs(WL)

def spectra_to_prophoto(refl):
    """refl: (N, len(WL)) reflectances -> (N,3) linear ProPhoto, white -> (1,1,1)."""
    xyz = (refl * ILLUM) @ CMF
    rgb = xyz @ XYZ_TO_PROPHOTO.T
    white = (ILLUM @ CMF) @ XYZ_TO_PROPHOTO.T
    return rgb / white

# ---------------------------------------------------------------- data
def load_film(name):
    wl, v = [], []
    with open(os.path.join(HERE, "data", f"film_{name}.csv")) as f:
        for row in csv.reader(l for l in f if not l.startswith("#")):
            if row[0] == "wavelength_nm":
                continue
            wl.append(float(row[0])); v.append(float(row[1]))
    return 10 ** np.interp(WL, wl, v)

def _lp(c, w):   # long-pass logistic
    return 1 / (1 + np.exp(-(WL - c) / w))

def _sp(c, w):   # short-pass logistic
    return 1 / (1 + np.exp((WL - c) / w))

# Generic parametric filter models (own definitions). One shape parameter per filter was solved so
# that, on the digitized T-MAX 100 curve, the filter factor matches Kodak's published daylight factor
# (F-4016): red 8x (3 stops) -> 50% cut-on 598 nm; green 6x -> band 489-581 nm; blue 8x -> band
# 415-475 nm. Yellow is held at a realistic 465 nm cut-on (~0.9 stop) rather than forced to Kodak's
# rounded 1.5x, which would need an implausible ~428 nm cut-on.
KODAK_FACTOR_STOPS = {"yellow": 0.585, "red": 3.0, "green": 2.585, "blue": 3.0}
FILTERS = {
    # name: (transmission model, description)
    "none":   (np.ones_like(WL), "No filter"),
    "yellow": (0.002 + 0.918 * _lp(465, 10), "Yellow long-pass, 50% at 465 nm"),
    "red":    (0.001 + 0.899 * _lp(598.2, 6), "Red long-pass, 50% at 598 nm"),
    "green":  (0.002 + 0.55 * _lp(535 - 46.3, 9) * _sp(535 + 46.3, 11), "Green band-pass, ~489-581 nm"),
    "blue":   (0.002 + 0.50 * _lp(445 - 29.6, 8) * _sp(445 + 29.6, 10), "Blue band-pass, ~415-475 nm"),
}

# ---------------------------------------------------------------- training set
def training_spectra(n=4000, seed=7):
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        k = rng.integers(1, 4)
        s = np.full_like(WL, rng.uniform(0.02, 0.25))
        for _ in range(k):
            kind = rng.integers(0, 3)
            a = rng.uniform(0.1, 0.8)
            if kind == 0:     # bump
                s += a * np.exp(-0.5 * ((WL - rng.uniform(400, 700)) / rng.uniform(15, 70)) ** 2)
            elif kind == 1:   # rising edge (reds, yellows)
                s += a / (1 + np.exp(-(WL - rng.uniform(450, 650)) / rng.uniform(5, 30)))
            else:             # falling edge (blues)
                s += a / (1 + np.exp((WL - rng.uniform(420, 560)) / rng.uniform(5, 30)))
        out.append(np.clip(s, 0.005, 0.98))
    return np.array(out)

TRAIN = training_spectra()
TRAIN_RGB = spectra_to_prophoto(TRAIN)

def fit(film, filt):
    sens = film * filt * ILLUM
    white = sens.sum()
    resp = (TRAIN * sens).sum(1) / white                  # film exposure, white = 1
    w, *_ = np.linalg.lstsq(TRAIN_RGB, resp, rcond=None)
    pred = TRAIN_RGB @ w
    r2 = 1 - ((resp - pred) ** 2).sum() / ((resp - resp.mean()) ** 2).sum()
    w = w / w.sum()                                       # neutrals unchanged
    factor_stops = float(np.log2((film * ILLUM).sum() / white))
    return w, float(r2), factor_stops

# ---------------------------------------------------------------- LUT
def srgb_decode(v):
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)

def srgb_encode(v):
    v = np.clip(v, 0, 1)
    return np.where(v <= 0.0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - 0.055)

PRIMARIES_PROPHOTO, GAMMA_SRGB, GAMUT_CLIP = 2, 1, 0
DIV = 33

def make_samples(w, tone_fn=None):
    tone_fn = tone_fn or TONE.tone
    g = np.linspace(0, 1, DIV)
    R, G, B = np.meshgrid(g, g, g, indexing="ij")          # r outer, b inner
    lin = np.stack([srgb_decode(R), srgb_decode(G), srgb_decode(B)], -1).reshape(-1, 3)
    gray = tone_fn(srgb_encode(np.maximum(lin @ w, 0.0)))     # spectral mix, then film+paper tone
    v = np.round(gray * 65535).astype(int)
    return [(int(a), int(a), int(a)) for a in v]

# ---------------------------------------------------------------- XMP
def xml_esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")

def write_xmp(path, name, group, desc, copyright_, binary, uuid_key=None):
    enc = AT.encode(binary)
    fid = hashlib.md5(binary).hexdigest().upper()
    # UUID is tied to a stable key (the original name), so renamed profiles stay the same profile in Lightroom
    pid = uuid.uuid5(uuid.NAMESPACE_URL, "tmax-profile:" + (uuid_key or name)).hex.upper()
    xmp = f'''<x:xmpmeta xmlns:x="adobe:ns:meta/" x:xmptk="Adobe XMP Core 7.0-c000 1.000000, 0000/00/00-00:00:00        ">
 <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
  <rdf:Description rdf:about=""
    xmlns:crs="http://ns.adobe.com/camera-raw-settings/1.0/"
   crs:PresetType="Look"
   crs:Cluster=""
   crs:UUID="{pid}"
   crs:SupportsAmount="True"
   crs:SupportsColor="True"
   crs:SupportsMonochrome="True"
   crs:SupportsHighDynamicRange="True"
   crs:SupportsNormalDynamicRange="True"
   crs:SupportsSceneReferred="True"
   crs:SupportsOutputReferred="True"
   crs:CameraModelRestriction=""
   crs:Copyright="{xml_esc(copyright_)}"
   crs:ContactInfo=""
   crs:Version="14.0"
   crs:ProcessVersion="11.0"
   crs:ConvertToGrayscale="False"
   crs:RGBTable="{fid}"
   crs:Table_{fid}="{xml_esc(enc)}"
   crs:HasSettings="True">
   <crs:Name>
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{xml_esc(name)}</rdf:li>
    </rdf:Alt>
   </crs:Name>
   <crs:ShortName>
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{xml_esc(name)}</rdf:li>
    </rdf:Alt>
   </crs:ShortName>
   <crs:SortName>
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{xml_esc(name)}</rdf:li>
    </rdf:Alt>
   </crs:SortName>
   <crs:Group>
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{xml_esc(group)}</rdf:li>
    </rdf:Alt>
   </crs:Group>
   <crs:Description>
    <rdf:Alt>
     <rdf:li xml:lang="x-default">{xml_esc(desc)}</rdf:li>
    </rdf:Alt>
   </crs:Description>
  </rdf:Description>
 </rdf:RDF>
</x:xmpmeta>
'''
    with open(path, "w", newline="\n") as f:
        f.write(xmp)

FILMS = {"tmax100": "TMax 100"}   # T-MAX 400 would need Kodak F-4043 data (placeholder file removed 2026-11-26)
LABELS = {"none": "", "yellow": " Yellow", "red": " Red", "green": " Green", "blue": " Blue"}
# Development variants: Kodak F-4016 small-tank times at 20 C. (key, name suffix, curve, EI, group, text)
# The D-76 / EI 100 set keeps the v0.3.0 names, so Lightroom sees the same profiles.
# Tuple: (file key, legacy name suffix [UUID key, v0.3/v0.4 names], display label, curve, EI, group, text)
# Display names are built to sort correctly in Lightroom's alphabetical Profile Browser:
#   TMax100 <dev> Normal < Pushed < Soft; within each, unfiltered first, then filters A-Z.
DEVS = [
    ("d76-ei100", "", "D76 Normal", "tmax100_d76_6p5min.csv", 100, "TMax 100 Normal", "D-76 6.5 min, EI 100"),
    ("d76-ei400", " EI400", "D76 Pushed", "tmax100_d76_8p25min.csv", 400, "TMax 100 Pushed", "D-76 8.25 min, EI 400 / push +2"),
    # 0.18.0: "Push+2" renamed "Pushed" (Mark, 2026-12-01), the only push left; UUID unchanged (legacy key " EI400")
    ("d76-soft", " Soft", "D76 Soft", "tmax100_d76_6p5min.csv", 100, "TMax 100 Soft", "D-76 6.5 min, EI 100, printed on grade-1 paper"),
]
# 0.16.0: one profile group per development (Mark). Soft = Normal negative printed on a softer grade-1 paper
# (same paper model, ISO range 1.30 vs 1.10): opens shadows/lower midtones, calms highlights, mid gray unchanged.
# EI 64 / EI 50 were rejected: on T-MAX's straight-line curve they differ from Normal by only 1-3 levels.
PAPER_BY_DEV = {"d76-soft": TONE.GRADE1_ISO_RANGE}

def tone_for(dkey, curve, ei):
    return TONE.Tone(curve, ei, PAPER_BY_DEV.get(dkey))
# Retired in 0.10.0 (Mark, 2026-11-09: indistinguishable from the D-76 profiles in use) and 0.18.0 (Push+1,
# Mark 2026-12-01: Kodak keeps the EI 100 time, so it is the Normal negative one stop under, printed normally;
# at most 3.7 levels from Normal). Kept for the record, the grain fit (see grain.py) and the regression suite,
# which checks they are no longer shipped.
RETIRED_DEVS = [
    ("d76-ei200", " EI200", "D76 Push+1", "tmax100_d76_6p5min.csv", 200, "TMax 100 Push+1", "D-76 6.5 min, EI 200 / push +1 (Kodak: same time as EI 100)"),
    ("tmd-ei100", " TMaxDev", "TMDev Normal", "tmax100_tmaxdev_7p5min.csv", 100, "TMax 100 T-MAX Dev", "T-MAX Developer 1:4 7.5 min, EI 100"),
    ("tmd-ei400", " EI400 TMaxDev", "TMDev Push+2", "tmax100_tmaxdev_12p25min.csv", 400, "TMax 100 T-MAX Dev", "T-MAX Developer 1:4 12.25 min, EI 400 / push +2"),
]
FILTER_LABELS = {"none": "", "yellow": " Yellow", "red": " Red", "green": " Green", "blue": " Blue"}
FILM_SHORT = {"tmax100": "TMax100"}

def main():
    out = os.path.join(HERE, "profiles"); os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.endswith(".xmp"): os.remove(os.path.join(out, f))
    report = {"version": VERSION, "profiles": []}
    for fk, fname in FILMS.items():
        film = load_film(fk)
        fits = {filt: fit(film, trans) for filt, (trans, _) in FILTERS.items()}
        for dkey, dsuffix, dlabel, curve, ei, group, dtext in DEVS:
            tone_fn = tone_for(dkey, curve, ei)
            for filt, (trans, fdesc) in FILTERS.items():
                w, r2, stops = fits[filt]
                legacy = f"{fname}{dsuffix}{LABELS[filt]}"
                name = f"{FILM_SHORT[fk]} {dlabel}{FILTER_LABELS[filt]}"
                assert len(name) <= 30, name
                binary = AT.build_binary(make_samples(w, tone_fn), DIV, PRIMARIES_PROPHOTO, GAMMA_SRGB,
                                         GAMUT_CLIP, 0.0, 2.0)
                fn = f"{fk}_{dkey}_{filt}.xmp"
                desc = (f"{INSPIRED}. {dtext}. {fdesc}. Spectral B&W + film/paper tone v{VERSION}; weights R {w[0]:.3f} "
                        f"G {w[1]:.3f} B {w[2]:.3f}; filter factor {stops:.2f} stops.")
                write_xmp(os.path.join(out, fn), name, group, desc, COPYRIGHT, binary, uuid_key=legacy)
                report["profiles"].append(dict(file=fn, name=name, legacy_name=legacy, group=group, dev=dkey, curve=curve, ei=ei,
                                               paper=PAPER_BY_DEV.get(dkey), filter=filt,
                                               weights=[round(x, 4) for x in w], fit_r2=round(r2, 4),
                                               filter_factor_stops=round(stops, 2)))
                print(f"{name:30s} w=({w[0]:+.3f},{w[1]:+.3f},{w[2]:+.3f})  factor={stops:.2f} stops")
    with open(os.path.join(HERE, "build_report.json"), "w") as f:
        json.dump(report, f, indent=1)

if __name__ == "__main__":
    main()
