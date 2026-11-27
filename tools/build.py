"""Builds the static site of itamago and Goban into the root of this repository, which GitHub Pages serves.

    py -3 tools/sync_goban.py     # first, when the texts of Goban changed in Ease
    py -3 tools/build.py          # add --fonts to cut the web fonts again (fontTools ; see tools/fonts.py), --ease <path> if Ease is elsewhere

Reads src/site.json (settings), src/i18n/<lang>.json (all the words of the site) and content/goban/* (the texts of
Goban). Writes index.html (language choice), 404.html, sitemap.xml, robots.txt, <lang>/index.html (Goban),
<lang>/legal/index.html, goban/<doc>/index.html (English, the original) and goban/<doc>/<lang>/index.html (the
translations that content/goban has). Fails when any published file names the employer : Goban's distribution forbids it.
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
import fonts  # noqa: E402
import md  # noqa: E402

ROOT     = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT  = os.path.join(ROOT, "content", "goban")
SITE     = json.load(open(os.path.join(ROOT, "src", "site.json"), encoding="utf-8"))
LANGS    = SITE["langs"]
T        = {lang: json.load(open(os.path.join(ROOT, "src", "i18n", lang + ".json"), encoding="utf-8")) for lang in LANGS}
DRAFTS   = json.load(open(os.path.join(CONTENT, "drafts.json"), encoding="utf-8")) if os.path.isfile(os.path.join(CONTENT, "drafts.json")) else {}
LOCALES  = {"fr": "fr_FR", "en": "en_US", "ja": "ja_JP"}
ADDRESS   = re.compile(r"[A-Za-z0-9._%+-]+@itamago\.com", re.IGNORECASE)          # Only the contact of the site is published
FORBIDDEN = re.compile(codecs.decode("avagraqb", "rot13"), re.IGNORECASE)  # the employer's name, encoded : this file is published too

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
}

# Screenshots in assets/goban : name -> (width, height, widths available)
IMAGES = {
    "hero":      (1880, 770,  [940, 1880]),
    "interface": (1920, 1080, [960, 1920]),
    "analysis":  (800,  600,  [800]),
    "room":      (1232, 770,  [616, 1232]),
}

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
    return "/goban/%s/" % doc["slug"] if lang == "en" else "/goban/%s/%s/" % (doc["slug"], lang)


def doc_url_for(doc, lang):
    """The document in the reader's language when it exists, else the English reference."""
    return doc_url(doc, lang) if lang in doc_langs(doc) else doc_url(doc, "en")


def in_english_suffix(doc, lang):
    if lang == "en" or lang in doc_langs(doc):
        return ""
    word = T[lang]["legal"]["inEnglish"]
    return "（%s）" % word if lang == "ja" else " (%s)" % word


def is_draft(doc, lang):
    return bool(DRAFTS.get("%s.%s" % (doc["stem"], lang)))


def img(name, alt, sizes, css, lazy=True, priority=False):
    width, height, widths = IMAGES[name]
    srcset = ", ".join("/assets/goban/%s-%d.jpg %dw" % (name, w, w) for w in widths)
    attrs = ' loading="lazy" decoding="async"' if lazy else (' fetchpriority="high"' if priority else "")
    return ('<img class="%s" src="/assets/goban/%s-%d.jpg" srcset="%s" sizes="%s" width="%d" height="%d" alt="%s"%s>'
            % (css, name, widths[-1], srcset, sizes, width, height, e(alt), attrs))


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

def head(lang, title, description, path, alternates, noindex=False, chooser=False):
    base = SITE["baseUrl"]
    out = ['<!doctype html>',
           '<html lang="%s"%s>' % (lang, ' data-lang-chooser' if chooser else ""),
           '<head>',
           '<meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width, initial-scale=1">',
           '<meta http-equiv="Content-Security-Policy" content="default-src \'self\'; img-src \'self\'; style-src \'self\'; '
           'script-src \'self\'; font-src \'self\'; connect-src \'none\'; object-src \'none\'; base-uri \'none\'; form-action \'none\'">',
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
            '<meta property="og:locale" content="%s">' % LOCALES.get(lang, "en_US"),
            '<meta name="twitter:card" content="summary_large_image">',
            '<meta name="theme-color" content="#F7F4EE">',
            '<link rel="icon" href="/assets/site/favicon.svg" type="image/svg+xml">']
    if WITH_FONTS or os.path.isfile(fonts.CSS_OUT):
        out.append('<link rel="stylesheet" href="%s">' % asset("/assets/site/fonts.css"))
    out += ['<link rel="stylesheet" href="%s">' % asset("/assets/site/site.css"),
            '<script src="%s" defer></script>' % asset("/assets/site/site.js"),
            '</head>']
    return "\n".join(out)


