#!/usr/bin/env python3
"""Pictures and clips taken in the game, on the Mod Development pages (data/previews.json).

Run by build-site.sh after the reference is generated and before `docfx build`: it checks the list and the folder
mod-development/previews/, then writes a cwanPreview key (HTML) onto the C# items an entry names. lua_pages.py
and build.py's console page use figure() for theirs. Guides carry the same HTML in their Markdown, and a
`<!-- preview: file -->` line where a picture that isn't taken yet belongs ("pending": true).
"""
import argparse
import glob
import html
import json
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
LIST, FOLDER = "data/previews.json", "mod-development/previews"
CLASS = "cwan-preview"
STILL_WIDTH, STILL_BYTES, PAGE_BYTES = 960, 120_000, 500_000
CLIP_WIDTH, CLIP_BYTES, CLIPS_PER_PAGE, FOLDER_BYTES = 640, 400_000, 2, 6_000_000
SOURCES = {"ModdingToolkit": "toolkit", "WobblyScript": "wobblyscript"}


def load(root=ROOT):
    with open(os.path.join(root, LIST), encoding="utf-8") as f:
        return json.load(f)


def jpeg_size(path):
    with open(path, "rb") as f:
        data = f.read()
    at = 2
    while at + 9 < len(data) and data[at] == 0xFF:
        marker, length = data[at + 1], struct.unpack(">H", data[at + 2:at + 4])[0]
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(">HH", data[at + 5:at + 9])
            return width, height
        at += 2 + length
    raise ValueError(f"{path}: not a JPEG with a size")


def mp4_size(path):
    """The width and height of the video track: the last two fields of its tkhd box, in 16.16."""
    with open(path, "rb") as f:
        data = f.read()
    at = data.find(b"tkhd")
    while at >= 4:
        end = at - 4 + struct.unpack(">I", data[at - 4:at])[0]
        width, height = struct.unpack(">II", data[end - 8:end])
        if width and height:
            return width >> 16, height >> 16
        at = data.find(b"tkhd", at + 4)
    raise ValueError(f"{path}: not an MP4 with a picture")


def size(path):
    return mp4_size(path) if path.endswith(".mp4") else jpeg_size(path)


def is_clip(entry):
    return entry["file"].endswith(".mp4")


def files_of(entry):
    return [entry["file"]] + ([entry["poster"]] if entry.get("poster") else [])


def figure(entry, prefix, root=ROOT):
    """The HTML of one entry, on one line so that Markdown leaves it alone. prefix: the way to the folder."""
    e = lambda text: html.escape(text, quote=True)
    width, height = size(os.path.join(root, FOLDER, entry["file"]))
    src, alt = e(prefix + entry["file"]), e(entry["alt"])
    if is_clip(entry):
        # No autoplay for anyone, so a request for less motion needs no rule of its own.
        media = (f'<video controls muted loop playsinline preload="none" poster="{e(prefix + entry["poster"])}" '
                 f'width="{width}" height="{height}" aria-label="{alt}"><source src="{src}" type="video/mp4">'
                 f'<a href="{src}">{alt}</a></video>')
    else:
        media = f'<img src="{src}" alt="{alt}" width="{width}" height="{height}" loading="lazy">'
    caption = f"<figcaption>{e(entry['caption'])}</figcaption>" if entry.get("caption") else ""
    return f'<figure class="{CLASS}">{media}{caption}</figure>'


def for_name(entries, name, prefix, root=ROOT):
    """The figures of every ready entry on one uid or Lua call, "" when there is none."""
    return "".join(figure(x, prefix, root) for x in entries if name in x["on"] and not x.get("pending"))


def guides(root):
    return sorted(glob.glob(os.path.join(glob.escape(root), "mod-development", "*.md")))


def page_text(path):
    """A guide with its includes in place. DocFX leaves a picture's address in an included file as it is, so
    there it reads from the page, previews/, like in the guide itself."""
    def included(match):
        with open(os.path.join(os.path.dirname(path), match.group(1)), encoding="utf-8") as f:
            return f.read()

    with open(path, encoding="utf-8") as f:
        return re.sub(r"\[!INCLUDE \[[^\]]*\]\(([^)]+)\)\]", included, f.read())


