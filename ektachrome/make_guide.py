"""make_guide.py 1.4 - writes release/Ektachrome_for_Lightroom_Guide.pdf (Ektachrome guide).

Layout as the TC and Gold 200 guides (tc/make_guide.py 2.3; styles copied, blue accent): title, contents, Part 1 "Using it"
(quick start, the profile, presets, recipes, LUTs, installing, tips and limits, questions), Part 2 "Background" (the film,
how the profile was made, choices, tried and not added, sources). Numbers are this version's (README.md, CHANGELOG.md,
check.py). reportlab's invariant mode makes the PDF byte-for-byte reproducible, so check.py rebuilds and compares it.
Usage: python3 make_guide.py [OUT.pdf]
Revisions: 1.0 2026-12-21 first version (Ektachrome test build 0.6; Mark: "yes" to starting the guide).
           1.1 2026-12-21 (test build 0.7; Mark) first person for the author ("My choice"); the questions "Why is the cast so
                          slight?" and "Why EKTACHROME 64 and not today's E100?" removed; 1.0 kept as old/make_guide_1_0.py.
           1.2 2026-12-23 (Ektachrome 1.1) E64 Dye-Bleach Print; E64 Magazine Print as a profile, and why; dodging; the corrected
                          reds; 1.1 kept as old/make_guide_1_1.py.
           1.3 2026-12-24 (Ektachrome 1.2) the dye-bleach print's strong reds: how made, choices, upgrading, source; 1.2 kept as old/make_guide_1_2.py.
           1.4 2026-12-24 (Ektachrome 1.2) greens: the print's, and E64 Slide's borrowed factor; upgrading; choices; 1.3 kept as old/make_guide_1_3.py.
"""
import os, sys, importlib.util
from reportlab import rl_config
rl_config.invariant = 1
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch

HERE = os.path.dirname(os.path.abspath(__file__))
def _load(name, fn):                  # gold200/ and tc/ have files of the same names: load ours by path
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, fn)); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m); return m
sys.path[:0] = [HERE, os.path.join(HERE, "src"), os.path.join(HERE, "..", "gold200")]
B = _load("ektachrome_build", "build.py"); PR = _load("ektachrome_presets", "presets.py"); RC = _load("ektachrome_recipes", "recipes.py")

GUIDE_VERSION = "1.4"
OUT_NAME = "Ektachrome_for_Lightroom_Guide.pdf"
TM = (B.TM_NOTICE + " Adobe, Lightroom and Camera Raw are trademarks of Adobe; the profiles are independent and not made "
      "or endorsed by Adobe.")
LICENSE_LINE = ("Copyright 2026 Mark Rouleau. Profiles, presets, recipes, LUTs and this guide: CC BY-NC 4.0 (no resale). "
                "Build code: MIT. See LICENSING.md.")

ss = getSampleStyleSheet()
ACC = colors.HexColor("#1f4e79")
H1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=15, spaceBefore=12, spaceAfter=5, textColor=ACC, keepWithNext=1)
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=11.5, spaceBefore=9, spaceAfter=3, keepWithNext=1)
BODY = ParagraphStyle("b", parent=ss["BodyText"], fontSize=9.2, leading=12.2, spaceAfter=4.5)
BUL = ParagraphStyle("bul", parent=BODY, leftIndent=12, bulletIndent=2, spaceAfter=3.5)
NUM = ParagraphStyle("num", parent=BODY, leftIndent=16, bulletIndent=2, spaceAfter=3)
PART = ParagraphStyle("part", parent=BODY, fontName="Helvetica-Bold", fontSize=10.5, textColor=colors.white, backColor=ACC,
                      borderPadding=(4, 6, 4, 6), spaceBefore=6, spaceAfter=8, keepWithNext=1)
C = ParagraphStyle("c", parent=BODY, fontSize=8.5, leading=10.5, spaceAfter=0)
CB = ParagraphStyle("cb", parent=C, fontName="Helvetica-Bold")
NOTE = ParagraphStyle("note", parent=BODY, backColor=colors.HexColor("#e8eff7"), borderColor=ACC, borderWidth=0.6, borderPadding=5,
                      spaceBefore=8, spaceAfter=10)
SMALL = ParagraphStyle("small", parent=C, textColor=colors.gray, spaceBefore=4)


def typo(t):
    return t.replace(" - ", " – ")


