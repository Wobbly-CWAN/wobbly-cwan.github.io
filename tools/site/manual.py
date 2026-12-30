"""A mod's manual: which mods have one, Markdown to HTML with an allow-list, and the check of the finished page.

No network and no file writes. Everything here treats the author's text as hostile: the parser has raw HTML
off, we write every tag ourselves (never MarkdownIt.render), and audit() reads the whole page again.
"""
import collections
import html
import io
import posixpath
import re
from html.parser import HTMLParser
from urllib.parse import quote, unquote, urlsplit

from markdown_it import MarkdownIt

import chrome

REL = "nofollow noopener noreferrer ugc"
PICTURE_EXTS = (".png", ".jpg", ".jpeg", ".webp", ".gif")
MAX_PIXELS = 40_000_000
MAX_PICTURE_USES = 80  # different (file, alt, page depth) per manual

# Files of a mod's docs/ folder that the reference shows (script calls, Lua's own functions). Never manual pages.
RESERVED = ("script-calls.md", "lua-builtins.md")


def is_reserved(name):
    return name.lower() in RESERVED

# ------------------------------------------------------------------ which mods
Outside = collections.namedtuple("Outside", "url")
Repo = collections.namedtuple("Repo", "owner repo folder tag url")

LINK = re.compile(r"https://github\.com/([A-Za-z0-9-]+)/([A-Za-z0-9._-]+)/(tree|blob)/([^/?#]+)/([^?#]+?)/?\Z")
DOWNLOAD = re.compile(r"https://github\.com/([^/]+)/([^/]+)/releases/download/([^/]+)/")
SEGMENT = re.compile(r"[A-Za-z0-9._-]+\Z")


def source_of(mod, config):
    """None, Outside(url) for a button only, or Repo(...) for pages of our own.
    mod needs "id" (or "identifier"), "resources" and "download", as the newest .ckan has them."""
    resources = mod.get("resources")
    url = resources.get("manual") if isinstance(resources, dict) else None
    if not isinstance(url, str) or not url.startswith("https://"):
        return None
    link = LINK.match(url)
    if not link:
        return Outside(url)
    owner, repo, kind, _, path = link.groups()
    segments = path.split("/")
    if kind == "blob":
        if len(segments) < 2 or segments[-1].lower() not in ("readme.md", "index.md"):
            return Outside(url)
        segments = segments[:-1]
    if not 1 <= len(segments) <= 3 or any(not SEGMENT.match(s) or s in (".", "..") for s in segments):
        return Outside(url)
    download = mod.get("download")
    if isinstance(download, list):
        download = download[0] if download else None
    release = DOWNLOAD.match(download) if isinstance(download, str) else None
    if not release or (release[1].lower(), release[2].lower()) != (owner.lower(), repo.lower()):
        return Outside(url)
    if (mod.get("id") or mod.get("identifier")) in (config.get("manuals_off") or []):
        return Outside(url)
    return Repo(owner, repo, "/".join(segments), unquote(release[3]), url)


# ------------------------------------------------------------------ pages
def slug_of(name):
    return re.sub(r"[^a-z0-9]+", "-", name[:-3].lower())


def title_from_name(name):
    words = re.sub(r"[-_]+", " ", name[:-3]).strip()
    return words[:1].upper() + words[1:]


def page_names(names):
    """(start page or None, {file name: address}, [warnings]) for the .md files at the top of a manual folder."""
    names = sorted(n for n in names if "/" not in n and n.lower().endswith(".md") and not is_reserved(n))
    start = next((n for wanted in ("readme.md", "index.md") for n in names if n.lower() == wanted), None)
    pages, taken, warnings = {}, {}, []
    for name in names:
        if name == start:
            continue
        slug = slug_of(name)
        if slug in taken:
            warnings.append(f"{name}: same address as {taken[slug]}, left out")
            continue
        taken[slug] = name
        pages[name] = slug
    if start:
        pages = {start: "", **pages}
    return start, pages, warnings


