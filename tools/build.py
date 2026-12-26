"""Builds the static site of itamago and Goban into the root of this repository ; tools/publish.py gathers from it what
GitHub Pages publishes.

    py -3 tools/sync_goban.py     # first, when the texts of Goban changed in Ease
    py -3 tools/build.py          # add --fonts to cut the web fonts again (fontTools ; see tools/fonts.py), --ease <path> if Ease is elsewhere

Reads src/site.json (settings), src/i18n/<lang>.json (all the words of the site) and content/goban/* (the texts of
Goban). Writes index.html (language choice), 404.html, sitemap.xml, robots.txt, <lang>/index.html (Goban),
<lang>/legal/index.html, goban/<doc>/index.html (English, the original) and goban/<doc>/<lang>/index.html (the
translations that content/goban has). Fails when a translation does not match the English texts (tools/check_i18n.py), or when any published file names the employer or its acronym : Goban's distribution forbids it.
Only the standard library is used.
"""
import codecs
import hashlib
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_i18n  # noqa: E402
import fonts  # noqa: E402
import langs  # noqa: E402
import md  # noqa: E402
from langs import slug, tag  # noqa: E402

ROOT     = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT  = os.path.join(ROOT, "content", "goban")
SITE     = json.load(open(os.path.join(ROOT, "src", "site.json"), encoding="utf-8"))
LANGS    = langs.CODES
T        = {lang: json.load(open(os.path.join(ROOT, "src", "i18n", lang + ".json"), encoding="utf-8")) for lang in LANGS}
DRAFTS   = json.load(open(os.path.join(CONTENT, "drafts.json"), encoding="utf-8")) if os.path.isfile(os.path.join(CONTENT, "drafts.json")) else {}
# The count of the visits (GoatCounter, https://www.goatcounter.com) : the code of the account in src/site.json. Without it, nothing
# is counted, no address is allowed, and the legal page says so
COUNT_URL = "https://%s.goatcounter.com/count" % SITE["goatcounter"] if SITE["goatcounter"] else None
ADDRESS   = re.compile(r"[A-Za-z0-9._%+-]+@itamago\.com", re.IGNORECASE)          # Only the contact of the site is published
FORBIDDEN = re.compile(codecs.decode("avagraqb", "rot13") + r"|\b" + codecs.decode("areq", "rot13") + r"\b", re.IGNORECASE)  # the employer and its acronym, encoded : this file is published too

# The texts of Goban : key in i18n, URL slug, file stem in content/goban, renderer
DOCS = [
    {"key": "eula",         "slug": "eula",          "stem": "eula",          "ext": "md"},
    {"key": "privacy",      "slug": "privacy",       "stem": "privacy",       "ext": "md"},
    {"key": "notices",      "slug": "notices",       "stem": "notices",       "ext": "txt"},
    {"key": "releaseNotes", "slug": "release-notes", "stem": "release-notes", "ext": "md"},
]
DOC_BY_KEY = {doc["key"]: doc for doc in DOCS}

EGG = ('<svg class="egg" viewBox="0 0 40 48" aria-hidden="true" focusable="false">'
       '<path d="M34.5 27.5c0 10-6.4 16-14.5 16S5.5 37.5 5.5 27.5 13 4.5 20 4.5s14.5 13 14.5 23Z" fill="none" stroke="currentColor" stroke-width="2.6"/>'
       '<circle cx="20" cy="29" r="7" fill="currentColor"/></svg>')

ICONS = {
    "tag":    '<path d="M3 12V4h8l9 9-8 8-9-9z"/><circle cx="7.5" cy="7.5" r="1.5"/>',
    "ban":    '<circle cx="12" cy="12" r="8.5"/><path d="M6 6l12 12"/>',
    "shield": '<path d="M12 3l7 3v6c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V6z"/>',
    "chip":   '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
    "check":  '<path d="M12 3l7 3v6c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V6z"/><path d="M9 12l2 2 4-4"/>',
    "globe":  '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.6 2.4 3.9 5.2 3.9 8.5s-1.3 6.1-3.9 8.5c-2.6-2.4-3.9-5.2-3.9-8.5s1.3-6.1 3.9-8.5z"/>',
}
# Monochrome shop marks, shared by the pending labels and the live download links.
STORE_MARKS = {
    "Steam": ('<path d="M.2 9.8A12 12 0 1 1 .04 13l4.85 2a3.36 3.36 0 0 0 6.7.63l4.64-3.32'
              'A4.55 4.55 0 1 0 11.7 7.8l-3.28 4.68a3.4 3.4 0 0 0-2.13.63z"/>'
              '<path d="M13.2 7.78a3.04 3.04 0 1 0 6.08 0a3.04 3.04 0 1 0-6.08 0z'
              'M13.95 7.78a2.29 2.29 0 1 0 4.58 0a2.29 2.29 0 1 0-4.58 0z"/>'
              '<path d="M5.93 16.85l1.57.65a1.86 1.86 0 1 0 1.42-3.44l-1.57-.65a2.52 2.52 0 1 1-1.42 3.44z"/>'),
    "Microsoft Store": ('<path d="M8 5.5V4a4 4 0 0 1 8 0v1.5h5a1.5 1.5 0 0 1 1.5 1.5v14.5A1.5 1.5 0 0 1 21 23H3'
                        'a1.5 1.5 0 0 1-1.5-1.5V7A1.5 1.5 0 0 1 3 5.5zM9.5 5.5h5V4a2.5 2.5 0 0 0-5 0z'
                        'M7 9.25h4.5v4.5H7zM12.5 9.25H17v4.5h-4.5zM7 14.75h4.5v4.5H7zM12.5 14.75H17v4.5h-4.5z"/>'),
}

CHEVRON = '<svg class="lang-chevron" viewBox="0 0 12 12" aria-hidden="true" focusable="false"><path d="M3 4.5l3 3 3-3"/></svg>'
CHECK   = '<svg class="lang-check" viewBox="0 0 14 14" aria-hidden="true" focusable="false"><path d="M2.5 7.5l3 3 6-7"/></svg>'

CONTROLS = {    # Filled icons of the controls of the photos and of the films
    "prev":  '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>',
    "next":  '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>',
    "pause": '<svg class="icon-pause" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M7 5h3.5v14H7zM13.5 5H17v14h-3.5z" fill="currentColor"/></svg>',
    "play":  '<svg class="icon-play" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M8 5v14l11-7z" fill="currentColor"/></svg>',
}

