#!/usr/bin/env python3
"""Writes the player pages into the DocFX output, from what the CWAN client reads.

    build.py --meta <CWAN-meta> --media <folder with index.json and the files> --out _site [--base-path /]
             [--manuals <folder fetch_manuals.py wrote>]
    build.py --sync-chrome     write the top bar and footer into templates/cwan/layout/_master.tmpl
    build.py --check           fail if that file differs from what --sync-chrome would write
"""
import argparse
import collections
import datetime
import hashlib
import html
import io
import json
import os
import re
import sys
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import chrome  # noqa: E402
import guide  # noqa: E402
import guides  # noqa: E402
import manual  # noqa: E402
import previews  # noqa: E402
import versions  # noqa: E402
import twopcs  # noqa: E402
import worlds  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TWIN = "-IL2CPP"
DISCUSSIONS = "https://github.com/orgs/Wobbly-CWAN/discussions"
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
PLACEHOLDER_HUE = {"BuildMode": 28, "VehicleHandling": 200, "LostAndFound": 165, "HostTools": 265}


def e(text):
    return html.escape(str(text), quote=True)


# ------------------------------------------------------------------ catalog
def version_key(version):
    epoch, _, rest = version.rpartition(":")
    parts = [(1, int(x), "") if x.isdigit() else (0, 0, x) for x in re.split(r"(\d+)", rest) if x]
    return (int(epoch or 0), parts)


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_catalog(meta):
    """{identifier: newest .ckan} for everything with a release."""
    found = {}
    for entry in sorted(os.listdir(meta)):
        folder = os.path.join(meta, entry)
        if entry.startswith(".") or not os.path.isdir(folder):
            continue
        for name in sorted(os.listdir(folder)):
            if name.endswith(".ckan"):
                data = read_json(os.path.join(folder, name))
                best = found.get(data["identifier"])
                if best is None or version_key(data["version"]) > version_key(best["version"]):
                    found[data["identifier"]] = data
    return found


def first_sentence(abstract):
    first = re.split(r"(?<=[.!?])\s", abstract.strip(), maxsplit=1)[0]
    if len(first) <= 90:
        return first
    return abstract[:90].rsplit(" ", 1)[0].rstrip(" ,;:.") + "…"


DEVTOOL = "developer-tool"


def is_helper(ident, catalog, helpers):
    """Not one of the players' mods: added by CWAN when a mod needs it, or a tool for mod developers."""
    return ident in helpers or bool({"library", DEVTOOL} & set(catalog[ident].get("tags", [])))


def stated_range(data):
    """(lowest, highest) game version a release says it supports; None where it doesn't say."""
    exact = data.get("game_version")
    bounds = (data.get("game_version_min") or exact, data.get("game_version_max") or exact)
    return tuple(None if b == "any" else b for b in bounds)


def two_parts(version):
    return tuple(int(x) for x in version.split(".")[:2])


def game_groups(meta):
    """The known builds cut to two parts, newest first: what a player picks from."""
    path = os.path.join(meta, "builds.json")
    if not os.path.isfile(path):
        sys.exit(f"error: no game build list at {path}")
    groups = {two_parts(v) for v in read_json(path)}
    return [".".join(map(str, g)) for g in sorted(groups, reverse=True)]


def games_for(mod, groups):
    """The groups inside the mod's range; a missing bound is open."""
    low = two_parts(mod["game_min"]) if mod["game_min"] else None
    high = two_parts(mod["game_max"]) if mod["game_max"] else None
    return [g for g in groups if (low is None or low <= two_parts(g)) and (high is None or two_parts(g) <= high)]


def range_words(low, high):
    """("Game version(s)", "0.9 to 1.2"), or None when the release states nothing."""
    if low and low == high:
        return "Game version", low
    if low and high:
        return "Game versions", f"{low} to {high}"
    if low:
        return "Game version", f"{low} or newer"
    if high:
        return "Game versions", f"up to {high}"
    return None


def authors(data):
    """The catalog's author field as a list of names. It is a string or a list there."""
    value = data.get("author") or []
    names = [value] if isinstance(value, str) else list(value)
    return [n.strip() for n in names if isinstance(n, str) and n.strip()]


def by_line(names):
    """"by A", "by A and B", "by A, B and C": every name, none cut. Empty when the entry names nobody."""
    if not names:
        return ""
    return "by " + (names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1])


def listed_mods(meta, config):
    """The mods a player picks: every module that isn't a helper."""
    return {i: m for i, m in modules(meta, config).items() if not m["library"]}


HOWTO_LINES, HOWTO_LENGTH = 8, 160
TOOLKIT = ("ModdingToolkit", "ModdingToolkit" + TWIN)
PLAY_TOGETHER = ("HostTools", "WobblyScript")  # their pages link to /friends/
ONLINE = {"host": "Online: only the host needs it.", "everyone": "Online: everyone in the game needs it.",
          "local": "Online: it only changes your own game."}


def howto_lines(ident, lines):
    """A mod's "How to use it": at most HOWTO_LINES lines of plain text. A longer or other value stops the build."""
    if not lines:
        return []
    if (not isinstance(lines, list) or len(lines) > HOWTO_LINES
            or not all(isinstance(line, str) and len(line) <= HOWTO_LENGTH for line in lines)):
        sys.exit(f"error: {ident}: \"how to use it\" must be a list of at most {HOWTO_LINES} lines "
                 f"of {HOWTO_LENGTH} characters")
    return lines


def typed(line):
    """Escaped, with the text between backticks shown as something to type."""
    return re.sub("`([^`]+)`", r"<code>\1</code>", e(line))


def check_howto_ids(mods, config):
    for ident in config.get("howto", {}):
        if ident not in mods:
            sys.exit(f"error: data/site.yml: howto for {ident}, which isn't a listed mod")


def rich(line):
    """typed(), plus **bold** and [text](address)."""
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", typed(line))
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', text)


def section_part(part):
    """One part of a mod_sections section: text (a paragraph), sub (a small heading), steps, bullets or a table
    whose first row is the header."""
    (kind, value), = part.items()
    if kind == "text":
        return f"<p>{rich(value)}</p>"
    if kind == "sub":
        return f"<h3>{rich(value)}</h3>"
    if kind in ("steps", "bullets"):
        tag = "ol" if kind == "steps" else "ul"
        return f"<{tag}>" + "".join(f"<li>{rich(line)}</li>" for line in value) + f"</{tag}>"
    if kind == "table":
        rows = "".join("<tr>" + "".join(f"<{cell}>{rich(c)}</{cell}>" for c in row) + "</tr>\n"
                       for cell, row in [("th", value[0])] + [("td", r) for r in value[1:]])
        return f'<div class="mtable"><table>\n{rows}</table></div>'
    sys.exit(f"error: data/site.yml: mod_sections: no such part: {kind}")


def check_section_ids(mods, config):
    for ident in config.get("mod_sections", {}):
        if ident not in mods:
            sys.exit(f"error: data/site.yml: mod_sections for {ident}, which isn't a listed mod")


KEYWORDS = 15


def keywords(ident, words):
    """A mod's search words: at most KEYWORDS single words. Another value stops the build."""
    if not words:
        return []
    if (not isinstance(words, list) or len(words) > KEYWORDS
            or not all(isinstance(word, str) and len(word.split()) == 1 for word in words)):
        sys.exit(f"error: {ident}: keywords must be a list of at most {KEYWORDS} single words")
    return words


def check_keyword_ids(catalog, config):
    """Helpers count: the toolkit is one, and its words are found once helper libraries are shown."""
    for ident in config.get("keywords", {}):
        if ident not in catalog:
            sys.exit(f"error: data/site.yml: keywords for {ident}, which isn't in the catalog")


def console_picture():
    """The picture of the console with a bind typed, from data/previews.json."""
    return "".join(previews.figure(x, "../mod-development/previews/") for x in previews.load()
                   if x["file"] == "g07-console-bind.jpg")


def load_commands():
    """The tables of /console/ (data/commands.yml). Every row has all four cells."""
    import yaml
    with open(os.path.join(ROOT, "data", "commands.yml"), encoding="utf-8") as f:
        groups = yaml.safe_load(f)
    for group in groups:
        for row in group["rows"]:
            if set(row) != {"type", "what", "cheats", "who"} or not all(isinstance(v, str) and v for v in row.values()):
                sys.exit(f"error: data/commands.yml: {group['id']}: a row needs type, what, cheats and who: {row}")
    return groups


def command_warnings(groups, mods):
    return [f"warning: {g['id']}: the catalog has {mods[g['id']]['version']}, data/commands.yml was checked against {g['version']}"
            for g in groups if g["id"] in mods and version_key(mods[g["id"]]["version"]) > version_key(g["version"])]


def gamepass_by_needs(ident, catalog, delisted, seen=()):
    """A mod with no -IL2CPP edition of its own, such as a script pack, that asks for "X or X-IL2CPP" (any_of) and
    can have everything it needs on PC Game Pass. It is one download for both editions."""
    depends = catalog[ident].get("depends", [])
    if ident + TWIN in catalog or ident in seen or not any("any_of" in d for d in depends):
        return False

    def met(need):
        if "any_of" in need:
            return any(met(option) for option in need["any_of"])
        name = need["name"]
        return name in catalog and name not in delisted and (
            name.endswith(TWIN) or gamepass_by_needs(name, catalog, delisted, (*seen, ident)))

    return all(met(d) for d in depends)


