"""The Lua calls pages of the reference, from a parsed script-calls.md and a lua-builtins.md.

    files(doc, builtins, names, site, gone) -> {path under the set's folder: text}

"lua.md" is the overview: every page with its one line, every entry with its first line. "lua/<page>.md" is one
page per table of WobblyScript's own calls (log, player, ...) or per module of a mod, built like a C# class page:
a heading per kind, then per entry its name, what doesn't work without mods, the first line, the call as
written, its parameters and returns, and the rest of the text. "lua/lua-builtins.md" is Lua's own functions,
"lua/toc.yml" the set's list for mod-development/toc.yml.

A file of the second format can also have classes. Each has a page of its own, lua/<class key>.md, with what
belongs to it.

Anchors: a call or field is its key (#log.info, #player:teleport), an event #event-<name>, a class
#class-<key>, an entry of an older major <key>@<major>. Each is an id on the entry's own page and on its row of the
overview, so a link to either page with that fragment lands on it. #core-1 and #lua-builtins are on the overview.

A type is never checked. The parameter list is the heading's text cut at its top-level commas; when a piece
isn't "name: type" the list is left out and the heading is still shown as written. In a file of the second format,
a type's word that is a class or a table with a page links to it.
"""
import collections
import html
import re

import manual
import script_calls

GLOBALS, BUILTINS = "global-calls", "lua-builtins"
# The address of the hand-written page on updating a pack. WobblyScript's log names it.
ARTICLE = "from-1.1"
# The one line of each table of core. A table that isn't here gets no line, and files() says so in its notes.
CORE_PAGES = {
    GLOBALS: ("Global calls", "The calls you write with no table name in front."),
    "addons": ("addons", "Add-ons: parts of your pack that start once the pack has loaded."),
    "areas": ("areas", "Parts of the map that notice players and things."),
    "color": ("color", "Colours for players and texts."),
    "commands": ("commands", "Console commands your pack adds."),
    "events": ("events", "Hear when something happens in the game."),
    "log": ("log", "Lines in the game's log on the host's PC."),
    "modes": ("modes", "Game modes the host can switch on."),
    "notify": ("notify", "Messages on the players' screens."),
    "player": ("player", "One player: what you can read about them and do to them."),
    "players": ("players", "The players in the world."),
    "position": ("position", "A place in the world, and the direction it faces."),
    "settings": ("settings", "The host's values of the settings your pack declares."),
    "storage": ("storage", "Values your pack saves with the world."),
    "task": ("task", "Functions that can pause themselves."),
    "time": ("time", "The clock, and the game's own time."),
    "timer": ("timer", "Run a function later, or again and again."),
    "world": ("world", "The weather, the time of day and the things you spawn."),
}
# In the order a page shows them. A method is a call written with ":".
KINDS = (("field", "all-fields", "Fields"), ("function", "all-functions", "Functions"),
         ("method", "all-methods", "Methods"), ("event", "all-events", "Events"))
TABLE_FROM = 4  # a page with this many entries starts with a table of them
# Only what differs for players without mods gets a mark: "everyone" and "host" both mean there is no difference.
MARK_WORDS = {"everyone-less": "less without mods", "modded-only": "modkit-only"}
# The banner's text. "This" is "Setting this" when only setting a field differs.
BANNERS = {"modded-only": "{This} doesn't work for players who join without mods. They need ModdingToolkit on their own PC.",
           "everyone-less": "{This} shows less to players who join without mods. The text below says what is missing."}
CHEATS = '<span class="cwan-mark cwan-mark-cheats">Needs cheats</span>'
# What a page says that depends on the file's format. events: the line above the events ({on} is events.on). example:
# a line of code under each event ({name}, {args}). tables: lines of CORE_PAGES that differ. changes: (slug, title) of
# the page of calls with other names. None: the page goes without it.
Words = collections.namedtuple("Words", "events example tables changes")
WORDS = {1: Words("Give an event's name to {on}. Your function gets the parameters listed here.", None, {}, None),
         2: Words(None, None, {}, ("from-1.1", "Update a script pack from 1.1 to 1.2"))}
# In a type: a quoted word and "..." are never linked; a name can be.
TOKEN = re.compile(r'"[^"]*"|\.\.\.|(?<![A-Za-z0-9_])[a-z_][a-z0-9_]*(?:\.[a-z_][a-z0-9_]*)*')
# Words of script_calls.TYPE_WORDS that are never linked.
UNLINKED = ("part", "names")
# The ids of the page around the article (templates/cwan/layout/_master.tmpl and DocFX's own). A key can't be one.
FRAME_IDS = ("main", "search", "search-query", "search-results", "toc", "breadcrumb", "affix", "lua-builtins",
             "not-described-yet", "lua-calls", "who-a-call-works-for")
