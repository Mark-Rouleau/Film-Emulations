"""make_guide.py - writes Kodachrome_for_Lightroom_Guide.pdf into the current directory (Release 2.7 = guide 1.72).
1.72 (2026-12-24): Release 2.7 - the dye-bleach prints are named after their slide ("1974-2010 KC Slide K25 Dye-Bleach Print"), so Lightroom, which lists
profiles by name, shows each print next to its slide. Text otherwise unchanged. 1.71 kept as make_guide_v1.71.py.
1.71 (2026-12-24): Release 2.7 - greens in the dye-bleach prints (src/dye_bleach_print.py 1.1): the paragraph under the Profiles table and "The
dye-bleach prints"; the K25 / K64 prints no longer have fuller greens as the price of their slide. 1.70 kept as make_guide_v1.70.py.
1.70 (2026-12-24): Release 2.7 - the three dye-bleach print profiles (src/dye_bleach_print.py): Profiles table and a paragraph under it, recipe
rows, quick start step 5, the LUT count, a limit, how they were made ("The dye-bleach prints"), sources and trademarks; the paragraph on KC
Gallery Print no longer says that no curve or dye data exist for this kind of material (true only of the paper's own sheet). 1.69 kept as make_guide_v1.69.py.
1.69 (2026-12-19): Release 2.6 - the Sharpness paragraph and the K25 / K64 recipe rows give the corrected sharpness data and
the recipes' new Texture (+35 / +7; 2.5 / 2.5.1: +8 / -10); KC Film Sharpness K25 / K64 replace KC Film Sharpness in the
Presets table, the reset row, the masks paragraph and the recipe rows. Text otherwise unchanged. 1.68 kept as make_guide_v1.68.py.
1.68 (2026-12-16): Release 2.5.1 - the subtitle takes the release number from RELEASE in make_presets.py (it said "Release 2.4"
in 2.5, and 2.1.1 through 2.3, because the number was typed in); check.py 5 checks it. Text otherwise unchanged. 1.67 kept as
make_guide_v1.67.py.
1.67 (2026-12-16): Release 2.5 - new paragraph "Limited latitude (Release 2.5)" after the K25 / K64 blues paragraph; the K25 / K64
recipe rows and the Sharpness paragraph give the recipes' Texture (+8 / -10). 1.66 kept as make_guide_v1.66.py.
1.66 (2026-12-13): preset names normalized across the films (make_presets 1.41) - KC Grain is KC Grain 35mm everywhere in the
text; new KC Edge Burn row in the Print presets table and the Presets table's print row; KC Reset Print clears it; the mask tip
names the "Fill flash" mask; subtitle Release 2.4 (it still said 2.1.1 in 2.3). 1.65 kept as make_guide_v1.65.py.
1.65 (2026-12-12): KC Film Sharpness (make_presets 1.40) - Presets table row; the K25 / K64 rows of the era recipes table; KC Reset
All row and the mask tip name its mask; the Principles paragraph "Sharpness" rewritten (it said there is no sharpness preset). 1.64
kept as make_guide_v1.64.py.
1.64 (2026-12-12): the K25 / K64 blues paragraph says strong purples keep Kodak's hue (kodak_model 1.3: the blue band's purple
edge 290 / 320 -> 265 / 295; Mark: "strong purple becomes bluish, but only in the 25/64 profiles"). 1.63 kept as
make_guide_v1.63.py.
1.63 (2026-12-11): Kodachrome 2.3 - 1955-1973 KC Slide's darks (make_middle_tables 1.3; profile table row and a Principles
paragraph "Darks keep their color"), KC Classic Slide without Texture / Clarity and KC Old Lens Texture -5 (make_presets 1.39;
preset rows, the pieces paragraph, the LUT "by hand" line) and a Principles paragraph "Sharpness" on why there is no
sharpness preset. 1.62 kept as make_guide_v1.62.py.
1.62 (2026-12-08): built from 1.58 (2.1.1's text) with 1.60's Kodachrome 25 / 64 changes (kodak_model 1.2: greens x0.82 / x0.84,
blues 14 degrees toward cyan from the Margolies slides, Kodak's own harder toe in the deepest shadows) and a FAQ answer on why
Kodachrome II / X has no profile of its own. 1.59-1.61 (the unreleased 2.2, with a 1962-1973 KC Slide) withdrawn: that profile was
merged back into 1955-1973 KC Slide (Mark: "as long as it's still distinct enough to support a separate profile" - it was not).
1.61 kept as make_guide_v1.61.py, 1.60 as make_guide_v1.60.py, 1.59 as make_guide_v1.59.py.
1.58 (2026-12-06): quick start step 2 gives two white-balance choices (Mark: "a line in the guide about setting wb to 5500/+10
(daylight) for authentic results, otherwise color balance for pleasing results"); the "Not included" line says Lightroom's own
Daylight setting does what a Daylight preset would. 1.57 kept as make_guide_v1.57.py.
1.57 (2026-12-06): subtitle Release 2.1.1 (the K25 white fix); text otherwise unchanged. 1.56 kept as make_guide_v1.56.py.
1.56 (2026-12-05): KC Fill Flash row in the Presets table (Mark's fill-flash preset); KC Reset All row and the mask tip name its mask.
mask tip names the masks (\"Grain highlights\", \"Fill Flash\"); KC Grain row: the measured file-size effect and the Amounts that match 12 / 42 MP files. Quick start reordered (Mark): exposure first with the Exposure slider only, other tone sliders left at zero, then white balance,
then the profile and the optional presets (five steps, were four).
Subtitle Release 2.1. 1.55 kept as make_guide_v1.55.py.
1.55 (2026-12-03): every era recipe includes KC Grain (Mark: "let's add grain to all the recipes"): Presets column of the recipe
table and the note under it. 1.54 kept as make_guide_v1.54.py.
1.54 (2026-12-03): one grain preset again, KC Grain (Kodachrome 64's measured grain for files of about 24 MP; Mark: "it does add a
kind of analog effect ... let's keep it simple"): row in the Presets table, grain sentence removed from "Not included, on purpose", FAQ
"Why no grain settings?" -> "Why is the grain so subtle?", mask tip names KC Grain. 1.53 kept as make_guide_v1.53.py.
1.53 (2026-12-02): FAQ question reworded - the profiles now include K25 and K64, so it asks why there is no separate profile for
Kodachrome II and X (Mark: "edit the FAQ-- we now have K25 and 64"); answer reordered to match; install tip: keep the old 1956-2010 KC Slide for photos edited with it. 1.52 kept as make_guide_v1.52.py.
1.52 (2026-12-02, Kodachrome 2.0 work): five profiles - 1939-1954 KC Slide (renamed from 1939-1955), 1938-1951 KC Sheet, 1955-1973 KC
Slide, 1974-2010 KC Slide K25 and K64 (1956-2010 dropped); ten recipes; a note that 1955-1973, K25 and K64 often look almost identical
because the data does (Mark); FAQ rewritten; Part 2: era section corrected (the mid-1950s change is in skies, not greens - 2026
re-measurement of 1,300 Cushman slides), new section on the K25 / K64 profiles from Kodak's data, a names note for the release history,
Kodak Data removal note, wide-color note, sources. Subtitle Release 2.0. 1.51 kept as make_guide_v1.51.py.
1.51 (2026-11-27): Mark's intro "Kodachrome: my white whale" as the first page (before the contents and quick start) and an FAQ at
the end of Part 1 (Mark's text and questions, edited with him: no dyes in the film, projection fading in minutes, storage heat;
answers from the guide's own background and the 1.32-1.34 work). Subtitle Release 1.35. 1.50 kept as make_guide_v1.50.py.
1.50 (2026-11-27): no grain presets - grain row and recipe grain note removed; "Not included, on purpose" explains why (grain below
visibility at normal viewing); mask note for presets from older releases; quick start step 2 and the recipe sentence in Mark's wording of 2026-11-24 ("Lightroom
automatically uses Adobe Standard as its starting point"; "a premade profile plus presets combination") - applied then to a draft guide in
the old workspace that never reached the repo; restored here. Subtitle Release 1.34. 1.49 kept as make_guide_v1.49.py.
1.49 (2026-11-27): one grain preset per file size (KC Grain 12MP / 24MP / 42MP, Kodachrome 64's grain; K25 within the visible
difference - Zwick 1977); era-recipe row and recipe KC 1974-2010 K25 removed; recipe note and mask note updated. Subtitle Release 1.33.
1.48 kept as make_guide_v1.48.py.
1.48 (2026-11-26): grain row covers the 12MP / 24MP / 42MP versions and the K25 recipe note says it uses the 24 MP grain; KC Projector Fading 20 min (projector fading; renamed from KC Projected 20 min, note that Amount sets the time linearly; first drafted as a 1 hr preset, not released) in the Presets table; KC Reset All row says it clears fading too; Part 2 bullet
"Fading is a preset, not in the profiles" (in the list before "Tried and removed") (Wilhelm 1993 ch. 6 and the archive check). Subtitle Release 1.32. 1.47 kept as make_guide_v1.47.py.
1.47 (2026-11-26): subtitle says Release 1.31.2; LUT section: shorter, more general wording about other apps (the
"results depend on the app" warning stays); lens-correction and raw-editor tips generalized. No other text changed.
1.46 (2026-11-24): boxed warning at the top of the LUT section - results depend on the host app (measured in another raw editor: its base rendering,
not the LUT's color space, made the difference). 1.45 kept as
make_guide_v1.45.py; edit script edit_guide_1_46.py.
1.45 (2026-11-24): LUT section - the LUTs now come in sRGB, Display P3 and ProPhoto versions (lut_spaces.py); "match the document's
color space" replaces "sRGB only"; app hints say which version to load. 1.44 kept as make_guide_v1.44.py; edit script edit_guide_1_45.py.
1.44 (2026-11-24): formatting cleanup + LUT section (Mark: "lets clean up the formatting, and maybe add a section or a new guide about
using the LUTs"). Layout: contents list (page numbers, two-pass build), part bands, quick start as a numbered list, bullets with
hanging indents, headings kept with the following text, spaced dashes typeset as en dashes. New: "Using the LUTs in other apps"
(Part 1, before Tips; the LUT vignetting bullet moved there from Tips). Text otherwise as 1.43. 1.43 kept as make_guide_v1.43.py;
edit script: edit_guide_1_44.py.
1.43 (2026-11-24): quick start step 1 corrected (Mark: "you don't need to start at Adobe standard-- picking the profile will automatically
set that. Also white balance should be properly balanced for best results."); subtitle Release 1.30.2. 1.42 kept as make_guide_v1.42.py.
1.42 (2026-11-24): reorganized, text unchanged (Mark: "it kind of meanders around. Lets front-load the basics of how the profiles and
presets work and what they do to the front, then move all the deep dive color etc. information further down"). Part 1 "Using it":
quick start, how the pieces fit together (new), profiles, presets, era recipes, print presets, tips and known limits (the far-red
flower limit moved here). Part 2 "Background": Kodachrome in brief, how the profiles were made (grouped: principles / two eras /
color by color / tried and removed), printing in depth, sources. Paragraph texts are the 1.41 texts, moved; new: the fit-together
paragraph, part headings, sub-headings, and "(page 5)" -> "(Era recipes, below)". 1.41 kept as make_guide_v1.41.py.
1.41 (2026-11-23): "Wide color (Release 1.30)" paragraph after "Reds a little deeper"; Known limits: LUTs are sRGB and other
apps must correct lens vignetting first (Mark saw dark corners with the LUTs in raw editors that do not correct it); subtitle Release 1.30.
1.40 kept as make_guide_v1.40.py.
Requires reportlab. History: CHANGELOG.md."""
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether, PageBreak
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from notice import INSPIRED, TM_NOTICE, LICENSE_LINE   # 1.40
import re as _re   # 1.68: one source for the release number - make_presets.py RELEASE (also stamps every preset and recipe)
RELEASE = _re.search(r'^RELEASE = "([0-9.]+)"', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_presets.py"), encoding="utf-8").read(), _re.M).group(1)
ss = getSampleStyleSheet()
RED = colors.HexColor("#7a1f12")
H1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=15, spaceBefore=12, spaceAfter=5, textColor=RED, keepWithNext=1)
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=11.5, spaceBefore=9, spaceAfter=3, keepWithNext=1)
B = ParagraphStyle("b", parent=ss["BodyText"], fontSize=9.2, leading=12.2, spaceAfter=4.5)
BUL = ParagraphStyle("bul", parent=B, leftIndent=12, bulletIndent=2, spaceAfter=3.5)                  # 1.44: hanging-indent bullets
NUM = ParagraphStyle("num", parent=B, leftIndent=16, bulletIndent=2, spaceAfter=3)                    # 1.44: numbered steps
PART = ParagraphStyle("part", parent=B, fontName="Helvetica-Bold", fontSize=10.5, textColor=colors.white, backColor=RED,
                      borderPadding=(4, 6, 4, 6), spaceBefore=6, spaceAfter=8, keepWithNext=1)       # 1.44: part band
