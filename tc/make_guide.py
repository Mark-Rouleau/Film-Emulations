"""make_guide.py 2.3 - writes release/TC_for_Lightroom_Guide.pdf (TC guide).

Layout as the Gold 200 guide (gold200/make_guide.py 1.2): title, contents, Part 1 "Using it" (quick start, profiles,
which profile, LUTs, installing, tips and limits, questions), Part 2 "Background" (the process in brief, how the profiles
were made, choices, tried and not added, sources). Numbers are this version's (README.md, CHANGELOG.md, check.py).
reportlab's invariant mode makes the PDF byte-for-byte reproducible, so check.py can rebuild and compare it.
Usage: python3 make_guide.py [OUT.pdf]
Revisions: 1.0 2026-12-08 first version (TC 1.0).
           1.1 2026-12-11 TC 1.1: the lightness correction (Part 2, choices table, tips); 1.0 kept as old/make_guide_1_0.py.
           2.0 2026-12-12 TC 2.0: TC-Print and TC-Theater, TC-Standard retired, the tone fitted to the 1953 gray scale, the
                          theater step; 1.1 kept as old/make_guide_1_1.py.
           2.1 2026-12-13 TC 2.1: TC Fill Flash (quick start, how the pieces fit, a "Fill flash" section, installing); the green
                          filter row cites Troland's 1931 diary; 2.0 kept as old/make_guide_2_0.py.
           2.3 2026-12-19 TC 2.3: TC Film Sharpness values (-54; -52 / -53 / -57 by file size); 2.2 kept as old/make_guide_2_2.py.
           2.2 2026-12-15 TC 2.2: TC Film Sharpness and TC Grain (quick start, how the pieces fit, a "Film sharpness and grain"
                          section, installing, tips, choices, sources); 2.1 kept as old/make_guide_2_1.py.
           2.2 2026-12-15 (before release; the first 2.2 guide kept as old/make_guide_2_2a.py) TC Grain -> TC Grain 35mm (naming
                          rule); "why a sharpness preset softens" paragraph (Mark); a "Recipes" section and the recipes in the
                          quick start, how the pieces fit and installing.
"""
import os, sys
from reportlab import rl_config
rl_config.invariant = 1
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, KeepTogether
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build as B

GUIDE_VERSION = "2.3"
OUT_NAME = "TC_for_Lightroom_Guide.pdf"
TM = (B.TM_NOTICE + " Nor is it affiliated with the George Eastman Museum. Adobe, Lightroom and Camera Raw are trademarks of "
      "Adobe; the profiles are independent and not made or endorsed by Adobe.")
LICENSE_LINE = ("Copyright 2026 Mark Rouleau. Profiles, LUTs and this guide: CC BY-NC 4.0 (no resale). Build code: MIT. "
                "See LICENSING.md.")

ss = getSampleStyleSheet()
ACC = colors.HexColor("#8a1c2b")
H1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=15, spaceBefore=12, spaceAfter=5, textColor=ACC, keepWithNext=1)
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=11.5, spaceBefore=9, spaceAfter=3, keepWithNext=1)
BODY = ParagraphStyle("b", parent=ss["BodyText"], fontSize=9.2, leading=12.2, spaceAfter=4.5)
BUL = ParagraphStyle("bul", parent=BODY, leftIndent=12, bulletIndent=2, spaceAfter=3.5)
NUM = ParagraphStyle("num", parent=BODY, leftIndent=16, bulletIndent=2, spaceAfter=3)
PART = ParagraphStyle("part", parent=BODY, fontName="Helvetica-Bold", fontSize=10.5, textColor=colors.white, backColor=ACC,
                      borderPadding=(4, 6, 4, 6), spaceBefore=6, spaceAfter=8, keepWithNext=1)
C = ParagraphStyle("c", parent=BODY, fontSize=8.5, leading=10.5, spaceAfter=0)
CB = ParagraphStyle("cb", parent=C, fontName="Helvetica-Bold")
NOTE = ParagraphStyle("note", parent=BODY, backColor=colors.HexColor("#f8e9ea"), borderColor=ACC, borderWidth=0.6, borderPadding=5,
                      spaceBefore=8, spaceAfter=10)