def check(entries, root=ROOT):
    """What is wrong with the list, the files and the guides, apart from names that don't exist."""
    errors, listed, total = [], set(), 0
    by_file = {}
    for x in entries:
        name = x.get("file", "?")
        if name in by_file:
            errors.append(f"{name}: listed twice")
        by_file[name] = x
        if is_clip(x) and not x.get("poster"):
            errors.append(f"{name}: a clip needs a poster")
        present = [f for f in files_of(x) if os.path.exists(os.path.join(root, FOLDER, f))]
        listed.update(files_of(x))
        if x.get("pending"):
            if present:
                errors.append(f"{name}: marked pending, but {', '.join(present)} is there: give it alt text, "
                              f"'taken' and its places, and remove 'pending'")
            continue
        if not x.get("alt", "").strip():
            errors.append(f"{name}: no alt text")
        if not x.get("taken"):
            errors.append(f"{name}: no 'taken'")
        for f in files_of(x):
            path = os.path.join(root, FOLDER, f)
            if f not in present:
                errors.append(f"{f}: no such file in {FOLDER}/")
                continue
            clip = f.endswith(".mp4")
            width, weight = size(path)[0], os.path.getsize(path)
            if width > (CLIP_WIDTH if clip else STILL_WIDTH):
                errors.append(f"{f}: {width} px wide, at most {CLIP_WIDTH if clip else STILL_WIDTH}")
            if weight > (CLIP_BYTES if clip else STILL_BYTES):
                errors.append(f"{f}: {weight} bytes, at most {CLIP_BYTES if clip else STILL_BYTES}")
    folder = os.path.join(root, FOLDER)
    for f in sorted(os.listdir(folder)):
        total += os.path.getsize(os.path.join(folder, f))
        if f not in listed:
            errors.append(f"{f}: in {FOLDER}/ but not in {LIST}")
    if total > FOLDER_BYTES:
        errors.append(f"{FOLDER}/: {total} bytes, at most {FOLDER_BYTES}")
    used = set()
    for path in guides(root):
        page = os.path.basename(path)
        text = page_text(path)
        for marker in re.findall(r"<!-- preview: (\S+) -->", text):
            used.add(marker)
            if not by_file.get(marker, {}).get("pending"):
                errors.append(f"{page}: the line for {marker} is only for a pending entry: put its figure there")
        shown = []
        for block in re.findall(rf'<figure class="{CLASS}">.*?</figure>', text):
            found = re.search(r'(?:<source|<img) src="previews/([^"]+)"', block)
            x = by_file.get(found.group(1)) if found else None
            if not x or x.get("pending") or not all(os.path.exists(os.path.join(folder, f)) for f in files_of(x)):
                errors.append(f"{page}: a figure with no ready entry in {LIST}: {block[:90]}")
                continue
            used.add(x["file"])
            shown.append(x)
            if block != figure(x, "previews/", root):
                errors.append(f"{page}: the figure of {x['file']} should read {figure(x, 'previews/', root)}")
        errors += page_weight(page, shown, root)
    for x in entries:
        if not x["on"] and x["file"] not in used:
            errors.append(f"{x['file']}: on no page")
    return errors


def page_weight(page, shown, root):
    stills = {f for x in shown for f in files_of(x) if not f.endswith(".mp4")}
    weight = sum(os.path.getsize(os.path.join(root, FOLDER, f)) for f in stills)
    clips = len({x["file"] for x in shown if is_clip(x)})
    errors = [f"{page}: {weight} bytes of pictures, at most {PAGE_BYTES}"] if weight > PAGE_BYTES else []
    if clips > CLIPS_PER_PAGE:
        errors.append(f"{page}: {clips} clips, at most {CLIPS_PER_PAGE}")
    return errors


def older(entries, versions):
    """Warnings: pictures taken in an older version than the one the pages are built from."""
    number = lambda v: tuple(int(n) for n in v.lstrip("v").split("."))
    built = {v["id"]: v["ref"] for v in versions if re.fullmatch(r"v?[0-9]+(\.[0-9]+)*", v["ref"])}
    found = []
    for x in entries:
        product, _, version = x.get("taken", "").partition(" ")
        now = built.get(SOURCES.get(product))
        if not x.get("pending") and now and version and number(version) < number(now):
            found.append(f"warning: {x['file']} was taken in {x['taken']}, the pages are of {now.lstrip('v')}")
    return found


def is_uid(name):
    return name.startswith(("ModdingToolkit.", "WobblyScript."))


def apply(entries, folders, root=ROOT):
    """Writes cwanPreview into the generated .yml. Returns the uids that no folder has.

    A name without brackets means the first overload. Every item of a changed file gets the key: the template is
    Mustache, which would look a missing one up in the parent and print the type's picture under each member.
    """
    import editions

    wanted = {name for x in entries for name in x["on"] if is_uid(name)}
    found = set()
    for folder in folders:
        docs = editions.Set(folder)
        for file, doc in docs.docs.items():
            if file == "toc.yml":
                continue
            items = doc.get("items") or []
            hits = {}
            for item in items:
                name = item["uid"].split("(")[0].split("``")[0]
                if name in wanted and name not in found:
                    hits[item["uid"]] = name
                    found.add(name)
            if not hits:
                continue
            prefix = os.path.relpath(os.path.join(root, FOLDER), folder).replace(os.sep, "/") + "/"
            shown = []
            for item in items:
                name = hits.get(item["uid"])
                item["cwanPreview"] = for_name(entries, name, prefix, root) if name else ""
                shown += [x for x in entries if name in x["on"] and not x.get("pending")]
            errors = page_weight(file, shown, root)
            if errors:
                sys.exit("previews: " + "; ".join(errors))
            docs.write(file)
    return sorted(wanted - found)


def lua_missing(entries, pages):
    """The Lua calls of the list that no generated page has."""
    text = ""
    for path in glob.glob(os.path.join(glob.escape(pages), "*.md")):
        with open(path, encoding="utf-8") as f:
            text += f.read()
    return sorted({n for x in entries for n in x["on"] if not is_uid(n) and f'<h3 id="{n}">' not in text})


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--root", default=ROOT)
    args = p.parse_args(argv)
    root = os.path.abspath(args.root)
    entries = load(root)
    errors = check(entries, root)
    if not errors:
        reference = os.path.join(root, "mod-development", "reference")
        errors += [f"{n}: no such member in the reference"
                   for n in apply(entries, [os.path.join(reference, "toolkit")], root)]
        errors += [f"{n}: no such Lua call" for n in lua_missing(entries, os.path.join(reference, "wobblyscript", "lua"))]
    if errors:
        sys.exit("\n".join("previews: " + x for x in errors))
    with open(os.path.join(root, "_src", "versions.json"), encoding="utf-8") as f:
        for line in older(entries, json.load(f)):
            print(line)
    ready = sum(not x.get("pending") for x in entries)
    print(f"previews: {ready} shown, {len(entries) - ready} still to come")


if __name__ == "__main__":
    main()
