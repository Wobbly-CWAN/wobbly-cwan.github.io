#!/usr/bin/env python3
"""Older versions of the reference: which are shown, how each is built, and the control that moves between them.

A line is a major.minor, shown with its latest patch. Release tags only. The latest line keeps the set's
address; an older one sits in <set>/<line>/ and is a DocFX run of its own (tools/build-site.sh).

    versions.py lines --latest v0.7.1 [--min 0.4.0] < tags    the older lines, "0.6<tab>v0.6.0", newest first
    versions.py key                                           names what an older line's output depends on
    versions.py project <folder> <id> <repo> <line> [--steam-only]    the DocFX project of an older line
    versions.py line-toc <folder> <id> <line> <title>         the navigation list of an older line
    versions.py record <versions.json> <lines.tsv>            adds "lines" to each set
    versions.py stamp <site>                                  the version control, and the notice on old pages
"""
import argparse
import hashlib
import html
import json
import os
import posixpath
import re
import shutil
import sys

import yaml

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
TAG = re.compile(r"v([0-9]+)\.([0-9]+)\.([0-9]+)")
LINE = re.compile(r"[0-9]+\.[0-9]+")
MARKER = "<!-- cwan:toc-top -->"
CHARSET = '<meta charset="utf-8">'
ARTICLE = re.compile(r"<article[^>]*>")
MOVED = re.compile(r'<meta name="cwan-moved" content="([^"]*)">')
NOINDEX = '<meta name="robots" content="noindex">'
# What the output of an older line is made from, besides its tag.
INPUTS = ("templates", "overwrite", "docfx.json", "filterConfig.yml", "global.json", ".config", "toc.yml",
          "sources.json", "mod-development/toc.yml", "tools/build-site.sh", "tools/site/versions.py",
          "tools/site/editions.py", "tools/site/lua_calls.py", "tools/site/lua_pages.py",
          "tools/site/script_calls.py", "tools/site/manual.py", "tools/site/chrome.py", "tools/site/requirements.txt")


def number(text):
    return tuple(int(part) for part in text.removeprefix("v").split("."))


def lines(tags, min_version=None, latest=None):
    """[(line, tag)] newest first: the highest release tag of each line, none below min_version. With latest,
    only the lines below that tag's line."""
    best = {}
    for tag in tags:
        found = TAG.fullmatch(tag.strip())
        if not found:
            continue
        version = tuple(int(part) for part in found.groups())
        if min_version and version < number(min_version):
            continue
        if latest and version[:2] >= number(latest)[:2]:
            continue
        if version[:2] not in best or version > best[version[:2]][0]:
            best[version[:2]] = (version, found[0])
    return [(f"{major}.{minor}", best[major, minor][1]) for major, minor in sorted(best, reverse=True)]


def set_path(ident):
    """The folder of a set in the site, which is its latest line."""
    if ident in ("toolkit", "wobblyscript"):
        return f"mod-development/reference/{ident}"
    return f"mod-development/reference/mods/{ident}"


def key(root=ROOT):
    digest = hashlib.sha256()
    for name in INPUTS:
        path = os.path.join(root, name)
        files = [path] if os.path.isfile(path) else sorted(
            os.path.join(folder, f) for folder, _, found in os.walk(path) for f in found)
        for file in files:
            with open(file, "rb") as f:
                data = f.read()
            digest.update(f"{os.path.relpath(file, root)}\0{len(data)}\0".encode())
            digest.update(data)
    return digest.hexdigest()[:16]


