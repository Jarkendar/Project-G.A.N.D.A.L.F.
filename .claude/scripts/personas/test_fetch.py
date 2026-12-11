#!/usr/bin/env python3
# fetch.py gives every catalog row a `file` (the digest's file name) that
# assemble.py requires, and turns bilara segment JSON into paragraphs.
# Run: python3 .claude/scripts/personas/test_fetch.py
# No network and no brain/: download, the cache and the source list are stand-ins.

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch  # noqa: E402
from common import missing_quotes  # noqa: E402

PARENT_TEXT = "MEMO ONE\nfirst body\nMEMO TWO\nsecond body\n"


class FileField(unittest.TestCase):
    def run_fetch(self, sources):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "sources.json").write_text(json.dumps(sources))
            with mock.patch.object(fetch, "cache_dir", lambda slug: tmp / "cache"), \
                 mock.patch.object(fetch, "persona_dir", lambda slug: tmp / "none"), \
                 mock.patch.object(fetch, "download", lambda url: (PARENT_TEXT.encode(), "text/plain")), \
                 mock.patch.object(fetch.time, "sleep", lambda s: None), \
                 mock.patch.object(sys, "argv", ["fetch.py", "x", "--sources", str(tmp / "sources.json")]):
                self.assertEqual(fetch.main(), 0)
            return {r["id"]: r for r in json.loads((tmp / "cache" / "catalog.json").read_text())}

    def test_default_and_explicit_file(self):
        rows = self.run_fetch([
            {"id": "a", "url": "https://x.y/a"},
            {"id": "b", "url": "https://x.y/b", "file": "custom.md"},
        ])
        self.assertEqual(rows["a"]["file"], "a.md")
        self.assertEqual(rows["b"]["file"], "custom.md")

    def test_excerpts_get_file(self):
        rows = self.run_fetch([
            {"id": "coll", "url": "https://x.y/c", "collection": True},
            {"id": "m1", "from": "coll", "start": "^MEMO ONE"},
            {"id": "m2", "from": "coll", "start": "^MEMO TWO", "file": "two.md"},
        ])
        self.assertEqual(rows["m1"]["file"], "m1.md")
        self.assertEqual(rows["m2"]["file"], "two.md")


class Bilara(unittest.TestCase):
    SEGMENTS = {
        "mn1:0.1": "Middle Discourses 1 ", "mn1:0.2": "The Root of All Things ",
        "mn1:1.1": "So I have heard. ", "mn1:1.2": "", "mn1:1.3": "At one time ",
        "mn1:51-74.1": "A ranged paragraph. ",
        "dhp1:1": "Intention shapes experiences; ", "dhp1:2": "intention comes first. ",
    }

    def extract(self, content, ext="txt"):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / f"a.{ext}"
            path.write_text(content)
            return fetch.extract(path, ext)

    def test_segments_become_paragraphs(self):
        self.assertEqual(self.extract(json.dumps(self.SEGMENTS, indent=2)),
                         "Middle Discourses 1 The Root of All Things\n\n"
                         "So I have heard. At one time\n\n"
                         "A ranged paragraph.\n\n"
                         "Intention shapes experiences; intention comes first.\n")

    def test_quote_across_segments_is_found(self):
        text = self.extract(json.dumps(self.SEGMENTS))
        self.assertEqual(missing_quotes("> Intention shapes experiences; intention comes first.\n", text),
                         (1, []))

    def test_nested_ids_keep_file_order(self):
        text = self.extract(json.dumps({
            "kd17:3.14.1": "He asked: ", "kd17:3.14.7": "first, ",
            "kd17:3.14.7.1": "second, ", "kd17:3.14.8": "and last.",
        }))
        self.assertEqual(text, "He asked: first,\n\nsecond,\n\nand last.\n")
        self.assertEqual(missing_quotes("> first, second, and last.\n", text), (1, []))

    def test_other_sources_unchanged(self):
        for content in ('{"a": "b"}', '{"mn1:1.1": 3}', '["mn1:1.1"]', "{}", "plain\ntext\n"):
            self.assertEqual(self.extract(content), content)


if __name__ == "__main__":
    unittest.main()
