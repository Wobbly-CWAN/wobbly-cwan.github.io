"""lua_pages.py: the set of pages made from the kept copy of WobblyScript's file and from the fixtures."""
import os
import re
import tempfile
import time
import unittest

import lua_calls
import lua_pages
import script_calls

HERE = os.path.dirname(os.path.abspath(__file__))
SITE_DIR = os.path.join(HERE, "..", "..")
SOURCE = os.path.join(SITE_DIR, "_src", "WobblyScript")
KEPT = os.path.join(SITE_DIR, "data", "script-calls", "WobblyScript")
FIXTURES = os.path.join(HERE, "fixtures", "script-calls")
site = lua_pages.Site(("Own", "Mod"), "v1.0.1", "docs", "Lua calls", "Core", "x-lua", "p/", None, None)


def read(*path):
    with open(os.path.join(*path), encoding="utf-8") as f:
        return f.read()


def fixture(folder, name):
    return script_calls.parse(read(FIXTURES, folder, name), name)


def kept():
    """(Doc, the text of lua-builtins.md, the names of Lua's own functions)."""
    doc = script_calls.parse(read(KEPT, "script-calls.md"))
    names = lua_calls.own_names(lua_calls.allowlist(SOURCE), doc) if os.path.isdir(SOURCE) else []
    return doc, read(KEPT, "lua-builtins.md"), names


def made(doc, builtins=None, names=None):
    return lua_pages.files(doc, builtins, names, site)[0]


def ids(text):
    return re.findall(r' id="([^"]+)"', text)


def pages_of(found):
    return {path: text for path, text in found.items() if path.startswith("lua/") and path.endswith(".md")}


def entry(key, first="Does it."):
    return f"### {key}\n- since: 1.0.0\n- works for: host\n\n{first}\n\n"


def small(*entries, more=""):
    return script_calls.parse("# Script calls: Test 1.0.0\n\n## core 1\n\n" + "".join(entries) + more)


def markdown_of(found):
    return {path: text for path, text in found.items() if path.endswith(".md")}


class Set(unittest.TestCase):
    def cases(self):
        yield "kept", kept()
        for folder in ("gate", "site"):
            for name in sorted(os.listdir(os.path.join(FIXTURES, folder))):
                if name.startswith("good-") and name.endswith(".md"):
                    yield f"{folder}/{name}", (fixture(folder, name), None, None)

    def test_every_entry_once(self):
        for case, (doc, builtins, names) in self.cases():
            found = made(doc, builtins, names)
            overview, pages = found["lua.md"], pages_of(found)
            for ident in script_calls.anchors(doc).values():
                with self.subTest(case=case, id=ident):
                    holding = {path: ids(text).count(ident) for path, text in pages.items() if ident in ids(text)}
                    self.assertEqual(list(holding.values()), [1])
                    self.assertEqual(ids(overview).count(ident), 1)
                    self.assertIn(f'<dt id="{ident}"><a href="{next(iter(holding))}#{ident}">', overview)

    def test_no_id_twice(self):
        for case, (doc, builtins, names) in self.cases():
            for path, text in made(doc, builtins, names).items():
                with self.subTest(case=case, path=path):
                    self.assertEqual(sorted(ids(text)), sorted(set(ids(text))))

    def test_toc(self):
        for case, (doc, builtins, names) in self.cases():
            with self.subTest(case=case):
                found = made(doc, builtins, names)
                hrefs = re.findall(r"^  href: (.*)$", found["lua/toc.yml"], re.M)
                self.assertEqual(sorted(f"lua/{h}" for h in hrefs), sorted(pages_of(found)))
        listed = re.findall(r'^- name: "(.*)"$', made(*kept())["lua/toc.yml"], re.M)
        self.assertEqual(listed, ["Global calls", "addons", "commands", "events", "log", "modes", "notify", "player",
                                  "players", "settings", "task", "time", "timer", "Lua's own functions"])

    def test_promised_anchors(self):
        found = made(*kept())
        wanted = {"lua.md": ["log.info", "use", "player:teleport", "player.name", "event-player_joined",
                             "event-world_unloading", "core-1", "lua-builtins"],
                  "lua/player.md": ["player:teleport", "player.name"],
                  "lua/events.md": ["event-player_joined", "events.on"],
                  "lua/global-calls.md": ["use", "require", "wait"]}
        if os.path.isdir(SOURCE):
            wanted["lua.md"].append("string.sub")
            wanted["lua/lua-builtins.md"] = ["string.sub"]
        for path, anchors in wanted.items():
            for ident in anchors:
                with self.subTest(path=path, id=ident):
                    self.assertIn(ident, ids(found[path]))

    def test_two_majors(self):
        found = made(fixture("gate", "good-two-majors.md"))
        self.assertIn("lua/test.thing.md", found)
        self.assertIn("test.thing.go@1", ids(found["lua/test.thing-1.md"]))
        self.assertIn('<dt id="test.thing.go@1"><a href="lua/test.thing-1.md#test.thing.go@1">', found["lua.md"])
        heading = next(x for x in found["lua/test.thing-1.md"].split("\n") if x.startswith("# "))
        self.assertTrue(heading.endswith("(major 1)"), heading)
        toc = found["lua/toc.yml"]
        self.assertLess(toc.index("href: test.thing.md"), toc.index("href: test.thing-1.md"))

    def test_kinds(self):
        found = made(*kept())
        player, events = found["lua/player.md"], found["lua/events.md"]
        self.assertLess(player.index('id="all-fields"'), player.index('id="all-methods"'))
        self.assertNotIn("all-functions", player)
        self.assertLess(events.index('id="all-functions"'), events.index('id="all-events"'))
        self.assertNotIn("<table", found["lua/log.md"])
        self.assertIn("<table", player)

    def test_module_page(self):
        found = made(fixture("gate", "good-basic.md"))
        for wanted in ("use(&quot;test.thing&quot;, 1)", "Needs test.thing", "cwan-mark-everyone"):
            self.assertIn(wanted, found["lua/test.thing.md"])
        self.assertIn('<h3 id="test.thing-1"', found["lua.md"])


