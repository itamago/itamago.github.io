"""Web fonts of the site : subsets of the fonts of Goban (SIL Open Font License 1.1), cut to the characters the pages use.

Called by `py -3 tools/build.py --fonts [--ease <path>]` once the pages are written. Needs fontTools and brotli
(`py -3 -m pip install --user fonttools brotli`). Reads, never writes, the fonts of Goban in Ease (projects/Goban/assets/fonts)
and their OFL texts. Each script takes the fonts the game gives it (GobanStyle::SetFontsLanguage) :
  Noto Sans JP, Shippori Mincho      English, French, German, Spanish, Italian, Portuguese, Japanese ; the Latin letters of Korean and Chinese
  Noto Sans, Noto Serif              Polish, Czech, Russian, Ukrainian, Vietnamese : all their letters, so that a word is in one font
  Noto Sans and Serif KR, SC, TC     Korean, Simplified and Traditional Chinese : the ideographs in the forms of each

Writes assets/site/fonts/*.woff2, their licenses, manifest.json (the characters covered) and :
  assets/site/fonts.css              for every page : Latin-1 and the usual punctuation, the few other characters of the pages
                                     of these languages (the seal), the names of the languages in the menu ;
  assets/site/fonts-<script>.css     for the pages of that script only : the rest of its characters.
A page downloads only what it shows : the names of the menu are fetched when it opens.
The name table is kept whole : copyright, license and license URL travel with each file, as the OFL asks.
"""
import json
import os
import shutil
from html.parser import HTMLParser

import langs

ROOT       = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER_OUT = os.path.join(ROOT, "assets", "site", "fonts")
CSS_OUT    = os.path.join(ROOT, "assets", "site", "fonts.css")
MANIFEST   = os.path.join(FOLDER_OUT, "manifest.json")

LATIN = (set(range(0x20, 0x7F)) | set(range(0xA0, 0x100)) | {0x152, 0x153, 0x178, 0x2C6, 0x2DC}
         | set(range(0x2010, 0x2028)) | set(range(0x2030, 0x203B)) | {0x20AC, 0x2122, 0x2190, 0x2192})
# Full width in Chinese : the dash, the quotation marks, the ellipsis and the middle dot come from its own fonts
WIDE_CHINESE = {0xB7, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2026}

# A set of fonts : (CSS family, weight, source file in Ease, file prefix, role in the pages)
WASHI = [
    ("Noto Sans JP",    400, "NotoSansJP-Regular.otf",      "noto-sans-jp-400",    "sans"),
    ("Noto Sans JP",    500, "NotoSansJP-Medium.otf",       "noto-sans-jp-500",    "sans"),
    ("Shippori Mincho", 600, "ShipporiMincho-SemiBold.ttf", "shippori-mincho-600", "serif"),
]
EXTENDED = [
    ("Noto Sans",       400, "NotoSans-Regular.ttf",        "noto-sans-400",       "sans"),
    ("Noto Sans",       500, "NotoSans-Medium.ttf",         "noto-sans-500",       "sans"),
    ("Noto Serif",      600, "NotoSerif-SemiBold.ttf",      "noto-serif-600",      "serif"),
]


def cjk(code):
    low = code.lower()
    return [
        ("Noto Sans " + code,  400, "NotoSans%s-Regular.otf" % code,   "noto-sans-%s-400" % low,  "sans"),
        ("Noto Sans " + code,  500, "NotoSans%s-Medium.otf" % code,    "noto-sans-%s-500" % low,  "sans"),
        ("Noto Serif " + code, 600, "NotoSerif%s-SemiBold.otf" % code, "noto-serif-%s-600" % low, "serif"),
    ]


SCRIPTS = {None: WASHI, "ja": WASHI, "latin-ext": EXTENDED, "vietnamese": EXTENDED, "cyrillic": EXTENDED,
           "ko": cjk("KR"), "zh-hans": cjk("SC"), "zh-hant": cjk("TC")}
