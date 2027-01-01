import collections, datetime, html, json, os, posixpath, re, subprocess, sys
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

import yaml

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "site"))
import guide  # noqa: E402
import guides  # noqa: E402
import holds  # noqa: E402
import chrome  # noqa: E402
import lua_pages  # noqa: E402
import manual  # noqa: E402
import script_calls  # noqa: E402
import versions  # noqa: E402

local = "--local" in sys.argv[1:]
publish = "--publish" in sys.argv[1:]
site = "_site"
errors = []
sources = json.load(open("sources.json"))


# The reference's older versions: <set>/<major.minor>/. They are checked on their own, further down.
old_line = re.compile(re.escape(os.path.join(site, "mod-development", "reference")) +
                      r"[/\\](?:mods[/\\])?[^/\\]+[/\\][0-9]+\.[0-9]+(?:[/\\]|$)")


def set_dir(source):
    i = source["id"]
    if i == "toolkit":
        return os.path.join(site, "mod-development", "reference", i)
    if i == "wobblyscript":
        return os.path.join(site, "mod-development", "reference", i, "csharp")
    return os.path.join(site, "mod-development", "reference", "mods", i)


for source in sources:
    d = set_dir(source)
    if not os.path.isdir(d):
        errors.append(f"set folder missing: {d}")
        continue
    pages = sum(f.endswith(".html") for root, _, files in os.walk(d) if not old_line.match(root) for f in files)
    print(f"{source['id']}: {pages} html pages (floor {source['minPages']})")
    if pages < source["minPages"]:
        errors.append(f"{source['id']}: {pages} pages, floor is {source['minPages']}")

for p in ("index.html", "install/index.html", "help/index.html", "mod-development/index.html", "mod-development/reference/index.html",
          "mod-development/examples.html", "mod-development/reference/wobblyscript/lua.html",
          "mod-development/steam-and-game-pass.html", "mod-development/roadmap.html",
          "mod-development/csharp.html", "mod-development/saving.html", "mod-development/publishing.html",
          "mod-development/lua-examples.html", "mod-development/lua-scripts.html",
          *(f"mod-development/lua-{n}.html" for n in ("first-script", "events-and-tasks", "players", "places",
            "things-and-goals", "vehicles-and-camera", "saving", "mode-tag", "map-things", "testing",
            "vehicle-names")),
          # The address WobblyScript 1.2.0 writes into its log.
          "mod-development/reference/wobblyscript/lua/from-1.1.html",
          "mod-development/inspecting.html", "mod-development/patching.html",
          "mod-development/debugging.html", "mod-development/testing.html",
          "mod-development/pictures-and-sounds.html", "mod-development/shaders.html"):
    if not os.path.isfile(os.path.join(site, p)):
        errors.append(f"missing page: {p}")

# Pages the site already links to and a later step builds (data/site.yml).
planned = yaml.safe_load(open("data/site.yml", encoding="utf-8")).get("planned", [])
waiting = {}

# Top-level names that belong to the org's own project sites.
reserved = {"cwan", "cwan-media", "cwan-meta", "cwan-netkan", "moddingtoolkit", "mod-template", "wobblycwan.sdk",
            "wobblyscript", "buildmode", "worldeditor", "cheatsmenu", "disasters", "easybuttons", "graphicsoverhaul",
            "helicopterdoors", "hosttools", "lostandfound", "mapoverlay", "multiplehouses", "playableareaexpansion",
            "vehiclehandling", "wildweather", "il2cppinterop", "bepinex-il2cpp", ".github"}
for name in os.listdir(site):
    if name.lower() in reserved:
        errors.append(f"reserved top-level name: {name}")


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.found = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in ("href", "src") and value:
                self.found.append(value)


# "/home/you/" is the placeholder path a guide shows Linux readers.
allowed = ["/home/you/"]
# Internal decision numbers. Hand-written and generator pages must have none. The generated C# sets have some in
# their doc comments, which only their repos can fix: those are printed and counted against a ceiling
# (sources.json, "decisionNumbers"), so a new one fails and a fixed one lets the ceiling come down.
decision = re.compile(r"\bD[0-9]{1,3}\b")
generated = os.path.join(site, "mod-development", "reference", "toolkit") + os.sep
decision_sets = [(set_dir(s) + os.sep, s["id"]) for s in sources]
decisions_seen = collections.Counter()
# A mod's manual is its author's text: the word and pattern scans would trip on prose, so these pages get
# the whole-page audit instead.
manual_page = re.compile(re.escape(os.path.join(site, "mods") + os.sep) + r"[^/\\]+[/\\]manual[/\\].*\.html$")
manual_pages = 0
forbidden = ["[CONTACT ADDRESS]", "[OWNER", "<!-- after", "/home/", "scratch/", "docs/toolkit", "docs/cwan",
             "docs/multiplayer", "docs/mods", "docs/shared", "docs/graphics"]
