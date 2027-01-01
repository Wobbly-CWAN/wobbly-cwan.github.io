"""lua_pages.py: the set of pages made from the kept copy of WobblyScript's file and from the fixtures."""
import os
import re
import tempfile
import time
import unittest
from unittest import mock

import lua_calls
import lua_pages
import script_calls

HERE = os.path.dirname(os.path.abspath(__file__))
SITE_DIR = os.path.join(HERE, "..", "..")
SOURCE = os.path.join(SITE_DIR, "_src", "WobblyScript")
KEPT = os.path.join(SITE_DIR, "data", "script-calls", "WobblyScript")
FIXTURES = os.path.join(HERE, "fixtures", "script-calls")
# The copy of 1.1.0, frozen: what the tests below say about it. data/script-calls/ moves on with each release.
OLD = os.path.join(HERE, "fixtures", "kept-1.1.0")
# A folder outside the repo with more files (test_script_calls.py).
HANDED = os.environ.get("SCRIPT_CALLS_FIXTURES")
site = lua_pages.Site(("Own", "Mod"), "v1.0.1", "docs", "Lua calls", "Core", "x-lua", "p/", None, None)


def read(*path):
    with open(os.path.join(*path), encoding="utf-8") as f:
        return f.read()


def fixture(folder, name):
    return script_calls.parse(read(FIXTURES, folder, name), name)


def kept():
    """(Doc, the text of lua-builtins.md, the names of Lua's own functions)."""
    doc = script_calls.parse(read(OLD, "script-calls.md"))
    names = lua_calls.own_names(lua_calls.allowlist(SOURCE), doc) if os.path.isdir(SOURCE) else []
    return doc, read(OLD, "lua-builtins.md"), names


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


def facts_of(text, ident):
    """The line above the entry with this anchor."""
    return text.split(f'<h3 id="{ident}">', 1)[1].split('<p class="cwan-facts">', 1)[1].split("</p>", 1)[0]


def words(**fields):
    """WORDS with other texts for the second format."""
    return mock.patch.dict(lua_pages.WORDS, {2: lua_pages.WORDS[2]._replace(**fields)})


def second(*entries, module="core 1", mod="Test Mod"):
    return script_calls.parse(f"# Script calls: {mod} 1.0.0\n\nFormat: 2\n\n## {module}\n\n" + "".join(entries))


def cls(key):
    return f"### class {key}\n- since: 1.0.0\n\nOne of them.\n\n"


def member(head, *lines, mark="everyone"):
    return "".join([f"### {head}\n- since: 1.0.0\n- works for: {mark}\n", *(f"- {x}\n" for x in lines),
                    "\nDoes it.\n\n"])


def markdown_of(found):
    return {path: text for path, text in found.items() if path.endswith(".md")}


class Set(unittest.TestCase):
    def cases(self):
        yield "kept", kept()
        folders = [os.path.join(FIXTURES, f) for f in ("gate", "site", "site2")] + ([HANDED] if HANDED else [])
        for folder in folders:
            for name in sorted(os.listdir(folder)):
                if name.startswith("good-") and name.endswith(".md"):
                    doc = script_calls.parse(read(folder, name), name)
                    yield f"{os.path.basename(folder)}/{name}", (doc, None, None)

    def test_every_entry_once(self):
        for case, (doc, builtins, names) in self.cases():
            found = made(doc, builtins, names)
            overview, pages = found["lua.md"], pages_of(found)
            for (n, m), ident in script_calls.anchors(doc).items():
                with self.subTest(case=case, id=ident):
                    holding = {path: ids(text).count(ident) for path, text in pages.items() if ident in ids(text)}
                    self.assertEqual(list(holding.values()), [1])
                    self.assertEqual(ids(overview).count(ident), 1)
                    if doc.sections[n].entries[m].kind == "class":
                        self.assertRegex(overview, f'<(h3|span) id="{re.escape(ident)}">')
                        continue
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
        self.assertEqual(listed, ["Global calls", "addons", "area", "areas", "commands", "events", "log", "modes",
                                  "notify", "object", "player", "players", "settings", "task", "time", "timer", "world",
                                  "Lua's own functions"])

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
        for wanted in ("use(&quot;test.thing&quot;, 1)", "Needs test.thing"):
            self.assertIn(wanted, found["lua/test.thing.md"])
        self.assertIn('<h3 id="test.thing-1"', found["lua.md"])


