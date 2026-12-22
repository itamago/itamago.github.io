"""Copies the texts of Goban that the site publishes from the Ease repository into content/goban/.

    py -3 tools/sync_goban.py [--ease <path of Ease, ../ease by default>]

Reads, never writes, in Ease:
  projects/Goban/package/EULA.txt, PRIVACY.md, RELEASE_NOTES.md, THIRD_PARTY_NOTICES.txt
  projects/Goban/package/<name>.<lang>.<ext>, their translations when they exist : EULA.fr.txt, PRIVACY.ja.md, RELEASE_NOTES.fr.md...
  projects/Goban/assets/flags/flag-<lang>.png, the flags of the menu of the languages
  work_dir/deliverables/Goban-*/licenses/*  (the newest package : the texts package-Goban gathers)

Writes content/goban/<doc>.<lang>.<ext>, assets/site/flags/<lang>.png, and goban/licenses/* where the site serves them. The site is then built by tools/build.py.
A translation that Ease no longer has is removed from content/goban : the site stops publishing it.
The review block at the top of a draft (the lines between two rows of '=') holds internal notes : it is never copied,
and content/goban/drafts.json records which texts still had one, so that the site shows them as drafts, not in force.
Any other address at itamago.com than the contact of the site (src/site.json) becomes that contact, with a warning :
correct it in Ease too. Only the standard library is used.
"""
import argparse
import glob
import json
import os
import re
import shutil
import sys

import langs

ROOT         = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER_OUT   = os.path.join(ROOT, "content", "goban")
DEFAULT_EASE = os.path.join(os.path.dirname(ROOT), "ease")
LANGS        = ["en"] + [lang for lang in langs.CODES if lang != "en"]

# Source name in projects/Goban/package -> name in content/goban (English, the reference). A translation has the same
# names with its language before the extension : EULA.fr.txt -> eula.fr.md.
DOCS = {
    "EULA.txt":                "eula.en.md",
    "PRIVACY.md":              "privacy.en.md",
    "RELEASE_NOTES.md":        "release-notes.en.md",
    "THIRD_PARTY_NOTICES.txt": "notices.en.txt",
}
CONTACT    = json.load(open(os.path.join(ROOT, "src", "site.json"), encoding="utf-8"))["contact"]
ADDRESS    = re.compile(r"[A-Za-z0-9._%+-]+@itamago\.com", re.IGNORECASE)


RULE = re.compile(r"^={10,}\s*$")


def strip_review(text):
    """The text without its review block, and whether that block marked a draft."""
    lines = text.splitlines()
    if not lines or not RULE.match(lines[0]):
        return text, False
    for index in range(1, len(lines)):
        if RULE.match(lines[index]):
            block = "\n".join(lines[1:index])
            rest  = "\n".join(lines[index + 1:]).lstrip("\n")
            return rest + "\n", "DRAFT" in block.upper()
    sys.exit("Unclosed review block : nothing copied")


def use_contact(text, name):
    """The text with the contact of the site for every address at itamago.com : no other one is published."""
    others = {found.lower() for found in ADDRESS.findall(text)} - {CONTACT.lower()}
    if others:
        print("  Warning : %s gives %d other address(es) at itamago.com, replaced by %s : correct the text in Ease"
              % (name, len(others), CONTACT))
    return ADDRESS.sub(lambda found: found.group(0) if found.group(0).lower() == CONTACT.lower() else CONTACT, text)


def copy(source, target):
    os.makedirs(os.path.dirname(target), exist_ok=True)
    shutil.copyfile(source, target)
    print("  " + os.path.relpath(target, ROOT))


def copy_text(source, target, drafts):
    with open(source, encoding="utf-8-sig") as file:
        text, is_draft = strip_review(file.read())
    text = use_contact(text, os.path.basename(source))
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "w", encoding="utf-8", newline="\n") as file:
        file.write(text)
    key = os.path.basename(target).rsplit(".", 1)[0]
    drafts[key] = is_draft
    print("  %s%s" % (os.path.relpath(target, ROOT), "  (draft)" if is_draft else ""))
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--ease", default=os.environ.get("EASE_ROOT", DEFAULT_EASE), help="root of the Ease repository")
    args = parser.parse_args()

    folder_package = os.path.join(args.ease, "projects", "Goban", "package")
    if not os.path.isdir(folder_package):
        sys.exit("Ease not found : %s (give --ease)" % folder_package)

    print("Goban texts from " + folder_package)
    drafts  = {}
    written = set()
    for name_source, name_target in DOCS.items():
        written.add(copy_text(os.path.join(folder_package, name_source), os.path.join(FOLDER_OUT, name_target), drafts))
        stem, ext = name_source.rsplit(".", 1)
        for lang in LANGS[1:]:
            path = os.path.join(folder_package, "%s.%s.%s" % (stem, lang, ext))
            if os.path.isfile(path):
                written.add(copy_text(path, os.path.join(FOLDER_OUT, name_target.replace(".en.", ".%s." % lang)), drafts))
    for path in glob.glob(os.path.join(FOLDER_OUT, "*.*.*")):
        if path not in written:
            os.remove(path)
            print("  %s  (removed : no longer in Ease)" % os.path.relpath(path, ROOT))
    with open(os.path.join(FOLDER_OUT, "drafts.json"), "w", encoding="utf-8", newline="\n") as file:
        json.dump(drafts, file, indent=2, sort_keys=True)
        file.write("\n")

    print("Flags")
    for lang in LANGS:
        copy(os.path.join(args.ease, "projects", "Goban", "assets", "flags", "flag-%s.png" % lang),
             os.path.join(ROOT, "assets", "site", "flags", langs.slug(lang) + ".png"))

    packages = sorted(glob.glob(os.path.join(args.ease, "work_dir", "deliverables", "Goban-*", "licenses")), key=os.path.getmtime)
    if not packages:
        print("No package of Goban in work_dir/deliverables : license texts left as they are")
        return
    folder_licenses = packages[-1]
    folder_target   = os.path.join(ROOT, "goban", "licenses")   # served as is : /goban/licenses/<file>
    print("License texts from " + folder_licenses)
    if os.path.isdir(folder_target):
        shutil.rmtree(folder_target)
    for path in sorted(glob.glob(os.path.join(folder_licenses, "*"))):
        if os.path.isfile(path):
            copy(path, os.path.join(folder_target, os.path.basename(path)))


if __name__ == "__main__":
    main()
