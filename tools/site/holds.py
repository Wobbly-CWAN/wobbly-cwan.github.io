"""Sentences that wait for someone's answer, marked in HTML comments, and the roadmap's age."""
import datetime
import os
import re

# "[HOLD OWNER" text waits for the owner's yes; the others for a check by whoever knows.
TAG = re.compile(r"\[(?:CWAN SESSION|TOOLKIT SESSION|MULTIPLAYER SESSION|HOLD OWNER)[^\]]*\]?")
COMMENT = re.compile(r"<!--.*?-->", re.S)


# A mod's manual is its author's text: nothing in it is ours to hold, and it must not stop a build.
MANUAL = re.compile(r"(?:^|/)mods/[^/]+/manual/")


def scan(folders, extensions):
    """(path, marker text) for every marker in the files under the folders."""
    found = []
    for folder in folders:
        for root, _, files in sorted(os.walk(folder)):
            for name in sorted(files):
                path = os.path.join(root, name)
                if name.endswith(extensions) and not MANUAL.search(path.replace(os.sep, "/")):
                    text = open(path, encoding="utf-8", errors="replace").read()
                    found += [(path, " ".join(m.split())) for m in TAG.findall(text)]
    return found


def check(sources, site, publish):
    """(errors, notes). Markers in the .md sources and the built files stop a publish and nothing else;
    a marker a reader could see is always an error."""
    held = scan(sources, (".md",)) + scan([site], (".html", ".json", ".yml"))
    errors = []
    for path, text in scan([site], (".json", ".yml")):
        errors.append(f"{path}: marker text in a data file: {text}")
    for root, _, files in os.walk(site):
        for name in files:
            path = os.path.join(root, name)
            if name.endswith(".html") and not MANUAL.search(path.replace(os.sep, "/")):
                shown = COMMENT.sub("", open(path, encoding="utf-8", errors="replace").read())
                errors += [f"{path}: marker text a reader can see: {m}" for m in TAG.findall(shown)]
    if publish:
        return errors + [f"{path}: not ready to publish: {text}" for path, text in held], []
    return errors, [f"held: {path}: {text}" for path, text in held] + [f"held: {len(held)} markers"]


def roadmap_warning(path, today):
    """A warning line when the roadmap's "Last updated:" date is over 60 days old, else None."""
    found = re.search(r"^Last updated: (\d{1,2} [A-Z][a-z]+ \d{4})\.", open(path, encoding="utf-8").read(), re.M)
    if not found:
        return f"warning: no readable 'Last updated:' line in {path}"
    date = datetime.datetime.strptime(found.group(1), "%d %B %Y").date()
    if (today - date).days > 60:
        return f"warning: the roadmap was last updated {found.group(1)}"
    return None