class Second(unittest.TestCase):
    """The pages of a file of the second format."""

    def test_class_page(self):
        doc = second(cls("lamp"), member("event lamp.lit()"), member("lamp:move(x: number)"),
                     member("lamp.name -> string"), member("lamp.on -> boolean"), cls("door"))
        found = made(doc)
        page = found["lua/lamp.md"]
        self.assertLess(page.index('id="all-fields"'), page.index('id="all-methods"'))
        self.assertLess(page.index('id="all-methods"'), page.index('id="all-events"'))
        for name in (".name", ":move", "lit"):
            self.assertIn(f"<code>{name}</code></h3>", page)
        for name in (".name", ":move()", "lit"):
            self.assertIn(f"<code>{name}</code></a>", page)
        self.assertIn('<span id="class-lamp">1.0.0</span>', page)
        self.assertIn('<div class="cwan-lua cwan-class">', page)
        self.assertIn('<h3 id="page-lamp"><span id="class-lamp"></span><a href="lua/lamp.md">', found["lua.md"])
        self.assertIn("<code>lamp:move()</code></a>", found["lua.md"])
        self.assertIn('<span id="class-door">', found["lua/door.md"])
        self.assertNotIn("<h3", found["lua/door.md"])
        self.assertEqual(found["lua.md"].count("<dl"), 1)

    def test_module_class(self):
        doc = second(cls("test.thing.lamp"), member("test.thing.lamp.name -> string"), member("test.thing.go()"),
                     module="test.thing 1")
        found = made(doc)
        self.assertIn('<a href="test.thing.md">test.thing</a>', found["lua/test.thing.lamp.md"])
        self.assertNotIn("use(&quot;", found["lua/test.thing.lamp.md"])
        self.assertNotIn('id="test.thing.lamp.name"', found["lua/test.thing.md"])
        self.assertIn('<h3 id="class-test.thing.lamp"><a href="lua/test.thing.lamp.md">', found["lua.md"])

    def test_table_of(self):
        first = small(entry("event lamps.lit()"))
        self.assertEqual([p.slug for p in lua_pages.pages(first)], ["events"])
        doc = second(member("event lamps.lit()"))
        self.assertEqual([p.slug for p in lua_pages.pages(doc)], ["lamps"])
        self.assertIn('id="event-lamps.lit"', made(doc)["lua/lamps.md"])

    def test_words(self):
        sentence = "Give an event's name to"
        self.assertIn(sentence, made(small(entry("event lit()")))["lua/events.md"])
        doc = second(cls("lamp"), member("event lamp.lit(by: string, at: number)"))
        page = made(doc)["lua/lamp.md"]
        self.assertNotIn(sentence, page)
        self.assertEqual(page.count("<pre>"), 1)
        with words(events="Listen with {on}.", example="{name}:listen(function({args}) ... end)",
                   tables={"clock": "Another line."}):
            found = made(second(cls("lamp"), member("event lamp.lit(by: string, at: number)"),
                                member("clock.now() -> number")))
        self.assertIn("<p>Listen with <code>events.on</code>.</p>", found["lua/lamp.md"])
        self.assertIn("lamp.lit:listen(function(by, at) ... end)", found["lua/lamp.md"])
        self.assertIn("<p>Another line.</p>", found["lua/clock.md"])

    def test_settable(self):
        doc = second(cls("lamp"), member("lamp.color -> color", "set: host", "needs: test.paint", "cheats: on"),
                     member("lamp.watts -> number", "needs: test.paint"))
        page = made(doc)["lua/lamp.md"]
        line = re.sub(r"<[^>]+>", "", facts_of(page, "lamp.color"))
        self.assertEqual(line, "Read · Set: Needs cheats · Needs test.paint · Since 1.0.0")
        line = re.sub(r"<[^>]+>", "", facts_of(page, "lamp.watts"))
        self.assertEqual(line, "Read only · Since 1.0.0 · Needs test.paint")

    def test_two_permissions(self):
        doc = second(cls("lamp"), member("lamp:go()", "needs: test.move, test.paint"),
                     member("lamp:all()", "needs: a.one, b.two, c.three"),
                     member("lamp.watts -> number", "needs: test.move, test.paint"))
        page = made(doc)["lua/lamp.md"]
        self.assertEqual(facts_of(page, "lamp:go"), "Since 1.0.0 · Needs test.move and test.paint")
        self.assertEqual(facts_of(page, "lamp:all"), "Since 1.0.0 · Needs a.one, b.two and c.three")
        self.assertEqual(facts_of(page, "lamp.watts"), "Read only · Since 1.0.0 · Needs test.move and test.paint")
        # A file of the first format shows the line as it is written.
        first = small(entry("lamp()").replace("- works for: host\n", "- works for: host\n- needs: a, b\n"))
        self.assertIn("Needs a, b", made(first)["lua/global-calls.md"])

    def test_cheats(self):
        entries = [cls("lamp"), member("lamp.color -> color", "set: host", "cheats: on")]
        entries += [member(f"lamp:go{n}()", "cheats: on" if not n else "needs: test.go") for n in range(3)]
        found = made(second(*entries))
        page, overview = found["lua/lamp.md"], found["lua.md"]
        self.assertIn(lua_pages.CHEATS, facts_of(page, "lamp:go0"))
        table = page.split("<table", 1)[1].split("</table>", 1)[0]
        self.assertEqual(table.count(lua_pages.CHEATS), 1)
        listed = overview.split('<dl class="jumplist', 1)[1]
        self.assertEqual(listed.count(lua_pages.CHEATS), 1)
        self.assertIn("**Needs cheats**", overview)
        self.assertNotIn("**Needs cheats**", made(second(member("clock.now() -> number")))["lua.md"])

    def test_type_links(self):
        doc = second(cls("test.thing.lamp"), cls("test.thing.item"),
                     member('test.thing.item.kind -> "test.thing.lamp" | test.thing.lamp'),
                     member("test.thing.item.all -> test.thing.lamp[]"),
                     member("test.thing.item:put(lamp: test.thing.lamp, ...: any) -> test.thing.item"),
                     module="test.thing 1")
        page = made(doc)["lua/test.thing.item.md"]
        link = '<a href="test.thing.lamp.md#class-test.thing.lamp">test.thing.lamp</a>'
        self.assertIn(f"<dt><code>lamp</code> {link}</dt>", page)
        self.assertIn(f"<dt>{link}[]</dt>", page)
        self.assertIn(f"<dt>&quot;test.thing.lamp&quot; | {link}</dt>", page)
        self.assertIn("<dt><code>...</code> any</dt>", page)
        self.assertNotIn('href="test.thing.item.md', page)  # no link to itself
        self.assertEqual(lua_pages.type_html("lamp: lamp", {"lamp": ("lamp", "lamp.md")}, "x"),
                         'lamp: <a href="lamp.md">lamp</a>')
        first = small(entry("task.run(fn: task)"))
        self.assertNotIn("<a href=\"task.md", made(first)["lua/task.md"])

    def test_type_links_two_majors(self):
        head = "# Script calls: Test Mod 1.0.0\n\nFormat: 2\n\n"
        section = cls("test.thing.lamp") + member("test.thing.go() -> test.thing.lamp")
        doc = script_calls.parse(head + "## test.thing 1\n\n" + section + "## test.thing 2\n\n" + section)
        found = made(doc)
        self.assertIn('<a href="test.thing.lamp.md#class-test.thing.lamp">', found["lua/test.thing.md"])
        self.assertIn('<a href="test.thing.lamp-1.md#class-test.thing.lamp@1">', found["lua/test.thing-1.md"])

    def test_maybe_nil(self):
        head = "clock.now() -> number | nil"
        self.assertIn("May be nil.", made(second(member(head)))["lua/clock.md"])
        self.assertNotIn("May be nil.", made(small(entry(head)))["lua/clock.md"])
        self.assertNotIn("May be nil.", made(second(member("clock.now() -> {a: x | nil}")))["lua/clock.md"])


