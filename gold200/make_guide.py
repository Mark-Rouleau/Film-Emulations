"""make_guide.py 2.0 - writes release/Gold200_for_Lightroom_Guide.pdf (Gold 200 guide).

Layout as the Kodachrome guide (kodachrome/src/make_guide.py 1.44+): title, contents, Part 1 "Using it" (quick start,
the pieces, profiles, which profile, grain, LUTs, installing, tips and limits, FAQ), Part 2 "Background" (Gold 200 in
brief, how the profiles were made, choices, tried and not added, sources). Numbers in the text are this version's
measurements (README.md, CHANGELOG.md, check.py); build.py VERSION names the version. reportlab's invariant mode makes
the PDF byte-for-byte reproducible (no creation date), so check.py can rebuild and compare it.
Usage: python3 make_guide.py [OUT.pdf]          (default release/Gold200_for_Lightroom_Guide.pdf)
Revisions: 2.0 2026-12-28 (Gold 200 2.0: two profiles, Gold 200 Print and Gold 200 Scan; color patches drawn from the models; how they were
           made, tips, questions, choices and upgrading rewritten; 1.7 kept as old/make_guide_1.7.py).
           1.7 2026-12-25 (Gold 200 1.5: finer grain - table, strength, file size, choices, upgrading; 1.6 kept as old/make_guide_1.6.py).
           1.6 2026-12-23 (Gold 200 1.4: corrected reds; one profile - the warm and bright versions and their texts removed; printing
           and upgrading from 1.3; 1.5 kept as old/make_guide_1.5.py).
           1.5 2026-12-13 (Gold 200 1.3: a "Recipes" section with the three one-click recipes; quick start step 4 names them;
           1.4 kept as old/make_guide_1.4.py).
           1.4 2026-12-13 (Gold 200 1.2: preset names normalized across the films - G200 Reset (was G200 Grain Off; also Texture,
           Sharpening, vignette), new G200 Edge Burn and G200 Film Sharpness 120 AA, the "Fill flash" mask; grain table, film sharpness
           section, an "Edge burn and reset" section, quick start step 4, upgrade note; 1.3 kept as old/make_guide_1.3.py).
           1.3 2026-12-12 (Gold 200 1.1: G200 Film Sharpness - a "Film sharpness" section after the fill flash, quick start step 4,
           the no-acutance note and the FAQ answer replaced, a Choices row, Kodak 0087/00 in the sources; 1.2 kept as old/make_guide_1.2.py).
           1.2 2026-12-05 (Gold 200 1.0: G200 Fill Flash - a "Fill flash" section after the grain presets; no-acutance note in the grain list (no MTF data); two grain masks (were three); quick start reordered (Mark):
           exposure first with the Exposure slider only, other tone sliders at zero, then white balance, profile, presets; 1.1 kept as old/make_guide_1.1.py).
           1.1 2026-12-01 (Gold 200 0.13.1: ProPhoto LUTs are gamma 1.8, as ProPhoto RGB documents). 1.0 2026-11-30 first version (Gold 200 0.13.0; Mark: "lets build it and the guide"; Mark: "guide is ok").
           1.0 text corrected the same day, before release: preset names without "EDGE" (presets.py 1.7).
Requires reportlab.
"""
import os, sys
from reportlab import rl_config
rl_config.invariant = 1                                   # reproducible PDF (fixed dates and IDs)
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.graphics.shapes import Drawing, Rect, String
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build as B                                          # VERSION, INSPIRED, TM_NOTICE, profile names

GUIDE_VERSION = "2.0"
OUT_NAME = "Gold200_for_Lightroom_Guide.pdf"
TM = (B.TM_NOTICE.replace("Kodak, Gold, Endura, Ektacolor and Edge", "Kodak, Gold, Endura, Ektacolor, Edge and VISION3") +
      " Adobe, Lightroom and Camera Raw are trademarks of Adobe; the profiles are independent and not made or endorsed by Adobe.")
LICENSE_LINE = ("Copyright 2026 Mark Rouleau. Profiles, presets, recipes, LUTs and this guide: CC BY-SA 4.0 (creativecommons.org/licenses/by-sa/4.0). You may use, "
                "share and adapt them with credit, under the same license. Versions up to 1.5 stay under CC BY-NC 4.0. Build code: MIT. See LICENSING.md.")

