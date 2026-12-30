"""The Lua calls pages of the reference, from a parsed script-calls.md and a lua-builtins.md.

    files(doc, builtins, names, site) -> {path under the set's folder: text}

"lua.md" is the overview: every page with its one line, every entry with its first line. "lua/<page>.md" is one
page per table of WobblyScript's own calls (log, player, ...) or per module of a mod, built like a C# class page:
a heading per kind, then per entry its name, who it works for, the first line, the call as written, its
parameters and returns, and the rest of the text. "lua/lua-builtins.md" is Lua's own functions, "lua/toc.yml" the
set's list for mod-development/toc.yml.

Anchors: a call or field is its key (#log.info, #player:teleport), an event #event-<name>, an entry of an older
major <key>@<major>. Each is an id on the entry's own page and on its row of the overview, so a link to either
page with that fragment lands on it. #core-1 and #lua-builtins are on the overview.

Nothing here reads a type. The parameter list is the heading's text cut at its top-level commas; when a piece
isn't "name: type" the list is left out and the heading is still shown as written.
"""
import collections
import html
import re

import manual
import script_calls

GLOBALS, BUILTINS = "global-calls", "lua-builtins"
# The one line of each table of core. A table that isn't here gets no line, and files() says so in its notes.
CORE_PAGES = {
    GLOBALS: ("Global calls", "The calls you write with no table name in front."),
    "addons": ("addons", "Add-ons: parts of your pack that start once the pack has loaded."),
    "commands": ("commands", "Console commands your pack adds."),
    "events": ("events", "Hear when something happens in the game."),
    "log": ("log", "Lines in the game's log on the host's PC."),
    "modes": ("modes", "Game modes the host can switch on."),
    "notify": ("notify", "Messages on the players' screens."),
    "player": ("player", "One player: what you can read about them and do to them."),
    "players": ("players", "The players in the world."),
    "settings": ("settings", "The host's values of the settings your pack declares."),
    "task": ("task", "Functions that can pause themselves."),
    "time": ("time", "The clock, and the game's own time."),
    "timer": ("timer", "Run a function later, or again and again."),
}
# In the order a page shows them. A method is a call written with ":".
KINDS = (("field", "all-fields", "Fields"), ("function", "all-functions", "Functions"),
         ("method", "all-methods", "Methods"), ("event", "all-events", "Events"))
TABLE_FROM = 4  # a page with this many entries starts with a table of them
MARK_WORDS = {"everyone": "Everyone", "everyone-less": "Everyone, less", "modded-only": "Modded only", "host": "Host"}
# The ids of the page around the article (templates/cwan/layout/_master.tmpl and DocFX's own). A key can't be one.
FRAME_IDS = ("main", "search", "search-query", "search-results", "toc", "breadcrumb", "affix", "lua-builtins",
             "not-described-yet", "lua-calls", "who-a-call-works-for")
PAGE_TAGS = manual.BODY_TAGS | {"span", "dl", "dt", "dd"}
ARG = re.compile(r"(\.\.\.|[A-Za-z_][A-Za-z0-9_]*)(\??): (\S.*)\Z", re.S)
SENTENCE = re.compile(r"(.+?[.!?])(?=\s|\Z)", re.S)

# slug: the file's name. name: the h1 and the list entry. n: the section's number in the file.
# entries: [(the entry's number in its section, Entry)], in the page's order.
Page = collections.namedtuple("Page", "slug name purpose n section old entries")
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


def table_of(entry):
    """The page of one of core's entries: the table its name starts with."""
    if entry.kind == "event":
        return "events"
    parts = re.split(r"[.:]", entry.key, maxsplit=1)
    return parts[0] if len(parts) > 1 else GLOBALS


def first_sentence(text):
    lines = text.strip().split("\n\n")[0].split("\n") if text.strip() else [""]
    line = " ".join(x.strip() for x in lines)
    found = SENTENCE.match(line)
    return found[1] if found else line


def by_kind(entries):
    order = [k for k, _, _ in KINDS]
    return sorted(entries, key=lambda pair: order.index(kind_of(pair[1])))