class Gone(unittest.TestCase):
    """Calls of older versions that have other names, with invented ones."""
    rows = [("horn.blow", "lamp:flash()"), ("clock.stop", "gone"), ("clock.now", "clock.time()"),
            ("event horn_blown", "event lamp.lit")]

    def doc(self):
        return second(member("clock.now() -> number"))

    def test_gone(self):
        with words(changes=("other", "Other names")):
            found = lua_pages.files(self.doc(), None, None, site, gone=self.rows)[0]
        page, overview = found["lua/other.md"], found["lua.md"]
        self.assertEqual(ids(page), ["from-clock", "from-events", "from-horn"])
        self.assertIn("<tr><td><code>horn.blow</code></td><td>lamp:flash()</td></tr>", page)
        for ident, table in (("horn.blow", "horn"), ("event-horn_blown", "events"), ("clock.stop", "clock")):
            self.assertIn(f'<dt id="{ident}"><a href="lua/other.md#from-{table}">', overview)
        self.assertIn('id="from-clock"', found["lua/clock.md"])  # a page that stays
        self.assertNotIn("clock.time()", page + overview + found["lua/clock.md"])  # its call is still there
        self.assertIn("  href: other.md", found["lua/toc.yml"])

    def test_as_before(self):
        before = made(self.doc())
        with words(changes=("other", "Other names")):
            self.assertEqual(made(self.doc()), before)
        with words(changes=None):
            self.assertEqual(lua_pages.files(self.doc(), None, None, site, gone=self.rows)[0], before)

    def test_article(self):
        article = "# Update a pack\n\nSee [the first script](../../../lua-first-script.md).\n"
        for doc in (self.doc(), small(entry("a.b(x number)"))):  # both formats, and no list of old names
            found = lua_pages.files(doc, None, None, site, article=article)[0]
            self.assertIn('title: "Update a pack"', found["lua/from-1.1.md"])
            self.assertIn(article, found["lua/from-1.1.md"])
            self.assertNotIn("Every old name", found["lua/from-1.1.md"])
            self.assertIn("  href: from-1.1.md", found["lua/toc.yml"])
        found = lua_pages.files(self.doc(), None, None, site, gone=self.rows, article=article)[0]
        page = found["lua/from-1.1.md"]
        self.assertLess(page.index(article), page.index("## Every old name"))
        self.assertEqual(ids(page), ["from-clock", "from-events", "from-horn"])
        self.assertIn('<a href="lua/from-1.1.md#from-horn">', found["lua.md"])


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

    def test_marks(self):
        """Only an entry that isn't the same for players without mods has a mark, and a banner on its page."""
        found = made(second(member("a.one()", mark="host"), member("a.two()"), member("a.three()", mark="modded-only")))
        page = found["lua/a.md"]
        self.assertEqual(page.count('class="cwan-nomods"'), 1)
        self.assertLess(page.index('<h3 id="a.three"'), page.index('class="cwan-nomods"'))
        self.assertEqual(found["lua.md"].count(">modkit-only</span>"), 1)
        for path in ("lua.md", "lua/a.md"):
            self.assertNotRegex(found[path], "cwan-mark-(everyone|host)")
        self.assertNotIn("less without mods", found["lua.md"])
        self.assertNotIn("What the marks", made(second(member("a.one()")))["lua/a.md"])

    def test_kept_intro(self):
        """The intro doesn't explain a mark that isn't shown."""
        overview = made(*kept())["lua.md"]
        self.assertNotIn("A call marked", overview)
        self.assertIn("Only the host's PC runs packs. A player handle", overview.replace("&#x27;", "'"))

    def test_marks_of_a_field(self):
        """When only setting a field differs, the mark and the banner say so."""
        page = made(second(cls("lamp"), member("lamp.color -> color", "set: modded-only"),
                           *(member(f"lamp:go{n}()") for n in range(3))))["lua/lamp.md"]
        self.assertIn("Setting this doesn&#x27;t work for players who join without mods", page)
        table = page.split("<table", 1)[1].split("</table>", 1)[0]
        self.assertIn('Set: <span class="cwan-mark cwan-mark-modded-only">', table)
        self.assertEqual(table.count("cwan-mark"), 2)
        self.assertNotIn("<td></td>", table)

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