PAGE_TAGS = manual.BODY_TAGS | {"span", "dl", "dt", "dd", "figure", "figcaption", "img", "video", "source"}  # the last five: previews.py
ARG = re.compile(r"(\.\.\.|[A-Za-z_][A-Za-z0-9_]*)(\??): (\S.*)\Z", re.S)
# A sentence of a section's intro about a mark the pages don't show: "A call marked `host` changes nothing ...".
UNSHOWN = re.compile(r"A call marked `(?:host|everyone)` [^.`]*\.[ ]?")
SENTENCE = re.compile(r"(.+?[.!?])(?=\s|\Z)", re.S)

# slug: the file's name. name: the h1 and the list entry. n: the section's number in the file.
# entries: [(the entry's number in its section, Entry)], in the page's order. cls: the class's Entry on a class's
# page, else None.
Page = collections.namedtuple("Page", "slug name purpose n section old entries cls", defaults=(None,))
# What is only known where the pages are built. core_title: the heading of core's part on the overview.
# title: the overview's h1. uid: the overview's uid and the start of every other page's. players: the address of
# "what players without mods see", as the overview links it. why, asked: set when the kept copy is shown.
Site = collections.namedtuple("Site", "repo tag docs title core_title uid players why asked")


def esc(text):
    return manual.esc(text)


def plain_name(text):
    """A mod's name for a line of Markdown: nothing that Markdown or HTML reads."""
    return re.sub(r"[^A-Za-z0-9 ._-]", "", text)


def kind_of(entry):
    if entry.kind == "call":
        return "method" if ":" in entry.key else "function"
    return entry.kind


def table_of(entry, form):
    """The page of one of core's entries: the table or class its name starts with. form: the file's format; in the
    first one every event is on the page "events"."""
    if entry.kind == "event" and form == 1:
        return "events"
    parts = re.split(r"[.:]", script_calls.bare_key(entry), maxsplit=1)
    return parts[0] if len(parts) > 1 else GLOBALS


# An entry that is only in the list of old names: what table_of() reads of one.
Old = collections.namedtuple("Old", "kind key")


def gone_rows(doc, names, gone):
    """{table of an older version: [(old key, new form)]}, by table. A row whose key is an entry of the file or one
    of Lua's own functions is left out, and all of them when this format has no page for them."""
    if not WORDS[doc.format].changes:
        return {}
    taken = {e.key for s in doc.sections for e in s.entries} | set(names or ()) | set(FRAME_IDS)
    out = {}
    for key, new in gone:
        if key not in taken:
            kind = "event" if key.startswith("event ") else "call"
            out.setdefault(table_of(Old(kind, key), 1), []).append((key, new))
    return {table: out[table] for table in sorted(out)}


def first_sentence(text):
    lines = text.strip().split("\n\n")[0].split("\n") if text.strip() else [""]
    line = " ".join(x.strip() for x in lines)
    found = SENTENCE.match(line)
    return found[1] if found else line


def by_kind(entries):
    order = [k for k, _, _ in KINDS]
    return sorted(entries, key=lambda pair: order.index(kind_of(pair[1])))


def pages(doc):
    """Every page of a file: core's tables and classes (the global calls first, then by name), then each other
    section: its module's page and its classes' pages."""
    newest = {}
    for s in doc.sections:
        newest[s.module] = max(newest.get(s.module, 0), s.major)
    out = []
    for n, s in enumerate(doc.sections):
        old = s.major != newest[s.module]
        end, mark = (f"-{s.major}", f" (major {s.major})") if old else ("", "")
        found = script_calls.classes(s)
        if s.module == script_calls.CORE:
            tables = {}
            for m, e in enumerate(s.entries):
                if e.kind == "class":
                    tables.setdefault(e.key, [])
                else:
                    tables.setdefault(table_of(e, doc.format), []).append((m, e))
            for t in sorted(tables, key=lambda t: (t != GLOBALS, t)):
                name, purpose = CORE_PAGES.get(t, (t, ""))
                cls = found.get(t)
                purpose = cls.first if cls else WORDS[doc.format].tables.get(t, purpose)
                out.append(Page(t + end, name + mark, purpose, n, s, old, by_kind(tables[t]), cls))
        else:
            mine = {key: [] for key in found}
            rest = []
            for m, e in enumerate(s.entries):
                if e.kind != "class":
                    mine.get(script_calls.owner(script_calls.bare_key(e))[0], rest).append((m, e))
            out.append(Page(s.module + end, s.module + mark, first_sentence(s.intro), n, s, old, by_kind(rest)))
            out += [Page(key + end, key + mark, found[key].first, n, s, old, by_kind(entries), found[key])
                    for key, entries in mine.items()]
    return out


