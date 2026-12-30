"""script_calls.py on both sides' fixtures, byte for byte, and on the kept copy of WobblyScript's own file."""
import collections
import hashlib
import os
import time
import unittest

import lua_pages
import script_calls

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURES = os.path.join(HERE, "fixtures", "script-calls")
KEPT = os.path.join(HERE, "..", "..", "data", "script-calls", "WobblyScript")
# gate: WobblyScript's own fixtures. site: ours.
FOLDERS = ("gate", "site")
RULES = {
    "gate": {"bad-title": "title", "bad-second-title": "second-title", "bad-section-heading": "section-heading",
             "bad-heading": "heading", "bad-brackets": "brackets", "bad-prefix": "prefix",
             "bad-duplicate": "duplicate", "bad-since": "since", "bad-mark": "mark", "bad-list-line": "list-line",
             "bad-list-order": "list-order", "bad-description": "description",
             "bad-description-long": "description-long"},
    "site": {"bad-blank-before-list": "since", "bad-two-blank-lines": "description",
             "bad-entry-before-section": "section-heading", "bad-duplicate-section": "duplicate",
             "bad-event-returns": "heading", "bad-key-capital": "heading", "bad-list-twice": "list-order"},
}


def data(*path):
    with open(os.path.join(*path), "rb") as f:
        return f.read()


def fixture(folder, name):
    return script_calls.parse(data(FIXTURES, folder, name), name)


def expected(folder):
    """(file, the site column, the entries cell) per line of a folder's expect.tsv."""
    lines = data(FIXTURES, folder, "expect.tsv").decode().splitlines()[1:]
    return [(cells[0], cells[2], cells[3] if len(cells) > 3 else "") for cells in (x.split("\t") for x in lines)]


def entries(doc):
    return [e for s in doc.sections for e in s.entries]


class Fixtures(unittest.TestCase):
    def test_bytes(self):
        for folder in FOLDERS:
            sums = data(FIXTURES, folder, "SHA256SUMS").decode().split("\n")
            listed = dict(reversed(line.split()) for line in sums if line)
            self.assertEqual(sorted(listed), sorted(set(os.listdir(os.path.join(FIXTURES, folder))) - {"SHA256SUMS"}))
            for name, digest in listed.items():
                with self.subTest(folder=folder, name=name):
                    self.assertEqual(hashlib.sha256(data(FIXTURES, folder, name)).hexdigest(), digest)

    def test_verdicts(self):
        for folder in FOLDERS:
            rows = expected(folder)
            self.assertEqual(sorted(r[0] for r in rows),
                             sorted(n for n in os.listdir(os.path.join(FIXTURES, folder)) if n.endswith(".md")))
            for name, verdict, wanted in rows:
                with self.subTest(folder=folder, name=name):
                    if verdict == "reject":
                        with self.assertRaises(script_calls.Refused):
                            fixture(folder, name)
                        continue
                    self.assertEqual(verdict, "accept")
                    found = ",".join(f"{e.kind}={e.key}" for e in entries(fixture(folder, name)))
                    if wanted:
                        self.assertEqual(found, wanted)

    def test_rule_words(self):
        for folder in FOLDERS:
            refused = sorted(name[:-3] for name, verdict, _ in expected(folder) if verdict == "reject")
            self.assertEqual(refused, sorted(RULES[folder]))
            for stem, rule in RULES[folder].items():
                with self.subTest(folder=folder, name=stem):
                    with self.assertRaises(script_calls.Refused) as caught:
                        fixture(folder, f"{stem}.md")
                    error = caught.exception
                    self.assertEqual(error.rule, rule)
                    self.assertTrue(str(error).startswith(f"{stem}.md:{error.line}: "), str(error))
        for name, line in (("bad-second-title.md", 11), ("bad-description-long.md", 9)):
            with self.assertRaises(script_calls.Refused) as caught:
                fixture("gate", name)
            self.assertEqual(caught.exception.line, line)

    def test_crlf_and_bom(self):
        basic = entries(fixture("gate", "good-basic.md"))
        for name in ("good-crlf.md", "good-bom.md"):
            found = entries(fixture("gate", name))
            self.assertEqual([e._replace(line=0) for e in found], [e._replace(line=0) for e in basic], name)
            for e in found:
                for value in (e.first, e.shown, e.text):
                    self.assertNotIn("\r", value)
                    self.assertNotIn("\ufeff", value)

    def test_intro(self):
        intro = fixture("site", "good-core.md").sections[0].intro
        self.assertEqual(len([p for p in intro.split("\n\n") if p.strip()]), 2, intro)