checked = links = 0
for root, _, files in os.walk(site):
    for f in files:
        path = os.path.join(root, f)
        if manual_page.match(path):
            text = open(path, encoding="utf-8", errors="replace").read()
            manual_pages += 1
            errors += [f"{path}: {problem}" for problem in manual.audit(text)]
            if f'href="{chrome.ORG}/' in text.split('<p class="mby">')[-1].split("</p>")[0]:
                for what in sorted(set(decision.findall(text))) + [s for s in forbidden if s in text]:
                    print(f"warning: {path}: mentions {what}")
        elif f.endswith((".html", ".json", ".yml")):
            text = open(path, encoding="utf-8", errors="replace").read()
            if f.endswith(".html"):
                owner = next((ident for folder, ident in decision_sets if path.startswith(folder)), None)
                for m in sorted(set(decision.findall(text))):
                    if old_line.match(path):
                        # A released tag can't change any more: printed, not counted.
                        print(f"note: decision number in an older version's page: {path}: {m}")
                    elif owner is None:
                        errors.append(f"{path}: contains decision number {m}")
                    else:
                        print(f"note: decision number in generated page: {path}: {m}")
                        decisions_seen[owner] += 1
            if publish:
                for s in ("data-standin", 'class="gstep pending"'):
                    if s in text:
                        errors.append(f"{path}: not ready to publish: {s!r} ({text.count(s)})")
            scanned_text = text
            for s in allowed:
                scanned_text = scanned_text.replace(s, "")
            for s in forbidden:
                if s in scanned_text:
                    errors.append(f"{path}: contains {s!r}")
        if not f.endswith(".html"):
            continue
        checked += 1
        parser = Links()
        parser.feed(text)
        for link in parser.found:
            u = urlsplit(link)
            if u.scheme or u.netloc or not u.path:
                continue
            links += 1
            base = site if u.path.startswith("/") else root
            target = os.path.normpath(os.path.join(base, unquote(u.path).lstrip("/")))
            if os.path.isdir(target):
                target = os.path.join(target, "index.html")
            if not os.path.isfile(target):
                rel = os.path.relpath(target, site).replace(os.sep, "/") + "/"
                page = next((p for p in planned if rel.startswith(p)), None)
                if page:
                    waiting[page] = waiting.get(page, 0) + 1
                else:
                    errors.append(f"{path}: broken link {link}")
print(f"links: {links} relative links in {checked} pages")
print(f"manual pages: {manual_pages} audited")
for source in sources:
    seen, ceiling = decisions_seen[source["id"]], source.get("decisionNumbers", 0)
    print(f"{source['id']}: {seen} decision numbers in generated pages (ceiling {ceiling})")
    if seen > ceiling:
        errors.append(f"{source['id']}: {seen} decision numbers in generated pages, the ceiling is {ceiling}")
    elif seen < ceiling:
        print(f"note: {source['id']}: lower decisionNumbers in sources.json to {seen}")
for page, count in sorted(waiting.items()):
    print(f"  not built yet: {page} ({count} links)")

# Both editions in one reference (tools/site/editions.py): the marks are there, don't leak onto unchanged pages,
# and nothing is listed twice.
toolkit = os.path.join(site, "mod-development", "reference", "toolkit")
for name, wanted, unwanted in (("ModdingToolkit.UnityPlugin.html", "Game Pass only", None),
                               ("ModdingToolkit.ModMenu.html", "cwan-ed-both", None),
                               ("ModdingToolkit.GameInfo.html", None, "cwan-ed"),
                               ("editions.html", None, None)):
    path = os.path.join(toolkit, name)
    if not os.path.isfile(path):
        errors.append(f"missing page: {path}")
        continue
    text = open(path, encoding="utf-8").read()
    if wanted and wanted not in text:
        errors.append(f"{path}: {wanted!r} is missing")
    if unwanted and unwanted in text:
        errors.append(f"{path}: {unwanted!r} on a page where both editions agree")
