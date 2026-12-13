#!/usr/bin/env python3
"""fit_film_sharpness.py - fit Lightroom sharpening / Texture to Gold 200's MTF, as Kodachrome 2.3 and T-MAX 1.1 did.

Development tool (build.py does not use it). Prints the fit; writes nothing.
  Film:   data/farbwelt200_mtf.csv - Kodak 0087/00 "Farbwelt Film" (May 2000), KODAK FARBWELT 200 Klassik (Gold 200 for the
          German market), daylight, C-41, diffuse visual; digitized from the PDF's vector path (one cubic Bezier, axes from
          the gridlines). The axis reads "Linien/mm", taken as cycles/mm (same chart as Kodak's English sheets).
  Target: film MTF / modeled sensor, the 35 mm frame across the file width; sensor = pixel aperture sinc x demosaic Gaussian
          (sigma 0.35 px), x |cos(pi f)| with an anti-aliasing (AA) filter; periods >= 3.3 px inside the chart's range.
  Lightroom: measured on T-MAX's exports (../tmax100/grain/acutance_measured.npy): Texture +50 and Sharpening 50 / 1.0 / 25.
          Global Sharpening S / 1.0 / 25 = S / 50 of Sharpening 50's boost (default raw 40 = 0.8x, as Kodachrome measured);
          Texture linear in amount and multiplied with the sharpening response.
  Cases:  12 / 14.6 / 24 / 42 MP, with and without AA. Error = rms of the log ratio, shown as a factor.
  Print:  the MTF is the negative's; the profiles are prints. No data exist for the print stage (Kodak's paper sheets
          give no MTF), so it is MODELED: an enlarging lens at f/8, diffraction-limited at 550 nm, times a Gaussian for
          aberrations, focus, film flatness and paper, scaled to a total of 0.85 / 0.70 / 0.55 at 40 c/mm film side
          (excellent enlarger / good / minilab). The negative alone is the upper bound.
  Result: negative only, best by worst case Sharpening 6 + Texture +46; with the print stage Sharpening 0 + Texture
          +35 (excellent) to +10-30 (good). Shipped (Gold 200 1.1, Mark 2026-12-12: "+30 I think is more believable",
          after test presets at S6 / T+46 and S0 / T+30): Sharpening 0 / 1.0 / 25 + Texture +30.

  120:   (1.1) a 6x6 negative's 56 mm side across the file width (FRAME_MM["120"]); run with --120-aa for the fit of
          120 negatives on cameras with an AA filter, the one case where the shipped setting does worse than Lightroom's
          default (good enlarger: worst x1.33 vs 1.23). Best there: SHIPPED_120_AA (Gold 200 1.2, G200 Film Sharpness 120 AA).

Revision history
  1.0  2026-12-12  first version (Gold 200 1.1, G200 Film Sharpness).
  1.1  2026-12-13  frame size per format (target(..., frame_mm)); 120 with an AA filter (--120-aa); SHIPPED_120_AA.
                   1.0 kept as old/tools/fit_film_sharpness_1.0.py. 35 mm results unchanged.
"""
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
WIDTH = {12: 4240, 14.6: 4672, 24: 6000, 42: 7952}
CASES = [(mp, aa) for mp in (12, 14.6, 24, 42) for aa in (False, True)]

film = np.loadtxt(os.path.join(ROOT, "data", "farbwelt200_mtf.csv"), delimiter=",", comments="#")
FC, FM = film[:, 0], film[:, 1] / 100
G = os.path.join(ROOT, "..", "tmax100", "grain")
A = np.load(os.path.join(G, "acutance_measured.npy"), allow_pickle=True).item()
CPP = np.array(json.load(open(os.path.join(G, "acutance_target.json")))["cycles_per_px"])
O = np.asarray(A["orig"])
TEX50 = np.asarray(A["acutance_target-2.tif"]) / O     # Texture +50
SH50 = np.asarray(A["acutance_target-3.tif"]) / O      # Sharpening 50 / 1.0 / 25
PM = 1 / CPP

def li(P, Pk, vk):
    o = np.argsort(Pk)
    return np.interp(np.log(P), np.log(Pk[o]), vk[o])

def lightroom(P, S, T):
    return (1 + (li(P, PM, SH50) - 1) * S / 50) * (1 + T / 50 * (li(P, PM, TEX50) - 1))

def sensor(P, aa):
    f = 1 / P
    s = np.sinc(f) * np.exp(-2 * np.pi ** 2 * 0.35 ** 2 * f ** 2)
    return s * np.abs(np.cos(np.pi * f)) if aa else s

FRAME_MM = {"35mm": 36.0, "120": 56.0}       # 1.1: long side across the file width

