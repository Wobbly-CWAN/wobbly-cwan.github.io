"""Every script call the hand-written pages name exists in the WobblyScript release the reference is built from,
and the generated Lua calls overview has an anchor for it. And the anchors lua_pages.py adds on a small page."""
import json
import os
import re
import tempfile
import unittest

import lua_calls
import lua_pages
import script_calls

SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
SOURCE = os.path.join(SITE, "_src", "WobblyScript")
PAGE = os.path.join(SITE, "mod-development", "reference", "wobblyscript")
PAGES = tuple(f"lua-{n}.md" for n in (
    "scripts", "first-script", "events-and-tasks", "players", "places", "things-and-goals", "vehicles-and-camera",
    "saving", "mode-tag", "map-things", "testing", "vehicle-names")) + ("examples.md",)
KEPT = os.path.join(SITE, "data", "script-calls", "WobblyScript")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,}).*?^ {0,3}\1[`~]* *$", re.M | re.S)
LUA_BLOCK = re.compile(r"^ {0,3}```lua[^\n]*\n(.*?)^ {0,3}```", re.M | re.S)
JSON_BLOCK = re.compile(r"^ {0,3}```json[^\n]*\n(.*?)^ {0,3}```", re.M | re.S)
# Names written like a call that are none, on the one page that writes them.
NOT_CALLS = {
    ("lua-places.md", "player.anchor"): "the start of a line of the log, quoted in the table of problems",
    ("lua-testing.md", "color.rde"): "a typo on purpose, to show what an error looks like",
}


def read(*path):
    with open(os.path.join(*path), encoding="utf-8") as f:
        return f.read()


def shown_doc():
    """The script-calls.md the page shows: the fetched one, or the kept copy when that can't be read."""
    try:
        return script_calls.parse(read(SOURCE, "docs", "script-calls.md"))
    except (OSError, script_calls.Refused):
        return script_calls.parse(read(KEPT, "script-calls.md"))


def named(text, modules):
    """module.name for the modules given, from backticked code and ```lua blocks."""
    code = [m[1] for m in re.finditer(r"^ {0,3}```lua[^\n]*\n(.*?)^ {0,3}```", text, re.M | re.S)]
    code += re.findall(r"`([^`\n]+)`", FENCE.sub("", text))
    found = re.findall(r"(?<![\w.])([a-z][a-z0-9_]*)\.([A-Za-z_]\w*)", "\n".join(code))
    return sorted({f"{module}.{name}" for module, name in found if module in modules})


def permissions(source):
    """The permission names of that release. A manifest lists them, and one can look like a call (players.control)."""
    try:
        return set(re.findall(r'"([a-z]+\.[a-z]+)"', read(source, "WobblyScript", "Core", "CorePermissions.cs")))
    except OSError:
        return set()


def colours(doc):
    """The ready-made colours, as the reference lists them in an entry's text: "... ready to use: `color.red`, ..."."""
    found = set()
    for section in doc.sections:
        for entry in section.entries:
            for sentence in re.findall(r"colours are ready to use:([^\n]*(?:\n(?!\n)[^\n]*)*)", entry.text):
                found |= set(re.findall(r"`(color\.[a-z]+)`", sentence.split(". ")[0]))
    return found


def own_settings(text):
    """settings.<id> for each setting of the wobblyscript.json shown on a page, whole or one setting's line: an
    object with an "id" and a setting's "type"."""
    found = set()
    for block in JSON_BLOCK.findall(text):
        for at in re.finditer(r"\{", block):
            try:
                value = json.JSONDecoder().raw_decode(block, at.start())[0]
            except ValueError:
                continue  # not a whole object
            if value.get("type") in ("toggle", "choice", "number") and isinstance(value.get("id"), str):
                found.add(f"settings.{value['id']}")
    return found


def calls_on(page, text, modules, ready, grants):
    """The names on a page that have to be calls of the reference."""
    skip = ready | grants | own_settings(text) | {name for where, name in NOT_CALLS if where == page}
    return sorted(set(named(text, modules)) - skip)


def dotted_events(keys):
    """The events whose name has a dot: a guide can name one like a call."""
    return [k[6:] for k in keys if k.startswith("event ") and "." in k]


class StaleCalls(unittest.TestCase):
    def test_named_calls_exist(self):
        if not os.path.isdir(SOURCE):
            self.skipTest("no _src/WobblyScript: build the site first")
        doc = shown_doc()
        keys = [e.key for section in doc.sections for e in section.entries]
        allowed = lua_calls.allowlist(SOURCE)
        events = dotted_events(keys)
        names = allowed + keys + events
        modules = {n.split(".")[0] for n in names if "." in n and not n.startswith("<")}
        methods = {k.split(":")[1] for k in keys if ":" in k}
        methods |= {n.split(".", 1)[1] for n in allowed if n.startswith("string.")}
        generated = read(PAGE, "lua.md")
        grants = permissions(SOURCE) - set(names)
        ready = colours(doc)
        for page, name in NOT_CALLS:
            with self.subTest(page=page, excepted=name):
                self.assertIn(name, read(SITE, "mod-development", page), "no longer there: take it out of NOT_CALLS")
        for page in PAGES:
            text = read(SITE, "mod-development", page)
            for call in calls_on(page, text, modules, ready, grants):
                with self.subTest(page=page, call=call):
                    self.assertIn(call, names)
                    self.assertIn(f'id="event-{call}"' if call in events else f'id="{call}"', generated)
            lua = "\n".join(LUA_BLOCK.findall(text))
            for event in re.findall(r'events\.on\("([^"]+)"', lua):
                with self.subTest(page=page, event=event):
                    self.assertIn(f"event {event}", keys)
                    self.assertIn(f'id="event-{event}"', generated)
            for method in re.findall(r"[\w\]\)]:([a-z_]\w*)\(", lua):
                with self.subTest(page=page, method=method):
                    self.assertIn(method, methods)


def vehicles_on(text):
    """(name, group, the game's name) for each row of the three tables of lua-vehicle-names.md."""
    found, group = [], None
    for line in text.splitlines():
        if line.startswith("## "):
            group = line[3:].lower()
        row = re.match(r"\| `(\w+)` \| (.*?) \|$", line)
        if row:
            found.append((row[1], group, row[2]))
    return sorted(found)


class VehicleNames(unittest.TestCase):
    def test_page_lists_the_releases_vehicles(self):
        if not os.path.isdir(SOURCE):
            self.skipTest("no _src/WobblyScript: build the site first")
        rows = [line.split("\t") for line in read(SOURCE, "WobblyScript", "Data", "spawnables.tsv").splitlines()
                if not line.startswith("#")]
        there = sorted({(r[0], r[2], r[4]) for r in rows if r[1] == "vehicle"})
        self.assertTrue(there, "no vehicles in spawnables.tsv")
        self.assertEqual(vehicles_on(read(SITE, "mod-development", "lua-vehicle-names.md")), there)


class Page(unittest.TestCase):
    def test_named(self):
        text = "Use `string.startsWith` or `mine.thing`.\n\n```lua\nlog.info(x.time.real)\n```\n"
        self.assertEqual(named(text, {"string", "log", "time"}), ["log.info", "string.startsWith"])

    def test_colours(self):
        doc = script_calls.parse("# Script calls: T 1.0.0\n\nFormat: 2\n\n## core 1\n\n### color.rgb(r: number) -> color\n"
                                 "- since: 1.0.0\n- works for: host\n\nMakes a colour.\n\nTwo colours are ready to use: "
                                 "`color.red` and\n`color.blue`. Not `color.teal`.\n")
        self.assertEqual(colours(doc), {"color.red", "color.blue"})

    def test_own_settings(self):
        text = ('```json\n{ "id": "pack",\n  "settings": [ { "id": "laps", "type": "number" } ] }\n```\n'
                '```json\n    { "id": "minutes", "type": "choice", "values": ["1"] },\n```\n'
                '```lua\nlocal x = { "id": "no", "type": "toggle" }\n```\n')
        self.assertEqual(own_settings(text), {"settings.laps", "settings.minutes"})

    def test_mistakes_stay(self):
        text = ('`color.red` `color.rde` `player.anchor` `settings.laps` `settings.lasp`\n\n'
                '```json\n{ "id": "laps", "type": "number" }\n```\n')
        modules = {"color", "player", "settings"}
        self.assertEqual(calls_on("examples.md", text, modules, {"color.red"}, set()),
                         ["color.rde", "player.anchor", "settings.lasp"])
        self.assertEqual(calls_on("lua-testing.md", text, modules, {"color.red"}, set()),
                         ["player.anchor", "settings.lasp"])

    def test_dotted_events(self):
        self.assertEqual(dotted_events(["event lamps.lit", "event lamp_lit", "lamp.name"]), ["lamps.lit"])

    def test_anchors(self):
        page = '<p>Intro <code>log.info(...)</code></p><table><tr><td><code>a.b</code></td></tr></table>'
        out, missing = lua_pages.anchor(page, ["log.info", "a.b", "string.sub"])
        self.assertIn('<p><a id="log.info"></a>Intro', out)
        self.assertIn('<td><a id="a.b"></a><code>', out)
        self.assertEqual(missing, ["string.sub"])
        self.assertIn('<li><a id="string.sub"></a>', out)

    def test_anchors_by_module_heading(self):
        page = ('<p>Intro <code>log.info(...)</code></p>'
                '<h3 id="string">String</h3><table><tr><td><code>len</code>, <code>sub</code></td><td>bounded</td></tr></table>'
                '<h3 id="math">Math</h3>\n<p>All functions and constants: constant.</p>'
                '<h3 id="other">Other</h3><p><code>floor</code> and <code>gone</code></p>'
                '<pre><code>modes.register{ id = &quot;x&quot; }\n</code></pre>')
        out, missing = lua_pages.anchor(page, ["log.info", "string.sub", "math.floor", "modes.register",
                                               "table.gone", "string.format"])
        self.assertIn('<td><a id="string.sub"></a><code>len</code>', out)
        self.assertIn('<p><a id="math.floor"></a>All functions', out)
        self.assertIn('<a id="modes.register"></a><pre>', out)
        self.assertEqual(missing, ["table.gone", "string.format"])


class KeptCopy(unittest.TestCase):
    def test_kept_copy_when_refused(self):
        calls, builtins = read(KEPT, "script-calls.md"), read(KEPT, "lua-builtins.md")
        tag = read(KEPT, "tag").strip()
        cases = {"mark": calls.replace("- works for: host", "- works for: nobody", 1),
                 "title": calls.replace(tag.removeprefix("v"), "9.9.9", 1),
                 "heading": calls.replace("\n### ", "\n### class x()\n\n### ", 1),
                 "list line": calls.replace("- works for: ", "- colour: red\n- works for: ", 1),
                 "not UTF-8": calls.encode() + b"\xff\xfe\n", "missing": None, "good": calls}
        for case, text in cases.items():
            with self.subTest(case=case), tempfile.TemporaryDirectory() as source:
                os.mkdir(os.path.join(source, "docs"))
                for name, content in (("script-calls.md", text), ("lua-builtins.md", builtins)):
                    if content is not None:
                        with open(os.path.join(source, "docs", name), "wb") as f:
                            f.write(content if isinstance(content, bytes) else content.encode())
                doc, _, shown, why = lua_calls.load(source, tag, KEPT)
                self.assertEqual((shown, doc.version), (tag, tag.removeprefix("v")))
                if case == "good":
                    self.assertIsNone(why)
                else:
                    self.assertTrue(why.startswith("docs/script-calls.md"), why)
                    self.assertNotIn(source, why)


if __name__ == "__main__":
    unittest.main()