# Screenshots of the interface in assets/goban : name -> widths available. Each exists in the languages of the published
# game, <name>-<lang>-<width>.jpg, captured with Goban in that language ; a page in another language shows the English one.
# Its size is read in the file (a dialog is wider in French)
IMAGES = {
    "lesson":          [1000, 1920],
    "rules":           [600, 1176],
    "teaching":        [1200, 2300],
    "new-game":        [800],
    "games":           [700, 1380],
    "review-timeline": [1030],
    "summary":         [1000, 1700],
    "graphics":        [1000],
}
# The captures of a gallery : all cut at 16:10 (the rules window, taller, shown from its top), in the column beside the
# text at most this wide (CSS pixels), across the page below 961 pixels (site.css)
GALLERY_SHOWN = 712
LOCALIZED = set(IMAGES)
# The places of the game (tools/captures) : the opening, a day in each one, their photos, their films
PLACES = ("tea", "class", "bar")
SCENE_WIDTHS = [1200, 2000, 2880]                      # The three scenes of the opening, 16:9
DAY_HOURS = [1, 6, 8, 11, 14, 17, 18.5, 20.5]          # The moments of a day captured, the page fades from one to the next
DAY_SEASONS = {"tea": ("spring", "summer", "autumn", "winter"), "class": ("spring", "summer", "autumn", "winter"), "bar": ("none",)}
DAY_FIRST = {"tea": "autumn", "class": "spring", "bar": "none"}
DAY_WIDTHS = [900, 1600]
PHOTO_WIDTHS = [900, 1800]
PHOTOS = {"tea": ("tea-goban", "autumn-maple", "winter-garden", "summer-garden", "night-house", "drizzle-basin"),
          "class": ("class-goban", "class-yard", "class-club", "class-snow"),
          "bar": ("bar-goban", "bar-room", "bar-fish", "bar-patrol", "bar-city")}

written     = []
pages_html  = []      # (path, html) of every page written, for the web fonts
WITH_FONTS  = "--fonts" in sys.argv
EASE_ROOT   = sys.argv[sys.argv.index("--ease") + 1] if "--ease" in sys.argv else os.environ.get("EASE_ROOT", os.path.join(os.path.dirname(ROOT), "ease"))


# ----------------------------------------------------------------------------------------------------------------------
# Helpers

def e(text):
    return html.escape(str(text), quote=True)


def icon(name):
    return '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false">%s</svg>' % ICONS[name]


def asset(url):
    """URL of a file of the site, versioned by its content : a browser fetches it again as soon as it changes."""
    with open(os.path.join(ROOT, *url.strip("/").split("/")), "rb") as file:
        return "%s?v=%s" % (url, hashlib.sha256(file.read()).hexdigest()[:10])


def refusal(text):
    """Why a published text is refused : it names the employer, or gives another address at itamago.com than the contact."""
    if FORBIDDEN.search(text):
        return "names the employer"
    if {found.lower() for found in ADDRESS.findall(text)} - {SITE["contact"].lower()}:
        return "gives another address at itamago.com than %s" % SITE["contact"]
    return None


