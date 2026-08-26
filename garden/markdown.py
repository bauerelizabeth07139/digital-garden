"""A small, dependency-free Markdown -> HTML renderer.

Supported blocks: headings, paragraphs, unordered/ordered lists, blockquotes,
fenced code blocks, horizontal rules.  Supported inline spans: bold, italic,
strikethrough, inline code, images, links and digital-garden ``[[wiki links]]``
(with optional ``[[Title|label]]`` labels).

Wiki links are resolved lazily through an optional callback::

    def resolver(title):
        return "other-note.html" if exists else None
"""

import html as _html
import re

_CODE_STASH = "__GARDEN_CODE_%d__"
_FENCE_RE = re.compile(r"^```([\w+-]*)\s*$")
_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
_HR_SET = {"---", "***", "___"}
_LIST_RE = re.compile(r"^(\s*)([-*+]|\d+\.)\s+(.*)$")

_INLINE_CODE_RE = re.compile(r"`([^`]+)`")
_PLACEHOLDER_RE = re.compile(r"__GARDEN_CODE_(\d+)__")
_WIKI_RE = re.compile(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]")
_IMG_RE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")
_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
_BOLD_RE = re.compile(r"(\*\*|__)(.+?)\1")
_ITALIC_RE = re.compile(r"(?<!\*)\*([^\s*][^*]*)\*(?!\*)|(?<!_)_([^\s_][^_]*)_(?!_)")
_STRIKE_RE = re.compile(r"~~(.+?)~~")


def _esc(text):
    return _html.escape(text, quote=True)


def _inline(text, wiki_resolver=None):
    text = _esc(text)
    stash = []

    def stash_code(match):
        stash.append("<code>%s</code>" % match.group(1))
        return _CODE_STASH % (len(stash) - 1)

    text = _INLINE_CODE_RE.sub(stash_code, text)

    if wiki_resolver is not None:

        def wiki_link(match):
            title = match.group(1).strip()
            label = (match.group(2) or title).strip()
            target = wiki_resolver(title)
            if target is None:
                return '<span class="missing" title="%s">%s</span>' % (
                    _esc(title), _esc(label))
            return '<a href="./%s.html">%s</a>' % (_esc(target), _esc(label))

        text = _WIKI_RE.sub(wiki_link, text)

    text = _IMG_RE.sub(
        lambda m: '<img src="%s" alt="%s" loading="lazy">'
        % (_esc(m.group(2)), _esc(m.group(1))), text)
    text = _LINK_RE.sub(
        lambda m: '<a href="%s">%s</a>' % (_esc(m.group(2)), _esc(m.group(1))),
        text)
    text = _BOLD_RE.sub(lambda m: "<strong>%s</strong>" % m.group(2), text)
    text = _ITALIC_RE.sub(
        lambda m: "<em>%s</em>" % (m.group(1) or m.group(2)), text)
    text = _STRIKE_RE.sub(lambda m: "<del>%s</del>" % m.group(1), text)
    text = _PLACEHOLDER_RE.sub(lambda m: stash[int(m.group(1))], text)
    return text


def _parse_list(lines, start):
    html = []
    current_tag = None
    i = start
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            break
        match = _LIST_RE.match(line)
        if match is None:
            break
        marker = match.group(2)
        content = match.group(3)
        tag = "ol" if marker[0].isdigit() else "ul"
        if current_tag is None:
            current_tag = tag
            html.append("<%s>" % tag)
        elif current_tag != tag:
            html.append("</%s>" % current_tag)
            current_tag = tag
            html.append("<%s>" % tag)
        html.append("<li>%s</li>" % _inline(content))
        i += 1
    if current_tag is not None:
        html.append("</%s>" % current_tag)
    return "".join(html), i


def find_wiki_links(source):
    """Return the titles referenced by ``[[wiki links]]`` in ``source``."""
    return [m.group(1).strip()
            for m in _WIKI_RE.finditer(source)]


def markdown_to_html(source, wiki_resolver=None):
    """Render a Markdown string to an HTML fragment."""
    lines = source.splitlines()
    out = []
    i = 0
    pending_paragraph = []

    def flush_paragraph():
        nonlocal pending_paragraph
        if pending_paragraph:
            joined = "<br>\n".join(_inline(line, wiki_resolver)
                                   for line in pending_paragraph)
            out.append("<p>%s</p>" % joined)
            pending_paragraph = []

    while i < len(lines):
        raw = lines[i]
        stripped = raw.strip()

        fence = _FENCE_RE.match(stripped)
        if fence:
            flush_paragraph()
            j = i + 1
            buf = []
            while j < len(lines) and not _FENCE_RE.match(lines[j].strip()):
                buf.append(lines[j])
                j += 1
            out.append("<pre><code>%s</code></pre>" % _esc("\n".join(buf)))
            i = j + 1
            continue

        if not stripped:
            flush_paragraph()
            i += 1
            continue

        heading = _HEADING_RE.match(stripped)
        if heading:
            flush_paragraph()
            level = len(heading.group(1))
            out.append("<h%d>%s</h%d>" % (level, _inline(heading.group(2)),
                                          level))
            i += 1
            continue

        if stripped in _HR_SET:
            flush_paragraph()
            out.append("<hr>")
            i += 1
            continue

        if stripped.startswith(">"):
            flush_paragraph()
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append("<blockquote>%s</blockquote>"
                       % "<br>".join(_inline(b, wiki_resolver) for b in buf))
            continue

        if _LIST_RE.match(raw):
            flush_paragraph()
            list_html, i = _parse_list(lines, i)
            out.append(list_html)
            continue

        pending_paragraph.append(raw)
        i += 1

    flush_paragraph()
    return "\n".join(out)