#!/usr/bin/env python3
"""Copies the mods' manuals from the tags of their newest releases. The only part of the site that reads GitHub.

    fetch_manuals.py --meta <CWAN-meta> --out _manuals [--local <folder of checkouts>] [--ref <Id>=<git ref>]...

_manuals/ is the cache and the last good copy in one: a failed fetch leaves a mod's folder as it was.
Every problem with one mod is a "warning: <Id>:" line. It exits 0 unless the arguments or --meta are wrong.
"""
import argparse
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from urllib.parse import quote, urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build  # noqa: E402
import manual  # noqa: E402

RECIPE = 1
MAX_LISTED = 200
MAX_PAGES = 30
MAX_PAGE = 200 * 1024
MAX_PAGES_TOTAL = 1024 * 1024
MAX_PICTURES = 40
MAX_PICTURE = 5 * 1024 * 1024
MAX_PICTURES_TOTAL = 40 * 1024 * 1024
MAX_FOLDERS = 5
MOD_DEADLINE = 120
RUN_DEADLINE = 10 * 60
MAX_LISTING = 1024 * 1024  # the bytes of one API answer

ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]*\Z")
NAME_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._ -]{0,79}\Z")

# ---------------------------------------------------------------- fetching
# The exceptions, the redirect handler, fetch and the headers are from CWAN-NetKAN/scripts/media.py (CC0),
# with the byte cap and the deadline made arguments.
USER_AGENT = "CWAN-site-manuals"
TIMEOUT = 30
FETCH_DEADLINE = 60


class NotFound(Exception):
    """HTTP 404: the thing is absent."""


class EntryRejected(Exception):
    """Too big, or not https."""


class Transient(Exception):
    """Any other fetch failure: keep the last good copy."""


class OverLimit(Exception):
    """The manual breaks one of the limits above."""


class InsecureRedirect(urllib.error.URLError):
    pass


class HttpsOnlyRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urlsplit(newurl).scheme != "https":
            raise InsecureRedirect(f"redirect to non-https URL refused: {newurl}")
        new = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new is not None and urlsplit(newurl).hostname != urlsplit(req.full_url).hostname:
            new.remove_header("Authorization")
        return new


def build_opener():
    return urllib.request.build_opener(HttpsOnlyRedirectHandler)


def fetch(url, headers, cap, deadline):
    """GET url over https and return the body. Raises NotFound, EntryRejected or Transient."""
    try:
        parts = urlsplit(url)
        host = parts.hostname
    except ValueError as e:
        raise EntryRejected(f"malformed URL: {url!r}") from e
    if parts.scheme != "https" or not host:
        raise EntryRejected(f"not an https URL: {url}")
    hdrs = {"User-Agent": USER_AGENT}
    hdrs.update(headers)
    deadline = min(deadline, time.monotonic() + FETCH_DEADLINE)
    left = deadline - time.monotonic()
    if left <= 0:
        raise Transient(f"out of time before {url}")
    try:
        req = urllib.request.Request(url, headers=hdrs)
        with build_opener().open(req, timeout=min(TIMEOUT, left)) as resp:
            length = resp.headers.get("Content-Length")
            if length and length.isdigit() and int(length) > cap:
                raise EntryRejected(f"too big: {url}")
            chunks, total = [], 0
            while True:
                if time.monotonic() > deadline:
                    raise Transient(f"out of time: {url}")
                chunk = resp.read(65536)
                if not chunk:
                    break
                total += len(chunk)
                if total > cap:
                    raise EntryRejected(f"too big: {url}")
                chunks.append(chunk)
            return b"".join(chunks)
    except (EntryRejected, Transient):
        raise
    except InsecureRedirect as e:
        raise EntryRejected(str(e)) from e
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise NotFound(url) from e
        raise Transient(f"HTTP {e.code} for {url}") from e
    except ValueError as e:
        raise EntryRejected(f"bad URL {url!r}: {e}") from e
    except OSError as e:
        # URLError, timeouts and TLS errors are OSError subclasses
        raise Transient(f"{type(e).__name__} for {url}: {e}") from e
    except Exception as e:  # http.client.HTTPException and friends
        raise Transient(f"{type(e).__name__} for {url}: {e}") from e


def gh_headers(accept="application/vnd.github+json"):
    token = os.environ.get("GITHUB_TOKEN")
    h = {"Accept": accept}
    if token:
        h["Authorization"] = f"Bearer {token}"
    return h


