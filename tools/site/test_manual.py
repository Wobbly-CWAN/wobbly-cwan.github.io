import io
import os
import re
import shutil
import struct
import sys
import tempfile
import time
import unittest
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402
import chrome  # noqa: E402
import manual  # noqa: E402
from markdown_it.token import Token  # noqa: E402
from PIL import Image  # noqa: E402

SOURCE = manual.Repo("Own", "Mod", "docs", "v1.0", "https://github.com/Own/Mod/tree/HEAD/docs")
PAGES = {"README.md": "", "other.md": "other"}
PICTURE = ('<picture><source type="image/webp" srcset="../../../img/M/a-480.webp 480w"><img class="mpic" '
           'src="../../../img/M/a-480.jpg" alt="{}"></picture>')


def context(current="README.md", show=None):
    have = {"images/ok.png"}
    show = show or (lambda path, alt: PICTURE.format(manual.esc(alt)) if path in have else None)
    return manual.Context(SOURCE, PAGES, current, show)


def page_of(body, pages=(("Start", "./"), ("Other", "other/")), current=0):
    main = manual.page_main("Mod", "../../", "../", list(pages), current, "Title", "Somebody", "1.0",
                            "https://github.com/Own/Mod/blob/v1.0/docs/README.md", body)
    return build.Pages.document(None, "../../../", "mods", "T", "D", main)


class Found(manual.HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.tags = []
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, {k: v or "" for k, v in attrs}))

    def of(self, tag, attr):
        return [a.get(attr) for t, a in self.tags if t == tag]