# ---------------------------------------------------------------- the DocFX project of an older line
def project(folder, ident, repo, line, steam_only=False, root=ROOT):
    """A folder laid out like this repo that builds one older line: the set's metadata entries, its content only."""
    with open(os.path.join(root, "docfx.json"), encoding="utf-8") as f:
        config = json.load(f)
    base = set_path(ident)
    mine = f"{base}/{line}"
    entries = []
    for entry in config["metadata"]:
        if not entry["src"][0]["src"].split("/")[1:2] == [repo]:
            continue
        dest = entry["dest"]
        if dest == base or dest.startswith(base + "/"):
            entry["dest"] = mine + dest[len(base):]
        elif steam_only:
            continue
        entries.append(entry)
    if not entries:
        sys.exit(f"versions: docfx.json builds nothing from {repo}")
    config["metadata"] = entries
    build = config["build"]
    build["content"] = [{"files": ["toc.yml", f"{mine}/**/*.md", f"{mine}/**/*.yml"],
                         "exclude": [f"{mine}/*/**/toc.yml"]}]
    build.pop("resource", None)
    build.pop("fileMetadata", None)
    build["globalMetadata"]["_enableSearch"] = False
    build["globalMetadata"]["_disableNextArticle"] = True
    os.makedirs(os.path.join(folder, *mine.split("/")), exist_ok=True)
    with open(os.path.join(folder, "docfx.json"), "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)
    for name in ("filterConfig.yml", "toc.yml"):
        shutil.copy(os.path.join(root, name), os.path.join(folder, name))
    shutil.copytree(os.path.join(root, "templates"), os.path.join(folder, "templates"), dirs_exist_ok=True)
    os.makedirs(os.path.join(folder, "overwrite"), exist_ok=True)
    for name in os.listdir(os.path.join(root, "overwrite")):
        with open(os.path.join(root, "overwrite", name), encoding="utf-8") as f:
            text = f.read()
        if f"{base}/" not in text:
            continue
        with open(os.path.join(folder, "overwrite", name), "w", encoding="utf-8", newline="\n") as f:
            f.write(text.replace(f"{base}/", f"{mine}/"))


def line_toc(folder, ident, line, title, root=ROOT):
    """toc.yml of an older line: the way back, then the set's entries of the section's list."""
    base = set_path(ident)
    mine = f"{base}/{line}"
    out = os.path.join(folder, *mine.split("/"))
    inside = base.removeprefix("mod-development/") + "/"

    def entries(items):
        for item in items:
            if str(item.get("href", "")).startswith(inside):
                yield item
            yield from entries(item.get("items") or [])

    with open(os.path.join(root, "mod-development", "toc.yml"), encoding="utf-8") as f:
        found = list(entries(yaml.safe_load(f)))
    found = found or [{"name": title, "href": inside + "toc.yml", "topicHref": inside + "index.md"}]
    items = [{"name": "Mod Development (latest)",
              "href": posixpath.relpath("mod-development/index.html", mine)}]
    for item in found:
        href = item["href"][len(inside):]
        topic = item["topicHref"][len(inside):]
        if href == "toc.yml":  # the set's own generated list is this file: its items move one level down
            with open(os.path.join(out, "toc.yml"), encoding="utf-8-sig") as f:
                own = yaml.safe_load(f)
            items.append({"name": item["name"], "href": topic, "expanded": True,
                          "items": own["items"] if isinstance(own, dict) else own})
        else:
            items.append({"name": item["name"], "href": href, "topicHref": topic})
    with open(os.path.join(out, "toc.yml"), "w", encoding="utf-8", newline="\n") as f:
        f.write("### YamlMime:TableOfContent\n")
        yaml.safe_dump({"items": items}, f, sort_keys=False, allow_unicode=True, width=10000)


# ---------------------------------------------------------------- versions.json
def record(sets, built):
    """Adds "lines" to each set of versions.json: the latest, then the older ones that were built."""
    for entry in sets:
        path = set_path(entry["id"]) + "/"
        entry["lines"] = [{"line": ".".join(entry["ref"].removeprefix("v").split(".")[:2]), "tag": entry["ref"],
                           "path": path}]
        entry["lines"] += [{"line": line, "tag": tag, "path": f"{path}{line}/"}
                           for ident, line, tag in built if ident == entry["id"]]
    return sets


# ---------------------------------------------------------------- the control and the notice
def moved(site, path):
    """{page: where it leads inside this line, or ""} of the pages that only send the reader on (moved.py)."""
    folder = os.path.join(site, *path.strip("/").split("/"), "lua")
    found = {}
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if name.endswith(".html"):
            with open(os.path.join(folder, name), encoding="utf-8") as f:
                stub = MOVED.search(f.read(1000))
            if stub:
                found[f"lua/{name}"] = html.unescape(stub[1])
    return found


def pages(site, path):
    """The pages of one line, as paths inside it. The latest line's folder holds the older ones: left out, like the
    pages that only send the reader on."""
    found = set()
    top = os.path.join(site, *path.strip("/").split("/"))
    for folder, folders, files in os.walk(top):
        if folder == top:
            folders[:] = [f for f in folders if not LINE.fullmatch(f)]
        for name in files:
            if name.endswith(".html") and name != "toc.html" and not name.startswith("_"):
                found.add(os.path.relpath(os.path.join(folder, name), top).replace(os.sep, "/"))
    return found - set(moved(site, path))


def fallback(page, there):
    """Where a link goes when the other line has no such page: that line's start page."""
    wanted = ["lua.html"] if page == "lua.html" or page.startswith("lua/") else []
    for start in wanted + ["index.html", "csharp/index.html"]:
        if start in there:
            return start
    return "index.html"


def version(tag):
    return tag.removeprefix("v")


def link(here, path, page):
    """The address of path+page, written for the page at here (both from the site's top)."""
    return html.escape(posixpath.relpath(path + page, posixpath.dirname(here)), quote=True)


def control(here, page, current, found):
    links = []
    for other, there, away in found:
        target = page if page in there else away.get(page) or fallback(page, there)
        mark = ' aria-current="true"' if other is current else ""
        links.append(f'<a href="{link(here, other["path"], target)}"{mark}>{html.escape(version(other["tag"]))}</a>')
    return (f'<details class="cwan-versions"><summary>Version {html.escape(version(current["tag"]))}</summary>'
            f'{"".join(links)}</details>')


def notice(here, page, title, current, latest, there, away):
    newest = html.escape(version(latest["tag"]))
    if page in there:
        target, words = page, f"this page in {newest}"
    elif away.get(page):
        target, words = away[page], "what these calls are called now"
    else:
        target, words = fallback(page, there), f"go to {newest}"
    return (f'<div class="alert alert-warning cwan-old" role="note">This is {html.escape(title)} '
            f'{html.escape(version(current["tag"]))}. The latest is {newest}: '
            f'<a href="{link(here, latest["path"], target)}">{words}</a></div>')


def stamp_page(text, here, page, title, current, found):
    """The page with the control, and when it is an older line's, the notice and noindex. None when it has no
    place for them."""
    latest, there, away = found[0]
    old = current is not latest
    if MARKER not in text or (old and (CHARSET not in text or not ARTICLE.search(text))):
        return None
    if 'class="cwan-versions"' in text:
        return text
    text = text.replace(MARKER, MARKER + control(here, page, current, found), 1)
    if old:
        text = text.replace(CHARSET, CHARSET + NOINDEX, 1)
        # Inside the article: DocFX's styles hide an alert that sits beside it.
        banner = notice(here, page, title, current, latest, there, away)
        text = ARTICLE.sub(lambda found: found[0] + banner, text, count=1)
    return text


def stamp(site, root=ROOT):
    with open(os.path.join(site, "versions.json"), encoding="utf-8") as f:
        sets = json.load(f)
    with open(os.path.join(root, "sources.json"), encoding="utf-8") as f:
        titles = {s["id"]: s["title"] for s in json.load(f)}
    count = 0
    for entry in sets:
        found = [(one, pages(site, one["path"]), moved(site, one["path"])) for one in entry["lines"]]
        for current, mine, _ in found:
            for page in sorted(mine):
                here = current["path"] + page
                path = os.path.join(site, *here.split("/"))
                with open(path, encoding="utf-8", newline="") as f:
                    text = f.read()
                new = stamp_page(text, here, page, titles[entry["id"]], current, found)
                if new is None:
                    sys.exit(f"versions: {path}: no place for the version control")
                with open(path, "w", encoding="utf-8", newline="\n") as f:
                    f.write(new)
                count += 1
    print(f"versions: {count} reference pages")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="command", required=True)
    one = sub.add_parser("lines")
    one.add_argument("--latest", required=True)
    one.add_argument("--min")
    sub.add_parser("key")
    one = sub.add_parser("project")
    for name in ("folder", "id", "repo", "line"):
        one.add_argument(name)
    one.add_argument("--steam-only", action="store_true")
    one = sub.add_parser("line-toc")
    for name in ("folder", "id", "line", "title"):
        one.add_argument(name)
    one = sub.add_parser("record")
    one.add_argument("versions")
    one.add_argument("built")
    sub.add_parser("stamp").add_argument("site")
    a = p.parse_args(argv)
    if a.command == "lines":
        for line, tag in lines(sys.stdin.read().split(), a.min, a.latest):
            print(f"{line}\t{tag}")
    elif a.command == "key":
        print(key())
    elif a.command == "project":
        project(a.folder, a.id, a.repo, a.line, a.steam_only)
    elif a.command == "line-toc":
        line_toc(a.folder, a.id, a.line, a.title)
    elif a.command == "record":
        with open(a.versions, encoding="utf-8") as f:
            sets = json.load(f)
        with open(a.built, encoding="utf-8") as f:
            built = [row.split("\t") for row in f.read().splitlines() if row]
        with open(a.versions, "w", encoding="utf-8") as f:
            json.dump(record(sets, built), f, indent=2)
    else:
        stamp(a.site)


if __name__ == "__main__":
    main()
