"""Local contract checks. No network, motion files, GPU or Unreal installation needed."""
import hashlib
from pathlib import Path
import re
import tempfile
import unittest

import numpy as np

from capture import HERE, acquire
from lab import TABLE
from reference import LABELS, MOVES, NAMES, PHASE, Stroke, check_split, knots
from train import STEPS, export, load_data, sample


def native():
    rows = re.findall(r"^\s*\{([-\d.,]+)\},$", TABLE.read_text(encoding="ascii"), re.M)
    return np.array([[float(v) for v in row.split(",")] for row in rows]).reshape(
        len(NAMES), STEPS + 1, len(LABELS))


class Replay(unittest.TestCase):
    def test_isolated_reviews(self):
        check_split()
        self.assertEqual((len(NAMES), len(MOVES), sum(len(s.strikes) for s in MOVES)), (6, 7, 23))
        for stroke in MOVES:
            for peak in stroke.strikes:
                self.assertEqual(knots(stroke, peak)[2], peak)

    def test_filter_overlap(self):
        # The raw sections do not touch. Their smoothing kernels do.
        close = Stroke("Cut", "local", (50, 78), (-10, -4, 0, 5, 10), -1)
        with self.assertRaisesRegex(ValueError, "Overlapping"):
            check_split([close])

    def test_source_guard(self):
        with tempfile.TemporaryDirectory() as scratch:
            trial = MOVES[0].source
            with self.assertRaises(FileNotFoundError):
                acquire(scratch, trial)
            path = Path(scratch) / (trial + ".bvh")
            path.write_bytes(b"unreviewed")
            with self.assertRaisesRegex(ValueError, "reviewed"):
                acquire(scratch, trial, allow_network=True)
            self.assertEqual(path.read_bytes(), b"unreviewed")

    def test_native_file(self):
        self.assertEqual(export(native()).encode("ascii"), TABLE.read_bytes())
        manifest = HERE.parent / "SourceFiles.json"
        import json
        known = {entry["file"]: entry for entry in json.loads(manifest.read_text("utf-8-sig"))}
        for path in (TABLE, HERE / "sources.json"):
            row = known[path.relative_to(HERE.parent).as_posix()]
            self.assertEqual(row["size"], path.stat().st_size)
            self.assertEqual(row["sha256"], hashlib.sha256(path.read_bytes()).hexdigest())

    def test_knots_and_boundaries(self):
        table = native()
        grid = np.linspace(0., 2., STEPS + 1)
        actual = sample(table, np.r_[-3., grid, 6.])
        np.testing.assert_allclose(actual, table[:, [0, *range(STEPS + 1), STEPS]], atol=1.e-9)
        self.assertTrue(np.isfinite(sample(table, np.linspace(0., 2., 2401))).all())

    def test_gesture_direction(self):
        p = sample(native(), np.array([.75, 1.17]))
        for i, name in enumerate(NAMES[:4]):
            sign = next(m.sign for m in MOVES if m.name == name)
            self.assertGreater(sign * (p[i, 1, 4] - p[i, 0, 4]), 15.)
            self.assertGreater(-sign * (p[i, 1, 7] - p[i, 0, 7]), 12.)
        self.assertGreater(np.subtract(*p[NAMES.index("Drop"), :, 9]), 25.)

    def test_bad_split(self):
        n = len(NAMES)
        trial = dict(names=NAMES, labels=LABELS, phase=PHASE, classes=np.tile(np.arange(n), 2),
                     samples=np.zeros((2 * n, len(PHASE), len(LABELS))),
                     ids=np.arange(2 * n), held=np.arange(2 * n) >= n)
        with tempfile.TemporaryDirectory() as scratch:
            target = Path(scratch) / "sample.npz"
            np.savez(target, **trial)
            self.assertEqual(len(load_data(target)[0]), 2 * n)
            for key, corrupted in (("ids", np.tile(np.arange(n), 2)),
                                   ("held", np.zeros(2 * n, bool)),
                                   ("labels", LABELS[::-1]), ("phase", PHASE[::-1]),
                                   ("samples", np.full_like(trial["samples"], np.nan))):
                with self.subTest(key=key):
                    np.savez(target, **{**trial, key: corrupted})
                    with self.assertRaises(ValueError):
                        load_data(target)


if __name__ == "__main__":
    unittest.main()
