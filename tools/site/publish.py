#!/usr/bin/env python3
"""Builds what the Site workflow publishes, so that one bad release never stops the daily publish.

The latest releases are built first. A push publishes only what builds. On the daily run or a run by hand, a
failure is followed by a second build with the versions the live site names in its versions.json: the catalog,
mods and manuals are today's, our references stay at the last good version.

    python3 -I -B tools/site/publish.py --event <event> --base-url <live site> --logs <folder>

Writes held, why and lines (the older versions left out) to $GITHUB_OUTPUT.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import urllib.request

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
LIMIT = 64 * 1024
# Not "0 error(s)", which DocFX prints after every good step.
WRONG = re.compile(r"^ERROR|^fatal:|^FAIL:|^\w*Error:|script calls left out|\berror(?: [A-Z]+[0-9]+)? ?:")


def run(event, build, live, tried):
    """(exit code, held, why). build(pins or None) -> bool; live() -> path of the live versions.json or None;
    tried() -> {id: commit} of the build just made, {} when it got no further than fetching."""
    if build(None):
        return 0, False, ""
    if event == "push":
        return 1, False, "a push publishes only what builds"
    first = tried()
    pins = live()
    if pins is None:
        return 1, False, "no versions.json on the live site"
    if not build(pins):
        return 1, False, "the last good versions don't build either"
    held = first != tried()
    return 0, held, "held at the last good versions" if held else "the second try worked"


def one_line(text):
    """Fit for a line of $GITHUB_OUTPUT: one line, no control characters, at most 200 characters."""
    return "".join(c for c in text if c.isprintable())[:200]


def reason(logs):
    """The first line of a try's logs that says what was wrong, or ""."""
    for name in ("build.log", "check.log"):
        try:
            with open(os.path.join(logs, name), encoding="utf-8", errors="replace") as f:
                for line in f:
                    if WRONG.search(line):
                        return one_line(line.strip())
        except FileNotFoundError:
            pass
    return ""


def fetch(base_url, out):
    """The live versions.json saved to out, or None when there is no usable one."""
    try:
        with urllib.request.urlopen(f"{base_url.rstrip('/')}/versions.json", timeout=20) as answer:
            data = answer.read(LIMIT + 1)
        if len(data) > LIMIT or not isinstance(json.loads(data), list):
            return None
    except (OSError, ValueError):
        return None
    with open(out, "wb") as f:
        f.write(data)
    return out


def commits(root=ROOT):
    """{id: commit} of the last build's _src/versions.json."""
    try:
        with open(os.path.join(root, "_src", "versions.json"), encoding="utf-8") as f:
            return {entry["id"]: entry["commit"] for entry in json.load(f)}
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def left_out(root=ROOT):
    """The older versions the last build couldn't make, as one line."""
    try:
        with open(os.path.join(root, "_src", "lines-failed"), encoding="utf-8", errors="replace") as f:
            return one_line(", ".join(row.strip() for row in f if row.strip()))
    except OSError:
        return ""


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for name in ("event", "base-url", "logs"):
        p.add_argument(f"--{name}", required=True)
    args = p.parse_args(argv)
    logs = os.path.abspath(args.logs)
    tries = iter(("first", "second"))

    def build(pins):
        folder = os.path.join(logs, next(tries))
        os.makedirs(folder, exist_ok=True)
        command = [os.path.join(ROOT, "tools", "ci-build.sh")] + (["--pins", pins] if pins else [])
        print(f"publish: building into {folder}" + (" with the live site's versions" if pins else ""), flush=True)
        return subprocess.run(command, env={**os.environ, "LOGS": folder}).returncode == 0

    os.makedirs(logs, exist_ok=True)
    code, held, why = run(args.event, build, lambda: fetch(args.base_url, os.path.join(logs, "live.json")), commits)
    first = reason(os.path.join(logs, "first"))
    why = one_line(f"{why}: {first}" if why and first else why)
    lines = left_out() if code == 0 else ""
    if why:
        print(f"publish: {why}")
    if lines:
        print(f"publish: older versions left out: {lines}")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"held={str(held).lower()}\nwhy={why}\nlines={lines}\n")
    return code


if __name__ == "__main__":
    sys.exit(main())