SMALL = ParagraphStyle("small", parent=C, textColor=colors.gray, spaceBefore=4)


def typo(t):
    return t.replace(" - ", " – ")


def tbl(rows, widths, head="#f1d9dc"):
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
    prn, thr = B.PROFILES["TC_Print"][0], B.PROFILES["TC_Theater"][0]
    P("TC for Lightroom", ParagraphStyle("t", parent=ss["Title"], fontSize=22, textColor=ACC))
    P(f"{B.INSPIRED} &nbsp;|&nbsp; Version {B.VERSION} &nbsp;|&nbsp; Guide {GUIDE_VERSION} &nbsp;|&nbsp; December 2026",
      ParagraphStyle("st", parent=BODY, alignment=1, textColor=colors.gray))
    P("<b>Contents</b>", ParagraphStyle("ch", parent=C, spaceBefore=4, spaceAfter=2)); S.append(toc)

    # ------------------------------------------------------------------ PART 1
    P("PART 1 &nbsp;·&nbsp; USING IT", PART)
    P("Quick start", H1)
    NL(1, "Correct the <b>exposure</b> first, with Lightroom's Exposure slider only; leave Contrast, Highlights, Shadows, Whites and Blacks at zero - "
          "the profile supplies the print's tone.")
    NL(2, "Set the <b>white balance</b> so that grays are neutral. Technicolor balanced everything to daylight and printed a gray neutral.")
    NL(3, f"Pick <b>{prn}</b> or <b>{thr}</b> in the Profile Browser (group <b>TC</b>). Lightroom sets the base rendering underneath, "
          "so there is no need to choose Adobe Standard first.")
    NL(4, "Optionally add <b>TC Film Sharpness</b> and <b>TC Grain 35mm</b> for the softness and texture of a projected print, and "
          "<b>TC Fill Flash</b> where a near subject needs light (Presets panel, group <b>TC</b>). Or do steps 3 and 4 in one click with a "
          "recipe, <b>TC Print 35mm</b> or <b>TC Theater 35mm</b> (group <b>TC Recipes</b>).")
    NL(5, "Only then make creative changes; every slider still works with the profile.")
    P("<b>How the pieces fit together.</b> The <b>profile</b> is the camera, the print and the projection: it alone sets the color and tone. "
      "The optional presets each work through one mask and change nothing else: <b>TC Film Sharpness</b> softens fine detail as a "
      "dye-transfer print did, <b>TC Grain 35mm</b> adds the print's grain where it showed (plus a little overall), <b>TC Fill Flash</b> adds light to near subjects. "
      "A <b>recipe</b> is a profile with TC Film Sharpness and TC Grain 35mm, in one click. The <b>LUTs</b> carry the same look to other apps.")

    P("Profiles (Profile Browser &gt; TC)", H1)
    S.append(tbl([["Profile", "What it is"],
        [prn, "The print as measured: a three-strip dye-transfer print whose gray scale matches Technicolor's own 1953 measurement of "
              "a print (dense midtones, a dye-transfer toe, highlights kept)."],
        [thr, "The same print as an audience saw it: a dark theater makes a print look lighter and softer than its densities, and this "
              "profile shows that appearance on a monitor. Lighter shadows and midtones; the same hues and saturation; black and white unchanged."]],
        [1.6, 5.4]))
    P("Both are wide-color profiles: the dyes can print colors beyond sRGB (for ordinary sRGB photos under 1 % of colors, "
      "more for wide-gamut raw files), and the ProPhoto table keeps them. They are Look profiles, so they work with any camera Lightroom supports, and the Amount slider blends them.")

    P("Which profile?", H1)
    for t in [f"<b>{prn}</b> - the print itself: deep midtones, strong reds, yellows and blue-violets, greens leaning slightly toward "
              "yellow, blue skies at about Lightroom's own hue, deeper blues leaning violet. Best for prints on paper and for the most "
              "authentic density.",
              f"<b>{thr}</b> - the remembered look on screen: the same print as it looked from a theater seat. Shadows and foliage open up "
              "without losing the print's color. Best for viewing on a monitor or when the print looks too heavy.",
              "Neither profile adds saturation to the scene. Technicolor's color came from the dyes and from what was put in front of the "
              "camera: costumes, sets and makeup chosen for the process. A plain scene gives a plain picture."]:
        BL(t)

    P("Fill flash", H1)                                                                        # 2.1
    P("<b>TC Fill Flash</b> lights near subjects the way an on-camera fill flash does, falling off toward the edges of the frame - the same "
      "preset as the other films in this project. Its mask intersects Lightroom's Depth Range (the nearest part of each photo's depth) with a "
      "large radial. Exposure +0.77 is the light a flash about half a stop under the ambient light adds where the sun already falls; Shadows "
      "+85 lifts the shaded parts of the subject more, as added light does. No color change: the profiles are balanced to daylight. It is a "
      "photo technique, not process data, and its strength was chosen in test photos. Needs a recent Lightroom with Depth Range masking.")
    P("<b>Flash power</b> is the Fill flash mask's Amount slider in the Masking panel. <b>It is a starting point:</b> move or rotate the "
      "radial gradient, change the feathering of the depth mask, or widen the radial's feather for each photo. To remove it, delete the "
      "Fill flash mask in the Masking panel (a preset cannot delete masks, so there is no reset preset).")

    P("Film sharpness and grain", H1)                                                          # 2.2
    P("<b>TC Film Sharpness</b> gives the softness of a dye-transfer print. Technicolor measured it: in 1949 a print's magenta image resolved "
      "about 30 lines per millimeter at ordinary contrast - about a third of the matrix it was printed from - and its 1939 production dyes "
      "read 22-27. On a 35 mm frame that is fine detail a modern camera records and the print did not. The preset removes Lightroom's "
      "sharpening and softens fine detail (a mask over every tone: Sharpness -54, Texture -30), as the print looked from <b>four screen "
      "widths</b> back in a theater - a middle-to-back seat of a classic house. Seen closer it would look softer still. Made for files of "
      "about 24 MP; Lightroom's blur is a fixed number of pixels, so set the mask's Sharpness to <b>-52</b> for files of about 12 MP, <b>-53</b> for about 16 MP and "
      "<b>-57</b> for about 42 MP (Masking panel). At 100 % zoom any of this looks soft, as a 35 mm frame does under a loupe.")
    P("<b>Why a sharpness preset adds blur.</b> \"Sharpness\" here is the print's, not a sharpening effect. A digital file holds far more "
      "fine detail than a dye-transfer print did - a 24 MP file can record up to about 140 lines per millimeter on a 35 mm frame, the print "
      "21-38 - and Lightroom sharpens raw files on top of that. So matching the print means taking detail away, and more than KC Film "
      "Sharpness takes away in the Kodachrome profiles, because a dye-transfer print was much softer than a Kodachrome slide. Lightroom can "
      "remove detail only through a mask's Sharpness below -50, which blurs, and negative Texture; that blur is a fixed number of pixels, "
      "hence the values by file size. The preset matches the print from a theater seat, so it is gentler than the print under a "
      "magnifier, and TC Grain 35mm puts crisp grain over the softer image, which brings back much of the impression of sharpness.")
    P("<b>TC Grain 35mm</b> adds grain where Technicolor found it: in 1942 its laboratory saw the grain of its prints most in light areas such as "
      "skies and much less in denser ones. One mask, <b>Grain light tones</b>, follows that (about Amount 26 there, 6 elsewhere, Size 70). "
      "Its strength - twice the level at which grain is just visible on a full screen - and its size are choices: no grain strength "
      "survives in Technicolor's records. The two presets work together: grain restores some apparent crispness in textures that the "
      "softening takes away. To remove them, delete the Film sharpness and Grain light tones masks, and set Grain Amount to 0.")

    P("Recipes (Presets panel &gt; TC Recipes)", H1)                                          # 2.2
    S.append(tbl([["Recipe", "What it sets"],
        ["TC Print 35mm", f"{prn} + TC Film Sharpness + TC Grain 35mm"],
        ["TC Theater 35mm", f"{thr} + TC Film Sharpness + TC Grain 35mm"]], [1.6, 5.4]))
    P("A recipe is the profile and both presets in one click, with exactly the presets' settings and masks (applying a preset again "
      "afterwards does not add a second mask). It replaces Grain Amount, Size and Frequency and adds the Film sharpness and Grain light "
      "tones masks; made for files of about 24 MP (set the Film sharpness mask to -52 for about 12 MP, -53 for about 16 MP, -57 for about 42 MP). Fill flash "
      "is per photo and not included. To undo a recipe, choose another profile, delete the two masks and set Grain Amount to 0.")

    P("Using the LUTs in other apps", H1)
    P("Each profile also comes as a .cube LUT, built from the same table: <b>TC_Print.cube</b> and <b>TC_Theater.cube</b> (sRGB / Rec.709, 33 points), "
      "in Display P3 (<b>TC_Print_DisplayP3.cube</b>, <b>TC_Theater_DisplayP3.cube</b>) and in ProPhoto RGB, gamma 1.8 "
      "(<b>TC_Print_ProPhoto.cube</b>, <b>TC_Theater_ProPhoto.cube</b>, 65 points). A .cube has no color-space tag: use the one that matches "
      "your document. Apply it to an image rendered like Lightroom's Adobe Standard; other apps' raw rendering can give different results.")

    P("Installing and upgrading", H1)
    P("Copy the files in Profiles, Presets and Recipes into Camera Raw's Settings folder and restart Lightroom: Windows %APPDATA%\\Adobe\\CameraRaw\\Settings; "
      "macOS ~/Library/Application Support/Adobe/CameraRaw/Settings. When upgrading, quit Lightroom and delete the earlier TC files first; "
      "Lightroom can keep old versions on import. From 2.0, TC-Dense is called TC-Print and keeps its ID, so photos edited with TC-Dense "
      "use TC-Print (its midtones are slightly denser). TC-Standard is retired: keep its old file (TC_Standard.xmp) if past edits should "
      "keep their look. From 2.1 there is a preset, TC Fill Flash; from 2.2 also TC Film Sharpness, TC Grain 35mm and two recipes.")

    P("Tips and known limits", H1)
    for t in ["Expose for the midtones. Like the original process, the profile has a short, steep scale: bright skies and deep shadows "
              "compress quickly.",
              "If a scene looks too heavy, switch to TC-Theater or use the profile's Amount slider rather than lifting Shadows.",
              "The blue, green, saturation and lightness corrections were fitted to one 1953 test of a three-strip print, matched by eye to Munsell "
              "papers in steps of 2.5-5 hue units. They are good to a step or two, not exact.",
              "Not modeled: the slight color fringes of the original prints, the softer red record, the faint gray key image of the 1930s, "
              "projection flare and screen falloff. Softness and grain are optional presets (TC Film Sharpness, TC Grain 35mm) or recipes."]:
        BL(t)

    P("Questions", H1)
    for q, a in [("Why does my picture not look like a restored film on disc or streaming?",
                  "Most restorations are made by scanning the three camera negatives and recombining them digitally, then graded. "
                  "These profiles render a dye-transfer print as it was projected new."),
                 ("Why \"TC\"?", "Technicolor is a trademark. The profiles are an independent model of the historical process; see the notice below."),
                 ("Which era is it?", "The dyes are Technicolor's 1938-39 standards and the corrections come from a 1953 test; the camera is the "
                                      "three-strip beam-splitter camera of the period. Old prints in archives show no clear difference in "
                                      "saturation between the 1930s, 1940s and 1950s, so there is one profile set.")]:
        S.append(KeepTogether([Paragraph(typo(f"<b>{q}</b>"), BODY), Paragraph(typo(a), BUL)]))

    # ------------------------------------------------------------------ PART 2
    P("PART 2 &nbsp;·&nbsp; BACKGROUND", PART)
    P("The process in brief", H1)
    P("The three-strip camera split the light from one lens with a prism. About a third went straight through a green filter to one "
      "black-and-white negative (the green record). Two thirds were reflected through a magenta filter to two films running face to face, "
      "the bipack: the front film recorded blue, the rear film, behind a red-orange layer, recorded red. Each negative made a relief "
      "matrix that soaked up one dye - yellow from the blue record, magenta from the green record, cyan from the red record - and "
      "transferred it onto the print one after another (imbibition, or dye transfer). The print was all dye: rich, stable color, deep blacks.")
    P("How the profiles were made", H1)
    for n, t in enumerate([
        "Lightroom's rendering is taken back to scene values (the same measured Adobe Standard curve as the other films in this repository).",
        "Camera: the filter curves are Kodak's 1928 Wratten tables (No. 32 magenta, No. 58 green); the split (2/3 to the bipack) and the "
        "orthochromatic blue record follow American Cinematographer (January 1935); the red record's edge follows Eastman's published "
        "data for Supersensitive Panchromatic (1931).",
        "Print curve: logistic, overall gamma 1.85, toward the high end of the published range, with a dye-transfer toe. Its two settings "
        "were fitted to Technicolor's 1953 measurement of a print's gray scale (visual densities of Munsell grays, relative to the white): "
        "mean error 0.11 Munsell value steps from N9 to N4. The deepest grays printed lighter on the real print, whose black sat above "
        "true black; the profiles keep a full black for printing.",
        "Dyes: Technicolor's own spectrophotometer curves of its standard production dyes, measured on transfers of November 1938 to "
        "February 1939 (George Eastman Museum, Andreas papers). Gray-balanced so that a neutral prints neutral; projected at 5400 K.",
        "Corrections: the model was compared with Technicolor's 1953 Research Department test, in which a Munsell color chart was shot "
        "with the three-strip camera, printed by dye transfer and matched by eye to Munsell papers. Without correction the model rendered "
        "blues too cyan, grass greens too blue-green, yellows and blue-violets too pale, and strong blues, blue-greens and greens too dark. "
        "Four smooth corrections fitted to that test fix this: hue error 3.3 -> 2.5 steps, chroma error 1.34 -> 0.78 steps, value error "
        "0.57 -> 0.47 steps over 31 chips (the lightness lift grows with saturation, so pale colors stay subdued and bold colors gain "
        "lightness; neutrals are untouched). Checked by leaving each chip out of the fit in turn: the lightness correction holds up on chips "
        "it was not fitted to (0.49); the saturation correction keeps about half of its gain, so its figure above is optimistic. The green shift was set a little below the chart's best fit so that foliage does not look olive. Saturation is never pushed past what "
        "the dyes can print.",
        "TC-Theater only: each color's appearance (CIECAM02 lightness, chroma and hue, eyes adapted) on a 16 fL theater screen in a dark "
        "room (SMPTE 196M) is turned into the color that looks the same on a monitor in a dim room. A dark room makes the same print look "
        "lighter and softer - release prints were made contrasty for it."], 1):
        NL(n, t)
    P("Choices where the data do not decide", H1)
    S.append(tbl([["Choice", "Value", "Why"],
        ["Ortho cut-off of the blue record", "590 nm", "Typical orthochromatic film; Technicolor's own film is not documented."],
        ["Green filter", "Wratten No. 58", "No source names the production camera's filter. Technicolor's research director shot three-color "
                                           "test negatives through No. 47, No. 58 and F filters in June 1931, while the camera was being designed (Troland's diary)."],
        ["Print contrast", "gamma 1.85", "Inside the published range; chosen in testing."],
        ["Print tone", "-0.6 EV, fading at 0.95", "Fitted to Technicolor's 1953 gray-scale measurement (N9-N4)."],
        ["Monitor (TC-Theater)", "100 cd/m2, dim room", "Assumed for a home or office monitor; 80-160 cd/m2 changes grays by 0.001."],
        ["Lightness lift", "up to 10 %", "Fitted to the chart; grows with saturation (full at C/L 0.25), so foliage and skin change little."],
        ["Green shift", "20 degrees", "The 1953 chart fits best at 30; 20 keeps foliage from looking olive and is within the chart's precision."],
        ["Projector", "5400 K", "A carbon-arc projector's light."],
        ["Film sharpness seat", "4 screen widths", "Classic seating ran from 2 to 6 screen widths; chosen in testing. Closer seats, softer: -70 at 2 widths."],
        ["Grain strength and size", "2x visible, Size 70", "No measured strength survives; tested at 1x, 2x and 3x the just-visible level."],
        ["Grain in darker tones", "a quarter", "Technicolor called dense areas much smoother, without a number."]], [1.9, 1.2, 3.9]))
    P("Tried and not added", H1)
    for t in ["<b>TC-Standard</b> (1.0-1.1): a lighter print than Technicolor measured. Earlier guides said it matched the 1953 "
              "measurement; that compared an absolute density without the print's own white and was wrong. Retired in 2.0.",
              "<b>A purple correction</b> (1.1 testing): the chart's two strong purple chips asked for purples about 40 degrees redder; "
              "at that size the shift scrambled neighboring purples, so it was dropped.",
              "<b>Restoration look</b>: the camera records recombined digitally without dyes - close to a saturated digital restoration, not a print.",
              "<b>A later camera</b> (yellow filter on the green record, 1950s): matched the 1953 chart worse than the green filter.",
              "<b>Other dye sets</b>: a laboratory dye sample and dyes extracted from a 1949 print. Technicolor's dated 1938-39 standards were used instead.",
              "<b>Saturation presets</b>: a +40 saturation preset was far too strong; the corrected profile replaces it.",
              "<b>Softness and key image</b> as separate image layers: invisible at realistic strengths, or too small to be worth it."]:
        BL(t)
    P("Sources", H1)
    P("Technicolor dye curves and 1953 test: 49 - [Dyes, Miscellaneous], 1940, Box AT-165, Folder 49, and Box AT-109, Folder 27, Dr. John "
      "Andreas Collection, Technicolor collections, MID-SPP002, Moving Image Department, George Eastman Museum. "
      "Eastman Kodak, Wratten Light Filters, 9th ed., 1928. \"Explaining Technicolor 3-Color Process\", American Cinematographer 16(1), "
      "January 1935. Huse and Chambers, JSMPE 17, 1931. Cornwell-Clyne, Colour Cinematography, 3rd ed., 1951. Kodak, Laboratory Aim "
      "Density (SMPTE Journal 85(10), 1976). Definition and grain: C. L. Isham to L. M. Dearing, April 30, 1949 (Box AT-156, Folder 16); "
      "C. F. J. Overhage to J. M. Andreas, November 14, 1939 (Box AT-106, Folder 13); J. M. Andreas to R. W. Conant, 1942, \"Abnormal smooth graininess in Rio\" (Box AT-106, "
      "Folder 35); same collection. Seating: BKSTS Illustrated Dictionary, Appendix F. Kurihara, Aoki and Kobayashi, J. Imaging Sci. "
      "Technol. 55(3), 2011 (noise and perceived sharpness). L. T. Troland, diary 1931, June 13 (Technicolor notebooks collection, George Eastman Museum). SMPTE 196M, screen luminance and viewing conditions. CIE 159:2004 (CIECAM02). "
      "Full history: CHANGELOG.md.", SMALL)
    P(TM, SMALL)
    P(LICENSE_LINE, SMALL)
    return S


def foot(c, d):
    c.saveState(); c.setFont("Helvetica", 7.5); c.setFillColor(colors.gray)
    c.drawRightString(7.75 * inch, 0.4 * inch, f"TC for Lightroom - page {d.page}"); c.restoreState()


def main(out=None):
    out = out or os.path.join(HERE, "release", OUT_NAME)
    Doc(out, pagesize=letter, leftMargin=.75 * inch, rightMargin=.75 * inch, topMargin=.6 * inch, bottomMargin=.65 * inch,
        title="TC for Lightroom", author="Mark Rouleau", subject=f"Guide {GUIDE_VERSION}, version {B.VERSION}",
        creator="tc/make_guide.py").multiBuild(story(), onFirstPage=foot, onLaterPages=foot)
    return out


if __name__ == "__main__":
    print(main(sys.argv[1] if len(sys.argv) > 1 else None))