class Context:
    """The link and picture rules for one page of one manual.
    show(path below the manual folder, alt) gives the markup of a picture, or None.
    reference is the address of the mod's script reference from the current page, or None."""

    def __init__(self, source, pages, current, show=lambda path, alt: None, reference=None):
        self.source, self.pages, self.current, self.show = source, pages, current, show
        self.reference = reference
        self.linked = []  # the manual's pages this one links to, in order

    def address(self, name):
        """The address of a page of this manual, from the current page."""
        slug, up = self.pages[name], "../" if self.pages[self.current] else ""
        return up + slug + "/" if slug else up or "./"

    def repo_path(self, path):
        """A path in the repo from a relative link, or None when it leaves the repo."""
        path = unquote(path.split("#", 1)[0].split("?", 1)[0])
        path = path.lstrip("/") if path.startswith("/") else self.source.folder + "/" + path
        path = posixpath.normpath(path or ".").lstrip("/")
        if path == ".." or path.startswith("../") or "\\" in path or "\0" in path:
            return None
        return "" if path == "." else path

    def link(self, href):
        """(address, leaves the manual) or None for plain text."""
        href = re.sub(r"[\x00-\x20\x7f]", "", href)
        if href.startswith("#"):
            return "#" + quote(unquote(href[1:])), False
        if href.startswith("//"):
            return None
        try:
            parts = urlsplit(href)
            if parts.scheme:
                if parts.scheme.lower() != "https" or not parts.hostname:
                    return None
                return "https" + href[len(parts.scheme):], True
            if parts.netloc:
                return None
        except ValueError:
            return None
        path = self.repo_path(href)
        if path is None:
            return None
        fragment = "#" + quote(unquote(href.split("#", 1)[1])) if "#" in href else ""
        folder = self.source.folder
        name = next((n for n, s in self.pages.items() if not s), None) if path == folder else None
        if path.startswith(folder + "/") and path[len(folder) + 1:] in self.pages:
            name = path[len(folder) + 1:]
        if name:
            self.linked.append(name)
            return self.address(name) + fragment, False
        if self.reference and path.startswith(folder + "/") and is_reserved(path[len(folder) + 1:]):
            # the fragment is dropped: the reference page has its own anchors
            builtins = path[len(folder) + 1:].lower() == "lua-builtins.md"
            return self.reference + ("#lua-builtins" if builtins else ""), False
        s = self.source
        return (f"https://github.com/{s.owner}/{s.repo}/blob/{quote(s.tag)}/{quote(path)}{fragment}", True)

    def picture(self, src, alt):
        src = re.sub(r"[\x00-\x20\x7f]", "", src)
        if src.startswith(("//", "#")) or re.match(r"[A-Za-z][A-Za-z0-9+.-]*:", src):
            return None
        path = self.repo_path(src)
        prefix = self.source.folder + "/"
        if path is None or not path.startswith(prefix) or not path.lower().endswith(PICTURE_EXTS):
            return None
        return self.show(path[len(prefix):], alt)


def open_picture(data):
    """The first frame as RGB, transparency on white; None for anything doubtful. Guards as media.py's open_guarded."""
    import warnings
    from PIL import Image, ImageOps
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            image = Image.open(io.BytesIO(data), formats=["PNG", "JPEG", "WEBP", "GIF"])
            if image.width * image.height > MAX_PIXELS:
                return None
            image.seek(0)
            image.load()
        image = ImageOps.exif_transpose(image)
        if image.mode in ("RGBA", "LA", "PA") or "transparency" in image.info:
            image = image.convert("RGBA")
            image = Image.alpha_composite(Image.new("RGBA", image.size, "white"), image)
        return image.convert("RGB")
    except Exception:
        return None


# ------------------------------------------------------------------ Markdown to HTML
Rendered = collections.namedtuple("Rendered", "title html headings first_paragraph linked_pages")