# Noto Sans and Noto Serif brought to the size of the Washi fonts, as in the game : a line of 1.362 em against 1.448
SIZE_ADJUST = {"Noto Sans": "94%", "Noto Serif": "94%"}
LICENSES = ["NotoSansJP-OFL.txt", "ShipporiMincho-OFL.txt", "NotoSans-OFL.txt", "NotoSansCJK-OFL.txt", "NotoSerifCJK-OFL.txt"]
NOTICE = """Web fonts of itamago.com : subsets of the fonts below, cut to the characters the site uses.

noto-sans-jp-*.woff2
  Noto Sans JP 2.004, Regular and Medium. Copyright 2014-2021 Adobe (http://www.adobe.com/), with Reserved Font
  Name 'Source'. From https://github.com/notofonts/noto-cjk. SIL Open Font License 1.1 : NotoSansJP-OFL.txt.

noto-sans-kr-*.woff2, noto-sans-sc-*.woff2, noto-sans-tc-*.woff2
  Noto Sans KR, SC and TC 2.004, Regular and Medium. Copyright 2014-2021 Adobe (http://www.adobe.com/), with Reserved
  Font Name 'Source'. From https://github.com/notofonts/noto-cjk. SIL Open Font License 1.1 : NotoSansCJK-OFL.txt.

noto-serif-kr-*.woff2, noto-serif-sc-*.woff2, noto-serif-tc-*.woff2
  Noto Serif KR, SC and TC 2.003, SemiBold. Copyright 2017-2024 Adobe (http://www.adobe.com/), with Reserved Font
  Name 'Source'. From https://github.com/notofonts/noto-cjk. SIL Open Font License 1.1 : NotoSerifCJK-OFL.txt.

noto-sans-400-*.woff2, noto-sans-500-*.woff2, noto-serif-600-*.woff2
  Noto Sans, Regular and Medium, and Noto Serif, SemiBold. Copyright 2022 The Noto Project Authors
  (https://github.com/notofonts/latin-greek-cyrillic). SIL Open Font License 1.1 : NotoSans-OFL.txt.

shippori-mincho-*.woff2
  Shippori Mincho 3.110, SemiBold. Copyright 2021 The Shippori Mincho Project Authors
  (https://github.com/fontdasu/ShipporiMincho). SIL Open Font License 1.1 : ShipporiMincho-OFL.txt.
"""


class TextCollector(HTMLParser):
    """Visible text of a page, split into what the serif face draws (h1, h2 outside the legal prose, the seal) and the rest."""
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.sans  = set()
        self.serif = set()

    def handle_starttag(self, tag, attrs):
        labels = dict(attrs).get("data-copy")
        if labels is not None:
            # The previews render these labels after a tab is selected.
            chars = {ord(char) for value in json.loads(labels).values() for char in value}
            self.sans |= chars
            self.serif |= chars
        if tag in self.VOID:
            return
        classes = (dict(attrs).get("class") or "").split()
        self.stack.append((tag, classes))

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                del self.stack[index:]
                return

    def handle_data(self, data):
        tags    = [tag for tag, _ in self.stack]
        classes = {c for _, cs in self.stack for c in cs}
        if any(tag in ("script", "style", "title", "head") for tag in tags):
            return
        chars = {ord(c) for c in data if not c.isspace() or c == " "}
        self.sans |= chars
        in_prose = "prose" in classes or "notices-section" in classes
        if "h1" in tags or "seal" in classes or ("h2" in tags and not in_prose):
            self.serif |= chars


def collect(pages):
    """pages : [(path relative to the root, html)]. Returns the characters per script (None : the languages of Latin-1), then per
    role. Not the root page nor 404.html : they hold every language, and draw the ones the site has no font for with the system's."""
    found = {}
    for path_rel, text in pages:
        lang = langs.of_page(path_rel)
        if lang is None:
            continue
        # The menu of the languages, on every page, is drawn with the fonts of the names
        start, end = text.find('<details class="lang-menu"'), text.find("</details>", text.find('<details class="lang-menu"'))
        collector = TextCollector()
        collector.feed(text[:start] + text[end + len("</details>"):] if start >= 0 else text)
        roles = found.setdefault(langs.script(lang), {"sans": set(), "serif": set()})
        roles["sans"]  |= collector.sans
        roles["serif"] |= collector.serif
    return found


def names():
    """The characters of the names of the languages, per script : the menu shows them all on every page."""
    out = {}
    for lang in langs.CODES:
        with open(os.path.join(ROOT, "src", "i18n", lang + ".json"), encoding="utf-8") as file:
            out.setdefault(langs.script(lang), set()).update(ord(char) for char in json.load(file)["name"])
    return out