def tbl(rows, widths, head="#d9e4f0"):
    t = Table([[Paragraph(typo(c), CB if i == 0 else C) for c in r] for i, r in enumerate(rows)],
              colWidths=[w * inch for w in widths], repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(head)), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#bbbbbb")),
                           ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    return t


S = []
def P(t, st=BODY): S.append(Paragraph(typo(t), st))
def BL(t): S.append(Paragraph(typo(t), BUL, bulletText="•"))
def NL(n, t): S.append(Paragraph(typo(t), NUM, bulletText=f"{n}."))


class Doc(SimpleDocTemplate):
    def afterFlowable(self, f):
        if isinstance(f, Paragraph) and f.style.name == "h1":
            self.notify("TOCEntry", (0, f.getPlainText(), self.page))


def story():
    S.clear()
    toc = TableOfContents()
    toc.levelStyles = [ParagraphStyle("toc0", parent=C, fontSize=8.8, leading=10.5, leftIndent=8, spaceBefore=0, spaceAfter=0)]
    toc.tableStyle = TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 0.5),
                                 ("BOTTOMPADDING", (0, 0), (-1, -1), 0.5), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                                 ("RIGHTPADDING", (0, 0), (-1, -1), 0)])
    prof = B.PROFILES["E64_Slide"][0]; prt = B.PROFILES["E64_Dye_Bleach_Print"][0]; mag = B.PROFILES["E64_Magazine_Print"][0]; r1, r2, r3 = list(RC.RECIPES)
    P("Ektachrome for Lightroom", ParagraphStyle("t", parent=ss["Title"], fontSize=22, textColor=ACC))
    P(f"{B.INSPIRED} &nbsp;|&nbsp; Version {B.VERSION} &nbsp;|&nbsp; Guide {GUIDE_VERSION} &nbsp;|&nbsp; December 2026",
      ParagraphStyle("st", parent=BODY, alignment=1, textColor=colors.gray))
    P("<b>Contents</b>", ParagraphStyle("ch", parent=C, spaceBefore=4, spaceAfter=2)); S.append(toc)

    # ------------------------------------------------------------------ PART 1
    P("PART 1 &nbsp;·&nbsp; USING IT", PART)
    P("Quick start", H1)
    NL(1, "Correct the <b>exposure</b> first, with Lightroom's Exposure slider only; leave Contrast, Highlights, Shadows, Whites and Blacks at zero - "
          "the profile supplies the tone.")
    NL(2, "Set the <b>white balance</b> so that grays are neutral. The slide profile adds the film's own slight cool cast on top, so do not cool "
          "the white balance to get an Ektachrome look: a cool balance plus the cast looks stronger than the film did.")
    NL(3, f"Pick <b>{prof}</b>, <b>{prt}</b> or <b>{mag}</b> in the Profile Browser (group <b>{B.GROUP}</b>). Lightroom sets the base rendering underneath, so there is "
          "no need to choose Adobe Standard first.")
    NL(4, f"Optionally add <b>{PR.FS_NAME}</b> and <b>{PR.GR_NAME}</b> for the film's sharpness and grain, "
          f"and <b>{PR.FILL_NAME}</b> where a near subject needs light (Presets panel, group <b>{B.GROUP}</b>). "
          f"Or do steps 3 and 4 in one click with a recipe, <b>{r1}</b>, <b>{r2}</b> or <b>{r3}</b> (group <b>{RC.GROUP}</b>).")
    NL(5, "Only then make creative changes; every slider still works with the profile.")
    P(f"<b>How the pieces fit together.</b> A <b>profile</b> is the film, or a print from it: it alone sets the color and tone. The presets "
      f"are optional and each does one thing: <b>{PR.FS_NAME}</b> and <b>{PR.GR_NAME}</b> add the film's softness and grain through one "
      f"mask each, and <b>{PR.FILL_NAME}</b> adds light to near subjects. A <b>recipe</b> is a profile with presets, in one click. The <b>LUTs</b> "
      "carry the profiles' looks to other apps.")

    P(f"The profiles (Profile Browser &gt; {B.GROUP})", H1)
    S.append(tbl([["Profile", "What it is"],
        [prof, "A fresh, unfaded KODAK EKTACHROME 64 slide of the first E-6 generation (1977), seen on a light table: rendered from "
               "Kodak's published sensitivities, curves and dyes, with the film's own slight cool, cyan-blue cast and the deep blues "
               "of real E64 slides. Wide color (ProPhoto table)."],
        [prt, "The same slide printed directly on a silver-dye bleach material, the glossy, contrasty print of home darkrooms and galleries, "
              "best known as Cibachrome and later Ilfochrome. Deeper shadows, brighter highlights, stronger and lighter reds, bolder greens, slightly redder skin, "
              "skies a little more cyan. Neutral grays: a lab balances the slide's cast out. Wide color (ProPhoto table)."],
        [mag, "The same slide as a magazine printed it, offset on coated paper (ISO 12647-2 / FOGRA39 data). The page's black is much lighter than the "
              "slide's (density 1.96 against 2.98), so blacks open up, and colors the inks cannot reach, mostly reds and oranges, lose "
              "some saturation. Paper white stays white. Wide color (ProPhoto table)."]], [1.4, 5.6]))
    P("They are Look profiles, so they work with any camera Lightroom supports, and the Amount slider blends them. There is no faded "
      "version on purpose (aged early E-6 slides drift magenta).")
    P(f"<b>Shadows in the print.</b> Printing a slide on this material adds contrast to a contrasty film, so dark areas block up - as they did in the "
      "darkroom. Do what a printer did: open Shadows a little, or dodge, with a brush mask set to a higher Exposure over the dark area.")

    P(f"Presets (Presets panel &gt; {B.GROUP})", H1)
    S.append(tbl([["Preset", "What it does"],
        [PR.FS_NAME, "The film's sharpness from Kodak's MTF curve: a mask over every tone with Sharpness -51 takes away Lightroom's digital "
                     "sharpening and some fine detail the film did not hold, and Texture -7 (Kodachrome 64's preset sets +7 - E64 was "
                     "softer). Made for about 24 MP: set the mask's Sharpness to -50 up to about 16 MP, -52 for about 42 MP."],
        [PR.GR_NAME, "The film's grain: Amount 25, Size 14, with less in the highlights - Kodachrome 64's calibrated grain scaled by the "
                     "films' measured granularity (12 against 10). At 100 % on a 24 MP file it is subtle, as it was on a 35 mm slide."],
        [PR.FILL_NAME, "Light added to near subjects, falling off toward the frame, like an on-camera flash about half a stop under the "
                       "ambient light. A starting point: move or resize the radial, or use the mask's Amount for flash power."]], [1.5, 5.5]))
    P(f"<b>Why a sharpness preset softens.</b> A raw file is sharpened by Lightroom and is crisper than a 35 mm slide: {PR.FS_NAME} "
      "removes that and blurs only the finest detail, so the image matches what the film could hold. It is optional.")

    P(f"Recipes (Presets panel &gt; {RC.GROUP})", H1)
    S.append(tbl([["Recipe", "In one click"],
        [r1, f"{prof} + {PR.FS_NAME} + {PR.GR_NAME}: the slide itself."],
        [r2, f"{mag} + {PR.FS_NAME} + {PR.GR_NAME}: the slide as a magazine page."],
        [r3, f"{prt} + {PR.FS_NAME} + {PR.GR_NAME}: the slide as a dye-bleach print."]], [1.9, 5.1]))
    P("A recipe always equals its parts, so applying a preset afterwards adds no second mask. To undo a recipe, choose another profile, "
      "delete its two masks in the Masking panel, and set Grain Amount and Texture to 0. Add the fill flash per photo.")

    P("Using the LUTs in other apps", H1)
    P("Each profile also comes as .cube LUTs from the same model: <b>E64_Slide.cube</b>, <b>E64_Dye_Bleach_Print.cube</b> and <b>E64_Magazine_Print.cube</b> (sRGB / Rec.709, 33 points), "
      "and in the folders Display P3 (33 points) and ProPhoto (ProPhoto RGB, gamma 1.8, 65 points) with <b>_DisplayP3</b> or <b>_ProPhoto</b> added to the name. "
      "A .cube has no color-space tag: use the one that matches your document.")
    P("<b>Results depend on the app.</b> The LUTs expect an image rendered like Lightroom's Adobe Standard; other apps' raw rendering "
      "can give different results. The presets and recipes are Lightroom-only.", NOTE)

    P("Installing and upgrading", H1)
    P("In Lightroom: Develop &gt; Profile Browser (+) &gt; Import Profiles for the profiles; Presets panel (+) &gt; Import Presets for the "
      "presets and recipes. Or copy the files in Profiles, Presets and Recipes into Camera Raw's Settings folder and restart Lightroom: "
      "Windows %APPDATA%\\Adobe\\CameraRaw\\Settings; macOS ~/Library/Application Support/Adobe/CameraRaw/Settings. When upgrading, "
      "delete the earlier Ektachrome files first; Lightroom can keep old versions on import. Version 1.1 corrects the reds of E64 Slide under the "
      "same name, so photos edited with 1.0 change a little in reds; keep 1.0's file instead if they should not. Version 1.2 makes the greens of E64 Slide and E64 Magazine Print a little milder, and changes the "
      "strong reds and the greens of E64 Dye-Bleach Print; to keep the look of 1.1, keep its profile files.")
    P(f"<b>{mag} was a preset in 1.0.</b> Delete that preset and the old magazine recipe. Photos you edited with them keep their settings. To move such a photo "
      f"to the new profile, set the tone curve to Linear and red and orange Saturation to 0, then choose {mag}. Expect lighter blacks: the preset's were too deep.")

    P("Tips and known limits", H1)
    for t in ["<b>Expose for the midtones.</b> Slide film has a short scale: Kodak's curve holds highlight detail to about 2.5 stops "
              "over middle gray and shadow detail to about 4.4 under. If highlights look abrupt, pull Exposure down a little rather "
              "than using Highlights - Lightroom has clipped to white about 2.9 stops over middle gray before the profile sees the "
              "image, so the film's last gentle roll into clear film cannot be shown.",
              "<b>Blacks are full black.</b> The film's own black (density about 3.1) is stretched to display black so prints use the "
              "whole tonal range. For a lighter, printed-page black use E64 Magazine Print.",
              "<b>Skin</b> comes out a little less colorful than Lightroom's default (light skin about x0.8), as every film here does from "
              "Kodak's data alone; it is not corrected, because there are no measured E64 skin references to correct it to.",
              "The darkest, most saturated reds step up from black a little more than in the other films (the film's spectral data; checked and recorded).",
              f"<b>{mag}:</b> not one magazine or year - the separation craft of the period varied and is not in the data. On paper, its lighter "
              "black adds to your printer's own; for a full-black print use another profile.",
              f"<b>{prt}:</b> built from the maker's data. I have not been able to compare it with a real print of an EKTACHROME 64 slide."]:
        BL(t)

    P("Questions", H1)
    for q, a in [("Why did the magazine preset become a profile?", "Lightroom applies a preset's tone curve and color sliders before the profile, and I had fitted this "
                  "one as if they came after. The profile then darkened most of the lifted black again: about 3 % in Lightroom's readout, by calculation, where the "
                  "printed page has 11 %. A profile is applied exactly as built, also works as a LUT, and leaves your tone curve and Color Mixer free."),
                 ("Why no halation or glow?", "Kodak's MTF curve shows none: halation would lower the film's response at coarse detail, "
                  "and E64's stays above 100 % there (106-111 % from 1.5 to 7 cycles/mm). Glow and bloom come from lenses and "
                  "projectors, not from the film's data."),
                 ("Why no pushed version?", "Kodak's 1977 data book gives only push development times, calls pushing \"a compromise in "
                  "quality\" and allowed it for EKTACHROME 64 only \"in an emergency\" - there are no curves to build one from.")]:
        P(f"<b>{q}</b> {a}")

    # ------------------------------------------------------------------ PART 2
    P("PART 2 &nbsp;·&nbsp; BACKGROUND", PART)
    P("The film in brief", H1)
    P("KODAK EKTACHROME 64 was a daylight slide film of the first E-6 generation (1976-77): ISO 64, rms granularity 12, processed in "
      "Kodak's Process E-6. The Professional version (EPR) and the amateur roll film (ER) share Kodak's published data. It "
      "is remembered by photographers as a cool, blue-leaning film.")

    P("How the profiles were made", H1)
    for t in ["<b>Kodak's data.</b> Kodak's December 1977 data sheet for EKTACHROME 64 (data book E-77, DS-14) gives the spectral "
              "sensitivities, characteristic curves, dye densities and MTF. They were traced from a scan, calibrated on each chart's "
              "gridlines, and checked: speed from the traced curves 64.2 (box 64), the drawn neutral's visual density 0.998 (Kodak: 1.0).",
              "<b>The dyes</b> were checked against Kodak's measured Q-60E (IT8) batch data for Ektachrome, 1993-2007: each single-dye "
              "scale matches the traced dyes in hue within a few degrees.",
              "<b>The model</b> undoes Lightroom's default tone to get back to scene light, exposes the film's three layers with Kodak's "
              "sensitivities, develops them with Kodak's curves, converts densities to dye amounts as a densitometer reads them "
              "(ANSI/ISO 5-3 Status A) and views the slide's dyes under D50. Middle gray sits where Kodak's speed point and a standard "
              "exposure meter put an average scene.",
              "<b>From your camera to the film.</b> The step from Lightroom's color to the film's three layers was fitted twice: to scene colors, with reds "
              "taken from 649 measured paint chips, and to the same colors as Adobe Standard renders them, averaged over 46 cameras. The profile uses "
              "the mean of both. Version 1.0 had learned reds from idealized spectra, and real reds came out too light. Median error over the 46 cameras, "
              "on colors not used in the fit: reds 3.2 to 2.5, leaves 2.0 to 1.4, skies 0.7 to 0.5 (Oklab x100; about 2 is visible).",
              "<b>The cast</b> is E64's own, relative to the mean cast of E100 and Kodachrome 25 / 64 through the same steps, at the size "
              "of Kodak's CC05Y advice: Oklab chroma 0.88 at middle gray, cyan-blue.",
              "<b>Dark blues.</b> Kodak's data turn blues toward violet, more the darker they are; identified E64 slide scans keep dark blues "
              "within about 5 degrees of light ones. Dark blues are turned back 12.9 degrees, fading out by the mid-light tones.",
              "<b>Greens in the slide</b> (new in 1.2). Kodak's data alone made Kodachrome 64 and 25 greens stronger than slide archives show, by factors of 0.82 "
              "and 0.84. The same steps are used here, but I have no archive of identified EKTACHROME 64 greens, so this film borrows the mean, 0.83, at the same "
              "lightness and hue. A judgment, not a measurement of this film.",
              "<b>The dye-bleach print.</b> The slide's own spectrum exposes the print material: Ilford published the curves, sensitivity and dyes of its "
              "Ilfochrome Micrographic film, and says those dyes are typical of the whole family. That film is harder than the paper, so its curves are "
              "stretched to the contrast Ilford published for medium-grade paper (midtone contrast 1.15, exposure range 2.05; the print has 1.12 and "
              "1.99). Middle gray prints neutral and as bright as on the slide.",
              "<b>Strong reds in the print</b> (new in 1.2). In a vivid red the print's cyan dye runs out at about middle brightness, so an unmasked print turns "
              "every brighter red into the same flat red. Printers fought that with masks made through a red filter. Here the redder a color is, the more its "
              "lightness comes from the slide; its hue and strength stay the print's. The step starts above the redness of three quarters of 100 skin tones measured by "
              "NIST and moves the reddest of them by 0.14 at most, which cannot be seen.",
              "<b>Greens in the print</b> (new in 1.2). Dark leaves fall to the bottom of the material's curves, where red and blue run out together: they turned "
              "blue-green and far too strong. Now a green is the slide's color times what the material does to it, and for greens darker than middle gray, what it does "
              "at middle gray, where the print is balanced. So greens stay about 10 % bolder than the slide's, as the material makes them, in light and shade alike.",
              "<b>The magazine page.</b> Fogra's measured patches give the darkest black and the most color this kind of printing reaches at every lightness and hue. "
              "The slide's tones are fitted between that black and paper white (black point compensation), and colors past the inks' reach are brought to their edge at the "
              "same lightness and hue; all others are left alone.",
              "<b>Checks</b> (check.py, all automatic): the release rebuilds identically from the code; the table matches the model at every "
              "node; grays, black and white; smooth steps and hue order; the LUTs against the profile; skies and dark blues against the "
              "scans; every preset and recipe against its source."]:
        BL(t)

    P("Choices where the data do not decide", H1)
    S.append(tbl([["What", "Choice", "Why"],
        ["Middle gray", "Average metered scene", "My choice over a gray-card reading, which would print about 0.85 stop darker."],
        ["Black and white", "Stretched to display black and white", "Prints use the full tonal range (all films in this project)."],
        ["Cast size", "Kodak's CC05Y advice", "Direction from the data; size from Kodak's own advice and the identified scans."],
        ["Dark blues", "-12.9 degrees, fitted", "Two identified E64 scans from unknown scanners - a small sample."],
        ["Grain Size", "14", "As Kodachrome; strength from the measured granularity."],
        ["Film sharpness", "Texture -7", "E64's 1977 curve put on the footing of Kodak's later sheets that Kodachrome's preset uses (-10 as drawn)."],
        ["Magazine print", "Black point compensation", "The usual color-managed method; the period's separation craft varied and is not in the data."],
        ["Dye-bleach print", "No contrast mask", "Printers often masked slides to hold shadows, each in their own way; Shadows or a dodging mask does the same."],
        ["Slide greens", "Strength x0.83", "Borrowed from Kodachrome's slide archives; no E64 greens to measure."],
        ["Dye-bleach print, greens", "No darker than middle gray", "The material's effect on greens is held at its middle-gray size in the shadows. A printing choice."],
        ["Dye-bleach print, strong reds", "Lightness from the slide", "Keeps detail that an unmasked print loses. A printing choice, not a property of the material."]],
        [1.3, 1.9, 3.8]))

    P("Tried and not added", H1)
    for t in ["<b>The full cast from Kodak's curves:</b> too cool even with a neutral white balance, light skin lost up to half its color, "
              "and the identified scans were far less cool.",
              "<b>A literal CC05Y filter as the cast:</b> blue-violet, it turned skies purple.",
              "<b>A pushed version:</b> no Kodak curves for pushed E64.",
              "<b>Halation:</b> Kodak's MTF shows none.",
              "<b>A dye-bleach print from Ilford's film curves as they are:</b> much harder than the paper; shadows blocked.",
              "<b>Dye-bleach greens with the slide's color alone:</b> natural, but the material's bolder greens were lost.",
              "<b>A faded version:</b> left out on purpose."]:
        BL(t)

    P("Sources", H1)
    P("Kodak, Kodak Color Films (data book E-77), December 1977 (DS-14 EKTACHROME 64 Professional; DS-29 KODACHROME 64; processing "
      "pages). Kodak, KODAK PROFESSIONAL EKTACHROME Film E100 (E-4000), revised 8-18. Kodak, Kodachrome data sheet E-55. Kodak, Q-60 "
      "Color Input Targets (TI-2045), June 2003, and Kodak's Q-60E batch reference files 1993-2007. ANSI/ISO 5-3:1995 (Status A). "
      "Fogra, FOGRA39 characterization data (ISO 12647-2:2004/Amd 1), December 2006. Identified EKTACHROME 64 slide scans on Flickr "
      "(measured only; not included). Ilford, Technical Information Ilfochrome Micrographic (undated), and Ilfochrome Classic data sheet (2003). "
      "NIST Reference Data Set of Human Skin Reflectance (Cooksey, Allen and Tsai, 2017). Munsell chip reflectances: OwlMightyCh, film-scan-calibration (CC BY 4.0). Camera sensor data and test spectra: Academy, rawtoaces-data. B. Ottosson, Oklab color space (2020). Full history: CHANGELOG.md.", SMALL)
    P(TM + " Cibachrome and Ilfochrome are trademarks of their respective owners, named here only to describe a historical process.", SMALL)
    P(LICENSE_LINE, SMALL)
    return S


def foot(c, d):
    c.saveState(); c.setFont("Helvetica", 7.5); c.setFillColor(colors.gray)
    c.drawRightString(7.75 * inch, 0.4 * inch, f"Ektachrome for Lightroom - page {d.page}"); c.restoreState()


def main(out=None):
    out = out or os.path.join(HERE, "release", OUT_NAME)
    Doc(out, pagesize=letter, leftMargin=.75 * inch, rightMargin=.75 * inch, topMargin=.6 * inch, bottomMargin=.65 * inch,
        title="Ektachrome for Lightroom", author="Mark Rouleau", subject=f"Guide {GUIDE_VERSION}, version {B.VERSION}",
        creator="ektachrome/make_guide.py").multiBuild(story(), onFirstPage=foot, onLaterPages=foot)
    return out


if __name__ == "__main__":
    print(main(sys.argv[1] if len(sys.argv) > 1 else None))
