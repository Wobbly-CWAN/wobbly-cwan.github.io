"""Reads a mod's docs/script-calls.md: the calls, events and fields it gives to WobblyScript packs.

The format is the one WobblyScript's own gate checks (WobblyScript.GateTests/ScriptCallsDoc.cs). This reader checks
structure only and never reads a type: everything after an entry's key is text to show. It is never stricter than
that gate, so a file the gate passes is a file this reads.

    parse(data, name) -> Doc, or raises Refused(name, line, rule, detail)
"""
import collections
import re

MARKS = ("host", "modded-only", "everyone-less", "everyone")  # lowest first
CORE = "core"
MAX_FIRST_LINE = 120
# Limits of this reader alone (the gate has none): a file over one of them is refused like any broken rule.
MAX_BYTES, MAX_ENTRIES, MAX_SECTIONS = 512 * 1024, 2000, 200

Doc = collections.namedtuple("Doc", "mod version sections")
Section = collections.namedtuple("Section", "module major intro entries line")
# kind: "call", "event" or "field". key: as a script writes it, "event <name>" for an event.
# shown: the heading as written. first: the one line under the list. text: the Markdown after that line.
Entry = collections.namedtuple("Entry", "kind key shown since works_for needs first text line")

NAME = r"[a-z_][a-z0-9_]*(?:[.:][a-z_][a-z0-9_]*)*"
KEY = re.compile(NAME + r"\Z")
TITLE = re.compile(r"# Script calls: (.*\S) (\S+)\s*\Z")
SECTION = re.compile(r"## ([a-z0-9_]+(?:\.[a-z0-9_]+)*) ([0-9]{1,6})\s*\Z")
THREE = re.compile(r"[0-9]{1,6}\.[0-9]{1,6}\.[0-9]{1,6}\Z")
FENCE = re.compile(r" {0,3}(`{3,}|~{3,})")
LIST = re.compile(r"- (since|works for|needs): (.*\S)\s*\Z")
ORDER = ("since", "works for", "needs")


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


def heading(text):
    """(kind, key) of an entry's heading, or (None, why)."""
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
    sections, fence, i = [], None, 1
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
            kind, key = heading(shown)
            if kind is None:
                refuse(i, *key)
            bare = key[6:] if kind == "event" else key
            if section["module"] != CORE and not bare.startswith(section["module"] + "."):
                refuse(i, "prefix", f"{key} doesn't start with {section['module']}.")
            if key in section["keys"]:
                refuse(i, "duplicate", f"{key} is there twice")
            count += 1
            if count > MAX_ENTRIES:
                refuse(i, "size", f"over {MAX_ENTRIES} entries")
            section["keys"].add(key)
            at, seen, values = i + 1, [], {}
            while at < len(lines) and lines[at].startswith("- "):
                item = LIST.match(lines[at])
                if not item:
                    refuse(at, "list-line", 'only "since", "works for" and "needs" lines go here')
                seen.append(item[1])
                values[item[1]] = item[2]
                at += 1
            if not THREE.match(values.get("since", "")):
                refuse(i, "since", '"- since: <major.minor.patch>" is required')
            if values.get("works for") not in MARKS:
                refuse(i, "mark", '"- works for:" is one of ' + ", ".join(MARKS))
            if seen != [n for n in ORDER if n in seen]:
                refuse(i, "list-order", "the order is since, works for, needs, each once")
            first = lines[at + 1].strip() if at + 1 < len(lines) and not lines[at].strip() else ""
            if not first or first.startswith(("#", "- ")) or FENCE.match(first):
                refuse(i, "description", "a blank line and one line of text follow the list")
            if len(first) > MAX_FIRST_LINE:
                refuse(at + 1, "description-long", f"{len(first)} characters, at most {MAX_FIRST_LINE}")
            entry = {"kind": kind, "key": key, "shown": shown, "since": values["since"],
                     "works_for": values["works for"], "needs": values.get("needs"), "first": first, "line": i + 1}
            i = at + 1
        else:
            body.append(line)
        i += 1
    close()
    return Doc(title[1], title[2], [Section(s["module"], s["major"], s["intro"], s["entries"], s["line"])
                                    for s in sections])


def anchors(doc):
    """{(section number, entry number): id}. A call or field is its key, an event is event-<name>; when a module
    has two majors in the file, the entries of every major but the highest get <id>@<major>."""
    newest = {}
    for s in doc.sections:
        newest[s.module] = max(newest.get(s.module, 0), s.major)
    out = {}
    for n, s in enumerate(doc.sections):
        for m, e in enumerate(s.entries):
            ident = "event-" + e.key[6:] if e.kind == "event" else e.key
            out[(n, m)] = ident if s.major == newest[s.module] else f"{ident}@{s.major}"
    return out


def section_anchor(section):
    return f"{section.module}-{section.major}"
