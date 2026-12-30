"""Only invented vectors and generated, short gzip streams are used."""

import contextlib
import gzip
import io
import json
from pathlib import Path
import tempfile
import unittest
import zlib

from epic_unified.__main__ import main, manifest
from epic_unified.integrity import inspect_file, verify_set
from epic_unified.metrics import evaluate
from epic_unified.ranking import level, rank_scores, render


class Reference(unittest.TestCase):
    def test_boundary_conventions(self):
        self.assertEqual(level(1), 100000)
        self.assertEqual(level(1024), 1563)
        self.assertEqual(level(3200000), 12)
        self.assertEqual(level(3199999), 13)
        self.assertEqual(level(3200001), 12)
        self.assertGreater(level(1024), level(1025))

    def test_ranks_are_monotone(self):
        values = [level(i) for i in range(1, 20001)]
        self.assertEqual(sorted(values, reverse=True), values)

    def test_global_tie_and_mask(self):
        self.assertEqual(rank_scores([3, None, 2, 3]), [100000, 0, level(3), level(2)])
        self.assertEqual(rank_scores([None, None]), [0, 0])

    def test_bad_values(self):
        for v in [True, float("inf"), float("nan"), "score"]:
            with self.subTest(v=v), self.assertRaises(ValueError):
                rank_scores([v])
        for v in (0, -1, True):
            with self.assertRaises(ValueError):
                level(v)

    def test_no_rounding_drift(self):
        self.assertEqual(b"".join(render([1, 0, 100000])), b"0.00001\n0.00000\n1.00000\n")
        with self.assertRaises(ValueError):
            list(render([100001]))

    def test_average_precision_groups_ties(self):
        out = evaluate([4, 0, 1, 0, 2, 0], [.9, .5, .5, .1, .7, .2])
        self.assertAlmostEqual(out["ap"], 11 / 12)
        self.assertAlmostEqual(out["q"], 1.)
        self.assertEqual(out["positive"], 3)
        self.assertAlmostEqual(evaluate([0, 1], [.2, .2])["ap"], .5)

    def test_dense_positive_only(self):
        self.assertAlmostEqual(evaluate([2, 0, 8, 2, 1], [.5, .9, .1, .5, .8])["q"], -1.)
        # Dense ranks [1,1,2,3] and [1,2,3,3] yield 9/11.
        self.assertAlmostEqual(evaluate([1, 1, 3, 5], [.1, .2, .9, .9])["q"], 9 / 11)

    def test_undefined_metrics(self):
        self.assertIsNone(evaluate([0, 0], [.1, .2])["ap"])
        self.assertIsNone(evaluate([1, 2], [.1, .1])["q"])
        self.assertIsNone(evaluate([0, 1], [.1, .2])["q"])

    def test_malformed_pairs(self):
        for c, s in [([], []), ([1], []), ([-2], [.4]), ([1], [float("nan")]), ([True], [0])]:
            with self.assertRaises(ValueError):
                evaluate(c, s)

    def test_manifest(self):
        m = manifest()["assemblies"]
        self.assertEqual(len(m), 5)
        self.assertEqual(sum(r["rows"] for r in m.values()), 1402363404)
        self.assertEqual(sum(r["intervals_per_strand"] for r in m.values()), 612621)
        self.assertEqual([k for k, v in m.items() if v["main"] != v["reserve"]], ["sSquSuc5.hap2"])
        for entry in m.values():
            self.assertRegex(entry["template_sha256"], r"^[0-9a-f]{64}$")
            for role in ["main", "reserve"]:
                self.assertRegex(entry[role]["gzip_sha256"], r"^[0-9a-f]{64}$")
                self.assertRegex(entry[role]["text_sha256"], r"^[0-9a-f]{64}$")
        self.assertTrue(m["sSquSuc5.hap2"]["main"]["gzip_sha256"].startswith("8aa60967d5e4"))

    def test_demo(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            main(["demo"])
        self.assertEqual(json.loads(buf.getvalue())["audit"]["rows"], 6)


class Files(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.folder = Path(td.name)
        self.path = self.folder / "example.txt.gz"
        self.data = gzip.compress(b"0.00001\n1.00000\n", mtime=0)

    def test_digest_and_order(self):
        self.path.write_bytes(self.data)
        sha = inspect_file(self.path, 2)["gzip_sha256"]
        self.assertTrue(inspect_file(self.path, 2, sha)["release_match"])
        self.path.write_bytes(gzip.compress(b"1.00000\n0.00001\n", mtime=0))
        with self.assertRaises(ValueError):
            inspect_file(self.path, 2, sha)

    def test_wrong_rows(self):
        self.path.write_bytes(self.data)
        for count in (0, 1, 3, True):
            with self.assertRaises(ValueError):
                inspect_file(self.path, count)

    def test_invalid_stream(self):
        corrupt = bytearray(self.data)
        corrupt[-8] ^= 1
        for blob in (b"", self.data[:-1], self.data * 2, bytes(corrupt), b"X", self.data + b"\x00"):
            self.path.write_bytes(blob)
            with self.assertRaises((ValueError, zlib.error)):
                inspect_file(self.path, 2)

    def test_invalid_record(self):
        for row in (b"1.00001\n", b"0.0000x\n", b"0.0000\r\n", b"0.00001", b"2.00000\n", b"0:00000\n"):
            self.path.write_bytes(gzip.compress(row, mtime=0))
            with self.assertRaises(ValueError):
                inspect_file(self.path, 1)

    def test_large_block_boundary(self):
        self.path.write_bytes(gzip.compress(b"0.12345\n" * 150001, mtime=0))
        self.assertEqual(inspect_file(self.path, 150001)["rows"], 150001)

    def test_set_exact_membership(self):
        fixture = {"assemblies": {}}
        for key in "ABCDE":
            path = self.folder / (key + ".txt.gz")
            path.write_bytes(self.data)
            fixture["assemblies"][key] = {"rows": 2, "main": inspect_file(path, 2)}
        self.assertEqual(len(verify_set(self.folder, fixture, "main")), 5)
        first = fixture["assemblies"]["A"]["main"]
        first["size_bytes"] = len(self.data) + 1
        with self.assertRaisesRegex(ValueError, "byte count"):
            verify_set(self.folder, fixture, "main")
        first["size_bytes"] = len(self.data)
        digest = first["text_sha256"]
        first["text_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "plaintext"):
            verify_set(self.folder, fixture, "main")
        first["text_sha256"] = digest
        self.path.write_bytes(self.data)
        with self.assertRaises(ValueError):
            verify_set(self.folder, fixture, "main")
        with self.assertRaises(ValueError):
            verify_set(self.folder, fixture, "bad")
