"""HTML page templates for the generated static site."""

import html as _html
import json

from . import maturity


def esc(text):
    return _html.escape(str(text), quote=True)


def _head(title, site_title):
    return """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s · %s</title>
<link rel="stylesheet" href="./style.css">
</head>
<body>
<nav class="topnav">
  <a class="brand" href="./index.html">%s</a>
  <span class="navlinks">
    <a href="./index.html">Notes</a>
    <a href="./graph.html">Graph</a>
  </span>
</nav>
""" % (esc(title), esc(site_title), esc(site_title))


def _tail():
    return """
<footer class="site-footer">grown with the digital-garden engine</footer>
</body>
</html>
"""


def note_page(note, site_title):
    badge = maturity.badge(note.maturity)
    if note.backlinks:
        items = "\n".join(
            '<li><a href="./%s.html">%s</a></li>' % (bl.slug, esc(bl.title))
            for bl in sorted(note.backlinks, key=lambda n: n.slug))
        backlinks = ('<section class="backlinks"><h2>Linking here</h2>'
                     '<ul>%s</ul></section>' % items)
    else:
        backlinks = ('<section class="backlinks none"><h2>Linking here</h2>'
                     '<p class="hint">No notes link here yet. Plant a '
                     '[[wiki link]] from another note.</p></section>')

    if note.tags:
        tags_html = '<span class="tags">%s</span>' % "".join(
            '<span class="tag">%s</span>' % esc(t) for t in note.tags)
    else:
        tags_html = ""

    meta = "".join((
        '<span class="badge %s" style="--mat:%s">%s</span>'
        % (maturity.get(note.maturity).css_class,
           maturity.get(note.maturity).color,
           maturity.get(note.maturity).label),
        '<span class="date">%s</span>' % esc(note.date) if note.date else "",
        tags_html,
    ))

    return (_head(note.title, site_title) +
            '<main class="note">'
            '<h1 class="note-title">%s</h1>' % esc(note.title) +
            '<div class="meta">%s</div>' % meta +
            '<article>%s</article>' % note.html +
            backlinks +
            '</main>' + _tail())


def index_page(notes, site_title, site_subtitle):
    note_count = len(notes)
    edge_count = sum(len(set(n.target_slugs)) for n in notes)
    alone = [n for n in notes if not n.backlinks]
    by_level = {}
    for key in maturity.sorted_keys():
        by_level[key] = [n for n in notes if n.maturity == key]
    other = [n for n in notes if n.maturity not in by_level]
    if other:
        by_level[maturity.DEFAULT].extend(other)

    sections = []
    for key in maturity.sorted_keys():
        level = maturity.get(key)
        group = by_level.get(key, [])
        if not group:
            continue
        cards = []
        for note in sorted(group, key=lambda n: (n.date, n.title), reverse=True):
            unlinked = ' <span class="hint">unlinked</span>' if not note.backlinks else ""
            cards.append(
                '<a class="card" href="./%s">'
                '<span class="card-title">%s%s</span>'
                '<span class="card-excerpt">%s</span>'
                '<span class="card-meta">%s%s</span>'
                '</a>'
                % (note.slug, esc(note.title), unlinked,
                   esc(_excerpt(note)), esc(note.date),
                   maturity.badge(note.maturity)))
        sections.append(
            '<section class="group">'
            '<h2><span class="dot" style="background:%s"></span>%s'
            '<span class="count">%d</span></h2>'
            '<div class="cards">%s</div></section>'
            % (level.color, esc(level.label), len(group), "\n".join(cards)))

    orphans = ("<p class='hint'>%d note%s have no backlinks yet</p>" % (
        len(alone), "s" if len(alone) != 1 else "")) if alone else ""

    return (_head(site_title, site_title) +
            '<main class="index">'
            '<header class="index-head">'
            '<h1>%s</h1>' % esc(site_title) +
            '<p class="subtitle">%s</p>' % esc(site_subtitle) +
            '<p class="stats">%d notes · %d wiki-links · %s</p>'
            % (note_count, edge_count, orphans) +
            '</header>' +
            "\n".join(sections) +
            '</main>' + _tail())


