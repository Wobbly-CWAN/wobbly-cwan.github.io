import datetime
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

import yaml
from html.parser import HTMLParser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402
import chrome  # noqa: E402
import guide  # noqa: E402
import guides  # noqa: E402
import holds  # noqa: E402
import manual  # noqa: E402


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.found = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in ("href", "src") and value:
                self.found.append(value)


class CatalogTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.meta = os.path.join(self.tmp, "meta")
        os.makedirs(self.meta)
        self.put("delisted.json", {"mods": {"Gone": {}}})
        self.put("builds.json", ["0.9.4.0", "1.0.0.2", "1.0.0.5", "1.1.0.0", "1.2.0.0"])
        self.mod("Old", "0.9")
        self.mod("Old", "0.10")
        self.mod("Gone", "1.0")
        self.mod("Twin", "1.0")
        self.mod("Twin-IL2CPP", "1.0")
        self.mod("Lib", "1.0", tags=["library"])
        self.mod("Helper", "1.0")

    def put(self, rel, data):
        path = os.path.join(self.meta, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            json.dump(data, f)

    def mod(self, ident, version, abstract="Short.", **extra):
        self.put(f"{ident}/{ident}-{version}.ckan",
                 dict({"identifier": ident, "name": ident, "version": version, "abstract": abstract}, **extra))

    def listed(self, **config):
        return build.listed_mods(self.meta, dict({"helpers": ["Helper"]}, **config))

    def test_newest_version(self):
        self.assertEqual(self.listed()["Old"]["version"], "0.10")

    def test_delisted_helper_and_library_are_absent(self):
        self.assertEqual(sorted(self.listed()), ["Old", "Twin"])

    def test_twin_gives_game_pass_and_no_entry(self):
        mods = self.listed()
        self.assertTrue(mods["Twin"]["gamepass"])
        self.assertFalse(mods["Old"]["gamepass"])

    def test_any_of_gives_game_pass_without_a_twin(self):
        either = lambda name: {"any_of": [{"name": name}, {"name": name + "-IL2CPP"}]}
        self.mod("Pack", "1.0", depends=[either("Twin")])
        self.mod("Manager", "1.0", depends=[either("Twin"), {"name": "Pack"}])
        self.mod("SteamNeed", "1.0", depends=[either("Twin"), either("Old")])
        self.mod("PlainNeed", "1.0", depends=[either("Twin"), {"name": "Twin"}])
        self.mod("Plain", "1.0", depends=[{"name": "Twin-IL2CPP"}])
        mods = self.listed()
        self.assertEqual({i for i, m in mods.items() if m["gamepass"]}, {"Twin", "Pack", "Manager"})
        self.assertTrue(mods["Pack"]["steam"])

    def test_tagline_gap(self):
        self.mod("Old", "1.0", abstract="First sentence. " + "more " * 40)
        self.assertEqual(self.listed()["Old"]["tagline"], "First sentence.")
        self.mod("Old", "1.1", abstract="word " * 40)
        tagline = self.listed()["Old"]["tagline"]
        self.assertTrue(tagline.endswith("…") and len(tagline) <= 91, tagline)
        self.assertEqual(self.listed(taglines={"Old": "Mine"})["Old"]["tagline"], "Mine")
        self.mod("Old", "1.2", x_cwan_tagline="Catalog")
        self.assertEqual(self.listed(taglines={"Old": "Mine"})["Old"]["tagline"], "Catalog")

    def test_picture_gaps(self):
        site = build.Site(os.path.join(self.tmp, "out"))
        media = os.path.join(self.tmp, "media")
        os.makedirs(media)
        with open(os.path.join(media, "icon.png"), "wb") as f:
            f.write(b"png")
        home = build.Pages(site, self.listed(), {}, media, {"Twin": {"icon": "icon.png"}}, "1")
        with_icon = home.mod_card(home.mods["Twin"], "", "h3")
        self.assertIn('class="nopic pic"', with_icon)
        self.assertIn("img/Twin/icon.png", with_icon)
        self.assertIn('<span class="initial">O</span>', home.mod_card(home.mods["Old"], "", "h3"))

    def pages(self, index=None, manuals=None, config=None):
        media = os.path.join(self.tmp, "media")
        os.makedirs(media, exist_ok=True)
        site = build.Site(os.path.join(self.tmp, "out"))
        return build.Pages(site, build.modules(self.meta, dict({"helpers": ["Helper"]}, **(config or {}))), config or {}, media, index or {}, "1",
                           build.game_groups(self.meta), manuals)

    def test_download_button_and_release_links(self):
        home = self.pages(config={"hero": [], "unsigned": True}).page()
        install = self.pages(config={"unsigned": True}).install_page()
        for page, rel, count in ((home, "", 2), (install, "../", 1)):
            button = f'href="{chrome.WINDOWS_FILE}" data-after="{rel}install/#downloaded">Download CWAN for Windows</a>'
            self.assertEqual(page.count(button), count)
            self.assertEqual(page.count("Download CWAN for Windows"), count)
        note = ('<p class="dlnote" role="status" hidden>Your download is starting. '
                '<a href="install/#downloaded">What to do next</a></p>')
        self.assertEqual(home.count("Download CWAN for Windows</a>\n" + note), 2)
        self.assertNotIn('class="dlnote"', install)
        self.assertTrue(chrome.WINDOWS_FILE.endswith("/releases/latest/download/cwan-windows.exe"))
        self.assertIn('<a href="install/#linux">On Linux?</a>', home)
        self.assertNotIn(f'href="{chrome.RELEASE}"', home)
        self.assertEqual(re.findall(rf'<a href="{re.escape(chrome.RELEASE)}">([^<]*)</a>', install),
                         ["our GitHub page", "release page"])
        self.assertEqual(install.count(f'href="{chrome.RELEASE}"'), 2)
        self.assertIn(f'href="{chrome.LINUX_FILE}">cwan-mono.exe</a>', install)
        self.assertEqual(install.count('id="downloaded"'), 1)

    def test_drawings(self):
        page = self.pages(config={"unsigned": True}).install_page()
        self.assertNotIn("{draw:", page)
        for label, _ in guide.DRAWINGS.values():
            self.assertEqual(page.count(f'role="img" aria-label="{label}"'), 1, label)
        self.assertEqual(len(guide.DRAWINGS), 4)
        self.assertEqual(page.count('class="gdraw"'), 4)
        signed = self.pages(config={"unsigned": False}).install_page()
        self.assertEqual(signed.count('class="gdraw"'), 2)
        self.assertNotIn("The Windows warning, with More info marked", signed)
        self.assertIn('id="downloaded"', signed)

    def test_hero_cards_are_links_to_mod_pages(self):
        from PIL import Image
        picture = os.path.join(self.tmp, "hero.jpg")
        Image.new("RGB", (48, 27)).save(picture)
        config = {"hero": [{"id": i, "image": picture} for i in ("Old", "Twin", "Old")]}
        pages = self.pages(config=config)
        cards = pages.hero_cards()
        links = re.findall(r'<a class="s(\d)" href="mods/([\w-]+)/">.*?alt="([^"]*)"', cards)
        self.assertEqual(links, [("1", "old", "Old"), ("2", "twin", "Twin"), ("3", "old", "Old")])
        built = {f"mods/{m['id'].lower()}/" for m in pages.mods.values()}
        self.assertTrue(all(f"mods/{ident}/" in built for _, ident, _ in links))
        self.assertIn('<div class="stack">', pages.page())

    def test_developer_tool_is_not_a_players_mod(self):
        self.mod("Tool", "1.0", tags=["plugin", "developer-tool"])
        self.assertNotIn("Tool", self.listed())
        pages = self.pages()
        page = pages.mod_page(pages.all["Tool"])
        self.assertIn(": a developer tool in the CWAN catalog</title>", page)
        self.assertIn('<span class="chip steam">Developer tool</span>', page)
        self.assertNotIn("CWAN adds this by itself", page)

    def test_needs_leaves_helpers_out(self):
        self.mod("Old", "1.0", depends=[{"name": "Lib"}, {"name": "Helper"}, {"name": "Twin"}])
        self.assertEqual(self.listed()["Old"]["needs"], ["Twin"])

    def test_mod_page_gaps(self):
        pages = self.pages()
        page = pages.mod_page(pages.mods["Old"])
        self.assertIn('class="nopic notile"', page)
        for missing in ("What's new", "Report a problem", "Source code", "All changes", "Game version", "Needs:"):
            self.assertNotIn(missing, page)
        self.assertIn("Works with the PC game from: Steam<", page)
        for missing in ("How to use it", "Online:"):
            self.assertNotIn(missing, page)
        self.assertEqual(page.count("<h1>"), 1)

    def test_mod_page_with_everything(self):
        self.mod("Old", "1.0", resources={"repository": "https://github.com/Wobbly-CWAN/y/"},
                 game_version_min="0.9", game_version_max="1.2")
        pages = self.pages({"Old": {"changes": [{"version": "1.0", "text": "\u2022 One <b>\n\u2026"}]}})
        page = pages.mod_page(pages.mods["Old"])
        self.assertIn("<li>One &lt;b&gt;</li></ul>", page)
        self.assertIn("https://github.com/Wobbly-CWAN/y/blob/HEAD/CHANGELOG.md", page)
        self.assertIn("Game versions 0.9 to 1.2", page)

    def test_how_to_use_it(self):
        self.mod("Old", "1.0", depends=[{"name": "ModdingToolkit"}], x_cwan_network="host")
        pages = self.pages(config={"howto": {"Old": ["Type `a <b>` & go."], "Twin": ["Wait."]}})
        page = pages.mod_page(pages.mods["Old"])
        self.assertIn('<h2 id="how-to-use">How to use it</h2>\n<ol><li>Type <code>a &lt;b&gt;</code> &amp; go.</li></ol>\n'
                      "<p>F2 opens the mods menu. F6 opens the <a href=\"../../console/\">console</a>, where you type commands.</p>", page)
        self.assertLess(page.index('id="how-to-use"'), page.index("What it does"))
        self.assertIn("<li>Online: only the host needs it.</li>", page)
        other = pages.mod_page(pages.mods["Twin"])   # no toolkit, so no line about its keys
        self.assertIn("<ol><li>Wait.</li></ol>", other)
        self.assertNotIn("F2 opens", other)

    def test_catalog_how_to_wins_and_the_online_line_can_be_left_out(self):
        self.mod("Old", "1.0", x_cwan_howto=["From the catalog."], x_cwan_network="local")
        pages = self.pages(config={"howto": {"Old": ["From the site."]}, "no_online_line": ["Old"]})
        page = pages.mod_page(pages.mods["Old"])
        self.assertIn("From the catalog.", page)
        self.assertNotIn("From the site.", page)
        self.assertNotIn("Online:", page)

    def test_how_to_limits(self):
        self.pages(config={"howto": {"Old": ["x" * 160] * 8}})
        for howto in ({"Old": ["x"] * 9}, {"Old": ["x" * 161]}, {"Old": "x"}):
            with self.assertRaises(SystemExit, msg=str(howto)):
                self.pages(config={"howto": howto})
        for ident in ("Nobody", "Gone"):   # not in the catalog, or delisted
            with self.assertRaises(SystemExit, msg=ident):
                build.check_howto_ids(self.pages().mods, {"howto": {ident: ["x"]}})

    def test_every_mod_with_a_tagline_has_a_how_to(self):
        import yaml
        with open(os.path.join(build.ROOT, "data", "site.yml"), encoding="utf-8") as f:
            config = yaml.safe_load(f)
        long = {i for i, sections in config["mod_sections"].items() if any(s["id"] == "how-to-use" for s in sections)}
        self.assertEqual(set(config["howto"]) | long, set(config["taglines"]))
        for sections in config["mod_sections"].values():
            for section in sections:
                for part in section["parts"]:
                    build.section_part(part)
        for ident, lines in config["howto"].items():
            self.assertEqual(build.howto_lines(ident, lines), lines)

    def test_game_versions(self):
        self.mod("Exact", "1.0", game_version="1.2")
        self.mod("Same", "1.0", game_version_min="1.2", game_version_max="1.2")
        self.mod("Range", "1.0", game_version_min="0.9", game_version_max="1.2")
        self.mod("Any", "1.0", game_version="any")
        pages = self.pages()
        page = lambda ident: pages.mod_page(pages.mods[ident])
        for ident in ("Exact", "Same"):
            self.assertIn("<li>Game version 1.2</li>", page(ident))
        self.assertIn("<li>Game versions 0.9 to 1.2</li>", page("Range"))
        self.assertIn("<li>Works with any game version</li>", page("Any"))

    def test_game_line_for_both_editions(self):
        self.mod("Twin", "1.1", game_version_min="0.9", game_version_max="1.2")
        self.mod("Twin-IL2CPP", "1.1", game_version="1.2")
        pages = self.pages()
        self.assertIn("<li>Game versions 0.9 to 1.2 on Steam; 1.2 on PC Game Pass</li>", pages.mod_page(pages.mods["Twin"]))
        self.assertEqual(pages.mods["Twin"]["games"], ["1.2", "1.1", "1.0", "0.9"])

    def test_game_groups_and_card_attribute(self):
        self.assertEqual(build.game_groups(self.meta), ["1.2", "1.1", "1.0", "0.9"])
        self.mod("Range", "1.0", game_version_min="1.0", game_version_max="1.1")
        self.mod("Exact", "1.0", game_version="1.2")
        self.mod("Any", "1.0", game_version="any")
        pages = self.pages()
        card = lambda ident: pages.mod_card(pages.mods[ident], "../", "h2")
        for ident, games in (("Range", "1.0 1.1"), ("Exact", "1.2"), ("Any", "0.9 1.0 1.1 1.2"), ("Old", "0.9 1.0 1.1 1.2")):
            self.assertIn(f'data-game="{games}"', card(ident))
        page = pages.mods_index()
        self.assertIn('<option value="">Any</option><option value="1.2">1.2 (newest)</option><option value="1.1">1.1</option>', page)
        self.assertEqual(page.count("(newest)</option>"), 1)

    def test_missing_build_list_fails(self):
        os.remove(os.path.join(self.meta, "builds.json"))
        with self.assertRaises(SystemExit) as failed:
            build.game_groups(self.meta)
        self.assertIn("builds.json", str(failed.exception))

    def test_card_markup(self):
        self.mod("Old", "1.0", release_date="2026-12-08T23:51:17Z")
        pages = self.pages()
        card = pages.mod_card(pages.mods["Old"], "", "h3")
        self.assertIn('<h3><span class="name">Old</span> <span class="ver">1.0</span></h3>', card)
        self.assertIn('<p class="upd">Last updated: <time datetime="2026-12-08T23:51:17Z" title="8 Dec 2026">8 Dec 2026</time></p>', card)
        self.assertNotIn('class="state"', card)
        foot = card.split('<div class="foot">')[1]
        self.assertIn('class="chips"', foot)
        self.assertIn('href="mods/old/" aria-label="Details: Old"', foot)
        self.assertNotIn('class="upd"', pages.mod_card(pages.mods["Twin"], "", "h3"))
        self.assertIn('<h3><span class="name">', pages.mod_card(pages.mods["Twin"], "", "h3"))
        self.assertIn('<h2><span class="name">', pages.mods_index())

    def test_by_line(self):
        self.assertEqual(build.by_line([]), "")
        self.assertEqual(build.by_line(["A"]), "by A")
        self.assertEqual(build.by_line(["A", "B"]), "by A and B")
        self.assertEqual(build.by_line(["A", "B", "C"]), "by A, B and C")

    def test_authors(self):
        self.assertEqual(build.authors({}), [])
        self.assertEqual(build.authors({"author": " Ann "}), ["Ann"])
        self.assertEqual(build.authors({"author": ["A", "", "B"]}), ["A", "B"])

    def test_card_author_line(self):
        self.mod("Old", "1.0", author="Ann <b>")
        pages = self.pages()
        self.assertIn('</h3><p class="by">by Ann &lt;b&gt;</p></div></div><p>', pages.mod_card(pages.mods["Old"], "", "h3"))
        self.assertNotIn('class="by"', pages.mod_card(pages.mods["Twin"], "", "h3"))
        self.mod("Old", "1.0", author=["A", "B"])
        pages = self.pages()
        self.assertIn('<p class="by">by A and B</p>', pages.mod_card(pages.mods["Old"], "", "h3"))

    def test_twin_authors_are_added(self):
        self.mod("Twin", "1.0", author="A")
        self.mod("Twin-IL2CPP", "1.0", author=["A", "B"])
        self.assertEqual(self.listed()["Twin"]["authors"], ["A", "B"])

    def test_mod_page_author(self):
        self.mod("Old", "1.0", author="Ann")
        pages = self.pages()
        self.assertIn('<h1>Old</h1><p class="by">by Ann</p><p class="intro">', pages.mod_page(pages.mods["Old"]))
        self.assertNotIn('class="by"', pages.mod_page(pages.mods["Twin"]))

    def test_helper_page(self):
        self.mod("Lib", "1.0", tags=["library"], resources={"bugtracker": "https://github.com/other/x/issues"})
        self.mod("Old", "1.0", resources={"bugtracker": "https://github.com/other/y/issues"})
        pages = self.pages()
        page = pages.mod_page(pages.all["Lib"])
        self.assertIn(": a helper library in the CWAN catalog</title>", page)
        self.assertIn('href="https://github.com/Wobbly-CWAN/CWAN-NetKAN/issues">Report a problem', page)
        self.assertNotIn("other/x", page)
        self.assertNotIn("What it does", page)
        own = pages.mod_page(pages.mods["Old"])
        self.assertIn('href="https://github.com/other/y/issues">Report a problem', own)
        self.assertIn("<h2>What it does</h2>", own)

    def test_index_lists_every_module(self):
        self.mod("Solo-IL2CPP", "1.0", author=["An Author"])
        pages = self.pages()
        page = pages.mods_index()
        self.assertEqual(sorted(pages.all), ["Helper", "Lib", "Old", "Solo-IL2CPP", "Twin"])
        for ident in pages.all:
            self.assertIn(f'href="{ident.lower()}/"', page)
        self.assertEqual(page.count(" data-library"), 2)
        self.assertIn("an author solo-il2cpp", page)
        self.assertFalse(pages.all["Solo-IL2CPP"]["steam"])
        self.assertIn('href="../mod-development/#get-listed"', page)
        self.assertIn('<div class="filters" role="search" hidden>', page)

    def test_latest_order(self):
        order = build.latest([{"id": i, "date": d} for i, d in
                              (("NoDate", ""), ("B", "2026-02-01"), ("Older", "2026-01-01"), ("A", "2026-02-01"))])
        self.assertEqual([m["id"] for m in order], ["A", "B", "Older", "NoDate"])

    def test_twin_date_wins_when_newer(self):
        self.mod("Twin", "1.1", release_date="2026-01-01T00:00:00Z")
        self.mod("Twin-IL2CPP", "1.1", release_date="2026-03-01T00:00:00Z")
        self.assertEqual(self.listed()["Twin"]["date"], "2026-03-01T00:00:00Z")

    def test_home_shows_six_latest_listed_mods(self):
        for n in range(8):
            self.mod(f"New{n}", "1.0", release_date=f"2026-05-0{n + 1}T00:00:00Z")
        self.mod("Lib", "1.0", tags=["library"], release_date="2027-01-01T00:00:00Z")
        self.mod("Gone", "1.0", release_date="2027-01-01T00:00:00Z")
        pages = self.pages()
        pages.config = {"hero": [], "unsigned": True}
        section = pages.page().split('<section class="mods">')[1].split("</section>")[0]
        self.assertEqual(section.count("<article"), 6)
        self.assertLess(section.index("mods/new7/"), section.index("mods/new6/"))
        for absent in ("mods/lib/", "mods/gone/", "mods/new1/"):
            self.assertNotIn(absent, section)
        self.assertIn(f"Browse all {len(pages.mods)} mods", section)
        self.assertIn("Latest mods", section)

    def test_mods_page_is_in_date_order(self):
        self.mod("Zed", "1.0", release_date="2026-05-01T00:00:00Z")
        self.mod("Lib", "1.0", tags=["library"], release_date="2027-01-01T00:00:00Z")
        page = self.pages().mods_index()
        self.assertLess(page.index('href="zed/"'), page.index('href="old/"'))
        self.assertLess(page.index('href="old/"'), page.index('href="lib/"'))
        self.assertIn('<option value="">Last updated</option><option value="name">Name</option>', page)

    def test_output_is_never_overwritten(self):
        site = build.Site(self.tmp)
        with self.assertRaises(SystemExit):
            site.write("meta/delisted.json", "x")

    def test_build_writes_robots(self):
        self.put("client-version.json", {"version": "v1.0.0"})
        self.put("index.json", {"mods": {}})
        for hero in ("Disasters", "GraphicsOverhaul", "CheatsMenu"):  # Home needs its hero mods listed
            self.mod(hero, "1.0")
        out = os.path.join(self.tmp, "out")
        build.build(self.meta, self.meta, out)
        with open(os.path.join(out, "robots.txt"), encoding="utf-8") as f:
            lines = f.read().splitlines()
        self.assertEqual(lines[-1], "Sitemap: https://wobbly-cwan.github.io/sitemap.xml")

    def test_build_has_the_steam_cloud_page_and_its_links(self):
        self.put("client-version.json", {"version": "v1.0.0"})
        self.put("index.json", {"mods": {}})
        for hero in ("Disasters", "GraphicsOverhaul", "CheatsMenu"):  # Home needs its hero mods listed
            self.mod(hero, "1.0")
        out = os.path.join(self.tmp, "out")
        build.build(self.meta, self.meta, out)

        def read(name):
            with open(os.path.join(out, name), encoding="utf-8") as f:
                return f.read()

        self.assertIn("<h1>Steam Cloud and your worlds</h1>", read("steam-cloud/index.html"))
        self.assertIn('<a href="../worlds/">Back up and move your worlds</a>.</p>', read("steam-cloud/index.html"))
        self.assertIn("<loc>https://wobbly-cwan.github.io/worlds/</loc>", read("sitemap.xml"))
        self.assertIn('see <a href="../worlds/">Back up and move your worlds</a>.</li>', read("help/index.html"))
        self.assertIn("<loc>https://wobbly-cwan.github.io/steam-cloud/</loc>", read("sitemap.xml"))
        self.assertIn('<li><b>My normal worlds are older than they were.</b> Steam Cloud may have replaced them. '
                      'See <a href="../steam-cloud/">Steam Cloud and your worlds</a>.</li>', read("help/index.html"))
        self.assertIn("<loc>https://wobbly-cwan.github.io/help/</loc>", read("sitemap.xml"))
        self.assertIn('<a href="../help/">Help</a><a href="../parents/">For parents</a><a href="../contact/">Contact</a>',
                      read("parents/index.html").split('aria-label="Footer"')[1])
        self.assertIn("<loc>https://wobbly-cwan.github.io/guides/</loc>", read("sitemap.xml"))

    def test_missing_media_index_fails(self):
        with self.assertRaises(SystemExit):
            build.build(self.meta, self.tmp, os.path.join(self.tmp, "out"))


class ManualPagesTest(unittest.TestCase):
    """Mods with a manual: a fetched folder and a catalog entry that points at the repo."""
    setUp = CatalogTest.setUp
    put, mod, pages = CatalogTest.put, CatalogTest.mod, CatalogTest.pages

    LINK = "https://github.com/own/Tool/tree/HEAD/docs"
    DOCS = {"README.md": "# Tool manual\n\nStart here.\n\n- [Second](z-second.md)\n- [First](a-first.md#part)\n",
            "z-second.md": "# Second page\n\n## Kick someone\n\n![shot](images/a.png)\n",
            "a-first.md": "## Part\n\nText.\n", "not_linked.md": "text\n", "Not linked.md": "# Same address\n"}

    def entry(self, ident="Tool", link=LINK, version="1.0", tag="v1.0"):
        self.mod(ident, version, author="Somebody", resources={"manual": link},
                 download=f"https://github.com/own/Tool/releases/download/{tag}/a.zip")

    def fetched(self, docs=None, tag="v1.0", ident="Tool", **info):
        from PIL import Image
        out = os.path.join(self.tmp, "manuals")
        files = os.path.join(out, ident, "files")
        os.makedirs(os.path.join(files, "images"))
        docs = self.DOCS if docs is None else docs
        for name, text in docs.items():
            with open(os.path.join(files, name), "w", encoding="utf-8") as f:
                f.write(text)
        Image.new("RGB", (600, 300), "green").save(os.path.join(files, "images", "a.png"))
        data = dict({"recipe": 1, "id": ident, "owner": "own", "repo": "Tool", "folder": "docs", "tag": tag,
                     "commit": "0" * 40, "files": [{"path": p, "size": 1} for p in [*docs, "images/a.png"]]}, **info)
        with open(os.path.join(out, ident, "manual.json"), "w") as f:
            json.dump(data, f)
        return out

    def buttons(self, pages, ident="Tool"):
        return pages.mod_page(pages.all[ident]).split('<div class="btns">')[1].split("</div>")[0]

    def test_button_is_first(self):
        self.entry()
        self.assertTrue(self.buttons(self.pages(manuals=self.fetched())).startswith('<a class="btn" href="manual/">Manual</a>'))
        self.assertTrue(self.buttons(self.pages()).startswith(f'<a class="btn" href="{self.LINK}">Manual</a>'))
        self.assertTrue(self.buttons(self.pages(manuals=os.path.join(self.tmp, "absent")))
                        .startswith(f'<a class="btn" href="{self.LINK}">Manual</a>'))
        self.assertNotIn("Manual", self.buttons(self.pages(), "Old"))
        self.entry(link="https://example.org/wiki")
        self.assertTrue(self.buttons(self.pages()).startswith('<a class="btn" href="https://example.org/wiki">Manual</a>'))

    def test_order_titles_and_frame(self):
        self.entry()
        found = self.pages(manuals=self.fetched()).manuals["Tool"]
        base = "mods/tool/manual/"
        self.assertEqual(list(found.pages), [base + p + "index.html" for p in
                                             ("", "z-second/", "a-first/", "not-linked/")])
        start, second = found.pages[base + "index.html"], found.pages[base + "z-second/index.html"]
        side = start.split('<nav class="mside"')[1].split("</nav>")[0]
        self.assertEqual(re.findall(r">([^<>]+)</a>", side), ["Tool manual", "Second page", "A first", "Same address"])
        self.assertIn('<a href="./" aria-current="page">Tool manual</a>', side)
        self.assertIn('<a href="a-first/#part">First</a>', start)
        self.assertIn("<title>Tool manual: Tool manual</title>", start)
        self.assertIn('content="Start here."', start)
        self.assertIn('content="The manual for Tool."', found.pages[base + "a-first/index.html"].replace(
            'content="Text."', 'content="The manual for Tool."'))
        self.assertIn("Written by the mod's author, Somebody, for Tool 1.0. <a href=\"https://github.com/own/Tool/blob/"
                      'v1.0/docs/README.md"', start)
        self.assertIn('<p class="mnext"><a href="z-second/">Next: Second page</a></p>', start)
        self.assertIn('<a href="../">Back: Tool manual</a> <a href="../a-first/">Next: A first</a>', second)
        self.assertIn('<a href="../../">Tool</a> / Manual', second)
        self.assertIn('src="../../../../img/Tool/', second)

    def test_script_reference_is_not_a_manual_page(self):
        self.entry()
        docs = dict(self.DOCS, **{"script-calls.md": "# Script calls: Tool 1.0\n", "lua-builtins.md": "# B\n"})
        docs["z-second.md"] += "\n[calls](script-calls.md)\n"
        there = "mod-development/reference/tool/lua.html"
        fetched = self.fetched(docs)
        found = self.pages(manuals=fetched, config={"script_reference": {"Tool": there}}).manuals["Tool"]
        self.assertEqual([p for p in found.pages if "script" in p or "builtins" in p], [])
        self.assertIn(f'<a href="../../../../{there}">calls</a>', found.pages["mods/tool/manual/z-second/index.html"])
        shutil.rmtree(os.path.join(self.tmp, "out"))  # a second build writes the pictures again
        plain = self.pages(manuals=fetched).manuals["Tool"]
        self.assertIn('<a href="https://github.com/own/Tool/blob/v1.0/docs/script-calls.md" rel=',
                      plain.pages["mods/tool/manual/z-second/index.html"])

    def test_start_title_fallback_and_one_page(self):
        self.entry()
        found = self.pages(manuals=self.fetched({"index.md": "Hello.\n"})).manuals["Tool"]
        page = found.pages["mods/tool/manual/index.html"]
        self.assertIn("<h1>Tool manual</h1>", page)
        self.assertNotIn("mside", page)
        self.assertNotIn("mnext", page)

    def test_last_good_copy_names_its_version(self):
        self.entry(version="2.0", tag="v2.0")
        page = self.pages(manuals=self.fetched(tag="v1.5")).manuals["Tool"].pages["mods/tool/manual/index.html"]
        self.assertIn("for Tool 1.5.", page)
        self.assertIn("/blob/v1.5/docs/README.md", page)

    def test_another_folder_is_not_this_manual(self):
        self.entry()
        pages = self.pages(manuals=self.fetched(folder="manual"))
        self.assertEqual(pages.manuals, {})
        self.assertIn(f'href="{self.LINK}">Manual', self.buttons(pages))

    def test_a_bad_manual_is_left_out_and_the_build_goes_on(self):
        self.entry()
        self.entry("Other")
        self.fetched(ident="Other")
        out = self.fetched({"a.md": "no start page"})
        pages = self.pages(manuals=out)
        self.assertEqual(list(pages.manuals), ["Other"])
        self.assertIn(f'href="{self.LINK}">Manual', self.buttons(pages))
        with open(os.path.join(out, "Other", "manual.json"), "w") as f:
            f.write("{")
        self.assertEqual(self.pages(manuals=out).manuals, {})

    def test_a_page_that_fails_the_audit_drops_the_manual(self):
        self.entry()
        out, real = self.fetched(), build.manual.audit
        build.manual.audit = lambda text: ["tag <x>"]
        self.addCleanup(setattr, build.manual, "audit", real)
        pages = self.pages(manuals=out)
        self.assertEqual(pages.manuals, {})
        self.assertIn(f'href="{self.LINK}">Manual', self.buttons(pages))

    def test_off_switch(self):
        self.entry()
        pages = self.pages(manuals=self.fetched(), config={"manuals_off": ["Tool"]})
        self.assertEqual(pages.manuals, {})

    def test_twin_shares_the_manual(self):
        self.entry()
        self.entry("Tool-IL2CPP")
        out = self.fetched()
        pages = self.pages(manuals=out)
        self.assertEqual(list(pages.manuals), ["Tool"])
        self.assertNotIn("Tool-IL2CPP", pages.all)
        self.assertIn('href="manual/">Manual', self.buttons(pages))

    def test_search_words_and_sitemap(self):
        self.entry()
        pages = self.pages(manuals=self.fetched({"README.md": "# Guide /home/x src=https://a\n\n## Kick someone\n"}))
        self.assertIn("kick someone", pages.mods_index())
        self.assertIn("guide home x src https a", pages.mods_index())
        self.assertNotIn("kick someone", pages.mod_card(pages.mods["Tool"], "", "h3"))
        for rel, text in pages.manuals["Tool"].pages.items():
            pages.site.write(rel, text)
        self.assertIn("<loc>https://x/mods/tool/manual/</loc>", build.sitemap(pages.site.out, "https://x/"))

    def test_a_picture_used_often_is_made_once(self):
        self.entry()
        docs = {"README.md": "# T\n\n" + "![shot](images/a.png)\n" * 500}
        pages = self.pages(manuals=self.fetched(docs))
        calls, real = [], pages.site.picture
        # count through a second build of the same manual
        pages.site.picture = lambda *a, **k: calls.append(a) or real(*a, **k)
        pages.load_manual(pages.all["Tool"], os.path.join(self.tmp, "manuals"))
        self.assertEqual(len(calls), 1)

    def test_picture_uses_are_capped(self):
        self.entry()
        docs = {"README.md": "# T\n\n" + "".join(f"![alt {n}](images/a.png)\n\n" for n in range(200))}
        pages = self.pages(manuals=self.fetched(docs))
        text = pages.manuals["Tool"].pages["mods/tool/manual/index.html"]
        self.assertEqual(text.count("<picture>"), manual.MAX_PICTURE_USES)
        self.assertEqual(text.count('class="mnopic"'), 200 - manual.MAX_PICTURE_USES)


class ConsoleAndSearchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(build.ROOT, "data", "site.yml"), encoding="utf-8") as f:
            cls.config = yaml.safe_load(f)

    def test_search_words_find_a_listed_mod(self):
        listed = [build.keywords(i, w) for i, w in self.config["keywords"].items() if i not in self.config["helpers"]]
        for word in ("console", "command", "commands", "server", "multiplayer", "friends"):
            self.assertTrue(any(word in k for words in listed for k in words), word)

    def test_keyword_limits_and_unknown_ids(self):
        for bad in (["x"] * 16, ["two words"], "x"):
            with self.assertRaises(SystemExit, msg=str(bad)):
                build.keywords("A", bad)
        build.check_keyword_ids({"A": {}}, {"keywords": {"A": ["x"]}})
        with self.assertRaises(SystemExit):
            build.check_keyword_ids({"A": {}}, {"keywords": {"B": ["x"]}})

    def test_console_page(self):
        groups = build.load_commands()  # stops on a row without all four cells
        out = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, out)
        pages = build.Pages(build.Site(out), {}, {}, "", {}, "1")
        page = pages.console_page()
        for group in groups:
            self.assertIn(f'<h2 id="{group["id"]}">', page)
        self.assertEqual(page.count('class="mtable"'), len(groups) + 1)
        self.assertNotIn("`", page)

    def test_newer_version_warns(self):
        groups = [{"id": "A", "version": "1.0"}]
        self.assertEqual(build.command_warnings(groups, {"A": {"version": "1.0"}}), [])
        self.assertEqual(len(build.command_warnings(groups, {"A": {"version": "1.0.1"}})), 1)


