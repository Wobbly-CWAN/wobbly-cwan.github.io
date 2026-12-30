import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_manuals as fm  # noqa: E402
import manual  # noqa: E402

MOD = {"id": "Tool", "resources": {"manual": "https://github.com/own/Tool/tree/HEAD/docs"},
       "download": "https://github.com/own/Tool/releases/download/v1.0/a.zip"}


class Fake:
    """A source out of a dict of {path below docs/: bytes}."""

    def __init__(self, files, commit="a" * 40, fails=None, extra=()):
        self.files, self.sha, self.fails, self.extra, self.calls = files, commit, fails, list(extra), []

    def commit(self):
        self.calls.append("commit")
        if self.fails:
            raise self.fails
        return self.sha

    def listing(self, commit, folder):
        self.calls.append(f"list {folder}")
        below = folder[len("docs"):].strip("/")
        found, folders = [], set()
        for path, data in self.files.items():
            head, _, name = path.rpartition("/")
            if head == below:
                found.append({"name": name, "type": "file", "size": len(data), "ref": path})
            elif not below and head:
                folders.add(head.split("/")[0])
        found += [{"name": n, "type": "dir", "size": 0, "ref": None} for n in sorted(folders)]
        return found + (self.extra if not below else [])

    def read(self, entry, cap):
        self.calls.append("read " + entry["ref"])
        return self.files[entry["ref"]]