# ---------------------------------------------------------------- sources
# commit() -> the tag's commit; listing(commit, folder) -> [{"name", "type", "size", "ref"}];
# read(entry, cap) -> bytes. NotFound, Transient and OverLimit say what went wrong.
class GitHub:
    def __init__(self, source, deadline):
        self.base = f"https://api.github.com/repos/{quote(source.owner)}/{quote(source.repo)}"
        self.tag, self.deadline = source.tag, deadline

    def get(self, url, accept, cap):
        try:
            return fetch(url, gh_headers(accept), cap, self.deadline)
        except EntryRejected as e:
            if str(e).startswith("too big"):
                raise OverLimit(str(e)) from e
            raise Transient(str(e)) from e

    def commit(self):
        url = f"{self.base}/commits/{quote(self.tag, safe='')}"
        try:
            body = self.get(url, "application/vnd.github.sha", 1024)
        except Transient as e:  # this call answers 422, not 404, for a tag that isn't there
            if str(e) == f"HTTP 422 for {url}":
                raise NotFound(url) from e
            raise
        found = body.decode("ascii", errors="replace").strip()
        if not re.fullmatch(r"[0-9a-f]{40}", found):
            raise Transient(f"no commit id from {url}")
        return found

    def listing(self, commit, folder):
        url = f"{self.base}/contents/{quote(folder)}?ref={commit}"
        body = self.get(url, "application/vnd.github+json", MAX_LISTING)
        try:
            data = json.loads(body)
        except ValueError as e:
            raise Transient(f"bad JSON from {url}") from e
        if not isinstance(data, list):
            raise NotFound(f"not a folder: {url}")
        return [{"name": i.get("name"), "type": i.get("type"), "size": i.get("size"), "ref": i.get("url")}
                for i in data if isinstance(i, dict)]

    def read(self, entry, cap):
        url = entry["ref"]
        if not isinstance(url, str) or not url.startswith("https://api.github.com/"):
            raise Transient(f"a download address that isn't GitHub's API for {entry['name']!r}")
        return self.get(url, "application/vnd.github.raw", cap)


class Checkout:
    """A local git checkout: no network."""

    def __init__(self, path, ref, deadline):
        self.path, self.ref, self.deadline = path, ref, deadline

    def git(self, *args):
        if not os.path.isdir(self.path):
            raise NotFound(f"no checkout at {self.path}")
        left = self.deadline - time.monotonic()
        if left <= 0:
            raise Transient("out of time")
        try:
            done = subprocess.run(["git", "-C", self.path, *args], capture_output=True, timeout=left)
        except (OSError, subprocess.TimeoutExpired) as e:
            raise Transient(f"git: {e}") from e
        if done.returncode:
            raise NotFound(f"git {args[0]} found nothing for {self.ref}")
        return done.stdout

    def commit(self):
        return self.git("rev-parse", "--verify", "--end-of-options", self.ref + "^{commit}").decode().strip()

    def listing(self, commit, folder):
        out = []
        for line in self.git("ls-tree", "-z", "-l", commit, "--", folder + "/").split(b"\0"):
            if not line:
                continue
            about, path = line.split(b"\t", 1)
            mode, kind, sha, size = about.decode().split()
            kind = {"100644": "file", "100755": "file", "120000": "symlink", "160000": "submodule",
                    "040000": "dir"}.get(mode, kind)
            out.append({"name": path.decode("utf-8", errors="replace").rsplit("/", 1)[-1], "type": kind,
                        "size": int(size) if size.isdigit() else 0, "ref": sha})
        if not out:
            raise NotFound(f"no folder {folder}")
        return out

    def read(self, entry, cap):
        if entry["size"] > cap:
            raise OverLimit(f"too big: {entry['name']}")
        return self.git("cat-file", "blob", entry["ref"])


def is_page(path):
    return "/" not in path and path.lower().endswith(".md") and not manual.is_reserved(path)


def pick(source, commit, folder):
    """[(path below the folder, entry)] of the manual's files, within the limits."""
    def usable(entries):
        if len(entries) > MAX_LISTED:
            raise OverLimit(f"more than {MAX_LISTED} entries in a folder")
        return [e for e in entries if isinstance(e["name"], str) and NAME_RE.match(e["name"])]

    top = usable(source.listing(commit, folder))
    files = [(e["name"], e) for e in top if e["type"] == "file"
             and (is_page(e["name"]) or e["name"].lower().endswith(manual.PICTURE_EXTS))]
    for sub in sorted((e["name"] for e in top if e["type"] == "dir"))[:MAX_FOLDERS]:
        for e in usable(source.listing(commit, f"{folder}/{sub}")):
            if e["type"] == "file" and e["name"].lower().endswith(manual.PICTURE_EXTS):
                files.append((f"{sub}/{e['name']}", e))
    if not manual.page_names([p for p, _ in files])[0]:
        raise NotFound("no README.md or index.md in the folder")
    pages = [(p, e) for p, e in files if is_page(p)]
    pictures = [(p, e) for p, e in files if not is_page(p)]
    for what, group, count, one, total in (("page", pages, MAX_PAGES, MAX_PAGE, MAX_PAGES_TOTAL),
                                           ("picture", pictures, MAX_PICTURES, MAX_PICTURE, MAX_PICTURES_TOTAL)):
        if len(group) > count:
            raise OverLimit(f"more than {count} {what}s")
        sizes = [e["size"] if isinstance(e["size"], int) else 0 for _, e in group]
        if any(s > one for s in sizes):
            raise OverLimit(f"a {what} over {one} bytes")
        if sum(sizes) > total:
            raise OverLimit(f"{what}s over {total} bytes together")
    return files


