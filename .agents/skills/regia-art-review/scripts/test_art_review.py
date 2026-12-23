"""python -m unittest discover -s .agents/skills/regia-art-review/scripts -p "test_*.py" """
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import board  # noqa: E402
import critique  # noqa: E402


class Critique(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        (self.dir / "a.png").write_bytes(b"picture")
        self.d = {
            "format": 1, "asset": "Test", "stage": "world", "maker": "Claude 2", "reviewer": "Astra",
            "date": "2026-12-22T00:00:00+00:00", "summary": "Seen.", "performance": "5.8 ms, was 5.7 ms",
            "views": [{"id": "V1", "image": "a.png", "sha256": critique.digest(self.dir / "a.png"),
                       "camera": "0 0 1", "light": "noon"}],
            "scores": {k: {"score": 8, "why": "Visible."} for k in critique.CATEGORIES},
            "keep": ["The arch"], "defects": []}
        self.fault = {"id": "D1", "severity": "high", "category": "wear", "view": "V1",
                      "box": [0, 0, .5, .5], "see": "<b>x</b>", "fix": "y", "retest": "z", "owner": "world"}

    def tearDown(self):
        self.tmp.cleanup()

    def bad(self, **change):
        return critique.problems({**copy.deepcopy(self.d), **change}, self.dir)

    def test_results(self):
        self.assertEqual(self.bad(), [])
        self.assertEqual(critique.verdict(self.d)[0], "READY FOR HUGO")
        self.d["defects"] = [self.fault, {**self.fault, "id": "D2", "owner": "model"}]
        word, why = critique.verdict(self.d)
        self.assertEqual(word, "RETURN")
        self.assertIn("model", why)
        for x in self.d["defects"]:
            x["status"] = "fixed"
        self.d["performance"] = ""
        self.assertEqual(critique.verdict(self.d)[0], "INCOMPLETE")

    def test_rejects(self):
        self.assertTrue(self.bad(reviewer="claude 2"))
        self.assertTrue(self.bad(keep=[]))
        self.assertTrue(self.bad(defects=[{**self.fault, "box": [.5, 0, .2, 1]}]))
        self.assertTrue(self.bad(defects=[{**self.fault, "view": "V9"}]))
        (self.dir / "a.png").write_bytes(b"another")
        self.assertTrue(self.bad())

    def test_page_escapes(self):
        self.d["defects"] = [self.fault]
        critique.page(self.d, self.dir)
        self.assertNotIn("<b>x</b>", (self.dir / "index.html").read_text(encoding="utf-8"))


class Board(unittest.TestCase):
    def record(self, folder, stages, decided):
        rows = [{"id": f"{s}-{i + 1}", "stage": s, "agent": s, "views": [], "sources": [],
                 "submitted": "2026-12-22T00:00:00+00:00", **({"decision": "yes"} if i < decided else {})}
                for i, s in enumerate(stages)]
        path = Path(folder, "review.json")
        path.write_text(json.dumps({"format": 1, "brief": "Gate", "entries": rows,
                                    "active": list(range(len(rows))), "revisions": []}), encoding="utf-8")
        return board.read_review(path, True)

    def test_turns(self):
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(self.record(t, board.STAGES[:3], 2)["turn"], "Hugo")
            self.assertEqual(self.record(t, board.STAGES[:2], 2)["turn"], "Claude")
            self.assertEqual(self.record(t, board.STAGES[:3], 3)["turn"], "Astra")
            self.assertEqual(self.record(t, board.STAGES[:4], 3)["turn"], "Second Claude")
            self.assertEqual(self.record(t, board.STAGES, 3)["turn"], "Done")


if __name__ == "__main__":
    unittest.main()