class FetchTest(unittest.TestCase):
    FILES = {"README.md": b"# T\n", "b.MD": b"x", "images/a.png": b"png"}

    def setUp(self):
        self.out = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.out)

    def run_one(self, origin, mod=MOD, config={}):
        with contextlib.redirect_stdout(io.StringIO()) as said:
            counts = fm.run({mod["id"]: mod} if mod else {}, config, self.out, lambda *a: origin)
        return counts, said.getvalue()

    def have(self, name="Tool"):
        base = os.path.join(self.out, name, "files")
        return sorted(os.path.relpath(os.path.join(d, n), base) for d, _, names in os.walk(base) for n in names)

    def info(self):
        with open(os.path.join(self.out, "Tool", "manual.json")) as f:
            return json.load(f)

    def test_fetched_then_unchanged_then_moved_tag(self):
        counts, _ = self.run_one(Fake(self.FILES))
        self.assertEqual(counts["fetched"], 1)
        self.assertEqual(self.have(), ["README.md", "b.MD", "images/a.png"])
        info = self.info()
        self.assertEqual((info["recipe"], info["tag"], info["folder"], info["commit"]), (1, "v1.0", "docs", "a" * 40))
        again = Fake(self.FILES)
        self.assertEqual(self.run_one(again)[0]["unchanged"], 1)
        self.assertEqual(again.calls, ["commit"])
        moved = Fake({"README.md": b"# New\n"}, commit="b" * 40)
        self.assertEqual(self.run_one(moved)[0]["fetched"], 1)
        self.assertEqual(self.have(), ["README.md"])
        self.assertEqual(os.listdir(self.out), ["Tool"])

    def test_a_moved_tag_is_said(self):
        _, said = self.run_one(Fake(self.FILES))
        self.assertNotIn("now points at another commit", said)
        moved = {"README.md": b"# New\n"}
        counts, said = self.run_one(Fake(moved, commit="b" * 40))
        self.assertEqual(counts["fetched"], 1)
        with open(os.path.join(self.out, "Tool", "files", "README.md"), "rb") as f:
            self.assertEqual(f.read(), b"# New\n")
        self.assertIn("now points at another commit", said)
        counts, said = self.run_one(Fake(moved, commit="b" * 40))
        self.assertEqual(counts["unchanged"], 1)
        self.assertNotIn("now points at another commit", said)

    def test_transient_keeps_the_last_good_copy(self):
        self.run_one(Fake(self.FILES))
        counts, said = self.run_one(Fake({}, fails=fm.Transient("HTTP 500")))
        self.assertEqual(counts["kept"], 1)
        self.assertIn("warning: Tool: not fetched (the last copy stays)", said)
        self.assertEqual(self.have(), ["README.md", "b.MD", "images/a.png"])

        class Halfway(Fake):
            def read(self, entry, cap):
                if entry["ref"] != "README.md":
                    raise fm.Transient("reset")
                return b"# New\n"

        counts, _ = self.run_one(Halfway(self.FILES, commit="b" * 40))
        self.assertEqual((counts["kept"], self.info()["commit"]), (1, "a" * 40))
        self.assertEqual(os.listdir(self.out), ["Tool"])

    def test_not_there_deletes_it(self):
        for origin in (Fake({}, fails=fm.NotFound("404")), Fake({"other.md": b"x"}, commit="c" * 40)):
            self.run_one(Fake(self.FILES))
            counts, said = self.run_one(origin)
            self.assertEqual(counts["dropped"], 1)
            self.assertIn("warning: Tool:", said)
            self.assertEqual(os.listdir(self.out), [])

    def test_gone_from_the_catalog_or_switched_off(self):
        for mod, config in ((None, {}), (MOD, {"manuals_off": ["Tool"]}), (dict(MOD, resources={}), {})):
            self.run_one(Fake(self.FILES))
            unused = Fake(self.FILES)
            self.assertEqual(self.run_one(unused, mod, config)[0]["dropped"], 1)
            self.assertEqual((os.listdir(self.out), unused.calls), ([], []))

    def test_only_folders_it_made_are_removed(self):
        os.makedirs(os.path.join(self.out, "Mine"))
        os.makedirs(os.path.join(self.out, ".tmp-Tool", "files"))
        with open(os.path.join(self.out, ".tmp-Tool", "manual.json"), "w") as f:
            f.write("{")
        self.run_one(Fake({}, fails=fm.Transient("x")))
        self.assertEqual(os.listdir(self.out), ["Mine"])

    def test_names_and_kinds_that_are_skipped(self):
        files = dict(self.FILES, **{'a"b.md': b"x", "..md": b"x", "x" * 78 + ".md": b"x", "tool.exe": b"x",
                                    "images/deep.md": b"x", "images/a.svg": b"x"})
        extra = [{"name": "link.md", "type": "symlink", "size": 1, "ref": "link"},
                 {"name": "sub.md", "type": "submodule", "size": 1, "ref": "sub"},
                 {"name": "../up.md", "type": "file", "size": 1, "ref": "up"},
                 {"name": "a/b.md", "type": "file", "size": 1, "ref": "ab"}]
        self.run_one(Fake(files, extra=extra))
        self.assertEqual(self.have(), ["README.md", "b.MD", "images/a.png"])
        self.assertFalse(fm.NAME_RE.match("x" * 81))
        self.assertTrue(fm.NAME_RE.match("x" * 80))

    def test_reserved_names_are_not_fetched(self):
        self.run_one(Fake(dict(self.FILES, **{"script-calls.md": b"x", "Lua-Builtins.md": b"x"})))
        self.assertEqual(self.have(), ["README.md", "b.MD", "images/a.png"])

    def test_each_limit_one_over(self):
        many = lambda n, ext, size=1: {f"f{i}{ext}": b"x" * size for i in range(n)}
        cases = {
            "entries": many(fm.MAX_LISTED, ".txt"),
            "pages": many(fm.MAX_PAGES, ".md"),
            "one page": {"big.md": b"x" * (fm.MAX_PAGE + 1)},
            "all pages": many(6, ".md", fm.MAX_PAGES_TOTAL // 6 + 1),
            "pictures": many(fm.MAX_PICTURES + 1, ".png"),
            "one picture": {"big.png": b"x" * (fm.MAX_PICTURE + 1)},
            "all pictures": many(9, ".png", fm.MAX_PICTURES_TOTAL // 9 + 1),
        }
        for what, files in cases.items():
            self.run_one(Fake(self.FILES))
            counts, said = self.run_one(Fake(dict(files, **{"README.md": b"# T\n"}), commit="d" * 40))
            self.assertEqual((counts["dropped"], os.listdir(self.out)), (1, []), what + said)
        self.assertEqual(self.run_one(Fake(dict(many(29, ".md"), **{"README.md": b"# T"})))[0]["fetched"], 1)

    def test_run_out_of_time_keeps(self):
        self.run_one(Fake(self.FILES))
        real, fm.RUN_DEADLINE = fm.RUN_DEADLINE, -1
        self.addCleanup(setattr, fm, "RUN_DEADLINE", real)
        unused = Fake(self.FILES)
        self.assertEqual((self.run_one(unused)[0]["kept"], unused.calls), (1, []))


class GitHubTest(unittest.TestCase):
    """GitHub answers, with fetch replaced: no network."""

    def origin(self, answer):
        real, self.asked = fm.fetch, []

        def fake(url, headers, cap, deadline):
            self.asked.append((url, headers["Accept"]))
            if isinstance(answer, Exception):
                raise answer
            return answer

        fm.fetch = fake
        self.addCleanup(setattr, fm, "fetch", real)
        return fm.GitHub(manual.Repo("own", "Tool", "docs", "v1/x", "u"), time.monotonic() + 60)

    def test_addresses(self):
        self.assertEqual(self.origin(b"a" * 40 + b"\n").commit(), "a" * 40)
        self.assertEqual(self.asked, [("https://api.github.com/repos/own/Tool/commits/v1%2Fx",
                                       "application/vnd.github.sha")])
        listing = self.origin(b'[{"name":"a.md","type":"file","size":1,"url":"https://api.github.com/x"}]')
        self.assertEqual(listing.listing("c" * 40, "docs")[0]["ref"], "https://api.github.com/x")
        self.assertEqual(self.asked[0][0], f"https://api.github.com/repos/own/Tool/contents/docs?ref={'c' * 40}")

    def test_outcomes(self):
        url = "https://api.github.com/repos/own/Tool/commits/v1%2Fx"
        for answer, wanted in ((fm.NotFound(url), fm.NotFound), (fm.Transient(f"HTTP 422 for {url}"), fm.NotFound),
                               (fm.Transient(f"HTTP 403 for {url}"), fm.Transient), (b"<html>", fm.Transient),
                               (fm.EntryRejected("redirect to non-https URL refused"), fm.Transient),
                               (fm.EntryRejected("too big: x"), fm.OverLimit)):
            with self.assertRaises(wanted):
                self.origin(answer).commit()
        with self.assertRaises(fm.Transient):
            self.origin(b"{").listing("c" * 40, "docs")
        with self.assertRaises(fm.NotFound):
            self.origin(b"{}").listing("c" * 40, "docs")
        with self.assertRaises(fm.Transient):
            self.origin(b"").read({"name": "a", "ref": "https://evil.example/a"}, 10)

    def test_fetch_refuses_other_than_https(self):
        with self.assertRaises(fm.EntryRejected):
            fm.fetch("http://api.github.com/x", {}, 10, time.monotonic() + 5)


class RedirectTest(unittest.TestCase):
    """As CWAN-NetKAN/scripts/test_media.py."""

    def test_redirect_handler_refuses_http(self):
        class H(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(302)
                self.send_header("Location", f"http://127.0.0.1:{self.server.server_port}/b")
                self.end_headers()

            def log_message(self, *a):
                pass

        server = HTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with self.assertRaises(fm.InsecureRedirect):
                fm.build_opener().open(f"http://127.0.0.1:{server.server_port}/a", timeout=5)
        finally:
            server.shutdown()
            server.server_close()

    def test_authorization_dropped_on_cross_host_redirect(self):
        h = fm.HttpsOnlyRedirectHandler()
        req = urllib.request.Request("https://api.github.com/x", headers={"Authorization": "Bearer secret"})
        other = h.redirect_request(req, None, 302, "Found", {}, "https://objects.example.com/y")
        self.assertFalse(other.has_header("Authorization"))
        same = h.redirect_request(req, None, 302, "Found", {}, "https://api.github.com/z")
        self.assertEqual(same.get_header("Authorization"), "Bearer secret")
        with self.assertRaises(fm.InsecureRedirect):
            h.redirect_request(req, None, 302, "Found", {}, "http://api.github.com/z")


class CheckoutTest(unittest.TestCase):
    """--local, on a throwaway repository."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.repo = os.path.join(self.tmp, "Tool")
        os.makedirs(os.path.join(self.repo, "docs", "images"))
        self.write("docs/README.md", "# T\n")
        self.write("docs/images/a.png", "png")
        self.write("secret.md", "no\n")
        os.symlink("../secret.md", os.path.join(self.repo, "docs", "link.md"))
        self.git("init", "-q")
        self.git("add", "-A")
        self.git("update-index", "--add", "--cacheinfo", f"160000,{'1' * 40},docs/sub.md")
        self.git("commit", "-q", "-m", "x")
        self.git("tag", "v1.0")
        self.meta, self.out = os.path.join(self.tmp, "meta"), os.path.join(self.tmp, "_manuals")
        os.makedirs(os.path.join(self.meta, "Tool"))
        with open(os.path.join(self.meta, "Tool", "Tool-1.0.ckan"), "w") as f:
            json.dump({"identifier": "Tool", "name": "Tool", "version": "1.0", "abstract": "a.",
                       "resources": MOD["resources"], "download": MOD["download"]}, f)
        with open(os.path.join(self.meta, "delisted.json"), "w") as f:
            f.write("{}")

    def write(self, rel, text):
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)

    def git(self, *args):
        subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@example.org",
                        "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false", *args], check=True, capture_output=True)

    def main(self, *args):
        with contextlib.redirect_stdout(io.StringIO()) as said:
            fm.main(["--meta", self.meta, "--out", self.out, "--local", self.tmp, *args])
        return said.getvalue()

    def test_tag_and_ref(self):
        self.write("docs/README.md", "# Later\n")
        self.git("commit", "-q", "-a", "-m", "y")
        self.assertIn("manuals: 1 fetched, 0 kept, 0 unchanged, 0 dropped", self.main())
        files = os.path.join(self.out, "Tool", "files")
        with open(os.path.join(files, "README.md")) as f:
            self.assertEqual(f.read(), "# T\n")
        self.assertEqual(sorted(os.listdir(files)), ["README.md", "images"])
        self.assertIn("1 unchanged", self.main())
        self.assertIn("1 fetched", self.main("--ref", "Tool=HEAD"))
        with open(os.path.join(files, "README.md")) as f:
            self.assertEqual(f.read(), "# Later\n")
        said = self.main("--ref", "Tool=--output=x")
        self.assertIn("warning: Tool:", said)
        self.assertIn("1 dropped", said)

    def test_missing_checkout_is_not_there(self):
        shutil.rmtree(self.repo)
        self.assertIn("warning: Tool: no manual at v1.0", self.main())
        self.assertEqual(os.listdir(self.out), [])

    def test_unreadable_meta_fails(self):
        with self.assertRaises(OSError):
            fm.main(["--meta", os.path.join(self.tmp, "absent"), "--out", self.out])


if __name__ == "__main__":
    unittest.main()