C = ParagraphStyle("c", parent=B, fontSize=8.5, leading=10.5, spaceAfter=0)
CB = ParagraphStyle("cb", parent=C, fontName="Helvetica-Bold")
WARN = ParagraphStyle("warn", parent=B, backColor=colors.HexColor("#fbeee6"), borderColor=RED, borderWidth=0.6, borderPadding=5,
                      spaceBefore=10, spaceAfter=10)                                                  # 1.46: LUT warning box
def typo(t): return t.replace(" - ", " \u2013 ")   # 1.44: spaced hyphens -> en dashes (ranges like 1939-1955 keep their hyphen)
def tbl(rows, widths):
    t = Table([[Paragraph(typo(c), CB if i == 0 else C) for c in r] for i, r in enumerate(rows)], colWidths=[w * inch for w in widths], repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f1e4d0")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#bbbbbb")), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    return t
S = []; P = lambda t, st=B: S.append(Paragraph(typo(t), st))
BL = lambda t: S.append(Paragraph(typo(t), BUL, bulletText="\u2022"))                                 # 1.44
NL = lambda n, t: S.append(Paragraph(typo(t), NUM, bulletText=f"{n}."))                              # 1.44
class Doc(SimpleDocTemplate):                                                                       # 1.44: contents entries for H1 headings
    def afterFlowable(self, f):
        if isinstance(f, Paragraph) and f.style.name == "h1": self.notify("TOCEntry", (0, f.getPlainText(), self.page))
TOC = TableOfContents(); TOC.levelStyles = [ParagraphStyle("toc0", parent=C, fontSize=8.8, leading=10.5, leftIndent=8, spaceBefore=0, spaceAfter=0)]
TOC.tableStyle = TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 0.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 0.5),
                             ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)])
P("Kodachrome for Lightroom", ParagraphStyle("t", parent=ss["Title"], fontSize=22, textColor=colors.HexColor("#7a1f12")))
P(f"{INSPIRED} &nbsp;|&nbsp; Release {RELEASE} &nbsp;|&nbsp; December 2026", ParagraphStyle("st", parent=B, alignment=1, textColor=colors.gray))
P("Kodachrome: my white whale", H1)                                                                       # 1.51: Mark's intro
P("After discovering hundreds of Kodachrome slides, I became obsessed with capturing the film's unique look in Lightroom. Unfortunately, "
  "the presets and profiles I found often fell short: they ended up looking either like a parody of the beloved film or something so far "
  "removed it was unrecognizable.")
P("Look: film is chemistry and digital is physics, and film is affected by things that don't bother digital sensors. The film's age and "
  "how it was stored - especially heat - can change its look dramatically. Then there is printing: Cibachrome, dye transfer and "
  "internegatives all changed the look again.")
P("Worse, while Kodachrome's dyes are remarkably stable in the dark, they fade surprisingly quickly in a projector. The magenta dye goes "
  "first, most in the lightest areas, so after enough slide shows pale skies shift toward teal and light tones toward green - a matter of "
  "minutes of projection, not years.")
P("And once the digital era overlapped, there were scanners: different scanners and scanning methods each add their own color, and slides "
  "posted on photo-sharing sites such as Flickr may have been edited as well.")
P("So: pretty much impossible.")
P("But as someone who doesn't like giving up, I tried a different approach. Using Kodak's published data sheets, my own slides, and slides "
  "from the Library of Congress and other archives, I worked with Claude, an AI model, to build Kodachrome profiles from measured color data "
  "rather than memory - aiming for the film's signature colors without exaggerating them.")
P("- Mark Rouleau", ParagraphStyle("sig", parent=B, alignment=2))
S.append(PageBreak())
P("<b>Contents</b>", ParagraphStyle("ch", parent=C, spaceBefore=4, spaceAfter=2)); S.append(TOC)
P("PART 1 &nbsp;\u00b7&nbsp; USING IT", PART)
P("Quick start", H1)
NL(1, "Correct the <b>exposure</b> first, with Lightroom's Exposure slider only, so the midtones look right; leave Contrast, Highlights, Shadows, Whites and Blacks at zero - the profile supplies Kodachrome's tone.")
NL(2, "Then set the <b>white balance</b>. For <b>pleasing</b> results, balance it so grays are neutral - the profiles assume a properly balanced slide. "
  "For <b>authentic</b> results, use Lightroom's <b>Daylight</b> setting (5500 K, Tint +10; raw files): Kodachrome was daylight film and could not be "
  "rebalanced, so open shade came out blue, late sun gold and indoor light orange.")