def write(path_rel, text):
    if refusal(text):
        sys.exit("Refused : %s %s" % (path_rel, refusal(text)))
    path = os.path.join(ROOT, *path_rel.split("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as file:
        file.write(text)
    written.append(path_rel)
    if path_rel.endswith(".html"):
        pages_html.append((path_rel, text))


def doc_file(doc, lang):
    path = os.path.join(CONTENT, "%s.%s.%s" % (doc["stem"], lang, doc["ext"]))
    return path if os.path.isfile(path) else None


def doc_langs(doc):
    return [lang for lang in ["en"] + [l for l in LANGS if l != "en"] if doc_file(doc, lang)]


def doc_url(doc, lang="en"):
    return "/goban/%s/" % doc["slug"] if lang == "en" else "/goban/%s/%s/" % (doc["slug"], slug(lang))


def doc_url_for(doc, lang):
    """The document in the reader's language when it exists, else the English reference."""
    return doc_url(doc, lang) if lang in doc_langs(doc) else doc_url(doc, "en")


def in_english_suffix(doc, lang):
    if lang == "en" or lang in doc_langs(doc):
        return ""
    word = T[lang]["legal"]["inEnglish"]
    return "（%s）" % word if lang in langs.WIDE else " (%s)" % word


def flag(lang, lazy=False):
    """The flag of a language, the one of the game (tools/sync_goban.py) : drawn at 18 or 20 px."""
    return ('<img class="flag" src="%s" width="20" height="20" alt=""%s>'
            % (asset("/assets/site/flags/%s.png" % slug(lang)), ' loading="lazy" decoding="async"' if lazy else ""))


def is_draft(doc, lang):
    return bool(DRAFTS.get("%s.%s" % (doc["stem"], lang)))


def jpeg_size(path):
    """Width and height of a JPEG, read in its frame header (a SOF marker ; not DHT, JPG nor DAC)."""
    with open(path, "rb") as file:
        data = file.read()
    index = 2
    while index + 9 < len(data):
        if data[index] != 0xFF:
            index += 1
            continue
        marker = data[index + 1]
        if marker == 0xFF or marker == 0x01 or 0xD0 <= marker <= 0xD8:
            index += 2 if marker != 0xFF else 1
            continue
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            return int.from_bytes(data[index + 7:index + 9], "big"), int.from_bytes(data[index + 5:index + 7], "big")
        index += 2 + int.from_bytes(data[index + 2:index + 4], "big")
    sys.exit("No size found in %s" % path)


def stem(name, lang):
    """The file name of an image without its width : the interface in the language of the page when the published game has it, else in English."""
    if name not in LOCALIZED:
        return name
    return "%s-%s" % (name, lang if lang in SITE["goban"]["gameLanguages"] else "en")


def img(name, alt, sizes, css, lang, lazy=True, priority=False, shown=None):
    """shown : the width the image is drawn at, its height in proportion (the gallery) ; by default its file's."""
    widths = IMAGES[name]
    base = stem(name, lang)
    width, height = jpeg_size(os.path.join(ROOT, "assets", "goban", "%s-%d.jpg" % (base, widths[-1])))
    if shown:
        width, height = shown, round(height * shown / width)
    srcset = ", ".join("/assets/goban/%s-%d.jpg %dw" % (base, w, w) for w in widths)
    attrs = ' loading="lazy" decoding="async"' if lazy else (' fetchpriority="high"' if priority else "")
    image = ('<img class="%s" src="/assets/goban/%s-%d.jpg" srcset="%s" sizes="%s" width="%d" height="%d" alt="%s"%s>'
            % (css, base, widths[-1], srcset, sizes, width, height, e(alt), attrs))
    full = "/assets/goban/%s-%d.jpg" % (base, widths[-1])
    return ('<a class="enlarge" href="%s" aria-label="%s · %s">%s'
            '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10" cy="10" r="7"/>'
            '<path d="M15 15l6 6M6 10h8M10 6v8"/></svg></a>'
            % (full, e(T[lang]["home"]["zoom"]["open"]), e(alt), image))


def lightbox(t):
    return ('<dialog class="lightbox" aria-labelledby="zoom-title">'
            '<div class="zoom-tools"><span id="zoom-title"></span>'
            '<button type="button" class="zoom-scale" data-fit="%s" data-actual="%s">%s</button>'
            '<button type="button" class="zoom-close" autofocus>%s</button></div>'
            '<div class="zoom-view" tabindex="0"><img alt=""></div></dialog>'
            % (e(t["fit"]), e(t["actual"]), e(t["actual"]), e(t["close"])))


def rich(entry, lang, contact=None):
    """A text with an optional link ({"text", "link": {"doc" | "href", "text"}, "after"}) and a {contact} mail link."""
    def fill(text):
        text = e(text)
        if contact:
            text = text.replace("{contact}", '<a href="mailto:%s">%s</a>' % (e(contact), e(contact)))
        return text
    out = fill(entry.get("a", entry.get("text", "")))
    link = entry.get("link")
    if link:
        if "doc" in link:
            doc = DOC_BY_KEY[link["doc"]]
            out += '<a href="%s">%s</a>%s' % (doc_url_for(doc, lang), e(link["text"]), e(in_english_suffix(doc, lang)))
        else:
            out += '<a href="%s">%s</a>' % (e(link["href"]), e(link["text"]))
    return out + fill(entry.get("after", ""))


# ----------------------------------------------------------------------------------------------------------------------
# Layout

def head(lang, title, description, path, alternates, noindex=False, chooser=False, is_home=False):
    """is_home : the page of Goban, its places (places.js) and its previews ; every page has the motion (motion.css, motion.js)."""
    base = SITE["baseUrl"]
    count = COUNT_URL if path != "/404.html" else None
    out = ['<!doctype html>',
           '<html lang="%s"%s>' % (tag(lang), ' data-lang-chooser' if chooser else ""),
           '<head>',
           '<meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width, initial-scale=1">',
           '<meta http-equiv="Content-Security-Policy" content="default-src \'self\'; img-src \'self\'; style-src \'self\'; '
           'script-src \'self\'; font-src \'self\'; connect-src %s; object-src \'none\'; base-uri \'none\'; form-action \'none\'">' % (count or "'none'"),
           '<meta name="referrer" content="strict-origin-when-cross-origin">',
           '<title>%s</title>' % e(title),
           '<meta name="description" content="%s">' % e(description),
           '<link rel="canonical" href="%s%s">' % (base, path)]
    if noindex:
        out.append('<meta name="robots" content="noindex">')
    for alt_lang, alt_path in alternates.items():
        out.append('<link rel="alternate" hreflang="%s" href="%s%s">' % (alt_lang, base, alt_path))
    out += ['<meta property="og:type" content="website">',
            '<meta property="og:site_name" content="itamago">',
            '<meta property="og:title" content="%s">' % e(title),
            '<meta property="og:description" content="%s">' % e(description),
            '<meta property="og:url" content="%s%s">' % (base, path),
            '<meta property="og:image" content="%s/assets/goban/og-1200x630.jpg">' % base,
            '<meta property="og:image:width" content="1200">',
            '<meta property="og:image:height" content="630">',
            '<meta property="og:locale" content="%s">' % langs.locale(lang),
            '<meta name="twitter:card" content="summary_large_image">',
            '<meta name="theme-color" content="#F7F4EE">',
            '<link rel="icon" href="/assets/site/favicon.svg" type="image/svg+xml">']
    if WITH_FONTS or os.path.isfile(fonts.CSS_OUT):
        out.append('<link rel="stylesheet" href="%s">' % asset("/assets/site/fonts.css"))
        if langs.script(lang) and os.path.isfile(fonts.css_of(langs.script(lang))):
            out.append('<link rel="stylesheet" href="%s">' % asset("/assets/site/fonts-%s.css" % langs.script(lang)))
    out += ['<link rel="stylesheet" href="%s">' % asset("/assets/site/site.css"),
            '<link rel="stylesheet" href="%s">' % asset("/assets/site/motion.css"),
            '<script src="%s"%s defer></script>' % (asset("/assets/site/site.js"), ' data-count="%s"' % count if count else ""),
            '<script src="%s" defer></script>' % asset("/assets/site/motion.js")]
    if is_home:
        out += ['<link rel="stylesheet" href="%s">' % asset("/assets/site/inline-previews.css"),
                '<link rel="stylesheet" href="%s">' % asset("/assets/site/places.css"),
                '<script src="%s" defer></script>' % asset("/assets/site/inline-previews.js"),
                '<script src="%s" defer></script>' % asset("/assets/site/places.js")]
    out.append('</head>')
    return "\n".join(out)


def lang_menu(lang, targets):
    """The choice of the language, as in the game : the flag and the name of the current one, the list under it, each language
    by its flag and its own name. A <details> of plain links : it opens without JavaScript ; site.js adds the arrows, Escape
    and the click outside. targets : lang -> URL of the same page in that language."""
    label = T[lang]["langLabel"]
    links = "".join('<a href="%s" hreflang="%s" lang="%s" data-lang="%s"%s>%s<span class="lang-name">%s</span>%s</a>'
                    % (targets[other], other, tag(other), other, ' aria-current="true"' if other == lang else "",
                       flag(other, lazy=True), e(T[other]["name"]), CHECK if other == lang else "") for other in LANGS)
    return ('<details class="lang-menu" data-lang-menu><summary title="%s"><span class="visually-hidden">%s : </span>%s'
            '<span class="lang-name">%s</span>%s</summary><nav class="lang-list" aria-label="%s">%s</nav></details>'
            % (e(label), e(label), flag(lang), e(T[lang]["name"]), CHEVRON, e(label), links))


def header(lang, targets, on_home):
    t = T[lang]["home"]
    prefix = "" if on_home else "/%s/" % slug(lang)
    nav = "".join('<a href="%s#%s">%s</a>' % (prefix, anchor, e(t["nav"][key]))
                  for key, anchor in [("learn", "learn"), ("play", "play"), ("analysis", "analysis"), ("places", "places"), ("faq", "faq")])
    nav += '<a class="nav-download" href="%s#download">%s</a>' % (prefix, e(t["nav"]["download"]))
    return ('<header class="site-header"><div class="wrap header-row">'
            '<a class="brand" href="/%s/" aria-label="%s">%s<span class="wordmark">itamago<span class="dot">.</span></span></a>'
            '<nav class="main-nav" aria-label="%s">%s</nav>%s</div></header>'
            % (slug(lang), e(t["brandLabel"]), EGG, e(t["navLabel"]), nav, lang_menu(lang, targets)))


def footer(lang, on_home):
    t = T[lang]["footer"]
    prefix = "" if on_home else "/%s/" % slug(lang)
    goban = [("%s#play" % prefix, t["links"]["play"]), ("%s#download" % prefix, t["links"]["download"]),
             ("%s#faq" % prefix, t["links"]["faq"]), (doc_url_for(DOC_BY_KEY["releaseNotes"], lang), t["links"]["releaseNotes"])]
    legal = [(doc_url_for(DOC_BY_KEY["eula"], lang), t["links"]["eula"]), (doc_url_for(DOC_BY_KEY["privacy"], lang), t["links"]["privacy"]),
             (doc_url_for(DOC_BY_KEY["notices"], lang), t["links"]["notices"]), ("/%s/legal/" % slug(lang), t["links"]["legalInfo"])]
    column = lambda title, links: ('<nav class="footer-col" aria-label="%s"><p class="footer-title">%s</p>%s</nav>'
                                   % (e(title), e(title), "".join('<a href="%s">%s</a>' % (href, e(text)) for href, text in links)))
    return ('<footer class="site-footer"><div class="wrap footer-top">'
            '<div class="footer-brand"><a class="brand brand-small" href="/%s/">%s<span class="wordmark">itamago<span class="dot">.</span></span></a><p>%s</p></div>'
            '%s%s'
            '<div class="footer-col"><p class="footer-title">%s</p><a href="mailto:%s">%s</a></div>'
            '</div><div class="wrap footer-bottom"><span>© %d itamago · %s</span><span class="trademarks">%s</span></div>'
            # The commit online, written by tools/publish.py : empty in the pages of the repository
            '<span class="site-commit" aria-hidden="true" translate="no"></span></footer>'
            % (slug(lang), EGG, e(t["tagline"]), column(t["goban"], goban), column(t["legal"], legal),
               e(t["contact"]), e(SITE["contact"]), e(SITE["contact"]), SITE["year"], e(SITE["publisher"]), e(t["trademarks"])))


def page(lang, title, description, path, alternates, targets, main, on_home=False, noindex=False):
    t = T[lang]
    return "\n".join([head(lang, title, description, path, alternates, noindex, is_home=on_home),
                      '<body>',
                      '<a class="skip-link" href="#content">%s</a>' % e(t["skip"]),
                      header(lang, targets, on_home),
                      '<main id="content">%s</main>' % main,
                      footer(lang, on_home),
                      '</body>', '</html>', ""])


# ----------------------------------------------------------------------------------------------------------------------
# Pages

def analysis(lang):
    """The Analysis section : two previews of the game (inline-previews.js)
    in one frame : a game reviewed move by move, KataGo's advice on its last move compared with the board alone, in the place
    chosen. Without JavaScript : the advice and its caption ; the tabs and the controls stay hidden."""
    a = T[lang]["home"]["analysis"]
    p = a["preview"]
    fair = ('<div class="note-box">%s<p>%s</p></div>' % (icon("check"), e(a["fairPlay"]))) if SITE["goban"]["showFairPlay"] else ""
    tabs = "".join('<button type="button" role="tab" id="preview-tab-%s" data-view="%s" aria-controls="preview-panel" aria-selected="%s" tabindex="%d">%s</button>'
                   % (key, key, "true" if i == 0 else "false", 0 if i == 0 else -1, e(p[label]))
                   for i, (key, label) in enumerate([("review", "reviewTab"), ("advice", "adviceTab")]))
    # The scenes : 2000 x 1130, cropped from Goban by tools/captures ; on a phone the frame is narrower than they are
    sizes = "(max-width: 600px) calc((100vw - 32px) * 1.87), (min-width: 1200px) 724px, (min-width: 961px) 60vw, 92vw"
    def sources(name):
        return webp("scenes", name, (1200, 2000))
    def scene(name, alt, extra=""):
        return ('<img src="/assets/goban/scenes/%s-2000.webp" srcset="%s" sizes="%s" width="2000" height="1130" alt="%s" loading="lazy" decoding="async"%s>'
                % (name, sources(name), sizes, e(alt), extra))
    # Every scene the script may show, named in the page : publish.py takes the files a page names
    scenes = " ".join('data-scene-%s-%s-srcset="%s"' % (place, name, sources("%s-%s" % (place, name)))
                      for place in PLACES for name in ["m13", "m14", "m15", "m16", "board", "advice", "influence"])
    seam = ('<div class="preview-seam" hidden><span class="preview-handle" aria-hidden="true"><svg viewBox="0 0 32 18" aria-hidden="true" focusable="false">'
            '<path d="M9 4 4 9l5 5M23 4l5 5-5 5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
            '<path d="M14 5v8m4-8v8" stroke="currentColor" stroke-width="1.2" stroke-linecap="round"/></svg></span>'
            '<input type="range" min="0" max="100" value="50" step="1" aria-label="%s"></div>' % e(p["compare"]))
    stage = ('<div class="preview-stage" id="preview-panel" role="tabpanel" aria-labelledby="preview-tab-review">'
             '<div class="preview-picture">%s%s%s<button type="button" class="preview-stone" hidden></button></div>'
             '<div class="preview-labels" aria-hidden="true" hidden><span></span><span></span></div></div>'
             % (scene("tea-advice", p["moves"]), scene("tea-board", "", ' class="preview-layer" hidden'), seam))
    caption = ('<span class="preview-caption" aria-live="polite"><span class="preview-title">%s</span><span class="preview-detail">%s</span></span>'
               % (e(p["moves"]), e(p["movesDetail"])))
    controls = ('<span class="preview-controls" hidden>'
                '<button type="button" class="round-button" data-preview-previous aria-label="%s">%s</button>'
                '<button type="button" class="preview-button" data-preview-next><span></span>%s</button>'
                '<button type="button" class="preview-button" data-preview-variant></button></span>'
                % (e(p["previous"]), CONTROLS["prev"], CONTROLS["next"]))
    copy = {key: value for key, value in p.items() if isinstance(value, str)}
    copy.update(zip(["reviewHint", "adviceHint"], a["hints"]))
    return ('<section class="band" id="analysis" aria-labelledby="analysis-title"><div class="wrap analysis-layout" id="demo">'
            '<div class="analysis-heading"><h2 id="analysis-title">%s</h2><p class="demo-hint" hidden></p></div>'
            '<figure class="preview" aria-label="%s" data-preview data-copy="%s" %s>'
            '<div class="preview-top"><div class="preview-tabs" role="tablist" aria-label="%s" hidden>%s</div>%s</div>%s'
            '<figcaption class="preview-bar">%s%s</figcaption></figure>'
            '<div class="analysis-copy">%s%s</div></div></section>'
            % (e(a["title"]), e(p["label"]), e(json.dumps(copy, ensure_ascii=False)), scenes, e(p["label"]), tabs,
               place_picker(lang, " is-line"), stage, caption, controls, "".join("<p>%s</p>" % e(text) for text in a["text"]), fair))


def place_picker(lang, extra="", eager=False):
    """The choice of the place, as in the game : its picture, its name, the seal on the one chosen (places.js). Hidden without
    JavaScript, which draws the three places one under the other."""
    p = T[lang]["home"]["places"]
    buttons = "".join('<button type="button" data-place="%s" aria-pressed="%s"><img src="%s" width="320" height="180" alt=""%s>'
                      '<span>%s</span><span class="place-seal" aria-hidden="true">碁</span></button>'
                      % (place, "true" if i == 0 else "false", asset("/assets/goban/places/%s-thumb.webp" % place), "" if eager else ' loading="lazy"',
                         e(p["names"][place])) for i, place in enumerate(PLACES))
    return '<div class="place-picker%s" role="group" aria-label="%s" hidden>%s</div>' % (extra, e(p["choose"]), buttons)


def webp(folder, name, widths):
    """The srcset of an image of a place ; a missing file stops the build."""
    entries = []
    for width in widths:
        url = "/assets/goban/%s/%s-%d.webp" % (folder, name, width)
        if not os.path.isfile(os.path.join(ROOT, *url.strip("/").split("/"))):
            sys.exit("Missing image : %s (tools/captures)" % url[1:])
        entries.append("%s %dw" % (asset(url), width))
    return ", ".join(entries)


def scene_hero(lang, plate):
    """The opening : the same board, game and camera in the three places, one after the other ; the plate of the page over it."""
    p = T[lang]["home"]["places"]
    scenes = []
    for i, place in enumerate(PLACES):
        files = webp("places", place, SCENE_WIDTHS)
        src = files.split(", ")[-1].split(" ")[0]
        image = ('<img src="%s" srcset="%s" sizes="100vw" width="2880" height="1620" alt="%s" fetchpriority="high">' % (src, files, e(p["scene"]["alts"][place])) if i == 0 else
                 '<img data-srcset="%s" sizes="100vw" width="2880" height="1620" alt="%s">' % (files, e(p["scene"]["alts"][place])))
        film = ('<video muted loop playsinline preload="none" aria-hidden="true" tabindex="-1" data-src="%s" data-src-small="%s"></video>'
                % (asset("/assets/goban/places/%s-1920.mp4" % place), asset("/assets/goban/places/%s-960.mp4" % place)))
        scenes.append('<div class="scene%s" data-place="%s">%s%s</div>' % (" is-shown" if i == 0 else "", place, image, film))
    toggle = ('<button type="button" class="video-toggle scene-toggle" data-scene-toggle aria-label="%s" data-label-pause="%s" data-label-play="%s" hidden>%s%s</button>'
              % (e(p["scene"]["pause"]), e(p["scene"]["pause"]), e(p["scene"]["play"]), CONTROLS["pause"], CONTROLS["play"]))
    return ('<section class="scene-hero" data-hero data-seconds="9" aria-labelledby="title"><div class="scene-stage">%s%s</div>'
            '<div class="wrap scene-content"><div class="scene-column"><div class="hero-plate">%s</div>'
            '<div class="scene-places">%s</div></div></div></section>'
            % ("".join(scenes), toggle, plate, place_picker(lang, eager=True)))


def places(lang):
    """The places : the day of each one, its camera still (a cursor of 24 hours, its seasons), what it is, its photos."""
    t = T[lang]["home"]
    p, d = t["places"], t["places"]["day"]
    sets = []
    for place in PLACES:
        for season in DAY_SEASONS[place]:
            first = place == "tea" and season == DAY_FIRST["tea"]
            images = "".join('<img %s="%s" sizes="(min-width: 1200px) 1120px, calc(100vw - 32px)" alt="%s"%s>'
                             % ("srcset" if first and i == 3 else "data-srcset", webp("days", "%s-%s-%d" % (place, season, i), DAY_WIDTHS), "",
                                ' src="/assets/goban/days/%s-%s-%d-%d.webp" loading="lazy"' % (place, season, i, DAY_WIDTHS[-1]) if first and i == 3 else "")
                             for i in range(len(DAY_HOURS)))
            sets.append('<div class="day-set%s" data-place="%s" data-season="%s"%s>%s</div>'
                        % (" is-shown" if first else "", place, season, " data-first" if season == DAY_FIRST[place] else "", images))
    seasons = "".join('<button type="button" data-season="%s" aria-pressed="false">%s</button>' % (key, e(t["reel"]["seasons"][key]))
                      for key in ("spring", "summer", "autumn", "winter"))
    bar = ('<div class="day-bar" data-day-control hidden>'
           '<button type="button" class="video-toggle" data-day-toggle aria-label="%s" data-label-pause="%s" data-label-play="%s">%s%s</button>'
           '<div class="day-range"><span class="day-track" aria-hidden="true"></span><input type="range" min="0" max="24" step="0.05" value="%s" aria-label="%s">'
           '<span class="day-ticks" aria-hidden="true">%s</span></div>'
           '<div class="preview-tabs seasons day-seasons" role="group" aria-label="%s">%s</div></div>'
           % (e(d["pause"]), e(d["pause"]), e(d["play"]), CONTROLS["pause"], CONTROLS["play"], DAY_HOURS[3], e(d["hour"]),
              "".join("<span>%d</span>" % hour for hour in (0, 6, 12, 18, 24)), e(d["seasons"]), seasons))
    stage = ('<figure class="day" aria-label="%s"><div class="day-stage">%s<div class="day-plate" data-day-control aria-hidden="true" hidden><span data-day-clock></span><span data-day-season></span></div></div>%s</figure>'
             % (e(d["label"]), "".join(sets), bar))
    texts = "".join('<div class="place-text" data-place-text="%s"><p>%s</p>%s</div>' % (place, e(p["items"][place]["text"]), features(p["items"][place])) for place in PLACES)
    strips = "".join(photo_strip(lang, place) for place in PLACES)
    return ('<section class="section" id="places" aria-labelledby="places-title"><div class="wrap" data-day data-hours="%s">'
            '<div class="places-head"><div><h2 id="places-title">%s</h2><p>%s</p></div>%s</div>%s%s%s</div></section>'
            % (e(json.dumps(DAY_HOURS)), e(p["title"]), e(p["text"]), place_picker(lang), stage, texts, strips))


def photo_strip(lang, place):
    """The photos of a place, a row to scroll : those of the Store carry its texts, those of the tea room their own."""
    t = T[lang]["home"]
    figures = []
    for name in PHOTOS[place]:
        shot = t["shots"][name]
        figures.append('<figure><img class="shot" srcset="%s" src="/assets/goban/photos/%s-%d.webp" sizes="(min-width: 900px) 740px, 84vw" width="1800" height="1012" alt="%s" loading="lazy" decoding="async">'
                       '<figcaption>%s</figcaption></figure>' % (webp("photos", name, PHOTO_WIDTHS), name, PHOTO_WIDTHS[-1], e(shot["alt"]), e(shot["caption"])))
    r = t["reel"]
    return ('<div class="strip" data-place-strip="%s" data-strip role="group" aria-label="%s"><div class="strip-row" tabindex="0">%s</div>'
            '<div class="strip-buttons" hidden><button type="button" class="round-button" data-step="-1" aria-label="%s">%s</button>'
            '<button type="button" class="round-button" data-step="1" aria-label="%s">%s</button></div></div>'
            % (place, e(t["places"]["names"][place]), "".join(figures), e(r["prev"]), CONTROLS["prev"], e(r["next"]), CONTROLS["next"]))


def films(lang):
    """A film of each place : the visit of the tea room and of the school, the camera of the photo mode in the bar, which has no visit."""
    v = T[lang]["home"]["visit"]
    names = T[lang]["home"]["places"]["names"]
    texts = "".join('<div class="film-text" data-film-text="%s">%s</div>' % (place, "".join("<p>%s</p>" % e(text) for text in v["items"][place]["text"])) for place in PLACES)
    frames = "".join('<div data-film="%s"><div class="video-frame"><video class="visit-video" controls muted loop playsinline preload="none" poster="%s" width="1440" height="810" aria-label="%s" data-src="%s" data-src-small="%s">'
                     '<source src="%s" type="video/mp4"></video></div></div>'
                     % (place, asset("/assets/goban/films/%s-1440.webp" % place), e(v["items"][place]["label"]), asset("/assets/goban/films/%s-1440.mp4" % place),
                        asset("/assets/goban/films/%s-720.mp4" % place), asset("/assets/goban/films/%s-720.mp4" % place)) for place in PLACES)
    captions = "".join('<p class="film-caption" data-film-text="%s">%s</p>' % (place, e(v["items"][place]["caption"])) for place in PLACES)
    toggle = ('<button type="button" class="video-toggle" data-film-toggle aria-label="%s" data-label-pause="%s" data-label-play="%s" hidden>%s%s</button>'
              % (e(v["pause"]), e(v["pause"]), e(v["play"]), CONTROLS["pause"], CONTROLS["play"]))
    return ('<section class="band" id="visit" aria-labelledby="visit-title"><div class="wrap films-layout" data-films>'
            '<div class="films-copy"><h2 id="visit-title">%s</h2>%s</div>'
            '<div class="films-side">%s<div class="film-stage">%s%s</div>%s</div></div></section>'
            % (e(v["title"]), texts, place_picker(lang, " is-line"), frames, toggle, captions))


def gallery(lang, key, entries, band=False):
    """A section of captures behind tabs (site.js) : its title, its text, the tabs and the text of the one chosen in a column,
    its capture beside them, all the captures the same size. entries : (tab, image). Without JavaScript, each text and its
    capture one under the other."""
    g = T[lang]["home"][key]
    tabs, panels = [], []
    for i, (tab, name) in enumerate(entries):
        shot = g["shots"][tab]
        tabs.append('<button type="button" id="%s-tab-%s" role="tab" aria-controls="%s-%s">%s</button>'
                    % (key, tab, key, tab, e(g["tabs"][i])))
        panels.append('<div id="%s-%s" class="gallery-panel" role="tabpanel" aria-labelledby="%s-tab-%s">'
                      '<p>%s</p><figure>%s<figcaption>%s</figcaption></figure></div>'
                      % (key, tab, key, tab, e(g["descriptions"][i]),
                         img(name, shot["alt"], "(min-width: 1200px) %dpx, (min-width: 961px) 62vw, calc(100vw - 32px)" % GALLERY_SHOWN,
                             "shot shot-dialog", lang, shown=GALLERY_SHOWN),
                         e(shot["caption"])))
    inner = ('<div class="gallery-intro"><h2 id="%s-title">%s</h2>%s</div>'
             '<div class="preview-tabs" role="tablist" aria-labelledby="%s-title" hidden>%s</div>%s'
             % (key, e(g["title"]), "".join("<p>%s</p>" % e(text) for text in g["text"]), key, "".join(tabs), "".join(panels)))
    if band:
        return ('<section class="band" id="%s" aria-labelledby="%s-title"><div class="wrap gallery">%s</div></section>'
                % (key, key, inner))
    return '<section class="section wrap gallery" id="%s" aria-labelledby="%s-title">%s</section>' % (key, key, inner)


def features(section):
    rows = "".join("<div><dt>%s</dt><dd>%s</dd></div>" % (e(label), e(text)) for label, text in section["features"])
    return '<dl class="features">%s</dl>' % rows


def game_languages(lang, short=False):
    """The languages of the published game, that of the page first ; in short, their number past three."""
    d, codes = T[lang]["home"]["download"], SITE["goban"]["gameLanguages"]
    if short and len(codes) > 3:
        return d["languagesCount"].replace("{count}", str(len(codes)))
    ordered = [code for code in codes if code == lang] + [code for code in codes if code != lang]
    text = ("、" if lang in langs.WIDE else ", ").join(d["gameLanguages"][code] for code in ordered)
    return text[:1].upper() + text[1:]


def home(lang):
    """The page of Goban in one language, opened by the same board in its three places."""
    t   = T[lang]["home"]
    cfg = SITE["goban"]
    seal = '<span class="seal seal-hero" aria-hidden="true">碁</span>'
    cta = '<a class="button button-primary" href="#download">%s</a>' % e(t["ctaDownload"])
    hero = scene_hero(lang, '<div class="hero-name">%s<div><h1 id="title">Goban</h1><p class="hero-sub">%s</p></div></div>'
                            '<p class="hero-lead">%s</p><p class="hero-meta">%s</p><div class="hero-actions">%s<a class="link-quiet" href="#places">%s</a></div>'
                            % (seal, e(t["sub"]), e(t["lead"]), e(t["meta"]), cta, e(t["ctaPlaces"])))

    facts = ('<section class="facts" aria-label="%s"><ul class="wrap facts-list">%s</ul></section>'
             % (e(t["factsLabel"]), "".join("<li>%s%s</li>" % (icon(name), e(text)) for name, text in
                                               zip(["tag", "shield", "chip", "globe"], t["facts"] + [game_languages(lang, short=True)]))))

    learn = gallery(lang, "learn", [("lesson", "lesson"), ("rules", "rules"), ("teaching", "teaching")], band=True)

    p = t["play"]
    cards = "".join('<article class="card"><p class="kicker">%s</p><h3>%s</h3><p>%s</p><p class="card-note">%s</p></article>'
                    % (e(c["label"]), e(c["title"]), e(c["text"]), e(c["note"])) for c in p["cards"])
    play = ('<section class="section wrap" id="play" aria-labelledby="play-title"><div class="section-heading"><h2 id="play-title">%s</h2>'
            '<a class="demo-link" href="#demo" hidden>%s</a></div><div class="cards">%s</div>'
            '<div class="split split-more"><div class="split-text">%s</div>'
            '<figure class="split-figure split-figure-dialog">%s<figcaption>%s</figcaption></figure></div></section>'
            % (e(p["title"]), e(t["analysis"]["link"]), cards, features(p),
               img("new-game", p["figAlt"], "(min-width: 960px) 460px, calc(100vw - 32px)", "shot shot-dialog", lang), e(p["figCaption"])))

    games = gallery(lang, "games", [("list", "games"), ("timeline", "review-timeline"), ("summary", "summary")])

    i = t["image"]
    image = ('<section class="band" id="picture" aria-labelledby="picture-title"><div class="wrap split split-image">'
             '<figure class="split-figure">%s<figcaption>%s</figcaption></figure>'
             '<div class="split-text"><h2 id="picture-title">%s</h2>%s</div></div></section>'
             % (img("graphics", i["figAlt"], "(min-width: 960px) 560px, calc(100vw - 32px)", "shot shot-dialog", lang), e(i["figCaption"]),
                e(i["title"]), features(i)))

    d = t["download"]
    def store(name, url):
        mark = '<svg viewBox="0 0 24 24" fill="currentColor" fill-rule="evenodd" aria-hidden="true" focusable="false">%s</svg>' % STORE_MARKS[name]
        label = ('<span class="store-kicker">%s</span><span class="store-name">%s</span>'
                 % (e(d["get"] if url else d["soon"]), e(name)))
        if url:
            return '<a class="store store-primary" href="%s">%s%s</a>' % (e(url), mark, label)
        return '<span class="store store-soon">%s%s</span>' % (mark, label)

    graphics = d["specs"]["graphics"][1] + (" · " + cfg["minSpecs"] if cfg["minSpecs"] else "")
    languages = e(game_languages(lang))
    if lang not in cfg["gameLanguages"]:
        note = d["gameLanguageSoon"]
        languages += '<span class="spec-note">%s</span>' % e(note[:1].upper() + note[1:])
    specs = [("system", e(d["specs"]["system"][1])), ("graphics", e(graphics))]
    if cfg["diskSize"]:
        disk = d["specs"]["disk"][1]
        for key, value in cfg["diskSize"].items():      # sizes in GB, 10^9 bytes
            disk = disk.replace("{%s}" % key, value.replace(".", T[lang]["decimal"]))
        specs.append(("disk", e(disk)))
    specs += [("languages", languages), ("internet", e(d["specs"]["internet"][1]))]
    version = '<p class="download-by">itamago%s</p>' % (" · " + e(d["version"].replace("{version}", cfg["version"])) if cfg["version"] else "")
    download = ('<section class="download" id="download" aria-labelledby="download-title"><div class="wrap"><div class="download-card">'
                '<div class="download-main"><div class="download-head"><span class="seal seal-medium" aria-hidden="true">碁</span>'
                '<div><h2 id="download-title">%s</h2>%s</div></div><p>%s</p><div class="stores">%s%s</div></div>'
                '<dl class="specs" aria-label="%s">%s</dl></div></div></section>'
                % (e(d["title"]), version, e(d["text"]), store("Steam", cfg["steamUrl"]),
                   store("Microsoft Store", cfg["msStoreUrl"]), e(d["specsLabel"]),
                   "".join("<dt>%s</dt><dd>%s</dd>" % (e(d["specs"][key][0]), value) for key, value in specs)))

    f = t["faq"]
    faq = ('<section class="section wrap faq" id="faq" aria-labelledby="faq-title"><h2 id="faq-title">%s</h2>%s</section>'
           % (e(f["title"]), "".join('<details><summary>%s</summary><p>%s</p></details>' % (e(item["q"]), rich(item, lang)) for item in f["items"])))

    targets = {l: "/%s/" % slug(l) for l in LANGS}
    return page(lang, t["title"], t["description"], targets[lang], dict(targets, **{"x-default": "/"}), targets,
                hero + facts + learn + play + analysis(lang) + places(lang) + films(lang) + games + image + download + faq + lightbox(t["zoom"]), on_home=True)


def legal(lang):
    t = T[lang]["legal"]
    rows = []
    for doc in DOCS:
        info = t["docs"][doc["key"]]
        tags = []
        if lang != "en" and lang not in doc_langs(doc):
            tags.append(t["inEnglish"])
        if is_draft(doc, lang if lang in doc_langs(doc) else "en"):
            tags.append(t["draft"])
        tag_html = "".join('<span class="tag">%s</span>' % e(tag) for tag in tags)
        rows.append('<li><a href="%s">%s</a>%s<p>%s</p></li>' % (doc_url_for(doc, lang), e(info["title"]), tag_html, e(info["desc"])))
    # The visits counted or not : the first entry says it
    site_privacy = t["sitePrivacyCounted"] + t["sitePrivacy"][1:] if COUNT_URL else t["sitePrivacy"]
    publisher = e(SITE["publisher"]) + " (itamago)" + (", " + e(SITE["publisherAddress"]) if SITE["publisherAddress"] else "")
    notice = [(t["rows"]["publisher"], publisher), (t["rows"]["contact"], '<a href="mailto:%s">%s</a>' % (e(SITE["contact"]), e(SITE["contact"]))),
              (t["rows"]["director"], e(SITE["publisher"])), (t["rows"]["host"], e(t["hostValue"]))]
    main = ('<div class="wrap page"><h1>%s</h1>'
            '<section aria-labelledby="legal-goban"><h2 id="legal-goban">%s</h2><ul class="doc-list">%s</ul></section>'
            '<section id="notice" aria-labelledby="legal-notice"><h2 id="legal-notice">%s</h2><dl class="facts-table">%s</dl></section>'
            '<section id="privacy" aria-labelledby="legal-privacy"><h2 id="legal-privacy">%s</h2><ul class="plain-list">%s</ul></section>'
            '<section aria-labelledby="legal-marks"><h2 id="legal-marks">%s</h2><p>%s</p></section></div>'
            % (e(t["title"]), e(t["gobanTitle"]), "".join(rows), e(t["noticeTitle"]),
               "".join("<dt>%s</dt><dd>%s</dd>" % (e(k), v) for k, v in notice), e(t["sitePrivacyTitle"]),
               "".join("<li>%s</li>" % rich(item, lang, SITE["contact"]) for item in site_privacy),
               e(t["trademarksTitle"]), e(T[lang]["footer"]["trademarks"])))
    targets = {l: "/%s/legal/" % slug(l) for l in LANGS}
    return page(lang, "%s · itamago" % t["title"], t["description"], targets[lang], targets, targets, main)


def document(doc, lang):
    t    = T[lang]["doc"]
    path = doc_file(doc, lang)
    with open(path, encoding="utf-8") as file:
        source = file.read()
    if doc["ext"] == "txt":
        body, _ = md.render_notices(source, lambda name: "/goban/licenses/" + name)
        title = t["noticesTitle"]
    else:
        body, title = md.render(source)
        title = title or T[lang]["legal"]["docs"][doc["key"]]["title"]
    draft = is_draft(doc, lang)
    available = doc_langs(doc)

    # The menu of the header changes the language ; a translation names its reference
    reference = ""
    if lang != "en":
        reference = ('<div class="doc-tools"><div class="chips" role="group" aria-label="%s"><a class="chip" href="%s" hreflang="en" lang="en" data-lang="en">%s</a></div></div>'
                     % (e(t["translationsLabel"]), doc_url(doc, "en"), e("%s · %s" % (T["en"]["name"], T["en"]["doc"]["reference"]))))
    notes = ""
    if draft:
        notes += '<p class="banner banner-draft">%s</p>' % e(t["draft"])
    if lang != "en":
        # Only the agreement says which version prevails (its section 14) ; the other texts just name their original
        notes += '<p class="banner">%s</p>' % e(t["translation"] if doc["key"] == "eula" else t["translationOriginal"])

    nav = "".join('<a href="%s"%s>%s</a>' % (doc_url_for(other, lang), ' aria-current="page"' if other is doc else "", e(T[lang]["legal"]["docs"][other["key"]]["title"])) for other in DOCS)
    nav += '<a href="/%s/legal/#notice">%s</a>' % (slug(lang), e(t["siteLegal"]))
    url = doc_url(doc, lang)
    plain = "/content/goban/%s.%s.%s" % (doc["stem"], lang, doc["ext"])
    main = ('<div class="wrap page"><p class="breadcrumb"><a href="/%s/legal/">%s</a> › Goban</p>'
            '<div class="doc-layout"><nav class="doc-nav" aria-label="%s">%s</nav>'
            '<article class="doc">%s%s'
            '<h1>%s</h1><div class="prose">%s</div>'
            '<p class="doc-foot">%s : <span class="url">%s%s</span> · <a href="%s">%s</a></p></article></div></div>'
            % (slug(lang), e(t["breadcrumb"]), e(t["docsLabel"]), nav, reference, notes,
               e(title), body, e(t["permanent"]), e(SITE["baseUrl"]), e(url), plain, e(t["plain"])))
    alternates = {other: doc_url(doc, other) for other in available}
    targets = {l: (doc_url(doc, l) if l in available else "/%s/legal/" % slug(l)) for l in LANGS}
    description = T[lang]["legal"]["docs"][doc["key"]]["desc"]
    return page(lang, "%s · Goban" % title, description, url, alternates, targets, main, noindex=draft)


def chooser():
    links = "".join('<a class="chooser-link" href="/%s/" hreflang="%s" lang="%s" data-lang="%s">%s<span class="chooser-name">%s</span></a>'
                    % (slug(l), l, tag(l), l, flag(l), e(T[l]["name"])) for l in LANGS)
    alternates = {l: "/%s/" % slug(l) for l in LANGS}
    alternates["x-default"] = "/"
    t = T["en"]["home"]
    return "\n".join([head("en", "itamago · Goban", t["description"], "/", alternates, chooser=True),
                      '<body class="chooser">',
                      '<main class="chooser-main"><p class="brand">%s<span class="wordmark">itamago<span class="dot">.</span></span></p>'
                      '<h1 class="chooser-title"><span class="seal seal-small" aria-hidden="true">碁</span>Goban</h1>'
                      '<nav class="chooser-links" aria-label="%s">%s</nav></main>' % (EGG, e(T["en"]["langLabel"]), links),
                      '</body>', '</html>', ""])


def not_found():
    """One text per language, the English one shown ; site.js shows the visitor's instead."""
    blocks = "".join('<section lang="%s" class="nf-block" data-nf="%s"%s><h2>%s</h2><p>%s</p><a href="/%s/">%s</a></section>'
                     % (tag(l), l, "" if l == "en" else " hidden", e(T[l]["notFound"]["title"]), e(T[l]["notFound"]["text"]), slug(l), e(T[l]["notFound"]["home"])) for l in LANGS)
    return "\n".join([head("en", "404 · itamago", T["en"]["notFound"]["text"], "/404.html", {}, noindex=True),
                      '<body class="chooser">',
                      '<main class="chooser-main"><a class="brand" href="/">%s<span class="wordmark">itamago<span class="dot">.</span></span></a>'
                      '<h1 class="chooser-title">404</h1><div class="nf">%s</div></main>' % (EGG, blocks),
                      '</body>', '</html>', ""])


def sitemap(paths):
    urls = "".join("<url><loc>%s%s</loc></url>" % (SITE["baseUrl"], p) for p in paths)
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>\n' % urls


# ----------------------------------------------------------------------------------------------------------------------

def check_sources():
    """Every text file of the repository, since the repository is public on GitHub : the old pages, the sources, the tools.
    Not the folders .gitignore keeps on this computer : the local test pages of _preview."""
    for base, folders, files in os.walk(ROOT):
        folders[:] = [name for name in folders if name not in (".git", ".claude", "__pycache__", "_preview")]
        for name in files:
            path = os.path.join(base, name)
            try:
                text = open(path, encoding="utf-8").read()
            except (UnicodeDecodeError, OSError):
                continue
            if refusal(text):
                sys.exit("Refused : %s %s" % (os.path.relpath(path, ROOT), refusal(text)))


def check_translations():
    """Every language has the keys, the lists and the placeholders of the English texts."""
    for lang in LANGS:
        errors, _ = check_i18n.compare(lang, T["en"], SITE["goban"]["gameLanguages"])
        if errors:
            sys.exit("Refused : src/i18n/%s.json\n  %s" % (lang, "\n  ".join(errors)))


def write_site():
    del written[:], pages_html[:]
    public = []
    write("index.html", chooser())
    write("404.html", not_found())
    for lang in LANGS:
        write("%s/index.html" % slug(lang), home(lang))
        write("%s/legal/index.html" % slug(lang), legal(lang))
        public += ["/%s/" % slug(lang), "/%s/legal/" % slug(lang)]
    for doc in DOCS:
        for lang in doc_langs(doc):
            url = doc_url(doc, lang)
            write(url.strip("/") + "/index.html", document(doc, lang))
            if not is_draft(doc, lang):
                public.append(url)
        for lang in LANGS:      # The page of a translation removed from content/goban
            stale = os.path.join(ROOT, "goban", doc["slug"], slug(lang), "index.html")
            if lang != "en" and lang not in doc_langs(doc) and os.path.isfile(stale):
                os.remove(stale)
                if not os.listdir(os.path.dirname(stale)):
                    os.rmdir(os.path.dirname(stale))
                print("Removed : goban/%s/%s/index.html (no translation left)" % (doc["slug"], slug(lang)))
    write("sitemap.xml", sitemap(public))
    write("robots.txt", "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % SITE["baseUrl"])


def main():
    sys.stdout.reconfigure(errors="backslashreplace")   # The warnings quote Japanese characters : a console in cp1252 must not stop the build
    check_sources()
    check_translations()
    write_site()
    if WITH_FONTS:
        # The fonts cut to the characters of the pages, then the pages written again with the version of the new fonts.css
        print("Web fonts from " + EASE_ROOT)
        fonts.generate(pages_html, EASE_ROOT)
        write_site()
    print("%d files written :" % len(written))
    for path in written:
        print("  " + path)
    if not WITH_FONTS:
        gaps = fonts.missing(pages_html)
        for role, codepoints in gaps.items():
            print("Warning : the %s web fonts miss %d characters (%s) : run build.py --fonts"
                  % (role, len(codepoints), "".join(chr(cp) for cp in codepoints[:20])))


if __name__ == "__main__":
    main()
