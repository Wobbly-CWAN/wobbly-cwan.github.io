"""The Guides section: its pages in order, the list at the side, its start page and the frame around each guide.
build.py writes the guides themselves; their addresses are at the top of the site (/install/, /help/, ...) and stay there."""
import html
import re

# (group, [(folder, name in the list, line on the start page)]). The one list: the side list, the start page and
# tools/check-site.py read it.
GROUPS = [
    ("Set up and play", [
        ("install", "Install guide", "Get CWAN on Windows or Linux, then add your first mods."),
        ("console", "Console and commands", "How to open the console in the game, and the commands you can type."),
    ]),
    ("Play together", [
        ("friends", "Play with friends", "Host a modded game: who can join, and who needs which mods."),
        ("two-pcs", "Play on two PCs at home", "Football and Hide and seek on two PCs, with one Steam account."),
    ]),
    ("Your worlds", [
        ("worlds", "Back up and move your worlds",
         "Copy your modded worlds, put a backup back, or take them to another computer."),
        ("steam-cloud", "Steam Cloud and your worlds",
         "Why older worlds can replace your normal ones, and how to get yours back."),
    ]),
    ("Help and information", [
        ("help", "Help", "When something goes wrong, how to send a log, and how to update or remove mods."),
        ("parents", "For parents", "What CWAN changes on the computer, how to remove it, and who makes it."),
    ]),
]
TITLE = "Guides"
INTRO = "How to install CWAN, play with friends, look after your worlds and fix what goes wrong."
AFTER = ('<p class="gafter">Looking for one mod? Its page under <a href="../mods/">Mods</a> says how to use it. '
         'To make your own mods, go to <a href="../mod-development/">Mod Development</a>. '
         'To ask or report something, go to <a href="../contact/">Contact</a>.</p>')
FOLDERS = [folder for _, guides in GROUPS for folder, _, _ in guides]
CONTENTS_FROM = 5  # a written page with this many headings also has their list above the first one, for narrower screens

LIST_ICON = ('<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="none" stroke="currentColor" '
             'stroke-width="2.6" stroke-linecap="round"><path d="M4 6h16M8 12h12M8 18h12"/></svg>')
CLOSE_ICON = ('<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="none" stroke="currentColor" '
              'stroke-width="2.6" stroke-linecap="round"><path d="M5 5l14 14M19 5L5 19"/></svg>')


def side(current):
    """The list of guides. current: the page's folder, "guides" on the start page."""
    def link(folder, name):
        here = ' aria-current="page"' if folder == current else ""
        return f'<li><a href="../{folder}/"{here}>{html.escape(name)}</a></li>'

    groups = "\n".join(
        f'<p class="gsgroup" id="gs{n}">{html.escape(group)}</p>\n<ul aria-labelledby="gs{n}">'
        f'{"".join(link(folder, name) for folder, name, _ in guides)}</ul>'
        for n, (group, guides) in enumerate(GROUPS, 1))
    return (f'<nav class="gside" id="gside" aria-label="Guides" popover>\n<div class="gshead"><b>{TITLE}</b>'
            f'<button type="button" popovertarget="gside" popovertargetaction="hide" aria-label="Close">{CLOSE_ICON}'
            f'</button></div>\n<ul>{link("guides", "Start here")}</ul>\n{groups}\n</nav>')


def slug(title):
    return re.sub(r"[^a-z0-9]+", "-", html.unescape(re.sub(r"<[^>]+>", "", title)).lower()).strip("-")


def headings(body):
    """(body, [(id, title)]): every h2 gets an id unless it, or the div it opens, has one already."""
    found = []

    def one(match):
        before, ident, title = match[1] or "", match[2] or match[3], match[4]
        plain = ident is None
        ident = ident or slug(title)
        found.append((ident, title))
        return f'{before}<h2 id="{ident}">{title}</h2>' if plain else match[0]

    body = re.sub(r'(<div id="([^"]+)">)?<h2(?: id="([^"]+)")?>(.*?)</h2>', one, body)
    return body, found


def frame(folder, body, css, contents=None):
    """The inside of <main>: the list, the guide, and "In this article". contents: [(id, title)] for a page whose parts
    aren't plain headings; otherwise they come from its h2."""
    if contents is None:
        body, contents = headings(body)
    links = "".join(f'<li><a href="#{ident}">{title}</a></li>' for ident, title in contents)
    if "mbody" in css and len(contents) >= CONTENTS_FROM:
        short = f'<nav class="gcontents" aria-label="On this page"><p><b>On this page</b></p>\n<ul>{links}</ul></nav>\n'
        body = body.replace("<h2", short + "<h2", 1)
    group = next((name for name, guides in GROUPS if folder in [g[0] for g in guides]), None)
    crumb = (f'<nav class="crumb" aria-label="Breadcrumb"><a href="../guides/">{TITLE}</a> / {html.escape(group)}</nav>\n'
             if group else "")
    toc = (f'<nav class="gtoc" aria-label="In this article"><p>In this article</p>\n<ul>{links}</ul></nav>\n'
           if links else "")
    return f"""<section class="guides"><div class="gwrap">
{side(folder)}
<div class="gmain">
<div class="gbar"><button type="button" class="gsbtn" popovertarget="gside">{LIST_ICON}<span>List of guides</span></button>
{crumb}</div>
<article class="{css}">
{body}
</article>
</div>
{toc}</div></section>"""


def start_page():
    """The inside of <main> of /guides/."""
    groups = "\n".join(
        f'<h2 id="{slug(group)}">{html.escape(group)}</h2>\n<ul class="glist">'
        + "".join(f'<li><a href="../{folder}/"><b>{html.escape(name)}</b><span>{html.escape(line)}</span></a></li>'
                  for folder, name, line in guides) + "</ul>" for group, guides in GROUPS)
    return frame("guides", f'<h1>{TITLE}</h1>\n<p class="intro">{INTRO}</p>\n{groups}\n{AFTER}', "gstart", contents=[])
