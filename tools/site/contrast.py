#!/usr/bin/env python3
"""WCAG contrast of the text/background colour pairs in site.css and the DocFX main.css, both themes. Fails under the minimum."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CSS = os.path.join(HERE, "site.css")
DOCS_CSS = os.path.join(HERE, "..", "..", "templates", "cwan", "public", "main.css")
# (text, background, minimum)
PAIRS = [("ink", "bg", 4.5), ("ink", "panel", 4.5), ("ink", "band", 4.5), ("ink", "band2", 4.5),
         ("soft", "bg", 4.5), ("soft", "panel", 4.5), ("soft", "band", 4.5),
         ("blue", "bg", 4.5), ("blue", "panel", 4.5), ("blue", "band", 4.5), ("blue", "band2", 4.5),
         ("navy", "yellow", 4.5), ("white", "navy", 4.5),
         ("footink", "foot", 4.5), ("footsoft", "foot", 4.5),
         ("white", "steam", 4.5), ("white", "gp", 4.5), ("steam", "panel", 3.0), ("gp", "panel", 3.0), ("navy", "exp", 3.0),
         ("no", "bg", 3.0), ("yes", "bg", 3.0), ("yes", "panel", 3.0), ("no", "bad", 3.0), ("ink", "bad", 4.5), ("blue", "bad", 4.5),
         ("hl-meta", "panel", 4.5), ("hl-attr", "panel", 4.5), ("hl-sym", "panel", 4.5), ("hl-dim", "panel", 4.5)]
# A colour main.css writes out instead of naming: dark theme only.
DARK_ONLY = [("#cf8ad6", "panel", 4.5)]
# The approved mockup's white words on the sky. Printed, not failed: changing them changes the look.
REPORT_ONLY = [("white", "sky1", 4.5), ("white", "sky2", 4.5)]


def tokens(block):
    return {k: v for k, v in re.findall(r"--([\w-]+):(#[0-9a-fA-F]{3,6})\b", block)}


def luminance(colour):
    h = colour.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    channels = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


light, dark = {}, {}
for path in (CSS, DOCS_CSS):
    css = open(path, encoding="utf-8").read()
    light.update(tokens(re.search(r":root\{(.*?)\}", css, re.S).group(1)))
    dark.update(tokens(re.search(r":root\[data-bs-theme=dark\]\{(.*?)\}", css, re.S).group(1)))
dark = dict(light, **dark)
failed = 0
for theme, t in (("light", light), ("dark", dark)):
    for pairs, strict in ((PAIRS, True), (REPORT_ONLY, False)):
        for text, back, minimum in pairs:
            value = ratio(t[text], t[back])
            if value < minimum:
                failed += strict
                print(f"{'ERROR' if strict else 'note'} contrast {theme}: {text} on {back} is {value:.2f} (minimum {minimum})")
for text, back, minimum in DARK_ONLY:
    value = ratio(text, dark[back])
    if value < minimum or text not in open(DOCS_CSS, encoding="utf-8").read():
        failed += 1
        print(f"ERROR contrast dark: {text} on {back} is {value:.2f} (minimum {minimum})")
print(f"contrast: {len(PAIRS)} pairs per theme checked, {failed} under the minimum")
sys.exit(1 if failed else 0)
