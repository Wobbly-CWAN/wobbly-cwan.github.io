"""Reads a mod's docs/script-calls.md: the calls, events and fields it gives to WobblyScript packs.

The format is the one WobblyScript's own gate checks (WobblyScript.GateTests/ScriptCallsDoc.cs). This reader checks
structure only and never reads a type: everything after an entry's key is text to show. It is never stricter than
that gate, so a file the gate passes is a file this reads (one thing is asked here that the gate doesn't ask: in
format 2, several permissions on a "needs" line are written "a, b"). The one type it looks at is a field's whole type, to see
whether the field is a part (parts()).

Two formats. A file whose line 3 is "Format: 2" may have classes, "set" and "cheats" lines; one without a Format line
is read by the older rules, which have none of these.

    parse(data, name) -> Doc, or raises Refused(name, line, rule, detail)
"""
import collections
import re

MARKS = ("host", "modded-only", "everyone-less", "everyone")  # lowest first
# Format 2 only: another word for a mark. Entries carry the mark, never the other word.
ALSO = {"modkit-only": "modded-only"}
CORE = "core"
MAX_FIRST_LINE = 120
# Limits of this reader alone (the gate has none): a file over one of them is refused like any broken rule.
MAX_BYTES, MAX_ENTRIES, MAX_SECTIONS = 512 * 1024, 2000, 200

Doc = collections.namedtuple("Doc", "mod version sections format", defaults=(1,))
Section = collections.namedtuple("Section", "module major intro entries line")
# kind: "call", "event", "field" or "class". key: as a script writes it, "event <name>" for an event, the bare key for
# a class. shown: the heading as written. works_for: None for a class. first: the one line under the list. text: the
# Markdown after that line. set_for: who setting a field works for, None when it is read-only. cheats: needs cheats on.
Entry = collections.namedtuple("Entry", "kind key shown since works_for needs first text line set_for cheats",
                               defaults=(None, False))

NAME = r"[a-z_][a-z0-9_]*(?:[.:][a-z_][a-z0-9_]*)*"
KEY = re.compile(NAME + r"\Z")
TITLE = re.compile(r"# Script calls: (.*\S) (\S+)\s*\Z")
SECTION = re.compile(r"## ([a-z0-9_]+(?:\.[a-z0-9_]+)*) ([0-9]{1,6})\s*\Z")
THREE = re.compile(r"[0-9]{1,6}\.[0-9]{1,6}\.[0-9]{1,6}\Z")
FENCE = re.compile(r" {0,3}(`{3,}|~{3,})")
FORMAT = re.compile(r"Format: ([0-9]{1,6})\s*\Z")
LIKE_FORMAT = re.compile(r"\s*format\b", re.I)
# By format: the lines of an entry's list, in their order.
ORDERS = {1: ("since", "works for", "needs"), 2: ("since", "works for", "set", "needs", "cheats")}
LISTS = {n: re.compile(rf"- ({'|'.join(order)}): (.*\S)\s*\Z") for n, order in ORDERS.items()}
CLASS = re.compile(r"class ([a-z_][a-z0-9_]*(?:\.[a-z_][a-z0-9_]*)*)\Z")
# Types that are written as one word: no class has one of these as its last name.
TYPE_WORDS = {"nil", "boolean", "number", "string", "table", "any", "function", "position", "color", "task", "part",
              "names"}


class Refused(Exception):
    """One broken rule. str() is "<file>:<line>: <rule>: <detail>"."""

    def __init__(self, name, line, rule, detail):
        super().__init__(f"{name}:{line}: {rule}: {detail}")
        self.name, self.line, self.rule, self.detail = name, line, rule, detail


def balanced(text):
    stack = []
    for c in text:
        if c in "({":
            stack.append(c)
        elif c in ")}":
            if not stack or stack.pop() != "({"[")}".index(c)]:
                return False
    return not stack


def closing(text, start):
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "(":
            depth += 1
        elif text[i] == ")":
            depth -= 1
            if depth == 0:
                return i
    return len(text) - 1


def heading(text, form):
    """(kind, key) of an entry's heading, or (None, why)."""
    if form >= 2 and text.startswith("class "):
        found = CLASS.match(text)
        if not found:
            return None, ("heading", 'not "class <key>", with nothing after the key')
        return "class", found[1]
    if not balanced(text):
        return None, ("brackets", "unbalanced () or {}")
    event = text.startswith("event ")
    rest = text[6:] if event else text
    start, arrow = rest.find("("), rest.find(" -> ")
    if start >= 0 and (arrow < 0 or start < arrow):
        name, after = rest[:start], rest[closing(rest, start) + 1:]
        if after and (event or not after.startswith(" -> ")):
            return None, ("heading", 'after the brackets comes " -> <returns>", and nothing for an event')
        kind = "event" if event else "call"
    elif event or arrow < 0:
        return None, ("heading", "not a call, an event or a field: a call has (), a field has -> <type>")
    else:
        name, kind = rest[:arrow], "field"
    if not KEY.match(name):
        return None, ("heading", f'"{name}" isn\'t a name')
    return kind, ("event " + name if event else name)


