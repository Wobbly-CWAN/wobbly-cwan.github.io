"""lua_calls.py: the list of calls with other names, with invented ones."""
import os
import tempfile
import unittest

import lua_calls
import script_calls


def words(prefix, count):
    return [f"{prefix}.n{n}" for n in range(count)]


def quoted(names):
    return ", ".join(f'"{n}"' for n in names)


def allowlist_cs(body, source):
    os.makedirs(os.path.join(source, "WobblyScript", "Core"))
    with open(os.path.join(source, "WobblyScript", "Core", "Allowlist.cs"), "w", encoding="utf-8") as f:
        f.write("internal static class Allowlist\n{\n" + body + "\n}\n")


def two_lists(lua, core, join="Names = Lua.Concat(Core).ToArray();"):
    return (f"public static readonly string[] Lua =\n{{\n{lua}\n}};\n"
            f"public static readonly string[] Core =\n{{\n{core}\n}};\n"
            f"public static readonly string[] {join}")


class Allowed(unittest.TestCase):
    def read(self, body):
        with tempfile.TemporaryDirectory() as source:
            allowlist_cs(body, source)
            return lua_calls.allowlist(source), lua_calls.lua_list(source)

    def test_one_list(self):
        names = words("string", 100)
        found, lua = self.read("public static readonly string[] Names =\n{\n" + quoted(names) + ",\n};")
        self.assertEqual((found, lua), (names, None))

    def test_two_lists(self):
        lua, core = words("string", 90), words("events", 10)
        found = self.read(two_lists(quoted(lua) + ",", quoted(core) + ","))
        self.assertEqual(found, (lua + core, lua))

    def test_comments_are_no_names(self):
        lua, core = words("string", 90), words("events", 10)
        body = two_lists(f'// not "a.b" }};\n/* nor "c.d"\n and "e.f" }}; */ {quoted(lua)}, // "g.h"',
                         f'/// <summary>"i.j"</summary>\n{quoted(core)}')
        body = '// Names = { "k.l" };\n' + body
        self.assertEqual(self.read(body), (lua + core, lua))

    def test_too_few(self):
        for case, body in {"one list": 'public static readonly string[] Names = { "a.b" };',
                           "two lists": two_lists('"a.b"', '"c.d"'),
                           "no Core": two_lists(quoted(words("a", 100)), ""),
                           "joined otherwise": two_lists(quoted(words("a", 100)), quoted(words("b", 5)),
                                                         "Names = Lua.Concat(Core).Concat(More).ToArray();"),
                           "no list": ""}.items():
            with self.subTest(case=case), self.assertRaises(SystemExit) as caught:
                self.read(body)
            self.assertIn("Allowlist.cs", str(caught.exception))
            self.assertIn("at least 100", str(caught.exception))


class OwnNames(unittest.TestCase):
    DOC = script_calls.parse("# Script calls: T 1.0.0\n\nFormat: 2\n\n## core 1\n\n"
                             "### log.info(text: string)\n- since: 1.0.0\n- works for: host\n\nText.\n")

    def test_one_list_takes_what_the_file_lacks(self):
        names = ["log.info", "string.len", "events.on", "assert", "wait", "<string>.__index"]
        self.assertEqual(lua_calls.own_names(names, self.DOC), ["string.len", "events.on", "wait"])

    def test_two_lists_take_lua_only(self):
        names = ["string.len", "log.info", "assert", "events.on", "wait"]
        self.assertEqual(lua_calls.own_names(names, self.DOC, ["string.len", "log.info", "assert"]), ["string.len"])


class OldNames(unittest.TestCase):
    def read(self, data):
        with tempfile.TemporaryDirectory() as source:
            os.mkdir(os.path.join(source, "docs"))
            if data is not None:
                with open(os.path.join(source, "docs", "old-names.tsv"), "wb") as f:
                    f.write(data if isinstance(data, bytes) else data.encode())
            return lua_calls.old_names(source)

    def test_good(self):
        rows, notes = self.read("old\tnew\r\nhorn.blow\tlamp:flash()\r\nevent horn_blown\tAsk the lamp instead.\r\n")
        self.assertEqual(rows, [("horn.blow", "lamp:flash()"), ("event horn_blown", "Ask the lamp instead.")])
        self.assertEqual(notes, [])

    def test_bad_rows(self):
        for case, row in {"no tab": "horn.blow", "two tabs": "a\tb\tc", "no old": "\tb", "no new": "a\t ",
                          "not a name": "Horn Blow\tb", "twice": "horn.stop\tc", "empty": ""}.items():
            with self.subTest(case=case):
                rows, notes = self.read(f"old\tnew\nhorn.stop\tb\n{row}\nbell\td\n")
                self.assertEqual(rows, [("horn.stop", "b"), ("bell", "d")])
                self.assertEqual(len(notes), 1)
                self.assertIn("old-names.tsv:3: ", notes[0])

    def test_too_big(self):
        for case, data in {"bytes": "old\tnew\na\t" + "x" * (64 * 1024),
                           "rows": "old\tnew\n" + "".join(f"a{n}\tb\n" for n in range(501)),
                           "not UTF-8": b"old\tnew\na\t\xff\xfe\n"}.items():
            with self.subTest(case=case):
                rows, notes = self.read(data)
                self.assertEqual((rows, len(notes)), ([], 1))
        self.assertEqual(len(self.read("old\tnew\n" + "".join(f"a{n}\tb\n" for n in range(500)))[0]), 500)

    def test_no_file(self):
        self.assertEqual(self.read(None), ([], []))


if __name__ == "__main__":
    unittest.main()
