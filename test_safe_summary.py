"""Exact bytes, validation boundaries, and pinned source/distribution provenance."""
import hashlib
import importlib.metadata
from io import StringIO
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import rich

from safe_summary import INVALID_INPUT, render_summary
from rich.text import Text

ROOT = Path(__file__).resolve().parent


class SummaryTests(unittest.TestCase):
    def assert_summary(self, counts, expected):
        stream = StringIO()
        self.assertIsNone(render_summary(counts, stream))
        actual = stream.getvalue().encode("utf-8")
        self.assertEqual(actual, expected)
        for forbidden in (b"\x1b", b"\x9b", b"\x9d", b"SENTINEL",
                          b"/mnt/", b"C:\\", b"https://"):
            self.assertNotIn(forbidden, actual)
        return actual

    def test_exact_golden_repeat_and_independence(self):
        first = {"pass": 2, "fail": 1, "skip": 0}
        golden = b"pass: 2\nfail: 1\nskip: 0\n"
        self.assert_summary(first, golden)
        self.assert_summary({"skip": 8, "fail": 4, "pass": 7},
                            b"pass: 7\nfail: 4\nskip: 8\n")
        self.assert_summary(first, golden)
        self.assertEqual(first, {"pass": 2, "fail": 1, "skip": 0})

    def test_bounds(self):
        for count in (0, 9999):
            with self.subTest(count=count):
                self.assert_summary(dict.fromkeys(("pass", "fail", "skip"), count),
                                    f"pass: {count}\nfail: {count}\nskip: {count}\n".encode())

    def test_fixed_console_and_single_text_print(self):
        stream = StringIO()
        with patch("safe_summary.Console") as console:
            render_summary({"pass": 2, "fail": 1, "skip": 0}, stream)
        console.assert_called_once_with(file=stream, width=60, color_system=None,
                                        force_terminal=False, markup=False,
                                        highlight=False)
        console.return_value.print.assert_called_once()
        text = console.return_value.print.call_args.args[0]
        self.assertIsInstance(text, Text)
        self.assertEqual(text.plain, "pass: 2\nfail: 1\nskip: 0")

    def test_invalid_before_rendering(self):
        invalid = [None, [], {}, {"pass": 1, "fail": 2},
                   {"pass": 1, "fail": 2, "skip": 3, "extra": 4},
                   {"pass": 1, "fail": 2, "SENTINEL\x1b]8;;/tmp/private": 3}]
        for label in ("pass", "fail", "skip"):
            for value in (-1, 10000, True, False, 1.0, "[red]SENTINEL", None):
                item = {"pass": 2, "fail": 1, "skip": 0}
                item[label] = value
                invalid.append(item)
        with patch("safe_summary.Console") as console:
            for item in invalid:
                with self.subTest(item=item):
                    stream = StringIO()
                    self.assertEqual(render_summary(item, stream), INVALID_INPUT)
                    self.assertEqual(stream.getvalue(), "")
            console.assert_not_called()

    def test_distribution_matches_pinned_source(self):
        provenance = json.loads((ROOT / "provenance.json").read_text())
        self.assertEqual(provenance["sha"], "6ac483cbea39cab124dfd3483bba70ffafb71050")
        self.assertEqual(importlib.metadata.version("rich"), "15.0.0")
        package = Path(rich.__file__).resolve().parent
        self.assertTrue(package.is_relative_to(ROOT))
        files = {path.relative_to(package).as_posix(): path
                 for path in package.rglob("*.py") if path.is_file()}
        expected = provenance["rich_python_sha256"]
        self.assertEqual(files.keys(), expected.keys())
        for name, path in files.items():
            with self.subTest(path=name):
                content = path.read_bytes()
                # The original Git archive used Windows CRLF line endings.
                crlf = content.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
                hashes = (hashlib.sha256(content).hexdigest(),
                          hashlib.sha256(crlf).hexdigest())
                self.assertIn(expected[name], hashes)


if __name__ == "__main__":
    unittest.main()