def permissions(needs):
    """The permissions of a "needs" line of format 2: "a.b, c.d" -> ["a.b", "c.d"]."""
    return needs.split(", ")


def owner(key):
    """(what an entry belongs to, its own name): ("player", "teleport"). ("", key) for a name with nothing in front."""
    at = max(key.rfind("."), key.rfind(":"))
    return (key[:at], key[at + 1:]) if at >= 0 else ("", key)


def bare_key(entry):
    return entry.key[6:] if entry.kind == "event" else entry.key


def classes(section):
    return {e.key: e for e in section.entries if e.kind == "class"}


def parts(section):
    """{a class's key: {a part's name: the part's key}}. A part is a field of a mod's class that has the name of its
    class, with "?": test.thing.item.light -> test.thing.light? Any other field is an ordinary one. Core has no parts."""
    found, out = classes(section), {}
    if section.module == CORE:
        return out
    for e in section.entries:
        belongs, short = owner(e.key)
        part = f"{section.module}.{short}"
        if e.kind == "field" and belongs in found and part in found \
                and e.shown.split(" -> ", 1)[1].strip() == part + "?":
            out.setdefault(belongs, {})[short] = part
    return out


def check_members(sections):
    """The first broken rule about classes and members, as (line, rule, detail), or None. Format 2 only."""
    modules = {s.module for s in sections}
    for s in sections:
        found, core, had = classes(s), s.module == CORE, set()
        for e in s.entries:
            belongs, short = owner(bare_key(e))
            if e.kind == "class":
                if belongs != ("" if core else s.module):
                    return e.line, "class", f"{e.key}: a class is {'one name' if core else 'the module and one name'}"
                if short in TYPE_WORDS:
                    return e.line, "class", f"{short} is a type's name"
                if e.key in modules - {CORE}:
                    return e.line, "class", f"{e.key} is a module too"
            elif e.kind == "call" and ":" in e.key and belongs not in found and not (core and belongs in TYPE_WORDS):
                return e.line, "member", f"no class {belongs} for {e.key}"
            elif e.kind == "call" and ":" not in e.key and belongs in found:
                return e.line, "member", f"{e.key}: a class's call is written with a colon"
            elif core and e.kind == "event" and not belongs:
                return e.line, "member", f"{e.key}: an event of core has a dot in its name"
            elif not core and belongs != s.module and belongs not in found:
                return e.line, "member", f"{belongs} is no module and no class of this section"
            # Each name once on a class, and once in a mod's module. Not in core: a library's function and its
            # value's method may share a name (clock.x, clock:x).
            if belongs in found or belongs == s.module:
                if (belongs, short) in had:
                    return e.line, "member", f"{belongs} has {short} twice"
                had.add((belongs, short))
    return None


