"""presets.py 1.0 (2026-12-25) - Kodalith sharpness presets, reset and one-click recipes. Global settings only, no masks.

Sharpness: Lightroom Sharpening Amount / 1.0 / 25 and Texture 0, fitted to Kodalith's measured MTF by
tools/fit_film_sharpness.py. The file layout is tmax100/extras.py's writer; a recipe embeds the profile as tmax100/recipes.py does.
No grain preset: no granularity figure for Kodalith was found (README.md). No fill flash: the other films' preset was tuned on
gentler film, and has not been tried on this one."""
import importlib.util, os, re, uuid
from xml.etree import ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
def _load(name, fn):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, "..", "tmax100", fn)); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m); return m
EX = _load("tmax100_extras", "extras.py"); RC = _load("tmax100_recipes", "recipes.py")
GROUP, RGROUP = "Kodalith", "Kodalith Recipes"
SHARP = lambda s: dict(Texture=0, Sharpness=s, SharpenRadius="+1.0", SharpenDetail=25)
FS35, FS45, RESET = "Kodalith Film Sharpness 35mm", "Kodalith Film Sharpness 4x5 No-AA", "Kodalith Reset"
PRESETS = {   # name: (Sharpening Amount, description)
    FS35: (0, "Kodalith's own sharpness on a 35 mm frame, for any camera. The film holds less fine detail there than a digital file, so this "
              "turns Lightroom's sharpening off (Sharpening 0, Texture 0). From MTF measurements of Kodalith Type 3 (RIT, 1977). Optional."),
    FS45: (10, "Kodalith's own sharpness on a 4x5 sheet, for cameras without an anti-aliasing filter (Sharpening 10, Texture 0). With such a "
               "filter Lightroom's default sharpening already fits: use Kodalith Reset. From MTF measurements of Kodalith Type 3 (RIT, 1977). Optional."),
    RESET: (40, "Sets Texture to 0 and Sharpening to Lightroom's raw default (40 / 1.0 / 25), undoing the Film Sharpness presets and the recipes' "
                "sharpness. The profile stays."),
}
RECIPES = {   # name: (profile stem, sharpness preset)
    "Kodalith D-11 Scan 35mm": ("Kodalith_D-11_Scan", FS35),
    "Kodalith D-11 Print 35mm": ("Kodalith_D-11_Print", FS35),
}
fname = lambda n: n.replace(" ", "_") + ".xmp"
uid = lambda kind, n: uuid.uuid5(uuid.NAMESPACE_URL, f"kodalith-{kind}:{n}").hex.upper()

def _one(pat, new, t):
    t, n = re.subn(pat, lambda m: new, t, flags=re.S); assert n == 1, (pat, n); return t

def preset_xmp(name, version, tmp):
    s, desc = PRESETS[name]; old = EX.GROUP; EX.GROUP = GROUP
    try: EX.write(tmp, name, SHARP(s), "False", desc, version)
    finally: EX.GROUP = old
    with open(tmp, encoding="utf-8") as f: t = f.read()
    os.remove(tmp); return _one(r'crs:UUID="[^"]*"', f'crs:UUID="{uid("preset", name)}"', t)

def recipe_xmp(name, version, preset_text, profile_text):
    stem, sharp = RECIPES[name]; t = preset_text
    desc = (f"Recipe: {RC.alt(profile_text, 'Name')} + {sharp}, in one click. Replaces your Texture and Sharpening Amount, Radius and Detail. "
            f"To undo it, choose another profile and apply {RESET}. Version {version}.")
    t = _one(r'crs:UUID="[^"]*"', f'crs:UUID="{uid("recipe", name)}"', t)
    t = _one(r'\n   crs:RequiresRGBTables="False"', "", t)
    for tag, val in (("Name", name), ("Group", RGROUP), ("Description", desc)):
        t, n = re.subn(rf'(<crs:{tag}>\s*<rdf:Alt>\s*<rdf:li xml:lang="x-default">)[^<]*(<)', lambda m: m.group(1) + val + m.group(2), t); assert n == 1
    assert t.count(RC.END) == 1; t = t.replace(RC.END, RC.look_xml(profile_text) + RC.END)
    ET.fromstring(t); return t

def write(out, version):
    w = lambda p, t: open(p, "w", newline="\n", encoding="utf-8").write(t)
    P = {n: preset_xmp(n, version, os.path.join(out, "Presets", "tmp")) for n in PRESETS}
    for n, t in P.items(): ET.fromstring(t); w(os.path.join(out, "Presets", fname(n)), t)
    for n, (stem, sharp) in RECIPES.items():
        prof = open(os.path.join(out, "Profiles", stem + ".xmp"), encoding="utf-8").read()
        w(os.path.join(out, "Recipes", fname(n)), recipe_xmp(n, version, P[sharp], prof))
