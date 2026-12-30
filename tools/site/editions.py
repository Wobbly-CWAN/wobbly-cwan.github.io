"""One API reference for both game editions.

Merges the Game Pass DocFX metadata set into the Steam set, in place: every item of the merged set gets a
cwanEdition key (False when both editions agree), Game Pass-only types and members are added, and a page lists
every difference. Each item must carry the key: the template is Mustache, which looks a missing key up in the
parent, so a marked type would otherwise mark all its members.
"""
import argparse
import glob
import os
import re
import sys
from urllib.parse import quote

import yaml



class Loader(getattr(yaml, "CSafeLoader", yaml.SafeLoader)):
    """YAML 1.2's few plain words: PyYAML's own rules turn a property named On or Yes into True."""


Loader.yaml_implicit_resolvers = {}
for tag, pattern, first in (("bool", r"^(?:true|false)$", "tf"), ("null", r"^(?:null|~|)$", ["n", "~", ""])):
    Loader.add_implicit_resolver(f"tag:yaml.org,2002:{tag}", re.compile(pattern), list(first))
Dumper = getattr(yaml, "CSafeDumper", yaml.SafeDumper)
MEMBERLESS = ("Namespace",)


class Set:
    """One DocFX metadata folder: its yml files, and its items by uid."""

    def __init__(self, folder):
        self.folder, self.docs, self.first_line, self.items, self.file_of = folder, {}, {}, {}, {}
        for path in sorted(glob.glob(os.path.join(glob.escape(folder), "*.yml"))):
            name = os.path.basename(path)
            with open(path, encoding="utf-8-sig") as f:
                first = f.readline().rstrip("\r\n")
                doc = yaml.load(f.read(), Loader=Loader)
            self.first_line[name], self.docs[name] = first, doc
            if name == "toc.yml":
                continue
            for item in doc.get("items") or []:
                self.items[item["uid"]] = item
                self.file_of[item["uid"]] = name

    def types(self):
        return {uid for uid, i in self.items.items() if i.get("type") not in MEMBERLESS and "parent" in i
                and self.items.get(i["parent"], {}).get("type") in MEMBERLESS}

    def members(self, type_uid):
        return [i for i in self.items.values() if i.get("parent") == type_uid and i["uid"] != type_uid
                and i["uid"] not in self.types()]

    def write(self, name):
        with open(os.path.join(self.folder, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(self.first_line[name] + "\n")
            yaml.dump(self.docs[name], f, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=10000)


def parameters(item):
    return [(p.get("id"), p.get("type")) for p in (item.get("syntax") or {}).get("parameters") or []]


def return_type(item):
    return ((item.get("syntax") or {}).get("return") or {}).get("type")


# System.Runtime.InteropServices._Attribute: on .NET Framework every attribute class implements it, .NET 6 has
# no such interface. Not a difference a mod can meet, so it earns no mark.
FRAMEWORK_ONLY = re.compile(r",\s*_Attribute\b")


def signature(item, is_type):
    syntax = item.get("syntax") or {}
    content = syntax.get("content")
    if is_type and content:
        content = FRAMEWORK_ONLY.sub("", content)
    return (content, parameters(item), return_type(item), item.get("inheritance") if is_type else None)


def compare(steam, gamepass, is_type):
    """None when the two read the same, else [(what, Steam type, Game Pass type)] for the notes."""
    if signature(steam, is_type) == signature(gamepass, is_type):
        return None
    found = []
    for (name, a), (_, b) in zip(parameters(steam), parameters(gamepass)):
        if a != b:
            found.append((name, a, b))
    if return_type(steam) != return_type(gamepass):
        found.append(("returns", return_type(steam), return_type(gamepass)))
    if is_type:
        # The nearest ancestor that differs: a type two steps down has the same direct base on both.
        a, b = steam.get("inheritance") or [], gamepass.get("inheritance") or []
        if a != b:
            pairs = zip(a[::-1], b[::-1])
            found.append(("base class", *next((p for p in pairs if p[0] != p[1]), (a[-1] if a else None,
                                                                                  b[-1] if b else None))))
    return found


PLUGIN_TYPES = ("BepInEx.BaseUnityPlugin", "ModdingToolkit.UnityPlugin")
SAME_CALL = ("Your code is the same on both editions: pass your plugin (this). "
             "The build turns BaseUnityPlugin into UnityPlugin for Game Pass.")
SAME_BASE = ("Your code is the same on both editions: keep writing the same base class. "
             "The build turns BaseUnityPlugin into UnityPlugin for Game Pass.")


def plain_note(found):
    """One sentence for a reader's own code, when the plugin's type is the only thing that differs."""
    if not found or not all(PLUGIN_TYPES[0] in str(a) and PLUGIN_TYPES[1] in str(b) for _, a, b in found):
        return []
    return [SAME_BASE if any(what == "base class" for what, _, _ in found) else SAME_CALL]


def differs_mark(steam, gamepass, found):
    return {"differs": True, "label": "Differs on Game Pass",
            "steam": (steam.get("syntax") or {}).get("content"),
            "gamePass": (gamepass.get("syntax") or {}).get("content"),
            "notes": [f"{what}: {a} on Steam, {b} on Game Pass" for what, a, b in found] + plain_note(found)}


def pair_key(item):
    return (item.get("overload"), tuple(p[0] for p in parameters(item)))


def add_references(into, source, wanted):
    """Copy the references entries with a uid in wanted (None: all of them) that into lacks."""
    have = {r["uid"] for r in into.get("references") or []}
    for ref in source.get("references") or []:
        if ref["uid"] not in have and (wanted is None or ref["uid"] in wanted):
            into.setdefault("references", []).append(ref)
            have.add(ref["uid"])


def insert(entries, new, key):
    """Put new before the first entry that sorts after it, ignoring case as DocFX does; the rest stays as it is."""
    at = next((n for n, e in enumerate(entries) if key(e).lower() > key(new).lower()), len(entries))
    entries.insert(at, new)


def used_uids(value):
    """Every string in an item: a superset of the uids it needs from references."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from used_uids(v)
    elif isinstance(value, list):
        for v in value:
            yield from used_uids(v)


def merge(steam, gamepass):
    """Marks and extends steam.docs. Returns the lists the differences page and the counts come from."""
    found = {"pairs": [], "same_uid": [], "types": [], "steam_types": [], "steam_members": [],
             "gp_types": [], "gp_members": [], "gp_type_members": 0}
    for item in steam.items.values():
        item["cwanEdition"] = False
    steam_types, gp_types = steam.types(), gamepass.types()

    def only(item, key, label):
        item["cwanEdition"] = {key: True, "label": label}

    # namespaces and anything else present in one set only, outside types
    for uid in sorted(steam_types - gp_types):
        for item in [steam.items[uid], *steam.members(uid)]:
            only(item, "steam", "Steam only")
        found["steam_types"].append(steam.items[uid])

    for uid in sorted(steam_types & gp_types):
        mine, theirs = steam.items[uid], gamepass.items[uid]
        diff = compare(mine, theirs, True)
        if diff is not None:
            mine["cwanEdition"] = differs_mark(mine, theirs, diff)
            found["types"].append((mine, diff))
        a = {i["uid"]: i for i in steam.members(uid)}
        b = {i["uid"]: i for i in gamepass.members(uid)}
        for member in sorted(a.keys() & b.keys()):
            diff = compare(a[member], b[member], False)
            if diff is not None:
                a[member]["cwanEdition"] = differs_mark(a[member], b[member], diff)
                found["same_uid"].append((a[member], diff))
        left = {m: i for m, i in b.items() if m not in a}
        for member in sorted(a.keys() - b.keys()):
            key = pair_key(a[member])
            other = next((m for m in sorted(left) if key[0] and pair_key(left[m]) == key), None)
            if other is None:
                only(a[member], "steam", "Steam only")
                found["steam_members"].append(a[member])
            else:
                theirs_member = left.pop(other)
                diff = compare(a[member], theirs_member, False) or []
                a[member]["cwanEdition"] = differs_mark(a[member], theirs_member, diff)
                found["pairs"].append((a[member], diff))
        if left:
            name = steam.file_of[uid]
            doc = steam.docs[name]
            for member in sorted(left):
                item = left[member]
                only(item, "gamepass", "Game Pass only")
                doc["items"].append(item)
                add_references(doc, gamepass.docs[gamepass.file_of[member]], set(used_uids(item)))
                found["gp_members"].append(item)
            for member in sorted(left):
                insert(mine.setdefault("children", []), member, str)

    for uid in sorted(gp_types - steam_types):
        add_type(steam, gamepass, uid, found)
    return found


def add_type(steam, gamepass, uid, found):
    name = gamepass.file_of[uid]
    doc = gamepass.docs[name]
    for item in doc["items"]:
        item["cwanEdition"] = {"gamepass": True, "label": "Game Pass only"}
    steam.docs[name], steam.first_line[name] = doc, gamepass.first_line[name]
    item = gamepass.items[uid]
    found["gp_types"].append(item)
    found["gp_type_members"] += len(doc["items"]) - 1
    namespace = item["parent"]
    if namespace not in steam.items:
        sys.exit(f"{uid}: its namespace {namespace} is only on Game Pass, and that isn't handled")
    space_file = steam.file_of[namespace]
    space = steam.items[namespace]
    insert(space.setdefault("children", []), uid, str)
    add_references(steam.docs[space_file], gamepass.docs[gamepass.file_of[namespace]], {uid})

    def toc_node(docs):
        stack = list(docs["toc.yml"].get("items") or [])
        while stack:
            node = stack.pop()
            if node.get("uid") == namespace:
                return node
            stack += node.get("items") or []
        sys.exit(f"toc.yml has no entry for {namespace}")

    entry = next((e for e in toc_node(gamepass.docs).get("items") or [] if e.get("uid") == uid), None)
    if entry is None:
        sys.exit(f"the Game Pass toc.yml has no entry for {uid}")
    node = toc_node(steam.docs)
    insert(node.setdefault("items", []), entry, lambda e: e.get("name", ""))


def link(item):
    text = item.get("nameWithType") or item["uid"]
    return f"- [`{text}`](xref:{quote(item['uid'], safe='')})"


def diff_page(found, title, version, uid):
    """The Markdown of the differences page, or None when nothing differs."""
    out = []

    def section(heading, items):
        if items:
            out.extend([f"## {heading}", "", *map(link, items), ""])

    section("Only on Game Pass", found["gp_types"] + found["gp_members"])
    section("Only on Steam", found["steam_types"] + found["steam_members"])
    groups = {}
    for item, diff in found["pairs"] + found["same_uid"]:
        for pair in dict.fromkeys((a, b) for _, a, b in diff) or [(None, None)]:
            groups.setdefault(pair, []).append(item)
    if groups:
        out.extend(["## Another type in the signature", ""])
        for (a, b), items in sorted(groups.items(), key=lambda g: (-len(g[1]), str(g[0]))):
            count = f"{len(items)} member{'' if len(items) == 1 else 's'}"
            head = f"`{a}` on Steam, `{b}` on Game Pass: {count}" if a or b else f"Another declaration: {count}"
            if a and b and PLUGIN_TYPES[0] in a and PLUGIN_TYPES[1] in b:
                head += ". " + SAME_CALL
            links = [link(i) for i in sorted(items, key=lambda i: i["uid"])]
            if len(links) > 10:
                out.extend([head, "", "<details>", "<summary>Show them</summary>", "", *links, "", "</details>", ""])
            else:
                out.extend([head, "", *links, ""])
    bases = [(item, f"`{a}` on Steam, `{b}` on Game Pass") for item, diff in found["types"]
             for what, a, b in diff if what == "base class"]
    if bases:
        plugin_only = all(PLUGIN_TYPES[0] in note and PLUGIN_TYPES[1] in note for _, note in bases)
        out.extend(["## Another base class", "", *([SAME_BASE, ""] if plugin_only else []),
                    *(f"{link(item)}: {note}" for item, note in bases), ""])
    listed = [item for item, _ in bases]
    section("Another declaration", [item for item, _ in found["types"] if item not in listed])
    if not out:
        return None
    head = ["---", f"uid: {uid}", "title: Steam and Game Pass differences", "---", "",
            "# Steam and Game Pass differences", "",
            f"Generated from the two builds of {title} {version}. Nothing here is typed by hand.", ""]
    return "\n".join(head + out)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for name in ("steam", "gamepass", "diff-page", "title", "version", "uid"):
        p.add_argument(f"--{name}", required=True)
    args = p.parse_args(argv)
    steam, gamepass = Set(args.steam), Set(args.gamepass)
    a, b = steam.types(), gamepass.types()
    if not b:
        sys.exit(f"editions: the Game Pass set {args.gamepass} has no types")
    if len(a & b) < 0.9 * max(len(a), len(b)):
        sys.exit(f"editions: the two builds share only {len(a & b)} of {max(len(a), len(b))} types")
    found = merge(steam, gamepass)
    for name in steam.docs:
        steam.write(name)
    print(f"editions: {args.title}: {len(found['pairs'])} pairs, {len(found['same_uid'])} same-uid members and "
          f"{len(found['types'])} types that differ, {len(found['steam_members'])} Steam-only members, "
          f"{len(found['steam_types'])} Steam-only types, {len(found['gp_members'])} Game Pass-only members, "
          f"{len(found['gp_types'])} Game Pass-only types with {found['gp_type_members']} members")
    page = diff_page(found, args.title, args.version, args.uid)
    if page is None:
        if os.path.exists(args.diff_page):
            os.remove(args.diff_page)
    else:
        with open(args.diff_page, "w", encoding="utf-8", newline="\n") as f:
            f.write(page)


if __name__ == "__main__":
    main()