class SanitiserTest(unittest.TestCase):
    """The rows of the plan's table of hostile input."""

    def render(self, text, **kwargs):
        rendered = manual.render(text, context(**kwargs))
        self.assertEqual(manual.audit(page_of(rendered.html)), [], text[:200])
        found = Found(rendered.html)
        for tag, attrs in found.tags:
            self.assertIn(tag, manual.BODY_TAGS)
            for name in attrs:
                self.assertIn(name, ("href", "rel", "src", "srcset", "type", "class", "id", "alt", "start"), text[:200])
        return rendered, found

    def test_scheme_in_capitals_is_written_small(self):
        r = manual.render("[x](HTTPS://Example.com/a) [y](HtTpS://example.com)", context())
        self.assertIn('href="https://Example.com/a"', r.html)
        self.assertIn('href="https://example.com"', r.html)
        self.assertEqual(manual.audit(page_of(r.html)), [])

    def test_many_equal_headings_are_fast(self):
        began = time.monotonic()
        r = manual.render("# a\n" * 40000 + "#\n" * 40000, context())
        self.assertLess(time.monotonic() - began, 10)
        ids = [ident for _, _, ident in r.headings]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(ids[:3], ["a-1", "a-2", "a-3"])

    def test_01_script_everywhere(self):
        s = "<script>alert(1)</script>"
        for text in (s, f"a {s} b", f"- {s}", f"> {s}", f"| a |\n|---|\n| {s} |"):
            r, _ = self.render(text)
            self.assertNotIn("<script", r.html)
            self.assertIn("&lt;script&gt;", r.html)

    def test_02_raw_html(self):
        for s in ('<img src=x onerror=alert(1)>', '<svg onload=alert(1)>', '<iframe src=https://evil.example>',
                  '<object data=x>', '<embed src=x>', '<form action="https://evil.example">',
                  '<base href="https://evil.example/">', '<meta http-equiv=refresh content="0;url=//evil.example">',
                  '<link rel=stylesheet href=https://evil.example/a.css>', '<style>body{display:none}</style>',
                  '<!-- comment -->', '<a href="javascript:alert(1)">x</a>'):
            for text in (s, f"a {s} b"):
                r, found = self.render(text)
                self.assertEqual([t for t, _ in found.tags if t not in ("p",)], [], text)
                self.assertIn("&lt;", r.html)

    def test_03_bad_links(self):
        for text in ("[x](javascript:alert(1))", "[x](JaVaScRiPt:alert(1))", "[x](&#106;avascript:alert(1))",
                     "[x](java\tscript:alert(1))", "[x](vbscript:x)", "[x](data:text/html;base64,PHNjcmlwdD4=)",
                     "[x](file:///etc/passwd)", "[x](//evil.example/a)", "[x](http://plain.example)",
                     "[x](mailto:a@b.example)", "<javascript:alert(1)>", "[x][r]\n\n[r]: javascript:alert(1)",
                     "<http://plain.example>", "<a@b.example>", "[x](\\\\evil.example)", "[x](https:/nohost)"):
            _, found = self.render(text)
            self.assertEqual(found.of("a", "href"), [], text)

    def test_03_percent_encoded_tab_stays_in_the_repo(self):
        _, found = self.render("[x](java%09script:alert(1))")
        for href in found.of("a", "href"):
            self.assertTrue(href.startswith("https://github.com/Own/Mod/blob/v1.0/docs/"), href)

    def test_04_title_is_dropped(self):
        r, found = self.render('[x](https://ok.example "t\\" onmouseover=\\"alert(1)")')
        self.assertEqual(found.tags[1], ("a", {"href": "https://ok.example", "rel": manual.REL}))
        self.assertNotIn("onmouseover", r.html)

    def test_05_pictures_from_elsewhere(self):
        for src in ("https://tracker.example/p.gif", "//evil.example/p.png", "../../../../etc/passwd",
                    "images/../../secret.png", "/outside/folder.png", "images/missing.png",
                    "%2e%2e/%2e%2e/x.png", "images/ok.svg", "data:image/png;base64,AAAA"):
            r, found = self.render(f"![alt words]({src})")
            self.assertEqual(found.of("img", "src"), [], src)
            self.assertIn("alt words", r.html)
        r, found = self.render("![x](data:image/svg+xml,<svg onload=alert(1)>)")
        self.assertEqual(found.of("img", "src"), [])
        self.assertNotIn("<svg", r.html)

    def test_06_alt_is_escaped(self):
        r, found = self.render('![a"><script>alert(1)</script>](images/ok.png)')
        self.assertEqual(found.of("img", "alt"), ['a"><script>alert(1)</script>'])
        self.assertNotIn("<script", r.html)

    def test_07_heading_ids(self):
        r, _ = self.render('# T\n\n## A "heading" <b>x</b> onclick=1\n\n## Same\n\n## Same\n\n## Main\n\n## Search\n\n## ???\n\n# Again')
        ids = [ident for _, _, ident in r.headings]
        for ident in ids:
            self.assertRegex(ident, r"^[\w-]+$")
        self.assertEqual(ids[1:], ["same", "same-1", "main-1", "search-1", "-1", "again"])
        self.assertEqual((r.title, r.headings[-1][0]), ("T", 2))
        self.assertNotIn("<h1", r.html)

    def test_07_frame_ids_match_the_frame(self):
        with open(chrome.__file__, encoding="utf-8") as f:
            written = set(re.findall(r'\bid="([\w-]+)"', f.read()))
        written |= {a["id"] for _, a in Found(page_of("")).tags if "id" in a}
        self.assertEqual(written, set(manual.FRAME_IDS))

    def test_08_code_is_text(self):
        r, _ = self.render('``` "><script>alert(1)</script>\n<img src=https://x.example/a.png>\nurl(https://x.example)\n```')
        self.assertEqual(r.html.strip(), "<pre><code>&lt;img src=https://x.example/a.png&gt;\n"
                                         "url(https://x.example)\n</code></pre>")

    def test_09_entities_and_control_characters(self):
        r, _ = self.render("&lt;script&gt; a\x00b\u202ec\x07d &#x202e;e &#0;\n\n## h\u2066i")
        self.assertIn("&lt;script&gt;", r.html)
        for bad in ("\x00", "\u202e", "\x07", "\u2066"):
            self.assertNotIn(bad, r.html + r.first_paragraph + str(r.headings))

    def test_09_front_matter_and_bom(self):
        r = manual.render(b"\xef\xbb\xbf---\r\ntitle: no\r\n---\r\n# Yes\r\n\r\ntext \xff", context())
        self.assertEqual((r.title, r.first_paragraph), ("Yes", "text \ufffd"))

    def test_10_no_link_above_the_repo(self):
        for text in ("[x](../../../../etc/passwd)", "[x](..%2f..%2f..%2fetc/passwd)", "[x](docs\\..\\..\\x)",
                     "[x](../..)", "[x](%2e%2e/%2e%2e/x)"):
            _, found = self.render(text)
            self.assertEqual(found.of("a", "href"), [], text)

    def test_11_links_inside(self):
        text = "[a](other.md) [b](./other.md#part) [c](README.md) [d](../CHANGELOG.md) [e](/LICENSE) [f](#here)"
        r, found = self.render(text)
        repo = "https://github.com/Own/Mod/blob/v1.0/"
        self.assertEqual(found.of("a", "href"),
                         ["other/", "other/#part", "./", repo + "CHANGELOG.md", repo + "LICENSE", "#here"])
        self.assertEqual(found.of("a", "rel"), [None, None, None, manual.REL, manual.REL, None])
        self.assertEqual(r.linked_pages, ["other.md", "README.md"])
        _, inner = self.render("[a](other.md) [c](README.md) [f](.)", current="other.md")
        self.assertEqual(inner.of("a", "href"), ["../other/", "../", "../"])

    def test_11_reserved_links(self):
        text = "[a](script-calls.md) [b](./lua-builtins.md#string) [c](other.md)"
        r, found = self.render(text)
        repo = "https://github.com/Own/Mod/blob/v1.0/docs/"
        self.assertEqual(found.of("a", "href"), [repo + "script-calls.md", repo + "lua-builtins.md#string", "other/"])
        self.assertEqual(found.of("a", "rel"), [manual.REL, manual.REL, None])
        self.assertEqual(r.linked_pages, ["other.md"])
        there = "../../../mod-development/reference/x/lua.html"
        rendered = manual.render(text, manual.Context(SOURCE, PAGES, "README.md", reference=there))
        self.assertEqual(manual.audit(page_of(rendered.html)), [])
        self.assertEqual(Found(rendered.html).of("a", "href"), [there, there + "#lua-builtins", "other/"])
        self.assertEqual(Found(rendered.html).of("a", "rel"), [None, None, None])

    def test_13_big_inputs(self):
        for text in ("[" * 50000, ">" * 5000 + " x", "*" * 5000 + "a" + "*" * 5000, "- " * 5000 + "x",
                     "word " * 40000, "a" * 200000, "![" * 20000, "`" * 30000, "<" * 50000):
            began = time.monotonic()
            self.render(text)
            self.assertLess(time.monotonic() - began, 5, text[:20])

    def test_14_table_alignment(self):
        r, found = self.render("| a | b | c |\n|:--|:-:|--:|\n| 1 | 2 | 3 |")
        self.assertEqual(found.of("th", "class"), ["ta-l", "ta-c", "ta-r"])
        self.assertEqual(found.of("td", "class"), ["ta-l", "ta-c", "ta-r"])
        self.assertNotIn("style", r.html)
        self.assertIn('<div class="mtable"><table>', r.html)

    def test_15_unknown_token_is_text(self):
        for kind in ("weird", "weird_open", "weird_close", "html_block"):
            token = Token(kind, "script", 0, content="<script>alert(1)</script>")
            writer = manual.Writer(context())
            for html_out in (writer.blocks([token]), writer.inline([token])):
                self.assertEqual(html_out, "&lt;script&gt;alert(1)&lt;/script&gt;", kind)

    def test_16_audit_reports(self):
        self.assertEqual(manual.audit(page_of("<p>ok</p>")), [])
        for bad in ("<script>alert(1)</script>", '<script src="../assets/site.js"></script>',
                    '<p onclick="x()">a</p>', '<p style="x">a</p>', '<img src="https://evil.example/a.png">',
                    '<img src="//evil.example/a.png">', '<img src="\\\\evil.example/a.png">',
                    '<source srcset="a.png 1w, https://evil.example/b.png 2w">', '<a href="https://evil.example">a</a>',
                    '<a href="http://evil.example" rel="nofollow noopener noreferrer ugc">a</a>',
                    '<a href="javascript:alert(1)">a</a>', "<iframe></iframe>", "<svg></svg>", "<base href=x>",
                    '<link rel="stylesheet" href="a.css">', '<meta http-equiv="refresh" content="0">',
                    "<form></form>", "<input>", "<style></style>", "<button>x</button>"):
            self.assertNotEqual(manual.audit(page_of(bad)), [], bad)

    def test_frame_tags_are_the_frames(self):
        tags = {t for t, _ in Found(page_of("")).tags}
        self.assertEqual(tags, manual.FRAME_TAGS)

    def test_notes_lists_and_quotes(self):
        r, _ = self.render("> [!NOTE]\n> Read this.\n\n> [!CAUTION]\n\n> plain\n\n3. a\n4. b")
        self.assertIn('<div class="mnote mnote-note"><p class="mnote-t">Note</p>\n<p>Read this.</p>\n</div>', r.html)
        self.assertIn('<div class="mnote mnote-caution"><p class="mnote-t">Careful</p>\n</div>', r.html)
        self.assertIn("<blockquote>\n<p>plain</p>\n</blockquote>", r.html)
        self.assertIn('<ol start="3"><li>a</li><li>b</li></ol>', r.html)


