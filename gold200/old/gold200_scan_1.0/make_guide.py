"""make_guide.py 1.0 (2026-12-27) - writes release/Gold200_Scan_for_Lightroom_Guide.pdf.

Layout as kodalith/make_guide.py (gold accent). reportlab's invariant mode makes the PDF byte-for-byte reproducible, so check.py
rebuilds and compares it. The color patches are drawn from the shipped model.  Usage: python3 make_guide.py [OUT.pdf]"""
import importlib.util, os, sys
from reportlab import rl_config
rl_config.invariant = 1
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.platypus import Paragraph, SimpleDocTemplate, Table, TableStyle
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(HERE, fn)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
B = _load("scan_build", "build.py"); SM = B.SM

GUIDE_VERSION = "1.0"
OUT_NAME = "Gold200_Scan_for_Lightroom_Guide.pdf"
ss = getSampleStyleSheet(); ACC = colors.HexColor("#8a5a00")
H1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=15, spaceBefore=12, spaceAfter=5, textColor=ACC, keepWithNext=1)
BODY = ParagraphStyle("b", parent=ss["BodyText"], fontSize=9.2, leading=12.2, spaceAfter=4.5)
BUL = ParagraphStyle("bul", parent=BODY, leftIndent=12, bulletIndent=2, spaceAfter=3.5)
NUM = ParagraphStyle("num", parent=BODY, leftIndent=16, bulletIndent=2, spaceAfter=3)
CAP = ParagraphStyle("cap", parent=BODY, spaceBefore=8, keepWithNext=1)
PART = ParagraphStyle("part", parent=BODY, fontName="Helvetica-Bold", fontSize=10.5, textColor=colors.white, backColor=ACC, borderPadding=(4, 6, 4, 6), spaceBefore=12, spaceAfter=8, keepWithNext=1)
C = ParagraphStyle("c", parent=BODY, fontSize=8.5, leading=10.5, spaceAfter=0); CB = ParagraphStyle("cb", parent=C, fontName="Helvetica-Bold")
NOTE = ParagraphStyle("note", parent=BODY, backColor=colors.HexColor("#fdf4e0"), borderColor=ACC, borderWidth=.6, borderPadding=5, spaceBefore=8, spaceAfter=10)
SMALL = ParagraphStyle("small", parent=C, textColor=colors.gray, spaceBefore=4)
S = []
typo = lambda t: t.replace(" - ", " – ")
def P(t, st=BODY): S.append(Paragraph(typo(t), st))
def BL(t): S.append(Paragraph(typo(t), BUL, bulletText="•"))
def NL(n, t): S.append(Paragraph(typo(t), NUM, bulletText=f"{n}."))
def tbl(rows, widths):
    t = Table([[Paragraph(typo(c), CB if i == 0 else C) for c in r] for i, r in enumerate(rows)], colWidths=[w * inch for w in widths], repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f3e3bf")), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("GRID", (0, 0), (-1, -1), .4, colors.HexColor("#bbbbbb")),
                           ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)])); return t

PATCHES = [("Skin", (205, 155, 130)), ("Red", (175, 55, 50)), ("Yellow", (225, 190, 55)), ("Foliage", (90, 120, 60)), ("Cyan", (60, 150, 165)), ("Sky", (110, 155, 210)), ("Gray", (119, 119, 119)), ("Dark gray", (50, 50, 50))]
def patches():
    to = SM.SRGB_TO_PP; x = np.array([p[1] for p in PATCHES]) / 255; enc = SM.E(SM.D(x) @ to.T)
    back = lambda y: np.clip(SM.E(np.clip(SM.D(y) @ np.linalg.inv(to).T, 0, 1)), 0, 1)
    rows = [("Adobe Standard", x), ("Gold 200 Scan", back(SM.Scan()(enc))), ("Gold 200 Lab Print", back(B.GB.make_model("Gold200_EDGE")(enc)))]
    d = Drawing(504, 112); x0, w = 100, 49
    for i, (n, v) in enumerate(rows):
        y = 78 - i * 32; d.add(String(x0 - 6, y + 11, n, fontName="Helvetica", fontSize=8.5, textAnchor="end"))
        for j, c in enumerate(v): d.add(Rect(x0 + j * w, y, w - 2, 30, fillColor=colors.Color(*map(float, c)), strokeColor=None))
    for j, (n, _) in enumerate(PATCHES): d.add(String(x0 + j * w + w / 2 - 1, 3, n, fontName="Helvetica", fontSize=7.5, textAnchor="middle"))
    return d

