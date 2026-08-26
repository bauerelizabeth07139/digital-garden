"""Default stylesheet emitted into the built site."""

CSS = """\
:root {
  --bg: #fbfaf7;
  --ink: #1f2937;
  --muted: #6b7280;
  --line: #e5e7eb;
  --accent: #0f766e;
  --card: #ffffff;
  --code-bg: #f3f4f6;
  --radius: 10px;
}

* { box-sizing: border-box; }

html { scroll-behavior: smooth; }

body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto,
               "Helvetica Neue", Arial, "PingFang SC", "Microsoft YaHei", sans-serif;
  background: var(--bg);
  color: var(--ink);
  line-height: 1.7;
}

a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }

.topnav {
  display: flex; justify-content: space-between; align-items: center;
  padding: 14px 28px; background: var(--card);
  border-bottom: 1px solid var(--line); position: sticky; top: 0;
}
.brand { font-weight: 800; font-size: 1.05rem; color: var(--ink); }
.navlinks a { margin-left: 18px; color: var(--muted); }
.navlinks a:hover { color: var(--accent); text-decoration: none; }

main { max-width: 860px; margin: 0 auto; padding: 32px 28px 80px; }

.index-head h1 { font-size: 2rem; margin: 8px 0 4px; }
.subtitle { color: var(--muted); margin: 0 0 6px; }
.stats { color: var(--muted); font-size: .9rem; margin: 8px 0 0; }

.group { margin-top: 34px; }
.group h2 {
  display: flex; align-items: center; gap: 10px; font-size: 1.05rem;
  margin: 0 0 14px; font-weight: 700;
}
.group h2 .dot { width: 12px; height: 12px; border-radius: 50%; display: inline-block; }
.group h2 .count {
  background: var(--code-bg); border-radius: 999px; padding: 1px 10px;
  font-size: .8rem; color: var(--muted); font-weight: 600;
}

.cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 14px; }
.card {
  display: flex; flex-direction: column; gap: 6px;
  background: var(--card); border: 1px solid var(--line);
  border-radius: var(--radius); padding: 14px 16px;
  color: var(--ink); transition: transform .12s ease, box-shadow .12s ease, border-color .12s ease;
}
.card:hover { transform: translateY(-2px); box-shadow: 0 6px 18px rgba(0,0,0,.06); border-color: var(--accent); text-decoration: none; }
.card-title { font-weight: 700; }
.card-excerpt { color: var(--muted); font-size: .86rem; }
.card-meta { display: flex; align-items: center; gap: 8px; font-size: .8rem; color: var(--muted); flex-wrap: wrap; }
.hint { color: var(--muted); font-size: .8rem; }

.note-title { font-size: 2rem; margin: 6px 0 10px; }
.meta { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 26px; }
.date { color: var(--muted); font-size: .88rem; }

.badge {
  --mat: #b45309;
  display: inline-flex; align-items: center;
  background: rgba(180, 83, 9, .12);
  background: color-mix(in srgb, var(--mat) 12%, white);
  color: var(--mat); border: 1px solid color-mix(in srgb, var(--mat) 35%, white);
  border-radius: 999px; padding: 2px 11px; font-size: .76rem; font-weight: 700;
  text-transform: uppercase; letter-spacing: .03em;
}
.mat-seed { --mat: #b45309; }
.mat-sprout { --mat: #16a34a; }
.mat-evergreen { --mat: #0f766e; }

.tags { display: inline-flex; gap: 6px; flex-wrap: wrap; }
.tag {
  background: var(--code-bg); color: var(--muted); border-radius: 6px;
  padding: 1px 8px; font-size: .76rem;
}

article { font-size: 1.02rem; }
article h2 { font-size: 1.4rem; margin: 30px 0 10px; }
article h3 { font-size: 1.18rem; margin: 24px 0 8px; }
article code {
  background: var(--code-bg); border-radius: 5px;
  padding: .1em .35em; font-size: .9em;
  font-family: ui-monospace, SFMono-Regular, Consolas, "Cascadia Mono", monospace;
}
article pre {
  background: #111827; color: #e5e7eb; border-radius: var(--radius);
  padding: 14px 18px; overflow-x: auto;
}
article pre code { background: transparent; color: inherit; padding: 0; }
article img { max-width: 100%; border-radius: var(--radius); }
article blockquote {
  margin: 0; border-left: 3px solid var(--accent);
  padding: 2px 0 2px 16px; color: var(--muted);
}
.missing { color: #9ca3af; text-decoration: underline dashed; cursor: not-allowed; }

.backlinks { margin-top: 46px; border-top: 1px solid var(--line); padding-top: 18px; }
.backlinks h2 { font-size: 1.05rem; margin: 0 0 12px; }
.backlinks ul { margin: 0; padding-left: 20px; }
.backlinks.none p { margin: 0; }

.graph-page .legend { display: flex; gap: 14px; flex-wrap: wrap; margin: 14px 0; }
.legend-item { color: var(--muted); font-size: .82rem; display: inline-flex; align-items: center; gap: 6px; }
.legend-item i { width: 11px; height: 11px; border-radius: 50%; display: inline-block; }
.legend-item.ghost i { border: 1.5px dashed #94a3b8; background: transparent; }

#garden-filter {
  width: 100%; max-width: 360px; padding: 9px 14px; margin: 4px 0 14px;
  border: 1px solid var(--line); border-radius: 8px; font-size: .9rem;
  outline: none; background: var(--card);
}
#garden-filter:focus { border-color: var(--accent); }

.graph { background: var(--card); border: 1px solid var(--line); border-radius: 12px; overflow: hidden; }
.graph svg { display: block; width: 100%; height: auto; }
.node-label { font-size: 11px; fill: #374151; pointer-events: none; }
g.ghost circle { stroke-dasharray: 3 2; }
g.dimmed { opacity: .12; }
g.lit circle { stroke: #f59e0b; stroke-width: 3; }

.site-footer {
  text-align: center; color: var(--muted); font-size: .8rem;
  padding: 26px; border-top: 1px solid var(--line);
}

@media (max-width: 560px) {
  main { padding: 20px 16px 60px; }
  .cards { grid-template-columns: 1fr; }
}
"""