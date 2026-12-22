"""Compares every translation of the site with the English texts (src/i18n/en.json), the reference.

    py -3 tools/check_i18n.py [lang ...]     # every language of src/site.json by default

Same keys, same lists, same {placeholders}, same links ; no empty text ; no text left in English by mistake (reported, not an
error : a name may be the same). build.py runs the same comparison and stops at the first language with an error.
Only the standard library is used.
"""
import json
import os
import re
import sys

ROOT        = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER      = os.path.join(ROOT, "src", "i18n")
PLACEHOLDER = re.compile(r"\{[a-z]+\}")
EMPTY       = {"home.download.specs.languages.1"}    # Filled by build.py
# The keys only a language the published game does not have yet : what the row of the game's languages adds
OPTIONAL    = {"home.download.gameLanguageSoon"}


def flatten(value, path=""):
    if isinstance(value, dict):
        for key, child in value.items():
            yield from flatten(child, "%s.%s" % (path, key) if path else key)
    elif isinstance(value, list):
        yield path + "#", len(value)
        for index, child in enumerate(value):
            yield from flatten(child, "%s.%d" % (path, index))
    else:
        yield path, value


def load(lang):
    with open(os.path.join(FOLDER, lang + ".json"), encoding="utf-8") as file:
        return json.load(file)


def compare(lang, reference, game_languages):
    """(errors, texts identical to the English) of one language."""
    ref, own = dict(flatten(reference)), dict(flatten(load(lang)))
    errors = ["%s : missing" % path for path in ref if path not in own and path not in OPTIONAL]
    errors += ["%s : not in en.json" % path for path in own if path not in ref and path not in OPTIONAL]
    same = []
    for path, text in own.items():
        if path in OPTIONAL and (not isinstance(text, str) or not text.strip()):
            errors.append("%s : empty" % path)
        if path not in ref or path in EMPTY:
            continue
        if path.endswith("#"):
            if text != ref[path]:
                errors.append("%s : %d entries, %d in English" % (path, text, ref[path]))
            continue
        if not isinstance(text, str) or not text.strip():
            errors.append("%s : empty" % path)
            continue
        if sorted(PLACEHOLDER.findall(text)) != sorted(PLACEHOLDER.findall(ref[path])):
            errors.append("%s : placeholders %s, %s in English" % (path, PLACEHOLDER.findall(text), PLACEHOLDER.findall(ref[path])))
        if path.endswith((".link.doc", ".link.href")) and text != ref[path]:
            errors.append("%s : a link is never translated" % path)
        elif lang != "en" and text == ref[path] and len(text) > 3 and not path.endswith((".link.doc", ".link.href")):
            same.append("%s : %s" % (path, text))
    for path in OPTIONAL:
        if lang not in game_languages and path not in own:
            errors.append("%s : missing (the published game is not in this language)" % path)
    return errors, same


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    with open(os.path.join(ROOT, "src", "site.json"), encoding="utf-8") as file:
        site = json.load(file)
    reference, failed = load("en"), False
    for lang in sys.argv[1:] or site["langs"]:
        try:
            errors, same = compare(lang, reference, site["goban"]["gameLanguages"])
        except (OSError, ValueError) as error:
            errors, same = [str(error)], []
        print("%-8s %d errors, %d texts as in English" % (lang, len(errors), len(same)))
        for line in errors:
            print("    ERROR " + line)
        for line in same:
            print("    same  " + line)
        failed = failed or bool(errors)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