NL(3, "Pick one <b>Kodachrome profile</b> - this is the slide; Lightroom automatically uses Adobe Standard as its starting point.")
NL(4, "Optionally add <b>KC Classic Slide</b> and/or <b>KC Old Lens</b> (Old Lens after Classic Slide), or use an era recipe (Era recipes, below).")
NL(5, "For a print made from the slide, either pick a <b>Dye-Bleach Print</b> profile in step 3, or add <b>one</b> print preset to a slide profile - not both.")
P("Each preset has an Amount slider; presets of the same kind replace each other rather than stacking.")
P("<b>How the pieces fit together.</b> The <b>profile</b> is the film: it alone sets the Kodachrome color and tone, measured from slides, and "
  "the photo looks right with the profile and nothing else. The <b>presets</b> are optional extras for how a slide was shot or shown - exposure habit "
  "(KC Classic Slide), a 1940s lens (KC Old Lens), projector fading, or a print made from the slide - and each one sets only its own sliders, so "
  "you can still adjust everything yourself. A <b>recipe</b> is a premade profile plus presets combination.")
P("Profiles (Profile Browser &gt; Kodachrome)", H1)
S.append(tbl([["Profile", "What it is", "Built from"],
  ["1939-1954 KC Slide", "Original Kodachrome (ASA 10) as a scanned 35 mm slide.", "Library of Congress FSA/OWI 1939-45 slides + Indiana University Cushman slides 1946-55; skin matched to early slides; sky and warm-color drift from Kodak's film data and Cushman's slides"],
  ["1938-1951 KC Sheet", "4x5 Kodachrome Professional sheet film: the color of the 1939-1954 Slide, denser tone.", "As the 1939-1954 Slide; tone from the OWI 4x5 transparencies"],
  ["1955-1973 KC Slide", "Kodachrome (K-11 process), Kodachrome II and X as a scanned 35 mm slide.", "Three archives, equal weight: ~200 Creative Commons scans, Indiana University Cushman 1956-61, Library of Congress Margolies 1974-2008; tone from Kodak's K64 datasheet; foliage lightened to the archives' relative lightness; below the midtones colors keep their saturation as Kodak's film data does (Release 2.3)"],
  ["1974-2010 KC Slide K25", "Kodachrome 25 as a scanned 35 mm slide.", "Kodak's published data for the film (spectral sensitivity, curves, dyes); tone as 1955-1973 with Kodak's own deepest shadows; greens, skin, yellows and blues corrected toward the slide archives"],
  ["1974-2010 KC Slide K64", "Kodachrome 64 as a scanned 35 mm slide.", "As K25, with Kodak's Kodachrome 64 data"],
  ["1974-2010 KC Slide K25 / K64 Dye-Bleach Print", "That Kodachrome 25 or 64 slide printed directly on a silver-dye bleach material - the glossy, contrasty print best known as Cibachrome, later Ilfochrome.", "Kodak's film data, printed on the maker's published curves, sensitivity and dyes for the material"],
  ["1955-1973 KC Slide Dye-Bleach Print", "The 1955-1973 slide printed the same way (the material was sold from 1967).", "The slide profile's colors, taken apart with Kodachrome 64's dyes as a stand-in, on the same material"]],
  [1.75, 2.55, 2.7]))
P("<b>1955-1973, K25 and K64 often look almost identical - on purpose.</b> That is what the data shows: slides from 1955-1973 and from "
  "1974-2010, and Kodak's own measurements of Kodachrome 25 and 64, differ only a little. The differences are in foliage, skin, yellows and deep "
  "blues, and K25's oranges are a little more golden; on many photos you will barely see them. The profiles were not pushed apart to make the "
  "choice look bigger. If you know the film, pick it; if not, any of the three is a faithful later Kodachrome.")
P("<b>The dye-bleach prints</b> have deeper shadows, brighter highlights and stronger colors than the slides, greens included. They are finished "
  "prints, so don't add a print preset. If dark areas block up, do what a printer did: open Shadows a little, or dodge, with a brush mask set to a higher "
  "Exposure. The 1955-1973 print turns blue skies toward cyan; K25's are the deepest blue, K64's between. Most other pictures look nearly the same on both. I have not been able to compare them with real prints.")
P("Presets", H1)
S.append(tbl([["Preset", "Settings", "Why"],
  ["KC Classic Slide", "Exposure -0.33 (tone is left to the profile, which is measured)", "Kodachrome was usually exposed a little under for density and color (common practice). No added sharpness since Release 2.3 - see Sharpness under Principles."],
  ["KC Old Lens", "Lens distortion -4, lens vignetting -15; Texture -5, Clarity 0; Glow: Diffusion 30, Range 25, Spread 75", "Uncoated 1940s lenses: mild barrel distortion, corner falloff, slightly softer detail (Texture -5, set rather than added - apply after KC Classic Slide) and a soft glow around bright areas (veiling flare). Glow needs Lightroom Classic 16."],
  ["KC Projector Fading 20 min", "Color Grading: highlight and global wheels hue 97, saturation 11 / 4; luminance highlights +15, global +9, midtones -1. The effect is linear in projection time: Amount 50 = about 10 min, 150 = about 30 min, 200 = about 40 min", "Projector fading, from Wilhelm's measured loss of Kodachrome's magenta dye (1993, ch. 6): light tones turn green, pale skies teal, shadows barely change. 20 minutes is Wilhelm's limit for critical viewing; side by side the change shows from about 10. Optional - the profiles show unfaded slides. Apply after the profile."],
  ["KC Grain 35mm", "Grain Amount 21, Size 14, Roughness 50; a highlight mask (luminance range) lowers it in the brightest tones", "Kodachrome 64's grain as Kodak measured it (RMS granularity 10, E-55), matched at mid-gray on a file of about 24 MP; Kodachrome 25's (9) is too close to tell apart. Film grain fades in the highlights; Lightroom's does not, hence the mask. Barely visible at 100 % - a touch of analog texture. Optional; raise Amount for more. One preset for every file size is a choice: at this grain size Lightroom shows it about 36 % stronger on 12 MP files and 16 % weaker on 42 MP files, so use Amount 15 or 25 there to match."],
  ["KC Film Sharpness K25 / K64", "A mask over every tone with Sharpness -51; Texture +35 (K25) / +7 (K64)", "Kodachrome 25 / 64's sharpness on a 35 mm frame, from Kodak's MTF data: removes Lightroom's digital sharpening and softens the finest detail slightly, as the film did, and sets Texture for the film's lift in medium detail (set, not added - it replaces your Texture). Use the one for your film. Made for files of about 24 MP - Lightroom's blur is a fixed number of pixels, so set the mask's Sharpness to -50 for files up to about 16 MP and -52 for about 42 MP. Goes well with KC Grain 35mm. Included in the K25 / K64 slide recipes; applying it again does not add a second mask. Optional; no sharpness data exist for earlier Kodachrome."],
  ["KC Fill Flash", "A mask: Depth Range (near subjects) intersected with a large radial; Exposure +0.77, Shadows +85, no color change", "An on-camera fill flash about half a stop under the ambient light: +0.77 is the light it adds where the sun already falls, and the shadows on the subject rise more, as added light does. Neutral, as flash on daylight film is. A photo technique, not film data; strength chosen in test photos. On a scene with no near subject the foreground gets the light. Needs a recent Lightroom with Depth Range masking. Flash power: the Fill Flash mask's Amount slider in the Masking panel. A starting point: move or rotate the radial, change the depth mask's feathering or widen the radial's feather to suit each photo."],
  ["KC Reset All", "Returns everything the KC presets set to default, grain, glow and fading included", "Leaves profile, white balance and masks alone (delete a KC Grain 35mm, KC Fill Flash or KC Film Sharpness K25 / K64 mask in the Masking panel)."],
  ["Print presets (5)", "Tone curve, saturation, a few color tweaks; KC Edge Burn: post-crop vignette", "See next section. KC Reset Print clears them."]],
  [1.35, 2.55, 3.1]))
P("Not included, on purpose: a Daylight white-balance preset (Lightroom's own Daylight setting does it - Quick start, step 2) "
  "and separate crisp/old-lens/tone presets (they pulled against each other).")
P("Era recipes", H1)
P("Which combination fits a slide from a given decade. Apply the pieces yourself, or use the one-click recipe "
  "(group <b>Kodachrome Recipes (KC)</b>), which applies the profile and presets together.")
S.append(tbl([["Your slide is from...", "Profile", "Presets", "One-click recipe"],
  ["1939 to ~1946 (uncoated lenses)", "1939-1954 KC Slide", "KC Old Lens + KC Classic Slide + KC Grain 35mm", "KC 1940s Slide"],
  ["1940s sheet film (4x5 portraits, studio)", "1938-1951 KC Sheet", "KC Grain 35mm", "KC 1940s Sheet Film"],
  ["1950s, to 1954 (coated lenses)", "1939-1954 KC Slide", "KC Classic Slide + KC Grain 35mm", "KC 1950s Slide"],
  ["1950s-60s family album print", "1939-1954 KC Slide", "KC Internegative Print + KC Grain 35mm", "KC 1950s-60s Album Print"],
  ["1955-1973 (Kodachrome, II, X)", "1955-1973 KC Slide", "KC Classic Slide + KC Grain 35mm", "KC 1955-1973 Slide"],
  ["1974-2010, Kodachrome 25", "1974-2010 KC Slide K25", "KC Classic Slide + KC Grain 35mm + KC Film Sharpness K25, Texture +35", "KC 1974-2010 K25 Slide"],
  ["1974-2010, Kodachrome 64", "1974-2010 KC Slide K64", "KC Classic Slide + KC Grain 35mm + KC Film Sharpness K64, Texture +7", "KC 1974-2010 K64 Slide"],
  ["1960s-70s lab print", "1955-1973 KC Slide", "KC Type R Print + KC Grain 35mm", "KC 1960s-70s Lab Print"],
  ["1960s-70s dye-bleach print (sold from 1967)", "1955-1973 KC Slide Dye-Bleach Print", "KC Grain 35mm", "KC 1960s-70s Dye-Bleach Print"],
  ["1970s-2000s dye-bleach print (K25 or K64)", "1974-2010 KC Slide K25 or K64 Dye-Bleach Print", "KC Grain 35mm + KC Film Sharpness K25 / K64, Texture +35 / +7", "KC 1970s Dye-Bleach Print K25 / K64"],
  ["1970s gallery print (K25 or K64)", "1974-2010 KC Slide K25 or K64", "KC Gallery Print + KC Grain 35mm", "KC 1970s Gallery Print K25 / K64"]],
  [1.75, 1.75, 2.0, 1.5]))
