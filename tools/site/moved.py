#!/usr/bin/env python3
"""Pages for the addresses of Lua pages that the latest version no longer has: each sends the reader on.

    python3 -I -B tools/site/moved.py _site

A page an older version has and the latest doesn't leads to its table's heading on the page of calls with other names,
or, when that page has nothing about it, to the older version's page. Run it when the older versions are in place and
before versions.py stamp. It never overwrites a page.
"""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import versions  # noqa: E402

HEADING = re.compile(r'<h2\b[^>]*\bid="from-([a-z0-9_-]+)"[^>]*>.*?</h2>', re.S)
STUB = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
        '<meta name="cwan-moved" content="{moved}"><meta name="robots" content="noindex">'
        '<meta http-equiv="refresh" content="0; url={href}"><title>Moved</title></head>'
        '<body><p>{words}</p></body></html>\n')


def lua_names(folder):
    return {n[:-5] for n in os.listdir(folder) if n.endswith(".html") and n != "toc.html"} \
        if os.path.isdir(folder) else set()


def run(site, changes):
    """Writes the pages and returns their names. changes: the slug of the page of calls with other names, or None."""
    with open(os.path.join(site, "versions.json"), encoding="utf-8") as f:
        lines = next((s["lines"] for s in json.load(f) if s["id"] == "wobblyscript"), [])
    if not lines:
        return []
    top = os.path.join(site, *lines[0]["path"].strip("/").split("/"), "lua")
    here, older = lua_names(top), {}
    for line in lines[1:]:  # newest first, so the first one that has a page is the one to show
        for name in lua_names(os.path.join(site, *line["path"].strip("/").split("/"), "lua")):
            older.setdefault(name, line)
    tables, path = set(), os.path.join(top, f"{changes}.html")
    if changes and os.path.isfile(path):
        with open(path, encoding="utf-8", newline="") as f:
            text = f.read()
        tables = set(HEADING.findall(text))

        def was(found):
            line = older.get(found[1])
            return found[0] + (f'<p>As it was: <a href="../{line["line"]}/lua/{found[1]}.html">{found[1]} in WobblyScript '
                               f'{html.escape(versions.version(line["tag"]))}</a>.</p>' if line else "")

        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(HEADING.sub(was, text))
    made = sorted((tables | set(older)) - here)
    for name in made:
        if name in tables:
            moved, href = f"lua/{changes}.html#from-{name}", f"{changes}.html#from-{name}"
            words = f'These calls have other names now: <a href="{href}">see the list</a>.'
        else:
            line = older[name]
            moved, href = "", f'../{line["line"]}/lua/{name}.html'
            words = (f'The latest version has no such page. <a href="{href}">This is the page of WobblyScript '
                     f'{html.escape(versions.version(line["tag"]))}</a>.')
        with open(os.path.join(top, f"{name}.html"), "x", encoding="utf-8", newline="\n") as f:
            f.write(STUB.format(moved=moved, href=href, words=words))
    return made


if __name__ == "__main__":
    import lua_pages
    slug = next((w.changes[0] for w in lua_pages.WORDS.values() if w.changes), None)
    print(f"moved: {len(run(sys.argv[1], slug))} pages lead somewhere else")
