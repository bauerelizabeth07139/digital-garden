"""Minimal frontmatter parser.

Only a deliberately small YAML subset is supported, which is enough for the
metadata a garden note needs (``title``, ``date``, ``maturity``, ``tags``):

*   scalar values written as ``key: value``
*   quoted strings (double or single quotes)
*   lists written one item per line after an empty ``key:`` line

Anything else is ignored so that arbitrary hand-written frontmatter never
breaks a build.
"""


def _coerce(value):
    if value in ("true", "True"):
        return True
    if value in ("false", "False"):
        return False
    if value in ("null", "none", "None"):
        return None
    try:
        if value.isdigit():
            return int(value)
    except (AttributeError, ValueError):
        pass
    return value


def parse_frontmatter(text):
    """Split ``text`` into ``(metadata, body)``.

    Returns ``({}, text)`` when no valid ``---`` block is found.
    """
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---", 4)
    if end == -1:
        return {}, text
    block = text[4:end]
    body = text[end + 4:]
    if body.startswith("\n"):
        body = body[1:]

    data = {}
    current_list = None
    for raw in block.splitlines():
        if raw.strip() == "":
            continue
        if ":" not in raw:
            item = raw.strip()
            if current_list is not None and (item.startswith("-") or current_list in data):
                data[current_list].append(item.lstrip("-").strip())
            continue
        key, _, value = raw.partition(":")
        key = key.strip()
        value = value.strip()
        if value == "":
            current_list = key
            data[key] = []
            continue
        if value.startswith("[") and value.endswith("]"):
            items = [v.strip().strip('"').strip("'")
                     for v in value[1:-1].split(",") if v.strip()]
            data[key] = [_coerce(v) for v in items]
            continue
        if value.startswith("{") or value.startswith("["):
            continue
        value = value.strip('"').strip("'")
        data[key] = _coerce(value)
    return data, body