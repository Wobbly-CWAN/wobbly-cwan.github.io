"""moved.py and its part of versions.py, on a small made-up site."""
import json
import os
import re
import tempfile
import unittest

import moved
import versions

PAGE = ('<!doctype html><html><head><meta charset="utf-8"></head><body><!-- cwan:toc-top -->'
        '<article data-uid="x"><h1>x</h1>{}</article></body></html>')
BASE = "mod-development/reference/wobblyscript/"


class Moved(unittest.TestCase):
    def site(self, latest, older, changes=""):
        top = tempfile.TemporaryDirectory()
        self.addCleanup(top.cleanup)
        files = {f"{BASE}lua.html": "", **{f"{BASE}lua/{n}.html": "" for n in latest}}
        for line, names in older.items():
            files |= {f"{BASE}{line}/lua.html": "", **{f"{BASE}{line}/lua/{n}.html": "" for n in names}}
        if changes:
            files[f"{BASE}lua/other.html"] = changes
        for path, text in files.items():
            full = os.path.join(top.name, path)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w", encoding="utf-8") as f:
                f.write(PAGE.format(text))
        lines = [{"line": "3.0", "tag": "v3.0.0", "path": BASE}]
        lines += [{"line": n, "tag": f"v{n}.1", "path": f"{BASE}{n}/"} for n in older]
        with open(os.path.join(top.name, "versions.json"), "w", encoding="utf-8") as f:
            json.dump([{"id": "wobblyscript", "repo": "W", "ref": "v3.0.0", "commit": "0", "lines": lines}], f)
        self.top = top.name
        return top.name

    def read(self, path):
        with open(os.path.join(self.top, BASE, path), encoding="utf-8") as f:
            return f.read()

    def test_nothing_is_gone(self):
        site = self.site(["lamp", "door"], {"2.0": ["lamp"]})
        before = {n: self.read(f"lua/{n}.html") for n in ("lamp", "door")}
        self.assertEqual(moved.run(site, None), [])
        self.assertEqual(sorted(os.listdir(os.path.join(site, BASE, "lua"))), ["door.html", "lamp.html"])
        self.assertEqual({n: self.read(f"lua/{n}.html") for n in before}, before)

    def test_without_a_list_it_leads_to_the_newest_older_page(self):
        site = self.site(["lamp"], {"2.1": ["lamp", "horn"], "2.0": ["lamp", "horn", "bell"]})
        self.assertEqual(moved.run(site, None), ["bell", "horn"])
        self.assertIn('content="0; url=../2.1/lua/horn.html"', self.read("lua/horn.html"))
        self.assertIn('content="0; url=../2.0/lua/bell.html"', self.read("lua/bell.html"))
        versions.stamp(site)
        self.assertIn('<a href="../../lua.html">go to 3.0.0</a>', self.read("2.1/lua/horn.html"))

    def test_with_a_list(self):
        site = self.site(["lamp"], {"2.1": ["lamp", "horn"]},
                         '<h2 class="section" id="from-horn">horn</h2><h2 class="section" id="from-lamp">lamp</h2>')
        self.assertEqual(moved.run(site, "other"), ["horn"])
        self.assertIn('content="0; url=other.html#from-horn"', self.read("lua/horn.html"))
        self.assertIn('horn</h2><p>As it was: <a href="../2.1/lua/horn.html">horn in WobblyScript 2.1.1</a>.</p>',
                      self.read("lua/other.html"))
        versions.stamp(site)
        old = self.read("2.1/lua/horn.html")
        self.assertIn('<a href="../../lua/other.html#from-horn">what these calls are called now</a>', old)
        self.assertIn('<a href="../../lua/other.html#from-horn">3.0.0</a>', old)
        self.assertIn('<a href="../../lua/lamp.html">this page in 3.0.0</a>', self.read("2.1/lua/lamp.html"))
        self.assertNotIn("cwan-versions", self.read("lua/horn.html"))  # a page that sends on has no control
        self.assertNotIn("lua/horn.html", versions.pages(site, BASE))
        for path in ("lua/horn.html", "lua/other.html", "2.1/lua/horn.html"):  # every link leads to a file
            for href in re.findall(r'href="([^"#]+)', self.read(path)):
                full = os.path.normpath(os.path.join(self.top, BASE, os.path.dirname(path), href))
                self.assertTrue(os.path.isfile(full), (path, href))

    def test_a_table_no_older_version_shows(self):
        site = self.site(["lamp"], {}, '<h2 class="section" id="from-horn">horn</h2>')
        self.assertEqual(moved.run(site, "other"), ["horn"])
        self.assertNotIn("As it was", self.read("lua/other.html"))


if __name__ == "__main__":
    unittest.main()