def lang_switch(lang, targets):
    """targets : lang -> URL of the same page in that language."""
    t = T[lang]
    short = {"fr": "FR", "en": "EN", "ja": "日本語"}
    links = []
    for other in LANGS:
        current = ' aria-current="true"' if other == lang else ""
        name = e(T[other]["name"])
        links.append('<a href="%s" hreflang="%s" lang="%s" data-lang="%s" aria-label="%s"%s><span class="lang-long" aria-hidden="true">%s</span>'
                     '<span class="lang-short" aria-hidden="true">%s</span></a>' % (targets[other], other, other, other, name, current, name, e(short[other])))
    return '<nav class="lang-switch" aria-label="%s">%s</nav>' % (e(t["langLabel"]), "".join(links))


def header(lang, targets, on_home):
    t = T[lang]["home"]
    prefix = "" if on_home else "/%s/" % lang
    nav = "".join('<a href="%s#%s">%s</a>' % (prefix, anchor, e(t["nav"][key]))
                  for key, anchor in [("modes", "modes"), ("analysis", "analysis"), ("faq", "faq")])
    nav += '<a class="nav-download" href="%s#download">%s</a>' % (prefix, e(t["nav"]["download"]))
    return ('<header class="site-header"><div class="wrap header-row">'
            '<a class="brand" href="/%s/" aria-label="%s">%s<span class="wordmark">itamago<span class="dot">.</span></span></a>'
            '<nav class="main-nav" aria-label="%s">%s</nav>%s</div></header>'
            % (lang, e(t["brandLabel"]), EGG, e(t["navLabel"]), nav, lang_switch(lang, targets)))


def footer(lang, on_home):
    t = T[lang]["footer"]
    prefix = "" if on_home else "/%s/" % lang
    goban = [("%s#modes" % prefix, t["links"]["modes"]), ("%s#download" % prefix, t["links"]["download"]),
             ("%s#faq" % prefix, t["links"]["faq"]), (doc_url_for(DOC_BY_KEY["releaseNotes"], lang), t["links"]["releaseNotes"])]
    legal = [(doc_url_for(DOC_BY_KEY["eula"], lang), t["links"]["eula"]), (doc_url_for(DOC_BY_KEY["privacy"], lang), t["links"]["privacy"]),
             (doc_url_for(DOC_BY_KEY["notices"], lang), t["links"]["notices"]), ("/%s/legal/" % lang, t["links"]["legalInfo"])]
    column = lambda title, links: ('<nav class="footer-col" aria-label="%s"><p class="footer-title">%s</p>%s</nav>'
                                   % (e(title), e(title), "".join('<a href="%s">%s</a>' % (href, e(text)) for href, text in links)))
    return ('<footer class="site-footer"><div class="wrap footer-top">'
            '<div class="footer-brand"><a class="brand brand-small" href="/%s/">%s<span class="wordmark">itamago<span class="dot">.</span></span></a><p>%s</p></div>'
            '%s%s'
            '<div class="footer-col"><p class="footer-title">%s</p><a href="mailto:%s">%s</a></div>'
            '</div><div class="wrap footer-bottom"><span>© %d itamago · %s</span><span class="trademarks">%s</span></div></footer>'
            % (lang, EGG, e(t["tagline"]), column(t["goban"], goban), column(t["legal"], legal),
               e(t["contact"]), e(SITE["contact"]), e(SITE["contact"]), SITE["year"], e(SITE["publisher"]), e(t["trademarks"])))


def page(lang, title, description, path, alternates, targets, main, on_home=False, noindex=False):
    t = T[lang]
    return "\n".join([head(lang, title, description, path, alternates, noindex),
                      '<body>',
                      '<a class="skip-link" href="#content">%s</a>' % e(t["skip"]),
                      header(lang, targets, on_home),
                      '<main id="content">%s</main>' % main,
                      footer(lang, on_home),
                      '</body>', '</html>', ""])


