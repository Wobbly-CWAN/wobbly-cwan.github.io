#!/usr/bin/env python3
"""Writes the section list and the trail into each page under a folder, so they show on the first frame.

    python3 -I -B tools/site/static_nav.py _site/mod-development

DocFX's script builds both in the browser; the copy made here shows until it has (public/main.css).
The markup is what that script makes (Cl() and Ul() in docfx.min.js).
"""
import html
import json
import os
import re
import sys
from urllib.parse import unquote, urlsplit

EMPTY_TOC = '<nav class="toc" id="toc"></nav>'
EMPTY_TRAIL = '<nav id="breadcrumb" aria-label="Where you are"></nav>'
FILTER = ('<form class="filter"><i class="bi bi-filter"></i><input class="form-control" type="search" '
          'placeholder="Filter by title" autocomplete="off" aria-label="Filter by title" readonly tabindex="-1"></form>')
SCROLL = ('<script>(function(){if(!matchMedia("(min-width:768px)").matches)return;'
          'var a=document.querySelectorAll(".cwan-toc0 li.active");a=a[a.length-1];'
          'if(a)a.scrollIntoView({block:"nearest"})})()</script>')
# Notes in a page's source for whoever writes it (what a page waits for, the pictures still to take). No reader gets them.
NOTES = re.compile(r"<!--\s*(?:WAITS|picture:|Take this warning).*?-->\n?", re.S)
TOCREL = re.compile(r'<meta name="docfx:tocrel" content="([^"]*)"')
# Where DocFX's script lets a long name wrap (its break-text helper).
BREAK = re.compile(r'([a-z0-9])([A-Z]+[a-z])|([a-zA-Z0-9][.,/<>_])')


def name_html(name):
    parts, last = [], 0
    for match in BREAK.finditer(name):
        cut = match.start() + len(match[1] or match[3])
        parts.append(name[last:cut])
        last = cut
    if last < len(name):
        parts.append(name[last:])
    return "<wbr>".join(html.escape(part, quote=True) for part in parts)


def target(item, folder):
    """The file an item leads to, or None."""
    href = item.get("href")
    if not href or urlsplit(href).scheme:
        return None
    return os.path.normpath(os.path.join(folder, unquote(href.split("#")[0])))


def find_chain(items, folder, page):
    """The item that is the page, after all its parents; [] when there is none."""
    for item in items:
        if target(item, folder) == page:
            return [item]
        below = find_chain(item.get("items") or [], folder, page)
        if below:
            return [item] + below
    return []


def address(item, folder, page):
    """The item's address as written in the page."""
    href = item["href"]
    if urlsplit(href).scheme:
        return href
    path, mark, fragment = href.partition("#")
    if path:
        path = os.path.relpath(os.path.join(folder, path), os.path.dirname(page)).replace(os.sep, "/")
    return path + mark + fragment


def list_html(items, folder, page, chain):
    out = []
    for item in items:
        if not item.get("name"):
            continue
        below = item.get("items") or []
        active = any(item is link for link in chain)
        opened = bool(below) and (bool(item.get("expanded")) or active)
        classes = [word for word, on in (("expander", below), ("expanded", opened), ("active", active)) if on]
        stub = '<span class="expand-stub"></span>' if below else ""
        link_class = "" if active else "nav-link"
        name = name_html(item["name"])
        if item.get("href"):
            href = html.escape(address(item, folder, page), quote=True)
            link = f'<a class="{link_class}" href="{href}">{name}</a>'
        elif below:
            link = f'<a class="{link_class}" href="#">{name}</a>'
        else:
            link = f'<span class="text-body-tertiary name-only">{name}</span>'
        sub = list_html(below, folder, page, chain) if opened else ""
        out.append(f'<li class="{" ".join(classes)}">{stub}{link}{sub}</li>')
    return f'<ul>{"".join(out)}</ul>' if out else ""


def add(text, items, folder, page):
    """The page's text with the list and the trail written in."""
    chain = find_chain(items, folder, page)
    toc = (f'<nav class="toc cwan-toc0" aria-label="Mod Development pages">{FILTER}'
           f'<div class="flex-fill overflow-y-auto">{list_html(items, folder, page, chain)}</div></nav>{SCROLL}')
    text = text.replace(EMPTY_TOC, EMPTY_TOC + toc, 1)
    if len(chain) > 1 and EMPTY_TRAIL in text:
        crumbs = []
        for item in chain[:-1]:
            # DocFX writes an empty address for an entry without a page.
            href = html.escape(address(item, folder, page), quote=True) if item.get("href") else ""
            crumbs.append(f'<li class="breadcrumb-item"><a href="{href}">{name_html(item["name"])}</a></li>')
        text = text.replace(EMPTY_TRAIL, f'{EMPTY_TRAIL}<ol class="breadcrumb cwan-crumb1">{"".join(crumbs)}</ol>', 1)
    return text


def run(root):
    lists = {}
    pages = without = 0
    paths = []
    for folder, _, files in os.walk(root):
        paths += [os.path.join(folder, f) for f in files if f.endswith(".html")]
    for path in sorted(paths):
        with open(path, encoding="utf-8", newline="") as f:
            text = f.read()
        text, notes = NOTES.subn("", text)
        if notes:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
        if EMPTY_TOC not in text:
            continue
        if "cwan-toc0" in text:
            pages += 1
            continue
        page = os.path.normpath(path)
        meta = TOCREL.search(text)
        source = None
        if meta:
            source = os.path.normpath(os.path.join(os.path.dirname(page),
                                                   re.sub(r"\.html$", ".json", html.unescape(meta[1]))))
            if source not in lists:
                try:
                    with open(source, encoding="utf-8") as f:
                        lists[source] = json.load(f)["items"]
                except FileNotFoundError:
                    lists[source] = None
        if not source or lists[source] is None:
            print(f"warning: static nav: {path}: no list")
            without += 1
            continue
        new = add(text, lists[source], os.path.dirname(source), page)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(new)
        pages += 1
    print(f"static nav: {pages} pages, {without} without a list")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: static_nav.py <folder>")
    run(sys.argv[1])