class PictureTest(unittest.TestCase):
    """Row 12: what a picture file may be."""

    def save(self, image, kind, **options):
        buffer = io.BytesIO()
        image.save(buffer, kind, **options)
        return buffer.getvalue()

    def test_12_not_pictures(self):
        def chunk(name, data):
            return struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))

        huge = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 100000, 100000, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(b"\0")) + chunk(b"IEND", b""))
        for data in (b"<html><script>alert(1)</script>", b'<svg xmlns="http://www.w3.org/2000/svg"/>', huge, b"",
                     self.save(Image.new("RGB", (4, 4)), "BMP"), self.save(Image.new("RGB", (40, 40)), "PNG")[:50]):
            self.assertIsNone(manual.open_picture(data), data[:20])

    def test_12_transparency_and_exif(self):
        image = manual.open_picture(self.save(Image.new("RGBA", (8, 8), (0, 0, 0, 0)), "PNG"))
        self.assertEqual(image.getpixel((0, 0)), (255, 255, 255))
        exif = Image.Exif()
        exif[0x8825] = {1: "N", 2: (1.0, 2.0, 3.0)}
        data = self.save(Image.new("RGB", (600, 400), "red"), "JPEG", exif=exif)
        self.assertTrue(Image.open(io.BytesIO(data)).getexif().get_ifd(0x8825))
        out = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, out)
        build.Site(out).picture(None, "M", "1px", "a", image=manual.open_picture(data))
        files = os.listdir(os.path.join(out, "img", "M"))
        self.assertEqual(len(files), 4)
        for name in files:
            result = Image.open(os.path.join(out, "img", "M", name))
            self.assertFalse(dict(result.getexif()), name)


