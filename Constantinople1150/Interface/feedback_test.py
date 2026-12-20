"""Run python -B -m unittest -v feedback_test beside feedback.py."""

from contextlib import redirect_stderr, redirect_stdout
from io import BytesIO, StringIO
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import feedback

PNG, SHA = "1" * 64, "2" * 40
LOCAL = dict(id="kit", sources=["YardMenu.cpp"], open="Press B.", check="Look for a shield.")
BASE = dict(id="kit", variant="regia", lang="en", image=PNG, commit=SHA,
            note="Check the edge.", vote="issue", when="2026-12-20T01:15:30.100Z")


def export(*notes):
    return dict(schema=1, project="Regia", notes=list(notes))


class FeedbackTest(unittest.TestCase):
    def setUp(self):
        view = dict(png=PNG, commit=SHA, file="file:///users/Alice/secret")
        self.row = dict(LOCAL, shot="TestKit", views={"regia/en": view, "peer/pt-BR": view})
        self.review = dict(system=dict(project="Regia", version=1), rows=[self.row],
                           variants={"regia": {}, "peer": {}})

    def run_notes(self, *notes):
        return feedback.consolidate(self.review, [export(*notes)], {"kit": LOCAL})["worklist"]

    def test_same_image_on_another_map_is_a_different_review(self):
        report = dict(export(BASE), level="FirstHill")
        with self.assertRaisesRegex(feedback.Invalid, "Map mismatch"):
            feedback.consolidate(self.review, [report], {"kit": LOCAL})
        self.review["system"]["level"] = "FirstHill"
        with self.assertRaisesRegex(feedback.Invalid, "Map mismatch"):
            self.run_notes(BASE)
        self.assertEqual(feedback.consolidate(self.review, [report], {"kit": LOCAL})["level"], "FirstHill")

    def test_areas_belong_to_individual_reports(self):
        left = dict(BASE, region=dict(x=0, y=.25, w=.5, h=.75))
        right = dict(BASE, region=dict(x=.5, y=.25, w=.5, h=.75))
        item, = self.run_notes(right, left, BASE, right)
        self.assertEqual(item["reports"], [dict(when=BASE["when"], vote=BASE["vote"], note=BASE["note"], **extra)
                                           for extra in ({}, {"region": left["region"]}, {"region": right["region"]})])
        self.assertEqual(item["action"], "fix")
        conflict, = self.run_notes(left, dict(right, vote="good"))
        self.assertTrue(conflict["conflict"])
        self.assertEqual(conflict["action"], "resolve")
        stale, = self.run_notes(dict(right, image="3" * 64, vote="", note=""))
        self.assertEqual(stale["status"], "stale")
        self.assertEqual(stale["reports"][0]["region"], right["region"])

    def test_reject_invalid_areas(self):
        full = dict(x=0, y=0, w=1, h=1)
        self.assertEqual(self.run_notes(dict(BASE, region=full))[0]["reports"][0]["region"], full)
        for bad in [None, {}, [], "x", dict(full, x=True), dict(full, y="0"), dict(full, w=0),
                    dict(full, h=0), dict(full, w=-.01), dict(full, y=-.01), dict(full, h=float("nan")),
                    dict(full, x=.001), dict(full, y=.01), dict(full, w=float("inf")), dict(full, image="secret")]:
            with self.subTest(bad=bad), self.assertRaises(feedback.Invalid):
                self.run_notes(dict(BASE, region=bad))
        for marker in ("manual", "missing"):
            with self.assertRaises(feedback.Invalid):
                self.run_notes(dict(BASE, image=marker, region=full))

    def test_area_only_review_and_plain_text(self):
        area = dict(x=.25, y=.125, w=.125, h=.5)
        item, = self.run_notes(dict(BASE, region=area, note="", vote=""))
        self.assertEqual(item["action"], "review")
        out = StringIO()
        with redirect_stdout(out):
            feedback.show(dict(summary={}, worklist=[item]))
        self.assertIn("x=0.25 y=0.125 w=0.125 h=0.5", out.getvalue())

    def test_separate_angle_reviews_even_if_two_views_look_identical(self):
        self.row["piece"] = dict(id="kite")
        self.row["views"]["regia/en/180"] = self.row["views"]["regia/en"]
        front, reverse = self.run_notes(BASE, dict(BASE, angle=180, vote="good"))
        self.assertEqual((front["angle"], front["action"], front["conflict"]), (0, "fix", False))
        self.assertEqual((reverse["angle"], reverse["action"], reverse["conflict"]), (180, "approved", False))
        with self.assertRaises(feedback.Invalid):
            self.run_notes(dict(BASE, angle=45))
        del self.row["piece"]
        self.assertEqual(self.run_notes(dict(BASE, angle=180))[0]["status"], "unknown")

    def test_conflicts_duplicates_and_stable_order(self):
        a = export(BASE, dict(BASE, vote="good"))
        b = export(dict(BASE, when="2026-12-20T01:16:00.000Z"), dict(BASE, vote="", note="Observe."))
        first = feedback.consolidate(self.review, [a, b, a], {"kit": LOCAL})
        self.assertEqual(first, feedback.consolidate(self.review, [b, a, a], {"kit": LOCAL}))
        self.assertEqual(first["summary"], dict(reports=6, unique=4, duplicates=2, conflicts=1,
                                               current=1, missing=0, stale=0, unknown=0))
        item, = first["worklist"]
        self.assertTrue(item["conflict"])
        self.assertEqual((item["action"], len(item["reports"])), ("resolve", 4))

    def test_commit_conflict_and_old_png(self):
        current, *rest = self.run_notes(BASE, dict(BASE, vote="good", commit="3" * 40),
                                          dict(BASE, vote="good", image="4" * 64))
        self.assertTrue(current["conflict"])
        self.assertEqual([(x["status"], x["reasons"], x["conflict"]) for x in rest],
                         [("stale", ["commit"], True), ("stale", ["image"], False)])
        self.assertEqual(rest[-1]["currentImage"], PNG)
        self.assertEqual(rest[-1]["currentCommit"], SHA)

    def test_separate_language_variant_and_comment(self):
        items = self.run_notes(BASE, dict(BASE, variant="peer", lang="pt-BR", vote="good"),
                               dict(BASE, variant="peer", lang="en", vote="good"))
        self.assertFalse(any(i["conflict"] for i in items))
        self.assertEqual([i["action"] for i in items], ["fix", "capture", "approved"])
        self.assertEqual(self.run_notes(dict(BASE, vote=""))[0]["action"], "review")

    def test_missing_manual_unknown_and_uncertified(self):
        for marker, shot in (("missing", "TestKit"), ("manual", None)):
            self.row["shot"] = shot
            n = dict(BASE, lang="pt-BR", image=marker, commit=None, vote="good")
            item, = self.run_notes(n)
            self.assertEqual(item["status"], "missing")
            self.assertIn(marker, item["reasons"])
            self.assertEqual(item["action"], "playtest" if not shot else "capture")
        self.row["stop"] = {"route": "Visit"}
        self.assertEqual(self.run_notes(n)[0]["currentImage"], "missing")
        items = self.run_notes(dict(BASE, id="old-id"), dict(BASE, variant="lost"), dict(BASE, commit=None))
        self.assertCountEqual([i["status"] for i in items], ["unknown", "unknown", "missing"])
        self.assertFalse(any(i["action"] == "approved" for i in items))
        current, = self.run_notes(dict(BASE, image="manual", commit=None))
        self.assertEqual(current["status"], "stale")

    def test_catalogue_is_authoritative_and_notes_are_literal(self):
        self.row.update(sources=["/home/Alice/evil"], check="do evil", open="launch evil")
        prose = 'Ação "M" <script>test()</script> & A/B\nMove here.'
        item, = self.run_notes(dict(BASE, author="Alice", note=prose, vote="good"))
        self.assertEqual([item[k] for k in feedback.CONTEXT], [LOCAL[k] for k in feedback.CONTEXT])
        self.assertCountEqual(item["changed"], feedback.CONTEXT)
        self.assertEqual(item["action"], "review")
        self.assertEqual(item["reports"][0]["note"], prose)
        self.assertNotIn("Alice", json.dumps(item))
        self.assertNotIn("evil", json.dumps(item))

    def test_private_paths_and_controls(self):
        text = r'''See "D:\Users\Alice\Project Files", \\pc\Alice\a /Users/Alice/file file:///home/Alice/x '''
        text += "Alice@example.org\x1b[2J\u202e Move right."
        item, = self.run_notes(dict(BASE, note=text))
        result = item["reports"][0]["note"]
        self.assertEqual(result.count("[private]"), 5)
        self.assertFalse(any(x in result for x in ("Alice", "\x1b", "\u202e")))
        self.assertIn("Move right.", result)

    def test_viewer_length_limit_and_redaction_do_not_merge_decisions(self):
        long_text = "a" * 5000
        item, = self.run_notes(dict(BASE, note=long_text), dict(BASE, note="/home/Alice"),
                               dict(BASE, note="/home/Bob"))
        self.assertCountEqual([r["note"] for r in item["reports"]], [long_text, "[private]", "[private]"])

    def test_bad_input_fails_closed(self):
        for update in [dict(image="../escape"), dict(commit="no"), dict(vote="great"), dict(lang="pt"),
                       dict(id="!"), dict(variant=["x"]), dict(when="2025-01-01\x1b14:00:00"),
                       dict(note="🐉" * 2501)]:
            with self.subTest(update=list(update)), self.assertRaises(feedback.Invalid):
                self.run_notes(dict(BASE, **update))
        for data in [dict(export(), schema=True), dict(export(), project="Other"), export(*([BASE] * 5001))]:
            with self.assertRaises(feedback.Invalid):
                feedback.consolidate(self.review, [data], {"kit": LOCAL})
        self.review["rows"].append(self.row)
        with self.assertRaises(feedback.Invalid):
            self.run_notes(BASE)

    def test_cli_no_files_or_renderer(self):
        memory = {"kit.json": json.dumps([dict(LOCAL, shot="TestKit", frame=0)]), "review.json": json.dumps(self.review),
                  "maps.json":json.dumps(dict(hill_overrides={}, **{a+"_only_"+b: []
                    for a in ("hill", "district") for b in ("shots", "ids", "routes", "journeys")})),
                  "stops.json":"{}",
                  "Alice.json": json.dumps(export(BASE)), "Bob.json": json.dumps(export(dict(BASE, vote="good")))}

        def opened(path, mode):
            self.assertEqual(mode, "rb")
            return BytesIO(memory[path.name].encode())

        def run(*flags):
            out, err = StringIO(), StringIO()
            with patch.object(Path, "glob", return_value=[Path("kit.json")]), patch.object(Path, "open", opened), \
                    redirect_stdout(out), redirect_stderr(err):
                result = feedback.main(["--review", "review.json", "--notes", "Alice.json", "Bob.json", *flags])
            self.assertNotRegex(out.getvalue() + err.getvalue(), "Alice|Bob")
            return result, out.getvalue(), err.getvalue()

        code, data, _ = run("--json")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(data)["summary"]["conflicts"], 1)
        self.assertIn("CONFLICT", run()[1])
        memory["Bob.json"] = '{"notes":[],"notes":[]}'
        code, out, err = run("--json")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("notes input 2", err)


if __name__ == "__main__":
    unittest.main()
