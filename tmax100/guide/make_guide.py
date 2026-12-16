#!/usr/bin/env python3
"""make_guide.py 1.16.1 (2026-12-16: reproducible build - reportlab's invariant mode (fixed creation date and document ID), so
test_repo.py can rebuild the guide and compare it byte for byte, as Gold 200 and TC do; GUIDE_VERSION stays 1.16 because the
text is unchanged; 1.16 kept as old/make_guide_1_16.py). 1.16 (2026-12-13, T-MAX 1.3: a "Recipes" section with the 12 one-click recipes; quick start steps 2 and 6 name them; 1.15 kept as old/make_guide_1_15.py). 1.15 (2026-12-13: preset names normalized across films - TMax100 Film Sharpness (AA cameras; was Acutance, now with the default sharpening) and TMax100 Film Sharpness No-AA (was No-AA Sharpening, now with Texture +15), preset files TMax100_<Name>.xmp, the "Fill flash" mask; quick start step 6, the section now "Film sharpness", the upgrade note, sources and tips; 1.14 kept as old/make_guide_1_14.py). 1.14 (2026-12-12: TMax100 No-AA Sharpening - acutance section rewritten around Kodak's MTF vs the sensor, quick start step 6, Reset, sources and tips; 1.13 kept as old/make_guide_1_13.py). 1.13 (2026-12-05: TMax100 Fill Flash - a bullet in "Edge burn, fill flash and reset" and the mask tip; grain presets per format, TMax100 Grain 35mm / 120 (were 12MP / 24MP / 42MP); quick start reordered (Mark): exposure first with the Exposure slider only, other tone sliders at zero, then white balance (new step), then the profile; 1.12 kept as old/make_guide_1_12.py). 1.12 (2026-12-01: Push+1 retired; LUTs in sRGB, Display P3 and ProPhoto with the host-app warning). 1.8 (2026-11-11: Soft profiles, one group per development). 1.7 (2026-11-11: edge burn, reset). 1.6 (2026-11-11: one preset group). 1.5 (2026-11-10: LUTs now in the main zip). 1.4 (2026-11-10: .cube LUTs). 1.3 (2026-11-09: single install zip, acutance preset). 1.2 (2026-11-09: grain tiers by file size). 1.1 (2026-11-09: T-MAX Developer profiles retired). 1.0 (2026-11-09) - builds TMax100_for_Lightroom_Guide.pdf from the project's own data.

Figures are drawn from data/ and the build modules (no third-party images). Revision history lives in
the project CHANGELOG.md; bump GUIDE_VERSION with every content change.
"""
import json, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import build as B, tone as T, grain as G                      # noqa: E402

from reportlab import rl_config
rl_config.invariant = 1                                   # 1.16.1: reproducible PDF (fixed dates and IDs)
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image,
                                KeepTogether, ListFlowable, ListItem)

GUIDE_VERSION = "1.16"
RELEASE = B.VERSION
DATE = "December 13, 2026"
OUT = os.path.join(HERE, "TMax100_for_Lightroom_Guide.pdf")
FIG = os.path.join(HERE, "fig"); os.makedirs(FIG, exist_ok=True)

