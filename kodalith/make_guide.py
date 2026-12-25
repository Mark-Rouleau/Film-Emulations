"""make_guide.py 1.0 (2026-12-25) - writes release/Kodalith_for_Lightroom_Guide.pdf.

Layout and styles as ektachrome/make_guide.py 1.4 (gray accent). reportlab's invariant mode makes the PDF byte-for-byte
reproducible, so check.py rebuilds and compares it. The gray strips are drawn from the shipped model.
Usage: python3 make_guide.py [OUT.pdf]"""
import os, sys, importlib.util
from reportlab import rl_config
rl_config.invariant = 1
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle

from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch

HERE = os.path.dirname(os.path.abspath(__file__))
def _load(name, fn):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, fn)); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m); return m
B = _load("kodalith_build", "build.py"); PR = _load("kodalith_presets", "presets.py")
from reportlab.graphics.shapes import Drawing, Rect, String, Line
import numpy as np

GUIDE_VERSION = "1.0"
OUT_NAME = "Kodalith_for_Lightroom_Guide.pdf"
TM = (B.TM_NOTICE + " T-MAX is a trademark of its owner. Adobe, Lightroom and Camera Raw are trademarks of Adobe; the profiles are independent and not made "
      "or endorsed by Adobe.")
LICENSE_LINE = ("Copyright 2026 Mark Rouleau. Profiles, presets, recipes, LUTs and this guide: CC BY-NC 4.0 (no resale). "
                "Build code: MIT. See LICENSING.md.")

ss = getSampleStyleSheet()
ACC = colors.HexColor("#333333")
H1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=15, spaceBefore=12, spaceAfter=5, textColor=ACC, keepWithNext=1)
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=11.5, spaceBefore=9, spaceAfter=3, keepWithNext=1)
BODY = ParagraphStyle("b", parent=ss["BodyText"], fontSize=9.2, leading=12.2, spaceAfter=4.5)
BUL = ParagraphStyle("bul", parent=BODY, leftIndent=12, bulletIndent=2, spaceAfter=3.5)
NUM = ParagraphStyle("num", parent=BODY, leftIndent=16, bulletIndent=2, spaceAfter=3)
PART = ParagraphStyle("part", parent=BODY, fontName="Helvetica-Bold", fontSize=10.5, textColor=colors.white, backColor=ACC,
                      borderPadding=(4, 6, 4, 6), spaceBefore=6, spaceAfter=8, keepWithNext=1)
C = ParagraphStyle("c", parent=BODY, fontSize=8.5, leading=10.5, spaceAfter=0)
CB = ParagraphStyle("cb", parent=C, fontName="Helvetica-Bold")
NOTE = ParagraphStyle("note", parent=BODY, backColor=colors.HexColor("#eeeeee"), borderColor=ACC, borderWidth=0.6, borderPadding=5,
                      spaceBefore=8, spaceAfter=10)
SMALL = ParagraphStyle("small", parent=C, textColor=colors.gray, spaceBefore=4)


def typo(t):
    return t.replace(" - ", " – ")


def tbl(rows, widths, head="#e2e2e2"):
    t = Table([[Paragraph(typo(c), CB if i == 0 else C) for c in r] for i, r in enumerate(rows)],
              colWidths=[w * inch for w in widths], repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(head)), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#bbbbbb")),
                           ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    return t


PART.spaceBefore = 12
S = []
def P(t, st=BODY): S.append(Paragraph(typo(t), st))
def BL(t): S.append(Paragraph(typo(t), BUL, bulletText="•"))
def NL(n, t): S.append(Paragraph(typo(t), NUM, bulletText=f"{n}."))


class Doc(SimpleDocTemplate):
    def afterFlowable(self, f):
        if isinstance(f, Paragraph) and f.style.name == "h1":
            self.notify("TOCEntry", (0, f.getPlainText(), self.page))


def strips():
    """Scene brightness (stops from middle gray) -> the gray each profile gives, drawn from the model."""
    m = B.KM.Kodalith(); tm = B.T.Tone(); s = np.linspace(-4, 4, 161); mid = (s[1:] + s[:-1]) / 2
    disp = lambda st: np.interp(st, [B.KM.T.display_to_scene_log(v) / .30103 - np.log2(.18) for v in GRID], GRID)
    d = Drawing(504, 118); x0, w = 118, 380
    for i, (n, f) in enumerate((("T-MAX 100 Normal", lambda st: tm(disp(st))), ("Kodalith D-11 Scan", lambda st: m.scan(st * .30103)), ("Kodalith D-11 Print", lambda st: m.print_(st * .30103)))):
        y = 86 - i * 30; d.add(String(x0 - 6, y + 8, n, fontName="Helvetica", fontSize=8.5, textAnchor="end"))
        for a, g in zip(s[:-1], np.clip(f(mid), 0, 1)):
            d.add(Rect(x0 + (a + 4) / 8 * w, y, w / 160 + .3, 24, fillColor=colors.Color(g, g, g), strokeColor=None))
        d.add(Rect(x0, y, w, 24, fillColor=None, strokeColor=colors.HexColor("#999999"), strokeWidth=.5))
    for k in range(-4, 5):
        x = x0 + (k + 4) / 8 * w; d.add(Line(x, 26, x, 22, strokeColor=colors.HexColor("#999999"), strokeWidth=.5))
        d.add(String(x, 13, f"{k:+d}" if k else "0", fontName="Helvetica", fontSize=7.5, textAnchor="middle"))
    d.add(String(x0 + w / 2, 2, "Scene brightness in stops from middle gray", fontName="Helvetica", fontSize=7.5, textAnchor="middle"))
    return d
