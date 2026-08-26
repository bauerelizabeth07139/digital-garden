"""Command line entry point for the digital-garden engine."""

import argparse
import sys
from pathlib import Path

from . import __version__, builder

INIT_NOTES = [
    """---
title: Welcome to your digital garden
date: 2026-08-27
maturity: evergreen
tags: [meta, garden]
---

This note is your [[Welcome to your digital garden|garden]]'s front door.

*   Notes start as **seeds** (a raw idea)
*   they grow into **sprouts** (being actively developed)
*   and finally settle into **evergreens** (stable knowledge)

Every note can point at another note with a wiki link like
[[A quiet place to start]] or [[Knowledge graph]] - the engine turns those
links into backlinks and a [[Knowledge graph|visual graph]].

Try editing this note and running `garden build` again.
""",
    """---
title: A quiet place to start
date: 2026-08-27
maturity: sprout
tags: [writing]
---

Writing a little every day beats writing a lot once in a while.  See also
[[Welcome to your digital garden]].
""",
    """---
title: Knowledge graph
date: 2026-08-27
maturity: sprout
tags: [meta]
---

This site generates its own [[Knowledge graph|knowledge graph]] from the
wiki links between notes.  Missing notes you have linked to are shown as
dashed nodes, waiting to be written.

Backlinks (notes that link *to* a note) are listed automatically on every
page.  Connect topics freely and the garden grows itself:
- [[Welcome to your digital garden]]
- [[A quiet place to start]]
""",
    """---
title: An idea I just planted
date: 2026-08-27
maturity: seed
tags: [ideas]
---

This note is intentionally incomplete.  Seeds deserve a place too - every
finished thought started as a rough one.  Someday this might grow into a
proper essay.
""",
]

CFG = """{
  "title": "My Digital Garden",
  "subtitle": "notes growing in public, from seed to evergreen"
}
"""


def _cmd_init(args):
    target = Path(args.dir)
    if target.exists() and any(target.iterdir()):
        raise SystemExit("directory %s is not empty" % target)
    notes = target / "notes"
    notes.mkdir(parents=True, exist_ok=True)
    (target / "garden.json").write_text(CFG, encoding="utf-8")
    for i, content in enumerate(INIT_NOTES, start=1):
        (notes / ("note-%02d.md" % i)).write_text(content, encoding="utf-8")
    print("scaffolded a garden at %s" % target)
    print("  notes/    markdown source notes")
    print("  garden.json  optional site config")
    print("run: garden build -n %s/notes -o output --serve 8000" % target)
    return 0


def _cmd_build(args):
    built = builder.build(args.notes, args.output, args.title, args.subtitle)
    print("built %d notes into %s" % (built, args.output))
    if args.serve:
        _serve(args.output, args.serve)
    return 0


def _serve(output, port):
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
    handler = lambda *a, **k: SimpleHTTPRequestHandler(*a, directory=str(output), **k)
    server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    print("serving %s at http://127.0.0.1:%d/  (Ctrl+C to stop)" % (output, port))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        sys.exit(0)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="garden",
        description=("digital-garden: a zero-dependency static site generator "
                     "for notes with maturity badges and a knowledge graph."),
    )
    parser.add_argument("--version", action="version",
                        version="%%(prog)s %s" % __version__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="scaffold a new garden")
    p_init.add_argument("dir", nargs="?", default="garden")
    p_init.set_defaults(func=_cmd_init)

    p_build = sub.add_parser("build", help="build the static site")
    p_build.add_argument("-n", "--notes", default="garden/notes",
                         help="directory containing markdown notes")
    p_build.add_argument("-o", "--output", default="output",
                         help="output directory")
    p_build.add_argument("--title", help="site title (overrides garden.json)")
    p_build.add_argument("--subtitle", help="site subtitle")
    p_build.add_argument("--serve", type=int, metavar="PORT",
                         help="serve the output after building")
    p_build.set_defaults(func=_cmd_build)

    args = parser.parse_args(argv)
    try:
        args.func(args)
    except SystemExit:
        raise
    except KeyboardInterrupt:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())