"""lua_calls.py: the list of calls with other names, with invented ones."""
import os
import tempfile
import unittest

import lua_calls


class OldNames(unittest.TestCase):
    def read(self, data):
        with tempfile.TemporaryDirectory() as source:
            os.mkdir(os.path.join(source, "docs"))
            if data is not None:
                with open(os.path.join(source, "docs", "old-names.tsv"), "wb") as f:
                    f.write(data if isinstance(data, bytes) else data.encode())
            return lua_calls.old_names(source)

    def test_good(self):
        rows, notes = self.read("old\tnew\r\nhorn.blow\tlamp:flash()\r\nevent horn_blown\tAsk the lamp instead.\r\n")
        self.assertEqual(rows, [("horn.blow", "lamp:flash()"), ("event horn_blown", "Ask the lamp instead.")])
        self.assertEqual(notes, [])

    def test_bad_rows(self):
        for case, row in {"no tab": "horn.blow", "two tabs": "a\tb\tc", "no old": "\tb", "no new": "a\t ",
                          "not a name": "Horn Blow\tb", "twice": "horn.stop\tc", "empty": ""}.items():
            with self.subTest(case=case):
                rows, notes = self.read(f"old\tnew\nhorn.stop\tb\n{row}\nbell\td\n")
                self.assertEqual(rows, [("horn.stop", "b"), ("bell", "d")])
                self.assertEqual(len(notes), 1)
                self.assertIn("old-names.tsv:3: ", notes[0])

    def test_too_big(self):
        for case, data in {"bytes": "old\tnew\na\t" + "x" * (64 * 1024),
                           "rows": "old\tnew\n" + "".join(f"a{n}\tb\n" for n in range(501)),
                           "not UTF-8": b"old\tnew\na\t\xff\xfe\n"}.items():
            with self.subTest(case=case):
                rows, notes = self.read(data)
                self.assertEqual((rows, len(notes)), ([], 1))
        self.assertEqual(len(self.read("old\tnew\n" + "".join(f"a{n}\tb\n" for n in range(500)))[0]), 500)

    def test_no_file(self):
        self.assertEqual(self.read(None), ([], []))


if __name__ == "__main__":
    unittest.main()