P("Recipes overwrite the profile and every KC slider (slide, lens, glow, grain and print). Every recipe includes KC Grain 35mm and its "
  "highlight mask; applying a second recipe adds a second mask (delete extras in the Masking panel). KC 1940s Slide includes KC Old Lens's glow "
  "(Lightroom Classic 16). For slides from about 1953-57 try both 1939-1954 and 1955-1973: the change between them falls in the "
  "mid 1950s and cannot be dated to the year.")
P("Print presets", H1)
P("Slides were made to be projected. A print from a slide was a second process with its own look, so each print preset sits on top of a slide profile. (The dye-bleach prints are profiles of their own: they model a real material, which sliders cannot reproduce.)")
S.append(tbl([["Print preset", "Process and era", "Look", "How the settings were chosen"],
  ["KC Gallery Print", "An exhibition print from the slide, 1946-2011 - a generic look, not one material.", "Deep but open blacks, firm mid-tones, gentle highlight shoulder, neutral paper white.", "Tone curve fitted to 203 museum prints (161 dye transfers, 42 Cibachromes); saturation +5; no other color change."],
  ["KC Type R Print", "Direct reversal color paper, 1954 on - the standard lab print from a slide.", "Contrasty, less deep black, slightly orange yellows, muddier greens.", "Print model contrast 1.2, black density ~2.2; yellow hue -6, green saturation -8."],
  ["KC Internegative Print", "Drugstore/lab print via a copy negative, 1950s on.", "Flat, muddy shadows, dull whites, muted color.", "Low-contrast curve (about 0.85), set by hand; saturation -12, yellow/green tweaks."],
  ["KC Edge Burn", "Darkroom edge burning, with any print preset.", "Edges and corners a little darker, following the crop (Color Priority, so hues hold).", "Post-Crop Vignette -15, the same as T-MAX 100's and Gold 200's edge burn. A printing technique and a matter of taste, not film data: use its Amount slider."]],
  [1.25, 1.85, 1.9, 2.0]))
P("KC Reset Print clears the print presets and KC Edge Burn. Why a print preset looks the way it does, and how the print methods differ: Printing Kodachrome in depth, in Part 2.")
P("Using the LUTs in other apps", H1)
P("The folder <b>LUTs (cube)</b> holds the eight profiles as .cube files, for photo editors and video tools that read LUTs, in three versions: "
  "<b>sRGB</b> (the files at the top of the folder - also right for Rec.709 video), <b>Display P3</b> and <b>ProPhoto</b> (subfolders). "
  "A LUT carries the profile only: the presets (exposure, sharpness, lens, glow, fading, print looks) are Lightroom settings and are not in the LUTs.")
P("<b>Results depend on the app.</b> A LUT changes whatever picture the app hands it, and every raw editor has its own way of rendering "
  "a raw file. The LUTs were built on Lightroom's rendering, so in another app they can give different - sometimes interesting - results. "
  "For the look as designed, use the Lightroom profiles; in other apps, treat the LUTs as a starting point and judge by eye.", WARN)
P("What the LUTs expect", H2)
for t in ["<b>A neutral, finished rendering.</b> The LUTs were built on Lightroom's standard rendering of a raw file "
          "(Adobe Standard, tone sliders at zero). Apply them to an image that looks like that - normal contrast and saturation - not to log or flat "
          "video footage and not on top of a punchy camera style.",
          "<b>Correct white balance</b> - grays neutral, as for the profiles.",
          "<b>Lens correction first.</b> The .cube LUTs expect a lens-corrected photo. Lightroom removes lens vignetting automatically; apps that do not (some raw editors, depending on their settings) pass the corner falloff into the LUT, and the Kodachrome contrast deepens it (a corner 0.5 stop dark becomes 0.5-0.8 stop) - turn on lens or vignetting correction before the LUT.",
          "<b>The version that matches the document.</b> A .cube file cannot say which color space it is in: the app feeds it the document's "
          "(or timeline's) numbers. Use the sRGB set in sRGB documents and Rec.709 video, the Display P3 set in Display P3 documents and the ProPhoto set "
          "in ProPhoto documents. A mismatch shifts the colors - the sRGB LUT in a ProPhoto document is clearly off, in a Display P3 document only "
          "slightly. The wide colors of the 1955-1973, K25, K64 and dye-bleach print profiles are in their Display P3 and ProPhoto LUTs; the sRGB LUTs stop at sRGB."]:
    BL(t)
P("Applying them", H2)
for t in ["<b>Photoshop:</b> Layer &gt; New Adjustment Layer &gt; Color Lookup, then 3DLUT File &gt; Load 3D LUT - the version that matches the "
          "document's color profile.",
          "<b>Affinity Photo:</b> add a LUT adjustment layer and load the .cube - the version that matches the document's color profile.",
          "<b>Raw editors:</b> load the .cube in the app's LUT tool, on top of the app's most neutral camera profile, "
          "with lens correction on. Use the version for the color space the app's LUT tool works in; if the app does not say, compare the "
          "sRGB and ProPhoto versions with the same photo in Lightroom. These apps render raw files differently from Lightroom, so the same "
          "LUT can look stronger or weaker - see Results depend on the app, above.",
          "<b>Video (DaVinci Resolve and others):</b> use the sRGB set (Rec.709 has the same primaries). The LUTs were made for stills; apply them to a normal Rec.709 image, after any log-to-Rec.709 "
          "conversion, never directly to log footage.",
          "<b>Capture One</b> does not import .cube LUTs.",
          "<b>Strength:</b> lower the layer opacity or the app's LUT amount to dial the look back.",
          "<b>The preset effects by hand:</b> KC Classic Slide is -1/3 stop exposure; fading, lens and print "
          "looks were set for Lightroom and have no LUT equivalent."]:
    BL(t)
kl0 = len(S)
P("Tips and known limits", H1)
for t in ["Lightroom presets set fixed values: applying one again changes nothing, and it replaces your own values for the same sliders.",
          "A preset cannot delete a mask. KC Grain 35mm and every era recipe add a \"Grain highlights\" mask (earlier releases' grain presets added one too), KC Fill Flash a \"Fill flash\" mask, and KC Film Sharpness K25 / K64 and the K25 / K64 slide recipes a \"Film sharpness\" mask; to remove one, delete it in the Masking panel (KC Reset All resets the sliders only). Photos edited with KC Old Lens before Release 1.28 still carry its old mask; delete that too.",
          "Resets also clear your own edits to the same sliders.",
          "Install cleanly: delete all older Kodachrome profiles and KC presets first (README). Old files with the same names or IDs show up as duplicates or hide the era recipes. Exception: keep 1956-2010 KC Slide (no longer included) if photos you edited with it should keep their look.",
          "Era recipes overwrite the profile and every KC slider.",
          "Don't add a print preset to a Dye-Bleach Print profile: that would print the print.",
          "Some blue/violet flowers recorded pinker on film because they reflect far-red light. Cameras filter that light out, so no profile can recreate it."]:
    BL(t)
S[kl0:] = [KeepTogether(S[kl0:])]
P("FAQ", H1)                                                                                             # 1.51
Q = ParagraphStyle("faq_q", parent=B, fontName="Helvetica-Bold", spaceBefore=6, spaceAfter=1, keepWithNext=1)
P("Why is there a profile for Kodachrome 25 and 64, but not for Kodachrome II or Kodachrome X?", Q)
P("Because the profiles follow what the data can tell apart. Kodachrome 25 and 64 (1974-2010) are the only Kodachromes Kodak published "
  "full data for, so each has its own profile built from that data. For the earlier films there are only the slides themselves: one "
  "photographer's slides from 1940 to 1969 (the Cushman collection) show one clear change, in the mid-1950s - mainly richer skies - most "
  "likely the K-11 process of 1955, not a new film. Kodachrome II and X (1961-62) were measured too, and a profile for them was built "
  "and then withdrawn before release (2.1.1): most of their paler skies came from lighter scans of a film with lighter blacks, not from "
  "different color; a shift of reds toward crimson was not borne out; and what remained differed from 1955-1973 less than K25 differs "
  "from K64 - below what shows in a photo. So 1955-1973 covers Kodachrome, Kodachrome II and X. Their blue hue did carry into Kodachrome "
  "25 and 64 (see Kodachrome 25 and 64 from Kodak's data). Hence 1939-1954, 1955-1973, K25 and K64, plus "
  "the 4x5 sheet film used for portraits and studio work. The three later profiles often look almost identical, because the data says "
  "they should. Details: Eras, in Part 2.")