ss = getSampleStyleSheet()
GOLD = colors.HexColor("#8a5a00")
H1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=15, spaceBefore=12, spaceAfter=5, textColor=GOLD, keepWithNext=1)
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=11.5, spaceBefore=9, spaceAfter=3, keepWithNext=1)
BODY = ParagraphStyle("b", parent=ss["BodyText"], fontSize=9.2, leading=12.2, spaceAfter=4.5)
BUL = ParagraphStyle("bul", parent=BODY, leftIndent=12, bulletIndent=2, spaceAfter=3.5)
NUM = ParagraphStyle("num", parent=BODY, leftIndent=16, bulletIndent=2, spaceAfter=3)
PART = ParagraphStyle("part", parent=BODY, fontName="Helvetica-Bold", fontSize=10.5, textColor=colors.white, backColor=GOLD,
                      borderPadding=(4, 6, 4, 6), spaceBefore=6, spaceAfter=8, keepWithNext=1)
C = ParagraphStyle("c", parent=BODY, fontSize=8.5, leading=10.5, spaceAfter=0)
CB = ParagraphStyle("cb", parent=C, fontName="Helvetica-Bold")
NOTE = ParagraphStyle("note", parent=BODY, backColor=colors.HexColor("#fbf3e1"), borderColor=GOLD, borderWidth=0.6, borderPadding=5,
                      spaceBefore=8, spaceAfter=10)
SMALL = ParagraphStyle("small", parent=C, textColor=colors.gray, spaceBefore=2)


def typo(t):
    return t.replace(" - ", " – ")                    # spaced hyphens -> en dashes


def tbl(rows, widths, head="#f3e6c8"):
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