# A member whose only difference is the plugin's type says the reader's code stays the same; ToGuid's differs.
for name in ("ModdingToolkit.ModMenu.html", "editions.html"):
    path = os.path.join(toolkit, name)
    if os.path.isfile(path) and "Your code is the same on both editions" not in open(path, encoding="utf-8").read():
        errors.append(f"{path}: 'Your code is the same on both editions' is missing")
path = os.path.join(toolkit, "ModdingToolkit.ModInterop.html")
text = open(path, encoding="utf-8").read() if os.path.isfile(path) else ""
block = re.search(r'<h3 id="ModdingToolkit_ModInterop_ToGuid_.*?(?=<h3 |</article>)', text, re.S)
if not block or "Your code is the same on both editions" in block[0]:
    errors.append(f"{path}: ToGuid's block is missing or says the code is the same")
index = json.load(open(os.path.join(site, "index.json"), encoding="utf-8"))
listed = collections.Counter(key.rsplit("/", 1)[-1] for key in index if "/reference/toolkit/" in "/" + key)
for name in sorted(os.listdir(toolkit)):
    if name.startswith("ModdingToolkit.") and name.endswith(".html") and listed[name] != 1:
        errors.append(f"search index: {listed[name]} entries for {name}")

# The pages that only send the reader on (moved.py): {file: where it leads in the latest version, or ""}. They have no
# navigation and no frame of their own. Each link leads to a file, with its heading.
calls_path = versions.set_path("wobblyscript") + "/"
moved = {os.path.join(site, *calls_path.strip("/").split("/"), *name.split("/")): where
         for name, where in versions.moved(site, calls_path).items()}
for path in moved:
    with open(path, encoding="utf-8") as f:
        found = re.search(r'<meta http-equiv="refresh" content="0; url=([^"]*)">', f.read())
    where, _, heading = html.unescape(found[1]).partition("#") if found else ("", "", "")
    target = os.path.normpath(os.path.join(os.path.dirname(path), unquote(where)))
    if not where or not os.path.isfile(target):
        errors.append(f"{path}: leads to no page")
    elif heading:
        with open(target, encoding="utf-8") as f:
            if f'id="{heading}"' not in f.read():
                errors.append(f"{path}: {where} has no {heading!r}")