# ----------------------------------------------------------------------------------------------------------------------
# Pages

def home(lang):
    t   = T[lang]["home"]
    cfg = SITE["goban"]
    seal = '<span class="seal seal-hero" aria-hidden="true">碁</span>'
    cta = ('<a class="button button-primary" href="%s">%s</a>' % (e(cfg["steamUrl"]), e(t["ctaSteam"])) if cfg["steamUrl"]
           else '<a class="button button-primary" href="#download">%s</a>' % e(t["ctaDownload"]))
    hero = ('<section class="hero wrap" aria-labelledby="title">'
            '<div class="hero-row"><div class="hero-name">%s<div><h1 id="title">Goban</h1><p class="hero-sub">%s</p></div></div>'
            '<div class="hero-side"><p class="hero-lead">%s</p><div class="hero-actions">%s<a class="link-quiet" href="#modes">%s</a></div>'
            '<p class="hero-meta">%s</p></div></div>'
            '<figure class="hero-figure">%s<figcaption>%s</figcaption></figure></section>'
            % (seal, e(t["sub"]), e(t["lead"]), cta, e(t["ctaModes"]), e(t["meta"]),
               img("hero", t["heroAlt"], "(min-width: 1280px) 1200px, calc(100vw - 32px)", "hero-img", lazy=False, priority=True),
               e(t["heroCaption"])))

    facts = ('<section class="facts" aria-label="%s"><ul class="wrap facts-list">%s</ul></section>'
             % (e(t["factsLabel"]), "".join("<li>%s%s</li>" % (icon(name), e(text)) for name, text in zip(["tag", "ban", "shield", "chip"], t["facts"]))))

    m = t["modes"]
    cards = "".join('<article class="card"><p class="kicker">%s</p><h3>%s</h3><p>%s</p><p class="card-note">%s</p></article>'
                    % (e(c["label"]), e(c["title"]), e(c["text"]), e(c["note"])) for c in m["cards"])
    modes = ('<section class="section wrap" id="modes" aria-labelledby="modes-title"><h2 id="modes-title">%s</h2>'
             '<div class="cards">%s</div><figure class="figure-wide">%s<figcaption>%s</figcaption></figure></section>'
             % (e(m["title"]), cards, img("interface", m["figAlt"], "(min-width: 1280px) 1200px, calc(100vw - 32px)", "shot shot-framed"), e(m["figCaption"])))

    a = t["analysis"]
    fair = ('<div class="note-box">%s<p>%s</p></div>' % (icon("check"), e(a["fairPlay"]))) if cfg["showFairPlay"] else ""
    analysis = ('<section class="band" id="analysis" aria-labelledby="analysis-title"><div class="wrap split">'
                '<div class="split-text"><h2 id="analysis-title">%s</h2><ul class="plain-list">%s</ul>%s</div>'
                '<figure class="split-figure">%s<figcaption>%s</figcaption></figure></div></section>'
                % (e(a["title"]), "".join("<li>%s</li>" % e(item) for item in a["items"]), fair,
                   img("analysis", a["figAlt"], "(min-width: 960px) 560px, calc(100vw - 32px)", "shot"), e(a["figCaption"])))

    r = t["room"]
    room = ('<section class="section wrap split split-reverse" id="room" aria-labelledby="room-title">'
            '<figure class="split-figure split-figure-large">%s<figcaption>%s</figcaption></figure>'
            '<div class="split-text"><h2 id="room-title">%s</h2><p>%s</p><ul class="plain-list">%s</ul></div></section>'
            % (img("room", r["figAlt"], "(min-width: 960px) 680px, calc(100vw - 32px)", "shot"), e(r["figCaption"]),
               e(r["title"]), e(r["text"]), "".join("<li>%s</li>" % e(item) for item in r["items"])))

    d = t["download"]
    def store(name, url, kicker_on):
        if url:
            return '<a class="store store-primary" href="%s"><span class="store-kicker">%s</span><span class="store-name">%s</span></a>' % (e(url), e(kicker_on), e(name))
        return '<span class="store store-soon"><span class="store-kicker">%s</span><span class="store-name">%s</span></span>' % (e(d["soon"]), e(name))
    graphics = d["specs"]["graphics"][1] + (" · " + cfg["minSpecs"] if cfg["minSpecs"] else "")
    separator = "、" if lang == "ja" else ", "
    languages = separator.join(d["gameLanguages"][code] for code in cfg["gameLanguages"])
    if lang != "ja":
        languages = languages[:1].upper() + languages[1:]
    specs = [("system", d["specs"]["system"][1]), ("graphics", graphics)]
    if cfg["diskSize"]:
        specs.append(("disk", cfg["diskSize"]))
    specs += [("languages", languages), ("internet", d["specs"]["internet"][1])]
    version = '<p class="download-by">itamago%s</p>' % (" · " + e(d["version"].replace("{version}", cfg["version"])) if cfg["version"] else "")
    download = ('<section class="download" id="download" aria-labelledby="download-title"><div class="wrap"><div class="download-card">'
                '<div class="download-main"><div class="download-head"><span class="seal seal-medium" aria-hidden="true">碁</span>'
                '<div><h2 id="download-title">%s</h2>%s</div></div><p>%s</p><div class="stores">%s%s</div></div>'
                '<dl class="specs" aria-label="%s">%s</dl></div></div></section>'
                % (e(d["title"]), version, e(d["text"]), store("Steam", cfg["steamUrl"], d["wishlist"]),
                   store("Microsoft Store", cfg["msStoreUrl"], d["get"]), e(d["specsLabel"]),
                   "".join("<dt>%s</dt><dd>%s</dd>" % (e(d["specs"][key][0]), e(value)) for key, value in specs)))

    f = t["faq"]
    faq = ('<section class="section wrap faq" id="faq" aria-labelledby="faq-title"><h2 id="faq-title">%s</h2>%s</section>'
           % (e(f["title"]), "".join('<details><summary>%s</summary><p>%s</p></details>' % (e(item["q"]), rich(item, lang)) for item in f["items"])))

    alternates = {l: "/%s/" % l for l in LANGS}
    alternates["x-default"] = "/"
    return page(lang, t["title"], t["description"], "/%s/" % lang, alternates, {l: "/%s/" % l for l in LANGS},
                hero + facts + modes + analysis + room + download + faq, on_home=True)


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
               "".join("<li>%s</li>" % rich(item, lang, SITE["contact"]) for item in t["sitePrivacy"]),
               e(t["trademarksTitle"]), e(T[lang]["footer"]["trademarks"])))
    alternates = {l: "/%s/legal/" % l for l in LANGS}
    return page(lang, "%s · itamago" % t["title"], t["description"], "/%s/legal/" % lang, alternates,
                {l: "/%s/legal/" % l for l in LANGS}, main)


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

    chips = []
    for other in ["en"] + [l for l in LANGS if l != "en"]:
        label = T[other]["name"] + (" · " + t["reference"] if other == "en" else "")
        if other in available:
            current = ' aria-current="true"' if other == lang else ""
            chips.append('<a class="chip" href="%s" hreflang="%s" lang="%s" data-lang="%s"%s>%s</a>' % (doc_url(doc, other), other, other, other, current, e(label)))
        else:
            chips.append('<span class="chip chip-missing" lang="%s">%s <span class="chip-note">%s</span></span>' % (other, e(T[other]["name"]), e(T[other]["doc"]["missing"])))
    notes = ""
    if draft:
        notes += '<p class="banner banner-draft">%s</p>' % e(t["draft"])
    if lang != "en":
        # Only the agreement says which version prevails (its section 14) ; the other texts just name their original
        notes += '<p class="banner">%s</p>' % e(t["translation"] if doc["key"] == "eula" else t["translationOriginal"])

    nav = "".join('<a href="%s"%s>%s</a>' % (doc_url_for(other, lang), ' aria-current="page"' if other is doc else "", e(T[lang]["legal"]["docs"][other["key"]]["title"])) for other in DOCS)
    nav += '<a href="/%s/legal/#notice">%s</a>' % (lang, e(t["siteLegal"]))
    url = doc_url(doc, lang)
    plain = "/content/goban/%s.%s.%s" % (doc["stem"], lang, doc["ext"])
    main = ('<div class="wrap page"><p class="breadcrumb"><a href="/%s/legal/">%s</a> › Goban</p>'
            '<div class="doc-layout"><nav class="doc-nav" aria-label="%s">%s</nav>'
            '<article class="doc"><div class="doc-tools"><div class="chips" role="group" aria-label="%s">%s</div></div>%s'
            '<h1>%s</h1><div class="prose">%s</div>'
            '<p class="doc-foot">%s : <span class="url">%s%s</span> · <a href="%s">%s</a></p></article></div></div>'
            % (lang, e(t["breadcrumb"]), e(t["docsLabel"]), nav, e(t["translationsLabel"]), "".join(chips), notes,
               e(title), body, e(t["permanent"]), e(SITE["baseUrl"]), e(url), plain, e(t["plain"])))
    alternates = {other: doc_url(doc, other) for other in available}
    targets = {l: (doc_url(doc, l) if l in available else "/%s/legal/" % l) for l in LANGS}
    description = T[lang]["legal"]["docs"][doc["key"]]["desc"]
    return page(lang, "%s · Goban" % title, description, url, alternates, targets, main, noindex=draft)


