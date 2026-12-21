"""Small native-receipt fixtures for contact.py. Run with python -B test_contact.py."""
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest
import wave

import contact


class Review(unittest.TestCase):
    def test_opening_view_can_be_reproduced_in_play(self):
        cue = "vaultStartCamera yaw=22.0 zoom=0.975"
        self.assertFalse(contact.close_view({}, "VaultPack", []))
        for shot in ("Vault", "VaultSolo", "VaultPack"):
            self.assertTrue(contact.close_view({"vault_close_view": True}, shot, [cue, "vaultAngle=right"]))

    def test_reject_wrong_or_unverified_opening_view(self):
        cue = "vaultStartCamera yaw=22.0 zoom=0.975"
        for flag, lines in ((True, []), (True, [cue, cue]), (True, [cue[:-1]+"6"]),
                            (True, [cue.replace("22.0", "-22.0")]), (False, [cue]), ("false", [])):
            with self.assertRaises(ValueError):
                contact.close_view({"vault_close_view": flag}, "VaultSolo", lines)
        with self.assertRaises(ValueError):
            contact.close_view({"vault_close_view": True}, "TestVault", [cue])

    def test_recovery_is_the_residents_escape_from_stagger(self):
        step = dict(kind="dodge", actor=0, type="recover")
        self.assertTrue(contact.matches([step], "recovery"))
        for other in (dict(step, type="none"), dict(step, actor=2), dict(step, kind="evade")):
            self.assertFalse(contact.matches([other], "recovery"))

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.name = self.root / "run.json"
        self.result = self.root / contact.RECEIPT.format("Study", "TestVault")
        self.result.parent.mkdir(parents=True)
        self.rows = [
            "vault 0 1 0 sword idle 140 130 44 0 2 0 0 0 0 -54",
            "event 1 1 hit cut 0 1 40",
            "event 1 2 kill cut 0 1 40",
            "event 1 3 crit cut 0 2 42",
            "vault 1 1 .03 sword light 140 130 44 82 1 3 0 0 0 -54",
            "event 2 4 guard crush 2 0 6",
            "vault 2 1 .06 sword guard 134 130 44 82 1 3 0 0 0 -54",
            "PASS vault encounter", "complete=1"]
        self.result.write_text("\n".join(self.rows), encoding="utf-8")
        with wave.open(str(self.result.with_name("Yard.wav")), "wb") as stream:
            stream.setparams((2, 2, 32000, 0, "NONE", "not compressed"))
            stream.writeframes(bytes(4*1067) + b"\x00\x40\x00\x00" + bytes(4*2132))
        self.run = dict(schema=1, group="Study", shot="TestVault", status="passed", exit_code=0,
                        evidence=dict(result=contact.RECEIPT.format("Study", "TestVault"),
                                      result_sha256=sha256(self.result.read_bytes()).hexdigest()),
                        request=dict(width=1280, height=720, frames=3, step=1, fps=30),
                        language="en", target="packaged", renderer="nullrhi",
                        build=dict(shipping_sha256="e"*64, git_commit="3"*40, stamp="verified"))

    def read(self, **kwargs):
        self.name.write_text(json.dumps(self.run), encoding="utf-8-sig")
        return contact.inspect(self.name, **kwargs)

    def test_lethal_blow_and_last_three(self):
        def hit(n, kind, loss):
            return dict(actor=2, target=0, serial=n, kind=kind, amount=loss)

        names = {2: "keeper"}
        phases = [dict(clock=1.02, hp=20), dict(clock=2.02, hp=14), dict(clock=3., hp=0, phase=4)]
        events = {0: [hit(1, "hit", 20)], 1: [hit(2, "guard", 6)],
                  2: [hit(3, "hit", 14), hit(4, "kill", 14)]}
        rows = ["wound 1 Keeper cut 20 0", "wound 2 keeper slam 6 5", "wound 3 keeper Echo 14 2"]
        self.assertTrue(contact.matches(events[2], "defeat"))
        self.assertFalse(contact.matches(events[1], "defeat"))
        report = contact.wounds(rows, phases, events, names, True)
        self.assertEqual([w["loss"] for w in report], [20, 6, 14])
        self.assertEqual(report[-1]["opening"], "echo")
        for altered in (rows[:-1], rows+[rows[-1]], rows[::-1],
                        rows[:2]+["wound 3 archer echo 14 2"], rows[:2]+["wound 3 keeper echo 20 2"],
                        rows[:2]+["wound 3 keeper echo 14 5"], rows[:2]+["wound 1 keeper echo 14 2"]):
            with self.assertRaises(ValueError):
                contact.wounds(altered, phases, events, names, True)
        events[2].pop()
        with self.assertRaises(ValueError):
            contact.wounds(rows, phases, events, names, True)

    def test_contacts_and_native_audio(self):
        record, images, audio = self.read()
        self.assertEqual(record["joints"], dict(swing=[], statuses=[], stride=[]))
        self.assertEqual(record["matches"], [1])
        self.assertEqual(record["frames"][1]["hits"], 82)
        self.assertEqual(record["missing"], [0, 1, 2])
        self.assertEqual(record["audio"]["peak"], [0, .5, 0])
        self.assertEqual(images, {})
        self.assertTrue(audio.startswith(b"RIFF"))
        self.assertEqual(self.read(focus="incoming")[0]["frame"], 2)
        exact = self.read(frame=0)[0]
        self.assertEqual((exact["frame"], exact["focus"], exact["matches"]), (0, "frame", [0]))
        with self.assertRaisesRegex(ValueError, "occurrence"):
            self.read(frame=0, occurrence=2)
        with self.assertRaisesRegex(ValueError, "Only 1"):
            self.read(occurrence=2)

    def test_warning_and_contact_in_native_window(self):
        points = "0 0 0 0 0 110 0 0 160 8 0 100 60 0 100 30 0 100 30 2 70 30 2 115 0 0 100 30 0 100"
        self.rows += ["participant 0 2 Sentinel", "parryCue 0 2 .125 .122 0 0",
                      "parryCue 1 2 .09 .122 1 0", "guardPose 2 4 2 0 kite " + points]
        self.result.write_text("\n".join(self.rows), encoding="utf-8")
        self.run["evidence"]["result_sha256"] = sha256(self.result.read_bytes()).hexdigest()
        record, images, audio = self.read(focus="guard")
        feedback = record["feedback"]
        self.assertEqual([s["status"] for s in feedback["parry"]], ["warning", "open"])
        row = feedback["catches"][0]["samples"][0]
        self.assertEqual((row["guard_gap"], row["incoming_gap"], row["drift"]), (0, 2, 0))
        self.assertGreater(row["origin_gap"], 30)
        page = "".join(contact.page(record, images, audio))
        self.assertIn("Guard contact", page)
        self.assertIn("Sentinel 2", page)

    def test_contact_after_an_interrupted_stroke(self):
        rows = ["incoming 0 2 keeper heavy .80 .83 1.325 34 54 235 116 " + "0 "*6 + "10 0 100 " + "0 "*9,
                "incoming 0 1 hound heavy .63 .66 1 34 39 152 17 " + "0 "*18,
                "guardPose 1 6 2 0 kite " + "0 "*21 + "13 4 100 " + "0 "*6]
        events = {1: [dict(serial=6, actor=2, target=0, kind="parry")]}
        data = contact.defence.read(rows, [dict(weapon="sword")]*2, events, {2:"keeper"}, 0, 2)
        self.assertEqual(data["catches"][0]["samples"][0]["tip_step"], 5)

    def test_pose_drift_and_archer(self):
        points = "0 0 0 0 0 110 0 0 160 8 0 100 60 0 100 30 0 100 30 2 70 30 2 115 0 0 100 30 0 "
        events = {0: [dict(serial=2, actor=2, target=0, kind="parry")]}
        lines = ["guardPose 0 2 2 0 None " + points + "99", "guardPose 1 2 2 .033 None " + points + "102"]
        info = contact.defence.read(lines, [dict(weapon="longsword")]*2, events, {2:"archer"}, 0, 2)
        rows = info["catches"][0]["samples"]
        self.assertEqual((rows[0]["guard_gap"], rows[1]["drift"], rows[1]["incoming_gap"]), (1, 3, None))
        self.assertIsNone(rows[1]["tip_step"])

    def test_ranged_prediction_and_raised_window(self):
        rows = ["sight 0 5 4 2 .67", "parryCue 1 2 .075 .094 1 1"]
        info = contact.defence.read(rows, [None]*2, {}, {}, 0, 2)
        self.assertEqual(info["parry"][0]["status"], "raised")
        self.assertEqual(info["aim"][0]["contacts"], 4)
        self.assertIn("Held sight", "".join(contact.defence.panel(info, str, str)))
        for bad in ["sight 0 1 0 2 .59", "sight 0 1 1 0 nan", "parryCue 1 2 .2 .122 1 0",
                    "parryCue 0 2 .075 .105 1 2", "guardPose 1 22 1 .03 None " + "0 "*30]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                contact.defence.read([bad], [None]*2, {}, {}, 0, 2)

    def test_received_orders_and_delay(self):
        lines = ["vaultDelay=4", "order 5 None 1 0 0", "order 6 Heavy 0 0 0"]
        states = [{"action": "idle"}] * 7
        window = {"first": 5, "end": 7}
        entries = contact.orders(lines, states, 4, window)
        self.assertEqual(entries[0]["decided"], 1)
        self.assertTrue(entries[0]["guard"])
        self.assertEqual(entries[1]["press"], "heavy")
        self.assertEqual(entries[1]["action"], "idle")
        self.assertFalse(entries[1]["guard"])
        self.assertEqual(contact.orders([], states, 0, window), [])
        for trace, offset in [(lines, 0), (lines, 8), (lines + lines[-1:], 4), (lines[:1], 4),
                              (lines + ["order 7 dodge 0 0 0"], 4), ([], 4), (lines[1:], False)]:
            with self.subTest(lines=trace), self.assertRaises(ValueError):
                contact.orders(trace, states, offset, window)

    def test_controller_table(self):
        self.rows.insert(1, "order 1 light 0 1 0")
        self.result.write_text("\n".join(self.rows), encoding="utf-8")
        self.run["evidence"]["result_sha256"] = sha256(self.result.read_bytes()).hexdigest()
        page = "".join(contact.page(*self.read()))
        self.assertIn("Simulated input", page)
        self.assertIn("repeat</td><td>light", page)

    def test_measured_stroke_and_frozen_joints(self):
        # First target is 20 cm beyond the tip. The blade is parallel to
        # the floor, and the same chest is five cm away on the Z axis.
        pose = ("blade 1 sword light .1500 .1333 .4600 1 0 0 0 20 0 80 120 0 80 "
                "22 0 79 26 2 80 37 180 140 0 0 140 0 85 140 0 165")
        status = "status {} 2 {} 0 10 2 0 10 4 81 11 7 160 8 2 1 11 3 1"
        self.rows.extend([pose, status.format(1, .9), status.format(2, .87)])
        self.result.write_text("\n".join(self.rows), encoding="utf-8")
        self.run["evidence"]["result_sha256"] = sha256(self.result.read_bytes()).hexdigest()
        self.run["renderer"] = "offscreen"
        self.run["request"]["samples"] = "1"
        header = b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR\0\0\5\0\0\0\2\xd0"
        self.result.with_name("TestVault_00001.png").write_bytes(header)
        self.run["evidence"]["image_sha256"] = {"1": sha256(header).hexdigest()}
        record, images, audio = self.read()
        data = record["joints"]
        self.assertEqual(len(data["swing"]), 1)
        self.assertAlmostEqual(data["swing"][0]["gap"], 20.6)
        self.assertEqual(data["swing"][0]["ms"], 16.7)
        self.assertEqual(data["statuses"], [dict(actor=2, first=1, last=2, drift=0., kind="ice")])
        page = "".join(contact.page(record, images, audio))
        self.assertIn("Weapon path", page)
        self.assertIn("Elemental effects", page)
        self.assertIn("<svg", page)

    def test_incoming_paths_are_separate(self):
        states = [dict(clock=t) for t in (.1, .2, .3, 1.2)]
        def swing(frame, actor, elapsed, feet, tip, kind="hound"):
            return (f"incoming {frame} {actor} {kind} heavy {elapsed} .2 .6 34 39 152 17 "
                    f"{feet} 0 0 {feet} 0 103 {tip} 0 103 0 0 0 0 0 103 0 0 166")
        first = swing(0, 2, .1, 280, 120)
        hit = swing(1, 2, .2, 139, 12)
        # Simultaneous swing from the other side, then a separate attack.
        other = swing(1, 4, .2, -290, -144, "ferryman")
        data = contact.joints.analyse([first, hit, other, swing(3, 2, .2, 300, 123)], states, 1)
        dog, pole = data["incoming"]
        self.assertEqual([p["frame"] for p in dog], [0, 1])
        self.assertEqual((dog[-1]["travel"], dog[-1]["ms"], dog[-1]["outside"]), (141, 0, 0))
        self.assertEqual((pole[0]["gap"], pole[0]["outside"]), (144, 110))
        page = "".join(contact.joints.panel(data, 1))
        self.assertIn("Incoming · Hound 2", page)
        self.assertIn("Incoming · Ferryman 4", page)
        self.assertEqual(page.count("<svg"), 2)
        for bad in ([first, first], [hit + " 9"], [hit.replace("139", "nan")],
                    [hit.replace("17 ", "222 ")], [swing(4, 1, .2, 44, 0)]):
            with self.assertRaises(ValueError):
                contact.joints.analyse(bad, states, 1)

    def test_foot_plant_and_repeated_pose(self):
        states = [dict(action="dodge") for _ in range(5)]
        line = "stride {} 4 {} 18 182 {} 0 0 1 11 7 2 14 6 6 8 2 {} 4 3"
        rows = [line.format(0, .9, -13, 10), line.format(1, .1, 1, 0), line.format(2, .2, 7, 10),
                line.format(3, .2, 7, 10), line.format(4, .4, 9, 12)]
        steps = contact.joints.footwork(rows, states, 2)
        self.assertEqual([step["frame"] for step in steps], [1, 2, 3, 4])
        self.assertEqual(steps[1]["toe_l_xy"], 0)
        self.assertEqual(steps[1]["toe_r_xy"], 10)
        self.assertEqual(steps[1]["root_xy"], 6)
        self.assertEqual(steps[2]["root_xy"], 0)
        panel = "".join(contact.joints.panel(dict(swing=[], statuses=[], stride=steps), 2))
        self.assertIn("Footwork · Evade", panel)
        for bad in (rows + rows, ["stride 2 0"], [line.format(2, .1, "nan", 0)],
                    [line.format(2, .1, 1, 0).replace("2 4", "2 3")]):
            with self.assertRaises(ValueError):
                contact.joints.footwork(bad, states, 2)

    def test_impossible_joint_samples(self):
        states, _ = contact.timeline(self.rows, 3)
        for bad in ("blade 0 sword light .16 .15 .46 0 " + "0 " * 15,
                    "blade 1 sword light .16 nan .46 0 " + "0 " * 15,
                    "status 1 4 .25 0 nan " + "0 " * 14, "status 4 1 0 .69 " + "0 " * 15):
            with self.assertRaises(ValueError):
                contact.joints.analyse([bad], states, 1)

    def test_cues_are_grouped_separately_from_impacts(self):
        track = self.result.with_name("Yard.tsv")
        track.write_text("frame\tkind\tactor\tweapon\tspell\tframes\n"
                         "1\tImpact\t0\tSword\tNone\t14720\n"
                         "1\tSwing\t0\tSword\tNone\t5760\n"
                         "2\tDown\t1\tAxe\tNone\t49280\n", encoding="utf-8")
        record, images, audio = self.read(focus="MulTi")
        starts = record["voices"]["starts"]
        self.assertEqual([s["kind"] for s in starts], ["impact", "swing", "down"])
        self.assertEqual(record["voices"]["sha256"], sha256(track.read_bytes()).hexdigest())
        page = "".join(contact.page(record, images, audio))
        self.assertIn("0.460 s", page)
        self.assertIn("+33 ms", page)
        mix = {"first": 2, "end": 3}
        self.assertEqual(contact.voices(track.parent, mix, 3)["starts"], starts[-1:])

    def test_participants_use_creatures_independently_of_the_weapon(self):
        lines = ["participant 1 1 Hound", "participant 1 2 Ferryman"]
        states = [dict(phase=0), dict(phase=1)]
        self.assertEqual(contact.participants(lines, states), {1: "hound", 2: "ferryman"})
        data, images, audio = self.read()
        data["participants"] = contact.participants(lines, states)
        data["voices"] = dict(sha256="a" * 64, starts=[
            dict(actor=1, frame=1, kind="impact", weapon="axe", spell="none", samples=14720)])
        page = "".join(contact.page(data, images, audio))
        self.assertIn("Hound 1</td><td>impact</td><td>axe", page)
        for invalid in ("1 1 other", "0 4 guard", "2 3 archer", "1 3 <img>", "1 0 hound"):
            with self.assertRaisesRegex(ValueError, "participant"):
                contact.participants(lines + ["participant " + invalid], states)

    def test_missing_or_bad_cue_list(self):
        self.assertIsNone(self.read()[0]["voices"])
        track = self.result.with_name("Yard.tsv")
        header = "frame\tkind\tactor\tweapon\tspell\tframes\n"
        row = "1\tImpact\t0\tSword\tNone\t14720\n"
        for data in ("other", header+"bad", header+row.replace("14720", "-1"),
                     header+"3"+row[1:], header+row+"0"+row[1:]):
            with self.subTest(data=data):
                track.write_text(data, encoding="utf-8")
                with self.assertRaises(ValueError):
                    self.read()

    def test_different_bolts_on_one_target_are_not_a_sweep(self):
        _, events = contact.timeline([line.replace("crit cut 0 2", "crit cut 0 1")
                                      for line in self.rows], 3)
        self.assertFalse(contact.matches(events[1], "multi"))

    def test_shipping_names_match_editor(self):
        states, events = contact.timeline([line.replace("hit cut", "Hit Cut").replace("crit cut", "Crit Cut")
                                           .replace("light", "Light") for line in self.rows], 3)
        self.assertTrue(contact.matches(events[1], "multi"))
        self.assertEqual(states[1]["action"], "light")
        self.assertEqual(events[1][0]["type"], "cut")

    def test_ledger_validation(self):
        for index, changed, problem in ((1, "event 1 1 hit cut 0 1 80", "damage"),
                                        (2, "event 1 1 kill cut 0 1 40", "order"),
                                        (3, "event 1 3 hit cut 0 2 NaN", "amount")):
            with self.subTest(problem=problem):
                rows = self.rows[:]
                rows[index] = changed
                with self.assertRaisesRegex(ValueError, problem):
                    contact.timeline(rows, 3)

    def test_replaced_or_unverified_source(self):
        self.run["build"]["stamp"] = "mismatch"
        with self.assertRaisesRegex(ValueError, "stamp"):
            self.read()
        self.run["build"]["stamp"] = "verified"
        self.result.write_text("changed")
        with self.assertRaisesRegex(ValueError, "Changed result"):
            self.read()
        self.run["evidence"]["result"] = "../../result.txt"
        with self.assertRaisesRegex(ValueError, "path"):
            self.read()

    def test_changed_sparse_image(self):
        self.run["request"]["samples"] = "1"
        self.run["renderer"] = "offscreen"
        header = b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR\0\0\5\0\0\0\2\xd0"
        self.result.with_name("TestVault_00001.png").write_bytes(header)
        self.run["evidence"]["image_sha256"] = {"1": "f"*64}
        with self.assertRaisesRegex(ValueError, "Changed image"):
            self.read()

    def test_editor_not_identified_as_verified_shipping(self):
        self.run.update(target="editor", checkout=dict(head="1"*40), language="<script>bad()</script>")
        self.run["build"]["editor_module_sha256"] = "a"*64
        record, images, audio = self.read()
        self.assertEqual(record["identity"]["revision"], "1"*40)
        self.assertIn("unverified", record["identity"]["origin"])
        page = "".join(contact.page(record, images, audio))
        self.assertNotIn("<script>", page)
        self.assertIn("data:audio/wav", page)


if __name__ == "__main__":
    unittest.main()