PATCHES = [("Skin", (205, 155, 130)), ("Red", (175, 55, 50)), ("Yellow", (225, 190, 55)), ("Foliage", (90, 120, 60)), ("Cyan", (60, 150, 165)), ("Sky", (110, 155, 210)), ("Gray", (119, 119, 119)), ("Dark gray", (50, 50, 50))]
def patches():
    """Typical colors as Lightroom's default shows them and through the shipped models."""
    to = B.TO_PROPHOTO["sRGB"]; x = np.array([p[1] for p in PATCHES]) / 255; D_, E_ = B.MD.srgb_decode, B.MD.srgb_encode; enc = E_(D_(x) @ to.T)
    back = lambda y: np.clip(E_(np.clip(D_(y) @ np.linalg.inv(to).T, 0, 1)), 0, 1)
    rows = [("Adobe Standard", x)] + [(v[0], back(B.make_model(k)(enc))) for k, v in B.PROFILES.items()]
    d = Drawing(504, 112); x0, w = 100, 49
    for i, (n, v) in enumerate(rows):
        y = 78 - i * 32; d.add(String(x0 - 6, y + 11, n, fontName="Helvetica", fontSize=8.5, textAnchor="end"))
        for j, c in enumerate(v): d.add(Rect(x0 + j * w, y, w - 2, 30, fillColor=colors.Color(*map(float, c)), strokeColor=None))
    for j, (n, _) in enumerate(PATCHES): d.add(String(x0 + j * w + w / 2 - 1, 3, n, fontName="Helvetica", fontSize=7.5, textAnchor="middle"))
    return d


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
    P("Gold 200 for Lightroom", ParagraphStyle("t", parent=ss["Title"], fontSize=22, textColor=GOLD))
    P(f"{B.INSPIRED} &nbsp;|&nbsp; Version {B.VERSION} &nbsp;|&nbsp; Guide {GUIDE_VERSION} &nbsp;|&nbsp; December 2026",
      ParagraphStyle("st", parent=BODY, alignment=1, textColor=colors.gray))
    P("<b>Contents</b>", ParagraphStyle("ch", parent=C, spaceBefore=4, spaceAfter=2)); S.append(toc)

    # ------------------------------------------------------------------ PART 1
    P("PART 1 &nbsp;·&nbsp; USING IT", PART)
    P("Quick start", H1)
    NL(1, "Correct the <b>exposure</b> first, with Lightroom's Exposure slider only, so the midtones look right; leave Contrast, Highlights, Shadows, Whites and Blacks at zero - "
          "the profile supplies the tone.")
    NL(2, "Then set the <b>white balance</b> so that grays are neutral. The profiles expect a normally exposed, neutrally balanced photo.")
    NL(3, "Pick <b>Gold 200 Print</b> or <b>Gold 200 Scan</b> in the Profile Browser (group <b>Gold 200</b>). "
          "Lightroom sets the base rendering underneath it, so there is no need to choose Adobe Standard first.")
    NL(4, "Optionally add <b>one grain preset</b> for your negative size: <b>G200 Grain 35mm</b> or <b>G200 Grain 120</b>, and "
          "<b>G200 Fill Flash</b> where a near subject needs it, <b>G200 Film Sharpness</b> for the film's crispness (for 120 "
          "on a camera with an anti-aliasing filter: <b>G200 Film Sharpness 120 AA</b>) and <b>G200 Edge Burn</b> for a printer's burned edges. "
          "Or apply Gold 200 Print, grain and sharpness in one click with a recipe (group <b>Gold 200 Recipes</b>).")
    NL(5, "Only then make any creative changes; every slider still works with the profile, but the tone sliders reshape the film's curve.")
    P("<b>How the pieces fit together.</b> The <b>profile</b> is the film, printed or scanned: it alone sets Gold 200's color and tone, "
      "and the photo looks right with the profile and nothing else. The <b>grain presets</b> are optional; they set only the grain "
      "sliders and two grain masks. <b>G200 Film Sharpness</b> is optional too; it sets only Texture and Sharpening. <b>G200 Reset</b> undoes every preset's settings (not masks). The <b>LUTs</b> carry the profile to other apps.")

    P("The profiles (Profile Browser &gt; Gold 200)", H1)
    S.append(tbl([["Profile", "What it is", "Good for"],
        ["Gold 200 Print", "The negative printed on Kodak EDGE paper, the everyday paper of most photo labs. More contrast, full color, soft highlights.", "The look of a lab print; photos you want finished in one step"],
        ["Gold 200 Scan", "The same negative scanned and inverted, without paper. Moderate contrast, strong reds, golden yellows, soft cyans and skies.", "The look of film photos shared online; further editing"]], [1.3, 3.6, 2.1]))
    P("Both start from the same film model, which was fitted to measurements of real Gold 200 negatives. Both are Look profiles, so they work with any camera "
      "Lightroom supports. The patches show typical colors:", ParagraphStyle("cap", parent=BODY, spaceBefore=8, keepWithNext=1))
    S.append(patches())
    P("<b>New in 2.0.</b> Gold 200 Print replaces Gold 200 Lab Print. It has the same contrast and gray scale, but its film color now comes from real negatives instead of "
      "data sheets alone. Reds, skin and yellows are a little stronger, and sunlit greens are a little quieter. "
      "Gold 200 Scan, until now a separate download, is included. In both, sunlit leaves stay green instead of turning gold.")
    P("<b>Want it warmer, lighter or weaker?</b> Use <b>Temp</b>, <b>Exposure</b> and the profile's <b>Amount</b> slider. For the brighter look of many lab scans, set Gold 200 Scan "
      "and raise Exposure to about <b>+0.5</b>.")
    P("<b>Making real prints.</b> The profiles have full black, so they work for the screen and for paper: your paper adds its own, lighter black. "
      "Soft proof and print as usual.", NOTE)

    P("Grain presets", H1)
    S.append(tbl([["Preset", "Grain at middle gray", "Use"],
        ["G200 Grain 35mm", "Amount 38, Size 25, Roughness 50", "Photos meant to look like 35 mm Gold 200"],
        ["G200 Grain 120", "Amount 27, Size 25, Roughness 50", "Medium format (6x6) - finer, as the bigger negative is enlarged less"],
        ["G200 Reset", "Amount 0", "Removes the global grain and every other preset's settings (see below for the masks)"]],
        [1.7, 2.2, 3.1]))
    for t in ["<b>For both profiles.</b> The grain was set for the print; on the scan it follows the tones almost as closely.",
              "<b>Fine grain.</b> The presets use Lightroom's grain Size 25, close to what a model of film grain in an enlarged print gives.",
              "<b>Strength from Kodak's data.</b> Kodak rates Gold 200's grain with its Print Grain Index. For a 4x6 in. print seen from 14 in., "
              "that is about 1.7 times (35 mm) and 1.3 times (120) the grain you would just notice. The \"just noticeable\" level was measured "
              "in a blind test on Lightroom's own grain (one viewer). Bigger prints of real film show more grain: raise the Amount for that look.",
              "<b>Adjust for file size.</b> The presets are set for files of about 24 MP. Lightroom shows the same grain about 37 % stronger on a "
              "12 MP file and 16 % weaker on a 42 MP file. To match, set the grain preset's Amount slider to about 75 for 12 MP or 120 "
              "for 42 MP. The recipes have no Amount slider: there, use the Amount of the two grain masks.",
              "<b>Grain follows tone,</b> as on a print from a negative: strongest in the midtones, fading in the highlights and the deepest "
              "shadows. Each preset adds two masks (\"Grain midtones\", \"Grain highlights\") to do this.",
              "<b>Changing grain presets:</b> a preset cannot delete masks, so delete the two \"Grain ...\" masks in the Masking panel "
              "before applying another grain preset. G200 Reset clears the global grain, not the masks."]:
        BL(t)

    P("Fill flash", H1)                                                                    # 1.2 (1.0)
    P("<b>G200 Fill Flash</b> lights near subjects the way an on-camera fill flash does, falling off toward the edges of the frame. "
      "Its mask intersects Lightroom's Depth Range (the nearest part of each photo's depth) with a large radial. Exposure +0.77 is the "
      "light a flash about half a stop under the ambient light adds where the sun already falls; Shadows +85 lifts the shaded parts of "
      "the subject more, as added light does. No color change: flash on daylight film is neutral. It is a photo technique, not film "
      "data, and its strength was chosen in test photos. On a scene with no near subject the foreground gets the "
      "light. Needs a recent Lightroom with Depth Range masking. To remove it, delete the Fill flash mask in the Masking panel.")
    P("<b>Flash power</b> is the Fill flash mask's Amount slider in the Masking panel: lower it for a weaker flash, raise it for a stronger one. <b>It is a starting point:</b> move or rotate the radial gradient, change the feathering of the depth mask, or widen the radial's feather for the best result on each photo.")

    P("Film sharpness", H1)                                                                # 1.3 (1.1)
    P("<b>G200 Film Sharpness</b> gives the photo Gold 200's crispness: <b>Texture +30</b> and <b>Sharpening 0 / 1.0 / 25</b> "
      "(Lightroom's raw default is 40 / 1.0 / 25). It is optional; the profiles look right without it.")
    for t in ["<b>From Kodak's data.</b> Kodak published Gold 200's MTF (how much detail of each size the film keeps) in Germany in 2000, "
              "for KODAK FARBWELT 200, the same film sold there under another name; the current US data sheet has no MTF. The film's edge "
              "effect lifts medium-fine detail well above 100 % (138 % at 15 cycles/mm, 100 % at 40), so Gold 200 looks crisper than a "
              "plain digital file in medium detail - the opposite of Kodachrome, whose sharpness preset softens.",
              "<b>Tuned for a print.</b> The negative alone would call for Texture +46. An enlarger and paper soften the finest detail; "
              "Kodak gives no data for that, so it was estimated, and Texture +30 was chosen in test photos within that estimate. "
              "Sharpening 0 leaves the finest detail unsharpened, as a print does.",
              "<b>Any 35 mm camera.</b> Fitted for 12-42 MP files, with or without an anti-aliasing filter, and for 120 negatives on "
              "cameras without one. Lightroom's Texture and Sharpening responses were measured on exported test charts.",
              "<b>120 on a camera with an anti-aliasing filter: G200 Film Sharpness 120 AA</b> (Texture +28, Sharpening 30 / 1.0 / 25). "
              "A 120 negative is enlarged less, so it holds more fine detail than such a camera records, and with no sharpening the "
              "result fell short of even Lightroom's default; some sharpening brings it back. The two settings differ about as much as "
              "T-MAX 100's presets for cameras with and without the filter.",
              "<b>They replace</b> your Texture and Sharpening Amount, Radius and Detail (Sharpening Masking is left alone). "
              "<b>G200 Reset</b> undoes them."]:
        BL(t)

    P("Recipes", H1)                                                                       # 1.5 (1.3)
    P("A recipe applies <b>Gold 200 Print</b>, the grain preset for your negative and the film sharpness preset for your camera "
      "in one click (group <b>Gold 200 Recipes</b>):")
    for t in ["<b>G200 35mm</b>: G200 Grain 35mm + G200 Film Sharpness - a 35 mm negative, any camera.",
              "<b>G200 120 No-AA</b>: G200 Grain 120 + G200 Film Sharpness - a 120 negative, a camera without an anti-aliasing filter.",
              "<b>G200 120 AA</b>: G200 Grain 120 + G200 Film Sharpness 120 AA - a 120 negative, a camera with one.",
              "Each recipe is exactly its parts and uses the grain preset's own masks, so applying that grain preset afterwards should "
              "not add a second set. Not included: edge burn and fill flash (taste, and each photo). No Amount slider. "
              "G200 Reset undoes the settings; delete the grain masks in the Masking panel."]:
        BL(t)

    P("Edge burn and reset", H1)                                                           # 1.4 (1.2)
    for t in ["<b>G200 Edge Burn</b> darkens the edges and corners a little, the way printers gave a print's borders extra exposure "
              "to hold the eye in the frame. It uses Lightroom's Post-Crop Vignette (Color Priority, so hues hold) and follows your crop; "
              "the same setting as T-MAX 100's edge burn. A printing technique and a matter of taste, not film data: use its Amount "
              "slider. It replaces any post-crop vignette already on the photo.",
              "<b>G200 Reset</b> sets Grain, Texture, Sharpening (the raw default, 40 / 1.0 / 25) and Post-Crop Vignette back to "
              "Lightroom's defaults and leaves the profile and white balance alone. <b>It cannot remove masks:</b> delete the "
              "\"Grain ...\" masks and the \"Fill flash\" mask in the Masking panel. It replaces G200 Grain Off, which reset the grain only."]:
        BL(t)

    P("Using the LUTs in other apps", H1)
    P("The folder <b>LUTs (cube)</b> holds both profiles as .cube files: <b>sRGB</b> (top of the folder - also right for Rec.709 "
      "video), <b>Display P3</b> and <b>ProPhoto</b> (subfolders), named Gold200_Print and Gold200_Scan. A LUT carries the profile only, not the grain.")
    P("<b>Results depend on the app.</b> A LUT changes whatever picture the app hands it, and every raw editor renders a raw file its own way. "
      "The LUTs were built on Lightroom's rendering, so in another app they can look different. For the look as designed, use the Lightroom "
      "profiles; elsewhere, treat the LUTs as a starting point and judge by eye.", NOTE)
    for t in ["<b>A neutral, finished rendering.</b> Apply the LUT to an image that looks like Lightroom's standard rendering of a raw file "
              "(normal contrast and saturation, white balance neutral) - not to log or flat video, not on top of a punchy camera style.",
              "<b>Lens correction first,</b> where the app does not correct vignetting automatically: the contrast deepens dark corners.",
              "<b>The version that matches the document.</b> A .cube cannot say which color space it is in. Use the sRGB set in sRGB documents and "
              "Rec.709 video, the Display P3 set in Display P3 documents and the ProPhoto set (gamma 1.8) in ProPhoto RGB documents. The print's wide colors are "
              "in the Display P3 and ProPhoto versions.",
              "<b>Photoshop:</b> Layer &gt; New Adjustment Layer &gt; Color Lookup &gt; Load 3D LUT. <b>Affinity Photo:</b> a LUT adjustment layer. "
              "<b>Video:</b> the sRGB set, after any log-to-Rec.709 conversion. Lower the layer opacity to dial the look back."]:
        BL(t)

    P("Installing and upgrading", H1)
    NL(1, "Quit Lightroom. If you installed an earlier version, delete the old Gold 200 files first (Gold200_Scan.xmp and G200_*.xmp, "
          "also inside subfolders) - Lightroom can keep old versions when new ones are added. <b>Keep Gold200_EDGE.xmp</b> if you edited photos with Gold 200 Lab Print.")
    NL(2, "Copy the files from <b>Profiles</b>, <b>Presets</b> and <b>Recipes</b> into Camera Raw's Settings folder - Windows: "
          "%APPDATA%\\Adobe\\CameraRaw\\Settings; macOS: ~/Library/Application Support/Adobe/CameraRaw/Settings - and restart Lightroom. "
          "(Or use File &gt; Import Develop Profiles and Presets with the zip.)")
    NL(3, "The profiles appear in the Profile Browser under <b>Gold 200</b>, the grain presets in the Presets panel under <b>Gold 200</b>.")
    P("<b>From Gold 200 1.5 or earlier:</b> Gold 200 Print is a new profile with its own ID, so photos edited with Gold 200 Lab Print do not change. Keep Gold200_EDGE.xmp "
      "installed for them (and the warm and bright files of 1.3, if you used them). To move a photo to the new print, pick Gold 200 Print. Presets and recipes keep their names; the grain is the same as in 1.5. "
      "A photo from 1.4 or earlier keeps its older, coarser grain until you delete its two \"Grain ...\" masks and apply the grain preset again.")
    P("<b>From Gold 200 Scan 1.0:</b> the scan keeps its ID, so photos edited with it take on the corrected greens. Only yellow-greens and greens change. "
      "To keep an old edit exactly, export it first. Older versions stay available on the project's releases page.")

    kl0 = len(S)
    P("Tips and known limits", H1)
    for t in ["<b>Leaves vary by camera.</b> Lightroom's standard rendering turns foliage toward yellow, by a different amount for each camera. The profiles take out the average "
              "of 46 cameras. If leaves look too yellow or too green with yours, adjust the Yellow and Green Hue sliders in the Color Mixer.",
              "<b>Greens in the print</b> have the same color as in Gold 200 Scan, with the print's contrast. Kodak's paper data alone would make shaded leaves nearly gray.",
              "<b>Skies.</b> The print turns blue skies toward cyan; the scan keeps their hue and softens them. The strongly cyan skies of many online scans depend on "
              "overexposure and on how a lab balanced the frame, and are not part of these profiles.",
              "<b>Every lab's scans differ.</b> Gold 200 Scan is one plain inversion, not a copy of a particular scanner. Its colors stay inside sRGB, as in a lab's files.",
              "<b>Very bright saturated colors</b> (neon signs, monitor-primary greens and blues) can render lighter or shift, as the film's layers "
              "see them; colors more saturated than any real surface are treated as the most saturated real color of the same hue.",
              "<b>Some unusual colors</b> with sharp spectral bands can differ from the real film by a noticeable amount: a camera's three color values "
              "cannot tell them apart, so no profile can.",
              "<b>Lightroom presets set fixed values.</b> Applying a preset replaces your own values for the same sliders.",
              "<b>Underexposed or overexposed by a stop or two?</b> Correct it with Exposure first. A lab printing such a negative corrects it "
              "too - Gold's -2 / +3 stop latitude is why."]:
        BL(t)
    S[kl0:] = [KeepTogether(S[kl0:])]

    P("Questions", H1)
    for q, a in [("Why don't the greens look neon, like some Gold 200 looks?",
                  "Kodak's data don't support it. Measured against Lightroom's default rendering, most greens of natural surfaces keep their "
                  "saturation and hue; sunlit foliage looks vivid because it is vivid in the scene. Neon greens in many photos online "
                  "come from scanning and editing."),
                 ("Print or scan?",
                  "Try both. The print is more contrasty and colorful and has the paper's own color shifts. The scan is softer and easier to edit further."),
                 ("Is this measured on real Gold 200?",
                  "Partly. How the film's layers act on each other was fitted to measured negatives of color charts, and paint chips set the reds. Contrast, paper and dyes come from "
                  "Kodak's data sheets. The print was not checked against a real Gold print."),
                 ("Is there an overexposed or underexposed version?",
                  "Tested and left out. A lab corrects the printing for exposure, and Gold's latitude does the rest: a negative 3 stops overexposed "
                  "printed normally differs by about 1 Oklab unit (x100), barely visible side by side and mostly in bright skies; 2 stops under "
                  "mainly darkens the deepest shadows slightly."),
                 ("Why no halation or glow presets?",
                  "Kodak publishes no halation data for Gold 200, and the film has an anti-halation layer. Anything added would be "
                  "guesswork. (Sharpness has data: see G200 Film Sharpness.)"),
                 ("Do I need the grain presets?", "No. The profiles are complete without them; grain is a matter of taste and viewing size.")]:
        S.append(KeepTogether([Paragraph(typo(f"<b>{q}</b>"), BODY), Paragraph(typo(a), BUL)]))

    # ------------------------------------------------------------------ PART 2
    P("PART 2 &nbsp;·&nbsp; BACKGROUND: HOW THE PROFILES WERE MADE", PART)
    P("For readers who want the detail. Nothing here is needed to use the profiles.")
    P("Gold 200 in brief", H1)
    P("Kodak Gold is Kodak's consumer color negative film, introduced in 1988. Gold 200 is the everyday ISO 200 version, made for daylight "
      "and flash, with an exposure latitude Kodak gives as 2 stops under to 3 stops over. In 2022 it returned in 120 roll film as Kodak "
      "Professional Gold 200, the first 120 Gold since 1997. Kodak's data sheet E-7022 covers both formats as one film and "
      "lists the papers it is made to print on, Kodak's EKTACOLOR EDGE among them - the paper this emulation prints on.")

    P("How the profiles were made", H1)
    P("Each profile receives Lightroom's standard rendering of the photo and returns the print or the scan. Steps 1 to 4 are the same for both.", BODY)
    for n, t in enumerate([
            "<b>Back to the scene.</b> Lightroom's rendering is taken back to scene light through Lightroom's own measured tone curve (Adobe Standard).",
            "<b>Greens straightened.</b> Adobe Standard turns leaves toward yellow. The average turn over 46 cameras in sunny and cloudy light, up to 6.1 degrees of hue, is taken out. Film adds its own shift toward yellow, "
            "and with both, sunlit leaves turned gold.",
            "<b>The film's exposure.</b> Each of the film's three layers is exposed according to Kodak's spectral-sensitivity curves. A camera gives three numbers, not a spectrum, so this is predicted from "
            "real reflectance spectra of similar color and from Adobe Standard's color for the 46 cameras. Reds were also fitted to 649 measured paint chips.",
            "<b>The film's color.</b> While film develops, each layer affects the others. Kodak doesn't publish by how much, so six numbers were fitted to measurements of real Gold 200 negatives of color charts. "
            "Nothing pulls the result toward accurate color.",
            "<b>The print.</b> The negative is printed with 18 % gray neutral at middle gray, as a lab sets up its printer, on EDGE paper: Kodak's curves (Status A, converted to dye amounts per ANSI/ISO 5-3) "
            "and dye spectra under D50 light. The paper's dark gray black is stretched to display black by brightness alone. Lab Print stretched each color channel by itself, which made dark colors too strong. "
            "Greens then take the scan's hue and strength.",
            "<b>The scan.</b> The negative is inverted through its own grays with one constant contrast, with black at the clear film base, and shown in the sRGB primaries."], 1):
        NL(n, t)
    P("<b>Checked against real negatives.</b> On three sets of charts from two rolls, the median difference between the film model and the real negatives, read as a scan, is 1.6, 1.7 and 2.4, where 2 is about a visible step. "
      "Without the six numbers it is 2.5 to 2.8. Fitted with each set left out in turn, the results are nearly the same (1.6, 1.8, 2.4).")
    P("Kodak's curves were read straight from the vector paths of the PDF data sheets, not traced by hand. Every shipped file is rebuilt and "
      "checked automatically: neutral grays, smooth color gradients (no steps or jumps through any hue), and LUTs matching the profiles.")

    P("Choices where the data do not decide", H1)
    S.append(tbl([["Choice", "What was chosen", "Why"],
        ["Paper", "Kodak EKTACOLOR EDGE", "The everyday lab paper; one of the papers Kodak lists for Gold 200. Its softer, longer tone scale also "
                                         "explains part of Gold's lighter look in prints."],
        ["Print black", "Stretched by brightness", "A display's black is deeper. This keeps dark colors in proportion."],
        ["Print greens", "The scan's color", "Checked on real negatives; the paper model never on a print."],
        ["Scan black", "Set at the clear film base", "Gives full black. With the film base left gray, it looked artificial."],
        ["Scan colors", "sRGB primaries", "Lab scan files are normally sRGB."],
        ["Middle gray", "As in Lightroom", "So Exposure works as with other profiles."],
        ["Gray balance", "Neutral", "Kodak designs film and paper to print a neutral scale; the digitized curves leave a slight crossover."],
        ["Viewing light", "D50 (5000 K)", "ProPhoto's white; within Kodak's viewing range for EDGE."],
        ["Grain size", "Size 25", "Modeled on film grain in an enlarged print, not checked against a real Gold print. Size 70 (to 1.4) looked blotchy on skin."],
        ["Grain reference view", "4x6 in. print", "A size Kodak gives the index for. Chosen after comparing test presets."],
        ["Film sharpness", "Texture +30, Sharpening 0", "Kodak's MTF gives the negative (+46); the print's softening has no data, so +30 "
                                                        "was chosen in test photos within an estimate of it."],
        ["Film sharpness, 120 AA", "Texture +28, Sharpening 30", "The best fit to the same estimate for 120 on cameras with an anti-aliasing filter; "
                                                                 "added because it differs as much as T-MAX's two camera settings."],
        ["Edge burn", "Post-Crop Vignette -15", "A printing technique, not film data; the same setting as T-MAX 100's."]],
        [1.3, 1.6, 4.1]))

    P("Tried and not added", H1)
    for t in ["<b>Endura Premier paper</b> (0.1.0-0.12.0): Kodak's premium paper, with a harder, denser print. Dropped in 0.13.0 in favor of "
              "the everyday lab paper, which suits a consumer film.",
              "<b>Layer effects from a patent</b> (0.9.0-0.10.0): too saturated, and dropped. The real negatives now supply the numbers.",
              "<b>A spectral negative</b> (0.12.0): stand-in dye spectra from Kodak's VISION3 250D. Against Gold 200 scans the earlier color fit "
              "better (0.12.0 rendered light skin about 17 degrees rosier and blue skies about 12 degrees more cyan), so 0.13.0 returned to it.",
              "<b>A re-measured Lightroom tone curve</b>: a synthetic raw file showed that Lightroom rolls highlights off further than the "
              "curve these profiles use. Built on it, the profiles looked almost the same, but a white sky turned cyan, so the original curve stays.",
              ]:
        BL(t)

    P("Sources", H1)
    P("Film measurements: Paulo Cunha Martins - Alchemy Color, Athanor 2027, github.com/alchemy-color/athanor, CC BY-SA 4.0 (changes: six numbers fitted to them). Paint chips: Munsell reflectances from "
      "github.com/OwlMightyCh/film-scan-calibration, CC BY 4.0 (changes: reds fitted to them). Camera sensitivities: Academy Software Foundation, rawtoaces-data.", SMALL)
    P("Kodak publications E-7022 (Kodak Gold 200 / Professional Gold 200 film), E-7020 (EKTACOLOR EDGE paper), E-4070 (Endura Premier paper, "
      "earlier versions), E-58 (print grain index), 0087/00 (KODAK FARBWELT Film, Germany, 2000: Gold 200's MTF); ANSI/ISO 5-3-1995 (Status A densitometry); Kodak patents US 4,830,954 (interlayer effects) and US 5,629,769 (grain steps); "
      "Zwick, SMPTE Journal 86(6), 1977 (visible grain differences); the Academy RAW-to-ACES reflectance set via the open-source colour-science "
      "package (testing only); Adobe's DNG specification. Full revision history: CHANGELOG.md.", SMALL)
    P(TM, SMALL)
    P(LICENSE_LINE, SMALL)
    return S


def foot(c, d):
    c.saveState(); c.setFont("Helvetica", 7.5); c.setFillColor(colors.gray)
    c.drawRightString(7.75 * inch, 0.4 * inch, f"Gold 200 for Lightroom - page {d.page}"); c.restoreState()


def main(out=None):
    out = out or os.path.join(HERE, "release", OUT_NAME)
    Doc(out, pagesize=letter, leftMargin=.75 * inch, rightMargin=.75 * inch, topMargin=.6 * inch, bottomMargin=.65 * inch,
        title="Gold 200 for Lightroom", author="Mark Rouleau", subject=f"Guide {GUIDE_VERSION}, version {B.VERSION}",
        creator="gold200/make_guide.py").multiBuild(story(), onFirstPage=foot, onLaterPages=foot)
    return out


if __name__ == "__main__":
    print(main(sys.argv[1] if len(sys.argv) > 1 else None))
