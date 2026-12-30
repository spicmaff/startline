"""Check both release roles with wholly synthetic inputs."""

import json
from pathlib import Path
import tempfile
import unittest

from epic_unified.replay import combine, export, release, replay

ROOT = Path(__file__).resolve().parents[1]


def fixture():
    return json.loads((ROOT / "examples/strands.json").read_text(encoding="utf-8"))


class Replay(unittest.TestCase):
    def test_strand_example(self):
        result = replay(fixture())
        self.assertEqual(result["levels"], [100000, 0, 51728, 65975, 0, 43528])
        self.assertEqual(result["model"], "deep")

    def test_all_ten_configurations(self):
        for key in release()["assemblies"]:
            for role in ["main", "reserve"]:
                if key == "ASM119413v2":
                    model, row = "CNN", {"cnn": 2}
                elif key == "ilPloInte3.2" or (key == "sSquSuc5.hap2" and role == "main"):
                    model, row = "deep", {"seed2": 1, "joint": 3}
                else:
                    model, row = "bag", {"depth": 3, "cnn": -2, "wide": 4}
                self.assertEqual(combine(model, row), 2)
                result = replay({"assembly": key, "plus": [row], "minus": [row]}, role)
                self.assertEqual(result["model"], model)
                self.assertEqual(result["levels"], [100000, 65975])

    def test_role_mismatch(self):
        with self.assertRaises(ValueError):
            replay(fixture(), "reserve")

    def test_reject_incomplete_or_excess(self):
        for row in ({"joint": 1}, {"joint": 1, "seed2": 2, "extra": 0}, [], False):
            with self.assertRaises(ValueError):
                combine("deep", row)
        for value in (True, float("inf"), float("nan")):
            with self.assertRaises(ValueError):
                combine("CNN", {"cnn": value})

    def test_reject_misalignment(self):
        for extra in ({"assembly": "other"}, {"minus": [None]}, {"minus": [None] * 3},
                      {"plus": "abc"}, {"plus": [], "minus": []}):
            with self.assertRaises(ValueError):
                replay({**fixture(), **extra})

    def test_binary32_tie(self):
        self.assertEqual(combine("CNN", {"cnn": 1 + 1e-10}), 1)

    def test_export_never_overwrites(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "rows.txt.gz"
            result = replay(fixture())
            check = export(result, p)
            self.assertEqual(check["rows"], 6)
            data = p.read_bytes()
            with self.assertRaises(FileExistsError):
                export(result, p)
            self.assertEqual(data, p.read_bytes())