def chooser():
    links = "".join('<a class="chooser-link" href="/%s/" hreflang="%s" lang="%s" data-lang="%s"><span class="chooser-name">%s</span><span class="chooser-sub">%s</span></a>'
                    % (l, l, l, l, e(T[l]["name"]), e(T[l]["home"]["sub"])) for l in LANGS)
    alternates = {l: "/%s/" % l for l in LANGS}
    alternates["x-default"] = "/"
    t = T["en"]["home"]
    return "\n".join([head("en", "itamago · Goban", t["description"], "/", alternates, chooser=True),
                      '<body class="chooser">',
                      '<main class="chooser-main"><p class="brand">%s<span class="wordmark">itamago<span class="dot">.</span></span></p>'
                      '<h1 class="chooser-title"><span class="seal seal-small" aria-hidden="true">碁</span>Goban</h1>'
                      '<nav class="chooser-links" aria-label="Language · Langue · 言語">%s</nav></main>' % (EGG, links),
                      '</body>', '</html>', ""])


def not_found():
    blocks = "".join('<section lang="%s" class="nf-block"><h2>%s</h2><p>%s</p><a href="/%s/">%s</a></section>'
                     % (l, e(T[l]["notFound"]["title"]), e(T[l]["notFound"]["text"]), l, e(T[l]["notFound"]["home"])) for l in LANGS)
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
    """Every text file of the repository, since GitHub Pages serves them all (.nojekyll) : the old pages, the sources, the tools."""
    for base, folders, files in os.walk(ROOT):
        folders[:] = [name for name in folders if name not in (".git", ".claude", "__pycache__")]
        for name in files:
            path = os.path.join(base, name)
            try:
                text = open(path, encoding="utf-8").read()
            except (UnicodeDecodeError, OSError):
                continue
            if refusal(text):
                sys.exit("Refused : %s %s" % (os.path.relpath(path, ROOT), refusal(text)))


