import contextlib
import io
import json
import os
import re
import tempfile
import unittest

import static_nav

TOC = {"items": [
    {"name": "Start", "href": "index.html"},
    {"name": "Reference", "items": [
        {"name": "Toolkit", "href": "reference/toolkit/index.html", "items": [
            {"name": "X", "href": "reference/toolkit/X.html"},
        ]},
        {"name": "Other", "href": "reference/other.html", "items": [{"name": "Hidden", "href": "reference/hidden.html"}]},
    ]},
    {"name": "Open", "expanded": True, "items": [{"name": "A < B & \"C\"", "href": "top.html"}]},
]}
PAGES = ("index.html", "top.html", "reference/toolkit/X.html", "reference/other.html")


def page(rel, meta=True):
    tocrel = "../" * rel.count("/") + "toc.html"
    head = f'<meta name="docfx:tocrel" content="{tocrel}">' if meta else ""
    return f"<html><head>{head}</head><body>{static_nav.EMPTY_TOC}\n{static_nav.EMPTY_TRAIL}</body></html>\n"


class StaticNav(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = folder.name
        self.write("toc.json", json.dumps(TOC))
        for rel in PAGES:
            self.write(rel, page(rel))
        self.write("loose.html", page("loose.html", meta=False))
        self.printed = self.run_it()

    def write(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)

    def read(self, rel):
        with open(os.path.join(self.root, rel), "rb") as f:
            return f.read().decode("utf-8")

    def run_it(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            static_nav.run(self.root)
        return out.getvalue()

    def written(self, rel):
        return re.search(r'<nav class="toc cwan-toc0".*?</nav>', self.read(rel))[0]

    def test_chain_is_marked_and_closed_branches_are_left_out(self):
        nav = self.written("reference/toolkit/X.html")
        self.assertIn('<li class="expander expanded active"><span class="expand-stub"></span><a class="" href="#">Reference</a>', nav)
        self.assertIn('<li class="expander expanded active"><span class="expand-stub"></span><a class="" href="index.html">Toolkit</a>', nav)
        self.assertIn('<li class="active"><a class="" href="X.html">X</a></li>', nav)
        self.assertIn('<li class="expander"><span class="expand-stub"></span><a class="nav-link" href="../other.html">Other</a></li>', nav)
        self.assertNotIn("Hidden", nav)

    def test_expanded_in_the_list_is_open_elsewhere(self):
        self.assertIn('<li class="expander expanded"><span class="expand-stub"></span><a class="nav-link" href="#">Open</a><ul>',
                      self.written("index.html"))

    def test_addresses_are_relative_to_the_page(self):
        self.assertIn('href="../../index.html">Start</a>', self.written("reference/toolkit/X.html"))

    def test_names_are_escaped(self):
        self.assertIn(">A &lt; B &amp; &quot;C&quot;</a>", self.written("index.html"))

    def test_trail(self):
        text = self.read("reference/toolkit/X.html")
        self.assertIn(static_nav.EMPTY_TRAIL + '<ol class="breadcrumb cwan-crumb1">'
                      '<li class="breadcrumb-item"><a href="">Reference</a></li>'
                      '<li class="breadcrumb-item"><a href="index.html">Toolkit</a></li></ol>', text)
        self.assertNotIn("cwan-crumb1", self.read("index.html"))

    def test_page_without_a_list_is_left_and_reported(self):
        self.assertEqual(self.read("loose.html"), page("loose.html", meta=False))
        self.assertIn("warning: static nav: " + os.path.join(self.root, "loose.html") + ": no list", self.printed)
        self.assertIn("static nav: 4 pages, 1 without a list", self.printed)

    def test_second_run_changes_nothing(self):
        before = [self.read(rel) for rel in PAGES]
        self.run_it()
        self.assertEqual([self.read(rel) for rel in PAGES], before)

    def test_long_names_wrap_where_docfx_wraps_them(self):
        self.assertEqual(static_nav.name_html("ModdingToolkit.ModPlayer"),
                         "Modding<wbr>Toolkit.<wbr>Mod<wbr>Player")


if __name__ == "__main__":
    unittest.main()
