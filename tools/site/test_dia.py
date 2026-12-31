"""The colours of the diagrams (figure.dia) and of table lines: contrasts computed from site.css, light and dark.
Run it as a script to print the table."""
import glob
import os
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(HERE, "..", "..", "mod-development")
TEXT, LINE = 4.5, 3.0
# What text and lines can lie on: the page, a box, a highlighted box, the ground.
GROUNDS = {"page": "var(--bg)", "box": "b", "highlight": "hi", "ground": "g"}


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def declarations(block):
    return dict(re.findall(r"([\w-]+)\s*:\s*([^;{}]+)", block))


def themes(css):
    """The variables of light, of dark by the button, and of dark by the system."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    light = declarations(re.search(r":root\{(.*?)\}", css, re.S)[1])
    button = declarations(re.search(r":root\[data-bs-theme=dark\]\{(.*?)\}", css, re.S)[1])
    system = declarations(re.search(r":root:not\(\[data-bs-theme\]\)\{(.*?)\}", css, re.S)[1])
    return {"light": light, "dark": light | button, "dark (system)": light | system}


def classes(css):
    """{"b": {"fill": ...}, "text": ..., "circle.a": ...} from the .dia rules."""
    found = {}
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    for name, block in re.findall(r"^\.dia ([\w.]+)\{(.*?)\}", css, re.M):
        found.setdefault(name.lstrip("."), {}).update(declarations(block))
    return found


def colour(value, variables):
    while value.startswith("var("):
        value = variables[value[4:-1]]
    if not re.fullmatch(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})", value):
        raise ValueError(f"not a plain colour: {value}")
    digits = value[1:] if len(value) == 7 else "".join(c * 2 for c in value[1:])
    return [int(digits[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def contrast(a, b):
    def luminance(rgb):
        r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    high, low = sorted((luminance(a), luminance(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def rows(css):
    """(theme, what, on what, contrast, minimum)"""
    dia = classes(css)
    for theme, variables in themes(css).items():
        def paint(name, prop="fill"):
            return colour(dia[name][prop], variables)

        def on(ground):
            value = GROUNDS[ground]
            return colour(value, variables) if value.startswith("var(") else paint(value)

        for ground in GROUNDS:
            yield theme, "text", ground, contrast(paint("text"), on(ground)), TEXT
            yield theme, "small text", ground, contrast(paint("s"), on(ground)), TEXT
            yield theme, "line", ground, contrast(paint("l", "stroke"), on(ground)), LINE
            yield theme, "arrowhead", ground, contrast(paint("a"), on(ground)), LINE
            # A yellow thing shows by its fill or by its outline, whichever differs more.
            yield (theme, "yellow thing", ground,
                   max(contrast(paint("p", prop), on(ground)) for prop in ("fill", "stroke")), LINE)
        yield theme, "caption", "page", contrast(paint("figcaption", "color"), on("page")), TEXT
        for name, what, grounds in (("b", "box outline", ("page", "box")), ("o", "outline", ("page", "box")),
                                    ("hi", "highlight outline", ("page", "box", "highlight")),
                                    ("g", "ground outline", ("page", "box", "ground"))):
            for ground in grounds:
                yield theme, what, ground, contrast(paint(name, "stroke"), on(ground)), LINE
        yellow = paint("p")
        yield theme, "dot", "yellow", contrast(paint("e"), yellow), LINE
        yield theme, "line on yellow", "yellow", contrast(paint("n", "stroke"), yellow), LINE
        yield theme, "outline of yellow", "yellow", contrast(paint("p", "stroke"), yellow), LINE
        # A light dot can lie on yellow because of its ring.
        yield (theme, "arrow dot", "yellow",
               max(contrast(paint("a"), yellow), contrast(paint("circle.a", "stroke"), yellow)), LINE)
        if theme != "light":   # light keeps its pale table lines
            yield theme, "table line", "page", contrast(colour("var(--tline)", variables), on("page")), LINE


class Dia(unittest.TestCase):
    css = read(os.path.join(HERE, "site.css"))

    def test_contrasts(self):
        for theme, what, ground, value, minimum in rows(self.css):
            with self.subTest(theme=theme, what=what, on=ground):
                self.assertGreaterEqual(value, minimum)

    def test_both_ways_to_dark_are_the_same(self):
        found = themes(self.css)
        self.assertEqual(found["dark"], found["dark (system)"])

    def test_no_rule_of_a_theme_bypasses_the_variables(self):
        self.assertNotRegex(self.css, r"data-bs-theme[^{}]*\.dia\b")

    def test_highlight_has_a_thicker_outline(self):
        dia = classes(self.css)
        self.assertGreaterEqual(float(dia["hi"]["stroke-width"]), 1.5 * float(dia["b"]["stroke-width"]))

    def test_drawings_use_the_classes(self):
        known = {name.split(".")[-1] for name in classes(self.css)}
        figures = 0
        for path in sorted(glob.glob(os.path.join(PAGES, "*.md")) + glob.glob(os.path.join(PAGES, "includes", "*.md"))):
            for figure in re.findall(r'<figure class="dia".*?</figure>', read(path), re.S):
                figures += 1
                svg = "".join(re.findall(r"<svg.*?</svg>", figure, re.S))
                with self.subTest(page=os.path.basename(path)):
                    used = {c for names in re.findall(r'\bclass="([^"]*)"', svg) for c in names.split()}
                    self.assertLessEqual(used, known)
                    paints = re.findall(r'\b(?:fill|stroke|color)\s*(?:=\s*"|:)\s*([^";]+)', svg)
                    self.assertEqual([p for p in paints if p != "none" and not p.startswith("var(")], [])
        self.assertGreater(figures, 0)


if __name__ == "__main__":
    for row in rows(Dia.css):
        print("{:14} {:18} on {:10} {:6.2f}  (minimum {})".format(*row))