def check(doc, name="docs/script-calls.md"):
    """Raises script_calls.Refused when the file can't become pages: two pages of one name, or an id used twice."""
    ids = script_calls.anchors(doc)
    taken = collections.Counter(ids.values())
    taken.update(script_calls.section_anchor(s) for s in doc.sections)
    taken.update(FRAME_IDS)
    twice = sorted(i for i, count in taken.items() if count > 1)
    if twice:
        raise script_calls.Refused(name, 1, "page", f"an anchor the pages already use: {', '.join(twice)}")
    slugs = collections.Counter(p.slug for p in pages(doc))
    slugs[BUILTINS] += 1
    if WORDS[doc.format].changes:
        slugs[WORDS[doc.format].changes[0]] += 1
    twice = sorted(s for s, count in slugs.items() if count > 1)
    if twice:
        raise script_calls.Refused(name, 1, "page", f"two pages would be called {', '.join(twice)}")


# ---------------------------------------------------------------- the heading's text, cut for showing
def cut(text, at=","):
    """text cut at the commas, or at another sign, that are inside no bracket."""
    parts, depth, start = [], 0, 0
    for i, c in enumerate(text):
        if c in "({":
            depth += 1
        elif c in ")}":
            depth -= 1
        elif c == at and depth == 0:
            parts.append(text[start:i].strip())
            start = i + 1
    return parts + [text[start:].strip()]


def named(text):
    """[(name, can be left out, type)] of "a: x, b?: y", or None when a piece isn't written that way."""
    if not text.strip():
        return []
    found = [ARG.match(piece) for piece in cut(text)]
    return [(f[1], bool(f[2]), f[3]) for f in found] if all(found) else None


def shape(type_text):
    """The keys of a type written as one {...}, like named(); None for any other type."""
    if not (type_text.startswith("{") and script_calls.balanced(type_text)):
        return None
    depth = 0
    for i, c in enumerate(type_text):
        depth += (c == "{") - (c == "}")
        if depth == 0 and i < len(type_text) - 1:
            return None
    return named(type_text[1:-1]) or None


def signature(entry):
    """(parameters, returns): [(name, can be left out, type)] or None, and [type]."""
    shown = entry.shown[6:] if entry.kind == "event" else entry.shown
    if entry.kind == "field":
        return [], [shown.split(" -> ", 1)[1].strip()]
    start = shown.find("(")
    end = script_calls.closing(shown, start)
    after = shown[end + 1:]
    returns = [r for r in cut(after[4:])] if after.startswith(" -> ") else []
    return named(shown[start + 1:end]), ([] if not all(returns) else returns)


def choices(text):
    """The types of "x | y": text cut at the "|" inside no bracket."""
    return cut(text, "|")


# ---------------------------------------------------------------- type words that link
def links(doc, n, all_pages, ids):
    """{a type's word: (its page's slug, the address)} for the section number n. None in a file of the first
    format."""
    if doc.format == 1:
        return {}
    newest = {}
    for s in doc.sections:
        newest[s.module] = max(newest.get(s.module, 0), s.major)
    out = {p.slug: (p.slug, f"{p.slug}.md") for p in all_pages
           if p.section.module == script_calls.CORE and p.slug in script_calls.TYPE_WORDS and p.slug not in UNLINKED}
    # The classes of the newest majors, then this section's own over them.
    of_newest = [p for p in all_pages if p.cls and p.section.major == newest[p.section.module]]
    for p in of_newest + [p for p in all_pages if p.cls and p.n == n]:
        ident = ids[(p.n, p.section.entries.index(p.cls))]
        out[p.cls.key] = (p.slug, f"{p.slug}.md#{ident}")
    return out


def type_html(text, found, here):
    """A type as HTML, with a link on every known word that isn't the page here or a parameter's name."""
    if not found:
        return esc(text)
    out, done = [], 0
    for token in TOKEN.finditer(text):
        target = found.get(token[0])
        if not target or target[0] == here or text.startswith((":", "?:"), token.end()):
            continue
        out.append(f'{esc(text[done:token.start()])}<a href="{esc(target[1])}">{esc(token[0])}</a>')
        done = token.end()
    return "".join(out) + esc(text[done:])


def value_list(title, types, form, found, here):
    """The list of what a call returns, or of a field's type."""
    rows = []
    for r in types:
        nil = r.endswith("?") or (form == 2 and "nil" in choices(r))
        rows.append(f"<dt>{type_html(r, found, here)}</dt>\n<dd>{'May be nil.' if nil else ''}</dd>")
    return f'<h4 class="section">{title}</h4>\n<dl class="parameters">\n' + "\n".join(rows) + "\n</dl>\n"


def parameters_html(entry, form, found, here):
    """The Parameters and Returns lists of a call or an event. A field's line already says its type, so it gets a
    list only when that type has a link."""
    args, returns = signature(entry)
    if entry.kind == "field":
        linked = type_html(returns[0], found, here) != esc(returns[0])
        return value_list("Type", returns, form, found, here) if linked else ""
    out = []
    if args:
        rows = []
        for name, optional, type_text in args:
            keys = shape(type_text)
            notes = (["Any number of values."] if name == "..." else []) + (["You can leave it out."] if optional else [])
            said = " ".join(notes)
            if keys:
                said += (" " if said else "") + "A table with these keys:<ul>" + "".join(
                    f"<li><code>{esc(k)}</code> {type_html(t, found, here)}{' (you can leave it out)' if o else ''}</li>"
                    for k, o, t in keys) + "</ul>"
            shown = "table" if keys else type_html(type_text, found, here)
            rows.append(f"<dt><code>{esc(name)}</code> {shown}</dt>\n<dd>{said}</dd>")
        out.append('<h4 class="section">Parameters</h4>\n<dl class="parameters">\n' + "\n".join(rows) + "\n</dl>\n")
    if returns:
        out.append(value_list("Returns", returns, form, found, here))
    return "".join(out)


