import json
import os
import sys
import tempfile
import unittest
import urllib.error
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import publish  # noqa: E402

NEW = {"toolkit": "a" * 40}
OLD = {"toolkit": "b" * 40}


class RunTest(unittest.TestCase):
    def go(self, event, results, pins="live.json", commits=(NEW, OLD)):
        self.built, self.asked = [], 0
        results, commits = iter(results), iter(commits)

        def build(found):
            self.built.append(found)
            return next(results)

        def live():
            self.asked += 1
            return pins

        return publish.run(event, build, live, lambda: next(commits))

    def test_all_good(self):
        self.assertEqual(self.go("schedule", [True])[:2], (0, False))
        self.assertEqual(self.built, [None])

    def test_bad_release_on_push(self):
        self.assertEqual(self.go("push", [False])[:2], (1, False))
        self.assertEqual((self.built, self.asked), ([None], 0))

    def test_bad_release_on_the_daily_run(self):
        self.assertEqual(self.go("schedule", [False, True])[:2], (0, True))
        self.assertEqual(self.built, [None, "live.json"])

    def test_bad_release_on_a_run_by_hand(self):
        self.assertEqual(self.go("workflow_dispatch", [False, True])[:2], (0, True))

    def test_fetching_failed(self):
        self.assertEqual(self.go("schedule", [False, True], commits=({}, OLD))[:2], (0, True))

    def test_passing_fault(self):
        self.assertEqual(self.go("schedule", [False, True], commits=(NEW, NEW))[:2], (0, False))

    def test_both_fail(self):
        self.assertEqual(self.go("schedule", [False, False])[:2], (1, False))

    def test_no_live_versions(self):
        self.assertEqual(self.go("schedule", [False], pins=None)[:2], (1, False))
        self.assertEqual(self.built, [None])


class FilesTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name

    def write(self, path, text):
        path = os.path.join(self.folder, path)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def test_why_is_one_short_line(self):
        found = publish.one_line("error: bad\n::error::worse\r\x1b" + "x" * 300)
        self.assertEqual(len(found), 200)
        self.assertNotIn("\n", found)
        self.assertNotIn("\x1b", found)

    def test_reason(self):
        self.write("build.log", "note: fine\nwarning: WobblyScript: script calls left out: x\n")
        self.write("check.log", "ERROR: later\n")
        self.assertEqual(publish.reason(self.folder), "warning: WobblyScript: script calls left out: x")
        self.assertEqual(publish.reason(os.path.join(self.folder, "none")), "")

    def test_reason_skips_the_count_of_a_good_step(self):
        self.write("build.log", "    0 error(s)\n")
        self.write("check.log", "ERROR: broken link\n")
        self.assertEqual(publish.reason(self.folder), "ERROR: broken link")

    def test_live_site_unreachable_or_not_a_list(self):
        out = os.path.join(self.folder, "live.json")
        with mock.patch("urllib.request.urlopen", side_effect=urllib.error.URLError("down")):
            self.assertIsNone(publish.fetch("https://example.org", out))
        for data in (b"{}", b"<html>", b"[" + b" " * publish.LIMIT + b"]"):
            answer = mock.MagicMock()
            answer.__enter__.return_value.read.side_effect = lambda n, data=data: data[:n]
            with mock.patch("urllib.request.urlopen", return_value=answer):
                self.assertIsNone(publish.fetch("https://example.org", out))
        answer.__enter__.return_value.read.side_effect = lambda n: b'[{"id": "toolkit"}]'
        with mock.patch("urllib.request.urlopen", return_value=answer):
            self.assertEqual(publish.fetch("https://example.org/", out), out)

    def test_commits_and_lines_left_out(self):
        self.assertEqual((publish.commits(self.folder), publish.left_out(self.folder)), ({}, ""))
        self.write("_src/versions.json", json.dumps([{"id": "toolkit", "commit": "c"}]))
        self.write("_src/lines-failed", "toolkit 0.6 (v0.6.0)\ntoolkit 0.5 (v0.5.0)\n")
        self.assertEqual(publish.commits(self.folder), {"toolkit": "c"})
        self.assertEqual(publish.left_out(self.folder), "toolkit 0.6 (v0.6.0), toolkit 0.5 (v0.5.0)")


if __name__ == "__main__":
    unittest.main()
