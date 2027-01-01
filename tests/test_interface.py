"""Shared interface checks for the two command names."""

import contextlib
import gzip
import io
import json
from pathlib import Path
import tempfile
import unittest

import startline
from epic_unified import __version__
from epic_unified.__main__ import main as legacy
from epic_unified.replay import main as standalone

STRANDS = str(Path(__file__).resolve().parents[1] / "examples" / "strands.json")


class Interface(unittest.TestCase):
    def invoke(self, entry, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            try:
                entry(list(args))
            except SystemExit as error:
                self.assertEqual(error.code, 0)
        return output.getvalue().strip()

    def test_command_names(self):
        for entry, name in ((startline.main, "startline"), (legacy, "epic-unified")):
            self.assertIn("usage: " + name + " ", self.invoke(entry, "--help"))
            self.assertEqual(self.invoke(entry, "--version"), __version__)

    def test_demo_matches_original(self):
        for key in ("levels", "metrics"):
            self.assertEqual(json.loads(self.invoke(startline.main, "demo"))[key],
                             json.loads(self.invoke(legacy, "demo"))[key])

    def test_same_release(self):
        self.assertEqual(self.invoke(startline.main, "manifest"), self.invoke(legacy, "manifest"))

    def test_replay_entry_points(self):
        expected = json.loads(self.invoke(standalone, STRANDS))
        for entry in (startline.main, legacy):
            self.assertEqual(json.loads(self.invoke(entry, "replay", STRANDS)), expected)

    def test_replay_export_and_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "example.txt.gz")
            result = json.loads(self.invoke(startline.main, "replay", STRANDS, "--output", path))
            audit = json.loads(self.invoke(startline.main, "check", path, "--rows", "6"))
            self.assertEqual(audit, result["audit"])
            with gzip.open(path, "rt") as stream:
                self.assertEqual(stream.read().splitlines(), [
                    "1.00000", "0.00000", "0.51728", "0.65975", "0.00000", "0.43528",
                ])

    def test_replay_rejects_mismatched_role_before_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "unwritten.gz"
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr), self.assertRaises(SystemExit) as exc:
                startline.main(["replay", STRANDS, "--role", "reserve", "--output", str(path)])
            self.assertEqual(exc.exception.code, 2)
            self.assertIn("bag requires", stderr.getvalue())
            self.assertFalse(path.exists())