def modules(meta, config):
    """Every module in the catalog that isn't delisted; a -IL2CPP twin is its mod's Game Pass build."""
    catalog = load_catalog(meta)
    delisted = read_json(os.path.join(meta, "delisted.json")).get("mods", {})
    helpers = set(config.get("helpers", []))
    mods = {}
    for ident, data in catalog.items():
        if ident in delisted or (ident.endswith(TWIN) and ident[:-len(TWIN)] in catalog):
            continue
        twin = catalog.get(ident + TWIN, {})
        tagline = data.get("x_cwan_tagline")
        if not tagline:
            tagline = config.get("taglines", {}).get(ident)
            if tagline:
                print(f"warning: {ident}: interim tagline from data/site.yml")
            else:
                tagline = first_sentence(data["abstract"])
        low, high = stated_range(data)
        gp_min, gp_max = stated_range(twin) if twin and not ident.endswith(TWIN) else (None, None)
        names = authors(data)
        names += [n for n in authors(twin) if n not in names]   # the Game Pass build's makers get credit too
        if not names:
            print(f"warning: {ident}: no author in the catalog")
        mods[ident] = {
            "id": ident, "name": data["name"], "version": data["version"], "tagline": tagline,
            "date": max(data.get("release_date", ""), twin.get("release_date", "")), "gamepass": ident + TWIN in catalog or gamepass_by_needs(ident, catalog, delisted),
            "experimental": bool(data.get("x_cwan_experimental")) or ident in config.get("experimental", []),
            "library": is_helper(ident, catalog, helpers), "devtool": DEVTOOL in data.get("tags", []),
            "steam": not ident.endswith(TWIN),
            "author": ", ".join(names), "authors": names,
            "abstract": data["abstract"].strip(), "resources": data.get("resources", {}),
            "download": data.get("download"),
            "license": data.get("license"), "game_min": low, "game_max": high, "gp_min": gp_min, "gp_max": gp_max,
            "needs": [catalog[d["name"]]["name"] for d in data.get("depends", [])
                      if d.get("name") in catalog and not is_helper(d["name"], catalog, helpers)],
            "howto": howto_lines(ident, data.get("x_cwan_howto") or config.get("howto", {}).get(ident)),
            "network": data.get("x_cwan_network"),
            "keywords": keywords(ident, data.get("x_cwan_keywords") or config.get("keywords", {}).get(ident)),
            "toolkit": any(d.get("name") in TOOLKIT for d in data.get("depends", [])),
        }
        if ident.endswith(TWIN):
            mods[ident]["gamepass"] = True
    return mods


def latest(mods):
    """Last updated first; ties by id, A to Z. No date goes last."""
    return sorted(sorted(mods, key=lambda m: m["id"]), key=lambda m: m["date"], reverse=True)


# ------------------------------------------------------------------ output
class Site:
    def __init__(self, out):
        self.out = out
        self.written = {}

    def write(self, rel, data):
        path = os.path.join(self.out, rel)
        if isinstance(data, str):
            data = data.encode("utf-8")
        if self.written.get(rel) == data:
            return rel
        if os.path.lexists(path):
            sys.exit(f"error: {rel} is already in {self.out}: DocFX and the generator must not clash")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(data)
        self.written[rel] = data
        return rel

    last_full = ""  # the largest JPEG of the last picture(), for "open the full picture" links

    def picture(self, source, folder, sizes, alt, cls="", eager=False, high=None, rel="", only=None, image=None):
        """<picture> with WebP and JPEG at 480, 960 and the source width (up to 1280), never enlarged.
        image: the pixels already opened and made RGB, in place of the file."""
        from PIL import Image
        if image is None:
            with open(source, "rb") as f:
                digest = hashlib.sha256(f.read()).hexdigest()[:12]
            image = Image.open(source).convert("RGB")
        else:  # named after the pixels, so it can't clash with the same file used as a screenshot
            digest = hashlib.sha256(repr(image.size).encode() + image.tobytes()).hexdigest()[:12]
        top = min(image.width, 1280)
        widths = sorted({min(w, top) for w in (only or (480, 960, top))})
        sets = {"webp": [], "jpg": []}
        for width in widths:
            small = image if width == image.width else image.resize(
                (width, round(image.height * width / image.width)), Image.LANCZOS)
            for ext, options in (("webp", {"format": "WEBP", "quality": 80, "method": 6}),
                                 ("jpg", {"format": "JPEG", "quality": 82, "progressive": True, "optimize": True})):
                name = f"img/{folder}/{digest}-{width}.{ext}"
                buffer = io.BytesIO()
                small.save(buffer, **options)
                self.write(name, buffer.getvalue())
                sets[ext].append((rel + name, width, small.height))
        self.last_full = sets["jpg"][-1][0]
        src, width, height = [s for s in sets["jpg"] if s[1] <= 960][-1]
        srcset = {k: ", ".join(f"{p} {w}w" for p, w, _ in v) for k, v in sets.items()}
        load = (' fetchpriority="high"' if high is not False else "") if eager else ' loading="lazy"'
        klass = f' class="{cls}"' if cls else ""
        return (f'<picture><source type="image/webp" srcset="{srcset["webp"]}" sizes="{sizes}">'
                f'<img{klass} src="{src}" srcset="{srcset["jpg"]}" sizes="{sizes}" width="{width}" height="{height}" '
                f'alt="{e(alt)}"{load} decoding="async"></picture>')


# ------------------------------------------------------------------ pieces
def sky(colour):
    return (f'<rect width="640" height="360" fill="{colour}"/><g fill="#fff" opacity=".9">'
            '<ellipse cx="110" cy="80" rx="70" ry="26"/><ellipse cx="160" cy="62" rx="46" ry="26"/>'
            '<ellipse cx="530" cy="110" rx="80" ry="28"/><ellipse cx="480" cy="90" rx="50" ry="28"/></g>')


STEP1_SVG = ('<svg class="pic" viewBox="0 0 640 360" role="img" aria-label="Downloading CWAN">' + sky("#4db8ff") +
             '<rect x="170" y="70" width="300" height="220" rx="26" fill="#fff" stroke="#14213d" stroke-width="10"/>'
             '<rect x="170" y="70" width="300" height="54" rx="26" fill="#ffc83d" stroke="#14213d" stroke-width="10"/>'
             '<circle cx="206" cy="97" r="8" fill="#14213d"/><circle cx="232" cy="97" r="8" fill="#14213d"/>'
             '<path d="M320 150v78M284 196l36 36l36-36" fill="none" stroke="#1f5fbf" stroke-width="22" '
             'stroke-linecap="round" stroke-linejoin="round"/>'
             '<path d="M262 262h116" stroke="#14213d" stroke-width="14" stroke-linecap="round"/></svg>')

TOOLS_SVG = ('<svg class="pic" viewBox="0 0 640 360" role="img" aria-label="A code window and a wrench">' + sky("#5ad08a") +
             '<rect x="110" y="62" width="330" height="236" rx="24" fill="#14213d" stroke="#14213d" stroke-width="10"/>'
             '<rect x="110" y="62" width="330" height="50" rx="24" fill="#ffc83d" stroke="#14213d" stroke-width="10"/>'
             '<g stroke-linecap="round" stroke-width="14" fill="none"><path d="M150 150h70" stroke="#ff8f8f"/>'
             '<path d="M240 150h120" stroke="#9bdcff"/><path d="M180 186h150" stroke="#fff"/>'
             '<path d="M180 222h60" stroke="#ffc83d"/><path d="M260 222h110" stroke="#8ff0b4"/>'
             '<path d="M150 258h90" stroke="#9bdcff"/></g><g transform="translate(470 210) rotate(38)">'
             '<path d="M-17 -40v150a17 17 0 0 0 34 0v-150" fill="#e9eef8" stroke="#14213d" stroke-width="10" '
             'stroke-linejoin="round"/><path d="M-46 -78a48 48 0 1 0 92 0l-22 0v34h-48v-34z" fill="#e9eef8" '
             'stroke="#14213d" stroke-width="10" stroke-linejoin="round"/></g></svg>')


# pages: {path in the site: html}; words: what the Mods page's search finds it by
Manual = collections.namedtuple("Manual", "pages words")


def cut(text, length):
    """At most that many characters, ending on a word."""
    return text if len(text) <= length else text[:length + 1].rsplit(" ", 1)[0][:length]


