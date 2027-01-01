"""Top bar, footer, head and wordmarks. The one place they are defined, for both kinds of page."""
import html
import os
import re

ORG = "https://github.com/Wobbly-CWAN"
RELEASE = ORG + "/CWAN/releases/latest"
WINDOWS_FILE = RELEASE + "/download/cwan-windows.exe"
LINUX_FILE = RELEASE + "/download/cwan-mono.exe"

PATHS = ["M78 30A34.4 34.4 0 1 0 78 70", "M8 18L28 82L50 42L72 82L92 18",
         "M14 84L50 16L86 84M31 58L69 58", "M18 84L18 16L82 84L82 16"]
# per letter: (dx, dy, rotation, fill)
FOUR = [(0, 2, -6, "#ff5d5d"), (104, -3, 5, "#ffc83d"), (212, 4, -3, "#4ccf7a"), (318, 0, 6, "#4db8ff")]
WAVE = "M2 108q26-12 52 0t52 0t52 0t52 0t52 0t52 0t52 0t52 0"
VIEWBOX = "-24 -16 468 136"


def _stroke(d, transform, colour, width, extra=""):
    return f'<path d="{d}" transform="{transform}" stroke="{colour}" stroke-width="{width}"{extra}/>'


def wordmark_body(variant):
    """The drawing of wordmark "b" (four colours) or "c" (one colour with a wave)."""
    if variant == "c":
        out = [_stroke(d, f"translate({i * 104 + (i == 3) * 6} 0)", "currentColor", 21) for i, d in enumerate(PATHS)]
        out.append(f'<path d="{WAVE}" stroke="#ffc83d" stroke-width="7"/>')
        return "".join(out)
    out = []
    for layer in ("shadow", "outline", "fill", "shine"):
        for d, (dx, dy, rot, fill) in zip(PATHS, FOUR):
            t = f"translate({dx} {dy}) rotate({rot} 50 50)"
            if layer == "shadow":
                out.append(_stroke(d, "translate(5 8) " + t, "#0b1226", 36, ' stroke-opacity=".35"'))
            elif layer == "outline":
                out.append(_stroke(d, t, "#14213d", 36))
            elif layer == "fill":
                out.append(_stroke(d, t, fill, 21))
            else:
                out.append(_stroke(d, "translate(-2 -3) " + t, "#fff", 5,
                                   ' stroke-opacity=".5" stroke-dasharray="14 400" stroke-dashoffset="-6"'))
    return "".join(out)


def wordmark(variant, height):
    width = round(height * 468 / 136, 1)
    return (f'<svg class="wm" viewBox="{VIEWBOX}" width="{width}" height="{height}" role="img" aria-label="CWAN" '
            f'fill="none" stroke-linecap="round" stroke-linejoin="round">{wordmark_body(variant)}</svg>')


def wordmark_file():
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VIEWBOX}" fill="none" stroke-linecap="round" '
            f'stroke-linejoin="round">{wordmark_body("b")}</svg>\n')


def favicon_svg():
    body = wordmark_body("c").replace("currentColor", "#ffffff")
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-24 -184 468 468" fill="none" stroke-linecap="round" '
            'stroke-linejoin="round"><rect x="-24" y="-184" width="468" height="468" rx="96" fill="#14213d"/>'
            f'{body}</svg>\n')


# The stock DocFX inline script, so both kinds of page pick the theme the same way.
THEME_SCRIPT = """<script>
const theme = localStorage.getItem('theme') || 'auto'
document.documentElement.setAttribute('data-bs-theme', theme === 'auto' ? (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light') : theme)
</script>"""

SECTIONS = [("home", "Home", "index.html"), ("mods", "Mods", "mods/"),
            ("mod-development", "Mod Development", "mod-development/"), ("contact", "Contact", "contact/")]

SUN = ('<svg class="sun" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="none" stroke="currentColor" '
       'stroke-width="2.4" stroke-linecap="round"><circle cx="12" cy="12" r="4.5"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2'
       'M5 5l1.5 1.5M17.500 17.500L19 19M19 5l-1.500 1.500M6.500 17.500L5 19"/></svg>')