P("Why are the skies different from what I see in online scans?", Q)
P("Most online scans differ from the slide in at least one way:")
for t in ["faded by projection, which turns light skies teal;",
          "the scanner's own color;",
          "edited before posting."]:
    BL(t)
P("The profiles follow Kodak's film data and archive measurements instead: a typical clear sky sits slightly toward violet compared with a "
  "modern camera, and turns teal only as the sky gets brighter, as the film did. If you want the faded-slide look, use KC Projector Fading 20 min.")
P("Why is the grain so subtle?", Q)
P("Kodachrome was famously fine-grained. KC Grain 35mm sets the grain at its measured strength (Kodak's data, for a file of about 24 MP), which is "
  "barely visible at 100 % - in testing it needed about three times that strength to show at a full-screen view. It still adds a little "
  "analog texture that a clean digital file lacks. If you want visible grain, raise the preset's Amount.")
P("I like the projector-fading look, but I want more or less than 20 minutes of projection.", Q)
P("Use the preset's Amount slider. The effect scales linearly with projection time: Amount 50 = about 10 minutes, 150 = about 30 minutes, "
  "and 200 (the maximum) = about 40 minutes.")
S.append(PageBreak())
P("PART 2 &nbsp;\u00b7&nbsp; BACKGROUND: HOW THE LOOKS WERE MADE", PART)
P("For readers who want the detail: where the data came from, what was measured, and what was tried and dropped. Nothing here is needed to use the profiles.")
P("Kodachrome in brief", H1)
P("Kodachrome was invented by Leopold Mannes and Leopold Godowsky Jr. and launched by Kodak in 1935 (35 mm slides from 1936). "
  "Unlike other color films it carried no dyes or dye couplers: the three color layers were dyed one at a time during processing. "
  "That made the film very sharp and grainless-looking, and the slides extremely stable in dark storage, but it also meant only a few "
  "specialized labs could process it. Original Kodachrome (ASA 10) gave way to Kodachrome II (ASA 25) in 1961 and Kodachrome-X (ASA 64) in 1962; "
  "the K-14 process and Kodachrome 25/64 followed in 1974. Kodak stopped making it in 2009 and the last lab, Dwayne's Photo in Kansas, "
  "processed its final roll at the end of 2010.")
P("The look people remember: dense, contrasty slides with deep blues, strong reds, warm yellows and muted, slightly dark greens - "
  "viewed on a projector screen or a light box.")
P("How the profiles were made", H1)
P("Principles", H2)
for t in ["<b>Profile names in this history.</b> Release 2.0 renamed 1939-1955 KC Slide to 1939-1954 KC Slide (unchanged) and replaced "
          "1956-2010 KC Slide with 1955-1973 KC Slide (its color, with lighter foliage) and the two Kodak-data profiles for Kodachrome 25 and 64. "
          "Paragraphs about releases before 2.0 use the names of the time.",
          "<b>Colors follow the slides</b>, not memory. The color of each profile is fitted statistically from 161 test photos (12 cameras) to the slide scans of its era. Release 1.11 removed every hand-set color adjustment that a like-for-like measurement on the slides (skies, foliage, faces) did not support. Two remain: foliage is less saturated than the fit alone gives (the same in every archive), and saturation is held even across the blues (slide skies are no more saturated than a modern camera's).",
          "<b>Checked in Lightroom:</b> a photo exported from Lightroom with a profile matches the profile's computed result to within about a twentieth of the change the profile makes. Lightroom applies Point Curve, Color Mixer and Saturation <i>before</i> the profile and Color Grading after it; the print presets are fitted for that order (Release 1.12).",
          "<b>Grays stay exactly neutral.</b> Properly balanced Kodachrome renders neutrals neutral, so the profiles never tint whites or grays.",
          "<b>Darks keep their color (Release 2.3).</b> Slide film makes a color darker by adding dye, so a red in shade stays a deep red. Kodak's data for Kodachrome 64 keeps about 16 % more of a color's saturation as it darkens than Lightroom's default rendering, and so do the 1939-1954, K25 and K64 profiles; 1955-1973 KC Slide let darks gray out like the default. Since 2.3 its colors below the midtones follow Kodak's data (shaded greens and dark blues change most; grays, midtones and highlights unchanged). Cushman's 1955-69 slides have the richest darks of any archive measured.",
          "<b>Sharpness.</b> Kodak's MTF curves for Kodachrome 25 and 64, with a 35 mm frame spread across the width of a digital file, show the film holding less of the finest detail than a modern camera file - fine twigs and textures a few pixels across at two-fifths to nine-tenths of a digital file's contrast - and lifting medium detail above it, through development edge effects: Kodachrome 25 by about 26-38 %, Kodachrome 64 by about 13-22 %. Lightroom's Texture and Clarity lift fine and medium detail together and its Sharpening the finest pixels, so none of them can reproduce that; KC Classic Slide's Texture +10 / Clarity +5 (set by eye before 2.3) went the wrong way and were removed. A mask's Sharpness slider can: from 0 to -50 it only takes away Lightroom's own sharpening, and below -50 it softens the finest detail. Measured on a test chart exported from Lightroom, -51 comes closest to Kodachrome 25 and 64 on a file of about 24 MP (two to three times as close as Lightroom's default sharpening, which crisps fine detail the film did not hold) - that is the mask in KC Film Sharpness K25 and K64. Its softening is a fixed number of pixels whatever the file size, hence -50 / -52 for smaller / larger files. Kodak published these curves only for Kodachrome 25 and 64, so only those two presets and their recipes have it, each with Texture set from the same curves to restore that medium-detail lift - the size of small objects in a 24 MP file: +35 for Kodachrome 25 and +7 for Kodachrome 64 (Release 2.6; Release 2.5 had +8 / -10, from a misread of Kodak's chart that put every value about 20 % low - Kodak's 1977 data sheets agree with the corrected values). Texture is a slider, so it is easy to change. So part of the crispness people remember is in the film - its edge effects - and part came from the colors and deep darks.",
          "<b>No grain and no vignette</b> in the profiles; colors beyond sRGB are preserved.",
          "<b>Gamut limit from Kodak's data, used with care:</b> Kodak's Q-60 K3 target (264 colors made on 1999 Kodachrome) shows how saturated the film can be, and the profiles ease colors back toward that edge. The patches cover the film unevenly, though - some regions have none - and real slides go past the edge in several hues. In practice it only held the profiles below what the slides show in the most vivid reds; there it is raised to match the slides (see 'Reds follow the slides'). The same data showed the Creative Commons scans held colors the film cannot produce, so the 1956-2010 profile is fitted on two institutional archives as well.",
          "<b>Scan casts removed:</b> each slide archive's overall color cast (a slight purple-magenta in two of them, from scanning rather than the film) is removed before fitting, one correction per archive so that Kodachrome's real blue skies are not grayed. Grays in every profile are exactly neutral.",
          "<b>Wide color (Release 1.30).</b> Kodachrome could record some colors beyond sRGB: of the 264 patches of Kodak's Q-60 K3 target, made on the film, 28 lie outside sRGB (deep blues, teal-greens and cyans, some reds and yellows) and only 4 outside Display P3. 1956-2010 KC Slide is now a Display P3 table: inside sRGB it renders as before (measured differences far below what the eye can see), and colors that reach the sRGB edge may go further, as far as Kodak's K3 data and our film model built from Kodak's datasheets reach, never past Display P3. On typical photos that is a fraction of a percent of the pixels, in painted metal, flowers and signs; it shows only on wide-gamut displays and in exports in Display P3 or ProPhoto. The two earlier profiles stay sRGB, because Kodak's measurements describe the 1970s-90s film and the earlier dyes were never measured. In Release 2.0 the 1955-1973, K25 and K64 profiles are Display P3 tables; colors that would pass Display P3 are moved to its edge at the same lightness and hue instead of being clipped."]:
    BL(t)
