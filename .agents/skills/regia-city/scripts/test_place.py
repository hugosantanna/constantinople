"""python -m unittest discover -s .agents/skills/regia-city/scripts -p "test_*.py" """
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import place  # noqa: E402
from place import critique  # noqa: E402


class Place(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        (self.dir / "a.png").write_bytes(b"picture")
        d = self.d = place.empty("Test street")
        d["story"].update({k: "x" for k in place.STORY}, trades=["baker", "potter", "smith"])
        d["bones"].update(length_m=130, stretches=[{"kind": "busy"}, {"kind": "quiet"}],
                          views=[{"id": f"V{i}", "camera": "0", "ends_on": "a gate"} for i in range(3)])
        d["grey"].update(captures=["a.png"], approved="reply 1")
        d["corner"].update(length_m=85, critique="c.json", approved="reply 2")
        d["kit"] = [{"piece": "front", "states": 2}]
        d["spread"]["critique"] = "c.json"
        d["life"].update({k: "x" for k in place.LIFE}, frame_ms_before=5, frame_ms_after=6)
        self.write()

    def write(self, stage="world", score=8):
        (self.dir / "c.json").write_text(json.dumps({
            "format": 1, "asset": "T", "stage": stage, "maker": "Claude 2", "reviewer": "Astra",
            "date": "2026-12-22", "summary": "Seen.", "performance": "5 ms", "keep": ["x"], "defects": [],
            "views": [{"id": "V1", "image": "a.png", "sha256": critique.digest(self.dir / "a.png"),
                       "camera": "0", "light": "noon"}],
            "scores": {k: {"score": score, "why": "x"} for k in critique.CATEGORIES}}), encoding="utf-8")

    def gaps(self):
        return place.missing(self.d, self.dir)

    def test_complete(self):
        self.assertFalse(any(self.gaps().values()))
        self.assertEqual(place.ahead(self.d, self.gaps()), [])

    def test_empty_starts_with_story(self):
        d = place.empty("x")
        gaps = place.missing(d, self.dir)
        self.assertTrue(all(gaps.values()))
        self.assertEqual(place.ahead(d, gaps), [])

    def test_no_spread_before_approval(self):
        self.d["corner"]["approved"] = ""
        self.assertIn("spreading", place.ahead(self.d, self.gaps())[0])
        self.d["grey"]["approved"] = ""
        self.assertIn("corner was started", place.ahead(self.d, self.gaps())[0])

    def test_review_must_really_pass(self):
        self.write(score=7)
        self.assertIn("below 8", self.gaps()["corner"][0])
        self.write(stage="model")
        self.assertIn("not world", self.gaps()["corner"][0])
        self.d["corner"]["critique"] = "lost.json"
        self.assertIn("not found", self.gaps()["corner"][0])

    def test_views_and_states(self):
        self.d["bones"]["length_m"] = 300
        self.d["kit"][0]["states"] = 1
        gaps = self.gaps()
        self.assertIn("at least 5", gaps["bones"][0])
        self.assertTrue(gaps["kit"])


if __name__ == "__main__":
    unittest.main()
