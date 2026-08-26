"""Note maturity levels.

A digital garden is not a flat blog: thoughts grow over time.  Every note
carries a maturity level that the engine surfaces through badges, ordering on
the index page and node styling in the knowledge graph.

Levels, from raw idea to settled knowledge::

    seed      --  raw idea, just planted
    sprout    --  growing, being actively developed
    evergreen --  stable and well-connected knowledge
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class MaturityLevel:
    key: str
    label: str
    color: str
    order: int
    css_class: str


LEVELS = [
    MaturityLevel("seed", "Seed - 幼苗", "#b45309", 0, "mat-seed"),
    MaturityLevel("sprout", "Sprout - 成长", "#16a34a", 1, "mat-sprout"),
    MaturityLevel("evergreen", "Evergreen - 常青", "#0f766e", 2, "mat-evergreen"),
]

LEVELS_BY_KEY = {level.key: level for level in LEVELS}
DEFAULT = "seed"


def get(level_key):
    """Return the ``MaturityLevel`` for ``level_key`` falling back to seed."""
    return LEVELS_BY_KEY.get((level_key or "").strip().lower(), LEVELS_BY_KEY[DEFAULT])


def sorted_keys():
    """Return maturity keys ordered from youngest to most mature."""
    return [level.key for level in sorted(LEVELS, key=lambda lv: lv.order)]


def badge(level_key):
    """Render an inline HTML badge for a maturity level."""
    level = get(level_key)
    return ('<span class="badge %s" style="--mat:%s">%s</span>'
            % (level.css_class, level.color, level.label))