def story():
    S.clear()
    P("Gold 200 Scan for Lightroom", ParagraphStyle("t", parent=ss["Title"], fontSize=22, textColor=ACC))
    P(f"{B.INSPIRED} &nbsp;|&nbsp; Version {B.VERSION} &nbsp;|&nbsp; Guide {GUIDE_VERSION} &nbsp;|&nbsp; December 2026", ParagraphStyle("st", parent=BODY, alignment=1, textColor=colors.gray))
    P("PART 1 &nbsp;·&nbsp; USING IT", PART)
    P("Quick start", H1)
    NL(1, "Set the <b>white balance</b> and <b>Exposure</b> as usual.")
    NL(2, f"Pick <b>{B.NAME}</b> in the Profile Browser (group <b>{B.GROUP}</b>).")
    NL(3, "For the brighter look of many lab scans, raise <b>Exposure</b> to about <b>+0.5</b>. The profile keeps Lightroom's middle gray.")
    NL(4, "Optionally add grain and sharpness from <b>Gold 200 for Lightroom</b>, a separate download: G200 Grain 35mm or G200 Grain 120, and G200 Film Sharpness.")
    P("What it looks like", H1)
    P("This is a Gold 200 negative scanned and inverted, the way most film photos are seen online today. Reds are bright and strong, yellows turn golden, skin turns a little redder, "
      "greens get a little darker, and cyans and blue skies are softer. Shadows are deep, with full black. The patches show typical colors through three profiles:", CAP)
    S.append(patches())
    P("Scan or Lab Print?", H1)
    S.append(tbl([["Profile", "What it is"],
        [B.NAME, "The negative without paper: moderate contrast, strong reds, soft cyans. Made to look like a scan, and an easier starting point for further editing."],
        ["Gold 200 Lab Print", "The same film printed on Kodak EDGE paper: more contrast and color, and the paper's own color shifts. It comes with Gold 200 for Lightroom."]], [1.5, 5.5]))
    P("Using the LUTs in other apps", H1)
    P("The profile also comes as .cube LUTs: <b>Gold200_Scan.cube</b> (sRGB / Rec.709), and in the folders Display P3 and ProPhoto (ProPhoto RGB, gamma 1.8) with <b>_DisplayP3</b> or "
      "<b>_ProPhoto</b> added to the name. A .cube has no color-space tag: use the one that matches your document, and work in 16 bits.")
    P("<b>Results depend on the app.</b> The LUTs expect an image rendered like Lightroom's Adobe Standard; other apps' raw rendering can give different results.", NOTE)
    P("Installing", H1)
    P("In Lightroom Classic: Develop &gt; Profile Browser (+) &gt; Import Profiles. When upgrading later, delete the earlier file first; Lightroom can keep old versions on import.")
    P("Tips and known limits", H1)
    for t in ["<b>Skies keep a natural blue hue, a little softer.</b> Many Gold scans online have cyan skies. That depends on overexposure and on how the lab scanned and balanced the frame, and it isn't part "
              "of this profile.",
              "<b>Want it stronger or weaker?</b> Use the Amount slider under the profile.",
              "<b>Very strong colors are held back.</b> The film's colors are shown inside sRGB, as in a lab's scan files.",
              "<b>Every lab's scans differ.</b> Scanners and operators change color and contrast from frame to frame. This profile is one plain inversion, not a copy of a particular scanner."]: BL(t)
    P("PART 2 &nbsp;·&nbsp; BACKGROUND", PART)
    P("How it was made", H1)
    for t in ["<b>From your camera to the film.</b> Lightroom's default tone is undone to get back to scene light. Kodak's film sensitivities then give the exposure of the film's three layers, using "
              "Adobe Standard's color measured for 46 cameras. Reds were also fitted to 649 measured paint chips.",
              "<b>The film's color.</b> While film develops, each layer affects the others. Kodak doesn't publish by how much, so six numbers were fitted to measurements of real Gold 200 negatives "
              "of color charts. Nothing pulls the result toward accurate color.",
              "<b>Contrast.</b> Kodak's characteristic curves for the film (publication E-7022), inverted with one constant contrast. Kodak's own curve shape stays in.",
              "<b>Checked against real negatives.</b> On three sets of charts from two rolls, the median difference between the model and the real negatives is 1.6, 1.7 and 2.4, where 2 is about a visible step. "
              "Without the six numbers it is 2.5 to 2.8. Fitted with each set left out in turn, the results are nearly the same (1.6, 1.8, 2.4).",
              "<b>Automatic checks</b> (check.py): the release rebuilds identically, grays stay neutral and never reverse, color steps are smooth, and the LUTs match the profile."]: BL(t)
    P("Choices where the data do not decide", H1)
    S.append(tbl([["What", "Choice", "Why"],
        ["Black", "Set at the clear film base", "Gives full black. A test with the film base left gray looked artificial."],
        ["Color space of the scan", "sRGB primaries", "Lab scan files are normally sRGB."],
        ["Just above black", "A small easing", "Without it, dark colors step too abruptly."],
        ["Middle gray", "Kept where Lightroom has it", "So Exposure works as with other profiles. Lab scans are often brighter."]], [1.6, 2.2, 3.2]))
    P("Sources and credits", H1)
    P("Film measurements: Paulo Cunha Martins - Alchemy Color, Athanor 2027, github.com/alchemy-color/athanor, CC BY-SA 4.0 (changes: six numbers fitted to them). Paint chips: Munsell reflectances from "
      "github.com/OwlMightyCh/film-scan-calibration, CC BY 4.0 (changes: reds fitted to them). Camera sensitivities: Academy Software Foundation, rawtoaces-data. Film and paper data: Kodak publications E-7022 and E-7020. "
      "Full history: CHANGELOG.md.", SMALL)
    P(B.TM_NOTICE + " Adobe, Lightroom and Camera Raw are trademarks of Adobe; the profile is independent and not made or endorsed by Adobe.", SMALL)
    P("Copyright 2026 Mark Rouleau. Profile, LUTs and this guide: CC BY-SA 4.0 (creativecommons.org/licenses/by-sa/4.0). You may use, share and adapt them with credit, under the same license. "
      "This differs from the project's other films. Code: MIT. See LICENSING.md.", SMALL)
    return S

def foot(c, d):
    c.saveState(); c.setFont("Helvetica", 7.5); c.setFillColor(colors.gray); c.drawRightString(7.75 * inch, .4 * inch, f"Gold 200 Scan for Lightroom - page {d.page}"); c.restoreState()

def main(out=None):
    out = out or os.path.join(HERE, "release", OUT_NAME)
    SimpleDocTemplate(out, pagesize=letter, leftMargin=.75 * inch, rightMargin=.75 * inch, topMargin=.6 * inch, bottomMargin=.65 * inch, title="Gold 200 Scan for Lightroom", author="Mark Rouleau",
        subject=f"Guide {GUIDE_VERSION}, version {B.VERSION}", creator="gold200_scan/make_guide.py").build(story(), onFirstPage=foot, onLaterPages=foot)
    return out

if __name__ == "__main__": print(main(sys.argv[1] if len(sys.argv) > 1 else None))