GRID = np.linspace(0.002, 1, 2000)


def story():
    S.clear(); scan, prt = (v[0] for v in B.PROFILES.values()); r1, r2 = PR.RECIPES
    P("Kodalith for Lightroom", ParagraphStyle("t", parent=ss["Title"], fontSize=22, textColor=ACC))
    P(f"{B.INSPIRED} &nbsp;|&nbsp; Version {B.VERSION} &nbsp;|&nbsp; Guide {GUIDE_VERSION} &nbsp;|&nbsp; December 2026",
      ParagraphStyle("st", parent=BODY, alignment=1, textColor=colors.gray))
    P("PART 1 &nbsp;·&nbsp; USING IT", PART)
    P("Quick start", H1)
    NL(1, "Set the <b>white balance</b> so that grays are neutral. It matters more than usual in black and white: the film sees green and blue and is blind to "
          "red, so a warm balance changes how dark things come out.")
    NL(2, f"Pick <b>{scan}</b> or <b>{prt}</b> in the Profile Browser (group <b>{B.GROUP}</b>).")
    NL(3, "Set <b>Exposure</b> by eye. This is the main control. The film is so steep that Exposure decides what goes black and what goes white; one stop "
          "makes a different picture, and on the print a third of a stop shows.")
    NL(4, f"Optionally add <b>{PR.FS35}</b>, or do steps 2 and 4 in one click with a recipe, <b>{r1}</b> or <b>{r2}</b> (group <b>{PR.RGROUP}</b>).")
    P(f"The profiles (Profile Browser &gt; {B.GROUP})", H1)
    S.append(tbl([["Profile", "What it is"],
        [scan, "The main look. Kodalith developed in D-11, with the negative's whole density range scanned: deep blacks, clean whites and about 3 stops of "
               "gray between them. Punchy, but faces, stone and sky keep their tone."],
        [prt, "The same negative printed on ordinary grade 2 paper: nearly pure black and white, with about 1 stop of gray. A graphic look, good for "
              "buildings and silhouettes and hard on faces."]], [1.5, 5.5]))
    P("<b>How much of a scene stays gray.</b> The same steps of brightness through three profiles of this project:", ParagraphStyle("cap", parent=BODY, spaceBefore=8, keepWithNext=1))
    S.append(strips())
    P("<b>What the colors do.</b> Reds go black and oranges go dark. Yellows and greens come out light. Blue skies come out "
      "much as they do with the T-MAX 100 profiles.", ParagraphStyle("cl", parent=BODY, spaceBefore=8))
    P(f"Presets and recipes (Presets panel)", H1)
    S.append(tbl([["Name", "What it does"],
        [PR.FS35, "Kodalith's sharpness on a 35 mm frame, for any camera: Lightroom's sharpening off (0). The film held less fine detail there than a digital file. "
                  "It may also calm noise, which the steep curve enlarges."],
        [PR.FS45, "Kodalith's sharpness as a 4x5 sheet, for cameras without an anti-aliasing filter: Sharpening 10. With such a filter Lightroom's "
                  f"default already fits; use {PR.RESET}."],
        [PR.RESET, "Sharpening back to Lightroom's raw default (40 / 1.0 / 25) and Texture 0."],
        [f"{r1}, {r2}", f"Recipes: the profile + {PR.FS35}, in one click."]], [2.1, 4.9]))
    P("Using the LUTs in other apps", H1)
    P("Both profiles also come as .cube LUTs: <b>Kodalith_D-11_Scan.cube</b> and <b>Kodalith_D-11_Print.cube</b> (sRGB / Rec.709), and in the folders Display P3 "
      "and ProPhoto (ProPhoto RGB, gamma 1.8) with <b>_DisplayP3</b> or <b>_ProPhoto</b> added to the name. A .cube has no color-space tag: use the one that "
      "matches your document, and work in 16 bits.")
    P("<b>Results depend on the app.</b> The LUTs expect an image rendered like Lightroom's Adobe Standard; other apps' raw rendering "
      "can give different results. The presets and recipes are Lightroom-only.", NOTE)
    P("Installing", H1)
    P("In Lightroom Classic: Develop &gt; Profile Browser (+) &gt; Import Profiles for the profiles; Presets panel (+) &gt; Import Presets for the "
      "presets and recipes. When upgrading later, delete the earlier Kodalith files first; Lightroom can keep old versions on import.")
    P("Tips and known limits", H1)
    for t in ["<b>Use raw files.</b> The curve that gives the look also enlarges noise and the steps of 8-bit files. Strong reds can sparkle when Exposure is raised.",
              "<b>Want it softer?</b> Shadows and Highlights still work. The Amount slider blends toward the color photo, so below 100 some color returns.",
              "<b>The color response is another film's.</b> Kodak's sheet for Kodalith leaves its color sensitivity out, so these profiles use a sister Kodak film "
              "made for the same developers. Oranges and strong reds are where the real film may differ most.",
              "<b>No grain preset.</b> I found no grain figure for Kodalith, and in the scan its grain would hardly show: the same grain "
              "would look about a quarter as strong as in a T-MAX 100 print.",
              "<b>No softer version.</b> Photographers also developed Kodalith in softer developers such as D-76. I found no measured curve for that, so it isn't included."]:
        BL(t)
    P("PART 2 &nbsp;·&nbsp; BACKGROUND", PART)
    P("The film in brief", H1)
    P("Kodalith Ortho Type 3 was a graphic-arts film: extremely high contrast, very slow (Kodak rated it 8 in tungsten light and 12 under pulsed xenon, twice that in "
      "D-11), and handled under a red safelight because it does not see red. Printers used it for line and halftone negatives. In its "
      "own developer it gives almost nothing but black and white; in D-11, a hard general developer, it keeps some gray.")
    P("How the profiles were made", H1)
    for t in ["<b>Tone.</b> Kodak's data sheet TI1105 prints curves for Kodalith in D-11. I traced them from the sheet and use the 2-minute curve, the softest: "
              "its slope is 4.4, against about 9 in Kodalith developer and about 0.6 for an ordinary film.",
              "<b>Color.</b> The sensitivity of KODAK EL Camera Film (TI2104): strongest in green, weaker in blue, nearly blind past about 580 nm.",
              "<b>From your camera to the film.</b> Lightroom's default tone is undone to get back to scene light, and three weights turn each color into "
              "one exposure. On 100 measured skin tones not used in the fit, the median error is 0.04 stop; on 1,600 paint chips also 0.04, and 0.14 on the strong reds among them.",
              "<b>Scan and print.</b> The scan turns film density into brightness in a straight line, from clear film to the end of Kodak's curve. The print uses "
              "the same modeled grade 2 paper as the T-MAX 100 profiles. Middle gray stays where Lightroom has it.",
              "<b>Sharpness.</b> Glen Elie measured Kodalith's MTF at the Rochester Institute of Technology in 1977. His figures were set against a modeled camera "
              "sensor and Lightroom's measured sharpening. They were made on undeveloped film, so any edge effect from development is not in them.",
              "<b>Checks</b> (check.py, all automatic): the release rebuilds identically from the code; the tables match the model; grays never reverse; black, white and middle "
              "gray hold; the LUTs match the profiles; the sharpness settings follow from the measurements."]:
        BL(t)
    P("Choices where the data do not decide", H1)
    S.append(tbl([["What", "Choice", "Why"],
        ["Development", "D-11, 2 minutes", "The gentlest curve on Kodak's sheet for this film."],
        ["Scan", "Straight line over the full density range", "A real scan depends on its operator; this one adds nothing of its own."],
        ["Print", "Middle gray at film density 0.75", "A choice. Placed lower, on the gentler foot of the curve, the print would be a little softer."],
        ["Color response", "EL Camera Film", "The closest Kodak film with a published curve. A second one, Camera 2000, gives nearly the same result."]], [1.3, 2.2, 3.5]))
    P("Sources", H1)
    P("Kodak Polychrome Graphics: TI1105 KODALITH Ortho Films 2556, 6556, Type 3; TI2104 KODAK EL Camera Film; TI1995 KODAK Camera 2000 Film (all revised 7-01). G. C. Elie, "
      "Direct Measurement of the Optical Modulation Transfer Function of Non-Developed Emulsions, thesis, Rochester Institute of Technology, 1977. Tests: Munsell chip "
      "reflectances, University of Eastern Finland, and NIST Reference Data Set of Human Skin Reflectance (Cooksey, Allen and Tsai, 2017), as published by OwlMightyCh, film-scan-calibration (CC BY 4.0). Full "
      "history: CHANGELOG.md.", SMALL)
    P(TM, SMALL); P(LICENSE_LINE, SMALL)
    return S


def foot(c, d):
    c.saveState(); c.setFont("Helvetica", 7.5); c.setFillColor(colors.gray)
    c.drawRightString(7.75 * inch, 0.4 * inch, f"Kodalith for Lightroom - page {d.page}"); c.restoreState()


def main(out=None):
    out = out or os.path.join(HERE, "release", OUT_NAME)
    Doc(out, pagesize=letter, leftMargin=.75 * inch, rightMargin=.75 * inch, topMargin=.6 * inch, bottomMargin=.65 * inch,
        title="Kodalith for Lightroom", author="Mark Rouleau", subject=f"Guide {GUIDE_VERSION}, version {B.VERSION}",
        creator="kodalith/make_guide.py").multiBuild(story(), onFirstPage=foot, onLaterPages=foot)
    return out


if __name__ == "__main__":
    print(main(sys.argv[1] if len(sys.argv) > 1 else None))