class Pages:
    def __init__(self, site, everything, config, media, index, client_version, games=(), manuals=None):
        self.site, self.config, self.all = site, config, everything
        self.games = list(games)
        for mod in everything.values():
            mod["games"] = games_for(mod, self.games)
        self.mods = {i: m for i, m in everything.items() if not m["library"]}
        self.media, self.index, self.client_version = media, index, client_version
        self.commands = load_commands()
        self.standins = set(config.get("standins", []))
        self.manuals = {}
        for mod in everything.values():
            found = manuals and self.load_manual(mod, manuals)
            if found:
                self.manuals[mod["id"]] = found

    def load_manual(self, mod, folder):
        """The mod's pages from the fetched folder, or None. Nothing in it may stop the build."""
        source = manual.source_of(mod, self.config)
        if not isinstance(source, manual.Repo):
            return None
        ident = mod["id"]
        try:
            home = os.path.join(folder, ident)
            if not os.path.isfile(os.path.join(home, "manual.json")):
                return None
            info = read_json(os.path.join(home, "manual.json"))
            # an older tag is the last good copy; another repo or folder is not this manual
            if [str(info[k]).lower() for k in ("owner", "repo")] != [source.owner.lower(), source.repo.lower()] \
                    or info["folder"] != source.folder:
                return None
            return self.manual_pages(mod, source._replace(tag=str(info["tag"])), source.tag, home, info)
        except Exception as error:
            print(f"warning: {ident}: manual left out: {type(error).__name__}: {error}")
            return None

    def manual_pages(self, mod, source, catalog_tag, home, info):
        ident, name = mod["id"], mod["name"]
        files = {f["path"] for f in info["files"]}
        if any(p.startswith("/") or ".." in p.split("/") or "\\" in p for p in files):
            raise ValueError("a file path that leaves its folder")

        def read(path):
            with open(os.path.join(home, "files", path), "rb") as f:
                return f.read()

        start, addresses, warnings = manual.page_names(files)
        for warning in warnings:
            print(f"warning: {ident}: manual: {warning}")
        if not start:
            raise ValueError("no start page")
        images, done, shown = {}, {}, {}

        def render(current):
            rel = "../../../../" if addresses[current] else "../../../"

            def show(path, alt):
                key = (path, alt, rel)
                if key not in shown:
                    shown[key] = make(path, alt) if len(shown) < manual.MAX_PICTURE_USES else None
                return shown[key]

            def make(path, alt):
                if path not in files:
                    return None
                if path not in images:
                    try:
                        images[path] = manual.open_picture(read(path))
                    except OSError:
                        images[path] = None
                if images[path] is None:
                    return None
                return self.site.picture(None, ident, "(max-width:860px) 100vw, 760px", alt, cls="mpic",
                                         rel=rel, image=images[path])

            reference = (self.config.get("script_reference") or {}).get(ident)
            context = manual.Context(source, addresses, current, show, rel + reference if reference else None)
            done[current] = (rel, context, manual.render(read(current), context))

        render(start)
        order = list(dict.fromkeys([start, *done[start][2].linked_pages, *addresses]))
        for page in order[1:]:
            render(page)
        titles = {p: done[p][2].title or (f"{name} manual" if p == start else manual.title_from_name(p)) for p in order}
        version = mod["version"] if source.tag == catalog_tag else re.sub(r"^v", "", source.tag)
        out, words = {}, []
        for number, page in enumerate(order):
            rel, context, rendered = done[page]
            mod_href = "../../" if addresses[page] else "../"
            address = "/".join([source.folder, page])
            main = manual.page_main(
                name, rel + "mods/", mod_href, [(titles[p], context.address(p)) for p in order], number, titles[page],
                mod["author"], version,
                f"https://github.com/{source.owner}/{source.repo}/blob/{quote(source.tag)}/{quote(address)}",
                rendered.html)
            description = cut(rendered.first_paragraph, 150) or f"The manual for {name}."
            text = self.document(rel, "mods", f"{titles[page]}: {name} manual", description, main)
            problems = manual.audit(text)
            if problems:
                raise ValueError(f"{page}: {'; '.join(problems[:3])}")
            slug = addresses[page] + "/" if addresses[page] else ""
            out[f"mods/{ident.lower()}/manual/{slug}index.html"] = text
            words += [titles[page], *(t for level, t, _ in rendered.headings if level == 2)]
        # only letters and digits matter to a search, and author text on the Mods page must not trip its checks
        words = " ".join(re.sub(r"[^\w\s'-]+", " ", " ".join(words).lower()).split())
        return Manual(out, words[:300])

    def icon(self, ident):
        rel = self.index.get(ident, {}).get("icon")
        if not rel:
            return None
        with open(os.path.join(self.media, rel), "rb") as f:
            return self.site.write(f"img/{ident}/{os.path.basename(rel)}", f.read())

    def shot(self, ident):
        shots = self.index.get(ident, {}).get("screenshots")
        return os.path.join(self.media, shots[0]) if shots else None

    def site_picture(self, source, sizes, alt, rel=""):
        markup = self.site.picture(os.path.join(ROOT, source), "site", sizes, alt, cls="pic", rel=rel)
        return markup.replace("<img ", "<img data-standin ", 1) if source in self.standins else markup

    def tile(self, ident, hue, icon, cls=""):
        """What stands in for a missing picture: the icon, or the first letter, on a coloured tile."""
        inner = (f'<img src="{icon}" alt="" width="128" height="128">' if icon
                 else f'<span class="initial">{e(self.all[ident]["name"][0])}</span>')
        return f'<span class="nopic{cls}" style="--h:{hue}">{inner}</span>'

    def download_button(self, rel):
        button = (f'<a class="btn big primary" href="{chrome.WINDOWS_FILE}" data-after="{rel}install/#downloaded">'
                  'Download CWAN for Windows</a>')
        if rel:
            return button
        # Home only: site.js shows this line on a click, and the page stays where it is
        return (button + '\n<p class="dlnote" role="status" hidden>Your download is starting. '
                '<a href="install/#downloaded">What to do next</a></p>')

    def hero_cards(self):
        """The mockup's three tilted picture cards, each a link to its mod's page."""
        out = []
        for i, item in enumerate(self.config["hero"]):
            if item["id"] not in self.mods:
                sys.exit(f"error: hero mod {item['id']} is not listed")
            picture = self.site.picture(os.path.join(ROOT, item["image"]), "hero", "(max-width:860px) 232px, 340px",
                                        self.mods[item["id"]]["name"], eager=True, high=i == 0)
            out.append(f'<a class="s{i + 1}" href="mods/{item["id"].lower()}/">{picture}</a>')
        return "\n".join(out)

    def hue(self, ident):
        return PLACEHOLDER_HUE.get(ident, int(hashlib.sha256(ident.encode()).hexdigest()[:4], 16) % 360)

    def chips(self, mod):
        chips = '<span class="chip steam">Steam</span>' if mod["steam"] else ""
        if mod["gamepass"]:
            chips += '<span class="chip gp">PC Game Pass</span>'
        if mod["experimental"]:
            chips += '<span class="chip exp">Experimental</span>'
        if mod["library"]:
            label = "Developer tool" if mod["devtool"] else "Helper library"
            chips += f'<span class="chip steam">{label}</span>'
        return chips

    def visual(self, mod, icon, rel, sizes):
        source = self.shot(mod["id"])
        if source:
            return self.site.picture(source, mod["id"], sizes, f'{mod["name"]}: screenshot 1', cls="pic", rel=rel)
        return self.tile(mod["id"], self.hue(mod["id"]), icon, " pic")

    def icons(self, mod, rel):
        icon = self.icon(mod["id"])
        icon = rel + icon if icon else None
        small = f'<img class="ico" src="{icon}" alt="" width="36" height="36" loading="lazy">' if icon else ""
        return icon, small

    def mod_card(self, mod, rel, level):
        """Home's and the browser's card. data-* is what mods.js filters on."""
        ident, name = mod["id"], mod["name"]
        icon, head_icon = self.icons(mod, rel)
        visual = self.visual(mod, icon, rel, "(max-width:520px) 100vw, (max-width:860px) 50vw, 290px")
        words = " ".join((name, mod["tagline"], mod["abstract"], mod["author"], ident)).lower()
        if rel:  # the Mods page only: Home has a size budget
            words += " " + " ".join(mod["keywords"])
            if ident in self.manuals:
                words += " " + self.manuals[ident].words
        flags = [k for k in ("steam", "gamepass", "library", "experimental") if mod[k]]
        data = (f'data-words="{e(words)}" data-name="{e(name.lower())}" data-date="{e(mod["date"])}" '
                f'data-game="{" ".join(sorted(mod["games"], key=two_parts))}" '
                + " ".join(f"data-{k}" for k in flags))
        updated = ""
        if mod["date"]:
            day = datetime.datetime.fromisoformat(mod["date"]).astimezone(datetime.timezone.utc)
            shown = f"{day.day} {MONTHS[day.month - 1]} {day.year}"
            updated = f'<p class="upd">Last updated: <time datetime="{e(mod["date"])}" title="{shown}">{shown}</time></p>'
        # from Home the mod pages are under mods/; the button's ::after covers the card, so the whole card is one link
        link = f"{ident.lower()}/" if rel else f"mods/{ident.lower()}/"
        by = by_line(mod["authors"])
        by = f'<p class="by">{e(by)}</p>' if by else ""
        return (f'<article class="card tile" {data}>{visual}<div class="body">'
                f'<div class="thead">{head_icon}<div class="tname"><{level}><span class="name">{e(name)}</span> '
                f'<span class="ver">{e(mod["version"])}</span></{level}>{by}</div></div>'
                f'<p>{e(mod["tagline"])}</p>{updated}'
                f'<div class="foot"><span class="chips">{self.chips(mod)}</span>'
                f'<a class="btn" href="{link}" aria-label="Details: {e(name)}">Details</a></div></div></article>')

    def document(self, rel, section, title, description, main):
        return f"""<!doctype html>
<html lang="en">
{chrome.head(rel, title, description)}
<body class="cwan">
<header>{chrome.bar(rel, section)}</header>
<main id="main">
{main}
</main>
<footer>{chrome.footer(rel)}</footer>
</body>
</html>
"""

    def mods_index(self):
        # the page's default order, so it is right with scripts off; helpers are hidden until asked for
        order = latest(self.mods.values()) + latest(m for m in self.all.values() if m["library"])
        cards = "\n".join(self.mod_card(m, "../", "h2") for m in order)
        pills = "".join(f'<button type="button" class="pill" data-edition="{k}" aria-pressed="{str(not k).lower()}">{v}</button>'
                        for k, v in (("", "All"), ("steam", "Steam"), ("gamepass", "PC Game Pass")))
        newest = self.games[0] if self.games else ""
        games = "".join(f'<option value="{g}">{g}{" (newest)" if not n else ""}</option>' for n, g in enumerate(self.games))
        main = f"""<section class="modlist"><div class="wrap">
<h1>Mods</h1>
<p class="intro">Every mod in the CWAN catalog. Browse here, then <a href="../install/">get CWAN</a> to install them.</p>
<div class="filters" role="search" hidden>
<div class="searchrow">
<div class="searchbox"><input type="search" id="q" placeholder="Search mods" aria-label="Search mods" aria-keyshortcuts="/" autocomplete="off">
<button type="button" id="q-clear" aria-label="Clear search" hidden>&#215;</button></div>
<p id="count" role="status" aria-live="polite"></p>
</div>
<div class="pillrow">
<div class="pills" role="group" aria-label="Game edition">{pills}</div>
<label class="gamepick">Game version <select id="f-game"><option value="">Any</option>{games}</select></label>
<details class="morefilters"><summary class="pill">More filters</summary><div class="morepanel">
<label><input type="checkbox" id="f-lib"> Show helper libraries and tools</label>
<label><input type="checkbox" id="f-exp" checked> Show experimental mods</label>
<label>Sort by <select id="f-sort"><option value="">Last updated</option><option value="name">Name</option></select></label>
</div></details>
</div>
<p id="gp-note" class="sub" hidden>On PC Game Pass the game is always the newest version ({newest}).</p>
</div>
<p id="help-console" hidden>For commands, see <a href="../console/">Console and commands</a>.</p>
<p id="help-friends" hidden>To play online with others, see <a href="../friends/">Play with friends</a>.</p>
<div id="empty" hidden><p id="empty-text">No mods match</p><p>For commands, see <a href="../console/">Console and commands</a>. To play online with others, see <a href="../friends/">Play with friends</a>.</p><button type="button" class="btn" id="reset">Clear filters</button></div>
<div class="grid tiles">
{cards}
<a class="card yours" href="../mod-development/#get-listed"><span class="plus" aria-hidden="true">+</span><h2>Yours?</h2><p>Made a mod? Get it listed here.</p></a>
</div>
</div></section>
<script defer src="../assets/mods.js"></script>"""
        return self.document("../", "mods", "Mods: CWAN for Wobbly Life",
                             "Every Wobbly Life mod in the CWAN catalog, with search and filters.", main)

    def gallery(self, mod, icon, rel):
        ident, name = mod["id"], mod["name"]
        shots = self.index.get(ident, {}).get("screenshots") or []
        if not shots:
            return self.tile(ident, self.hue(ident), icon, " notile")
        out, thumbs = [], []
        for n, shot in enumerate(shots, 1):
            sizes = "(max-width:860px) 100vw, 700px" if n == 1 else "(max-width:520px) 50vw, 170px"
            markup = self.site.picture(os.path.join(self.media, shot), ident, sizes, f"{name}: screenshot {n}",
                                       cls="mainshot" if n == 1 else "", eager=n == 1, rel=rel)
            if n == 1:
                out.append(markup)
            else:
                thumbs.append(f'<a href="{self.site.last_full}">{markup}</a>')
        if thumbs:
            out.append(f'<div class="thumbs">{"".join(thumbs)}</div>')
        return "\n".join(out)

    def whats_new(self, ident):
        changes = self.index.get(ident, {}).get("changes")
        if not changes:
            return ""
        lines = [line.lstrip(" \u2022") for line in changes[0]["text"].split("\n")]
        items = "".join(f"<li>{e(line)}</li>" for line in [x for x in lines if x and x != "\u2026"][:6])
        return f'<h2>What\'s new in {e(changes[0]["version"])}</h2>\n<ul class="plain">{items}</ul>'

    def game_line(self, mod):
        first = range_words(mod["game_min"], mod["game_max"])
        if mod["steam"] and mod["gamepass"]:
            second = range_words(mod["gp_min"], mod["gp_max"])
            if first and second:
                return f"{first[0]} {first[1]} on Steam; {second[1]} on PC Game Pass"
            if first or second:
                steam = " ".join(first) if first else "Any game version"
                gp = (second[1] if first else " ".join(second)) if second else "any"
                return f"{steam} on Steam; {gp} on PC Game Pass"
        return " ".join(first) if first else "Works with any game version"

    def good_to_know(self, mod):
        editions = [name for name, on in (("Steam", mod["steam"]), ("PC Game Pass", mod["gamepass"])) if on]
        lines = [f'Works with the PC game from: {" and ".join(editions)}']
        lines.append(self.game_line(mod))
        if mod["network"] in ONLINE and mod["id"] not in self.config.get("no_online_line", []):
            lines.append(ONLINE[mod["network"]])
        if mod["needs"]:
            lines.append(f'Needs: {", ".join(mod["needs"])}. CWAN adds them by itself.')
        if mod["experimental"]:
            lines.append("Experimental: parts of it are unfinished and can look wrong.")
        if mod["license"]:
            licence = mod["license"]
            lines.append(f'License: {licence if isinstance(licence, str) else ", ".join(licence)}')
        return "".join(f"<li>{e(line)}</li>" for line in lines)

    def mod_page(self, mod):
        rel, name = "../../", mod["name"]
        icon = self.icon(mod["id"])
        icon = rel + icon if icon else None
        head_icon = f'<img src="{icon}" alt="" width="72" height="72">' if icon else ""
        how = (f"A tool for mod developers. To install it, open CWAN, find {e(name)}, press Install, then Apply changes."
               if mod["devtool"] else
               "CWAN adds this by itself when a mod needs it." if mod["library"] else
               f"Have CWAN already? Open it, find {e(name)}, press Install, then Apply changes. "
               f'New to CWAN? <a href="{rel}install/">Follow the guide</a>.')
        resources = mod["resources"]
        repo = resources.get("repository", "").rstrip("/")
        # only a GitHub repository has the changelog at this address
        changelog = repo + "/blob/HEAD/CHANGELOG.md" if repo.startswith(chrome.ORG + "/") else None
        bugs = resources.get("bugtracker")
        # our players' install problems are not an outside project's
        if mod["library"] and bugs and not bugs.startswith(chrome.ORG + "/"):
            bugs = chrome.ORG + "/CWAN-NetKAN/issues"
        source = manual.source_of(mod, self.config)
        guide_url = "manual/" if mod["id"] in self.manuals else source.url if source else None
        links = [("Manual", guide_url), ("Report a problem", bugs), ("Source code", repo), ("All changes", changelog)]
        if any(g["id"] == mod["id"] for g in self.commands):
            links.append(("Commands", f"{rel}console/#{mod['id']}"))
        buttons = "".join(f'<a class="btn" href="{e(url)}">{label}</a>' for label, url in links if url)
        kind = ("a developer tool in the CWAN catalog" if mod["devtool"] else
                "a helper library in the CWAN catalog" if mod["library"] else "a CWAN mod for Wobbly Life")
        title = f"{name}: {kind}"
        what = ("" if mod["library"] and mod["abstract"] == mod["tagline"]
                else f'<h2>What it does</h2>\n<p>{e(mod["abstract"])}</p>')
        use = ""
        if mod["howto"]:
            steps = "".join(f"<li>{typed(line)}</li>" for line in mod["howto"])
            use = f'<h2 id="how-to-use">How to use it</h2>\n<ol>{steps}</ol>'
            if mod["toolkit"]:
                use += (f'\n<p>F2 opens the mods menu. F6 opens the <a href="{rel}console/">console</a>, '
                        'where you type commands.</p>')
        # Longer texts of our own, below the pictures. One with the id how-to-use stands in for the list above.
        sections = self.config.get("mod_sections", {}).get(mod["id"], [])
        if sections:
            if any(s["id"] == "how-to-use" for s in sections):
                use = ""
            links = " · ".join(f'<a href="#{s["id"]}">{e(s["title"])}</a>' for s in sections)
            use += f'\n<p>Further down: {links}</p>'
        more = "".join(f'<h2 id="{s["id"]}">{e(s["title"])}</h2>\n' + "\n".join(map(section_part, s["parts"])) + "\n"
                       for s in sections)
        more = f'\n<div class="mbody dmore">\n{more}</div>' if more else ""
        if mod["id"] in PLAY_TOGETHER:
            use += f'\n<p>To play online with others, see <a href="{rel}friends/">Play with friends</a>.</p>'
        by = by_line(mod["authors"])
        by = f'<p class="by">{e(by)}</p>' if by else ""
        main = f"""<section class="detail"><div class="wrap">
<nav class="crumb" aria-label="Breadcrumb"><a href="../">Mods</a> / {e(name)}</nav>
<div class="dhead">{head_icon}<div><h1>{e(name)}</h1>{by}<p class="intro">{e(mod["tagline"])}</p>
<div class="chips">{self.chips(mod)}<span class="ver">version {e(mod["version"])}</span></div></div></div>
<div class="dgrid">
<div class="gallery">
{self.gallery(mod, icon, rel)}
</div>
<div class="dside">
<a class="btn big primary" href="{rel}install/">Get CWAN</a>
<p class="sub">{how}</p>
{use}
{what}
{self.whats_new(mod["id"])}
<h2>Good to know</h2>
<ul class="plain">{self.good_to_know(mod)}</ul>
<div class="btns">{buttons}</div>
</div>
</div>{more}
</div></section>"""
        return self.document(rel, "mods", title, mod["tagline"], main)

    def guide_picture(self, slot):
        """The slot's picture, or nothing while there is none."""
        name = (self.config.get("guide_pictures") or {}).get(slot)
        source = f"media/guide/{name}"
        if not name or not os.path.isfile(os.path.join(ROOT, source)):
            print(f"note: guide picture {slot} missing")
            return ""
        picture = self.site_picture(source, "(max-width:760px) 100vw, 720px", guide.PICTURES[slot], rel="../")
        return f'<figure class="gpic">{picture}</figure>'

    def guide_script(self):
        with open(os.path.join(HERE, "guide.js"), encoding="utf-8") as f:
            return "<script>\n" + f.read() + "</script>"

    def guide_cards(self, layout):
        """The folding cards of a guide.py layout."""
        unsigned = bool(self.config.get("unsigned"))
        download = self.download_button("../")
        sections = {anchor: (only_unsigned, body) for anchor, only_unsigned, body in guide.SECTIONS}

        def text(anchor):
            """The section's html with its tokens filled in, or None when it doesn't apply."""
            only_unsigned, body = sections[anchor]
            if only_unsigned and not unsigned:
                return None
            body = (body.replace("{next}", "").replace("{download}", download).replace("{release}", chrome.RELEASE)
                    .replace("{windows_file}", chrome.WINDOWS_FILE).replace("{linux_file}", chrome.LINUX_FILE)
                    .replace("{blocked}", guide.BLOCKED if unsigned else ""))
            body = re.sub(r"\{draw:([\w-]+)\}", lambda m: guide.drawing(m.group(1)), body)
            return re.sub(r"\{pic:([\w-]+)\}", lambda m: self.guide_picture(m.group(1)), body)

        def part(kind, *args):
            if kind == "note":
                return guide.NOTE
            if kind == "done":
                return guide.DONE
            if kind == "next":
                target, words = args
                return f'<p class="gnextrow"><a class="btn primary gnext" href="#{target}">{e(words)}</a></p>'
            if kind == "tabs":
                group, label, panels = args
                inner = "\n".join(
                    f'<div class="gpanel" id="{anchor}" data-tab="{e(tab)}"><h3 class="ptitle">{e(title)}</h3>\n'
                    f'{walk(parts)}\n</div>' for anchor, tab, title, parts in panels)
                return f'<div class="gtabs" data-group="{group}" data-label="{e(label)}">\n{inner}\n</div>'
            anchor = args[0]
            body = text(anchor)
            if body is None:
                return ""
            if kind == "body":
                return body
            title = e(args[1])
            if kind == "box":
                return f'<div class="gbox" id="{anchor}"><h4>{title}</h4>\n{body}\n</div>'
            return (f'<details class="gmore" id="{anchor}" open><summary><h4>{title}</h4></summary>'
                    f'<div class="gbody">\n{body}\n</div></details>')

        def walk(parts):
            return "\n".join(filter(None, (part(*p) for p in parts)))

        def card(kind, anchor, number, title, parts):
            if kind == "head":
                return f'<h2 id="{anchor}">{e(title)}</h2>'
            if kind == "moved":
                there = f"../help/#{anchor}"
                return (f'<div class="gmoved" id="{anchor}" data-moved="{there}"><h3>{e(title)}</h3>\n'
                        f'<p>This part is on the Help page now: <a href="{there}">{e(title)}</a>.</p></div>')
            if kind == "step":
                head = (f'<span class="gnum" aria-hidden="true">{number}</span><h2><span class="glabel">Step {number}'
                        f'<span class="vh">: </span></span>{e(title)}</h2>')
                css = "num"
            else:
                head, css = f"<h3>{e(title)}</h3>", "later"
            return (f'<details class="gstep {css}" id="{anchor}" open>\n<summary>{head}</summary>\n'
                    f'<div class="gbody">\n{walk(parts)}\n</div>\n</details>')

        return "\n".join(card(*c) for c in layout)

    def guide_body(self, folder, title, intro, layout):
        body = f"""<h1>{title}</h1>
{intro}
<p class="gtools"><button type="button" class="btn" id="gall" hidden>Open all</button></p>
<div class="gacc">
{self.guide_cards(layout)}
</div>
{self.guide_script()}"""
        contents = [(anchor, e(name)) for kind, anchor, _, name, _ in layout if kind in ("step", "later")]
        return guides.frame(folder, body, "guide", contents)

    def install_page(self):
        main = self.guide_body("install", guide.TITLE, guide.INTRO, guide.LAYOUT)
        return self.document("../", "guides", "How to install CWAN: CWAN for Wobbly Life",
                             "Step by step: get CWAN on Windows or Linux and add your first mods to Wobbly Life.", main)

    def help_page(self):
        main = self.guide_body("help", guide.HELP_TITLE, guide.HELP_INTRO, guide.HELP_LAYOUT)
        return self.document("../", "guides", "Help: CWAN for Wobbly Life",
                             "What to do when mods or CWAN go wrong, how to send a log, and how to update or remove mods.",
                             main)

    def parents_page(self):
        warning = """
<div id="windows-warning"><h2>The Windows warning</h2>
<p>CWAN isn't signed yet, so Windows shows a blue warning the first time you start it. The <a href="../install/#windows-warning">step by step guide</a> shows what it looks like and what to press.</p>
</div>""" if self.config.get("unsigned") else ""
        body = f"""<h1>For parents</h1>
<div class="facts">
<div id="what-it-changes"><h2>What it changes</h2>
<p><b>Steam:</b> CWAN makes a copy of Wobbly Life and puts the mods in the copy. The game Steam installed stays as it was. The copy starts with a copy of your saved worlds, and after that the two are kept apart.</p>
<p><b>PC Game Pass</b> (on a Windows PC): this game can't be copied, so CWAN adds the mods to the installed game itself, for everyone who plays it on that computer. The modded game's worlds are kept apart from your normal ones. With mods on, you start with an empty list of worlds.</p>
</div>
<div id="removing"><h2>How to remove it</h2>
<p>To remove one mod, press Remove on it in CWAN, then Apply changes.</p>
<p><b>Everything, on Steam:</b> in CWAN, press "Manage instances...", right-click the modded instance and choose "Open folder". Close CWAN and delete that folder, the "Wobbly Life (modded)" shortcut if there is one, and the CWAN file you downloaded. Worlds made in the instance are saved somewhere else, so they stay on the PC.</p>
<p><b>Everything, on PC Game Pass:</b> in CWAN, choose File, then "Remove all mods". Your normal worlds come back, and the worlds made with mods are kept. Then delete the CWAN file.</p>
<p>The <a href="../help/#remove-everything">Help page</a> has the same steps with pictures.</p>
</div>
<div id="the-code"><h2>Where the code is</h2>
<p>All of it is public at <a href="{chrome.ORG}">github.com/Wobbly-CWAN</a>. Free, no ads, no account, nothing to buy.</p>
</div>{warning}
</div>
<h2>Who makes it</h2>
<p>CWAN and these mods are made by fans. They are not made or supported by RubberBandGames, the makers of Wobbly Life.</p>
<h2>Talk to us</h2>
<p>A question, or something wrong? <a href="../contact/">Go to Contact</a>.</p>"""
        main = guides.frame("parents", body, "gparents")
        return self.document("../", "guides", "For parents: CWAN for Wobbly Life",
                             "What CWAN changes on your computer, how to remove it, and where its code is.", main)

    def contact_page(self):
        pending = set(self.config.get("pending", []))
        dropped = set(self.config.get("dropped", []))
        address = self.config["contact_address"]
        cwan, website = chrome.ORG + "/CWAN/issues", chrome.ORG + "/wobbly-cwan.github.io/issues"
        toolkit = chrome.ORG + "/ModdingToolkit/issues"
        shown = e(address).replace("@", "@<wbr>")  # a mail address may break there, not mid-word
        mail = f'<a href="mailto:{e(address)}">{shown}</a>'
        soon = '<p><em class="soon">not live yet</em></p>'

        def way_out(url, label):
            return f'<p class="gnextrow"><a class="btn primary" href="{e(url)}">{label}</a></p>'

        broken = f"""<p>Where to report it depends on what broke.</p>
<ul>
<li><b>A mod</b> does something odd, or the game stopped working after you added it: open <a href="../mods/">the mod's page</a> and press "Report a problem". That button goes to the right place for that mod.</li>
<li><b>CWAN, the app</b>, won't start, can't find the game, or an install fails: look at <a href="../help/#help">Something went wrong</a> on the Help page first. Still broken? Tell us in <a href="{cwan}">CWAN's issues on GitHub</a>.</li>
<li><b>This website</b> has a dead link, a wrong word or a page that looks broken: tell us in <a href="{website}">the website's issues on GitHub</a>.</li>
</ul>
<p>Say what you did, what you expected and what happened. Add where your game is from (Steam or PC Game Pass), Windows or Linux, and the mod's name and version. A screenshot helps.</p>
<p>If the problem is in the game, add the two logs too, <code>LogOutput.log</code> and <code>Player.log</code>. Copy them before you start the game again. <a href="../help/#send-a-log">Send us a log</a> on the Help page says where they are. They can contain your Windows name and players' names, so look through them before you post them.</p>
<p>Not sure which of the three it is? Use CWAN's issues.</p>"""

        ideas = """<p>Tell us what you'd like to see in the game. Post it in the Mod ideas part of our Discussions on GitHub, and say what the mod would do and what would make it fun.</p>
<p>Have a look at the ideas already there first. If yours is among them, add to that one. The people who make mods read them, but nobody can promise that an idea gets built.</p>
"""
        ideas += soon if "ideas" in pending else way_out(DISCUSSIONS + "/categories/ideas", "Mod ideas on GitHub")

        stuck = f"""<p>Ask the community, the people who make mods. Post in our Discussions on GitHub and say what you're trying to make, what you tried and what happened. Paste the error or the log lines if you have them.</p>
<p>Questions and chat about making mods go there too. Found a bug in the Modding Toolkit itself? That one goes in <a href="{toolkit}">the toolkit's issues</a>.</p>
{way_out(DISCUSSIONS, "Discussions on GitHub")}"""

        listed = f"""<p>Your mod is ready and you want players to find it in CWAN and on this site? Listing it takes one small text file in our catalog, sent as a pull request. Your repo, license and downloads stay yours.</p>
<p>The Mod Development pages say what we ask and take you through it.</p>
{way_out("../mod-development/#get-listed", "How to get listed")}"""

        help_out = f"""<p>The roadmap says what's being built and where help is wanted. Some of it needs no code: try a mod and tell us what broke, or take pictures for a mod that has none.</p>
<p>Planning something big? Post in <a href="{DISCUSSIONS}">Discussions</a> before you start, so you don't build something that's already half done.</p>
{way_out("../mod-development/roadmap.html", "Read the roadmap")}"""

        private = f"""<p>A security problem in CWAN or in a mod, a worry about how someone behaves in our Discussions, or anything else you'd rather not say in public: please don't post it on GitHub. Write to {shown if "private" in pending else mail}.</p>
<p>Say what happened and where. CWAN is a hobby project, so we can't say how fast we answer.</p>"""
        if "private" in pending:
            private += "\n" + soon

        parents = "<p>The For parents page says what CWAN changes on your computer, how to remove it, and where its code is.</p>\n"
        if "private" not in pending | dropped:
            parents += f"<p>Is something not answered there? Write to {mail}.</p>\n"
        parents += way_out("../parents/", "For parents")

        rows = []
        # id, settings key, heading, body
        for ident, key, title, body in (
                ("broken", None, "Something's broken", broken),
                ("mod-idea", "ideas", "I have an idea for a mod", ideas),
                ("stuck", None, "I'm making a mod and I'm stuck", stuck),
                ("get-listed", None, "I want my mod listed", listed),
                ("help-out", None, "I want to help", help_out),
                ("private", "private", "Something private or a safety concern", private),
                ("parents", None, "I'm a parent", parents)):
            if key in dropped:
                continue
            css = "gstep pending" if key in pending else "gstep"
            rows.append(f'<details class="{css}" id="{ident}" open>\n<summary><h2>{title}</h2></summary>\n'
                        f'<div class="gbody">\n{body}\n</div>\n</details>')
        main = f"""<section class="contact"><div class="wrap">
<h1>Contact</h1>
<p class="intro">Pick what fits. Each one tells you where to go and what to say.</p>
<p>For commands, see <a href="../console/">Console and commands</a>.</p>
<p>If something went wrong, the <a href="../help/#help">Help page</a> may have the answer.</p>
<p class="gtools"><button type="button" class="btn" id="gall" hidden>Open all</button></p>
<div class="gacc" data-start="closed">
{chr(10).join(rows)}
</div>
{self.guide_script()}
<p>Writing on GitHub needs a free account, and GitHub asks you to be 13 or older.</p>
</div></section>"""
        return self.document("../", "contact", "Contact: CWAN for Wobbly Life",
                             "Where to report a problem with CWAN or a mod, and how to reach us.", main)

    def command_table(self, heads, rows):
        head = "".join(f"<th>{h}</th>" for h in heads)
        body = "".join("<tr>" + "".join(f"<td>{typed(c)}</td>" for c in row) + "</tr>\n" for row in rows)
        return f'<div class="mtable"><table>\n<tr>{head}</tr>\n{body}</table></div>'

    def console_page(self):
        examples = self.command_table(("Command", "What it does", "You need"), (
            ("`tsunami city`", "Starts a big wave", "Disasters"),
            ("`tornado super`", "Starts a giant tornado", "Disasters"),
            ("`money +500`", "Gives you 500", "Cheats on"),
            ("`weather`", "Lists the names you can use for the weather", "Cheats Menu, cheats on")))
        tables = "\n".join(
            f'<h2 id="{e(g["id"])}">{e(g["title"])}</h2>\n' + self.command_table(
                ("Command", "What it does", "Needs cheats", "Who it affects"),
                [(r["type"], r["what"], r["cheats"], r["who"]) for r in g["rows"]]) for g in self.commands)
        body = f"""<h1>Console and commands</h1>
<p class="intro">The console is a window in the game where you type commands. It's made for PC, and has nothing to do with game consoles such as Xbox or PlayStation.</p>
<h2>Open it</h2>
<ol>
<li>Start the game with CWAN's Play button and load a world.</li>
<li>Press <b>F6</b>.</li>
<li>Type <code>help</code> and press Enter to list all commands.</li>
</ol>
<p><code>help weather</code> lists only the commands with "weather" in them.</p>
<h2>Examples</h2>
{examples}
<h2>Cheats</h2>
<p>Some commands only work with cheats on. Type <code>cheats on</code>. If the game asks, type <code>cheats confirm</code>. <code>cheats off</code> turns them off, and <code>cheats</code> shows whether they're on.</p>
<p><b>Before you turn them on:</b> a world where cheats were on never earns Steam achievements again, even after you turn them off. Use a new world for cheats. Your worlds in the normal Steam game aren't touched.</p>
<p>We're still checking some of these commands in the game.</p>
{tables}
<h2>Bind a command to a key</h2>
<p><code>bind ctrl+f5 money +100</code> runs <code>money +100</code> when you press Ctrl and F5. <code>bind ctrl+f5</code> shows what that key does, <code>unbind ctrl+f5</code> clears it, and <code>binds</code> lists all your keys.</p>
{console_picture()}
<h2>Good to know</h2>
<ul>
<li>Names with spaces go in quotes: <code>config "My Mod" Rules.Name "Big Bob"</code>.</li>
<li>In split screen, add <code>p2</code>, <code>p3</code> or <code>p4</code> at the end to run a command as that player.</li>
<li>Online, the host decides what's allowed. Friends without mods have no console.</li>
</ul>"""
        main = guides.frame("console", body, "guide mbody")
        return self.document("../", "guides", "Console and commands: CWAN for Wobbly Life",
                             "How to open the console in Wobbly Life with mods, and the commands you can type.", main)

    def steam_cloud_page(self):
        body = r"""<h1>Steam Cloud and your worlds</h1>
<p class="intro">Steam Cloud keeps a copy of your normal Wobbly Life worlds online, so you can play them on more than one computer. Sometimes it puts older worlds over newer ones. This page is about Wobbly Life from Steam. The Xbox app doesn't use Steam Cloud.</p>
<h2>Which worlds are affected</h2>
<p>Only your normal worlds, the ones you see when you start the game from Steam. Steam Cloud doesn't sync the worlds in your modded instance.</p>
<h2>Why it happens</h2>
<p>Steam compares the worlds on your computer with the ones online when you start or close the game, and sometimes when Steam itself opens. Closing a modded instance counts too. If the worlds online are older or belong to someone else, they can replace yours. This can happen when:</p>
<ul>
<li>several Windows accounts on one computer use the same Steam account. Each Windows account has its own worlds, but they share one place online. Opening Steam in another Windows account can be enough, even if nobody starts the game.</li>
<li>you play on more than one computer, and one of them put older worlds online.</li>
</ul>
<h2>What CWAN does</h2>
<p>When you press Play, CWAN backs up your normal worlds if they changed since the last backup. After the game closes, it checks them again. If any are older or missing, it shows you where the backup is. CWAN never changes your Steam settings or puts worlds back by itself.</p>
<h2>Get your worlds back</h2>
<ol>
<li>Close Wobbly Life.</li>
<li>In Steam, open your Library, right-click Wobbly Life and choose Properties. Under General, turn off Steam Cloud for this game. Then close Steam completely: choose Steam at the top left, then Exit.</li>
<li>In CWAN's message, press "Open the backup folder". Its name starts with "steam-worlds". Keep this window open.</li>
<li>With that window in front, press Ctrl+N to open a second one. In the new window, press Alt and the up arrow key three times, until you are in the folder called "Wobbly Life". It has a folder called "Save" in it. Those are your normal worlds.</li>
<li>Rename that "Save" folder to "Save-old". Don't delete it. If there is already a "Save-old", call it "Save-old-2". If Windows asks to merge the folders, choose No.</li>
<li>In the second window, press Ctrl+Shift+N, type Save and press Enter. In the first window, press Ctrl+A, then Ctrl+C. In the second window, open the new "Save" folder and press Ctrl+V.</li>
<li>Open Steam and start Wobbly Life from Steam. Check your worlds.</li>
</ol>
<p><b>Be careful in step 4:</b> on the way up you pass another "Save" folder. It holds the worlds of your modded instance. Leave it as it is.</p>
<p><b>Did you close the message?</b> On Windows, press the Windows key and R, paste this and press Enter:<br>
<code>%USERPROFILE%\AppData\LocalLow\RubberBandGames\Wobbly Life\CWAN</code><br>
Each folder in there belongs to one modded instance. The backups are inside. The first backup of each game version has no date in its name. Later ones have the date and time in UTC, which can differ from your clock by a few hours.</p>
<h2>Should you turn Steam Cloud on again?</h2>
<p><b>One computer and one Windows account:</b> you can turn it on again. If Steam asks which worlds to keep, choose the ones on this computer.</p>
<p><b>More than one computer:</b> first check that the computer you're on has the right worlds. When you turn Steam Cloud on, its worlds go online and can replace the ones on your other computers.</p>
<p><b>Several Windows accounts with the same Steam account:</b> leave it off for Wobbly Life, and check the setting in every Windows account. Everyone then keeps their own worlds, but they no longer travel to other computers.</p>
<p>To make your own copies of your modded worlds, or to move them to another computer, see <a href="../worlds/">Back up and move your worlds</a>.</p>
<p>Something else wrong? See the <a href="../help/">Help page</a>.</p>"""
        main = guides.frame("steam-cloud", body, "guide mbody")
        return self.document("../", "guides", "Steam Cloud and your worlds: CWAN for Wobbly Life",
                             "Why your normal worlds can change, where CWAN keeps backups, and how to get your worlds back.",
                             main)

    def worlds_page(self):
        main = guides.frame("worlds", worlds.BODY, "guide mbody")
        return self.document("../", "guides", f"{worlds.TITLE}: CWAN for Wobbly Life",
                             "Back up your modded Wobbly Life worlds, restore them, copy them and move them to another computer.",
                             main)

    def two_pcs_page(self):
        main = guides.frame("two-pcs", twopcs.BODY, "guide mbody")
        return self.document("../", "guides", f"{twopcs.TITLE}: CWAN for Wobbly Life",
                             "Play Football and Hide and seek in Wobbly Life on two PCs at home, with one Steam account.",
                             main)

    def friends_picture(self, slot, alt):
        """A picture slot of /friends/: the Custom Game window from the catalog, the others from data/site.yml. Empty
        slots show nothing."""
        if slot == "custom-game-window":
            shots = self.index.get("WobblyScript", {}).get("screenshots") or []
            source = os.path.join(self.media, shots[3]) if len(shots) > 3 else None  # the fourth one shows the window
        else:
            name = (self.config.get("friends_pictures") or {}).get(slot)
            source = os.path.join(ROOT, "media", "friends", name) if name else None
        if not source or not os.path.isfile(source):
            print(f"note: friends picture {slot} missing")
            return ""
        picture = self.site.picture(source, "friends", "(max-width:760px) 100vw, 720px", alt, cls="pic", rel="../")
        return f'<figure class="gpic">{picture}</figure>'

    def friends_page(self):
        custom_game = self.friends_picture("world-custom-game", "The World page with the Custom Game button")
        window = self.friends_picture("custom-game-window",
                                      "The Custom Multiplayer Game window, with the settings of the installed mods")
        code_host = self.friends_picture("invite-code-host", "The screen with the invite code")
        code_friend = self.friends_picture("invite-code-friend", "The screen where a friend types the invite code")
        body = f"""<h1>Play with friends</h1>
<p class="intro">You host the game on your PC and your friends join you. With most mods, only you need to install anything.</p>
<p>Two PCs in one home and one Steam account? See <a href="../two-pcs/">Play on two PCs at home</a>.</p>
<h2>Who can join?</h2>
<div class="mtable"><table>
<tr><th>Your friend plays on</th><th>Can they join your modded game?</th></tr>
<tr><td>PC, Steam</td><td>Yes, if you both <a href="#crossplay-or-steam-workshop">start the game the same way</a>. We tested this with two PCs connected directly. Steam invites and the list of games aren't tested yet.</td></tr>
<tr><td>PC Game Pass</td><td>Yes, with an invite code, if you host with Crossplay. Tested with two PCs in one home.</td></tr>
<tr><td>Xbox, PlayStation, Switch</td><td>We think they can join if you host with Crossplay, but we haven't been able to test it yet. Console players have joined a game hosted on PC Game Pass. If you try it, <a href="{DISCUSSIONS}">tell us how it went</a>.</td></tr>
</table></div>
<p>Everyone needs the same version of the game.</p>
<h2>What to install</h2>
<ul>
<li><b>You, the host:</b> <a href="../install/">CWAN</a> and the mods you want. <a href="../mods/hosttools/">Host Tools</a> adds games with up to 16 players (split-screen players count) and a Server window to kick and ban players.</li>
<li><b>Your friends:</b> nothing, for most mods. That includes Host Tools and the games below. A player with no mods at all is called a vanilla player.</li>
<li><b>Everyone:</b> <a href="../mods/helicopterdoors/">Helicopter Doors</a> and <a href="../mods/playableareaexpansion/">Playable Area Expansion</a>, if you use them. Consoles can't have mods, so leave these two out when a console friend joins.</li>
</ul>
<h2 id="crossplay-or-steam-workshop">Crossplay or Steam Workshop?</h2>
<p>On Steam, the game can start in two ways. Players who started it in different ways most likely can't join each other.</p>
<ul>
<li><b>Crossplay</b> has invite codes and lets in friends who aren't on Steam. Choose this one if you don't know what your friends play on.</li>
<li><b>Steam Workshop</b> is for Steam players only. It has no invite codes.</li>
</ul>
<p>You choose with the small arrow next to Play in CWAN. Your friends on Steam choose when Steam asks: "Play Crossplay" or "Play Steam Workshop". On PC Game Pass there's nothing to choose.</p>
<h2>Start a game</h2>
<p>With Host Tools:</p>
<ol>
<li>Start the game from CWAN.</li>
<li>In the main menu, choose <b>Play World</b>, then <b>Custom Game</b>.{custom_game}</li>
<li>Set <b>Max players</b>.</li>
<li>Tick <b>Friends only</b> to hide your game from the list of games. With Crossplay, anyone who has the invite code can still join, so give it only to people you know.</li>
<li>Press <b>Start</b>, then choose your world and your character.{window}</li>
<li>Invite your friends:
<ul>
<li><b>Crossplay:</b> once you're in your world, the game shows you an invite code.{code_host} Send it to your friends. They type it in on the screen where they join a game.{code_friend}</li>
<li><b>Steam Workshop:</b> invite them through Steam, as in the normal game.</li>
</ul></li>
</ol>
<p>Without Host Tools, use the game's own <b>Host</b> button, for up to 4 players. The Custom Game button only shows when you have a mod that uses it, such as Host Tools or WobblyScript.</p>
<p><b>On PC Game Pass,</b> CWAN has Host Tools too, from version 0.4.0 on. One thing hasn't been tried there yet: a script that kicks or bans a player on another PC.</p>
<h2>Play Tag</h2>
<p>If CWAN shows updates, press "Update all" and "Apply changes" first. Then install <a href="../mods/gamemode-tag/">GameMode-Tag</a> with CWAN. It brings WobblyScript along. CWAN also offers Map Overlay: leave it ticked, because Tag's maps need it. In the Custom Game window, tick Tag under "Script packs" and every box of Tag's that starts with "Allow", and choose Tag under <b>Starting game mode</b>. To stop it, press F6, type <code>mode none</code> and press Enter.</p>
<h2>Play Football or Hide and seek</h2>
<p>These games are mods in CWAN too, and with <a href="../mods/serverscript-gamemanager/">ServerScript-GameManager</a> you can vote on which one comes next. <a href="../two-pcs/">Play on two PCs at home</a> shows how to install and start them. So far we've only tried them with two PCs in one home, where the second one joined by the address of the first.</p>
<h2>Kick or ban a player</h2>
<p>With Host Tools, press <b>F8</b> to open the Server window.</p>
<ul>
<li><b>Kick</b> (under Players) removes a player from the game. They can come back.</li>
<li><b>Ban</b> (under Players) removes everyone on that PC and keeps that player's account out until you unban it.</li>
<li><b>Close joins</b> stops new players from joining. It switches off when your game ends, so turn it on again next time.</li>
</ul>
<p>Bans count in every world you host on this PC. A ban made with Crossplay doesn't count with Steam Workshop, and the other way round. Banning a console player should work the same, but it isn't tested yet.</p>
<h2>Is there a dedicated server?</h2>
<p>No, Wobbly Life doesn't have one. Your game is the server, so your PC has to stay on with the game open.</p>
<p>When you quit, the game ends for everyone, and another player can't take over. Your friends should go back to their main menu with their own progress saved. We haven't tested that part yet.</p>
<p>Host Tools keeps your settings and bans for next time.</p>
<p>Something not working? See the <a href="../help/">Help page</a>.</p>
<h2>What we've tested</h2>
<p>Kicking, banning and Tag are tested, with two PCs in one home.</p>
<p>When you host from Steam, these aren't tested yet: playing over the internet, Steam invites, more than one other PC, a full game of 16, and console players. We expect most of this to work, but try it with one friend first.</p>"""
        main = guides.frame("friends", body, "guide mbody")
        return self.document("../", "guides", "Play with friends: CWAN for Wobbly Life",
                             "How to host a modded Wobbly Life game, who can join, and what to install.", main)

    def guides_page(self):
        return self.document("../", "guides", f"{guides.TITLE}: CWAN for Wobbly Life", guides.INTRO, guides.start_page())

    def not_found_page(self, base):
        """GitHub serves this at any depth, so its links start at the site root."""
        main = f"""<section class="lost"><div class="wrap">
<h1>This page wobbled off.</h1>
<p>It may have moved. Try one of these:</p>
<div class="btns"><a class="btn big primary" href="{e(base)}">Home</a><a class="btn big" href="{e(base)}mods/">Mods</a><a class="btn big" href="{e(base)}install/">Install guide</a><a class="btn big" href="{e(base)}mod-development/">Mod Development</a></div>
</div></section>"""
        return self.document(e(base), "", "Page not found: CWAN for Wobbly Life", "This page wobbled off.", main)

    def page(self):
        download = self.download_button("")
        cards = "\n".join(self.mod_card(m, "", "h3") for m in latest(self.mods.values())[:6])
        collage = "".join(
            self.site.picture(self.shot(i), i, "(max-width:860px) 50vw, 190px", "", only=(480,))
            for i in ("Disasters", "CheatsMenu", "HelicopterDoors", "GraphicsOverhaul") if self.shot(i))
        manager = self.site_picture("media/guide/update-all.png", "(max-width:860px) 100vw, 380px",
                                    "The CWAN window with mods as tiles and the Update all button")
        pick = self.site_picture("media/guide/pick-tick.png", "(max-width:860px) 100vw, 380px",
                                 "The CWAN window with two mods in the queue and the Apply changes button")
        play = self.site_picture("media/site/step-play.jpg", "(max-width:860px) 100vw, 380px", "Wobbly Life with mods")
        title = "CWAN: mods for Wobbly Life"
        description = "CWAN is a fan project that makes Wobbly Life mods easy to get and easy to make."
        return f"""<!doctype html>
<html lang="en">
{chrome.head("", title, description)}
<body class="cwan">
<header>{chrome.bar("", "home")}</header>
<main id="main">
<section class="hero"><div class="wrap heroin">
<div class="herotext">
{chrome.wordmark("b", 64)}
<h1><span>More fun in Wobbly Life.</span> <span>Mods made easy.</span></h1>
<p class="lead">CWAN is a fan project with two aims: make the game more fun to play, and make mods easy to get and easy to make.</p>
{download}
<p class="sub"><a href="install/">Step by step guide</a> · <a href="install/#linux">On Linux?</a> · version {e(self.client_version)}</p>
<ul class="ticks"><li>Steam and PC Game Pass</li><li>Free and open source</li><li>No account, no ads</li></ul>
</div>
<div class="stack">
{self.hero_cards()}
</div>
</div></section>

<section><div class="wrap">
<h2>What you get</h2>
<div class="three">
<a class="wcard" href="install/">{manager}<h3>A mod manager</h3><p>An app that installs mods for you, with everything they need, and keeps them up to date.</p><em>How to get it</em></a>
<a class="wcard" href="mods/"><div class="pic collage">{collage}</div><h3>Mod catalog</h3><p>Every mod for Wobbly Life that's listed with CWAN, whoever made it. Ours are in there too.</p><em>Browse the catalog</em></a>
<a class="wcard" href="mod-development/">{TOOLS_SVG}<h3>Tools for mod makers</h3><p>Want to make a mod? Start with the Modding Toolkit and a template. Or write game modes as Lua scripts.</p><em>Mod Development</em></a>
</div>
</div></section>

<section class="how" id="get-cwan"><div class="wrap">
<h2>How it works</h2>
<ol class="steps">
<li>{STEP1_SVG}<h3><span class="num">1</span>Get CWAN</h3><p>Download it and start it. It finds your game and gets it ready for mods. The guide below shows each step.</p></li>
<li>{pick}<h3><span class="num">2</span>Pick your mods</h3><p>Press Install on the ones you like, then Apply changes.</p></li>
<li>{play}<h3><span class="num">3</span>Press Play</h3><p>The game starts with your mods.</p></li>
</ol>
<a class="wcard friends" href="friends/"><h3>Play with friends</h3><p>You host on your PC. With most mods, your friends don't need to install anything.</p></a>
<div class="getit"><div class="dlbox">{download}</div><a class="btn big" href="install/">Step by step guide</a></div>
</div></section>

<section class="mods"><div class="wrap">
<h2>Latest mods</h2>
<p class="intro">New and freshly updated mods from the catalog.</p>
<div class="grid tiles">
{cards}
</div>
<p class="more"><a class="btn big" href="mods/">Browse all {len(self.mods)} mods</a></p>
</div></section>

<section class="parents"><div class="wrap">
<h2>For parents</h2>
<p>On Steam, CWAN puts mods in a copy of the game, so the game Steam installed stays as it was. On PC Game Pass the mods go into the installed game, and CWAN can take them all out again. Everything is free and open source, with no account and no ads. The <a href="install/">step by step guide</a> shows the whole install.</p>
<a class="btn" href="parents/">More for parents</a>
</div></section>

<section class="make"><div class="wrap makein">
<div><h2>Make your own mod</h2><p>Start from the template, build on the Modding Toolkit, and get your mod into the catalog.</p></div>
<a class="btn big dark" href="mod-development/">Go to Mod Development</a>
</div></section>
</main>
<footer>{chrome.footer("")}</footer>
</body>
</html>
"""


