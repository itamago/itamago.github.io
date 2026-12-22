"""Gathers what GitHub Pages publishes : the pages of the site and the files they use, nothing else.

    py -3 tools/publish.py [folder]      # _site/ by default (.gitignore)

The workflow .github/workflows/pages.yml runs it on each push to master and publishes the folder. It starts from the pages
build.py writes, and from the old pages while LEGACY is set ; it takes every file a page names (links, images and their
srcset, styles, scripts, video, the data-* the scripts read), then the files those name in turn (fonts and images of a
style). A file that no page names stays out : the sources (src/, content/goban/drafts.json), the tools, the README, the
.gitignore. Only files of the repository are taken (git ls-files) : never a file git ignores.

A page of the site that names a missing file stops the publication ; for the old pages, it is only reported.

The copies of the pages of the site carry the commit published, in the corner of their footer (span.site-commit, empty
in the repository) : the commit the workflow received, or here the commit checked out, with a + if tracked files were
changed since.
"""
import html
import os
import posixpath
import re
import shutil
import subprocess
import sys
from urllib.parse import unquote, urlsplit

import fonts
import langs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOSTS = ("www.itamago.com", "itamago.com")

# The pages of the site, as build.py writes them
SITE_PAGES = ["index.html", "404.html", "robots.txt", "sitemap.xml"]
SITE_FOLDERS = [langs.slug(lang) + "/" for lang in langs.CODES] + ["goban/"]
# Published with the fonts, which no page names : their licences (OFL) go with them
WITH_FONTS = ["assets/site/fonts/NOTICE.txt"] + ["assets/site/fonts/" + name for name in fonts.LICENSES]

# The old pages (blog, courses of mathematics, the mockup of 2026), with nothing to do with Goban : out of the publication
# since 2026-12-01. True would put them back online at their addresses.
LEGACY = False
LEGACY_PAGES = ["index.xml"]
LEGACY_FOLDERS = ["about/", "categories/", "kung-fu/", "mathematiques/", "mockup/", "page/", "politique/", "post/", "tags/"]

READ = (".html", ".css", ".js", ".xml", ".svg")       # The files whose references are followed
ATTRIBUTE = re.compile(r"""\s([a-zA-Z][a-zA-Z0-9:-]*)\s*=\s*(?:"([^"]*)"|'([^']*)')""")
CSS_URL = re.compile(r"""url\(\s*["']?([^"')]+)["']?\s*\)""")
JS_PATH = re.compile(r"""["'](/[A-Za-z0-9_./-]+\.[A-Za-z0-9]{2,5})(?:\?[^"']*)?["']""")
# The attributes that name a file : a missing one is an error on a page of the site
NAMING = {"href", "src", "srcset", "poster", "data-src", "data-srcset", "data-kaya", "data-kaya-large", "data-ao"}


COMMIT_MARK = re.compile(r'(<span class="site-commit"[^>]*>)(</span>)')


def git(*args):
    return subprocess.run(["git", "-C", ROOT] + list(args), capture_output=True, check=True).stdout


def tracked():
    return set(name.decode("utf-8") for name in git("ls-files", "-z").split(b"\0") if name)


def commit():
    """The commit published, in short."""
    if os.environ.get("GITHUB_SHA"):
        return os.environ["GITHUB_SHA"][:7]
    changed = git("status", "--porcelain", "--untracked-files=no").strip()
    return git("rev-parse", "--short=7", "HEAD").decode().strip() + ("+" if changed else "")


def candidates(name, value):
    """The addresses an attribute holds : one, or each entry of a srcset."""
    value = html.unescape(value).strip()
    if name.endswith("srcset"):
        return [part.strip().split()[0] for part in value.split(",") if part.strip()]
    return [value]


def resolve(base, ref, files):
    """The file of the repository an address names, from the file base ; None for another site or an anchor. Raises
    KeyError for an address of this site that names no file. The paths are the ones of the web, the same on Windows and
    on the Linux of the workflow : a backslash is no separator."""
    ref = ref.replace("\\/", "/")     # A slash escaped in a string of a script : '<script src="\/js\/vendor\/jquery.js">'
    if not ref or ref.startswith(("#", "mailto:", "tel:", "data:", "javascript:", "about:")):
        return None
    url = urlsplit(ref)
    if url.scheme or url.netloc:
        if url.scheme not in ("http", "https", "") or url.netloc not in HOSTS:
            return None
    path = unquote(url.path)
    if not path:
        return None
    if not path.startswith("/"):
        path = "/" + posixpath.join(posixpath.dirname(base), path)
    path = posixpath.normpath(path.lstrip("/") or ".")
    for name in (path, path + "/index.html") if path != "." else ("index.html",):
        if name in files:
            return name
    raise KeyError(path)