def groups(found):
    """[(script whose stylesheet names the files, or None for every page, suffix of the files, faces, {role: characters})]"""
    base    = found.get(None, {"sans": set(), "serif": set()})
    of_menu = names()
    seal    = {ord("碁")}
    ui      = {"sans": (base["sans"] | of_menu.get("ja", set())) - LATIN, "serif": (base["serif"] | seal) - LATIN}
    out = [(None, "latin", WASHI, {"sans": LATIN, "serif": LATIN}), (None, "ui", WASHI, ui)]
    # The names, regular and medium ; one file for the scripts that share their fonts
    extended = set().union(*[chars for script, chars in of_menu.items() if SCRIPTS[script] is EXTENDED], set())
    if extended:
        out.append((None, "names", EXTENDED, {"sans": extended, "serif": set()}))
    for script in ("ko", "zh-hans", "zh-hant"):
        if script in of_menu:
            out.append((None, "names", SCRIPTS[script], {"sans": of_menu[script], "serif": set()}))
    for script, roles in found.items():
        if script is None:
            continue
        if script == "ja":
            chars = {role: roles[role] - LATIN - ui[role] for role in roles}
        elif SCRIPTS[script] is EXTENDED:
            chars = {role: set(roles[role]) for role in roles}             # Its Latin letters too : a word in one font
        else:
            chars = {role: roles[role] - (LATIN - (WIDE_CHINESE if script.startswith("zh") else set())) for role in roles}
            chars["serif"] = chars["serif"] - seal                          # The seal keeps the font of the logotype
        out.append((script, script, SCRIPTS[script], chars))
    return out


def unicode_range(codepoints):
    runs, ordered = [], sorted(codepoints)
    for cp in ordered:
        if runs and cp == runs[-1][1] + 1:
            runs[-1][1] = cp
        else:
            runs.append([cp, cp])
    return ", ".join("U+%04X" % a if a == b else "U+%04X-%04X" % (a, b) for a, b in runs)


def subset_font(path_source, codepoints, path_out):
    from fontTools import subset
    options = subset.Options()
    options.flavor          = "woff2"
    options.name_IDs        = ["*"]
    options.name_languages  = ["*"]
    options.name_legacy     = True
    options.notdef_outline  = True
    options.desubroutinize  = True
    font = subset.load_font(path_source, options)
    subsetter = subset.Subsetter(options)
    subsetter.populate(unicodes=sorted(codepoints))
    subsetter.subset(font)
    subset.save_font(font, path_out, options)
    font.close()
    return os.path.getsize(path_out)


def generate(pages, ease_root):
    folder_fonts = os.path.join(ease_root, "projects", "Goban", "assets", "fonts")
    if not os.path.isdir(folder_fonts):
        raise SystemExit("Fonts of Goban not found : %s (give --ease)" % folder_fonts)
    found = collect(pages)
    if os.path.isdir(FOLDER_OUT):
        shutil.rmtree(FOLDER_OUT)
    os.makedirs(FOLDER_OUT)

    sheets = {}
    for script, suffix, faces, chars in groups(found):
        css = sheets.setdefault(script, ["/* Generated by tools/build.py --fonts : subsets of the fonts of Goban (SIL OFL 1.1), see /assets/site/fonts/NOTICE.txt */"])
        for family, weight, source, prefix, role in faces:
            if not chars[role]:
                continue
            name = "%s-%s.woff2" % (prefix, suffix)
            size = subset_font(os.path.join(folder_fonts, source), chars[role], os.path.join(FOLDER_OUT, name))
            adjust = " size-adjust: %s;" % SIZE_ADJUST[family] if family in SIZE_ADJUST else ""
            css.append('@font-face { font-family: "%s"; font-style: normal; font-weight: %d; font-display: swap;%s '
                       'src: url("/assets/site/fonts/%s") format("woff2"); unicode-range: %s; }'
                       % (family, weight, adjust, name, unicode_range(chars[role])))
            print("  assets/site/fonts/%s  %d characters, %.1f KB" % (name, len(chars[role]), size / 1024))

    for name in LICENSES:
        shutil.copyfile(os.path.join(folder_fonts, name), os.path.join(FOLDER_OUT, name))
    with open(os.path.join(FOLDER_OUT, "NOTICE.txt"), "w", encoding="utf-8", newline="\n") as file:
        file.write(NOTICE)
    with open(MANIFEST, "w", encoding="utf-8", newline="\n") as file:
        json.dump({str(script): {role: sorted(roles[role]) for role in roles} for script, roles in found.items()}, file)
        file.write("\n")
    for script, css in sheets.items():
        path = css_of(script)
        with open(path, "w", encoding="utf-8", newline="\n") as file:
            file.write("\n".join(css) + "\n")
        print("  " + os.path.relpath(path, ROOT).replace("\\", "/"))


def css_of(script):
    return CSS_OUT if script is None else os.path.join(ROOT, "assets", "site", "fonts-%s.css" % script)


def missing(pages):
    """{"script role": characters} the pages use and the fonts do not cover (empty when no fonts were built)."""
    if not os.path.isfile(MANIFEST):
        return {}
    covered = json.load(open(MANIFEST, encoding="utf-8"))
    out = {}
    for script, roles in collect(pages).items():
        for role, chars in roles.items():
            gap = chars - LATIN - set(covered.get(str(script), {}).get(role, []))
            if gap:
                out["%s %s" % (script or "latin", role)] = sorted(gap)
    return out