P("Eras: why these slide profiles", H2)
for t in ["<b>Why these profiles.</b> The Charles W. Cushman collection (Indiana University) is one photographer's Kodachrome from 1940 to 1969, so it shows the film changing without a change of photographer. A 2026 measurement of 1,300 of his slides puts the clearest change in the mid 1950s and in the skies: sky saturation rose about 20-25% from 1955 - with one lens, in one region and one season alike - while greens turned about 2 degrees bluer and a few percent richer. From Kodachrome II (1962) his skies softened again (about 0.8-0.95 of the late-1950s saturation). Earlier releases read the mid-1950s change as richer greens; the larger measurement did not reproduce that. So the early film has its own profile (fitted to Library of Congress FSA/OWI slides 1939-45 and Cushman 1946-55) and 1955-1973 covers K-11 Kodachrome, Kodachrome II and X. Kodachrome 25 and 64 (1974-2010) are the only Kodachromes Kodak published full data for, so they have their own profiles built from that data (next section). The split at 1955 is the year Kodak introduced its K-11 processing; the slides cannot date it to the year, so slides from about 1953-57 may suit either of the first two.",
          "<b>How the early and later looks differ</b> (measured for Release 1.35 on 1939-1955 and 1956-2010 - today's 1939-1954 and the basis of 1955-1973 - on the same test photos, compared with the camera's own rendering). <i>Reds:</i> vivid reds (signs, flags, a red jacket) about 13% stronger in 1956-2010; other reds a few percent stronger (1939-1955 about 5% above the camera, 1956-2010 about 7-11%). <i>Skin tones:</i> paler in 1939-1955, as in the early slides; 1956-2010 about 10% richer. <i>Oranges and tans:</i> a little stronger than the camera in both (about 5-20%). <i>Greens:</i> strongly muted in both (about 60% of the camera's saturation); in 1956-2010 they are a little richer, clearly so for sunlit grass and foliage (about a third more than 1939-1955), and a few degrees less yellow. <i>Blues and cyans:</i> about 6-7% stronger in 1956-2010. <i>Yellows and violets:</i> practically the same. <i>Tone:</i> 1939-1955 has brighter highlights and more contrast in the upper tones; 1956-2010 follows Kodak's published Kodachrome 64 curve, with slightly deeper blacks. The 1938-1951 Sheet profiles share the early color with a denser tone.",
          "<b>Which of these differences the slides support.</b> Blues: yes - Cushman's skies change in the mid 1950s. Greens: partly - inside Cushman's slides greens change only a little (about 2 degrees bluer, a few percent richer); the later profiles' richer foliage follows the later archives. Tone: only partly - the later curve is Kodak's own data, while the early film has no published curve and its contrast is set by hand and checked against scans. Vivid reds: yes - within Cushman's slides reds are slightly stronger after the mid 1950s (5-9%), and the profiles put vivid reds 12-15% higher in 1956-2010. Muted reds: until Release 1.23 the early profiles lifted browns, brick, earth and flushed skin by 15-32%, far more than the later profile (7-10%); that came from the pooled fit to the early archives, whose reds are in fact about 10% less saturated than the profile rendered them. Releases 1.24 and 1.25 bring the early profiles' muted reds down to about the camera's level, below the later profile, as Cushman's slides suggest; vivid reds and the red hue are untouched. Skin tones: measured on faces at the same lightness, skin in the early slides is pale (a private collection of family slides and Library of Congress slides alike), and until Release 1.24 the early profiles rendered it about a third richer than that. Release 1.26 brings it to the slides' level by making the saturation of warm colors follow the camera's in proportion. The earlier fit stretched small differences in warm colors - a ruddy fold beside a nose came out as a red stripe - and Release 1.25's first correction made that worse; it was replaced. Because a profile cannot tell skin from other colors, light skin-like colors go with it (pink and salmon fabric, blond hair, tan and light wood lose about 10%), vivid reds do not; lips come out a little paler (still within the range measured on faces in the slides). The 1956-2010 profiles' skin lies within the range of the later archives and is unchanged. One independent check: a ColorChecker chart photographed on Kodachrome 64 (a forum photo of the film strip, too rough for exact numbers) shows the same pattern as the 1956-2010 profile - greens muted most and darker, reds and skin tones held, the black patch lost in the film's deepest density.",
          "<b>Why the film probably changed (conjecture).</b> Kodachrome carried no dyes: they were formed during processing, so a new process could change the colors without a new film. Kodak introduced the K-11 process in 1955, and the change in Cushman's slides falls at about that time, which makes the process the likeliest cause; we found no published account of what K-11 changed in the dyes. Kodachrome II (1961, with the K-12 process) softened Cushman's skies again, as Kodak's own description of a sharper, less contrasty film would suggest; the K-14 films of 1974 left no comparable step in our data, though the archives are thin between 1962 and 1973. Two other explanations cannot be excluded: the oldest slides have had the longest time to age, and each era is represented by different archives, scanners and photographers, which the fitting cannot fully separate from the film."]:
    BL(t)
P("Kodachrome 25 and 64 from Kodak's data (Release 2.0)", H2)
for t in ["<b>What they are.</b> Kodak published spectral sensitivities, characteristic curves and dye spectra for Kodachrome 25 and 64 (E-55). The two profiles "
          "run a photo through that data: Lightroom's rendering back to scene light, the film's three layers exposed by its own sensitivities (with the "
          "camera-to-film method of this project's Gold 200 model), Kodak's curves to densities (Status A, ANSI/ISO 5-3), and Kodak's dyes back to color. "
          "Tone and grays are those of 1955-1973 (Kodak's Kodachrome 64 curve), with black and white stretched to the display's so prints use the "
          "full tonal range. Below the darkest shadows of that tone, each profile follows its own film's curve (Release 2.1.1): Kodachrome reaches solid "
          "black about five stops under middle gray, so the last stop of shadow detail closes up a little sooner.",
          "<b>Small corrections, measured against the slides.</b> Kodak's data alone gave fuller foliage, paler and yellower skin and lemon yellows than "
          "the slide archives show - most likely the interactions between Kodachrome's layers in processing, which Kodak never published. Kodak's own "
          "Q-60 K3 target, made on the film, agrees: the uncorrected greens went past the colors Kodachrome can make about three times as often as the "
          "slide-fitted profile. So greens' saturation is set to the archives' level (x0.82 K64, x0.84 K25; refitted in Release 2.1.1), skin saturation to 110 hand-checked faces "
          "in openly licensed Flickr scans (x1.20 / x1.27), yellows turned toward orange (9 / 12 degrees), and blues and skies turned 14 degrees toward "
          "cyan (Release 2.1.1, next paragraph). Kodak's K25 curve turns skin yellower "
          "than K64's; no slide data support that, so K25's skin hue follows K64's. These are corrections to the data, not Kodak data.",
          "<b>Blues kept Kodachrome II's hue (Release 2.1.1).</b> John Margolies shot ASA 25 Kodachrome from 1972, so his slides in the Library of "
          "Congress cover Kodachrome II (1972-73) and Kodachrome 25 (from 1975) - one photographer, the same kind of subject, one scanning. Between the two "
          "the blue and sky hue did not change (within 1-5 degrees), while Kodak's data put Kodachrome 25's blues about 13 degrees more violet than "
          "Kodachrome II's as measured in Cushman's slides. Kodak's data had leaned blues toward violet before (the Kodak Data profiles removed after Release 1.8). Both profiles now turn blues and skies 14 "
          "degrees toward cyan, so K25's blue hue matches Kodachrome II's; K64 takes the same turn and keeps Kodak's small difference from K25. Only 20 "
          "Kodachrome II slides exist in that collection, mostly from three shoots, so this rests on a small sample. Saturation could not be compared: "
          "between his trips all colors rose and fell together. The most saturated blues lose a little saturation where the turn takes them past the "
          "display's color space. Release 2.3 narrows the turn on the violet side: in 2.1.1 it also caught strong purples (a purple shirt or "
          "flower), turning them bluish; purples now keep the hue of Kodak's data, while blues and skies are unchanged (within 0.1 degree).",
          "<b>Limited latitude (Release 2.5).</b> A slide has no detail beyond clear film: Kodak's curves put that point about 3.0 stops over "
          "middle gray for Kodachrome 25 and 3.7 for Kodachrome 64, while Lightroom keeps rolling highlights off to about 5.9 stops. From Release 2.5 the "
          "K25 / K64 profiles follow the film's own tone above middle gray, read through Lightroom's measured highlight curve, so the brightest areas "
          "clear to white where the slide's did and bright colors whose lightest layers clear lose those dyes; shadows, midtones, black and white are "
          "unchanged. The change is mild - most visible in bright scenes with K25 (in the test set, up to a fifth of a photo moved slightly). Highlights "
          "pulled back with Lightroom's Highlights or Exposure sliders reach the profile below the film's limit, so the profile cannot clip them.",
          "<b>What the data supports, and what it cannot.</b> Hue: the Kodak-data profiles move reds, oranges, deep blues and greens toward the "
          "archives, more than the slide-fitted profiles did. Foliage brightness: the archives show foliage as light, relative to the rest of the frame, "
          "as these profiles leave it - which is why 1955-1973 now lightens foliage too. Same-scene data (Kodachrome and digital of the same subject) "
          "would settle the exact levels; none is published.",
          "<b>Why they look so alike.</b> After the corrections the three later profiles differ by little - often less than what the eye picks out in a "
          "single photo. That is the result, not a shortcoming: nothing in the data says K25, K64 and late-1950s-60s Kodachrome looked more different."]:
    BL(t)
