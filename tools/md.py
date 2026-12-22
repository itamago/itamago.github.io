"""The small Markdown the texts of Goban use, rendered to HTML, and the plain-text layout of THIRD_PARTY_NOTICES.txt.

Markdown : headings, paragraphs, lists (one level, continuation lines), **bold**, *italic*, `code`, [links](url),
bare http(s) URLs and e-mail addresses. Everything else is escaped text. Only the standard library is used.
"""
import html
import re

RE_HEADING  = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
RE_ITEM_UL  = re.compile(r"^[-*]\s+(.*)$")
RE_ITEM_OL  = re.compile(r"^\d+[.)]\s+(.*)$")
RE_RULE     = re.compile(r"^(-{3,}|\*{3,})\s*$")
RE_CODE     = re.compile(r"`([^`]+)`")
RE_LINK     = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
RE_URL      = re.compile(r"(?<![\w/\"'=])(https?://(?:(?![<>()])[!-~])*(?![<>().,;:!?\"'])[!-~])")    # ASCII only : no space ends an address in Chinese or Japanese
RE_MAIL     = re.compile(r"(?<![\w.:/@])([\w.+-]+@[\w-]+(?:\.[\w-]+)+)")
RE_BOLD     = re.compile(r"\*\*(.+?)\*\*")
RE_ITALIC   = re.compile(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])")


def slugify(text):
    text = re.sub(r"<[^>]+>", "", text).lower()
    text = re.sub(r"[^\w]+", "-", text, flags=re.UNICODE).strip("-")
    return text or "section"


def link_attrs(url):
    """External links leave the site plainly ; no target, no tracking."""
    return ' href="%s"' % html.escape(url, quote=True)


def inline(text, link_file=None, autolink=True):
    """Inline Markdown of one already joined block. link_file(name) maps 'licenses/x' paths to URLs.
    autolink : bare URLs and addresses become links ; never inside the text of a link, which would nest them."""
    slots = []

    def keep(fragment):
        slots.append(fragment)
        return "\x00%d\x00" % (len(slots) - 1)

    text = RE_CODE.sub(lambda m: keep("<code>%s</code>" % html.escape(m.group(1))), text)
    text = RE_LINK.sub(lambda m: keep("<a%s>%s</a>" % (link_attrs(m.group(2)), inline(m.group(1), autolink=False))), text)
    if autolink:
        text = RE_URL.sub(lambda m: keep("<a%s>%s</a>" % (link_attrs(m.group(1)), html.escape(m.group(1)))), text)
        text = RE_MAIL.sub(lambda m: keep("<a%s>%s</a>" % (link_attrs("mailto:" + m.group(1)), html.escape(m.group(1)))), text)
    if link_file and autolink:
        text = re.sub(r"\blicenses/([\w.\-]+\w)", lambda m: keep('<a href="%s">licenses/%s</a>' % (html.escape(link_file(m.group(1)), quote=True), html.escape(m.group(1)))), text)
    text = html.escape(text, quote=False)
    text = RE_BOLD.sub(r"<strong>\1</strong>", text)
    text = RE_ITALIC.sub(r"<em>\1</em>", text)
    return re.sub(r"\x00(\d+)\x00", lambda m: slots[int(m.group(1))], text)


def render(text, heading_offset=0):
    """Markdown to HTML. Returns (html, title) ; title is the text of the first level-1 heading, removed from the body."""
    lines  = text.replace("\r\n", "\n").split("\n")
    out    = []
    title  = None
    para   = []
    items  = []   # current list : [(kind, [lines])]
    kind   = None

    def flush_para():
        if para:
            out.append("<p>%s</p>" % inline(" ".join(s.strip() for s in para)))
            para.clear()

    def flush_list():
        nonlocal kind
        if items:
            tag = "ol" if kind == "ol" else "ul"
            out.append("<%s>%s</%s>" % (tag, "".join("<li>%s</li>" % inline(" ".join(s.strip() for s in item)) for item in items), tag))
            items.clear()
        kind = None

    for line in lines:
        if not line.strip():
            flush_para()
            if items and kind:
                continue    # a blank line inside a list keeps the list ; the next non-item line ends it
            continue
        heading = RE_HEADING.match(line)
        item_ul = RE_ITEM_UL.match(line)
        item_ol = RE_ITEM_OL.match(line)
        if heading:
            flush_para(); flush_list()
            level = len(heading.group(1))
            body  = inline(heading.group(2))
            if level == 1 and title is None:
                title = heading.group(2)
                continue
            level = min(6, level + heading_offset)
            out.append('<h%d id="%s">%s</h%d>' % (level, slugify(heading.group(2)), body, level))
        elif RE_RULE.match(line) and not para:
            flush_list()
            out.append("<hr>")
        elif item_ul or item_ol:
            flush_para()
            new_kind = "ul" if item_ul else "ol"
            if kind and kind != new_kind:
                flush_list()
            kind = new_kind
            items.append([(item_ul or item_ol).group(1)])
        elif items and line.startswith((" ", "\t")):
            items[-1].append(line)
        else:
            flush_list()
            para.append(line)
    flush_para()
    flush_list()
    return "\n".join(out), title


def render_notices(text, link_file):
    """THIRD_PARTY_NOTICES.txt : a title underlined with '=', sections underlined with '-', paragraphs, and entries
    that start with '- ' followed by lines indented by two spaces. Returns (html, title)."""
    lines = text.replace("\r\n", "\n").split("\n")
    out   = []
    title = None
    index = 0
    para  = []
    entry = None

    def flush():
        nonlocal entry
        if para:
            out.append("<p>%s</p>" % inline(" ".join(s.strip() for s in para), link_file))
            para.clear()
        if entry is not None:
            head = inline(entry[0], link_file)
            rest = "".join('<span class="notice-line">%s</span>' % inline(s, link_file) for s in entry[1:])
            out.append('<li><strong class="notice-name">%s</strong>%s</li>' % (head, rest))
            entry = None

    in_list = False
    while index < len(lines):
        line = lines[index]
        under = lines[index + 1] if index + 1 < len(lines) else ""
        if line.strip() and re.match(r"^=+\s*$", under):
            flush()
            title = line.strip()
            index += 2
            continue
        if line.strip() and re.match(r"^-{3,}\s*$", under):
            flush()
            if in_list:
                out.append("</ul>"); in_list = False
            name = line.strip()
            out.append('<h2 class="notices-section" id="%s">%s</h2>' % (slugify(name), html.escape(name)))
            index += 2
            continue
        if line.startswith("- "):
            flush()
            if not in_list:
                out.append('<ul class="notices">'); in_list = True
            entry = [line[2:].strip()]
        elif entry is not None and line.startswith("  ") and line.strip():
            entry.append(line.strip())
        elif not line.strip():
            flush()
        else:
            if entry is not None:
                flush()
            if in_list:
                out.append("</ul>"); in_list = False
            para.append(line)
        index += 1
    flush()
    if in_list:
        out.append("</ul>")
    return "\n".join(out), title