# control characters and the ones that turn the reading direction round
BAD = re.compile("[\x00-\x08\x0b-\x1f\u202a-\u202e\u2066-\u2069]")
# ids the bar, the footer and the manual page's frame use (site.js looks the search box up by id)
FRAME_IDS = ("main", "search", "search-query")
NOTES = {"NOTE": "Note", "TIP": "Tip", "IMPORTANT": "Important", "WARNING": "Warning", "CAUTION": "Careful"}
SIMPLE = {"bullet_list": "ul", "list_item": "li", "thead": "thead", "tbody": "tbody", "tr": "tr",
          "em": "em", "strong": "strong", "s": "s"}
ALIGN = {"text-align:left": "ta-l", "text-align:center": "ta-c", "text-align:right": "ta-r"}


def esc(text):
    return html.escape(BAD.sub("", str(text)), quote=True)


def prepare(data):
    text = data.decode("utf-8", errors="replace") if isinstance(data, bytes) else data
    text = BAD.sub("", text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n"))
    front = re.match(r"---[ \t]*\n(?:.*\n)*?(?:---|\.\.\.)[ \t]*(?:\n|\Z)", text) if text.startswith("---") else None
    return text[front.end():] if front else text


def parse(text):
    md = MarkdownIt("commonmark", {"html": False, "maxNesting": 20}).enable(["table", "strikethrough"])
    return md.parse(text)


def plain(tokens):
    """The words of inline tokens, without markup."""
    out = []
    for token in tokens or []:
        if token.type in ("softbreak", "hardbreak"):
            out.append(" ")
        elif token.type == "image":
            out.append(plain(token.children))
        else:
            out.append(token.content)
    return " ".join(BAD.sub("", "".join(out)).split())


def heading_id(text, used, counts=None):
    """counts: the last number given per base, so equal headings don't search from 1 again."""
    base = "".join(c for c in text.lower() if c.isalnum() or c in "-_ ").replace(" ", "-")
    found, n = base, (counts or {}).get(base, 0)
    while found in used or not found:
        n += 1
        found = f"{base}-{n}"
    if counts is not None:
        counts[base] = n
    used.add(found)
    return found


class Writer:
    def __init__(self, ctx):
        self.ctx = ctx
        self.ids = set(FRAME_IDS)
        self.counts = {}
        self.title, self.headings, self.first_paragraph = None, [], ""

    def inline(self, tokens):
        out, links = [], []
        for t in tokens or []:
            kind, _, side = t.type.rpartition("_")
            if t.type == "text":
                out.append(esc(t.content))
            elif t.type == "code_inline":
                out.append(f"<code>{esc(t.content)}</code>")
            elif t.type == "softbreak":
                out.append("\n")
            elif t.type == "hardbreak":
                out.append("<br>")
            elif kind in ("em", "strong", "s") and side in ("open", "close"):
                out.append(f"<{'/' if side == 'close' else ''}{SIMPLE[kind]}>")
            elif t.type == "link_open":
                found = self.ctx.link(str(t.attrGet("href") or ""))
                links.append(bool(found))
                if found:
                    out.append(f'<a href="{esc(found[0])}"' + (f' rel="{REL}">' if found[1] else ">"))
            elif t.type == "link_close":
                if links and links.pop():
                    out.append("</a>")
            elif t.type == "image":
                alt = plain(t.children)
                markup = self.ctx.picture(str(t.attrGet("src") or ""), alt)
                out.append(markup or (f'<em class="mnopic">[picture: {esc(alt)}]</em>' if alt else ""))
            else:
                out.append(esc(t.content))
        return "".join(out)

    def blocks(self, tokens):
        out, quotes, headings, i = [], [], [], 0
        while i < len(tokens):
            t = tokens[i]
            kind, _, side = t.type.rpartition("_")
            slash = "/" if side == "close" else ""
            if t.type == "heading_open":
                inline = tokens[i + 1].children
                text, level = plain(inline), int(t.tag[1])
                if level == 1 and self.title is None:
                    self.title = text
                    self.ids.add(heading_id(text, self.ids, self.counts))  # keeps the others' numbers as on GitHub
                    i += 3
                    continue
                level = max(level, 2)
                ident = heading_id(text, self.ids, self.counts)
                self.headings.append((level, text, ident))
                headings.append(level)
                out.append(f'<h{level} id="{esc(ident)}">')
            elif t.type == "heading_close":
                out.append(f"</h{headings.pop()}>\n")
            elif kind == "paragraph" and side in ("open", "close"):
                if side == "open" and not self.first_paragraph:
                    self.first_paragraph = plain(tokens[i + 1].children)
                if not t.hidden:
                    out.append(f"<{slash}p>" + ("\n" if slash else ""))
            elif t.type == "inline":
                out.append(self.inline(t.children))
            elif kind in SIMPLE and side in ("open", "close"):
                out.append(f"<{slash}{SIMPLE[kind]}>")
            elif t.type == "ordered_list_open":
                try:
                    start = f' start="{int(t.attrGet("start"))}"'
                except (TypeError, ValueError):
                    start = ""
                out.append(f"<ol{start}>")
            elif t.type == "ordered_list_close":
                out.append("</ol>")
            elif t.type == "blockquote_open":
                note = None
                if i + 2 < len(tokens) and tokens[i + 1].type == "paragraph_open" and tokens[i + 2].type == "inline":
                    note = re.match(r"\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\][ \t]*(?:\n|\Z)", tokens[i + 2].content)
                quotes.append("</div>\n" if note else "</blockquote>\n")
                if note:
                    out.append(f'<div class="mnote mnote-{note[1].lower()}"><p class="mnote-t">{NOTES[note[1]]}</p>\n')
                    children = tokens[i + 2].children
                    cut = next((n for n, c in enumerate(children) if c.type in ("softbreak", "hardbreak")), None)
                    if cut is None:
                        i += 4  # the marker was the whole paragraph
                        continue
                    tokens[i + 2].children = children[cut + 1:]
                else:
                    out.append("<blockquote>\n")
            elif t.type == "blockquote_close":
                out.append(quotes.pop())
            elif t.type in ("fence", "code_block"):
                out.append(f"<pre><code>{esc(t.content)}</code></pre>\n")
            elif t.type == "hr":
                out.append("<hr>\n")
            elif t.type == "table_open":
                out.append('<div class="mtable"><table>')
            elif t.type == "table_close":
                out.append("</table></div>\n")
            elif t.type in ("th_open", "td_open"):
                align = ALIGN.get(t.attrGet("style"))
                out.append(f"<{kind}" + (f' class="{align}">' if align else ">"))
            elif t.type in ("th_close", "td_close"):
                out.append(f"</{kind}>")
            else:
                out.append(esc(t.content))
            i += 1
        return "".join(out)


def render(data, ctx):
    writer = Writer(ctx)
    body = writer.blocks(parse(prepare(data)))
    return Rendered(writer.title or None, body, writer.headings, writer.first_paragraph,
                    list(dict.fromkeys(getattr(ctx, "linked", []))))


# ------------------------------------------------------------------ the page
def page_main(mod_name, mods_href, mod_href, pages, current, title, author, version, source_url, body):
    """The inside of <main>. pages: [(title, address from this page)], current: this page's place in it."""
    side = ""
    if len(pages) > 1:
        items = "".join(f'<li><a href="{esc(href)}"{" aria-current=\"page\"" if n == current else ""}>{esc(name)}</a></li>'
                        for n, (name, href) in enumerate(pages))
        side = ('<nav class="mside" aria-label="Manual pages"><details open><summary>Pages in this manual</summary>'
                f"<ol>{items}</ol></details></nav>\n")
    steps = [f'<a href="{esc(pages[n][1])}">{word}: {esc(pages[n][0])}</a>'
             for n, word in ((current - 1, "Back"), (current + 1, "Next")) if 0 <= n < len(pages)]
    onward = f'<p class="mnext">{" ".join(steps)}</p>\n' if steps else ""
    return f"""<section class="manual"><div class="wrap">
<nav class="crumb" aria-label="Breadcrumb"><a href="{esc(mods_href)}">Mods</a> / <a href="{esc(mod_href)}">{esc(mod_name)}</a> / Manual</nav>
<div class="mgrid{"" if side else " one"}">
{side}<article class="mbody">
<h1>{esc(title)}</h1>
<p class="mby">Written by the mod's author, {esc(author)}, for {esc(mod_name)} {esc(version)}. <a href="{esc(source_url)}" rel="{REL}">See this page on GitHub</a>.</p>
{body}
{onward}</article>
</div></div></section>"""


# ------------------------------------------------------------------ the page audit
# The tags of the bar, the footer, the head and page_main; then what render() and the pictures may write.
FRAME_TAGS = frozenset("a article body button circle details div footer h1 head header html li link main meta nav ol "
                       "p path script section span summary svg title".split())
BODY_TAGS = frozenset("a blockquote br code div em h2 h3 h4 h5 h6 hr img li ol p picture pre s source strong table "
                      "tbody td th thead tr ul".split())
# how often these may appear: exactly as often as the bar, the footer and the head write them
COUNTED = ("script", "svg", "path", "circle", "button", "meta", "link")
BANNED_ATTRS = {"style", "srcdoc", "formaction", "action", "background", "ping"}


class Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags, self.scripts, self._script = [], [], None

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, [(k, v or "") for k, v in attrs]))
        if tag == "script":
            self._script = [dict(self.tags[-1][1]), ""]
            self.scripts.append(self._script)

    def handle_endtag(self, tag):
        if tag == "script":
            self._script = None

    def handle_data(self, data):
        if self._script:
            self._script[1] += data