def references(name, text):
    """(attribute or kind, address) for every address the file names."""
    if name.endswith((".html", ".svg", ".xml")):
        for m in ATTRIBUTE.finditer(text):
            attribute = m.group(1).lower()
            for ref in candidates(attribute, m.group(2) if m.group(2) is not None else m.group(3)):
                yield attribute, ref
    for m in CSS_URL.finditer(text):
        yield "url()", m.group(1)
    if name.endswith((".js", ".html")):
        for m in JS_PATH.finditer(text):
            yield "script", m.group(1)


def gather(starts, files):
    """The files reached from starts, and the missing ones as (file, address)."""
    seen, missing, todo = set(), [], list(starts)
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        seen.add(name)
        if not name.endswith(READ):
            continue
        text = open(os.path.join(ROOT, name), encoding="utf-8", errors="replace").read()
        for kind, ref in references(name, text):
            try:
                target = resolve(name, ref, files)
            except KeyError:
                # Only an attribute that names a file counts, or a full address of this site (og:image, canonical) : a
                # word or a sentence in another attribute is no address
                if kind in NAMING or kind == "url()" or urlsplit(ref).netloc in HOSTS:
                    missing.append((name, ref))
                continue
            if target and target not in seen:
                todo.append(target)
    return seen, missing


def pages(files, names, folders, kinds=(".html",)):
    return [f for f in files if f in names or (f.startswith(tuple(folders)) and f.endswith(kinds))]


def main():
    sys.stdout.reconfigure(errors="backslashreplace")   # A console in cp1252 must not stop the publication on a Chinese or Japanese text
    out = os.path.abspath(os.path.join(ROOT, sys.argv[1] if len(sys.argv) > 1 else "_site"))
    files = tracked()
    # The folder is emptied first : never the repository, nor a folder that holds files of it
    inside = os.path.relpath(out, ROOT).replace("\\", "/") + "/"
    if out == ROOT or ROOT.startswith(out + os.sep) or any(f.startswith(inside) for f in files):
        sys.exit("Refused : %s holds files of the repository" % out)

    site, missing = gather(pages(files, SITE_PAGES, SITE_FOLDERS) + WITH_FONTS, files)
    if missing:
        for name, ref in missing:
            print("Missing : %s names %s" % (name, ref))
        sys.exit("Publication stopped : %d missing files" % len(missing))
    published = set(site)
    if LEGACY:
        old, old_missing = gather(pages(files, LEGACY_PAGES, LEGACY_FOLDERS, (".html", ".xml")), files)   # With their RSS feeds
        published |= old
        if old_missing:
            print("Old pages : %d addresses name no file (published as they are)" % len(old_missing))

    if os.path.isdir(out):
        shutil.rmtree(out)
    size, stamp, stamped = 0, commit(), 0
    for name in sorted(published):
        target = os.path.join(out, name)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        if name in site and name.endswith(".html"):
            with open(os.path.join(ROOT, name), encoding="utf-8", newline="") as file:
                text, n = COMMIT_MARK.subn(r"\g<1>%s\g<2>" % stamp, file.read())
            with open(target, "w", encoding="utf-8", newline="") as file:
                file.write(text)
            stamped += n
        else:
            shutil.copyfile(os.path.join(ROOT, name), target)
        size += os.path.getsize(target)
    print("Commit %s written in the footer of %d pages" % (stamp, stamped))

    left = sorted(files - published)
    print("%d files published into %s (%.1f MB), %d of the site%s"
          % (len(published), os.path.relpath(out, ROOT), size / 1e6, len(site), ", the rest old pages" if LEGACY else ""))
    print("%d files of the repository left out :" % len(left))
    groups = {}
    for name in left:
        top = name.split("/")[0] + ("/" if "/" in name else "")
        groups.setdefault(top, []).append(name)
    for top in sorted(groups):
        print("  %-14s %s" % (top, len(groups[top]) if len(groups[top]) > 3 else ", ".join(groups[top])))


if __name__ == "__main__":
    main()