class FriendsPageTest(unittest.TestCase):
    def test_page_and_empty_slots(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        pages = build.Pages(build.Site(tmp), {}, {}, "", {}, "1")
        page = pages.friends_page()
        self.assertIn('<a href="#crossplay-or-steam-workshop">', page)
        self.assertIn('<h2 id="crossplay-or-steam-workshop">', page)
        for gone in ("{check:", "{pic:", "<figure", "`"):
            self.assertNotIn(gone, page)


class SteamCloudPageTest(unittest.TestCase):
    def test_page(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        page = build.Pages(build.Site(tmp), {}, {}, "", {}, "1").steam_cloud_page()
        self.assertIn("<title>Steam Cloud and your worlds: CWAN for Wobbly Life</title>", page)
        self.assertIn('content="Why your normal worlds can change, where CWAN keeps backups, and how to get your worlds back."',
                      page)
        self.assertEqual(re.findall(r"<h2[^>]*>([^<]*)</h2>", page),
                         ["Which worlds are affected", "Why it happens", "What CWAN does", "Get your worlds back",
                          "Should you turn Steam Cloud on again?"])
        self.assertEqual(page.split('<h2 id="get-your-worlds-back">Get your worlds back</h2>')[1].split("</ol>")[0].count("<li>"), 7)
        self.assertIn("<code>%USERPROFILE%\\AppData\\LocalLow\\RubberBandGames\\Wobbly Life\\CWAN</code>", page)


class WorldsPageTest(unittest.TestCase):
    def test_page(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        page = build.Pages(build.Site(tmp), {}, {}, "", {}, "1").worlds_page()
        self.assertIn("<title>Back up and move your worlds: CWAN for Wobbly Life</title>", page)
        ids = re.findall(r'<h[23] id="([^"]+)"', page)
        self.assertEqual(len(ids), len(set(ids)))
        contents = page.split('<nav class="gcontents" aria-label="On this page">')[1].split("</nav>")[0]
        self.assertEqual(re.findall(r'href="#([^"]+)"', contents), re.findall(r'<h2 id="([^"]+)"', page))
        for anchor in re.findall(r'href="#([^"]+)"', page):
            self.assertIn(f'id="{anchor}"', page)


class TwoPcsPageTest(unittest.TestCase):
    def test_page(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        pages = build.Pages(build.Site(tmp), {}, {}, "", {}, "1")
        page = pages.two_pcs_page()
        self.assertIn("<title>Play on two PCs at home: CWAN for Wobbly Life</title>", page)
        contents = page.split('<nav class="gcontents" aria-label="On this page">')[1].split("</nav>")[0]
        self.assertEqual(re.findall(r'href="#([^"]+)"', contents), re.findall(r'<h2 id="([^"]+)"', page))
        for anchor in re.findall(r'href="#([^"]+)"', page):
            self.assertIn(f'id="{anchor}"', page)
        self.assertIn('<a href="../two-pcs/">Play on two PCs at home</a>', pages.friends_page())


class SectionPartTest(unittest.TestCase):
    def test_parts(self):
        self.assertEqual(build.section_part({"text": "**A** <b> [b](../c/) `d`"}),
                         '<p><b>A</b> &lt;b&gt; <a href="../c/">b</a> <code>d</code></p>')
        self.assertEqual(build.section_part({"steps": ["x"]}), "<ol><li>x</li></ol>")
        self.assertIn("<tr><th>h</th></tr>\n<tr><td>d</td></tr>", build.section_part({"table": [["h"], ["d"]]}))
        with self.assertRaises(SystemExit):
            build.section_part({"video": "x"})


class HomeWordsTest(unittest.TestCase):
    def test_home_words(self):
        out = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, out)
        page = build.Pages(build.Site(out), {}, {"hero": [], "unsigned": True}, "", {}, "1").page()
        for wanted in ("<h3>Mod catalog</h3>", "Latest mods", 'href="install/"'):
            self.assertIn(wanted, page)
        rest = re.sub(r'<p class="dlnote".*?</p>', "", page)  # its "What to do next" is wanted
        for gone in ("Mods of our own", "The mods<", "parents/#windows-warning", "What to do"):
            self.assertNotIn(gone, rest)


class SmallPagesTest(unittest.TestCase):
    CONFIG = {"pending": ["private"], "contact_address": "a@example.org", "unsigned": True}

    def pages(self, **config):
        return build.Pages(None, {}, dict(self.CONFIG, **config), "", {}, "1")

    def test_pending_rows_are_marked_and_are_not_links(self):
        page = self.pages().contact_page()
        self.assertEqual(page.count("not live yet"), 1)
        self.assertEqual(page.count('class="gstep pending"'), 1)
        self.assertEqual(page.count("a@<wbr>example.org"), 1)
        self.assertNotIn("mailto:", page)

    def test_live_and_dropped_rows(self):
        page = self.pages(pending=[], contact_address="a@example.org").contact_page()
        self.assertEqual(page.count('href="mailto:a@example.org"'), 2)
        self.assertIn('href="https://github.com/orgs/Wobbly-CWAN/discussions/categories/ideas"', page)
        self.assertEqual(page.count('<a class="btn primary" href="https://github.com/orgs/Wobbly-CWAN/discussions">'), 1)
        self.assertNotIn("not live yet", page)
        page = self.pages(pending=[], dropped=["ideas", "private"]).contact_page()
        for gone in ("idea for a mod", 'id="mod-idea"', 'id="private"', "example.org"):
            self.assertNotIn(gone, page)
        self.assertEqual(page.count('class="gstep"'), 5)

    def test_site_settings_give_live_contact_rows(self):
        import yaml
        with open(os.path.join(build.ROOT, "data", "site.yml"), encoding="utf-8") as f:
            config = yaml.safe_load(f)
        page = build.Pages(None, {}, config, "", {}, "1").contact_page()
        self.assertIn('href="mailto:wobbly-cwan@googlegroups.com"', page)
        self.assertNotIn("not live yet", page)
        self.assertNotIn("[CONTACT ADDRESS]", page)

    def test_contact_page_is_folding_rows(self):
        page = self.pages(pending=[]).contact_page()
        for gone in ("ctile", "cgrid", "gnum", "gtabs", 'class="btn primary gnext"', 'gnext"', "or use"):
            self.assertNotIn(gone, page.split("<script>")[0])
        self.assertEqual(page.count('<details class="gstep" id='), 7)
        start = page.index('class="gacc"')
        details = re.findall(r"<details[^>]*>", page[start:])
        self.assertEqual(len(details), 7)
        for tag in details:
            self.assertIn(" open", tag)
            self.assertNotIn("name=", tag)
        self.assertIn('data-start="closed"', page)
        self.assertRegex(page, r'<button[^>]*id="gall"[^>]* hidden>')
        ids = ("broken", "mod-idea", "stuck", "get-listed", "help-out", "private", "parents")
        for ident in ids:
            self.assertEqual(page.count(f'id="{ident}"'), 1, ident)
        self.assertEqual(sorted(ids, key=lambda i: page.index(f'id="{i}"')), list(ids))
        for heading in ("Something's broken", "I have an idea for a mod", "I'm making a mod and I'm stuck",
                        "I want my mod listed", "I want to help", "Something private or a safety concern", "I'm a parent"):
            self.assertIn(f"<summary><h2>{heading}</h2></summary>", page)
        self.assertLess(page.index('href="../help/#help"'), start)
        for words in ("LogOutput.log", "Player.log", 'href="../help/#send-a-log"'):
            self.assertIn(words, page)
        self.assertEqual(page[start:].count("<script>"), 1)
        self.assertIn("cwan-guide-", page[start:].split("<script>")[1].split("</script>")[0])
        self.assertIn("GitHub asks you to be 13 or older.</p>", page)
        self.assertNotIn("Ask a parent", page)
        parser = Links()
        parser.feed(page)
        for link in parser.found:
            if link.startswith("#"):
                self.assertIn(link[1:], ids + ("main",))
        for tracker in ("/CWAN/issues", "/wobbly-cwan.github.io/issues", "/ModdingToolkit/issues"):
            self.assertEqual(page.count(tracker), 1, tracker)

    def test_install_script_start(self):
        with open(os.path.join(build.HERE, "guide.js"), encoding="utf-8") as f:
            self.assertIn("acc.dataset.start !== 'closed'", f.read())
        self.assertNotIn("data-start", self.pages().install_page().split("<script>")[0])

    def test_parents_anchors_and_signed_switch(self):
        page = self.pages().parents_page()
        for anchor in ("what-it-changes", "removing", "the-code", "windows-warning"):
            self.assertIn(f'id="{anchor}"', page)
        self.assertIn('href="../install/#windows-warning"', page)
        self.assertNotIn("windows-warning", self.pages(unsigned=False).parents_page())

    def test_install_page_anchors_and_signed_switch(self):
        anchors = ("windows", "windows-warning", "smart-app-control", "linux", "first-start", "steam", "game-pass",
                   "not-found", "pick-mods", "play", "update", "remove-a-mod", "remove-everything", "help",
                   "get-cwan", "later", "normal-game")
        page = self.pages().install_page()
        for anchor in anchors:
            self.assertEqual(page.count(f'id="{anchor}"'), 1, anchor)
        parser = Links()
        parser.feed(page)
        for link in parser.found:
            if link.startswith("#") and link != "#main":
                self.assertIn(link[1:], anchors)
        for left in ("{next}", "{pic:", "{draw:", "{windows_file}", "{linux_file}", "{download}", "{release}", "{blocked}", "[NEXT CLIENT]"):
            self.assertNotIn(left, page)
        self.assertNotIn('class="gpic"', page)
        self.assertEqual(page.count("[CWAN SESSION"), 0)
        signed = self.pages(unsigned=False).install_page()
        for gone in ("windows-warning", "smart-app-control"):
            self.assertNotIn(gone, signed)
        self.assertEqual(signed.count("[CWAN SESSION"), 0)

    def test_moved_parts_keep_their_addresses(self):
        install, help_page = self.pages().install_page(), self.pages().help_page()
        for anchor in ("update", "remove-a-mod", "remove-everything", "help"):
            self.assertIn(f'<div class="gmoved" id="{anchor}" data-moved="../help/#{anchor}">', install)
            self.assertIn(f'<a href="../help/#{anchor}">', install)
            self.assertIn(f'<details class="gstep later" id="{anchor}" open>', help_page)

    def test_help_page(self):
        page = self.pages().help_page()
        order = ("help", "send-a-log", "update", "remove-a-mod", "remove-everything")
        positions = [page.index(f'id="{anchor}"') for anchor in order]
        self.assertEqual(positions, sorted(positions))
        for words in ("Open instance folder", "LogOutput.log", r"%USERPROFILE%\AppData\LocalLow\RubberBandGames\Wobbly Life",
                      "steamapps/compatdata/1211020/pfx/", "before you start the game again",
                      'href="../install/#windows-warning"'):
            self.assertIn(words, page)
        for left in ("{next}", "{pic:", "{blocked}"):
            self.assertNotIn(left, page)
        parser = Links()
        parser.feed(page)
        for link in parser.found:
            if link.startswith("#") and link != "#main":
                self.assertIn(link[1:], order)
        self.assertNotIn("windows-warning", self.pages(unsigned=False).help_page())

    def test_install_page_is_folded_steps(self):
        page = self.pages().install_page()
        self.assertNotIn('class="pill"', page)
        self.assertNotIn('class="jump"', page)
        self.assertEqual(page.count('class="gstep num"'), 4)
        self.assertEqual(page.count('class="gstep later"'), 1)
        folds = re.findall(r"<details\b[^>]*>", page[page.index('class="gacc"'):])  # the header menu is one too
        self.assertEqual(len(folds), 7)
        for fold in folds:
            self.assertRegex(fold, r"\sopen>")
            self.assertNotIn("name=", fold)
        for words in ("Step 1", "Step 2", "Step 3", "Step 4", "Get and install CWAN", "First start", "Pick your mods",
                      "Play", "Later on"):
            self.assertIn(words, page)
        order = ("get-cwan", "windows", "windows-warning", "smart-app-control", "linux", "first-start", "steam",
                 "game-pass", "not-found", "pick-mods", "play", "later", "normal-game", "update", "remove-a-mod",
                 "remove-everything", "help")
        positions = [page.index(f'id="{anchor}"') for anchor in order]
        self.assertEqual(positions, sorted(positions))
        self.assertEqual(page.count('class="gtabs"'), 2)
        for group in ("os", "edition"):
            self.assertIn(f'data-group="{group}"', page)
        self.assertEqual(page.count('class="ptitle"'), 4)
        self.assertRegex(page, r'<button[^>]*id="gall"[^>]*\shidden>')
        note = page.index("Mods only work on the PC game")
        self.assertTrue(page.index('id="get-cwan"') < note < page.index('id="windows"'))

    def test_guide_script_is_inlined(self):
        page = self.pages().install_page()
        after = page[page.index('class="gacc"'):]
        scripts = [body for attrs, body in re.findall(r"<script([^>]*)>(.*?)</script>", after, re.S)
                   if "src=" not in attrs and "cwan-guide-" in body]
        self.assertEqual(len(scripts), 1)
        with open(os.path.join(build.HERE, "guide.js"), encoding="utf-8") as f:
            script = f.read()
        for gone in ("</script", "http:", "https:"):
            self.assertNotIn(gone, script)

    def test_guide_pictures_have_slots(self):
        bodies = "".join(body for _, _, body in guide.SECTIONS)
        self.assertEqual(len(guide.PICTURES), 14)
        for slot in guide.PICTURES:
            self.assertEqual(bodies.count(f"{{pic:{slot}}}"), 1, slot)

    def test_guide_version_warning(self):
        self.assertIsNone(guide.version_warning(guide.WRITTEN_FOR))
        self.assertIn("1.0.0-next", guide.version_warning("1.0.0-next"))

    def test_not_found_links_start_at_the_root(self):
        parser = Links()
        parser.feed(self.pages().not_found_page("/x/"))
        self.assertTrue(all(link.startswith(("/x/", "#", "https://github.com/")) for link in parser.found), parser.found)
        lost = self.pages().not_found_page("/x/").split('<div class="btns">')[1].split("</div>")[0]
        self.assertEqual(lost.count("<a "), 4)

    def test_sitemap(self):
        out = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, out)
        os.makedirs(os.path.join(out, "install"))
        for name in ("index.html", "404.html", "toc.html", "_version.html", "a.html", "install/index.html"):
            open(os.path.join(out, name), "w").close()
        xml = build.sitemap(out, "https://example.org/")
        self.assertIn("<loc>https://example.org/</loc>", xml)
        self.assertIn("<loc>https://example.org/a.html</loc>", xml)
        self.assertIn("<loc>https://example.org/install/</loc>", xml)
        self.assertEqual(xml.count("<url>"), 3)


class GuidesTest(unittest.TestCase):
    """The Guides section: one list (guides.py), on every guide, and the guides keep their addresses."""
    def setUp(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        pages = build.Pages(build.Site(tmp), {}, {"unsigned": True}, "", {}, "1")
        self.made = {"install": pages.install_page(), "help": pages.help_page(), "console": pages.console_page(),
                     "friends": pages.friends_page(), "two-pcs": pages.two_pcs_page(), "worlds": pages.worlds_page(),
                     "steam-cloud": pages.steam_cloud_page(), "parents": pages.parents_page()}
        self.start = pages.guides_page()

    def side(self, page):
        self.assertEqual(page.count('<nav class="gside"'), 1)
        return page.split('<nav class="gside"')[1].split("</nav>")[0]

    def test_every_guide_is_in_the_list_once_and_marks_itself(self):
        self.assertEqual(sorted(guides.FOLDERS), sorted(self.made))
        for folder, page in {**self.made, "guides": self.start}.items():
            side = self.side(page)
            self.assertEqual(re.findall(r'<a href="\.\./([^"]+)/"', side), ["guides", *guides.FOLDERS])
            self.assertEqual(re.findall(r'<a href="\.\./([^"]+)/" aria-current="page"', side), [folder])
            self.assertIn('<a href="../guides/" aria-current="page">Guides</a>', page.split("</header>")[0])
            self.assertEqual(page.count("<h1"), 1)

    def test_start_page_has_a_line_for_every_guide(self):
        body = self.start.split("<article")[1].split("</article>")[0]
        for group, listed in guides.GROUPS:
            self.assertIn(f">{group}</h2>", body)
            for folder, name, line in listed:
                self.assertIn(f'<a href="../{folder}/"><b>{name}</b><span>{line}</span></a>', body)

    def test_in_this_article_leads_to_headings(self):
        for folder, page in self.made.items():
            toc = page.split('<nav class="gtoc"')[1].split("</nav>")[0]
            found = re.findall(r'href="#([^"]+)"', toc)
            self.assertTrue(found, folder)
            for ident in found:
                self.assertEqual(page.count(f'id="{ident}"'), 1, f"{folder}#{ident}")

    def test_old_anchors_stay(self):
        for folder, anchors in (("parents", "what-it-changes removing the-code windows-warning"),
                                ("friends", "crossplay-or-steam-workshop"), ("console", "CheatsMenu"),
                                ("two-pcs", "if-it-doesn-t-work both-pcs"), ("worlds", "steam-cloud")):
            for ident in anchors.split():
                self.assertEqual(self.made[folder].count(f'id="{ident}"'), 1, f"{folder}#{ident}")

    def test_headings(self):
        body, found = guides.headings('<h2>If it doesn\'t work</h2><h2 id="x">A</h2><div id="y"><h2>B</h2>')
        self.assertEqual(found, [("if-it-doesn-t-work", "If it doesn't work"), ("x", "A"), ("y", "B")])
        self.assertEqual(body, '<h2 id="if-it-doesn-t-work">If it doesn\'t work</h2><h2 id="x">A</h2><div id="y"><h2>B</h2>')


class ChromeTest(unittest.TestCase):
    def test_bar_marks_the_section_and_has_one_h1_free_markup(self):
        bar = chrome.bar("../", "mod-development")
        self.assertIn('<a href="../mod-development/" aria-current="page">', bar)
        self.assertNotIn("<h1", bar)
        parser = Links()
        parser.feed(bar + chrome.footer("../"))
        self.assertTrue(all(link.startswith(("../", "#", "https://github.com/")) for link in parser.found))

    def test_sync_needs_both_markers(self):
        with self.assertRaises(SystemExit):
            chrome.synced("nothing here")


class HoldsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.sources = os.path.join(self.tmp, "src")
        self.site = os.path.join(self.tmp, "site")
        os.makedirs(self.sources)
        os.makedirs(self.site)

    def put(self, path, text):
        with open(os.path.join(self.tmp, path), "w", encoding="utf-8") as f:
            f.write(text)

    def test_marker_stops_only_a_publish(self):
        self.put("src/page.md", "A sentence. <!-- [HOLD OWNER: x] -->\n")
        errors, notes = holds.check([self.sources], self.site, False)
        self.assertEqual(errors, [])
        self.assertIn("[HOLD OWNER: x]", notes[0])
        errors, _ = holds.check([self.sources], self.site, True)
        self.assertEqual(len(errors), 1)
        self.assertIn("page.md", errors[0])

    def test_all_four_markers_are_found_in_built_pages(self):
        tags = ("CWAN SESSION", "TOOLKIT SESSION", "MULTIPLAYER SESSION", "HOLD OWNER")
        self.put("site/a.html", "".join(f"<p><!-- [{t}: x] --></p>" for t in tags))
        self.assertEqual(holds.check([self.sources], self.site, False)[0], [])
        self.assertEqual(len(holds.check([self.sources], self.site, True)[0]), 4)

    def test_a_manual_holds_nothing(self):
        os.makedirs(os.path.join(self.site, "mods", "x", "manual"))
        self.put("site/mods/x/manual/index.html", "<p>[HOLD OWNER: x]</p>")
        self.assertEqual(holds.check([self.sources], self.site, True), ([], []))

    def test_marker_a_reader_can_see_always_fails(self):
        self.put("site/a.html", "<p>&nbsp;[HOLD OWNER: x]</p>")
        self.assertEqual(len(holds.check([self.sources], self.site, False)[0]), 1)

    def test_roadmap_date_warning(self):
        self.put("src/roadmap.md", "# Roadmap\n\nLast updated: 30 December 2026.\n")
        path = os.path.join(self.sources, "roadmap.md")
        self.assertIsNone(holds.roadmap_warning(path, datetime.date(2027, 2, 28)))
        self.assertIn("30 December 2026", holds.roadmap_warning(path, datetime.date(2027, 3, 1)))


if __name__ == "__main__":
    unittest.main()