class Anchors(unittest.TestCase):
    def test_two_majors(self):
        doc = fixture("gate", "good-two-majors.md")
        self.assertEqual(list(script_calls.anchors(doc).values()), ["test.thing.go@1", "test.thing.go"])

    def test_section(self):
        self.assertEqual(script_calls.section_anchor(fixture("site", "good-core.md").sections[0]), "core-1")


HEAD = "# Script calls: T 1.0.0\n\n"


def sections(n):
    return HEAD + "".join(f"## m{i} 1\n\n" for i in range(n))


def many(n):
    return HEAD + "## core 1\n\n" + "".join(
        f"### a.b{i}()\n- since: 1.0.0\n- works for: host\n\nDoes it.\n\n" for i in range(n))


def openers():
    return "\n".join("```" + "a" * (i % 7) + f" x{i}" for i in range(30000))


class Limits(unittest.TestCase):
    def test_limits(self):
        script_calls.parse(sections(200))
        script_calls.parse(many(2000))
        kb = HEAD + "## core 1\n\n"
        for case, text in (("sections", sections(201)), ("entries", many(2001)),
                           ("bytes", kb + "x" * (513 * 1024 - len(kb)))):
            with self.subTest(case=case), self.assertRaises(script_calls.Refused) as refused:
                script_calls.parse(text)
            self.assertEqual(refused.exception.rule, "size")

    def test_time(self):
        for case, text in (("sections", sections(20000)), ("fences", HEAD + "## core 1\n\n" + openers()[:400000])):
            with self.subTest(case=case):
                start = time.monotonic()
                try:
                    script_calls.parse(text)
                except script_calls.Refused:
                    pass
                self.assertLess(time.monotonic() - start, 2)

    def test_down_a_level(self):
        start = time.monotonic()
        out = lua_pages.down_a_level("## a\n" + openers())
        self.assertLess(time.monotonic() - start, 2)
        self.assertEqual(out.split("\n")[0], "### a")
        self.assertEqual(lua_pages.down_a_level("```\n## x\n```\n## x"), "```\n## x\n```\n### x")


class Kept(unittest.TestCase):
    """The kept copy is the unit tests' real file."""

    def setUp(self):
        self.doc = script_calls.parse(data(KEPT, "script-calls.md"))

    def test_file(self):
        self.assertEqual((self.doc.mod, self.doc.version), ("WobblyScript", "1.0.1"))
        self.assertEqual([(s.module, s.major) for s in self.doc.sections], [("core", 1)])
        self.assertTrue(self.doc.sections[0].intro)
        found = entries(self.doc)
        self.assertEqual(len(found), 39)
        self.assertEqual(collections.Counter(e.kind for e in found), {"call": 28, "event": 3, "field": 8})
        self.assertEqual(collections.Counter(e.works_for for e in found),
                         {"host": 20, "everyone": 18, "modded-only": 1})
        banner = next(e for e in found if e.key == "notify.banner")
        self.assertTrue(banner.shown.endswith("options?: {replace: string}) -> boolean, string?"), banner.shown)
        self.assertLessEqual(max(len(e.first) for e in found), 120)

    def test_anchors(self):
        ids = list(script_calls.anchors(self.doc).values())
        self.assertEqual((len(ids), len(set(ids))), (39, 39))
        for wanted in ("player:teleport", "player.name", "use", "event-player_joined"):
            self.assertIn(wanted, ids)


if __name__ == "__main__":
    unittest.main()
