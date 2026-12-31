import json
import os
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import previews  # noqa: E402


def jpeg(width, height, extra=0):
    return b"\xff\xd8\xff\xc0\x00\x11\x08" + struct.pack(">HH", height, width) + b"\0" * (10 + extra)


def mp4(width, height):
    body = b"tkhd" + b"\0" * 76 + struct.pack(">II", width << 16, height << 16)
    return struct.pack(">I", len(body) + 4) + body


def still(name="a.jpg", **more):
    return {"file": name, "on": ["ModdingToolkit.A.B"], "alt": "A <b>", "taken": "ModdingToolkit 0.7.1", **more}


class PreviewTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = temp.name
        os.makedirs(os.path.join(self.root, previews.FOLDER))

    def put(self, name, data=None):
        with open(os.path.join(self.root, previews.FOLDER, name), "wb") as f:
            f.write(data if data is not None else jpeg(960, 540))

    def page(self, text, name="guide.md"):
        with open(os.path.join(self.root, "mod-development", name), "w", encoding="utf-8") as f:
            f.write(text)

    def errors(self, *entries):
        return "\n".join(previews.check(list(entries), self.root))

    def test_a_good_list(self):
        self.put("a.jpg")
        self.put("c.mp4", mp4(640, 268))
        self.put("c.jpg", jpeg(640, 268))
        clip = still("c.mp4", poster="c.jpg")
        self.page(previews.figure(clip, "previews/", self.root) + "\n<!-- preview: d.jpg -->\n")
        self.assertEqual(self.errors(still(), clip, still("d.jpg", pending=True, alt="")), "")

    def test_figures(self):
        self.put("a.jpg")
        self.assertEqual(previews.figure(still(caption="One & two"), "../", self.root),
                         '<figure class="cwan-preview"><img src="../a.jpg" alt="A &lt;b&gt;" width="960" '
                         'height="540" loading="lazy"><figcaption>One &amp; two</figcaption></figure>')
        self.put("c.mp4", mp4(640, 268))
        clip = previews.figure(still("c.mp4", poster="c.jpg"), "", self.root)
        self.assertIn('<video controls muted loop playsinline preload="none" poster="c.jpg" width="640" height="268"',
                      clip)
        self.assertNotIn("autoplay", clip)

    def test_each_failure(self):
        self.assertIn("no such file", self.errors(still()))
        self.put("a.jpg")
        self.assertIn("no alt text", self.errors(still(alt=" ")))
        self.assertIn("no 'taken'", self.errors(still(taken="")))
        self.assertIn("not in data/previews.json", self.errors())
        self.assertIn("listed twice", self.errors(still(), still()))
        self.assertIn("marked pending", self.errors(still(pending=True)))
        self.assertIn("on no page", self.errors(still(on=[])))
        self.put("a.jpg", jpeg(961, 540))
        self.assertIn("961 px wide", self.errors(still()))
        self.put("a.jpg", jpeg(960, 540, previews.STILL_BYTES))
        self.assertIn("bytes, at most 120000", self.errors(still()))

    def test_clips(self):
        self.put("c.mp4", mp4(642, 268))
        self.assertIn("needs a poster", self.errors(still("c.mp4")))
        self.put("c.jpg", jpeg(640, 268))
        self.assertIn("642 px wide", self.errors(still("c.mp4", poster="c.jpg")))

    def test_guides(self):
        self.put("a.jpg")
        self.page("<!-- preview: a.jpg -->\n")
        self.assertIn("only for a pending entry", self.errors(still()))
        self.page(previews.figure(still(), "previews/", self.root).replace(' loading="lazy"', ""))
        self.assertIn("should read", self.errors(still()))
        self.page(previews.figure(still(), "previews/", self.root))
        self.assertIn("no ready entry", self.errors())

    def test_figures_in_included_files(self):
        self.put("a.jpg")
        os.makedirs(os.path.join(self.root, "mod-development", "includes"))
        entry = still(on=[])
        figure = lambda prefix: previews.figure(entry, prefix, self.root)
        self.page(figure("previews/"), os.path.join("includes", "part.md"))
        self.assertIn("on no page", self.errors(entry))
        for name in ("one.md", "two.md"):
            self.page("[!INCLUDE [](includes/part.md)]\n", name)
        self.assertEqual(self.errors(entry), "")
        unlisted = self.errors()
        self.assertIn("one.md: a figure with no ready entry", unlisted)
        self.assertIn("two.md: a figure with no ready entry", unlisted)
        # The address counts from the page, not from includes/.
        self.page(figure("../previews/"), os.path.join("includes", "part.md"))
        self.assertIn("no ready entry", self.errors(entry))

    def test_weight_of_a_page_and_the_folder(self):
        entries = [still(f"{n}.jpg") for n in range(5)]
        for x in entries:
            self.put(x["file"], jpeg(960, 540, 110_000))
        self.page("".join(previews.figure(x, "previews/", self.root) for x in entries))
        self.assertIn("guide.md: ", self.errors(*entries))
        for n in range(60):
            self.put(f"x{n}.jpg", jpeg(1, 1, 110_000))
        self.assertIn("at most 6000000", self.errors(*entries))

    def test_older_versions_warn(self):
        built = [{"id": "toolkit", "ref": "v0.8.0"}]
        self.assertIn("was taken in ModdingToolkit 0.7.1", previews.older([still()], built)[0])
        self.assertEqual(previews.older([still(taken="ModdingToolkit 0.8.0")], built), [])

    def test_names_that_do_not_exist(self):
        self.put("a.jpg")
        folder = os.path.join(self.root, "mod-development", "reference", "toolkit")
        os.makedirs(folder)
        with open(os.path.join(folder, "ModdingToolkit.A.yml"), "w", encoding="utf-8") as f:
            f.write("### YamlMime:ManagedReference\nitems:\n- uid: ModdingToolkit.A\n- uid: ModdingToolkit.A.B``1(System.Int32)\n"
                    "- uid: ModdingToolkit.A.B\n")
        self.assertEqual(previews.apply([still()], [folder], self.root), [])
        items = previews_items(folder)
        self.assertEqual(items[0]["cwanPreview"], "")
        self.assertIn('src="../../previews/a.jpg"', items[1]["cwanPreview"])
        self.assertEqual(items[2]["cwanPreview"], "")
        self.assertEqual(previews.apply([still(on=["ModdingToolkit.Gone"])], [folder], self.root),
                         ["ModdingToolkit.Gone"])
        pages = os.path.join(self.root, "lua")
        os.makedirs(pages)
        with open(os.path.join(pages, "player.md"), "w", encoding="utf-8") as f:
            f.write('<h3 id="player:tint">')
        self.assertEqual(previews.lua_missing([still(on=["player:tint", "player:gone"])], pages), ["player:gone"])

    def test_the_list_of_the_site(self):
        self.assertEqual(previews.check(previews.load()), [])


def previews_items(folder):
    import editions
    return editions.Set(folder).docs["ModdingToolkit.A.yml"]["items"]


if __name__ == "__main__":
    unittest.main()