# Addresses kept for links from elsewhere (forward/): no navigation. Each id of the old examples page leads to the
# heading that has its text now.
section = os.path.join(site, "mod-development")
forwards = {os.path.join(section, "lua-examples.html")}
path = os.path.join(section, "lua-examples.html")
if os.path.isfile(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    for ident in ("say-hello-to-everyone-who-joins", "a-countdown", "a-whole-game-tag", "example-packs"):
        found = re.search(rf'id="{ident}"><a href="([^"#]*)(?:#([^"]*))?"', text)
        target = os.path.join(section, found[1]) if found else ""
        if not os.path.isfile(target):
            errors.append(f"{path}: {ident!r} leads to no page")
        elif found[2]:
            with open(target, encoding="utf-8") as f:
                if f'id="{found[2]}"' not in f.read():
                    errors.append(f"{path}: {found[1]} has no {found[2]!r}")

# One navigation for Mod Development: a single list, on every page of the section, each page in it exactly once.
section = os.path.join(site, "mod-development")
tocs = sorted(os.path.relpath(os.path.join(r, f), site).replace(os.sep, "/")
              for r, _, fs in os.walk(section) if not old_line.match(r) for f in fs if f == "toc.json")
if tocs != ["mod-development/toc.json"]:
    errors.append(f"Mod Development needs exactly one navigation list, found: {', '.join(tocs) or 'none'}")
else:
    def addresses(items):
        for item in items:
            if item.get("href"):
                yield item["href"]
            yield from addresses(item.get("items") or [])

    def marks_itself(text, path):
        """The page has one written list, and the deepest marked entry of it leads to the page."""
        lists = re.findall(r'<nav class="toc cwan-toc0".*?</nav>', text, re.S)
        if len(lists) != 1:
            return False
        marked = re.findall(r'<li class="[^"]*\bactive\b[^"]*">(?:<span class="expand-stub"></span>)?'
                            r'<a class="[^"]*" href="([^"]*)"', lists[0])
        if not marked:
            return False
        return os.path.normpath(os.path.join(os.path.dirname(path), unquote(html.unescape(marked[-1]).split("#")[0]))) \
            == os.path.normpath(path)

    nav = json.load(open(os.path.join(section, "toc.json"), encoding="utf-8"))["items"]
    tops = [(item["name"], bool(item.get("expanded"))) for item in nav]
    wanted = [("Start here", False), ("C# mods", False), ("Lua scripts", False), ("Roadmap", False)]
    if tops != wanted:
        errors.append(f"navigation: top entries are {tops}, expected {wanted}")
    in_nav = collections.Counter(posixpath.normpath(h.split("#")[0]) for h in addresses(nav) if not urlsplit(h).scheme)
    nav_pages = 0
    for root, _, files in os.walk(section):
        for f in files:
            if not f.endswith(".html") or f == "toc.html" or f.startswith("_") or old_line.match(root):
                continue
            path = os.path.join(root, f)
            if path in moved or path in forwards:
                continue
            nav_pages += 1
            rel = os.path.relpath(path, section).replace(os.sep, "/")
            text = open(path, encoding="utf-8").read()
            if in_nav[rel] != 1:
                errors.append(f"{path}: {in_nav[rel]} entries in the navigation, expected 1")
            found = re.search(r'<meta name="docfx:tocrel" content="([^"]*)"', text)
            if not found or os.path.normpath(os.path.join(root, found[1])) != os.path.join(section, "toc.html"):
                errors.append(f"{path}: its navigation list is {found and found[1]!r}, not the section's")
            for needed in ('data-layout=""', 'id="toc"', 'id="affix"', 'class="cwan-secnav"', 'class="cwan-crumb0"',
                           "<!-- cwan:toc-top -->"):
                if needed not in text:
                    errors.append(f"{path}: {needed!r} is missing")
            if not marks_itself(text, path):
                errors.append(f"{path}: the written list doesn't mark this page")
            inside_reference = rel.startswith("reference/")
            # Off in the reference, and on the pages where a track or the list ends.
            off = inside_reference or rel in ("csharp.html", "lua-scripts.html", "roadmap.html")
            if ('id="nextArticle"' in text) == off and 'data-yaml-mime="ManagedReference"' not in text:
                errors.append(f"{path}: next/previous is {'on' if off else 'off'} here")
    for rel in sorted(in_nav):
        if not os.path.isfile(os.path.join(section, rel)):
            errors.append(f"navigation: entry without a page: {rel}")
    print(f"navigation: {nav_pages} Mod Development pages, {sum(in_nav.values())} entries, one list")

# The Guides section (tools/site/guides.py): every guide is built at its old address, with the one list marking it.
for folder in ["guides", *guides.FOLDERS]:
    path = os.path.join(site, folder, "index.html")
    if not os.path.isfile(path):
        errors.append(f"missing page: {path}")
        continue
    text = open(path, encoding="utf-8").read()
    lists = re.findall(r'<nav class="gside".*?</nav>', text, re.S)
    linked = re.findall(r'<a href="\.\./([^"/]+)/"', lists[0]) if len(lists) == 1 else []
    marked = re.findall(r'<a href="\.\./([^"/]+)/" aria-current="page"', lists[0]) if len(lists) == 1 else []
    if linked != ["guides", *guides.FOLDERS] or marked != [folder]:
        errors.append(f"{path}: the list of guides is incomplete or doesn't mark this page")
    ids = collections.Counter(re.findall(r'\sid="([^"]*)"', text))
    errors += [f"{path}: id {i!r} is there {n} times" for i, n in ids.items() if n > 1]
    toc = re.search(r'<nav class="gtoc".*?</nav>', text, re.S)
    errors += [f"{path}: 'In this article' leads to no {i!r}"
               for i in re.findall(r'href="#([^"]*)"', toc[0] if toc else "") if i not in ids]
print(f"guides: {len(guides.FOLDERS)} pages and the start page, one list")

# The versions of the reference. Every page of a set has the control; an older version's page also asks not to be
# indexed, says which version it is, and is in neither the search nor the sitemap.
recorded = {entry["id"]: entry.get("lines", []) for entry in json.load(open(os.path.join(site, "versions.json")))}
sitemap = open(os.path.join(site, "sitemap.xml"), encoding="utf-8").read()
old_folders = []
for source in sources:
    for number, line in enumerate(recorded.get(source["id"], [])):
        folder = os.path.join(site, *line["path"].strip("/").split("/"))
        found = versions.pages(site, line["path"])
        if not found:
            errors.append(f"versions: {source['id']} {line['line']}: no pages at {line['path']}")
        for name in sorted(found):
            path = os.path.join(folder, *name.split("/"))
            text = open(path, encoding="utf-8").read()
            if text.count('<details class="cwan-versions">') != 1:
                errors.append(f"{path}: the version control is missing")
            if (versions.NOINDEX in text) != bool(number) or ('class="alert alert-warning cwan-old"' in text) != bool(number):
                errors.append(f"{path}: the noindex tag and the notice belong on older versions, and only there")
        if number:
            latest = os.path.join(site, *recorded[source["id"]][0]["path"].strip("/").split("/"))
            errors += [f"versions: {line['path']}{name}: the latest has no page of that name" for name in sorted(found)
                       if name.startswith("lua/") and not os.path.isfile(os.path.join(latest, *name.split("/")))]
            old_folders.append(line["path"])
            print(f"{source['id']} {line['line']}: {len(found)} pages ({line['tag']})")
for root, _, _ in os.walk(os.path.join(site, "mod-development", "reference")):
    relative = os.path.relpath(root, site).replace(os.sep, "/") + "/"
    if old_line.match(root) and not relative.startswith(tuple(old_folders) or ("-",)):
        errors.append(f"versions: {relative} is not in versions.json")
for path in old_folders:
    if path in sitemap or any(path in "/" + key for key in index):
        errors.append(f"versions: {path} is in the search index or the sitemap")

# The Lua calls pages are built from WobblyScript's docs/script-calls.md: every entry of the file they show has its
# anchor on its own page and on the overview, the list holds every page, and the overview and the manual link each
# other.
page = os.path.join(site, "mod-development", "reference", "wobblyscript", "lua.html")
folder = os.path.join(site, "mod-development", "reference", "wobblyscript", "lua")
if not os.path.isfile(page) or not os.path.isdir(folder):
    errors.append(f"missing page: {page} or folder: {folder}")
else:
    text = open(page, encoding="utf-8").read()
    for wanted in ('id="core-1"', 'id="lua-builtins"'):
        if wanted not in text:
            errors.append(f"{page}: {wanted} is missing")
    try:
        doc = script_calls.parse(open("_src/WobblyScript/docs/script-calls.md", "rb").read())
    except (OSError, script_calls.Refused):
        doc = script_calls.parse(open("data/script-calls/WobblyScript/script-calls.md", "rb").read())
    on_disk = {f"{folder}{os.sep}{f}": open(os.path.join(folder, f), encoding="utf-8").read()
               for f in sorted(os.listdir(folder)) if f.endswith(".html") and f != "toc.html"
               and f"lua/{f}" not in versions.moved(site, versions.set_path("wobblyscript") + "/")}
    lua_texts = {page: text, **on_disk}

    def article_ids(source):
        article = re.search(r"<article\b.*?</article>", source, re.S)
        return collections.Counter(html.unescape(i)
                                   for i in re.findall(r'\sid="([^"]*)"', article[0] if article else ""))

    counts = {p: article_ids(source) for p, source in lua_texts.items()}
    anchors = script_calls.anchors(doc)
    if len(anchors) < 30:
        errors.append(f"{page}: only {len(anchors)} entries in the file it shows")
    for one in lua_pages.pages(doc):
        own = os.path.join(folder, f"{one.slug}.html")
        if own not in lua_texts:
            errors.append(f"missing page: {own}")
            continue
        if one.cls:
            ident = anchors[(one.n, one.section.entries.index(one.cls))]
            errors += [f"{p}: id {ident!r} is there {counts[p][ident]} times, expected 1"
                       for p in (own, page) if counts[p][ident] != 1]
            if f'href="lua/{one.slug}.html"' not in html.unescape(text):
                errors.append(f"{page}: no link to lua/{one.slug}.html")
        for m, _ in one.entries:
            ident = anchors[(one.n, m)]
            errors += [f"{p}: id {ident!r} is there {counts[p][ident]} times, expected 1"
                       for p in (own, page) if counts[p][ident] != 1]
            if f'href="lua/{one.slug}.html#{ident}"' not in html.unescape(text):
                errors.append(f"{page}: no link to lua/{one.slug}.html#{ident}")
    for p, ids in counts.items():
        errors += [f"{p}: id {i!r} is there {n} times" for i, n in ids.items() if n > 1]
    builtins = os.path.join(folder, "lua-builtins.html")
    if builtins not in lua_texts:
        errors.append(f"missing page: {builtins}")
    else:
        for stale in ("A reference with every call's arguments is coming", 'id="not-described-yet"'):
            if stale in html.unescape(lua_texts[builtins]):
                errors.append(f"{builtins}: holds {stale!r}")
    if 'id="who-a-call-works-for"' not in text:
        errors.append(f"{page}: id=\"who-a-call-works-for\" is missing")
    legend = text.split('class="cwan-lua')[0].split('id="who-a-call-works-for"')[-1]
    if "<strong>modkit-only</strong>" not in legend:
        errors.append(f"{page}: the legend lacks 'modkit-only'")
    if any(e.cheats for s in doc.sections for e in s.entries) and "<strong>Needs cheats</strong>" not in legend:
        errors.append(f"{page}: the legend lacks 'Needs cheats'")
    for p, source in lua_texts.items():
        errors += [f"{p}: unknown mark {m!r}" for m in sorted(
            set(re.findall(r'class="cwan-mark cwan-mark-([^"]*)"', source)) - set(lua_pages.MARK_WORDS) - {"cheats"})]

    def named(items, name):
        for item in items:
            if item.get("name") == name:
                return item
            below = named(item.get("items") or [], name)
            if below:
                return below

    listed = json.load(open(os.path.join(site, "mod-development", "toc.json"), encoding="utf-8"))["items"]
    entry = named(listed, "WobblyScript Lua calls") or {}
    if not entry.get("href", "").endswith("wobblyscript/lua.html"):
        errors.append(f"navigation: WobblyScript Lua calls leads to {entry.get('href')!r}")
    children = sorted(os.path.normpath(os.path.join(site, "mod-development", item.get("href", "")))
                      for item in entry.get("items") or [])
    if children != sorted(on_disk):
        errors.append(f"navigation: the Lua calls entries are {children}, the pages are {sorted(on_disk)}")
    index = json.load(open(os.path.join(site, "index.json"), encoding="utf-8"))
    base = "mod-development/reference/wobblyscript/"
    # The search finds each table: the last name of its first entry is in its page's words and in the overview's.
    # A page without entries: the last name of its class, or of its module.
    for one in lua_pages.pages(doc):
        named_by = one.entries[0][1].key if one.entries else one.cls.key if one.cls else one.section.module
        word = re.split(r"[ .:]", named_by)[-1]
        for name in (f"lua/{one.slug}.html", "lua.html"):
            if word not in " ".join(str(v) for v in index.get(base + name, {}).values()):
                errors.append(f"index.json: {name} lacks {word!r}")
    if os.path.isfile("tools/site/static_nav.py"):
        for p, source in lua_texts.items():
            lists = re.findall(r'<nav class="toc cwan-toc0".*?</nav>', source, re.S)
            marked = re.findall(r'<li class="[^"]*\bactive\b[^"]*">(?:<span class="expand-stub"></span>)?'
                                r'<a class="[^"]*" href="([^"]*)"', lists[0]) if len(lists) == 1 else []
            if not marked or os.path.normpath(os.path.join(
                    os.path.dirname(p), unquote(html.unescape(marked[-1]).split("#")[0]))) != os.path.normpath(p):
                errors.append(f"{p}: the written list doesn't mark this page")
            if p != page:
                trail = re.search(r'<ol class="breadcrumb cwan-crumb1">(.*?)</ol>', source, re.S)
                last = re.findall(r"<li[^>]*>(.*?)</li>", trail[1], re.S) if trail else []
                if not last or html.unescape(re.sub(r"<[^>]+>", "", last[-1])) != "WobblyScript Lua calls":
                    errors.append(f"{p}: the written trail doesn't end at WobblyScript Lua calls")
    if os.path.isfile("_manuals/WobblyScript/manual.json"):
        manual_dir = os.path.join(site, "mods", "wobblyscript", "manual")
        start = os.path.join(manual_dir, "index.html")
        players = os.path.join(manual_dir, "players-without-mods", "index.html")
        errors += [f"missing page: {p}" for p in (start, players) if not os.path.isfile(p)]
        if os.path.isfile(start):
            started = open(start, encoding="utf-8").read()
            errors += [f"{start}: no link to {link}" for link in
                       ('mod-development/reference/wobblyscript/lua.html"',
                        'mod-development/reference/wobblyscript/lua.html#lua-builtins"') if link not in started]
        # A reference held at an older release (publish.py) links to GitHub: the manual here is a newer one.
        built = json.load(open("_src/versions.json", encoding="utf-8"))
        same = json.load(open("_manuals/WobblyScript/manual.json", encoding="utf-8")).get("tag") \
            == next((s["ref"] for s in built if s["id"] == "wobblyscript"), None)
        if same and "mods/wobblyscript/manual/players-without-mods/" not in text:
            errors.append(f"{page}: no link to the manual's page for players without mods")
    if publish and "aren't here yet" in html.unescape(text):
        errors.append(f"{page}: not ready to publish: it shows the kept copy, not the release's file")
mods = os.path.join(site, "mods")
for mod in (os.listdir(mods) if os.path.isdir(mods) else []):
    errors += [f"{os.path.join(mods, mod, 'manual', n)}: a reference file built as a manual page"
               for n in ("script-calls", "lua-builtins") if os.path.isdir(os.path.join(mods, mod, "manual", n))]

# The Mod Development typography: the rules ship, the wrong/right pairs are whole, and no other page loads them.
css = open(os.path.join(site, "public", "main.css"), encoding="utf-8").read()
errors += [f"public/main.css: {rule!r} is missing"
           for rule in ("article h2::before", ".pair.no", "@view-transition{navigation:none}",
                        "article [id]{scroll-margin-top:76px}", ">main>.affix{margin-left:-230px}") if rule not in css]
docfx_css = open(os.path.join(site, "public", "docfx.min.css"), encoding="utf-8").read()
if "@view-transition" in docfx_css and css.rfind("@view-transition{navigation:none}") < 0:
    errors.append("public/main.css: DocFX's page fade is not switched off")
for root, _, files in os.walk(os.path.join(site, "assets")):
    for name in files:
        if name.endswith(".css") and "view-transition" in open(os.path.join(root, name), encoding="utf-8").read():
            errors.append(f"assets/{name}: a view transition on the generator's pages")
page = os.path.join(site, "mod-development", "steam-and-game-pass.html")
text = open(page, encoding="utf-8").read()
for kind in ("no", "yes"):
    found = text.count(f'class="pair {kind}"')
    if found != 6:
        errors.append(f"{page}: {found} 'pair {kind}' blocks, expected 6")
for n, block in enumerate(re.findall(r'class="pair no"(.*?)</div>', text, re.S), 1):
    if len(re.findall(r"<pre\b", block)) != 1:
        errors.append(f"{page}: 'pair no' number {n} must hold exactly one code block")
for root, _, files in os.walk(site):
    top = os.path.relpath(root, site).split(os.sep)[0]
    for f in files:
        path = os.path.join(root, f)
        if (top in ("mods", "install", "help", "contact", "parents") or path == os.path.join(site, "index.html")) and f.endswith(".html"):
            if "public/main.css" in open(path, encoding="utf-8").read():
                errors.append(f"{path}: loads the Mod Development stylesheet")

# The update picture sits at the step it shows: before the "Apply changes" step, not under it.
page = os.path.join(site, "help", "index.html")
if os.path.isfile(page):
    text = open(page, encoding="utf-8").read()
    update = text.partition('id="update"')[2].partition('id="remove-a-mod"')[0]
    picture = update.find(f'alt="{guide.PICTURES["update-all"]}"')
    step = update.find('then press "Apply changes"')
    if step < 0:
        errors.append(f"{page}: the update steps have no \"Apply changes\" step")
    elif picture > step:
        errors.append(f"{page}: the update-all picture comes after the \"Apply changes\" step")

# The in-site links of every Mod Development page, anchors included. Not the generated toolkit reference.
for root, _, files in os.walk(os.path.join(site, "mod-development")):
    if (root + os.sep).startswith(generated):
        continue
    for f in files:
        if not f.endswith(".html"):
            continue
        page = os.path.join(root, f)
        parser = Links()
        parser.feed(open(page, encoding="utf-8").read())
        for link in parser.found:
            u = urlsplit(link)
            if u.scheme or u.netloc or not u.fragment:
                continue
            target = os.path.normpath(os.path.join(root, unquote(u.path))) if u.path else page
            if os.path.isdir(target):
                target = os.path.join(target, "index.html")
            if os.path.isfile(target) and f'id="{u.fragment}"' not in open(target, encoding="utf-8").read():
                errors.append(f"{page}: no anchor for {link}")

# A reference link whose uid doesn't exist is left as a dead "xref:" address (docfx.json also makes it a build error).
reference = os.path.join(site, "mod-development", "reference") + os.sep
for root, _, files in os.walk(os.path.join(site, "mod-development")):
    for f in files:
        page = os.path.join(root, f)
        if f.endswith(".html") and not page.startswith(reference):
            text = open(page, encoding="utf-8").read()
            errors += [f"{page}: unresolved reference link: {s}" for s in ('href="xref:', "&lt;xref:") if s in text]

# Sentences waiting for an answer, and the roadmap's date.
held, notes = holds.check(["mod-development", "overwrite"], site, publish)
errors += held
for note in notes:
    print(note)
warning = holds.roadmap_warning(os.path.join("mod-development", "roadmap.md"), datetime.date.today())
if warning:
    print(warning)

# No fonts, scripts, styles or pictures from another host.
outside = re.compile(r"""(?:\bsrc\s*=\s*["']?|\bsrcset\s*=\s*["']?|<link\b[^>]*?\bhref\s*=\s*["']?|url\(\s*["']?|@import\s+["']?)\s*(?:https?:|//)""", re.I)
scanned = 0
for root, _, files in os.walk(site):
    for f in files:
        if f.endswith((".html", ".css")) and not manual_page.match(os.path.join(root, f)):
            scanned += 1
            path = os.path.join(root, f)
            for m in outside.finditer(open(path, encoding="utf-8", errors="replace").read()):
                errors.append(f"{path}: outside request: {m.group(0)[:80]!r}")
print(f"outside requests: {scanned} html and css files scanned")


class Home(HTMLParser):
    """What the home page makes a browser fetch: (path, is a hero WebP at 480)."""

    def __init__(self):
        super().__init__()
        self.files, self.hero, self.webp, self.in_hero = set(), set(), None, False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "div" and a.get("class") == "stack":
            self.in_hero = True
        if tag == "section" and a.get("class") != "hero":
            self.in_hero = False
        if tag == "source":
            entries = sorted((int(w[:-1]), p) for p, w in (e.split() for e in a["srcset"].split(", ")))
            self.files.add(([p for w, p in entries if w <= 960] or [entries[0][1]])[-1])
            if self.in_hero:
                self.hero.add(entries[0][1])
            self.webp = True
        elif tag == "img":
            if not self.webp:
                self.files.add(a["src"])
                if self.in_hero:
                    self.hero.add(a["src"])
            self.webp = False
        elif tag == "script" and a.get("src"):
            self.files.add(a["src"])
        elif tag == "link":
            if a.get("rel") == "stylesheet" or a.get("href", "").endswith(".ico"):
                self.files.add(a["href"])


home = Home()
home.feed(open(os.path.join(site, "index.html"), encoding="utf-8").read())
size = lambda rel: os.path.getsize(os.path.join(site, rel))
# site.css: 35 since the Guides section and its list came in.
for label, value, limit in (("home html", size("index.html"), 40), ("site.css", size("assets/site.css"), 35),
                            ("site.js", size("assets/site.js"), 4),
                            ("hero pictures (480 WebP)", sum(map(size, home.hero)), 150),
                            ("everything Home loads (960 WebP)", size("index.html") + sum(map(size, home.files)), 1229)):
    print(f"budget: {label}: {value / 1024:.1f} KB of {limit}")
    if value > limit * 1024:
        errors.append(f"over budget: {label}: {value / 1024:.1f} KB, limit {limit}")

for command in (["tools/site/build.py", "--check"], ["tools/site/contrast.py"]):
    r = subprocess.run([sys.executable, "-I", "-B", *command], capture_output=True, text=True)
    print((r.stdout + r.stderr).strip() or f"{command[0]} {' '.join(command[1:])}: ok")
    if r.returncode:
        errors.append(f"{' '.join(command)} failed")

if not local:
    if subprocess.run(["gh", "auth", "status"], capture_output=True).returncode == 0:
        for source in sources:
            r = subprocess.run(["gh", "api", f"repos/Wobbly-CWAN/{source['repo']}", "-q", ".visibility"],
                               capture_output=True, text=True)
            if r.stdout.strip() != "public":
                errors.append(f"repo not public: {source['repo']}")
    else:
        print("gh not logged in: visibility not checked")

for e in errors[:100]:
    print("ERROR", e)
if errors:
    sys.exit(f"{len(errors)} errors")
print("site checks passed")
