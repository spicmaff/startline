"""Shared interface checks for the two command names."""

import contextlib
import io
import json
import unittest

import startline
from epic_unified import __version__
from epic_unified.__main__ import main as legacy


class Interface(unittest.TestCase):
    def invoke(self, entry, arg):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            try:
                entry([arg])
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