def read_tags(text):
    parser = Tags()
    parser.feed(text)
    parser.close()
    return parser


def relative(url):
    url = re.sub(r"[\x00-\x20]", "", url).replace("\\", "/")
    return not url.startswith("//") and not re.match(r"[A-Za-z][A-Za-z0-9+.-]*:", url)


def audit(page_html):
    """[problems] in a finished manual page."""
    frame = read_tags(chrome.head("", "", "") + chrome.bar("", "mods") + chrome.footer(""))
    own_links = {v for tag, attrs in frame.tags if tag == "a" for k, v in attrs if k == "href" and not relative(v)}
    theme = frame.scripts[0][1]
    page = read_tags(page_html)
    problems = []
    for name in COUNTED:
        wanted = sum(tag == name for tag, _ in frame.tags)
        found = sum(tag == name for tag, _ in page.tags)
        if found != wanted:
            problems.append(f"{found} <{name}> elements, the frame has {wanted}")
    for attrs, text in page.scripts:
        src = attrs.get("src")
        if (text != theme if src is None else text or not (relative(src) and src.endswith("assets/site.js"))):
            problems.append("a script that isn't the frame's")
    for tag, attrs in page.tags:
        if tag not in FRAME_TAGS and tag not in BODY_TAGS:
            problems.append(f"tag <{tag}>")
        values = dict(attrs)
        for name, value in attrs:
            if name.startswith("on") or name in BANNED_ATTRS:
                problems.append(f"attribute {name} on <{tag}>")
            elif name == "src" or (name == "href" and tag != "a"):
                if not relative(value):
                    problems.append(f"<{tag} {name}> leaves the site: {value[:80]!r}")
            elif name == "srcset":
                if not all(relative(entry.strip()) for entry in value.split(",")):
                    problems.append(f"<{tag} srcset> leaves the site: {value[:80]!r}")
            elif name == "href" and not relative(value) and value not in own_links:
                if not (value.startswith("https://") and set(REL.split()) <= set(values.get("rel", "").split())):
                    problems.append(f"outside link without rel, or not https: {value[:80]!r}")
    return problems
