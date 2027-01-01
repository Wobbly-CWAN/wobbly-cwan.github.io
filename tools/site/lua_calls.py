"""The Lua calls pages of the reference, from a WobblyScript tag: docs/script-calls.md and docs/lua-builtins.md.

script_calls.py reads the first file and lua_pages.py makes the pages: lua.md (the overview) and lua/ (one page
per table, Lua's own functions, and the list for the navigation). DocFX builds them, so they sit in the
reference's navigation and search.

A file that can't be read, or can't become pages, never stops the build: the pages are made from the copy kept
in data/script-calls/.
"""
import argparse
import json
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lua_pages  # noqa: E402
import previews  # noqa: E402
import script_calls  # noqa: E402

REPO = ("Wobbly-CWAN", "WobblyScript")
CORE = "WobblyScript/Core"
DOCS = "docs"
CALLS, BUILTINS = "script-calls.md", "lua-builtins.md"
# Calls with no module in their name.
BARE = ("require", "wait", "use")
# Calls of older versions that have another name: a heading line, then "old key<tab>new form". Over a limit: not used.
OLD_NAMES = "old-names.tsv"
MAX_OLD_BYTES, MAX_OLD_ROWS = 64 * 1024, 500


def read(source, path):
    with open(os.path.join(source, path), encoding="utf-8-sig") as f:
        return f.read().replace("\r\n", "\n")


def lists(source):
    """(Allowlist.Names, its Lua list or None), as the tag's C# source writes them: one list "Names = { ... };", or
    the lists "Lua" and "Core" with "Names = Lua.Concat(Core).ToArray();"."""
    # Comments go first, so that nothing in them is read. A "//" inside a string stays.
    code = re.sub(r'("(?:\\.|[^"\\\n])*")|//[^\n]*|/\*.*?\*/', lambda m: m[1] or " ",
                  read(source, f"{CORE}/Allowlist.cs"), flags=re.S)

    def listed(field):
        block = re.search(rf'\b{field}\s*=\s*\{{((?:"[^"\n]*"|[^"{{}}])*)\}}\s*;', code)
        return re.findall(r'"([^"\\]*)"', block[1]) if block else []

    names, lua = listed("Names"), None
    if not names and re.search(r"\bNames\s*=\s*Lua\s*\.\s*Concat\(\s*Core\s*\)\s*\.\s*ToArray\(\s*\)\s*;", code):
        lua, core = listed("Lua"), listed("Core")
        names = lua + core if lua and core else []
    if len(names) < 100:
        sys.exit(f"lua calls: {len(names)} names read from Allowlist.cs, at least 100 expected. Read are one list "
                 '"Names = { ... };", or the lists "Lua" and "Core" with "Names = Lua.Concat(Core).ToArray();"')
    return names, lua


def allowlist(source):
    """Allowlist.Names."""
    return lists(source)[0]


def lua_list(source):
    """Lua's own names where the source lists them apart, else None."""
    return lists(source)[1]


def calls(names):
    return [n for n in names if ("." in n and not n.startswith("<")) or n in BARE]


def own_names(names, doc, lua=None):
    """The names of Lua's own functions: what a pack can call that isn't an entry of the file. lua: the source's
    own list of them; without one, every other name counts as Lua's."""
    keys = {e.key for s in doc.sections for e in s.entries}
    return [n for n in calls(names if lua is None else lua) if n not in keys]


def old_names(source):
    """([(old key, new form)], [notes]) of docs/old-names.tsv. No file: no list. It never stops the build."""
    name = f"{DOCS}/{OLD_NAMES}"
    try:
        with open(os.path.join(source, DOCS, OLD_NAMES), "rb") as f:
            data = f.read(MAX_OLD_BYTES + 1)
    except FileNotFoundError:
        return [], []
    except OSError:
        return [], [f"{name}: can't be read, not used"]
    if len(data) > MAX_OLD_BYTES:
        return [], [f"{name}: over {MAX_OLD_BYTES // 1024} KB, not used"]
    try:
        lines = data.decode("utf-8-sig").replace("\r", "").rstrip("\n").split("\n")[1:]
    except UnicodeDecodeError:
        return [], [f"{name}: not UTF-8, not used"]
    if len(lines) > MAX_OLD_ROWS:
        return [], [f"{name}: over {MAX_OLD_ROWS} rows, not used"]
    rows, notes, seen = [], [], set()
    for number, line in enumerate(lines, 2):
        cells = line.split("\t")
        if len(cells) != 2 or not all(c.strip() for c in cells):
            notes.append(f"{name}:{number}: not two texts with one tab between them, skipped")
        elif not script_calls.KEY.match(cells[0].removeprefix("event ")):
            notes.append(f"{name}:{number}: the old key isn't a name, skipped")
        elif cells[0] in seen:
            notes.append(f"{name}:{number}: the old key was there before, skipped")
        else:
            seen.add(cells[0])
            rows.append((cells[0], cells[1].strip()))
    return rows, notes