# ---------------------------------------------------------------- the parts of a page
def mark(word):
    return f'<span class="cwan-mark cwan-mark-{word}">{MARK_WORDS[word]}</span>' if word in MARK_WORDS else ""


def set_mark(entry):
    """The mark for setting a field, when it isn't the one for reading it."""
    return mark(entry.set_for) if entry.set_for != entry.works_for else ""


def banner(entry):
    """The box under an entry's facts line, when the entry isn't the same for players without mods."""
    said = [(entry.works_for, "This")] if mark(entry.works_for) else []
    if set_mark(entry):
        said.append((entry.set_for, "Setting this"))
    return "".join(f'<p class="cwan-nomods">{mark(word)} {esc(BANNERS[word].replace("{This}", this))}</p>\n'
                   for word, this in said)


def marks_html(entry):
    """The marks of an entry in a table or a list. A field has no cheats mark there: it is about setting it."""
    cheats = entry.cheats and entry.kind != "field"
    setting = f"Set: {set_mark(entry)}" if set_mark(entry) else ""
    return "".join(f" {m}" for m in (mark(entry.works_for), setting, CHEATS if cheats else "") if m)


def needs_words(needs, form):
    """"Needs a", "Needs a and b", "Needs a, b and c". A line of the first format is shown as it is written."""
    named = [esc(p) for p in (script_calls.permissions(needs) if form == 2 else [needs])]
    return "Needs " + " and ".join(filter(None, [", ".join(named[:-1]), named[-1]]))


def facts_line(entry, form):
    """The line above an entry: since when, what it needs. Who can't use it is in the banner."""
    since = f"Since {esc(entry.since)}"
    needs = [needs_words(entry.needs, form)] if entry.needs else []
    cheats = [CHEATS] if entry.cheats else []
    if form == 2 and entry.kind == "field":
        if not entry.set_for:
            said = ["Read only", since] + needs
        else:
            said = (["Read", f"Set: {CHEATS}"] if cheats else ["Read and set"]) + needs + [since]
    else:
        said = cheats + [since] + needs
    return " · ".join(said)


def short_name(entry, name):
    """name without the class in front, on the class's own page: .name, :move, lit."""
    cls = script_calls.owner(script_calls.bare_key(entry))[0]
    if entry.kind == "event":
        return script_calls.bare_key(entry)[len(cls) + 1:]
    return name[len(cls):]


def shown_name(entry):
    """An entry in a table or a list: a call with (), an event with the word, a field bare."""
    return entry.key + ("()" if entry.kind == "call" else "")


def writer(site, file, taken):
    owner, name = site.repo
    url = f"https://github.com/{owner}/{name}/blob/{site.tag}/{site.docs}/{file}"
    found = manual.Writer(manual.Context(manual.Repo(owner, name, site.docs, site.tag, url), {}, None))
    found.ids |= set(taken) | set(FRAME_IDS)
    return found


def text_html(w, markdown):
    return w.blocks(manual.parse(manual.prepare(markdown))) if markdown.strip() else ""


def inline_html(w, line):
    """One line of text. A line that Markdown reads as a list, a quote or a rule is shown as it was written."""
    found = text_html(w, line).strip()
    if found.startswith("<p>") and found.endswith("</p>") and found.count("<p>") == 1:
        return found[3:-4]
    return esc(line)


def table_html(w, page, ids):
    """The table at the top of a page with many entries; each name links to its entry below."""
    rows = []
    for m, entry in page.entries:
        name = short_name(entry, shown_name(entry)) if page.cls else shown_name(entry)
        rows.append(f'<tr><td><a href="#{esc(ids[(page.n, m)])}"><code>{esc(name)}</code></a>'
                    f'{marks_html(entry)}</td><td>{inline_html(w, entry.first)}</td></tr>')
    return ('<div class="mtable"><table class="cwan-calls"><thead class="visually-hidden"><tr><th>Name</th>'
            '<th>What it does</th></tr></thead><tbody>\n' + "\n".join(rows)
            + '\n</tbody></table></div>\n')