P("The dye-bleach prints (Release 2.7)", H2)
for t in ["<b>A second photograph, not an adjustment.</b> The slide is a color filter in front of the print material. Its own spectrum, from its dyes, exposes the material's "
          "three layers; the material's curves say how much dye is bleached away, and what is left gives the print's color. Ilford published the curves, "
          "sensitivity and dyes of its Ilfochrome Micrographic film and says those dyes are typical of the whole family. That film is harder than the paper, so "
          "its curves are stretched to the contrast Ilford published for medium-grade paper. Middle gray prints neutral and as bright as on the slide. It is "
          "the same material as this project's EKTACHROME 64 dye-bleach print.",
          "<b>The slide behind the K25 and K64 prints</b> is Kodak's data without the slide profiles' corrections toward archives. Those corrections are colors measured "
          "on scans; a print is exposed by dyes, and the dyes that would make the corrected colors printed skies teal. Greens are the exception: they start from the slide profile's own color, archive correction included (below). "
          "Reds going into the film are fitted to measured paint chips.",
          "<b>The 1955-1973 print</b> starts from that slide profile. No dye data were published for those films, so Kodachrome 64's dyes stand in; Kodachrome "
          "25's gave the same picture. Its skies lean toward cyan (a clear sky goes from hue 246 on the slide to 232, as in the EKTACHROME 64 print; K64's print 238, "
          "K25's 246): the slide's colors come from archives, and there is no film data to print from instead. There is no dye-bleach print of the earlier Kodachromes, because the material was not sold in their time.",
          "<b>Strong reds keep their detail - a printing choice.</b> In a vivid red the print's cyan dye runs out at about middle brightness, so an unmasked print turns "
          "every brighter red into the same flat red. Printers fought that with masks made through a red filter. Here the redder a color is, the more its lightness "
          "comes from the slide, while its hue and strength stay the print's. Skin does not visibly change: the step starts above the redness of three quarters of 100 skin "
          "tones measured by NIST, and moves the reddest of them by 0.1 at most (Oklab x100; about 2 is visible).",
          "<b>Greens keep the material's character - also a printing choice.</b> Dark leaves fall to the bottom of the material's curves, where red and blue run out together, "
          "so they turned blue-green and far too strong. Now a green is the slide profile's color times what the material does to that green, and for greens darker than middle "
          "gray, what it does at middle gray, where the print is balanced. There the material makes them 11-14 % stronger and about 9 degrees bluer than the slide, so greens stay "
          "bolder than the slide's in light and shade alike. Using the slide's color alone was tried and lost that character. "
          "Contrast masks for shadows, surface gloss and the paper base are not modeled."]:
    BL(t)
P("Color by color", H2)
for t in ["<b>Skies:</b> in a typical slide, clear skies sit slightly on the violet side of a modern camera's rendering. Earlier releases pulled blues toward cyan by eye; that adjustment is gone.",
          "<b>Skies, oranges and yellows change with exposure and lightness (Release 1.27).</b> On Kodachrome a blue sky drifts toward teal as it gets brighter and leans violet when darker - Kodak's film data predict it, and 2,463 Cushman slides show it (brighter frames, tealer skies). Oranges and yellows turn more golden when lighter and redder when darker; the slides show it, and an independent spectral model of Kodachrome 64 (Spektrafilm) reproduces it. A camera keeps hues steady, so the profiles now add these shifts. This is why underexposed slides - Cushman's habit, and KC Classic Slide's -1/3 stop - keep their skies blue. Reds stay steady on the film and are unchanged. A similar shift for foliage was tried and dropped: only one of three measures supported it, and it made the edge between sunlit and shaded leaves look harsh.",
          "<b>Reds follow the slides, including the most vivid ones (Release 1.14).</b> Ordinary reds were checked on flags (red against white stripes of the same flag) in five slides from the late 1930s to 1988: the profiles match their lightness and fall within their saturation. The most vivid reds go further than Kodak's Q-60 K3 target suggests the film can: later-era institutional scans (Margolies, Cushman 1956-61) and copies of slides from a private family collection reach about 1.25 times the target's limit, while the profiles stopped near 1.1. The red ceiling is now raised to match (1939-1955 and 1938-1951 profiles x1.25, 1956-2010 x1.15). Only the most vivid reds change; skin, sunsets and all other colors are unaffected. Real slides pass the K3 edge in other hues too (yellows, yellow-greens, blues, violets), but there it did not hold the profiles back: yellows and greens sit well below it because the slides render them less saturated than a camera, and in blues and violets the profiles pass the edge in places just as the slides do, matching their saturation. Reds were the only colors it held below the slides.",
          "<b>Crimson reds stay red (Release 1.19).</b> On bluish reds - a red fleece jacket, a flag - the profiles used to turn the color a few degrees toward magenta and render it darker and duller than the camera. No slide source shows reds cooler than a camera does: flags in slides from the 1930s to the 1980s and brand signs in the Margolies archive are as warm or warmer. Saturated crimson reds now move toward scarlet (most for the bluest reds, not at all for reds that are already scarlet, so nothing turns orange) and saturated reds are slightly lighter and richer (Release 1.29 takes most of that lightening back in the slide profiles - next paragraph). Faces set the limit: lips were measured against the skin of the same face in the slide archives and the profiles already matched, so the correction is kept off lips and cheeks (checked on every face in the test photos). In the 1939-1955 and 1938-1951 profiles the same reds remain a little denser, as everything in their dark midtones is.",
          "<b>Reds a little deeper (Release 1.29).</b> Releases 1.11 and 1.19 had left strong reds lighter than the camera records them, while every film reference makes them darker: Kodak's Kodachrome 64 data, the Spektrafilm model, and red measured against the white of the same flag or sign in slides (Library of Congress and Cushman archive scans, a freshly painted stop sign). Strong reds in the two slide profiles are now darker at the same saturation and hue - by 0.03 in 1956-2010 and 0.01 in 1939-1955 (Oklab lightness) - which puts red at about 0.96 of the camera's lightness relative to white, as those sources show; the 1938-1951 Sheet profile was already there and is unchanged. Saturation was checked as well: the early profiles' vivid reds sit at the upper end of the same-object slide range (Cushman's 1940 flag, a fresh sign), and a version cut to the pooled archive average looked washed out, so saturation is unchanged. Lips, skin and all other colors are not affected.",
          "<b>Shadows follow the film (Release 1.18).</b> Kodachrome's shadows are dense: Kodak's published curve for Kodachrome 64 compresses the dark tones strongly on the way to a very deep black, and the 1956-2010 profiles now follow that curve all the way down - contrast falls smoothly toward pure black, with Kodak's own contrast from the midtones up. The 1939-1955 and 1938-1951 profiles have the same kind of toe (no Kodak curve was published for that film, so theirs is set by hand and checked against scans). Slide scans show lighter shadows than this because scanners and copy setups add stray light and none reaches the film's real black; Release 1.16 and 1.17 opened the shadows to match the scans, which left a flat, low-contrast step just above black, so that change was withdrawn. If you want more open shadows on a photo, use Lightroom's Shadows slider. The print presets are those of Release 1.15 again.",
          "<b>Greens: muted before 1956, livelier after (Release 1.17).</b> In the 1939-1955 and 1938-1951 profiles greens are muted because the slides' are: at the same brightness they sit at or slightly above the institutional archives and copies of slides from a private family collection. For film from 1962 on the sources split. Typical greens agree everywhere, but two independent samples of Flickr scans (the second: 41 slides dated 1962-2001 from 25 uploaders) show the most vivid greens about 16-26% richer than two institutional archives do - one of roadside buildings with little foliage, the other overexposed. The 1956-2010 profiles follow the Flickr samples for vivid greens (sunlit grass and foliage) and leave typical greens as they were. This is a judgment between sources, and it also sets the two eras further apart. An earlier build with richer greens overall had been fitted to one Flickr set alone and overshot even it.",
          "<b>Signatures at full strength (Release 1.12):</b> sky hue, foliage saturation and lightness, and face saturation are set to the median archive wherever the archives agree, instead of whatever the statistical fit happened to give - the fit was shown to deliver only about a third of real hue differences.",
          "<b>The private family collection and blues:</b> its slides are camera copies (raw, Adobe Standard), and their sky color varies with the copy setup - mostly the Sigma camera's own rendering, about 18 degrees more cyan; the other cameras agree within about 10 degrees. They are left out of the color fit and used for skin tones and, since Release 1.14, for the ceiling of the most vivid classic-era reds.",
          "<b>Fading is a preset, not in the profiles.</b> Projection fades Kodachrome's magenta dye first and most in the lightest areas (Wilhelm 1993, ch. 6: about 1 hour "
          "of total projection is the limit of acceptable change, 20 minutes for critical viewing); in dark storage the dyes barely change. Modeled against the archive "
          "measurements, fading accounts for at most a third to a half of the teal seen in pale archive skies, and for none of the profiles' sky drift, which comes from "
          "Kodak's film data. So the profiles stay unfaded, and KC Projector Fading 20 min adds fading when wanted. Other projection times are set with its Amount slider (Amount = minutes / 20 x 100): Wilhelm's losses grow close to "
          "linearly with time over the first hour, and Lightroom scales every setting of a preset in proportion to Amount. Its default of 20 minutes is a choice among Wilhelm's "
          "two limits (20 minutes critical, 1 hour general): fitted at 1 hour, it looked too strong for the familiar Kodachrome look, so the default sits at the stricter limit."]:
    BL(t)