OLD_LINE = re.compile(r"mod-development/reference/(?:mods/)?[^/]+/[0-9]+\.[0-9]+/")


def sitemap(out, root_url):
    """Every page in the output. Not the not-found page, DocFX's toc.html menus or its _*.html include fragments,
    nor the reference's older versions and the pages that only send the reader on, which ask not to be indexed."""
    calls = versions.set_path("wobblyscript") + "/"
    moved = {calls + name for name in versions.moved(out, calls)}
    # The pages of forward/ keep an old address: they only send the reader on too.
    forward = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "forward")
    moved |= {os.path.relpath(os.path.join(folder, f), forward).replace(os.sep, "/")
              for folder, _, files in os.walk(forward) for f in files}
    found = []
    for folder, _, files in os.walk(out):
        for name in files:
            if name.endswith(".html") and name not in ("404.html", "toc.html") and not name.startswith("_"):
                rel = os.path.relpath(os.path.join(folder, name), out).replace(os.sep, "/")
                if OLD_LINE.match(rel) or rel in moved:
                    continue
                found.append(rel[:-len("index.html")] if name == "index.html" else rel)
    urls = "".join(f"<url><loc>{e(root_url + rel)}</loc></url>\n" for rel in sorted(found))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')


def favicon_ico():
    """Wordmark C on a navy square, drawn with Pillow (it can't read SVG)."""
    from PIL import Image, ImageDraw
    scale, size = 2, 468
    image = Image.new("RGBA", (size * scale, size * scale), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle([0, 0, size * scale - 1, size * scale - 1], radius=96 * scale, fill="#14213d")

    def line(points, colour, width):
        points = [((x + 24) * scale, (y + 184) * scale) for x, y in points]
        draw.line(points, fill=colour, width=width * scale, joint="curve")
        r = width * scale / 2
        for x, y in (points[0], points[-1]):
            draw.ellipse([x - r, y - r, x + r, y + r], fill=colour)

    import math
    # C: the arc from (78,30) to (78,70) the long way round
    cx, cy, radius = 78 - (34.4 ** 2 - 20 ** 2) ** .5, 50, 34.4
    start = math.asin(20 / radius)
    line([(cx + radius * math.cos(a), cy - radius * math.sin(a))
          for a in (start + i * (2 * math.pi - 2 * start) / 60 for i in range(61))], "#fff", 21)
    line([(112, 18), (132, 82), (154, 42), (176, 82), (196, 18)], "#fff", 21)
    line([(222, 84), (258, 16), (294, 84)], "#fff", 21)
    line([(239, 58), (277, 58)], "#fff", 21)
    line([(336, 84), (336, 16), (400, 84), (400, 16)], "#fff", 21)
    line([(2 + i * 4, 108 - 6 * math.sin(math.pi * i / 13)) for i in range(105)], "#ffc83d", 9)
    buffer = io.BytesIO()
    image.resize((48, 48), Image.LANCZOS).save(buffer, format="ICO", sizes=[(16, 16), (32, 32), (48, 48)])
    return buffer.getvalue()


def build(meta, media, out, base="/", manuals=None, strict=False):
    import yaml
    with open(os.path.join(ROOT, "data", "site.yml"), encoding="utf-8") as f:
        config = yaml.safe_load(f)
    index_path = os.path.join(media, "index.json")
    if not os.path.isfile(index_path):
        sys.exit(f"error: no media index at {index_path}: a site without pictures must not replace a good one")
    index = read_json(index_path)["mods"]
    mods = modules(meta, config)
    if strict:  # the real catalog; the tests build from a small one
        check_howto_ids(mods, config)
        check_section_ids(mods, config)
        check_keyword_ids(load_catalog(meta), config)
    version = read_json(os.path.join(meta, "client-version.json"))["version"].lstrip("v")
    site = Site(out)
    for name in ("site.css", "site.js", "mods.js"):
        with open(os.path.join(HERE, name), "rb") as f:
            site.write(f"assets/{name}", f.read())
    site.write("assets/wordmark.svg", chrome.wordmark_file())
    site.write("assets/favicon.svg", chrome.favicon_svg())
    site.write("assets/favicon.ico", favicon_ico())
    pages = Pages(site, mods, config, media, index, version, game_groups(meta), manuals)
    for warning in command_warnings(pages.commands, mods):
        print(warning)
    note = guide.version_warning(version)
    if note:
        print(note)
    site.write("index.html", pages.page())
    site.write("guides/index.html", pages.guides_page())
    site.write("install/index.html", pages.install_page())
    site.write("help/index.html", pages.help_page())
    site.write("mods/index.html", pages.mods_index())
    for mod in mods.values():
        site.write(f"mods/{mod['id'].lower()}/index.html", pages.mod_page(mod))
    for found in pages.manuals.values():
        for rel, text in found.pages.items():
            site.write(rel, text)
    site.write("parents/index.html", pages.parents_page())
    site.write("contact/index.html", pages.contact_page())
    site.write("console/index.html", pages.console_page())
    site.write("friends/index.html", pages.friends_page())
    site.write("two-pcs/index.html", pages.two_pcs_page())
    site.write("steam-cloud/index.html", pages.steam_cloud_page())
    site.write("worlds/index.html", pages.worlds_page())
    base = f"/{base.strip('/')}/".replace("//", "/")
    site.write("404.html", pages.not_found_page(base))
    site.write("sitemap.xml", sitemap(out, config["site_url"].rstrip("/") + base))
    site.write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {config['site_url'].rstrip('/')}{base}sitemap.xml\n")
    print(f"built: {len(pages.mods)} mods and {len(mods) - len(pages.mods)} helper libraries, "
          f"{len(pages.manuals)} manuals, {len(site.written)} files written")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--meta")
    parser.add_argument("--media")
    parser.add_argument("--out")
    parser.add_argument("--manuals", help="what fetch_manuals.py wrote; without it no manual pages are made")
    parser.add_argument("--base-path", default="/", help="where the site sits on its host; for 404.html and the sitemap")
    parser.add_argument("--sync-chrome", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    if args.sync_chrome or args.check:
        with open(chrome.TEMPLATE, encoding="utf-8") as f:
            old = f.read()
        new = chrome.synced(old)
        if args.sync_chrome:
            with open(chrome.TEMPLATE, "w", encoding="utf-8") as f:
                f.write(new)
        elif new != old:
            sys.exit("error: _master.tmpl is stale: run tools/site/build.py --sync-chrome")
        if not args.out:
            return
    if not (args.meta and args.media and args.out):
        parser.error("--meta, --media and --out are needed")
    build(args.meta, args.media, args.out, args.base_path, args.manuals, strict=True)


if __name__ == "__main__":
    main()
