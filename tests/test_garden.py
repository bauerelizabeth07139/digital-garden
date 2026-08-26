import os
import tempfile
import unittest

from garden import builder, frontmatter, markdown, maturity


class FrontmatterTest(unittest.TestCase):

    def test_parse_basic(self):
        src = "---\ntitle: Hello\nmaturity: evergreen\ndate: 2026-08-27\ntags:\n  - a\n  - b\n---\n# body"
        meta, body = frontmatter.parse_frontmatter(src)
        self.assertEqual(meta["title"], "Hello")
        self.assertEqual(meta["maturity"], "evergreen")
        self.assertEqual(meta["tags"], ["a", "b"])
        self.assertEqual(body, "# body")

    def test_no_frontmatter(self):
        meta, body = frontmatter.parse_frontmatter("just body")
        self.assertEqual(meta, {})
        self.assertEqual(body, "just body")


class MarkdownTest(unittest.TestCase):

    def test_wiki_links_found(self):
        links = markdown.find_wiki_links("See [[Hello world]] and [[X|label]]")
        self.assertEqual(links, ["Hello world", "X"])

    def test_wiki_resolver(self):
        html = markdown.markdown_to_html("go [[Target note|there]]",
                                         lambda t: "target" if t == "Target note" else None)
        self.assertIn('href="./target.html">there<', html)
        missing = markdown.markdown_to_html("go [[Nowhere]]", lambda t: None)
        self.assertIn("missing", missing)


class MaturityTest(unittest.TestCase):

    def test_default(self):
        self.assertEqual(maturity.get("").key, "seed")
        self.assertEqual(maturity.get("Evergreen ").key, "evergreen")


class BuilderTest(unittest.TestCase):

    def test_full_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            notes = os.path.join(tmp, "notes")
            os.makedirs(notes)
            with open(os.path.join(notes, "a.md"), "w", encoding="utf-8") as f:
                f.write("---\ntitle: A\ndate: 2026-01-01\nmaturity: evergreen\n---\nHello [[B]] and [[Z]]")
            with open(os.path.join(notes, "b.md"), "w", encoding="utf-8") as f:
                f.write("---\ntitle: B\nmaturity: seed\n---\nhappy")
            out = os.path.join(tmp, "out")
            count = builder.build(notes, out)
            self.assertEqual(count, 2)
            for name in ("index.html", "graph.html", "graph.json", "style.css", "a.html", "b.html"):
                self.assertTrue(os.path.exists(os.path.join(out, name)), name)
            with open(os.path.join(out, "a.html"), encoding="utf-8") as f:
                a_html = f.read()
            with open(os.path.join(out, "b.html"), encoding="utf-8") as f:
                b_html = f.read()
            self.assertIn('href="./b.html"', a_html)
            self.assertIn('href="./a.html"', b_html)
            self.assertIn('class="missing"', a_html)
            self.assertIn("Evergreen", a_html)


if __name__ == "__main__":
    unittest.main()