class Signature(unittest.TestCase):
    def test_signature(self):
        doc = kept()[0]
        by_key = {e.key: e for s in doc.sections for e in s.entries}
        args, returns = lua_pages.signature(by_key["player:teleport"])
        self.assertEqual((len(args), args[-1][1], len(returns)), (4, True, 2))
        self.assertEqual([a[0] for a in lua_pages.signature(by_key["log.info"])[0]], ["..."])
        args, returns = lua_pages.signature(by_key["players.all"])
        self.assertEqual((args, len(returns)), ([], 1))
        self.assertEqual(lua_pages.signature(by_key["event world_unloading"]), ([], []))
        keys = lua_pages.shape("{yaw?: number, done?: function(player: player, ok: boolean, why?: string)}")
        self.assertEqual(len(keys), 2)
        self.assertIsNone(lua_pages.named("x number"))
        for key, one in by_key.items():
            with self.subTest(entry=key):
                self.assertIsNotNone(lua_pages.signature(one)[0])

    def test_unlisted_parameters(self):
        found, notes = lua_pages.files(small(entry("a.b(x number)")), None, None, site)
        self.assertTrue(any(note.startswith("a.b:") for note in notes), notes)
        self.assertNotIn('<dl class="parameters">', found["lua/a.md"])


class Refusals(unittest.TestCase):
    def test_refused(self):
        tag = read(KEPT, "tag").strip()
        head = f"# Script calls: Test {tag.removeprefix('v')}\n\n## core 1\n\n"
        cases = {"search": head + entry("search()"),
                 "x.y": head + entry("x.y()") + "## x 1\n\n" + entry("x.y()"),
                 "log": head + entry("log.a()") + "## log 1\n\n" + entry("log.b()")}
        for case, text in cases.items():
            with self.subTest(case=case), tempfile.TemporaryDirectory() as source:
                with self.assertRaises(script_calls.Refused) as refused:
                    lua_pages.check(script_calls.parse(text))
                self.assertEqual(refused.exception.rule, "page")
                os.mkdir(os.path.join(source, "docs"))
                with open(os.path.join(source, "docs", "script-calls.md"), "w", encoding="utf-8", newline="\n") as f:
                    f.write(text)
                doc, _, shown, why = lua_calls.load(source, tag, KEPT)
                self.assertEqual((shown, doc.mod), (tag, "WobblyScript"))
                self.assertIn(": page: ", why)


class Writing(unittest.TestCase):
    def test_first_line_blocks(self):
        lines = ["> quoted *x* <b>", "1. one", "---", "* star"]
        found = made(small(*(entry(f"a.b{n}()", line) for n, line in enumerate(lines))))
        for line in ("&gt; quoted *x* &lt;b&gt;", "1. one", "---", "* star"):
            self.assertIn(f"<dd>{line}</dd>", found["lua.md"])
            self.assertIn(f"<p>{line}</p>", found["lua/a.md"])
        for path in ("lua.md", "lua/a.md"):
            for tag in ("<blockquote", "<ol", "<hr", "<ul"):
                self.assertNotIn(tag, found[path])

    def test_one_block(self):
        for path, text in markdown_of(made(*kept())).items():
            with self.subTest(path=path):
                self.assertNotIn("\n\n", text.split('<div class="cwan-lua', 1)[1].rstrip("\n"))
        with self.assertRaises(ValueError):
            lua_pages.one_block("<script></script>")
        self.assertIn("x&#10;&#10;y", lua_pages.one_block("<pre><code>x\n\ny</code></pre>"))

    def test_mod_name(self):
        doc = script_calls.parse("# Script calls: <b>X</b> [a](b) 1.0.0\n\n## core 1\n\n" + entry("a.b()"))
        before = made(doc)["lua.md"].split("<div", 1)[0]
        # the legend's one link is the site's own
        before = before.replace("[What players without mods see and can do](p/)", "")
        for sign in ("<", "[", "]"):
            self.assertNotIn(sign, before)

    def test_speed(self):
        doc = small(*(entry(f"t{i % 50}.b{i}()") for i in range(2000)))
        start = time.monotonic()
        made(doc)
        self.assertLess(time.monotonic() - start, 10)


if __name__ == "__main__":
    unittest.main()
