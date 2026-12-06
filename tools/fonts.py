"""Web fonts of the site : subsets of the fonts of Goban (SIL Open Font License 1.1), cut to the characters the pages use.

Called by `py -3 tools/build.py --fonts [--ease <path>]` once the pages are written. Needs fontTools and brotli
(`py -3 -m pip install --user fonttools brotli`). Reads, never writes, the fonts of Goban in Ease :
  projects/Goban/assets/fonts/NotoSansJP-Regular.otf, NotoSansJP-Medium.otf, ShipporiMincho-SemiBold.ttf and their OFL texts.

Writes assets/site/fonts/*.woff2, their licenses, manifest.json (the characters covered) and assets/site/fonts.css.
Each face is cut in three files, so that a page downloads only what it shows :
  latin  Basic Latin, Latin-1 and the usual punctuation, for every page ;
  ui     the few other characters of the French and English pages (the name 日本語 of the language menu, the seal 碁) ;
  ja     every other character of the Japanese pages.
The name table is kept whole : copyright, license and license URL travel with each file, as the OFL asks.
"""
import json
import os
import re
import shutil
from html.parser import HTMLParser

ROOT       = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER_OUT = os.path.join(ROOT, "assets", "site", "fonts")
CSS_OUT    = os.path.join(ROOT, "assets", "site", "fonts.css")
MANIFEST   = os.path.join(FOLDER_OUT, "manifest.json")

LATIN = (set(range(0x20, 0x7F)) | set(range(0xA0, 0x100)) | {0x152, 0x153, 0x178, 0x2C6, 0x2DC}
         | set(range(0x2010, 0x2028)) | set(range(0x2030, 0x203B)) | {0x20AC, 0x2122, 0x2190, 0x2192})

# CSS family, weight, source file in Ease, file prefix, role in the pages
FACES = [
    ("Noto Sans JP",    400, "NotoSansJP-Regular.otf",      "noto-sans-jp-400",    "sans"),
    ("Noto Sans JP",    500, "NotoSansJP-Medium.otf",       "noto-sans-jp-500",    "sans"),
    ("Shippori Mincho", 600, "ShipporiMincho-SemiBold.ttf", "shippori-mincho-600", "serif"),
]
LICENSES = ["NotoSansJP-OFL.txt", "ShipporiMincho-OFL.txt"]
NOTICE = """Web fonts of itamago.com : subsets of the fonts below, cut to the characters the site uses.

noto-sans-jp-*.woff2
  Noto Sans JP 2.004, Regular and Medium. Copyright 2014-2021 Adobe (http://www.adobe.com/), with Reserved Font
  Name 'Source'. From https://github.com/notofonts/noto-cjk. SIL Open Font License 1.1 : NotoSansJP-OFL.txt.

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


def is_japanese_page(path_rel):
    path_rel = path_rel.replace("\\", "/")
    return path_rel.startswith("ja/") or "/ja/" in path_rel or path_rel in ("index.html", "404.html")


def collect(pages):
    """pages : [(path relative to the root, html)]. Returns the characters per role and per group."""
    found = {"sans": {"ui": set(), "ja": set()}, "serif": {"ui": set(), "ja": set()}}
    for path_rel, text in pages:
        collector = TextCollector()
        collector.feed(text)
        group = "ja" if is_japanese_page(path_rel) else "ui"
        found["sans"][group]  |= collector.sans - LATIN
        found["serif"][group] |= collector.serif - LATIN
    for role in found:
        found[role]["ja"] -= found[role]["ui"]
    return found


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

    css = ["/* Generated by tools/build.py --fonts : subsets of Noto Sans JP and Shippori Mincho (SIL OFL 1.1), see /assets/site/fonts/NOTICE.txt */"]
    manifest = {}
    for family, weight, source, prefix, role in FACES:
        groups = [("latin", LATIN), ("ui", found[role]["ui"]), ("ja", found[role]["ja"])]
        covered = set()
        for group, codepoints in groups:
            if not codepoints:
                continue
            name = "%s-%s.woff2" % (prefix, group)
            size = subset_font(os.path.join(folder_fonts, source), codepoints, os.path.join(FOLDER_OUT, name))
            covered |= codepoints
            css.append('@font-face { font-family: "%s"; font-style: normal; font-weight: %d; font-display: swap; '
                       'src: url("/assets/site/fonts/%s") format("woff2"); unicode-range: %s; }'
                       % (family, weight, name, unicode_range(codepoints)))
            print("  assets/site/fonts/%s  %d characters, %.1f KB" % (name, len(codepoints), size / 1024))
        manifest[prefix] = sorted(covered)

    for name in LICENSES:
        shutil.copyfile(os.path.join(folder_fonts, name), os.path.join(FOLDER_OUT, name))
    with open(os.path.join(FOLDER_OUT, "NOTICE.txt"), "w", encoding="utf-8", newline="\n") as file:
        file.write(NOTICE)
    with open(MANIFEST, "w", encoding="utf-8", newline="\n") as file:
        json.dump({"roles": {role: sorted(found[role]["ui"] | found[role]["ja"]) for role in found}}, file)
        file.write("\n")
    with open(CSS_OUT, "w", encoding="utf-8", newline="\n") as file:
        file.write("\n".join(css) + "\n")
    print("  assets/site/fonts.css")


def missing(pages):
    """Characters the pages use and the fonts do not cover, per role (empty when no fonts were built)."""
    if not os.path.isfile(MANIFEST):
        return {}
    covered = json.load(open(MANIFEST, encoding="utf-8"))["roles"]
    found = collect(pages)
    return {role: sorted((found[role]["ui"] | found[role]["ja"]) - set(covered.get(role, []))) for role in found
            if (found[role]["ui"] | found[role]["ja"]) - set(covered.get(role, []))}