# ---------------------------------------------------------------- the files
def load(source, tag, kept):
    """(Doc, the text of lua-builtins.md, the tag they are from, None or why the kept copy was used)."""
    version = tag.removeprefix("v")
    try:
        doc = script_calls.parse(read(source, f"{DOCS}/{CALLS}"), f"{DOCS}/{CALLS}")
        if doc.version != version:
            raise script_calls.Refused(f"{DOCS}/{CALLS}", 1, "title", f"says {doc.version}, the tag is {tag}")
        lua_pages.check(doc, f"{DOCS}/{CALLS}")
        return doc, read(source, f"{DOCS}/{BUILTINS}"), tag, None
    except UnicodeDecodeError:
        why = f"{DOCS}/{CALLS}: not UTF-8"
    except (OSError, script_calls.Refused) as error:
        why = str(error) if isinstance(error, script_calls.Refused) else f"{os.path.relpath(error.filename, source)}: not in {tag}"
    try:
        kept_tag = read(kept, "tag").strip()
        doc = script_calls.parse(read(kept, CALLS), f"{kept}/{CALLS}")
        lua_pages.check(doc, f"{kept}/{CALLS}")
        return doc, read(kept, BUILTINS), kept_tag, why
    except (OSError, script_calls.Refused) as error:
        sys.exit(f"lua calls: {why}; and the kept copy can't be read: {error}")


def keep(source, tag, kept):
    """Copies the two files of a tag that reads well into the kept copy."""
    doc, _, shown, why = load(source, tag, kept)
    if why:
        sys.exit(f"lua calls: not kept: {why}")
    os.makedirs(kept, exist_ok=True)
    for name in (CALLS, BUILTINS):
        shutil.copyfile(os.path.join(source, DOCS, name), os.path.join(kept, name))
    with open(os.path.join(kept, "tag"), "w", encoding="utf-8", newline="\n") as f:
        f.write(tag + "\n")
    print(f"lua calls: kept {doc.mod} {doc.version} in {kept}")


def players_page(manuals, tag):
    """The manual's page on this site when the fetched manual has it at this tag, else the file on GitHub.
    The address is written from lua.md's folder."""
    owner, name = REPO
    try:
        with open(os.path.join(manuals, "WobblyScript", "manual.json"), encoding="utf-8") as f:
            info = json.load(f)
        if info["tag"] == tag and any(f["path"] == "players-without-mods.md" for f in info["files"]):
            return "../../../mods/wobblyscript/manual/players-without-mods/"
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return f"https://github.com/{owner}/{name}/blob/{tag}/{DOCS}/players-without-mods.md"


def build(source, tag, kept, manuals, shown_previews=False, article=None):
    """({path under reference/wobblyscript/: text}, [notes], the tag shown, None or why that isn't the tag asked for)."""
    doc, builtins, shown, why = load(source, tag, kept)
    site = lua_pages.Site(REPO, shown, DOCS, "Lua calls", "WobblyScript's own calls", "wobblyscript-lua",
                          players_page(manuals or os.devnull, shown), why, tag.removeprefix("v"))
    # The list is the release's own: with the kept copy shown there is none.
    gone, old_notes = old_names(source) if not why else ([], [])
    names, lua = lists(source)
    found, notes = lua_pages.files(doc, builtins, own_names(names, doc, lua), site, gone=gone,
                                   previews=preview_figures() if shown_previews else None,
                                   article=article)
    return found, notes + old_notes, shown, why


def preview_figures():
    """{call: HTML} of data/previews.json, for the pages in lua/."""
    entries = previews.load()
    calls = {n for x in entries for n in x["on"] if not previews.is_uid(n)}
    return {n: previews.for_name(entries, n, "../../../previews/") for n in calls}


def write(found, out):
    """Writes the set into out: lua.md and a fresh lua/ beside it."""
    shutil.rmtree(os.path.join(out, "lua"), ignore_errors=True)
    os.makedirs(os.path.join(out, "lua"))
    for path, text in found.items():
        with open(os.path.join(out, *path.split("/")), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for name in ("source", "tag"):
        p.add_argument(f"--{name}", required=True)
    p.add_argument("--out", help="the set's folder: lua.md and lua/ are written into it")
    p.add_argument("--kept", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                                                  "data", "script-calls", "WobblyScript"))
    p.add_argument("--manuals", default="", help="what fetch_manuals.py wrote, for the link to the manual")
    p.add_argument("--previews", action="store_true", help="put the pictures of data/previews.json on the calls")
    p.add_argument("--article", help="the hand-written page on updating a pack, shown beside the calls")
    p.add_argument("--keep", action="store_true", help="copy this tag's two files into --kept and stop")
    args = p.parse_args(argv)
    if args.keep:
        return keep(args.source, args.tag, args.kept)
    if not args.out:
        p.error("--out is needed")
    article = None
    if args.article:
        with open(args.article, encoding="utf-8") as f:
            article = f.read()
    found, notes, shown, why = build(args.source, args.tag, args.kept, args.manuals, args.previews, article)
    if why:
        print(f"warning: WobblyScript: script calls left out: {why}; the pages show {shown}")
    else:
        try:
            kept_tag = read(args.kept, "tag").strip()
        except OSError:
            kept_tag = "nothing"
        if kept_tag != shown:
            print(f"note: lua calls: the kept copy is {kept_tag}, the release is {shown}: run lua_calls.py --keep")
    for note in notes:
        print(f"note: lua calls: {note}")
    write(found, args.out)
    print(f"lua calls: {len(found) - 2} pages, the overview and the list in {args.out}")


if __name__ == "__main__":
    main()
