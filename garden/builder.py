"""Site builder: reads notes, renders pages and writes a static site."""

import re
from dataclasses import dataclass, field
from pathlib import Path

from . import assets, frontmatter, graph, markdown, maturity, templates


def slugify(name):
    """Turn an arbitrary note title/stem into a URL-safe slug."""
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower())
    slug = slug.strip("-")
    return slug or "note"


@dataclass
class Note:
    filename: str
    slug: str
    title: str
    date: str
    maturity: str
    tags: list
    body: str
    html: str = ""
    target_slugs: list = field(default_factory=list)
    unresolved: list = field(default_factory=list)
    backlinks: list = field(default_factory=list)


def _tags(front):
    tags = front.get("tags", []) or []
    if isinstance(tags, str):
        tags = [t.strip() for t in tags.split(",") if t.strip()]
    return [str(t) for t in tags]


def load_notes(notes_dir):
    """Read every ``*.md`` file in ``notes_dir`` into a ``Note``."""
    notes_dir = Path(notes_dir)
    if not notes_dir.is_dir():
        raise SystemExit("notes directory not found: %s" % notes_dir)
    notes = []
    seen_slugs = {}
    for path in sorted(notes_dir.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        front, body = frontmatter.parse_frontmatter(text)
        title = str(front.get("title") or path.stem).strip()
        date = str(front.get("date") or "").strip()
        mkey = str(front.get("maturity") or maturity.DEFAULT)
        note = Note(
            filename=path.name,
            slug=slugify(path.stem),
            title=title,
            date=date,
            maturity=mkey,
            tags=_tags(front),
            body=body,
        )
        if note.slug in seen_slugs:
            raise SystemExit("duplicate note slug %r from %r" % (note.slug, path))
        seen_slugs[note.slug] = path
        notes.append(note)
    return notes


def _index_notes(notes):
    by_title = {}
    by_slug = {}
    for note in notes:
        by_title[note.title.lower()] = note
        by_slug[note.slug.lower()] = note
        by_slug[note.filename[:-3].lower()] = note
    return by_title, by_slug


def _resolver(note, by_title, by_slug):
    def resolve(title):
        key = title.strip().lower()
        if key in by_title:
            note.target_slugs.append(by_title[key].slug)
            return by_title[key].slug
        if key in by_slug:
            note.target_slugs.append(by_slug[key].slug)
            return by_slug[key].slug
        note.unresolved.append(title.strip())
        return None
    return resolve


def _link_notes(notes):
    by_title, by_slug = _index_notes(notes)
    for note in notes:
        links = markdown.find_wiki_links(note.body)
        note.html = markdown.markdown_to_html(
            note.body, _resolver(note, by_title, by_slug))
    return notes


def _compute_backlinks(notes):
    incoming = {note.slug: [] for note in notes}
    for note in notes:
        for slug in set(note.target_slugs):
            incoming.setdefault(slug, []).append(note)
    for note in notes:
        note.backlinks = incoming.get(note.slug, [])
    return notes


def excerpt(note, limit=220):
    """Plain-text excerpt of a note body, no markup."""
    plain = re.sub(r"<[^>]+>", " ", note.html)
    plain = re.sub(r"\s+", " ", plain).strip()
    if len(plain) > limit:
        plain = plain[: limit - 1].rstrip() + "…"
    return plain


def build(notes_dir, output_dir, title=None, subtitle=None):
    """Build a static site from ``notes_dir`` into ``output_dir``.

    ``title``/``subtitle`` may come from the CLI or from a ``garden.json``
    config file placed next to the notes directory.
    """
    notes_dir = Path(notes_dir)
    config = {}
    config_path = notes_dir / "garden.json"
    if config_path.is_file():
        import json
        config = json.loads(config_path.read_text(encoding="utf-8"))

    site_title = title or config.get("title") or "My Digital Garden"
    site_subtitle = (subtitle or config.get("subtitle")
                     or "notes growing from seed to evergreen")

    notes = load_notes(notes_dir)
    if not notes:
        raise SystemExit("no notes found in %s" % notes_dir)
    notes = _link_notes(notes)
    notes = _compute_backlinks(notes)

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "style.css").write_text(assets.CSS, encoding="utf-8")

    for note in notes:
        (output_dir / (note.slug + ".html")).write_text(
            templates.note_page(note, site_title), encoding="utf-8")

    (output_dir / "index.html").write_text(
        templates.index_page(notes, site_title, site_subtitle),
        encoding="utf-8")

    graph_data = graph.build_graph(notes)
    (output_dir / "graph.json").write_text(
        __import__("json").dumps(graph_data, ensure_ascii=False, indent=2),
        encoding="utf-8")
    (output_dir / "graph.html").write_text(
        templates.graph_page(graph_data, site_title), encoding="utf-8")

    return len(notes)