class SourceTest(unittest.TestCase):
    REPO = "https://github.com/Own/Mod"
    DOWNLOAD = "https://github.com/own/mod/releases/download/v1.0%2Bx/a.zip"

    def of(self, link, download=DOWNLOAD, config={}):
        return manual.source_of({"id": "Mod", "resources": {"manual": link}, "download": download}, config)

    def test_folders_of_the_mods_own_repo(self):
        for link, folder in ((self.REPO + "/tree/HEAD/docs", "docs"), (self.REPO + "/tree/main/docs/", "docs"),
                             (self.REPO + "/blob/HEAD/docs/README.md", "docs"),
                             (self.REPO + "/blob/HEAD/a/b/INDEX.MD", "a/b")):
            found = self.of(link)
            self.assertEqual((found.folder, found.tag, found.url), (folder, "v1.0+x", link))
        self.assertIsInstance(self.of(self.REPO + "/tree/HEAD/docs", [self.DOWNLOAD]), manual.Repo)

    def test_outside(self):
        for link in (self.REPO + "/blob/HEAD/README.md", self.REPO + "/wiki", "https://example.org/manual",
                     "https://github.com/Else/Mod/tree/HEAD/docs", self.REPO + "/tree/HEAD/..",
                     self.REPO + "/tree/HEAD/a/../b", self.REPO + "/tree/HEAD/a/b/c/d",
                     self.REPO + "/blob/HEAD/docs/other.md", self.REPO + "/tree/HEAD/docs?x=1",
                     self.REPO + "/tree/HEAD/do%2Fcs"):
            self.assertEqual(self.of(link), manual.Outside(link), link)
        link = self.REPO + "/tree/HEAD/docs"
        self.assertEqual(self.of(link, "https://example.org/a.zip"), manual.Outside(link))
        self.assertEqual(self.of(link, None), manual.Outside(link))
        self.assertEqual(self.of(link, config={"manuals_off": ["Mod"]}), manual.Outside(link))

    def test_nothing(self):
        for link in ("http://github.com/Own/Mod/tree/HEAD/docs", "javascript:alert(1)", "", None, 5, ["https://x"]):
            self.assertIsNone(self.of(link), link)
        self.assertIsNone(manual.source_of({"id": "Mod"}, {}))
        self.assertIsNone(manual.source_of({"id": "Mod", "resources": None}, {}))

    def test_page_names(self):
        start, pages, warnings = manual.page_names(["b.md", "readme.md", "Index.md", "a_b.md", "a b.md", "x/y.md", "p.png"])
        self.assertEqual(start, "readme.md")
        self.assertEqual(pages, {"readme.md": "", "Index.md": "index", "a b.md": "a-b", "b.md": "b"})
        self.assertEqual(len(warnings), 1)
        self.assertEqual(manual.title_from_name("kick-and_ban.md"), "Kick and ban")
        self.assertIsNone(manual.page_names(["a.md"])[0])

    def test_reserved_names_are_not_pages(self):
        start, pages, warnings = manual.page_names(["README.md", "Script-Calls.md", "lua-builtins.md", "other.md"])
        self.assertEqual((start, pages, warnings), ("README.md", {"README.md": "", "other.md": "other"}, []))
        self.assertIsNone(manual.page_names(["script-calls.md"])[0])


if __name__ == "__main__":
    unittest.main()
