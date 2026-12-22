"""The languages of the site : those of Goban, by the code the game gives them (src/site.json, "langs", in the order of the
menu : by native name, Latin, Cyrillic, then East Asian, as in the game).

A folder and an address are in lower case (/zh-hans/) : GitHub Pages tells the cases apart, Windows does not.
"""
import json
import os

ROOT  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODES = json.load(open(os.path.join(ROOT, "src", "site.json"), encoding="utf-8"))["langs"]

# Code -> the language of the page (its lang attribute, when it says more than the code), og:locale, the fonts of its script (tools/fonts.py)
INFO = {
    "en":      ("en",      "en_US", None),
    "fr":      ("fr",      "fr_FR", None),
    "de":      ("de",      "de_DE", None),
    "es":      ("es",      "es_ES", None),
    "it":      ("it",      "it_IT", None),
    "pt":      ("pt-BR",   "pt_BR", None),
    "pl":      ("pl",      "pl_PL", "latin-ext"),
    "cs":      ("cs",      "cs_CZ", "latin-ext"),
    "vi":      ("vi",      "vi_VN", "vietnamese"),
    "ru":      ("ru",      "ru_RU", "cyrillic"),
    "uk":      ("uk",      "uk_UA", "cyrillic"),
    "ja":      ("ja",      "ja_JP", "ja"),
    "ko":      ("ko",      "ko_KR", "ko"),
    "zh-Hans": ("zh-Hans", "zh_CN", "zh-hans"),
    "zh-Hant": ("zh-Hant", "zh_TW", "zh-hant"),
}
WIDE = {"ja", "zh-Hans", "zh-Hant"}      # Full-width punctuation


def slug(lang):
    return lang.lower()


def tag(lang):
    return INFO[lang][0]


def locale(lang):
    return INFO[lang][1]


def script(lang):
    return INFO[lang][2]


def of_page(path_rel):
    """The language of a page by its address ; None for the root page and 404.html, which hold them all."""
    parts = path_rel.replace("\\", "/").split("/")
    if parts[0] == "goban":
        parts = parts[2:]
    by_slug = {slug(lang): lang for lang in CODES}
    if parts[0] in by_slug:
        return by_slug[parts[0]]
    return "en" if path_rel.replace("\\", "/").startswith("goban/") else None