def list_html(w, page, ids):
    """A page's entries on the overview, like the list of classes on a C# namespace page. Each name is the
    entry's anchor and links to the same anchor on the entry's page. (Not a table: DocFX's script scrolls to the
    fragment again once its list is built, and that scroll misses an id inside a table by up to 120 px.)"""
    rows = []
    for m, entry in page.entries:
        ident = esc(ids[(page.n, m)])
        rows.append(f'<dt id="{ident}"><a href="lua/{esc(page.slug)}.md#{ident}"><code>{esc(shown_name(entry))}'
                    f'</code></a>{marks_html(entry)}</dt>\n<dd>{inline_html(w, entry.first)}</dd>')
    return '<dl class="jumplist cwan-jump">\n' + "\n".join(rows) + "\n</dl>\n"


def one_block(page_html):
    """The HTML as one Markdown HTML block: no empty line, and none inside a <pre>."""
    tags = {tag for tag, _ in manual.read_tags(page_html).tags}
    if tags - PAGE_TAGS:
        raise ValueError(f"tags outside the allow-list: {', '.join(sorted(tags - PAGE_TAGS))}")
    page_html = re.sub(r"<pre>.*?</pre>", lambda m: m[0].replace("\n", "&#10;"), page_html, flags=re.S)
    return re.sub(r"\n\s*\n", "\n", page_html).strip()


def front(uid, title):
    return f"---\nuid: {uid}\ntitle: \"{title}\"\n---\n\n"


def facts(pairs):
    return ('<div class="facts text-secondary">' + "".join(f"<dl><dt>{k}</dt><dd>{v}</dd></dl>" for k, v in pairs)
            + "</div>\n")


def part_of(page, site):
    """The "Part of" fact of a page: its section on the overview."""
    title = esc(site.core_title if page.section.module == script_calls.CORE else site.title)
    if page.old:
        title += f" (major {page.section.major})"
    return f'<a href="../lua.md#{esc(script_calls.section_anchor(page.section))}">{title}</a>'


def from_table(table, rows):
    """A table of older calls and what each is now, under an anchor of the table's name."""
    name = CORE_PAGES.get(table, (table, ""))[0]
    body = "\n".join(f"<tr><td><code>{esc(key)}</code></td><td>{esc(new)}</td></tr>" for key, new in rows)
    return (f'<h2 class="section" id="from-{esc(table)}">{esc(name)}</h2>\n<div class="mtable"><table class="cwan-calls">'
            f'<thead><tr><th>Before</th><th>Now</th></tr></thead><tbody>\n{body}\n</tbody></table></div>\n')


def changes_md(doc, rows, site):
    """The page of calls with other names."""
    slug, title = WORDS[doc.format].changes
    out = [facts([("Part of", f'<a href="../lua.md#other-names">{esc(site.title)}</a>'),
                  ("Version", f"{esc(doc.mod)} {esc(doc.version)}")]),
           "<p>These calls of older versions have other names now.</p>\n"]
    out += [from_table(table, mine) for table, mine in rows.items()]
    return (front(f"{site.uid}-{slug}", title) + f"# {title}\n\n"
            + f'<div class="cwan-lua">\n{one_block("".join(out))}\n</div>\n')


def other_names_html(doc, rows):
    """The list on the overview: each old anchor, so that a link to it lands on its answer."""
    slug = WORDS[doc.format].changes[0]
    out = []
    for table, mine in rows.items():
        for key, new in mine:
            ident = "event-" + key[6:] if key.startswith("event ") else key
            out.append(f'<dt id="{esc(ident)}"><a href="lua/{esc(slug)}.md#from-{esc(table)}"><code>{esc(key)}</code></a>'
                       f"</dt>\n<dd>{esc(new)}</dd>")
    return ('<h2 id="other-names">Calls that have another name now</h2>\n<dl class="jumplist cwan-jump">\n'
            + "\n".join(out) + "\n</dl>\n")


def class_id(page, ids):
    return ids[(page.n, page.section.entries.index(page.cls))]


def module_link(page):
    """The "Part of" fact of a mod's class: its module's page."""
    module, major = page.section.module, page.section.major
    end, mark_text = (f"-{major}", f" (major {major})") if page.old else ("", "")
    return f'<a href="{esc(module + end)}.md">{esc(module + mark_text)}</a>'