# ------------------------------------------------------------------ fonts & styles
FD = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("Sans", FD + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("Sans-Bold", FD + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Sans-Oblique", FD + "DejaVuSans-Oblique.ttf"))
pdfmetrics.registerFont(TTFont("Serif-Bold", FD + "DejaVuSerif-Bold.ttf"))
from reportlab.lib.fonts import addMapping
addMapping("Sans", 0, 0, "Sans"); addMapping("Sans", 1, 0, "Sans-Bold"); addMapping("Sans", 0, 1, "Sans-Oblique")
addMapping("Sans", 1, 1, "Sans-Bold")

INK = colors.HexColor("#1d1d1f"); MUTED = colors.HexColor("#5a5a60"); RULE = colors.HexColor("#c9c9cf")
BAND = colors.HexColor("#f1f1f3")
S = {
    "title": ParagraphStyle("title", fontName="Serif-Bold", fontSize=24, leading=28, textColor=INK, spaceAfter=4),
    "sub": ParagraphStyle("sub", fontName="Sans", fontSize=10.5, leading=14, textColor=MUTED, spaceAfter=14),
    "h1": ParagraphStyle("h1", fontName="Serif-Bold", fontSize=14.5, leading=18, textColor=INK, spaceBefore=12, spaceAfter=5, keepWithNext=1),
    "h2": ParagraphStyle("h2", fontName="Sans-Bold", fontSize=10.5, leading=14, textColor=INK, spaceBefore=8, spaceAfter=3, keepWithNext=1),
    "body": ParagraphStyle("body", fontName="Sans", fontSize=9.3, leading=13.2, textColor=INK, spaceAfter=5, alignment=TA_LEFT),
    "small": ParagraphStyle("small", fontName="Sans", fontSize=8, leading=10.6, textColor=MUTED, spaceAfter=3),
    "cell": ParagraphStyle("cell", fontName="Sans", fontSize=8.3, leading=10.8, textColor=INK),
    "cellb": ParagraphStyle("cellb", fontName="Sans-Bold", fontSize=8.3, leading=10.8, textColor=INK),
    "cap": ParagraphStyle("cap", fontName="Sans-Oblique", fontSize=7.8, leading=10.2, textColor=MUTED, spaceAfter=8),
}
P = lambda t, s="body": Paragraph(t, S[s])

def table(rows, widths, header=True):
    data = [[P(c, "cellb" if (header and i == 0) else "cell") if isinstance(c, str) else c for c in r]
            for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.4, RULE),
          ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
          ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4)]
    if header:
        st += [("BACKGROUND", (0, 0), (-1, 0), BAND), ("LINEBELOW", (0, 0), (-1, 0), 0.8, INK)]
    t.setStyle(TableStyle(st))
    return t

def bullets(items):
    return ListFlowable([ListItem(P(i), leftIndent=10, value="•") for i in items], bulletType="bullet",
                        start="•", leftIndent=10, bulletFontName="Sans", bulletFontSize=8)

# ------------------------------------------------------------------ figures (from project data)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.linewidth": 0.6, "xtick.major.width": 0.6,
                     "ytick.major.width": 0.6, "axes.edgecolor": "#444", "axes.labelcolor": "#222"})
FILTER_COL = {"yellow": "#c9a400", "red": "#c0392b", "green": "#2e8b57", "blue": "#2c5fa8"}

def fig_spectral():
    film = B.load_film("tmax100"); wl = B.WL
    fig, ax = plt.subplots(figsize=(3.6, 2.45), dpi=300)
    ax.plot(wl, film / film.max(), color="#111", lw=1.6, label="T-MAX 100 sensitivity")
    for k, c in FILTER_COL.items():
        ax.plot(wl, B.FILTERS[k][0], color=c, lw=1.0, ls="--", label=k.capitalize() + " filter")
    ax.set_xlim(380, 720); ax.set_ylim(0, 1.05)
    ax.set_xlabel("Wavelength (nm)"); ax.set_ylabel("Relative value")
    ax.legend(frameon=False, fontsize=6.2, loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=3,
              handlelength=2.0, columnspacing=1.0)
    fig.tight_layout(pad=0.3); p = os.path.join(FIG, "spectral.png"); fig.savefig(p); plt.close(fig); return p

def fig_tone():
    fig, ax = plt.subplots(figsize=(3.35, 2.15), dpi=300)
    v = np.linspace(0, 1, 256)
    ax.plot(v * 255, v * 255, color="#aaa", lw=0.8, ls=":", label="Adobe Standard (unchanged)")
    styles = {"d76-ei100": ("#111", "-"), "d76-ei200": ("#555", "-"), "d76-ei400": ("#111", "--"),
              "d76-soft": ("#999", "-")}
    for dkey, _, label, curve, ei, _, _ in B.DEVS:
        c, ls = styles[dkey]
        ax.plot(v * 255, B.tone_for(dkey, curve, ei)(v) * 255, color=c, ls=ls, lw=1.1, label=label)
    ax.set_xlim(0, 255); ax.set_ylim(0, 255); ax.set_xticks([0, 64, 128, 192, 255]); ax.set_yticks([0, 64, 128, 192, 255])
    ax.set_xlabel("Lightroom brightness in (0-255)"); ax.set_ylabel("Print brightness out (0-255)")
    ax.legend(frameon=False, fontsize=6.0, loc="upper left", handlelength=2.2)
    fig.tight_layout(pad=0.3); p = os.path.join(FIG, "tone.png"); fig.savefig(p); plt.close(fig); return p