def write_site():
    del written[:], pages_html[:]
    public = []
    write("index.html", chooser())
    write("404.html", not_found())
    for lang in LANGS:
        write("%s/index.html" % lang, home(lang))
        write("%s/legal/index.html" % lang, legal(lang))
        public += ["/%s/" % lang, "/%s/legal/" % lang]
    for doc in DOCS:
        for lang in doc_langs(doc):
            url = doc_url(doc, lang)
            write(url.strip("/") + "/index.html", document(doc, lang))
            if not is_draft(doc, lang):
                public.append(url)
        for lang in LANGS:      # The page of a translation removed from content/goban
            stale = os.path.join(ROOT, "goban", doc["slug"], lang, "index.html")
            if lang != "en" and lang not in doc_langs(doc) and os.path.isfile(stale):
                os.remove(stale)
                if not os.listdir(os.path.dirname(stale)):
                    os.rmdir(os.path.dirname(stale))
                print("Removed : goban/%s/%s/index.html (no translation left)" % (doc["slug"], lang))
    write("sitemap.xml", sitemap(public))
    write("robots.txt", "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % SITE["baseUrl"])


def main():
    sys.stdout.reconfigure(errors="backslashreplace")   # The warnings quote Japanese characters : a console in cp1252 must not stop the build
    check_sources()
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
