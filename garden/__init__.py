"""digital-garden: a zero-dependency static site generator for notes.

Notes are plain Markdown files with a small frontmatter block.  Each note
carries a *maturity* level (seed -> sprout -> evergreen) and may reference
other notes with ``[[wiki links]]``.  The engine renders responsive static
HTML, lists backlinks per note, and generates an interactive knowledge graph.
"""

__version__ = "0.1.0"

from .cli import main

__all__ = ["main", "__version__"]