def fig_grain():
    rep = [r for r in json.load(open(os.path.join(ROOT, "grain_report.json"))) if r["tier"] == "35mm"][0]   # 1.13: the 35mm preset (= the former 24 MP preset)
    v = np.linspace(0.0, 1.0, 400); L = G.lstar(v)
    fig, ax = plt.subplots(figsize=(3.35, 2.0), dpi=300)
    for dkey, _, label, curve, ei, _, _ in B.DEVS:
        ax.plot(v * 255, G.target_amount(B.tone_for(dkey, curve, ei), v) * G.LR_STD_PER_AMOUNT, color="#bbb", lw=0.8)
    ax.plot([], [], color="#bbb", lw=0.8, label="Each development (model)")
    ax.plot(v * 255, G.lr_effective_amount(rep["base"], np.array(rep["local"]), L) * G.LR_STD_PER_AMOUNT,
            color="#111", lw=1.6, label="TMax100 Grain preset")
    ax.set_xlim(0, 255); ax.set_ylim(0, 7); ax.set_xticks([0, 64, 128, 192, 255])
    ax.set_xlabel("Lightroom brightness (0-255, before the profile)"); ax.set_ylabel("Grain (std, 0-255 levels)")
    ax.legend(frameon=False, fontsize=6.3, loc="upper left")
    fig.tight_layout(pad=0.3); p = os.path.join(FIG, "grain.png"); fig.savefig(p); plt.close(fig); return p

def img(path, w):
    from PIL import Image as PI
    iw, ih = PI.open(path).size
    return Image(path, width=w, height=w * ih / iw)

