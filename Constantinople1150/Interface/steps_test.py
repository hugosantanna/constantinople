"""Offline parity and attribution checks for authored controller sequences."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import atlas
import catalogue as cat
from atlas_test import AtlasFixture, SIZE, REV, STYLE
import rehearsal
import steps


DEMO = {"id": "ride", "title": "Hide the street UI", "frames": 60,
        "keys": [[0, "G", 1], [10, "W", 6], [10, "A", 2], [20, "F10", 1]],
        "checks": [[28, "guide.hidden"]], "screens": {"street": 28}}
WIRE = "60@0.G.1_10.W.6_10.A.2_20.F10.1@28.guide.hidden"


class SequenceTests(unittest.TestCase):
    def setUp(self):
        self.source = (cat.SOURCE / "InterfaceSteps.cpp").read_text("utf8")
        self.vocab = steps.vocabulary(self.source)

    def test_real_vocabulary_and_example(self):
        self.assertEqual(steps.encode(DEMO, *self.vocab), WIRE)
        self.assertIn("F12", self.vocab[0])
        self.assertNotIn("Console", self.vocab[0])
        with self.assertRaises(ValueError):
            steps.vocabulary("")

    def test_layout_keys_keep_original_observations(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "Rehearsals"
            variant = Path(tmp) / "Variants" / "study"
            cat.save(folder / "ride.json", DEMO)
            cat.save(variant / "style.json", dict(STYLE, id="study"))
            cat.save(variant / "rehearsals.json", {"ride": [[10, "A", "D"], [20, "F10", None]]})
            rows = [dict(id="street", area="city", shot=None)]
            system = dict(shots={}, walks=[])
            steps.attach(folder, cat.SOURCE, system, rows)
            job = cat.plan(system, rows)[0]
            recipe = system["rehearsals"]["Steps-ride"]
            another = steps.for_style(recipe, "study")
            self.assertEqual(steps.for_style(recipe, "iron")["steps"], WIRE)
            self.assertEqual(job["steps"], WIRE)
            self.assertEqual(job["variant_steps"]["study"], "60@0.G.1_10.W.6_10.D.2@28.guide.hidden")
            self.assertEqual(another["sha256"], steps.identity(job["variant_steps"]["study"]))
            self.assertEqual(another["checks"], DEMO["checks"])

    def test_layout_changes_reject_stale_unsafe_or_ambiguous_input(self):
        for edits in ([[10, "B", None]], [[0, "G", "Console"]], [[10, "A", "W"]],
                      [[10, "A", "D"], [10, "A", None]], {"checks": []}, [[False, "G", None]]):
            with self.subTest(edits=edits), self.assertRaises(ValueError):
                steps.inputs(DEMO, edits, *self.vocab)

    def test_pad_names_do_not_split_key_rows(self):
        keys = [[1, "GamepadSpecialLeft", 1], [7, "GamepadDPadRight", 1]]
        wire = steps.encode(dict(DEMO, keys=keys), *self.vocab)
        self.assertEqual(wire.split("@")[1], "1.GamepadSpecialLeft.1_7.GamepadDPadRight.1")
        with self.assertRaises(ValueError):
            steps.encode(dict(DEMO, keys=[[1, "Gamepad_DPad_Right", 1]]), *self.vocab)

    def test_rejected_rows(self):
        for change in [dict(id="../another"), dict(frames=True), dict(keys=[]), dict(keys=[[0, "G", 0]]),
                       dict(keys=[[0, "quit", 2]]), dict(keys=[[0, "G", 60]]), dict(keys=[[0,"F12", 2]]),
                       dict(keys=[[0, "G", 10], [10, "G", 1]]), dict(keys=[[1, "W", 2], [0, "A", 1]]),
                       dict(keys=[[0, "F12", 1], [5, "F12", 1]]), dict(checks=[]),
                       dict(checks=[[28, "made.up"]]), dict(checks=DEMO["checks"] * 2),
                       dict(checks=[[17, "guide.hidden"]]), dict(screens={"street": 10}),
                       dict(checks=[[16, "guide.hidden"]], screens={"street": 16}),
                       dict(keys=[[i*2, "G", 1] for i in range(193)], frames=512)]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                steps.encode(dict(DEMO, **change), *self.vocab)

    def test_checks_bind_to_unique_screen(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            cat.save(folder / "ride.json", DEMO)
            for rows in ([], [dict(id="street", shot="Arm")], [dict(id="street", shot=None, stop={"route": "Route"})]):
                with self.assertRaises(ValueError):
                    steps.attach(folder, cat.SOURCE, dict(shots={}, walks=[]), rows)
            rows = [dict(id="street", area="city", shot=None)]
            system = dict(shots={}, walks=[])
            steps.attach(folder, cat.SOURCE, system, rows)
            job = cat.plan(system, rows, ids=["street"])[0]
            self.assertEqual(job, {"shot": "Steps-ride", "frames": 60, "samples": [28], "steps": WIRE})
            with patch.object(rehearsal, "shell", return_value="pwsh"):
                command = rehearsal.command(job, folder, "Test", {"wire": "a"*90}, "pt-BR", SIZE)
            self.assertIn("-Portuguese", command)
            self.assertIn("TestSteps", command)
            self.assertEqual(command[command.index("-Steps")+1], WIRE)


class ReceiptTests(AtlasFixture):
    def fixture(self):
        path, result, run = self.yard_run(frames=(28,))
        base = path.parent.parent / "TestSteps"
        target = base / "Saved/DistrictReview/Yard/take/TestSteps"
        target.mkdir(parents=True)
        (target / "TestSteps_00028.png").write_bytes((result.parent / "TestPause_00028.png").read_bytes())
        native = target / "result.txt"
        native.write_text(result.read_text("utf-8-sig").replace("PASS isolated profile",
            "UI rehearsal v1 " + WIRE + "\nPASS rehearsal frame=28 guide.hidden\nPASS rehearsal controls"), "utf8")
        run["request"].update(steps=WIRE, frames=60)
        run.update(shot="TestSteps")
        run["evidence"].update(result_sha256=cat.digest(native), result=native.relative_to(base).as_posix())
        cat.save(base / "run.json", run)
        self.recipe = dict(steps=WIRE, checks=DEMO["checks"], sha256=steps.identity(WIRE))
        return base, native, run

    def accept(self):
        return rehearsal.record("take", "Steps-ride", self.style, "en", yard=self.yard,
                                library=self.library, recipe=self.recipe)

    def test_changed_rehearsal_requires_new_take(self):
        self.fixture()
        self.assertEqual(self.accept(), 1)
        system = dict(shots={"Steps-ride": 60}, rehearsals={"Steps-ride": deepcopy(self.recipe)})
        self.assertEqual(len(rehearsal.collect(system, self.styles, [self.library], SIZE, revision=REV)), 1)
        system["rehearsals"]["Steps-ride"]["sha256"] = steps.identity(WIRE.replace("10.A", "10.D"))
        self.assertFalse(rehearsal.collect(system, self.styles, [self.library], SIZE))

    def test_collect_requires_the_keys_for_this_layout(self):
        self.fixture()
        self.assertEqual(self.accept(), 1)
        canonical = dict(self.recipe, steps=WIRE.replace("10.A", "10.D"))
        canonical["sha256"] = steps.identity(canonical["steps"])
        system = dict(shots={"Steps-ride": 60}, rehearsals={"Steps-ride": canonical})
        canonical["variants"] = {"another": self.recipe}
        self.assertFalse(rehearsal.collect(system, self.styles, [self.library], SIZE))
        canonical["variants"]["regia"] = self.recipe
        self.assertEqual(len(rehearsal.collect(system, self.styles, [self.library], SIZE)), 1)

    def test_changed_observation_rejected_even_with_new_result_hash(self):
        base, native, run = self.fixture()
        original = native.read_text("utf8")
        for line in ("28 guide.hidden", "PASS rehearsal controls", "UI rehearsal v1"):
            native.write_text(original.replace(line, "stale"), "utf8")
            run["evidence"]["result_sha256"] = cat.digest(native)
            cat.save(base / "run.json", run)
            with self.assertRaises(ValueError):
                self.accept()
        self.assertFalse(self.library.exists())

    def test_image_hashes_mandatory_for_new_scripts(self):
        base, native, run = self.fixture()
        del run["evidence"]["image_sha256"]
        cat.save(base / "run.json", run)
        with self.assertRaises(ValueError):
            self.accept()

    def test_import_peer_only_reads_the_named_study(self):
        root = self.root / "outside"
        study = dict(STYLE, id="azurite")
        cat.save(root / "Constantinople1150/Interface/Variants/azurite/style.json", study)
        takes = root / "Work/Interface/Takes"
        takes.mkdir(parents=True)
        peer = ("azurite", str(root))
        self.assertEqual(atlas.peers([peer], self.styles), {"azurite": takes})
        self.assertEqual(self.styles["azurite"]["wire"], cat.wire(study))
        for request in [[("regia", str(root))], [("../bad", str(root))], [peer, peer]]:
            with self.assertRaises(ValueError):
                atlas.peers(request, self.styles)
        with self.assertRaises(ValueError):
            atlas.peers([peer], {"azurite": dict(study, title="Other")})


if __name__ == "__main__":
    unittest.main()