def target(mp, aa, frame_mm=36.0):
    P = np.exp(np.linspace(np.log(3.3), np.log(200), 60))
    f = WIDTH[mp] / frame_mm / P
    ok = (f >= FC.min()) & (f <= FC.max())
    P, f = P[ok], f[ok]
    return P, np.exp(np.interp(np.log(f), np.log(FC), np.log(FM))) / sensor(P, aa)

LAMBDA_MM = 0.00055
def print_stage(f, m40, N=8):
    """Modeled enlarger + paper MTF at film-side frequency f (c/mm): diffraction at f/N x Gaussian, total m40 at 40 c/mm."""
    def diff(f):
        x = np.clip(f * LAMBDA_MM * N, 0, 1)
        return 2 / np.pi * (np.arccos(x) - x * np.sqrt(1 - x ** 2))
    g = -np.log(m40 / diff(40.0)) / 40 ** 2
    return diff(f) * np.exp(-g * f ** 2)

PRINTS = {"negative only": None, "excellent enlarger (0.85 at 40 c/mm)": 0.85, "good enlarger (0.70)": 0.70,
          "minilab / average (0.55)": 0.55}
SHIPPED = (0, 30)                            # Gold 200 1.1: Sharpening 0 / 1.0 / 25, Texture +30
SHIPPED_120_AA = (30, 28)                    # Gold 200 1.2: G200 Film Sharpness 120 AA (best by worst case, good enlarger)
CASES_120_AA = [(mp, True) for mp in (12, 14.6, 24, 42)]

def targets(m40, fmt="35mm", cases=None):
    out = {}
    for c in (cases or CASES):
        P, tg = target(*c, FRAME_MM[fmt])
        out[c] = (P, tg * (print_stage(WIDTH[c[0]] / FRAME_MM[fmt] / P, m40) if m40 else 1))
    return out

def err(TG, c, S, T):
    P, tg = TG[c]
    return float(np.exp(np.sqrt(np.mean(np.log(lightroom(P, S, T) / tg) ** 2))))

def row(TG, label, S, T):
    e = [err(TG, c, S, T) for c in CASES]
    print(f"  {label:44s} worst x{max(e):.3f} mean x{np.mean(e):.3f} | " +
          " ".join(f"{c[0]}{'AA' if c[1] else ''} {x:.3f}" for c, x in zip(CASES, e)))
    return e

def row_cases(TG, cases, label, S, T):
    e = [err(TG, c, S, T) for c in cases]
    print(f"  {label:44s} worst x{max(e):.3f} mean x{np.mean(e):.3f} | " +
          " ".join(f"{c[0]}{'AA' if c[1] else ''} {x:.3f}" for c, x in zip(cases, e)))
    return e

if __name__ == "__main__" and "--120-aa" in sys.argv:          # 1.1
    grid = [(S, T) for S in range(0, 41) for T in range(0, 71)]
    for label, m40 in PRINTS.items():
        TG = targets(m40, "120", CASES_120_AA)
        print(label, "- 120 (6x6), cameras with an AA filter")
        worst = min(grid, key=lambda st: max(err(TG, c, *st) for c in CASES_120_AA))
        row_cases(TG, CASES_120_AA, "Lightroom default (Sharpening 40, Texture 0)", 40, 0)
        row_cases(TG, CASES_120_AA, f"shipped 35 mm: Sharpening {SHIPPED[0]}, Texture +{SHIPPED[1]}", *SHIPPED)
        row_cases(TG, CASES_120_AA, f"best by worst case: Sharpening {worst[0]}, Texture +{worst[1]}", *worst)
        row_cases(TG, CASES_120_AA, f"shipped 120 AA: Sharpening {SHIPPED_120_AA[0]}, Texture +{SHIPPED_120_AA[1]}", *SHIPPED_120_AA)
elif __name__ == "__main__":
    grid = [(S, T) for S in range(0, 41) for T in range(0, 71)]
    for label, m40 in PRINTS.items():
        TG = targets(m40)
        print(label)
        worst = min(grid, key=lambda st: max(err(TG, c, *st) for c in CASES))
        row(TG, "Lightroom default (Sharpening 40, Texture 0)", 40, 0)
        row(TG, f"best by worst case: Sharpening {worst[0]}, Texture +{worst[1]}", *worst)
        row(TG, f"shipped: Sharpening {SHIPPED[0]}, Texture +{SHIPPED[1]}", *SHIPPED)
        P, tg = TG[(24, False)]
        print("  24 MP no AA, period px: target / shipped / default: " +
              "  ".join(f"{p:.1f}: {t:.2f}/{lightroom(p, *SHIPPED):.2f}/{lightroom(p, 40, 0):.2f}" for p, t in zip(P[::8], tg[::8])))