def pages(doc):
    """Every page of a file: core's tables (the global calls first, then by name), then each other section."""
    newest = {}
    for s in doc.sections:
        newest[s.module] = max(newest.get(s.module, 0), s.major)
    out = []
    for n, s in enumerate(doc.sections):
        old = s.major != newest[s.module]
        end, mark = (f"-{s.major}", f" (major {s.major})") if old else ("", "")
        if s.module == script_calls.CORE:
            tables = {}
            for m, e in enumerate(s.entries):
                tables.setdefault(table_of(e), []).append((m, e))
            for t in sorted(tables, key=lambda t: (t != GLOBALS, t)):
                name, purpose = CORE_PAGES.get(t, (t, ""))
                out.append(Page(t + end, name + mark, purpose, n, s, old, by_kind(tables[t])))
        else:
            out.append(Page(s.module + end, s.module + mark, first_sentence(s.intro), n, s, old,
                            by_kind(list(enumerate(s.entries)))))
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
    twice = sorted(s for s, count in slugs.items() if count > 1)
    if twice:
        raise script_calls.Refused(name, 1, "page", f"two pages would be called {', '.join(twice)}")


# ---------------------------------------------------------------- the heading's text, cut for showing
def cut(text):
    """text cut at the commas that are inside no bracket."""
    parts, depth, start = [], 0, 0
    for i, c in enumerate(text):
        if c in "({":
            depth += 1
        elif c in ")}":
            depth -= 1
        elif c == "," and depth == 0:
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


def parameters_html(entry):
    """The Parameters and Returns lists of a call or an event. A field's line already says its type."""
    if entry.kind == "field":
        return ""
    args, returns = signature(entry)
    out = []
    if args:
        rows = []
        for name, optional, type_text in args:
            keys = shape(type_text)
            notes = (["Any number of values."] if name == "..." else []) + (["You can leave it out."] if optional else [])
            said = " ".join(notes)
            if keys:
                said += (" " if said else "") + "A table with these keys:<ul>" + "".join(
                    f"<li><code>{esc(k)}</code> {esc(t)}{' (you can leave it out)' if o else ''}</li>"
                    for k, o, t in keys) + "</ul>"
            rows.append(f"<dt><code>{esc(name)}</code> {'table' if keys else esc(type_text)}</dt>\n<dd>{said}</dd>")
        out.append('<h4 class="section">Parameters</h4>\n<dl class="parameters">\n' + "\n".join(rows) + "\n</dl>\n")
    if returns:
        rows = [f"<dt>{esc(r)}</dt>\n<dd>{'May be nil.' if r.endswith('?') else ''}</dd>" for r in returns]
        out.append('<h4 class="section">Returns</h4>\n<dl class="parameters">\n' + "\n".join(rows) + "\n</dl>\n")
    return "".join(out)


# ---------------------------------------------------------------- the parts of a page
def mark(word):
    return f'<span class="cwan-mark cwan-mark-{word}">{MARK_WORDS[word]}</span>'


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
        rows.append(f'<tr><td><a href="#{esc(ids[(page.n, m)])}"><code>{esc(shown_name(entry))}</code></a></td>'
                    f'<td>{mark(entry.works_for)}</td><td>{inline_html(w, entry.first)}</td></tr>')
    return ('<div class="mtable"><table class="cwan-calls"><thead class="visually-hidden"><tr><th>Name</th>'
            '<th>Works for</th><th>What it does</th></tr></thead><tbody>\n' + "\n".join(rows)
            + '\n</tbody></table></div>\n')


def list_html(w, page, ids):
    """A page's entries on the overview, like the list of classes on a C# namespace page. Each name is the
    entry's anchor and links to the same anchor on the entry's page. (Not a table: DocFX's script scrolls to the
    fragment again once its list is built, and that scroll misses an id inside a table by up to 120 px.)"""
    rows = []
    for m, entry in page.entries:
        ident = esc(ids[(page.n, m)])
        rows.append(f'<dt id="{ident}"><a href="lua/{esc(page.slug)}.md#{ident}"><code>{esc(shown_name(entry))}'
                    f'</code></a> {mark(entry.works_for)}</dt>\n<dd>{inline_html(w, entry.first)}</dd>')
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


