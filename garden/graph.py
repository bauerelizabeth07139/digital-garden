"""Knowledge graph construction from note connectivity.

The knowledge graph is a directed graph whose edges are ``[[wiki links]]``.
Node size reflects connectivity (outgoing + incoming links); colour reflects
maturity.  Notes that are referenced but do not exist yet appear as *missing*
nodes, an explicit signal of what the garden wants to grow next.
"""

import json


def build_graph(notes):
    """Build ``{nodes, edges}`` data from a list of ``Note`` objects."""
    by_slug = {note.slug: note for note in notes}
    incoming = {note.slug: 0 for note in notes}
    seen = set()
    edges = []
    for note in notes:
        for slug in set(note.target_slugs):
            if slug not in by_slug or slug == note.slug:
                continue
            incoming[slug] = incoming.get(slug, 0) + 1
            edge = (note.slug, slug)
            if edge not in seen:
                seen.add(edge)
                edges.append({"source": note.slug, "target": slug})

    nodes = []
    for note in notes:
        nodes.append({
            "id": note.slug,
            "label": note.title,
            "maturity": note.maturity,
            "degree": len(set(note.target_slugs)) + incoming.get(note.slug, 0),
            "date": note.date,
        })

    missing = set()
    for note in notes:
        missing.update(note.unresolved)
    for title in sorted(missing):
        nodes.append({
            "id": "missing:" + title,
            "label": title,
            "maturity": "missing",
            "degree": 1,
            "date": None,
        })

    return {"nodes": nodes, "edges": edges}


def dump_graph(notes, stream):
    """Write the knowledge graph to ``stream`` as pretty-printed JSON."""
    json.dump(build_graph(notes), stream, ensure_ascii=False, indent=2)