P("Tried and removed", H2)
for t in ["<b>Removed: 1939-41 Kodachrome Early</b> (until Release 1.10). Its cyan sky turned out to be an overall cast of the surviving early slides, not a property of the sky; the small differences left after removing the cast follow how the slides were mounted and what they show, not the film. Use 1939-1955 KC Slide.",
          "<b>Checked, not added:</b> a 'last roll' (2010) profile was tested against the Margolies archive (Library of Congress, 1974-2008). "
          "The slides showed no measurable fading and late Kodachrome matched the 1956-2010 profile, so it was dropped.",
          "<b>Removed: Kodak Data profiles</b> (until Release 1.8). Built from Kodak's published data sheets alone, they did not look like Kodachrome: a photo gives three color values, not the full spectrum the film responded to, and Kodak never published its process effects. Neither modeled layer interactions nor spectra from measured real surfaces closed the gap. Kodak's data still set the 1956-2010 tone curve and the grain. Release 2.0 returns to Kodak's data for Kodachrome 25 and 64 with better methods and small corrections measured against the slides (see Kodachrome 25 and 64 from Kodak's data).",
          "<b>Removed: the v.2 pale-sky profiles</b> (until Release 1.26). They turned light skies teal at every exposure; the three profiles now do what the film did - teal only as a sky gets brighter.",
          "<b>Removed: projected profiles</b> (until Release 1.3). Their extra contrast and color were set by hand, not measured - no scan shows how a slide looked on the screen - and a published color-appearance model (CAM16) predicts the opposite: a projected slide shown on a monitor looks slightly flatter and paler than the slide profiles."]:
    BL(t)
P("Printing Kodachrome in depth", H1)
P("A primer: how the print methods differ", H2)
P("Every color print is three dye images (cyan, magenta, yellow) on a white base. The methods differ in <b>how the dyes get there</b> "
  "and <b>whether the print is made straight from the slide or via a negative</b>.")
for t in ["<b>Dyes formed in the paper (chromogenic)</b> - Type R, internegative C-prints, and Kodak's early Kodachrome Prints. "
          "Developing the exposed silver creates the dyes at the same time. Cheap and automated, so this is what most people got. "
          "The dyes are less pure (an orange-leaning yellow that muddies greens) and older prints fade or shift color over decades.",
          "<b>Dyes already in the paper, bleached away (dye bleach)</b> - Cibachrome / Ilfochrome. The paper starts fully dyed; "
          "exposure and processing remove dye where it isn't wanted. The dyes can be much purer and more stable, the plastic base is glossy "
          "and the image very sharp - but the paper is contrasty and needs skill or masks to tame it.",
          "<b>Dyes transferred one at a time (dye imbibition)</b> - dye transfer. Three gelatin relief matrices are soaked in dye and pressed "
          "onto paper in register. Each color's contrast and density can be adjusted separately, giving the most control and the most accurate "
          "color, at great cost in time and materials. Used for advertising, magazines and fine-art prints.",
          "<b>Straight from the slide vs via a negative.</b> Printing a slide directly (Type R, Cibachrome) adds contrast on top of an already "
          "contrasty original: shadows block and highlights burn unless masked. Going through a copy negative (internegative) or separation negatives "
          "(dye transfer) lets the printer control contrast - but a cheap internegative also adds an extra, lossy generation, which is why drugstore "
          "prints from slides look flat and muddy."]:
    BL(t)
S.append(KeepTogether(tbl([["Method", "Route", "Contrast", "Color", "Permanence", "Typical use"],
  ["Dye transfer (1946-94)", "Separation negatives -> 3 matrices", "Set by printer; long scale", "Purest yellows, most accurate; rich darks", "Excellent in the dark", "Ads, magazines, gallery prints"],
  ["Cibachrome / Ilfochrome (1963-2011) - the Dye-Bleach Print profiles", "Direct from slide", "High (masked for exhibitions)", "Brilliant, pure; very sharp", "Very good", "Exhibition and enthusiast prints"],
  ["Type R (1954 on)", "Direct from slide", "High", "Good; orange-leaning yellow", "Moderate", "Lab prints from slides"],
  ["Internegative C-print (1950s on)", "Slide -> copy negative -> print", "Low, muddy shadows", "Muted", "Moderate (older: poor)", "Drugstore prints from slides"],
  ["Kodachrome Prints / Minicolor (1941-55)", "Kodachrome-type reversal on white plastic, Kodak only", "Lowered by masking for enlargements", "Kodachrome-like", "-", "Early wallet prints and enlargements (no preset)"]],
  [1.35, 1.25, 1.05, 1.25, 0.9, 1.2])))
S.append(Spacer(1, 6))
P("How the print presets' settings were chosen", H2)
P("Curves come from a simple print model built on published figures (Ilford's Ilfochrome datasheet; Ctein on dye transfer). "
  "Color was checked against 161 dye transfer, 399 chromogenic and 11 Cibachrome prints at the Art Institute of Chicago, and tone against 42 Cibachromes by 32 photographers (Art Institute of Chicago, Minneapolis Institute of Art): the prints' reds look more orange than the slides' in the museum photographs, but that comes from the warm museum lighting: with each print corrected by its own paper border, saturated reds match the slides, so the presets leave red hue alone; "
  "the dye transfers' blues came out weaker than the slides' in pooled comparisons, but the Cibachromes did not show it and the prints and slides are of different subjects, so since Release 1.21 KC Gallery Print leaves blues alone. Other saturation amounts remain judgment. All three print curves were refitted in Release 1.12 for the order in which Lightroom applies them (before the profile), and since Release 1.22 KC Gallery Print no longer warms the paper white: the museum dye transfers' margins are very slightly warm, but it cannot be told whether the paper was off-white when new or has yellowed since. <b>What KC Gallery Print is not:</b> a measured Ilfochrome (Cibachrome). Ilford's data sheet for the paper gives only three figures per grade (medium grade: exposure range 2.05, density range 2.05, mid-tone contrast 1.15). A print preset computed from those alone, with shadows opened the way printers masked contrasty slides, comes out close to the slide itself - too subtle to be worth a preset - while the museum scans the Gallery curve was fitted to are stronger, partly because of how prints are photographed. So Gallery Print stays as a generic exhibition-print look, for any of the slide profiles; for a print on this material use the Dye-Bleach Print profiles (Release 2.7), built since from curves and dyes Ilford published for a film version of it. <b>Why one gallery preset:</b> real dye transfers and Cibachromes differ mainly in shadow depth (Cibachrome's blacks are deeper), and separate presets fitted to each differed too little to be worth choosing between - so one preset sits between them.")
P("Sources: a private collection of family slides; Library of Congress FSA/OWI and John Margolies collections; Kodak publications E-88 (Kodachrome 64) and E-55 (Kodachrome 25/64/200 Professional); Kodak Q-60 K3 Kodachrome target reference data (1999:10 batch); ANSI/ISO 5-3-1995 Status A spectral products (fitted numbers only); openly licensed Kodachrome scans on Flickr (via Openverse); Indiana University Charles W. Cushman collection (color statistics only; no images included); "
  "Ilford Ilfochrome Classic datasheet (2003) and Technical Information Ilfochrome Micrographic (undated); Munsell chip reflectances by OwlMightyCh, film-scan-calibration (CC BY 4.0); camera sensor data, Academy rawtoaces-data; NIST Reference Data Set of Human Skin Reflectance (Cooksey, Allen and Tsai, 2017); Art Institute of Chicago and Minneapolis Institute of Art print images (analysis only); Ctein, ctein.com and The Online Photographer on dye transfer; filmcolors.org; Photrio forum. "
  "Full revision history: CHANGELOG.md.", ParagraphStyle("src", parent=C, textColor=colors.gray, spaceBefore=6))
P(TM_NOTICE + " Cibachrome and Ilfochrome are trademarks of their respective owners, named here only to describe a historical process.", ParagraphStyle("tm", parent=C, textColor=colors.gray, spaceBefore=4))   # 1.40
P(LICENSE_LINE, ParagraphStyle("lic", parent=C, textColor=colors.gray, spaceBefore=2))
def foot(c, d):
    c.saveState(); c.setFont("Helvetica", 7.5); c.setFillColor(colors.gray); c.drawRightString(7.75 * inch, 0.4 * inch, f"Kodachrome for Lightroom - page {d.page}"); c.restoreState()
Doc("Kodachrome_for_Lightroom_Guide.pdf", pagesize=letter, leftMargin=.75*inch, rightMargin=.75*inch, topMargin=.6*inch, bottomMargin=.65*inch,
                  title="Kodachrome for Lightroom", author="Mark Rouleau").multiBuild(S, onFirstPage=foot, onLaterPages=foot)   # 1.44: two passes for the contents page numbers
