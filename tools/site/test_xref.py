"""The hand-written Mod Development pages link to the reference in a way that breaks the build when a name goes away."""
import glob
import os
import re
import unittest

PAGES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "mod-development")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,}).*?^ {0,3}\1[`~]* *$", re.M | re.S)
# A typed address of a reference page: only an "info" line when the page is gone.
TYPED = re.compile(r"(?:\]\(|\]:\s*|href=[\"'])[^)\s\"']*reference/toolkit/[^)\s\"']*\.html")


def pages():
    found = {}
    for path in glob.glob(os.path.join(PAGES, "*.md")) + glob.glob(os.path.join(PAGES, "includes", "*.md")):
        with open(path, encoding="utf-8") as f:
            found[os.path.basename(path)] = f.read()
    return found


class Xref(unittest.TestCase):
    def test_no_uid_shorthand(self):
        """An unknown uid written as @Uid gives no warning; the text just stays as typed."""
        for name, text in pages().items():
            with self.subTest(page=name):
                self.assertNotIn("@ModdingToolkit.", FENCE.sub("", text))

    def test_no_typed_reference_address(self):
        """Write [`Name`](xref:Full.Uid) instead."""
        for name, text in pages().items():
            with self.subTest(page=name):
                self.assertEqual(TYPED.findall(text), [])


if __name__ == "__main__":
    unittest.main()