MOON = ('<svg class="moon" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="currentColor">'
        '<path d="M20 14.500A8.500 8.500 0 1 1 9.500 4a7 7 0 0 0 10.500 10.500z"/></svg>')


def _links(rel, section):
    return "".join(f'<a href="{rel}{href}"{" aria-current=\"page\"" if key == section else ""}>{name}</a>'
                   for key, name, href in SECTIONS)


def bar(rel, section, search=""):
    links = _links(rel, section)
    return ('<div class="cwan-bar"><a class="cwan-skip" href="#main">Skip to content</a><div class="cwan-barin">\n'
            f'<a class="cwan-brand" href="{rel}index.html" aria-label="CWAN home">{wordmark("b", 40)}</a>\n'
            f'<nav class="cwan-links" aria-label="Sections">{links}</nav>\n'
            f'<div class="cwan-search">{search}</div>\n'
            f'<button type="button" class="cwan-theme" aria-label="Change theme">{SUN}{MOON}</button>\n'
            '<details class="cwan-menu"><summary aria-label="Menu"><span></span><span></span><span></span></summary>'
            f'<div class="cwan-panel"><nav aria-label="Sections">{links}</nav></div></details>\n'
            '</div></div>')


def footer(rel):
    links = [(name, rel + href) for _, name, href in SECTIONS]
    links += [("Install guide", rel + "install/"), ("Help", rel + "help/"), ("Console and commands", rel + "console/"), ("Play with friends", rel + "friends/"), ("Play on two PCs at home", rel + "two-pcs/"), ("Steam Cloud and your worlds", rel + "steam-cloud/"), ("Back up and move your worlds", rel + "worlds/"), ("For parents", rel + "parents/"), ("Download", rel + "install/"), ("GitHub", ORG)]
    nav = "".join(f'<a href="{html.escape(href)}">{name}</a>' for name, href in links)
    return ('<div class="cwan-foot"><div class="cwan-footin">\n'
            f'<div>{wordmark("c", 30)}<p>A fan project for Wobbly Life: a mod manager, a catalog of mods, and tools for mod makers. '
            'Free and open source.</p></div>\n'
            f'<nav aria-label="Footer">{nav}</nav>\n'
            '<p class="cwan-fine">Made by fans. Not affiliated with RubberBandGames. Wobbly Life is their game and their '
            'trademark. Screenshots show mods running in the game.</p>\n'
            '</div></div>')


def head(rel, title, description):
    return ('<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
            f'<title>{html.escape(title)}</title>\n<meta name="description" content="{html.escape(description)}">\n'
            f'<link rel="icon" href="{rel}assets/favicon.ico" sizes="32x32">\n'
            f'<link rel="icon" href="{rel}assets/favicon.svg" type="image/svg+xml">\n'
            f'<link rel="stylesheet" href="{rel}assets/site.css">\n'
            f'{THEME_SCRIPT}\n<script defer src="{rel}assets/site.js"></script>\n</head>')


# --------------------------------------------------------------- the DocFX template

TEMPLATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                        "templates", "cwan", "layout", "_master.tmpl")
SEARCH = """
{{#_enableSearch}}
<form class="search" role="search" id="search">
<i class="bi bi-search"></i>
<input class="form-control" id="search-query" type="search" disabled placeholder="{{__global.search}}" autocomplete="off" aria-label="{{__global.search}}">
</form>
{{/_enableSearch}}
"""


def synced(text):
    """The template text with the generated bar and footer between their markers."""
    for name, block in (("bar", bar("{{_rel}}", "mod-development", SEARCH)), ("foot", footer("{{_rel}}"))):
        pattern = re.compile(rf"(<!-- cwan:{name} -->\n).*?(\n[ \t]*<!-- /cwan:{name} -->)", re.S)
        text, n = pattern.subn(lambda m: m.group(1) + block + m.group(2), text)
        if n != 1:
            raise SystemExit(f"_master.tmpl: expected one cwan:{name} block, found {n}")
    return text