# ------------------------------------------------------------------ content
def build():
    W = letter[0] - 1.5 * inch
    shadow = {d[0]: B.tone_for(d[0], d[3], d[4]).shadow_stops_vs_box for d in B.DEVS}
    story = []
    story += [P("T-Max 100 for Lightroom", "title"),
              P(f"{B.INSPIRED} · user guide {GUIDE_VERSION} · profiles and presets release {RELEASE} · {DATE}", "sub")]

    story += [P("Black-and-white profiles for Lightroom Classic and Camera Raw that render a raw file the way "
                "Kodak T-MAX 100 film would: how the film sees color, how it responds to light in each "
                "developer, and how its grain shows in a print. Everything is computed from Kodak's published "
                "data sheet and from measurements of Lightroom itself, and the profiles work on any camera "
                "without a per-camera base profile.")]

    # ---- quick start
    story += [P("Quick start", "h1")]
    story += [table([
        ["Step", "What to do"],
        ["1. Install", "In the Develop module choose <b>File › Import Develop Profiles and Presets…</b> and select "
         f"<b>TMax100_for_Lightroom_{RELEASE}.zip</b>. One step installs all profiles and presets; Lightroom skips "
         "the .cube LUTs and the guide, which are in the same zip."],
        ["2. Check", "The Profile Browser shows three groups, <b>TMax 100 Normal</b>, <b>Pushed</b> and "
         "<b>Soft</b>; the Presets panel shows <b>TMax 100</b> "
         "with the edge burn, fill flash, film sharpness, grain and reset presets, and <b>TMax 100 Recipes</b> with 12 one-click recipes."],
        ["3. Set exposure", "Open a raw file and correct the exposure first, with Lightroom's Exposure slider only, so the "
         "midtones look right. Leave Contrast, Highlights, Shadows, Whites and Blacks at zero: the profiles keep middle gray "
         "where Lightroom puts it and shape the shadows and highlights the way the film and print would."],
        ["4. White balance", "Then set the white balance so that grays are neutral. The filter profiles assume a balanced "
         "photo: a warmer or cooler balance acts like an extra color filter on the gray tones."],
        ["5. Pick a profile", "In the Profile Browser, open <b>TMax 100 Normal</b> and click a profile. Start with "
         "<b>TMax100 D76 Normal</b>; try <b>Soft</b> for gentler midtones."],
        ["6. Grain and sharpness (optional)", "Apply the <b>TMax100 Grain</b> preset for your negative size: <b>35mm</b> or <b>120</b> (finer); its Amount slider scales it. "
         "For the film's sharpness apply one preset for your camera: <b>TMax100 Film Sharpness</b> if it has an anti-aliasing filter, "
         "<b>TMax100 Film Sharpness No-AA</b> if it has none. Or do steps 5 and 6 in one click with a recipe "
         "(<b>TMax 100 Recipes</b>, named by look, negative format and camera type)."],
    ], [1.45 * inch, W - 1.45 * inch])]
    story += [Spacer(1, 4), P("<b>Upgrading from an earlier version:</b> close Lightroom, delete every file starting with "
              "<i>tmax</i> from Camera Raw's Settings folder (Windows: <i>%APPDATA%\\Adobe\\CameraRaw\\Settings</i>; "
              "Mac: <i>~/Library/Application Support/Adobe/CameraRaw/Settings</i>), restart, then import. "
              "Photos already edited keep their look: profiles keep the same internal IDs across releases. "
              "Release 0.18.0 retired the Push+1 profiles (Kodak develops EI 200 like EI 100, so they were within "
              "4 levels of Normal); keep the files <i>tmax100_d76-ei200_*.xmp</i> if you still want them. Release 1.0 "
              "replaced the 12MP / 24MP / 42MP grain presets with <b>35mm</b> and <b>120</b> (35mm is the former 24MP, so "
              "photos using it keep their grain). Release 1.2 renamed the preset files after the presets (<i>TMax100_Grain_35mm.xmp</i> and so on; "
              "they also start with <i>tmax</i>, so the same delete step covers them), renamed <b>TMax100 Acutance</b> to "
              "<b>TMax100 Film Sharpness</b> and <b>TMax100 No-AA Sharpening</b> to <b>TMax100 Film Sharpness No-AA</b>; "
              "each keeps its internal ID, and each now sets both Texture and Sharpening.", "small")]

    # ---- how to use together
    story += [P("How the pieces fit", "h1")]
    story += [P("A profile is one roll of film, one developer and one lens filter. The grain and film sharpness presets "
                "add the film's grain and edge crispness on top; they don't overlap, so use either, both or neither. Your own Basic-panel adjustments still work as usual and are applied before the "
                "profile, as they would be with any Lightroom profile.")]
    story += [bullets([
        "<b>Leave Treatment on Color.</b> The profile does the black-and-white conversion itself, including the "
        "filter. Switching Lightroom to Black &amp; White converts the image before the profile sees it, which "
        "can cancel the filter effect.",
        "<b>Use the filter profiles instead of the B&amp;W Mix panel</b> for film-accurate color-to-gray "
        "conversion. Exposure for the filter factor is compensated automatically.",
        "<b>Amount slider:</b> below 100% blends color back in; above 100% exaggerates the filter and tone.",
        "<b>Exposure means what it says.</b> For Pushed (two stops, EI 400), edit as if you had metered at EI 400; "
        "the profile then shows Kodak's shadow loss and extra contrast for that push.",
    ])]

    # ---- choosing a profile
    story += [P("Choosing a development", "h1")]
    devrows = [["Profile", "Kodak development", "Look", "Shadow room vs EI"]]
    looks = {"d76-ei100": "The standard T-MAX 100 look: full tonal range, open midtones.",
             "d76-ei400": "Hard and graphic: shadows block up, highlights brighten.",
             "d76-soft": "The Normal negative printed on softer grade-1 paper: opens shadows and lower midtones, "
                         "calms highlights, same middle gray."}
    names = {"d76-ei100": "TMax100 D76 Normal", "d76-ei200": "TMax100 D76 Push+1", "d76-ei400": "TMax100 D76 Pushed",
             "d76-soft": "TMax100 D76 Soft"}
    for dkey, _, label, curve, ei, group, dtext in B.DEVS:
        devrows.append([f"<b>{names[dkey]}</b>", dtext.replace(" / push +1", "").replace(" / push +2", ""),
                        looks[dkey], f"{shadow[dkey]:+.1f} stop"])
    story += [table(devrows, [1.45 * inch, 1.75 * inch, W - 4.15 * inch, 0.95 * inch])]
    story += [P("Shadow room is the film speed implied by Kodak's curve compared with the EI you shoot at: "
                "negative means shadows go black sooner. All times are Kodak's small-tank times at 68 °F (20 °C).", "small")]
    story += [KeepTogether([img(fig_tone(), 3.3 * inch),
              P("Figure 1. Tone curves of the three profile sets: input is Lightroom's Adobe Standard rendering, output "
                "is the print. Middle gray, white and black stay anchored; the film shapes everything between.", "cap")])]

    story += [P("Choosing a filter", "h1")]
    story += [table([
        ["Filter", "What it does", "Typical use", "Kodak factor"],
        ["<b>None</b>", "Panchromatic: blue skies come out lighter than they look; reds and greens a little darker.",
         "General use", "–"],
        ["<b>Yellow</b>", "Darkens blue sky slightly for a natural-looking sky and clouds.",
         "Landscapes, everyday", "1.5× (⅔ stop)"],
        ["<b>Red</b>", "Very dark, dramatic skies; light skin and lips; dark foliage.",
         "Architecture, drama", "8× (3 stops)"],
        ["<b>Green</b>", "Lighter foliage; darker, ruddier skin and lips.",
         "Foliage, outdoor portraits", "6× (2⅔ stops)"],
        ["<b>Blue</b>", "Emphasizes haze and atmosphere; darkens skin and reds.",
         "Mood, fog", "8× (3 stops)"],
    ], [0.7 * inch, 2.75 * inch, 1.45 * inch, W - 4.9 * inch])]
    story += [P("Filter factors are Kodak's published daylight values for T-MAX 100. The profiles compensate "
                "automatically, as if you had opened up by the filter factor.", "small")]
    story += [KeepTogether([img(fig_spectral(), 3.4 * inch),
              P("Figure 2. T-MAX 100 spectral sensitivity (digitized from Kodak's data sheet) and the four filter "
                "models used by the profiles.", "cap")])]

    # ---- grain
    story += [P("Grain", "h1")]
    story += [P("The <b>TMax100 Grain</b> presets add grain whose strength follows the print's tone: strongest in the light "
                "midtones, fading in deep shadows and toward white, as grain does on a real print. Lightroom's own grain "
                "is the same strength everywhere, so each preset shapes it with two luminance-range masks.")]
    story += [bullets([
        "<b>Pick the preset for your negative size.</b> <b>TMax100 Grain 120</b> is 0.69 times <b>35mm</b>: a 6x6 negative "
        "is enlarged about two-thirds as much for the same picture, and Kodak's Print Grain Index scale (20 units per doubling "
        "of enlargement) puts its grain at 0.69 times. One preset per format covers every file size, as in Gold 200; "
        "Lightroom shows the same setting somewhat stronger on small files and weaker on large ones, so use the Amount "
        "slider to fine-tune (a heavily cropped photo counts as a smaller file).",
        "<b>The same presets for every profile.</b> The profile sets differ by at most about 1.5 levels of grain "
        "(out of 255), too little to see in side-by-side tests, so one set of presets covers them all.",
        "<b>Subtle by design.</b> T-MAX 100 is one of the finest-grained films made (Kodak RMS granularity 8). "
        "Grain shows mainly at 100% view or in crops. Use the preset's Amount slider to taste.",
        "<b>Masks read the image before the profile.</b> If you change Lightroom exposure a lot after applying it, "
        "the grain follows the new brightness, which is usually what you want.",
    ])]
    story += [KeepTogether([img(fig_grain(), 3.3 * inch),
              P("Figure 3. Grain strength across tones, TMax100 Grain 35mm on a 24 MP file: the three profile sets as modeled from Kodak's data (gray) and "
                "the preset as Lightroom applies it, predicted from measured Lightroom behavior and confirmed on test "
                "exports (black).", "cap")])]

    # ---- film sharpness (1.15; was "Acutance")
    story += [P("Film sharpness", "h1")]
    story += [P("Kodak's modulation transfer curve for T-MAX 100 rises above 100%: medium-fine detail comes out up to "
                "13% crisper than in the scene. This is an edge effect of development, where dense areas get a slightly "
                "sharper border. Both film sharpness presets reproduce it with Lightroom's Texture slider at <b>+15</b>, "
                "which matches Kodak's curve within about 4–5% at any resolution.")]
    story += [bullets([
        "<b>One preset for every file size.</b> The best Texture value is +13.5 at 12 MP and +16 at 42 MP; "
        "that difference is about 1% of detail contrast, too small to see.",
        "<b>They set the photo's Texture to +15 and its Sharpening Amount, Radius and Detail</b>, replacing the values "
        "already there, and leave Masking and everything else alone, so they combine freely with the profiles and the grain presets.",
        "<b>No added softening.</b> Unlike Kodachrome, T-MAX 100 resolves more fine detail than a digital sensor "
        "(Kodak: 97% at 54 cycles/mm, 71% at 90), so the film needs no blur.",
        "<b>Sharpening depends on your camera.</b> Compared with Kodak's curve divided by the sensor's own loss of detail, "
        "Lightroom's default raw sharpening (40 / 1.0 / 25) is right for cameras with an anti-aliasing filter: with "
        "Texture +15 it is within about 1% of the best setting, so <b>TMax100 Film Sharpness</b> keeps it. Cameras without one need less: "
        "<b>TMax100 Film Sharpness No-AA</b> sets Sharpening to <b>12</b> / 1.0 / 25, which stays within about 2–5% of the "
        "film from 12 to 42 MP, against 14–22% for the default. Check your camera's specifications if you are not sure which kind you have.",
        "<b>35 mm and 120 alike.</b> Scored the same way for a 120 (6x6) negative, the two presets are within a few percent of "
        "the best setting for each kind of camera, so they serve both formats.",
    ])]

    # ---- finishing
    story += [P("Edge burn, fill flash and reset", "h1")]
    story += [bullets([
        "<b>TMax100 Edge Burn</b> darkens the edges and corners a little, the way darkroom printers gave a print's "
        "borders extra exposure to hold the eye in the frame. It uses Lightroom's Post-Crop Vignette (Color Priority), "
        "so it follows your crop. This is a printing technique and a matter of taste, not film data: use its Amount "
        "slider. It replaces any post-crop vignette already on the photo.",
        "<b>TMax100 Fill Flash</b> lights near subjects the way an on-camera fill flash does, falling off toward the "
        "edges of the frame: a mask of Lightroom's Depth Range (the nearest part of each photo's depth) intersected with a "
        "large radial. Exposure +0.77 is the light a flash about half a stop under the ambient adds where the sun already "
        "falls; Shadows +85 lifts the shaded parts of the subject more, as added light does. A photo technique, not film "
        "data; its strength was chosen in test photos. On a scene with no near subject the foreground gets "
        "the light. Needs a recent Lightroom with Depth Range masking. To remove it, delete the Fill flash mask. "
        "<b>Flash power</b> is the Fill flash mask's Amount slider in the Masking panel: lower it for a weaker flash, raise it for a stronger one. <b>It is a starting point:</b> move or rotate the radial gradient, change the feathering of the depth mask, or widen the radial's feather for the best result on each photo.",
        "<b>TMax100 Reset</b> sets Texture, Grain, Post-Crop Vignette and Sharpening (the raw default, 40 / 1.0 / 25) back to Lightroom's defaults and leaves the "
        "profile and your other settings alone. <b>It cannot remove masks:</b> Lightroom presets can only add them. "
        "To take grain off completely, also delete the two grain masks (\"Grain midtones\" and \"Grain highlights\") in the Masking panel, "
        "and the \"Fill flash\" mask to remove the fill flash.",
    ])]

    # ---- recipes (1.16, release 1.3)
    story += [P("Recipes", "h1")]
    story += [P("A recipe applies a profile, the grain preset for your negative format and the film sharpness preset for your "
                "camera in one click. Pick it by its name: <b>TMax100 [look] [format] [camera]</b>, where the look is Normal "
                "(not written), <b>Pushed</b> or <b>Soft</b>, the format <b>35mm</b> or <b>120</b>, and the camera <b>AA</b> "
                "(it has an anti-aliasing filter) or <b>No-AA</b> (it has none).")]
    story += [table([
        ["Look", "Profile", "Recipes"],
        ["Normal", "TMax100 D76 Normal", "TMax100 35mm AA, 35mm No-AA, 120 AA, 120 No-AA"],
        ["Pushed", "TMax100 D76 Pushed", "TMax100 Pushed 35mm AA, Pushed 35mm No-AA, Pushed 120 AA, Pushed 120 No-AA"],
        ["Soft", "TMax100 D76 Soft", "TMax100 Soft 35mm AA, Soft 35mm No-AA, Soft 120 AA, Soft 120 No-AA"],
    ], [0.8 * inch, 1.6 * inch, W - 2.4 * inch])]
    story += [bullets([
        "<b>Each recipe is exactly its parts:</b> the profile, <b>TMax100 Grain 35mm</b> or <b>120</b> with its two masks, and "
        "<b>TMax100 Film Sharpness</b> (AA) or <b>Film Sharpness No-AA</b>. It uses the grain preset's own masks, so applying "
        "that grain preset afterwards should not add a second set.",
        "<b>Filters:</b> the recipes use the profiles without a filter. For a filter, apply the recipe, then pick the filtered "
        "profile; grain and sharpness do not depend on the profile, so they stay right.",
        "<b>Not included:</b> edge burn and fill flash, which are a matter of taste and of each photo; add them if wanted. "
        "Recipes have no Amount slider (it would scale the profile, grain and sharpening together).",
        "<b>To undo:</b> TMax100 Reset sets the grain and sharpening back; delete the grain masks in the Masking panel.",
    ])]

    # ---- LUTs
    story += [P("Using the LUTs in other software", "h1")]
    story += [table([["<b>Results depend on the app.</b> The LUTs are built on Lightroom's rendering of the raw file "
                       "(Adobe Standard). Other programs render raw files their own way, so the same LUT can look "
                       "different there, sometimes interestingly so. For results that match Lightroom, use the profiles."]],
                     [W]), Spacer(1, 5)]
    story += [P("The <b>cubes</b> folder in the release zip holds every profile as a standard .cube LUT, built from the "
                "same model and checked against the Lightroom profiles. Use them in "
                "Photoshop (Color Lookup adjustment), Affinity Photo, Capture One, DaVinci Resolve or any program that "
                "reads .cube files.")]
    story += [table([
        ["Folder", "Color space", "Use in"],
        ["cubes", "sRGB / Rec.709, sRGB curve, 33 points", "sRGB documents, Rec.709 video"],
        ["cubes/Display P3", "Display P3, sRGB curve, 33 points", "Display P3 documents"],
        ["cubes/ProPhoto", "ProPhoto RGB, gamma 1.8, 65 points", "ProPhoto RGB documents"],
    ], [1.45 * inch, 2.6 * inch, W - 4.05 * inch]), Spacer(1, 5)]
    story += [bullets([
        "<b>Match the document's color space.</b> A .cube file has no color-space tag; the program hands it the "
        "document's numbers. The sRGB LUT used in a ProPhoto document misplaces grays by up to about 4 L* "
        "(mostly in the shadows), and filtered colors shift too.",
        "<b>Start from a neutral rendering</b> of the raw file, similar to Lightroom's Adobe Standard, with your "
        "exposure set. The tone curve was calibrated against Adobe Standard, so a punchier camera rendering "
        "adds its contrast on top.",
        "<b>The LUT does the conversion.</b> Don't convert to black and white first, or the filter has no "
        "color left to work on.",
        "<b>Not included:</b> grain and film sharpness, which are Lightroom presets. The sRGB and Display P3 LUTs see "
        "only colors inside their space; the ProPhoto LUT sees the same colors as the Lightroom profile.",
    ])]

    # ---- about the film
    story += [P("About T-MAX 100", "h1")]
    story += [P("Kodak introduced the T-MAX black-and-white films in 1986. They use tabular grain: flat silver halide "
                "crystals that gather more light for their size, which gives T-MAX 100 its combination of very fine "
                "grain and high sharpness (resolving power up to 200 lines/mm). Unlike T-MAX 400, which Kodak revised in "
                "2007, T-MAX 100 has kept its formulation. Eastman Kodak still makes it in 35 mm, 120 and sheet sizes, "
                "with Kodak Alaris handling distribution.")]
    story += [P("Three traits shape these profiles. The film is very sensitive to blue and less to green, so an "
                "unfiltered sky prints lighter than it looks. Its characteristic curve is unusually straight, with no "
                "shoulder in Kodak's plotted range, so highlights stay separated and the print paper sets how they roll "
                "off. And it carries an anti-halation layer and shows edge sharpening from development rather than "
                "glow, so the profiles add no bloom or halation.")]

    # ---- how it was built
    story += [P("How the profiles were built", "h1")]
    story += [table([
        ["Part", "Source", "Method"],
        ["Color to gray", "Kodak F-4016: spectral sensitivity", "Film × filter × daylight response fitted to linear ProPhoto "
         "RGB over 4,000 synthetic colors. Grays are unchanged, so exposure keeps its meaning."],
        ["Filters", "Own models; Kodak filter factors", "Each filter's one shape setting solved so its factor matches "
         "Kodak's. The red filter lands independently at a 598 nm cut-on, like a No. 25."],
        ["Tone", "Kodak F-4016: characteristic curves", "Lightroom's Adobe Standard curve (measured on a gray scale) is "
         "undone, the negative is formed from Kodak's curve for each developer and time, then printed."],
        ["Print", "Own model", "Normal grade-2 paper (grade 1 for the Soft set). Film base prints as maximum black, Lightroom white as white, "
         "18% gray as middle gray."],
        ["Edge effect", "Kodak F-4016: modulation transfer", "Lightroom's Texture response measured on stripe targets at 12, "
         "24 and 42 MP, then fitted to Kodak's curve over the film's boost range."],
        ["Sharpening", "Kodak F-4016: modulation transfer; Lightroom measured", "Kodak's curve divided by a modeled sensor "
         "(pixel size, demosaicing, with or without an anti-aliasing filter), compared with Lightroom's measured sharpening "
         "and Texture at 12 to 42 MP. The sensor model is an assumption; the Lightroom responses are measured."],
        ["Grain", "Kodak RMS granularity 8; Lightroom measured", "Graininess = density fluctuation × the print's tone "
         "slope. Lightroom's grain and masks were measured from test exports and the masks fitted to match."],
        ["Profile format", "Own encoder", "3D lookup table in ProPhoto with sRGB curve, 33 points. Format checked "
         "against the MIT-licensed mini-film decoder and a table written by Camera Raw."],
    ], [0.95 * inch, 1.75 * inch, W - 2.7 * inch])]
    story += [P("No data from other film-emulation products was used; commercial emulations served "
                "only as visual sanity checks. Every build runs an automated test suite on the shipped files, including "
                "checks that earlier releases' profiles render identically.", "small")]

    # ---- known limits
    story += [P("Known limits", "h1")]
    story += [bullets([
        "<b>Adobe Standard was measured on one camera</b> (an Olympus raw of a test chart). Other cameras' Adobe Standard "
        "tone may differ slightly, mainly in deep shadows.",
        "<b>Filters are generic models</b>, not measured gels. The yellow filter is kept realistic at about 0.9 stop "
        "rather than Kodak's rounded ⅔.",
        "<b>Push grain follows Kodak's data only.</b> Extra clumping from long development isn't published, so pushes "
        "are not grainier here.",
        "<b>Lightroom grain is generic noise</b>: right strength and tone dependence, not the film's grain structure.",
        "<b>Very saturated colors under strong filters</b> can show slightly lifted blacks (up to about 7% of the range) "
        "from the profile table's interpolation.",
        "<b>One grain preset per format, any file size:</b> on very small or very large files grain can look somewhat "
        "stronger or weaker; use the Amount slider to fine-tune.",
        "<b>Leave Treatment on Color</b>; Lightroom's own Black &amp; White conversion can defeat the filters.",
        "<b>The film sharpness presets replace your Texture and Sharpening settings,</b> and Edge Burn your post-crop vignette; set your own after applying them.",
        "<b>Presets can't delete masks.</b> Removing grain completely means deleting its two masks by hand (the same for "
        "Fill flash mask); "
        "applying a second grain preset adds its masks on top of the first, so delete the old ones when switching.",
    ])]
    story += [P("In progress", "h2"),
              P("Licensing and a public name for release on GitHub.")]

    # ---- sources
    story += [P("Sources", "h1")]
    for s in [
        "Kodak Professional T-MAX Films data sheet F-4016 (2018): spectral sensitivity, D-76 characteristic curves, "
        "push times, filter factors, RMS granularity, modulation transfer.",
        "Wikipedia, “Kodak T-MAX”: introduction 1986, T-MAX 400 revision 2007, current manufacture.",
        "Wyman, Sloan &amp; Shirley (2013), “Simple Analytic Approximations to the CIE XYZ Color Matching Functions”, "
        "Journal of Computer Graphics Techniques 2(2).",
        "mini-film (MIT license): reference decoder for Camera Raw lookup tables.",
        "Adobe Community, “Document the format of RGB LUTs in enhanced profiles”: a Camera Raw table sample.",
        "ISO 6 (black-and-white negative film speed): speed point and middle-gray exposure relation.",
        "Large Format Photography forum and Photrio: user reports on T-MAX 100 highlights and its anti-halation dye.",
    ]:
        story.append(P("• " + s, "small"))
    story += [Spacer(1, 6), P(B.TM_NOTICE, "small"),
              P("Copyright 2026 Mark Rouleau. Profiles, presets, LUTs and this guide: Creative Commons "
                "Attribution-NonCommercial 4.0 (CC BY-NC 4.0). Build code: MIT License. See LICENSING.md.", "small")]

    def footer(c, d):
        c.saveState(); c.setFont("Sans", 7.2); c.setFillColor(MUTED)
        c.drawString(0.75 * inch, 0.5 * inch, f"T-Max 100 for Lightroom · guide {GUIDE_VERSION} · release {RELEASE}")
        c.drawRightString(letter[0] - 0.75 * inch, 0.5 * inch, f"{d.page}")
        c.restoreState()
    doc = SimpleDocTemplate(OUT, pagesize=letter, leftMargin=0.75 * inch, rightMargin=0.75 * inch,
                            topMargin=0.7 * inch, bottomMargin=0.75 * inch,
                            title="T-Max 100 for Lightroom - User Guide", author="Mark Rouleau",
                            subject=f"Guide {GUIDE_VERSION}, release {RELEASE}")
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(OUT)

if __name__ == "__main__":
    build()