def page_md(doc, page, ids, site, found, rows, previews=None):
    """One table's, one module's or one class's page. found: links() of its section. rows: gone_rows()."""
    taken = {ids[(page.n, m)] for m, _ in page.entries} | {ident for _, ident, _ in KINDS}
    if page.cls:
        taken.add(class_id(page, ids))
    w = writer(site, "script-calls.md", taken)
    core = page.section.module == script_calls.CORE
    words = WORDS[doc.format]
    pairs = [("Part of", module_link(page) if page.cls and not core else part_of(page, site)),
             ("Version", f"{esc(doc.mod)} {esc(doc.version)}")]
    if page.cls:
        pairs.append(("Since", f'<span id="{esc(class_id(page, ids))}">{esc(page.cls.since)}</span>'))
    out = [facts(pairs)]
    if page.cls:
        out.append(f"<p>{inline_html(w, page.cls.first)}</p>\n{text_html(w, page.cls.text)}")
    elif core:
        if page.purpose:
            out.append(f"<p>{inline_html(w, page.purpose)}</p>\n")
    else:
        local = page.section.module.rsplit(".", 1)[-1]
        out.append(f'<p>Get it in your script with:</p>\n<div class="codewrapper"><pre><code>local {esc(local)} = '
                   f'use(&quot;{esc(page.section.module)}&quot;, {page.section.major})</code></pre></div>\n')
        out.append(text_html(w, UNSHOWN.sub("", page.section.intro)))
    if any(banner(e) or e.cheats for _, e in page.entries):
        out.append('<p class="cwan-facts"><a href="../lua.md#who-a-call-works-for">'
                   'What the marks on this page mean</a></p>\n')
    if len(page.entries) >= TABLE_FROM:
        out.append(table_html(w, page, ids))
    kinds = [kind_of(e) for _, e in page.entries]
    for kind, ident, title in KINDS:
        if kind not in kinds:
            continue
        out.append(f'<h2 class="section" id="{ident}">{title}</h2>\n')
        if kind == "event" and words.events:
            on = "<code>events.on</code>"
            if "events.on" in taken:
                on = f'<a href="#events.on">{on}</a>'
            out.append(f"<p>{words.events.replace('{on}', on)}</p>\n")
        for m, entry in page.entries:
            if kind_of(entry) != kind:
                continue
            name = script_calls.bare_key(entry)
            if page.cls:
                name = short_name(entry, name)
            example = ""
            if kind == "event" and words.example:
                args = signature(entry)[0]
                if args is not None:
                    line = words.example.replace("{name}", script_calls.bare_key(entry)).replace(
                        "{args}", ", ".join(a[0] for a in args))
                    example = f'<div class="codewrapper"><pre><code>{esc(line)}</code></pre></div>\n'
            out.append(f'<h3 id="{esc(ids[(page.n, m)])}"><code>{esc(name)}</code></h3>\n'
                       f'<div class="cwan-call">\n<p class="cwan-facts">{facts_line(entry, doc.format)}</p>\n{banner(entry)}'
                       f'<p>{inline_html(w, entry.first)}</p>\n'
                       f'<div class="codewrapper"><pre><code>{esc(entry.shown)}</code></pre></div>\n{example}'
                       f'{parameters_html(entry, doc.format, found, page.slug)}{text_html(w, entry.text)}'
                       f'{(previews or {}).get(ids[(page.n, m)], "")}</div>\n')
    if core and page.slug in rows:
        out.append(from_table(page.slug, rows[page.slug]))
    return (front(f"{site.uid}-{page.slug}", f"{page.name} (Lua)") + f"# {page.name}\n\n"
            + f'<div class="cwan-lua{" cwan-class" if page.cls else ""}">\n{one_block("".join(out))}\n</div>\n')


def legend(doc, site):
    mod = plain_name(doc.mod)
    field = "player field" if doc.format == 1 else "field"
    cheats = ("**Needs cheats** is about the world, not about mods: it works only while the host has cheats on.\n\n"
              if any(e.cheats for s in doc.sections for e in s.entries) else "")
    less = ("- **less without mods**: players who join without mods see less of it. The entry says what is missing.\n"
            if any("everyone-less" in (e.works_for, e.set_for) for s in doc.sections for e in s.entries) else "")
    return (f"Every call, event and {field} a script pack can use in {mod} {doc.version}, one page for "
            f"each table, then the parts of Lua itself that a pack has.\n\n"
            f"## Who a call works for\n\n"
            f"Scripts run only on the host's PC, even when the other players have mods. The players who join don't "
            f"need any mods. A mark shows what is different for a player without them:\n\n"
            f"- **modkit-only**: it doesn't work for players who join without mods. They need ModdingToolkit on "
            f"their own PC.\n"
            f"{less}\n{cheats}"
            f"[What players without mods see and can do]({site.players}) explains this in full.\n\n"
            f"In a call's line, `name?` is an argument you can leave out and `type?` is a value that may be nil. "
            f"\"Since\" is the {mod} version that added the entry.\n")


def names_html(found):
    """The names of Lua's own functions by table, each an anchor that links to its place on the built-ins page."""
    tables = {}
    for name in found:
        table, _, short = name.partition(".")
        tables.setdefault(table if short else "", []).append(name)
    rows = []
    for table in sorted(tables):
        links = ", ".join(f'<a id="{esc(n)}" href="lua/{BUILTINS}.md#{esc(n)}"><code>'
                          f'{esc(n.partition(".")[2] or n)}</code></a>' for n in tables[table])
        rows.append(f"<li><strong>{esc(table)}</strong>: {links}</li>" if table else f"<li>{links}</li>")
    return '<ul class="cwan-names">\n' + "\n".join(rows) + "\n</ul>\n" if rows else ""