def page_md(doc, page, ids, site):
    """One table's or one module's page."""
    taken = {ids[(page.n, m)] for m, _ in page.entries} | {ident for _, ident, _ in KINDS}
    w = writer(site, "script-calls.md", taken)
    core = page.section.module == script_calls.CORE
    out = [facts([("Part of", part_of(page, site)), ("Version", f"{esc(doc.mod)} {esc(doc.version)}")])]
    if core:
        if page.purpose:
            out.append(f"<p>{inline_html(w, page.purpose)}</p>\n")
    else:
        local = page.section.module.rsplit(".", 1)[-1]
        out.append(f'<p>Get it in your script with:</p>\n<div class="codewrapper"><pre><code>local {esc(local)} = '
                   f'use(&quot;{esc(page.section.module)}&quot;, {page.section.major})</code></pre></div>\n')
        out.append(text_html(w, page.section.intro))
    out.append('<p class="cwan-facts">The mark on each entry says who it works for. '
               '<a href="../lua.md#who-a-call-works-for">What the marks mean</a>.</p>\n')
    if len(page.entries) >= TABLE_FROM:
        out.append(table_html(w, page, ids))
    kinds = [kind_of(e) for _, e in page.entries]
    for kind, ident, title in KINDS:
        if kind not in kinds:
            continue
        out.append(f'<h2 class="section" id="{ident}">{title}</h2>\n')
        if kind == "event":
            on = "<code>events.on</code>"
            if "events.on" in taken:
                on = f'<a href="#events.on">{on}</a>'
            out.append(f"<p>Give an event's name to {on}. Your function gets the parameters listed here.</p>\n")
        for m, entry in page.entries:
            if kind_of(entry) != kind:
                continue
            said = [mark(entry.works_for), f"Since {esc(entry.since)}"]
            if entry.needs:
                said.append(f"Needs {esc(entry.needs)}")
            name = entry.key[6:] if entry.kind == "event" else entry.key
            out.append(f'<h3 id="{esc(ids[(page.n, m)])}"><code>{esc(name)}</code></h3>\n'
                       f'<div class="cwan-call">\n<p class="cwan-facts">{" · ".join(said)}</p>\n'
                       f'<p>{inline_html(w, entry.first)}</p>\n'
                       f'<div class="codewrapper"><pre><code>{esc(entry.shown)}</code></pre></div>\n'
                       f'{parameters_html(entry)}{text_html(w, entry.text)}</div>\n')
    return (front(f"{site.uid}-{page.slug}", f"{page.name} (Lua)") + f"# {page.name}\n\n"
            + f'<div class="cwan-lua">\n{one_block("".join(out))}\n</div>\n')


def legend(doc, site):
    mod = plain_name(doc.mod)
    return (f"Every call, event and player field a script pack can use in {mod} {doc.version}, one page for "
            f"each table, then the parts of Lua itself that a pack has.\n\n"
            f"## Who a call works for\n\n"
            f"Only the host's PC runs packs. So each entry says who it works for:\n\n"
            f"- **Everyone**: it works for players without mods the same as for the host.\n"
            f"- **Everyone, less**: it works for them, but they see less than a player with mods. The entry says "
            f"what is missing.\n"
            f"- **Modded only**: only the host and players who have ModdingToolkit get it.\n"
            f"- **Host**: it happens on the host's PC, and there is nothing for anyone to see.\n\n"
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


def overview_md(doc, all_pages, ids, site, builtin_names):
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
            out.append(text_html(w, down_a_level(down_a_level(section.intro))))
        elif n == 0 or doc.sections[n - 1].module == script_calls.CORE:
            out.append('<h2 id="all-modules">Modules</h2>\n')
        for page in mine:
            # a module's heading is its section's anchor; core's section has its own heading above
            ident = f"page-{page.slug}" if core else script_calls.section_anchor(section)
            name = esc(page.name) if page.slug.startswith(GLOBALS) else f"<code>{esc(page.name)}</code>"
            out.append(f'<h3 id="{esc(ident)}"><a href="lua/{esc(page.slug)}.md">{name}</a></h3>\n')
            if page.purpose:
                out.append(f"<p>{inline_html(w, page.purpose)}</p>\n")
            out.append(list_html(w, page, ids))
    if builtin_names is not None:
        out.append(f'<h2 id="lua-builtins">Lua\'s own functions</h2>\n'
                   f'<p>The parts of Lua a pack has, and what each one costs: '
                   f'<a href="lua/{BUILTINS}.md">Lua\'s own functions</a>.</p>\n' + names_html(builtin_names))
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


def toc_yml(all_pages, with_builtins):
    rows = ["### YamlMime:TableOfContent", "items:"]
    for page in sorted(all_pages, key=lambda p: p.old):  # the pages of an older major come last
        rows += [f'- name: "{page.name}"', f"  href: {page.slug}.md"]
    if with_builtins:
        rows += ["- name: \"Lua's own functions\"", f"  href: {BUILTINS}.md"]
    return "\n".join(rows) + "\n"


def files(doc, builtins, names, site):
    """({path: text}, [notes for the build's log]). builtins and names are None for a mod without Lua of its own:
    names are the dotted names of Lua's own functions that aren't entries of doc."""
    check(doc)
    ids = script_calls.anchors(doc)
    all_pages = pages(doc)
    out, notes = {}, []
    for page in all_pages:
        out[f"lua/{page.slug}.md"] = page_md(doc, page, ids, site)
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
    out["lua.md"] = overview_md(doc, all_pages, ids, site, listed)
    out["lua/toc.yml"] = toc_yml(all_pages, builtins is not None)
    return out, notes