def _excerpt(note, limit=160):
    import html as _h
    import re
    plain = re.sub(r"<[^>]+>", " ", note.html)
    plain = _h.unescape(plain)
    plain = re.sub(r"\s+", " ", plain).strip()
    if len(plain) > limit:
        plain = plain[: limit - 1].rstrip() + "..."
    return plain


GRAPH_JS = """
(function () {
  var DATA = window.GARDEN_DATA;
  var container = document.getElementById("graph");
  var W = 980, H = 660;
  var NS = "http://www.w3.org/2000/svg";
  var svg = document.createElementNS(NS, "svg");
  svg.setAttribute("viewBox", "0 0 " + W + " " + H);
  container.appendChild(svg);
  var gEdge = document.createElementNS(NS, "g");
  var gNode = document.createElementNS(NS, "g");
  svg.appendChild(gEdge); svg.appendChild(gNode);

  var MAT = { seed: "#b45309", sprout: "#16a34a",
              evergreen: "#0f766e", missing: "#94a3b8" };

  var nodes = DATA.nodes.map(function (n) {
    var group = document.createElementNS(NS, "g");
    group.setAttribute("data-nid", n.id);
    var r = n.maturity === "missing" ? 5 : 7 + Math.min(n.degree, 10) * 2;
    var circle = document.createElementNS(NS, "circle");
    circle.setAttribute("r", r);
    circle.setAttribute("fill", MAT[n.maturity] || "#94a3b8");
    circle.setAttribute("stroke", "#ffffff");
    circle.setAttribute("stroke-width", "2");
    var tip = document.createElementNS(NS, "title");
    tip.textContent = n.maturity === "missing"
        ? n.label + " (does not exist yet)"
        : n.label + " [" + n.maturity + "]";
    group.appendChild(tip); group.appendChild(circle);
    if (n.maturity !== "missing") {
      var a = document.createElementNS(NS, "a");
      a.setAttribute("href", "./" + n.id + ".html");
      a.appendChild(group);
      gNode.appendChild(a);
    } else {
      group.classList.add("ghost");
      gNode.appendChild(group);
    }
    var text = document.createElementNS(NS, "text");
    text.setAttribute("y", r + 16);
    text.setAttribute("text-anchor", "middle");
    text.setAttribute("class", "node-label");
    text.textContent = n.label.length > 18 ? n.label.slice(0, 17) + "..." : n.label;
    group.appendChild(text);
    return { id: n.id, label: n.label, maturity: n.maturity, degree: n.degree,
             r: r, x: Math.random() * W, y: Math.random() * H,
             vx: 0, vy: 0, group: group, circle: circle, text: text, hit: false };
  });
  var byId = {};
  nodes.forEach(function (n) { byId[n.id] = n; });
  var edges = [];
  DATA.edges.forEach(function (e) {
    var a = byId[e.source], b = byId[e.target];
    if (a && b) {
      var line = document.createElementNS(NS, "line");
      line.setAttribute("stroke", "#d4dff0");
      line.setAttribute("stroke-width", 1.2);
      gEdge.appendChild(line);
      edges.push({ a: a, b: b, line: line });
    }
  });

  var K = 3600, REST = 70, KS = 0.01, GRAV = 0.02, DAMP = 0.85;
  var dragNode = null, dx0 = 0, dy0 = 0;

  function step() {
    var i, j;
    for (i = 0; i < nodes.length; i++) {
      var a = nodes[i];
      a.vx -= (a.x - W / 2) * GRAV;
      a.vy -= (a.y - H / 2) * GRAV;
      for (j = i + 1; j < nodes.length; j++) {
        var b = nodes[j];
        var dx = b.x - a.x, dy = b.y - a.y;
        var d = Math.sqrt(dx * dx + dy * dy) || 0.001;
        var f = K / (d * d);
        var ux = dx / d * f, uy = dy / d * f;
        a.vx -= ux; a.vy -= uy; b.vx += ux; b.vy += uy;
      }
    }
    for (i = 0; i < edges.length; i++) {
      var e = edges[i];
      var dx = e.b.x - e.a.x, dy = e.b.y - e.a.y;
      var d = Math.sqrt(dx * dx + dy * dy) || 0.001;
      var f = (d - REST) * KS;
      e.a.vx += dx / d * f; e.a.vy += dy / d * f;
      e.b.vx -= dx / d * f; e.b.vy -= dy / d * f;
    }
    for (i = 0; i < nodes.length; i++) {
      var n = nodes[i];
      n.vx *= DAMP; n.vy *= DAMP;
      n.x += n.vx; n.y += n.vy;
      var pad = n.r + 22;
      if (n.x < pad) n.x = pad;
      if (n.x > W - pad) n.x = W - pad;
      if (n.y < pad) n.y = pad;
      if (n.y > H - pad) n.y = H - pad;
    }
    draw();
  }

  function draw() {
    for (var i = 0; i < edges.length; i++) {
      edges[i].line.setAttribute("x1", edges[i].a.x);
      edges[i].line.setAttribute("y1", edges[i].a.y);
      edges[i].line.setAttribute("x2", edges[i].b.x);
      edges[i].line.setAttribute("y2", edges[i].b.y);
    }
    for (var j = 0; j < nodes.length; j++) {
      var n = nodes[j];
      n.group.setAttribute("transform",
          "translate(" + n.x + "," + n.y + ")");
      n.group.classList.toggle("dimmed", queryHit && !n.hit);
      n.group.classList.toggle("lit", queryHit && n.hit);
    }
  }

  function nodeFromEvent(ev) {
    var t = ev.target;
    while (t && t !== svg) {
      if (t.getAttribute && t.getAttribute("data-nid")) {
        return byId[t.getAttribute("data-nid")];
      }
      t = t.parentNode;
    }
    return null;
  }

  svg.addEventListener("mousedown", function (ev) {
    var n = nodeFromEvent(ev);
    if (!n) return;
    dragNode = n;
    dx0 = ev.clientX - n.x; dy0 = ev.clientY - n.y;
  });
  window.addEventListener("mousemove", function (ev) {
    if (dragNode) {
      dragNode.x = ev.clientX - dx0;
      dragNode.y = ev.clientY - dy0;
    }
  });
  window.addEventListener("mouseup", function () { dragNode = null; });

  var queryHit = false;
  var q = document.getElementById("garden-filter");
  q.addEventListener("input", function () {
    var needle = q.value.trim().toLowerCase();
    queryHit = needle.length > 0;
    if (queryHit) {
      nodes.forEach(function (n) {
        n.hit = n.label.toLowerCase().indexOf(needle) !== -1;
      });
    }
  });

  function frame() { step(); requestAnimationFrame(frame); }
  requestAnimationFrame(frame);
})();
"""


def graph_page(graph_data, site_title):
    legend = "".join(
        '<span class="legend-item"><i style="background:%s"></i>%s</span>'
        % (level.color, esc(level.label))
        for level in maturity.LEVELS)
    legend += ('<span class="legend-item ghost"><i style="background:#94a3b8"></i>'
               'missing (linked but not written)</span>')

    return (_head("Knowledge Graph", site_title) +
            '<main class="graph-page">'
            '<h1>Knowledge Graph</h1>'
            '<p class="subtitle">Nodes are notes, edges are [[wiki links]]. '
            'Drag to rearrange, type to filter.</p>'
            '<div class="legend">%s</div>' % legend +
            '<input id="garden-filter" placeholder="filter nodes..." autocomplete="off">'
            '<div id="graph" class="graph"></div>'
            '</main>' +
            '<script>window.GARDEN_DATA = %s;</script>'
            % json.dumps(graph_data, ensure_ascii=False) +
            "<script>%s</script>" % GRAPH_JS +
            _tail())