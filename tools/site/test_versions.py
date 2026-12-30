import json
import os
import re
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402
import versions  # noqa: E402

TAGS = ["v0.3.1", "v0.4.9", "v0.4.10", "v0.5.0", "v0.6.0", "v0.7.0", "v0.7.1", "playtest-8", "pre-nettest-rebase",
        "v0.8.0-rc1", "v1.0", ""]


class LinesTest(unittest.TestCase):
    def test_one_tag_per_line_sorted_as_numbers(self):
        self.assertEqual(versions.lines(TAGS), [("0.7", "v0.7.1"), ("0.6", "v0.6.0"), ("0.5", "v0.5.0"),
                                                ("0.4", "v0.4.10"), ("0.3", "v0.3.1")])
        self.assertEqual(versions.lines(["v0.9.0", "v0.10.0"]), [("0.10", "v0.10.0"), ("0.9", "v0.9.0")])

    def test_min_version(self):
        self.assertEqual([tag for _, tag in versions.lines(TAGS, "0.6.0")], ["v0.7.1", "v0.6.0"])

    def test_only_lines_below_the_latest(self):
        self.assertEqual(versions.lines(TAGS, "0.4.0", "v0.6.0"), [("0.5", "v0.5.0"), ("0.4", "v0.4.10")])
        self.assertEqual(versions.lines(["v1.0.0", "v1.0.1"], latest="v1.0.1"), [])


PAGE = ('<html><head>\n<meta charset="utf-8">\n</head><body><!-- cwan:toc-top -->\n<nav></nav>'
        '<article data-uid="x"><h1>x</h1></article></body></html>\n')


class StampTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.site = os.path.join(folder.name, "site")
        self.root = os.path.join(folder.name, "repo")
        kit, script = "mod-development/reference/toolkit/", "mod-development/reference/wobblyscript/"
        for path in (kit + "index.html", kit + "Both.html", kit + "New.html", kit + "toc.html", kit + "_notice.html",
                     kit + "0.6/index.html", kit + "0.6/Both.html", kit + "0.6/Gone.html",
                     script + "lua.html", script + "lua/task.html", script + "csharp/index.html"):
            self.write(self.site, path, PAGE)
        sets = versions.record([{"id": "toolkit", "ref": "v0.7.1"}, {"id": "wobblyscript", "ref": "v1.0.1"}],
                               [("toolkit", "0.6", "v0.6.0")])
        self.write(self.site, "versions.json", json.dumps(sets))
        self.write(self.root, "sources.json", json.dumps([{"id": "toolkit", "title": "ModdingToolkit"},
                                                          {"id": "wobblyscript", "title": "WobblyScript"}]))
        versions.stamp(self.site, self.root)

    def write(self, top, path, text):
        path = os.path.join(top, path)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def read(self, path):
        with open(os.path.join(self.site, "mod-development/reference", path), encoding="utf-8") as f:
            return f.read()

    def test_record(self):
        with open(os.path.join(self.site, "versions.json"), encoding="utf-8") as f:
            found = json.load(f)[0]["lines"]
        self.assertEqual(found, [
            {"line": "0.7", "tag": "v0.7.1", "path": "mod-development/reference/toolkit/"},
            {"line": "0.6", "tag": "v0.6.0", "path": "mod-development/reference/toolkit/0.6/"}])

    def test_latest_has_the_control_and_is_indexed(self):
        text = self.read("toolkit/Both.html")
        self.assertIn('<!-- cwan:toc-top --><details class="cwan-versions"><summary>Version 0.7.1</summary>'
                      '<a href="Both.html" aria-current="true">0.7.1</a><a href="0.6/Both.html">0.6.0</a></details>', text)
        self.assertNotIn("noindex", text)
        self.assertNotIn("cwan-old", text)
        self.assertIn('<a href="0.6/index.html">0.6.0</a>', self.read("toolkit/New.html"))
        self.assertNotIn("cwan-versions", self.read("toolkit/toc.html"))
        self.assertNotIn("cwan-versions", self.read("toolkit/_notice.html"))

    def test_old_page(self):
        text = self.read("toolkit/0.6/Both.html")
        self.assertIn('<meta charset="utf-8"><meta name="robots" content="noindex">', text)
        self.assertIn('This is ModdingToolkit 0.6.0. The latest is 0.7.1: <a href="../Both.html">this page in 0.7.1</a>'
                      '</div><h1>', text)
        self.assertIn('<article data-uid="x"><div class="alert alert-warning cwan-old"', text)
        self.assertIn('<a href="../Both.html">0.7.1</a><a href="Both.html" aria-current="true">0.6.0</a>', text)
        gone = self.read("toolkit/0.6/Gone.html")
        self.assertIn('<a href="../index.html">go to 0.7.1</a>', gone)

    def test_one_line(self):
        for path, href in (("wobblyscript/lua.html", "lua.html"), ("wobblyscript/lua/task.html", "task.html"),
                           ("wobblyscript/csharp/index.html", "index.html")):
            self.assertIn(f'<summary>Version 1.0.1</summary><a href="{href}" aria-current="true">1.0.1</a></details>',
                          self.read(path))

    def test_twice_changes_nothing(self):
        before = self.read("toolkit/0.6/Both.html")
        versions.stamp(self.site, self.root)
        self.assertEqual(self.read("toolkit/0.6/Both.html"), before)

    def test_fallback_in_a_script_line(self):
        self.assertEqual(versions.fallback("lua/world.html", {"lua.html", "csharp/index.html"}), "lua.html")
        self.assertEqual(versions.fallback("csharp/Gone.html", {"lua.html", "csharp/index.html"}), "csharp/index.html")


class SitemapTest(unittest.TestCase):
    def test_old_versions_are_left_out(self):
        with tempfile.TemporaryDirectory() as out:
            for path in ("mod-development/reference/toolkit/A.html", "mod-development/reference/toolkit/0.6/A.html",
                         "mod-development/reference/mods/x/1.0/A.html"):
                full = os.path.join(out, path)
                os.makedirs(os.path.dirname(full), exist_ok=True)
                open(full, "w").close()
            found = re.findall(r"<loc>(.*?)</loc>", build.sitemap(out, "https://example.org/"))
        self.assertEqual(found, ["https://example.org/mod-development/reference/toolkit/A.html"])


class KeyTest(unittest.TestCase):
    def test_key_follows_the_build_inputs(self):
        with tempfile.TemporaryDirectory() as root:
            for name in versions.INPUTS:
                path = os.path.join(root, name)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w") as f:
                    f.write("a")
            first = versions.key(root)
            self.assertEqual(versions.key(root), first)
            with open(os.path.join(root, "docfx.json"), "w") as f:
                f.write("b")
            self.assertNotEqual(versions.key(root), first)


if __name__ == "__main__":
    unittest.main()