def overview_md(doc, all_pages, ids, site, builtin_names, rows):
    taken = set(ids.values()) | {script_calls.section_anchor(s) for s in doc.sections}
    taken |= {f"page-{p.slug}" for p in all_pages} | set(builtin_names or ()) | {"all-modules"}
    w = writer(site, "script-calls.md", taken)
    out = []
    for n, section in enumerate(doc.sections):
        core = section.module == script_calls.CORE
        mine = [p for p in all_pages if p.n == n]
        if core:
            old = f" (major {section.major})" if mine and mine[0].old else ""
            out.append(f'<h2 id="{esc(script_calls.section_anchor(section))}">{esc(site.core_title)}{old}</h2>\n')
            out.append(text_html(w, down_a_level(down_a_level(UNSHOWN.sub("", section.intro)))))
        elif n == 0 or doc.sections[n - 1].module == script_calls.CORE:
            out.append('<h2 id="all-modules">Modules</h2>\n')
        for page in mine:
            # a module's heading is its section's anchor; core's section has its own heading above. A class's
            # anchor is on its heading, or inside it when the heading is a table's.
            inside = ""
            if core:
                ident = f"page-{page.slug}"
                if page.cls:
                    inside = f'<span id="{esc(class_id(page, ids))}"></span>'
            else:
                ident = class_id(page, ids) if page.cls else script_calls.section_anchor(section)
            name = esc(page.name) if page.slug.startswith(GLOBALS) else f"<code>{esc(page.name)}</code>"
            out.append(f'<h3 id="{esc(ident)}">{inside}<a href="lua/{esc(page.slug)}.md">{name}</a></h3>\n')
            if page.purpose:
                out.append(f"<p>{inline_html(w, page.purpose)}</p>\n")
            if page.entries:
                out.append(list_html(w, page, ids))
    if builtin_names is not None:
        out.append(f'<h2 id="lua-builtins">Lua\'s own functions</h2>\n'
                   f'<p>The parts of Lua a pack has, and what each one costs: '
                   f'<a href="lua/{BUILTINS}.md">Lua\'s own functions</a>.</p>\n' + names_html(builtin_names))
    if rows:
        out.append(other_names_html(doc, rows))
    late = (f"> [!NOTE]\n> This page shows {plain_name(doc.mod)} {doc.version}. The calls of {site.asked} aren't here "
            f"yet.\n\n"
            if site.why else "")
    return (front(site.uid, site.title) + f"# {site.title}\n\n{late}{legend(doc, site)}\n"
            + f'<div class="cwan-lua cwan-lua-all">\n{one_block("".join(out))}\n</div>\n')


# ---------------------------------------------------------------- Lua's own functions
def down_a_level(text):
    """Every heading outside a code fence one level deeper. A walk over the lines, as script_calls.parse does."""
    out, fence = [], None
    for line in text.split("\n"):
        if fence:
            t = line.strip()
            if len(t) >= len(fence) and set(t) == {fence[0]}:
                fence = None
        elif script_calls.FENCE.match(line):
            fence = script_calls.FENCE.match(line)[1]
        elif re.match(r"#{1,5}[ \t]", line):
            line = "#" + line
        out.append(line)
    return "\n".join(out)


def without_first_heading(text):
    if not re.match(r"\s*# ", text):
        raise ValueError("lua-builtins.md doesn't start with a heading")
    return text.lstrip().split("\n", 1)[1]


BLOCK = re.compile(r"<h([1-6])\b[^>]*>(?:(?!</h\1>).)*</h\1>|<tr>\s*<t[dh][^>]*>(?:(?!</tr>).)*</tr>"
                   r"|<p>(?:(?!</p>).)*</p>|<pre\b[^>]*>(?:(?!</pre>).)*</pre>", re.S)


def anchor(page, names):
    """(page with an anchor per name, the names with no place in it)."""
    places = []  # (where an anchor goes, kind, the code there, the heading above it)
    section = ""
    for block in BLOCK.finditer(page):
        text = html.unescape(re.sub(r"<[^>]+>", "", block[0]))
        if block[1]:
            section = text.strip().lower()
        elif block[0].startswith("<pre"):
            places.append((block.start(), "example", [text], section))
        else:
            start = re.match(r"<tr>\s*<t[dh][^>]*>|<p>", block[0]).end()
            spans = [html.unescape(c) for c in re.findall(r"<code>([^<]*)</code>", block[0])]
            kind = "all" if block[0].startswith("<p>") and text.lstrip().startswith("All functions") else "text"
            places.append((block.start() + start, kind, spans, section))
    added, missing = {}, []
    for name in names:
        if f'id="{name}"' in page:  # a heading of the same name is the anchor
            continue
        module, _, short = name.partition(".")
        full = re.compile(rf"(?<![\w.]){re.escape(name)}(?![\w])")
        bare = re.compile(rf"(?<![\w.:]){re.escape(short)}(?![\w])") if short else None

        def first(test):
            return next((at for at, kind, code, under in places if test(kind, code, under)), None)

        at = first(lambda kind, code, under: kind != "example" and any(full.search(c) for c in code))
        if at is None and bare:
            # lua-builtins.md names a table in a heading and writes its functions without it
            at = first(lambda kind, code, under: kind != "example" and under == module
                       and any(bare.search(c) for c in code))
        if at is None and bare:
            at = first(lambda kind, code, under: kind == "all" and under == module)
        if at is None:
            at = first(lambda kind, code, under: kind == "example" and full.search(code[0]))
        if at is None:
            missing.append(name)
        else:
            added.setdefault(at, []).append(name)
    for at in sorted(added, reverse=True):
        page = page[:at] + "".join(f'<a id="{esc(n)}"></a>' for n in added[at]) + page[at:]
    if missing:
        rows = "".join(f'<li><a id="{esc(n)}"></a><code>{esc(n)}</code></li>' for n in missing)
        page += f'<h2 id="not-described-yet">Not described yet</h2>\n<ul>{rows}</ul>\n'
    return page, missing


