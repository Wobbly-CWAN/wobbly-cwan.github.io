"""editions.py on two small metadata sets: fixtures/editions/{steam,gamepass}."""
import contextlib
import io
import os
import shutil
import tempfile
import unittest

import editions

FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "editions")


class Editions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.steam, self.gamepass = os.path.join(tmp.name, "steam"), os.path.join(tmp.name, "gamepass")
        shutil.copytree(os.path.join(FIXTURES, "steam"), self.steam)
        shutil.copytree(os.path.join(FIXTURES, "gamepass"), self.gamepass)
        self.page = os.path.join(self.steam, "editions.md")

    def run_merge(self, gamepass=None):
        with contextlib.redirect_stdout(io.StringIO()):
            editions.main(["--steam", self.steam, "--gamepass", gamepass or self.gamepass, "--diff-page", self.page,
                           "--title", "Lib", "--version", "1.0", "--uid", "lib-editions"])
        return editions.Set(self.steam)

    def mark(self, merged, uid):
        value = merged.items[uid]["cwanEdition"]
        return value and value["label"]

    def test_marks(self):
        merged = self.run_merge()
        for uid, item in merged.items.items():
            self.assertIn("cwanEdition", item, uid)
        for uid, label in (("N.Menu", False), ("N.Menu.Same(System.String)", False), ("N", False),
                           ("N.Menu.Add(Bep.Plugin)", "Differs on Game Pass"), ("N.Menu.Id", "Differs on Game Pass"),
                           ("N.Menu.Log", "Steam only"), ("N.Menu.Unload", "Game Pass only"),
                           ("N.Base", "Differs on Game Pass"), ("N.Plugin", "Game Pass only"),
                           ("N.Plugin.Load", "Game Pass only")):
            self.assertEqual(self.mark(merged, uid), label, uid)
        self.assertNotIn("N.Menu.Add(N.Plugin)", merged.items)
        self.assertEqual(merged.items["N.Menu.Add(Bep.Plugin)"]["cwanEdition"]["notes"],
                         ["mod: Bep.Plugin on Steam, N.Plugin on Game Pass"])
        self.assertEqual(merged.items["N.Menu.Id"]["cwanEdition"]["notes"],
                         ["returns: System.Guid on Steam, Il2.Guid on Game Pass"])

    def test_plain_note_for_the_plugin_type_only(self):
        plugin = ("mod", "BepInEx.BaseUnityPlugin", "ModdingToolkit.UnityPlugin")
        action = ("value", "System.Action{ModdingToolkit.ModVehicle,BepInEx.BaseUnityPlugin}",
                  "System.Action{ModdingToolkit.ModVehicle,ModdingToolkit.UnityPlugin}")
        guid = ("returns", "System.Guid", "Il2CppSystem.Guid")
        self.assertEqual(editions.plain_note([plugin]), [editions.SAME_CALL])
        self.assertEqual(editions.plain_note([action]), [editions.SAME_CALL])
        self.assertEqual(editions.plain_note([("base class", plugin[1], plugin[2])]), [editions.SAME_BASE])
        self.assertEqual(editions.plain_note([plugin, guid]), [])
        self.assertEqual(editions.plain_note([guid]), [])
        self.assertEqual(editions.plain_note([]), [])

    def test_names_stay_words(self):
        path = os.path.join(self.steam, "N.Menu.yml")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        with open(path, "w", encoding="utf-8") as f:
            f.write(text.replace("nameWithType: Menu.Same", "nameWithType: Menu.Same\n  name: On"))
        self.assertEqual(self.run_merge().items["N.Menu.Same(System.String)"]["name"], "On")

    def test_framework_only_interface_is_no_difference(self):
        path = os.path.join(self.steam, "N.Same0.yml")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        with open(path, "w", encoding="utf-8") as f:
            f.write(text.replace("content: class Same0", "content: 'class Same0 : Attribute, _Attribute'\n"
                                 "  implements:\n  - System.Runtime.InteropServices._Attribute"))
        other = os.path.join(self.gamepass, "N.Same0.yml")
        with open(other, encoding="utf-8") as f:
            text = f.read()
        with open(other, "w", encoding="utf-8") as f:
            f.write(text.replace("content: class Same0", "content: 'class Same0 : Attribute'"))
        merged = self.run_merge()
        self.assertEqual(self.mark(merged, "N.Same0"), False)
        with open(self.page, encoding="utf-8") as f:
            self.assertNotIn("N.Same0", f.read())
        self.assertEqual(self.mark(merged, "N.Base"), "Differs on Game Pass")

    def test_additions(self):
        merged = self.run_merge()
        self.assertIn("N.Menu.Unload", merged.items["N.Menu"]["children"])
        self.assertEqual(merged.items["N.Menu"]["children"], sorted(merged.items["N.Menu"]["children"]))
        self.assertIn("N.Menu.Unload", [r["uid"] for r in merged.docs["N.Menu.yml"]["references"]])
        self.assertEqual(merged.items["N"]["children"], sorted(merged.items["N"]["children"]))
        self.assertIn("N.Plugin", merged.items["N"]["children"])
        self.assertIn("N.Plugin", [r["uid"] for r in merged.docs["N.yml"]["references"]])
        self.assertEqual([e["name"] for e in merged.docs["toc.yml"]["items"][0]["items"]], ["Base", "Menu", "Plugin", *(f"Same{n}" for n in range(10))])
        self.assertEqual(merged.first_line["toc.yml"], "### YamlMime:TableOfContent")

    def test_page(self):
        self.run_merge()
        with open(self.page, encoding="utf-8") as f:
            page = f.read()
        self.assertIn("uid: lib-editions", page)
        for row in ("- [`Plugin`](xref:N.Plugin)", "- [`Menu.Unload`](xref:N.Menu.Unload)",
                    "- [`Menu.Log`](xref:N.Menu.Log)", "- [`Menu.Add`](xref:N.Menu.Add%28Bep.Plugin%29)",
                    "`System.Guid` on Steam, `Il2.Guid` on Game Pass: 1 member",
                    "- [`Base`](xref:N.Base): `Bep.Plugin` on Steam, `N.Plugin` on Game Pass"):
            self.assertIn(row, page)

    def test_empty_game_pass_set_fails(self):
        with self.assertRaises(SystemExit) as raised:
            self.run_merge(os.path.join(self.steam, "nothing"))
        self.assertTrue(raised.exception.code)

    def test_two_different_libraries_fail(self):
        for n in range(10):
            os.remove(os.path.join(self.gamepass, f"N.Same{n}.yml"))
        with self.assertRaises(SystemExit) as raised:
            self.run_merge()
        self.assertIn("share only", raised.exception.code)

    def test_no_page_when_equal(self):
        same = os.path.join(os.path.dirname(self.steam), "same")
        shutil.copytree(self.steam, same)
        with open(self.page, "w") as f:
            f.write("left over")
        merged = self.run_merge(same)
        self.assertFalse(os.path.exists(self.page))
        self.assertEqual({i["cwanEdition"] for i in merged.items.values()}, {False})


if __name__ == "__main__":
    unittest.main()
