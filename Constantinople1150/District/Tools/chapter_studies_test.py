"""File-only checks for the local art viewer. No graphics process required."""
import hashlib
import json
from pathlib import Path
import re
import struct
from tempfile import TemporaryDirectory
import unittest
from urllib.parse import unquote
import zlib

import chapter_studies as gallery


def png(value):
    def chunk(name, data):
        return struct.pack(">I", len(data))+name+data+struct.pack(">I", zlib.crc32(name+data))
    return (b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))+
            chunk(b"IDAT", zlib.compress(bytes((0, value, 20, 40))))+chunk(b"IEND", b""))


class ReviewTest(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.studies = self.root / "Studies #1"
        for n, key in enumerate(gallery.STUDIES):
            parent = self.studies / key
            parent.mkdir(parents=True)
            data = png(30+n)
            (parent / f"{key}.png").write_bytes(data)
            doc = "prompt.md" if n == 2 else "Prompt.md"
            (parent / doc).write_text(hashlib.sha256(data).hexdigest().upper(), encoding="utf8")
        self.page = self.root / "Review" / "index.html"

    def test_index_paths_and_labels(self):
        mesh = self.root / "fruit #1.png"
        mesh.write_bytes(png(15))
        label = "Detail </script><script>alert('!')"
        cards = gallery.build(self.studies, self.page, [("mesh", "Bell", label, mesh)])
        page = self.page.read_text(encoding="utf8")
        self.assertEqual(page.count("</script>"), 1)
        self.assertNotIn(str(self.root), page)
        self.assertNotIn("https://", page)
        self.assertEqual(cards, json.loads(re.search(r"const records=(.*);", page).group(1)))
        for card in cards:
            self.assertTrue((self.page.parent / unquote(card["doc"])).is_file())
            self.assertIn("%231", card["original"]["src"])
            self.assertTrue((self.page.parent / unquote(card["original"]["src"])).is_file())
        self.assertEqual(cards[1]["proofs"][0]["label"], label)
        self.assertEqual(cards[1]["proofs"][0]["kind"], "mesh")

    def test_portable(self):
        ref = self.root / "turn.png"
        ref.write_bytes(png(191))
        cards = gallery.build(self.studies, self.page, [("peer", "Attendant", "Turn", ref)], True)
        for card in cards:
            for item in (card["original"], *card["proofs"]):
                path = self.page.parent / unquote(item["src"])
                self.assertTrue(path.resolve().is_relative_to(self.page.parent))
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), item["digest"])
        with self.assertRaises(ValueError):
            gallery.build(self.studies, self.page, bundle=True)

    def test_with_no_proofs(self):
        cards = gallery.build(self.studies, self.page)
        self.assertEqual([len(c["proofs"]) for c in cards], [0, 0, 0])

    def test_stale_reference(self):
        (self.studies / "Bell" / "Bell.png").write_bytes(png(56))
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            gallery.build(self.studies, self.page)
        self.assertFalse(self.page.exists())

    def test_source_cannot_become_a_proof(self):
        path = self.studies / "Tally" / "Tally.png"
        with self.assertRaisesRegex(ValueError, "repeated"):
            gallery.build(self.studies, self.page, [("unreal", "Tally", "Front", path)])

    def test_broken_image(self):
        for data in (b"", png(1)[:20], png(1)[:-1], png(1)[:-5]+b"A"*5):
            with self.assertRaises(ValueError):
                gallery.png_size(data)


if __name__ == "__main__":
    unittest.main()
