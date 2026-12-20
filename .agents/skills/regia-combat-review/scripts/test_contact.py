"""Small native-receipt fixtures for contact.py. Run with python -B test_contact.py."""
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest
import wave

import contact


class Review(unittest.TestCase):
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

    def test_contacts_and_native_audio(self):
        record, images, audio = self.read()
        self.assertEqual(record["matches"], [1])
        self.assertEqual(record["frames"][1]["hits"], 82)
        self.assertEqual(record["missing"], [0, 1, 2])
        self.assertEqual(record["audio"]["peak"], [0, .5, 0])
        self.assertEqual(images, {})
        self.assertTrue(audio.startswith(b"RIFF"))
        self.assertEqual(self.read(focus="incoming")[0]["frame"], 2)
        self.assertEqual(self.read(frame=0)[0]["frame"], 0)
        with self.assertRaisesRegex(ValueError, "Only 1"):
            self.read(occurrence=2)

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