# ---------------------------------------------------------------- the cache
def cached(out, ident):
    """manual.json of a folder this tool made, else None."""
    home = os.path.join(out, ident)
    if not ID_RE.match(ident) or os.path.islink(home):
        return None
    try:
        with open(os.path.join(home, "manual.json"), encoding="utf-8") as f:
            info = json.load(f)
    except (OSError, ValueError):
        return None
    return info if isinstance(info, dict) and "recipe" in info else None


def remove(path):
    if os.path.isdir(path) and not os.path.islink(path):
        shutil.rmtree(path)


def fetch_one(ident, source, origin, out):
    """"fetched" or "unchanged"."""
    commit = origin.commit()
    info = {"recipe": RECIPE, "id": ident, "owner": source.owner, "repo": source.repo, "folder": source.folder,
            "tag": source.tag, "commit": commit}
    old = cached(out, ident)
    if old and all(old.get(k) == v for k, v in info.items()):
        return "unchanged"
    if old and old.get("tag") == source.tag and old.get("commit") != commit:
        print(f"warning: {ident}: the tag {source.tag} now points at another commit "
              f"({str(old.get('commit'))[:12]} before, {commit[:12]} now); the manual is fetched again")
    files = pick(origin, commit, source.folder)
    tmp = os.path.join(out, f".tmp-{ident}")
    remove(tmp)
    info["files"], totals = [], {True: 0, False: 0}
    for path, entry in files:
        page = is_page(path)
        data = origin.read(entry, MAX_PAGE if page else MAX_PICTURE)
        totals[page] += len(data)
        if len(data) > (MAX_PAGE if page else MAX_PICTURE) or \
                totals[page] > (MAX_PAGES_TOTAL if page else MAX_PICTURES_TOTAL):
            raise OverLimit(f"{path} is over a limit")
        target = os.path.join(tmp, "files", path)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "wb") as f:
            f.write(data)
        info["files"].append({"path": path, "size": len(data)})
    with open(os.path.join(tmp, "manual.json"), "w", encoding="utf-8") as f:
        json.dump(info, f, indent=1)
    home, aside = os.path.join(out, ident), os.path.join(out, f".tmp-old-{ident}")
    remove(aside)
    if os.path.lexists(home):
        os.rename(home, aside)
    os.rename(tmp, home)
    remove(aside)
    return "fetched"


def run(mods, config, out, make_origin):
    """make_origin(ident, source, deadline) -> a source. Returns the counts."""
    os.makedirs(out, exist_ok=True)
    for name in os.listdir(out):  # what a killed run left half written
        if name.startswith(".tmp-") and ID_RE.match(name[len(".tmp-"):]):
            remove(os.path.join(out, name))
    counts = dict.fromkeys(("fetched", "kept", "unchanged", "dropped"), 0)

    def drop(ident):
        if cached(out, ident):
            remove(os.path.join(out, ident))
            counts["dropped"] += 1

    wanted, began = {}, time.monotonic()
    for ident, mod in sorted(mods.items()):
        source = manual.source_of(mod, config)
        if isinstance(source, manual.Repo) and ID_RE.match(ident) and source.repo not in (".", ".."):
            wanted[ident] = source
    for ident in sorted(os.listdir(out)):
        if ident not in wanted:
            drop(ident)
    for ident, source in wanted.items():
        now = time.monotonic()
        try:
            if now - began > RUN_DEADLINE:
                raise Transient("the run is out of time")
            counts[fetch_one(ident, source, make_origin(ident, source, now + MOD_DEADLINE), out)] += 1
        except (NotFound, OverLimit) as e:
            print(f"warning: {ident}: no manual at {source.tag}: {e}")
            drop(ident)
        except Exception as e:  # network trouble, and anything unforeseen: the last good copy stays
            has = cached(out, ident) is not None
            print(f"warning: {ident}: not fetched ({'the last copy stays' if has else 'no copy yet'}): "
                  f"{type(e).__name__}: {e}")
            counts["kept"] += has
        with contextlib.suppress(OSError):
            remove(os.path.join(out, f".tmp-{ident}"))
    return counts


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--meta", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--local", help="a folder of git checkouts to read in place of GitHub")
    parser.add_argument("--ref", action="append", default=[], metavar="ID=REF",
                        help="with --local: read this ref for this mod, not its release tag")
    args = parser.parse_args(argv)
    refs = dict(r.split("=", 1) for r in args.ref if "=" in r)
    if len(refs) != len(args.ref) or (args.ref and not args.local):
        parser.error("--ref takes <Id>=<git ref>, once per mod, and only with --local")

    import yaml
    with open(os.path.join(build.ROOT, "data", "site.yml"), encoding="utf-8") as f:
        config = yaml.safe_load(f)
    with contextlib.redirect_stdout(io.StringIO()):  # build.py's notes on taglines
        mods = build.modules(args.meta, config)

    def origin(ident, source, deadline):
        if args.local:
            return Checkout(os.path.join(args.local, source.repo), refs.get(ident, source.tag), deadline)
        return GitHub(source, deadline)

    counts = run(mods, config, args.out, origin)
    print("manuals: " + ", ".join(f"{n} {what}" for what, n in counts.items()))


if __name__ == "__main__":
    main()