def builtins_md(doc, text, names, site):
    """(the page of Lua's own functions, the names that have an anchor on it, the names it doesn't describe)."""
    w = writer(site, "lua-builtins.md", names)
    body = w.blocks(manual.parse(manual.prepare(without_first_heading(text))))
    body, missing = anchor(body, names)
    head = facts([("Part of", f'<a href="../lua.md#lua-builtins">{esc(site.title)}</a>'),
                  ("Version", f"{esc(doc.mod)} {esc(doc.version)}")])
    return (front(f"{site.uid}-builtins", "Lua's own functions") + "# Lua's own functions\n\n"
            + f'<div class="cwan-lua">\n{one_block(head + body)}\n</div>\n'), names, missing


def article_md(doc, article, rows, site):
    """The hand-written page on updating a pack (data/lua/), in place of the list of other names. It is Markdown of
    this site, so DocFX reads it as it is. With rows, they follow under a heading of their own."""
    slug, title = article_of(article)
    out = front(f"{site.uid}-{slug}", title) + article.strip() + "\n"
    if rows:
        tables = "".join(from_table(table, mine) for table, mine in rows.items())
        out += f'\n## Every old name\n\n<div class="cwan-lua">\n{one_block(tables)}\n</div>\n'
    return out


def article_of(article):
    """(slug, title) of the hand-written page: its title is its first heading."""
    found = re.match(r"\s*# (.+)", article)
    if not found:
        raise ValueError("the page on updating a pack doesn't start with a heading")
    return ARTICLE, found[1].strip()


def toc_yml(all_pages, with_builtins, changes=None):
    rows = ["### YamlMime:TableOfContent", "items:"]
    for page in sorted(all_pages, key=lambda p: p.old):  # the pages of an older major come last
        rows += [f'- name: "{page.name}"', f"  href: {page.slug}.md"]
    if changes:
        rows += [f'- name: "{changes[1]}"', f"  href: {changes[0]}.md"]
    if with_builtins:
        rows += ["- name: \"Lua's own functions\"", f"  href: {BUILTINS}.md"]
    return "\n".join(rows) + "\n"


def files(doc, builtins, names, site, gone=(), previews=None, article=None):
    """({path: text}, [notes for the build's log]). builtins and names are None for a mod without Lua of its own:
    names are the dotted names of Lua's own functions that aren't entries of doc. gone: [(old key, new form)], the
    calls of older versions that have other names now."""
    check(doc)
    ids = script_calls.anchors(doc)
    all_pages = pages(doc)
    out, notes = {}, []
    found = [links(doc, n, all_pages, ids) for n in range(len(doc.sections))]
    rows = gone_rows(doc, names, gone)
    for page in all_pages:
        out[f"lua/{page.slug}.md"] = page_md(doc, page, ids, site, found[page.n], {} if page.old else rows,
                                               previews)
        if page.section.module == script_calls.CORE and not page.purpose:
            notes.append(f"no line in CORE_PAGES for the table {page.slug}")
        for m, entry in page.entries:
            if entry.kind != "field" and signature(entry)[0] is None:
                notes.append(f"{entry.key}: the parameters can't be listed, the heading is shown as written")
    listed = None
    if builtins is not None:
        out[f"lua/{BUILTINS}.md"], listed, missing = builtins_md(doc, builtins, names, site)
        if missing:
            notes.append(f"{len(missing)} not described: {', '.join(missing)}")
    out["lua.md"] = overview_md(doc, all_pages, ids, site, listed, rows)
    changes = WORDS[doc.format].changes if rows else None
    if article:
        changes = article_of(article)
        out[f"lua/{changes[0]}.md"] = article_md(doc, article, rows, site)
    elif changes:
        out[f"lua/{changes[0]}.md"] = changes_md(doc, rows, site)
    out["lua/toc.yml"] = toc_yml(all_pages, builtins is not None, changes)
    return out, notes