def parse(data, name="docs/script-calls.md"):
    def refuse(index, rule, detail):
        raise Refused(name, index + 1, rule, detail)

    if len(data) > MAX_BYTES or (isinstance(data, str) and len(data.encode("utf-8", "replace")) > MAX_BYTES):
        refuse(0, "size", f"over {MAX_BYTES // 1024} KB")
    text = data.decode("utf-8", errors="replace") if isinstance(data, bytes) else data
    lines = text.lstrip("\ufeff").replace("\r", "").split("\n")

    title = TITLE.match(lines[0])
    if not title or not THREE.match(title[2]):
        refuse(0, "title", 'not "# Script calls: <mod name> <major.minor.patch>"')
    sections, fence, i, form = [], None, 1, 1
    had, count = set(), 0  # (module, major) of every section; entries so far
    section = entry = None  # the open ones, as dicts
    body = []

    def close():
        nonlocal entry
        kept = "\n".join(body).strip("\n")
        if entry:
            section["entries"].append(Entry(text=kept, **entry))
        elif section and not section["entries"]:
            section["intro"] = kept
        entry = None
        body.clear()

    while i < len(lines):
        line = lines[i]
        if fence:
            t = line.strip()
            if len(t) >= len(fence) and set(t) == {fence[0]}:
                fence = None
            body.append(line)
        elif FENCE.match(line):
            fence = FENCE.match(line)[1]
            body.append(line)
        elif section is None and LIKE_FORMAT.match(line):
            found = FORMAT.match(line)
            if i != 2 or not found or int(found[1]) != 2:
                refuse(i, "format", 'not "Format: 2" on line 3; a file of the older format has no such line')
            form = 2
        elif line.startswith("# "):
            refuse(i, "second-title", 'only line 1 starts with "# "')
        elif line.startswith("## "):
            close()
            found = SECTION.match(line)
            if not found:
                refuse(i, "section-heading", 'not "## <module> <major>"')
            if (found[1], int(found[2])) in had:
                refuse(i, "duplicate", f"section {found[1]} {int(found[2])} is there twice")
            if len(sections) >= MAX_SECTIONS:
                refuse(i, "size", f"over {MAX_SECTIONS} sections")
            had.add((found[1], int(found[2])))
            section = {"module": found[1], "major": int(found[2]), "intro": "", "entries": [], "keys": set(),
                       "line": i + 1}
            sections.append(section)
        elif line.startswith("### "):
            close()
            if section is None:
                refuse(i, "section-heading", "an entry before any section")
            shown = line[4:].strip()
            kind, key = heading(shown, form)
            if kind is None:
                refuse(i, *key)
            bare = key[6:] if kind == "event" else key
            if section["module"] != CORE and not bare.startswith(section["module"] + "."):
                refuse(i, "prefix", f"{key} doesn't start with {section['module']}.")
            slot = "class " + key if kind == "class" else key
            if slot in section["keys"]:
                refuse(i, "duplicate", f"{slot} is there twice")
            count += 1
            if count > MAX_ENTRIES:
                refuse(i, "size", f"over {MAX_ENTRIES} entries")
            section["keys"].add(slot)
            at, seen, values = i + 1, [], {}
            while at < len(lines) and lines[at].startswith("- "):
                item = LISTS[form].match(lines[at])
                if not item:
                    refuse(at, "list-line", 'only these lines go here: ' + ", ".join(ORDERS[form]))
                seen.append(item[1])
                values[item[1]] = ALSO.get(item[2], item[2]) \
                    if form >= 2 and item[1] in ("works for", "set") else item[2]
                at += 1
            if not THREE.match(values.get("since", "")):
                refuse(i, "since", '"- since: <major.minor.patch>" is required')
            if kind == "class" and seen != ["since"]:
                refuse(i, "list-line", 'a class has one "since" line and no other')
            if kind != "class" and values.get("works for") not in MARKS:
                refuse(i, "mark", '"- works for:" is one of ' + ", ".join(MARKS))
            if seen != [n for n in ORDERS[form] if n in seen]:
                refuse(i, "list-order", f"the order is {', '.join(ORDERS[form])}, each once")
            if "set" in values and (kind != "field" or values["set"] not in MARKS):
                refuse(i, "set", '"- set:" goes on a field and is one of ' + ", ".join(MARKS))
            if values.get("cheats", "on") != "on":
                refuse(i, "cheats", '"- cheats:" is on, or the line isn\'t there')
            if kind == "field" and "cheats" in values and "set" not in values:
                refuse(i, "cheats", 'on a field "- cheats:" is about setting it, so it needs a "- set:" line')
            if form >= 2 and "needs" in values:
                named = permissions(values["needs"])
                if len(set(named)) != len(named) or not all(re.fullmatch(r"[^\s,]+", p) for p in named):
                    refuse(i, "needs", '"- needs:" is a permission, or several with ", " between them, each once')
            first = lines[at + 1].strip() if at + 1 < len(lines) and not lines[at].strip() else ""
            if not first or first.startswith(("#", "- ")) or FENCE.match(first):
                refuse(i, "description", "a blank line and one line of text follow the list")
            if len(first) > MAX_FIRST_LINE:
                refuse(at + 1, "description-long", f"{len(first)} characters, at most {MAX_FIRST_LINE}")
            entry = {"kind": kind, "key": key, "shown": shown, "since": values["since"],
                     "works_for": values.get("works for"), "needs": values.get("needs"), "first": first, "line": i + 1,
                     "set_for": values.get("set"), "cheats": "cheats" in values}
            i = at + 1
        else:
            body.append(line)
        i += 1
    close()
    made = [Section(s["module"], s["major"], s["intro"], s["entries"], s["line"]) for s in sections]
    broken = check_members(made) if form >= 2 else None
    if broken:
        refuse(broken[0] - 1, broken[1], broken[2])
    return Doc(title[1], title[2], made, form)


def anchors(doc):
    """{(section number, entry number): id}. A call or field is its key, an event is event-<name>; when a module
    has two majors in the file, the entries of every major but the highest get <id>@<major>."""
    newest = {}
    for s in doc.sections:
        newest[s.module] = max(newest.get(s.module, 0), s.major)
    out = {}
    for n, s in enumerate(doc.sections):
        for m, e in enumerate(s.entries):
            ident = {"event": "event-" + e.key[6:], "class": "class-" + e.key}.get(e.kind, e.key)
            out[(n, m)] = ident if s.major == newest[s.module] else f"{ident}@{s.major}"
    return out


def section_anchor(section):
    return f"{section.module}-{section.major}"
