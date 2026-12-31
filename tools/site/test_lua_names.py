"""Every script call the hand-written pages name exists in the WobblyScript release the reference is built from,
and the generated Lua calls overview has an anchor for it. And the anchors lua_pages.py adds on a small page."""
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
    "saving", "mode-tag", "map-things", "testing")) + ("examples.md",)
KEPT = os.path.join(SITE, "data", "script-calls", "WobblyScript")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,}).*?^ {0,3}\1[`~]* *$", re.M | re.S)
LUA_BLOCK = re.compile(r"^ {0,3}```lua[^\n]*\n(.*?)^ {0,3}```", re.M | re.S)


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


def dotted_events(keys):
    """The events whose name has a dot: a guide can name one like a call."""
    return [k[6:] for k in keys if k.startswith("event ") and "." in k]


class StaleCalls(unittest.TestCase):
    def test_named_calls_exist(self):
        if not os.path.isdir(SOURCE):
            self.skipTest("no _src/WobblyScript: build the site first")
        keys = [e.key for section in shown_doc().sections for e in section.entries]
        allowed = lua_calls.allowlist(SOURCE)
        events = dotted_events(keys)
        names = allowed + keys + events
        modules = {n.split(".")[0] for n in names if "." in n and not n.startswith("<")}
        methods = {k.split(":")[1] for k in keys if ":" in k}
        methods |= {n.split(".", 1)[1] for n in allowed if n.startswith("string.")}
        generated = read(PAGE, "lua.md")
        grants = permissions(SOURCE) - set(names)
        for page in PAGES:
            text = read(SITE, "mod-development", page)
            for call in sorted(set(named(text, modules)) - grants):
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


class Page(unittest.TestCase):
    def test_named(self):
        text = "Use `string.startsWith` or `mine.thing`.\n\n```lua\nlog.info(x.time.real)\n```\n"
        self.assertEqual(named(text, {"string", "log", "time"}), ["log.info", "string.startsWith"])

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
