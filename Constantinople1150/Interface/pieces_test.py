"""Offline Collection checks. Run python -B -X utf8 pieces_test.py in Interface."""

from collections import Counter
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import pieces

SOURCE = Path(__file__).resolve().parents[1] / "District" / "Source" / "Regia"
ORDER = """sword axe longsword mace staff spear bow longbow crossbow emberblade froststaff
buckler roundshield kite hood helm ridge linen leather mail lamellar robe wraps bracers gloves
hose chausses scales sandals boots greaves sun wave owl balance knot fare
red blue green arrow bolt bowcase boltcase""".split()


def changed(name, before, after):
    """Change a source fragment in memory only, never the checkout."""
    read = Path.read_text

    def modified(path, *args, **kwargs):
        text = read(path, *args, **kwargs)
        if path.name == name:
            if before not in text:
                raise AssertionError(f"Missing test fixture in {name}: {before}")
            return text.replace(before, after, 1)
        return text

    with patch.object(Path, "read_text", modified):
        return pieces.load(SOURCE)


class CollectionTests(unittest.TestCase):
    def test_frames_and_slots(self):
        rows = pieces.load(SOURCE)
        self.assertEqual([r["id"] for r in rows], ORDER)
        self.assertEqual([r["frame"] for r in rows], list(range(0, 1056, 24)))
        self.assertEqual(Counter(r["slot"] for r in rows),
                         dict(weapon=11, shield=3, head=3, torso=5, hands=3, legs=3, feet=3,
                              charm=6, supplies=3, ammunition=2, belt=2))
        self.assertEqual(json.loads(json.dumps(rows)), rows)
        fields = {"id", "title", "pt", "slot", "slot_title", "slot_pt", "description", "description_pt"}
        for row in rows:
            self.assertTrue(all(row[k].strip() for k in fields), row["id"])
            self.assertNotEqual(row["description"], row["description_pt"])

    def test_bilingual_text(self):
        d = {r["id"]: r for r in pieces.load(SOURCE)}
        self.assertEqual(d["sword"]["title"], "Double-edged sword")
        self.assertEqual(d["crossbow"]["slot_pt"], "Mão principal")
        self.assertEqual(d["froststaff"]["pt"], "Bastão de geada")
        self.assertIn("parry", d["buckler"]["description"])
        self.assertIn("Equilíbrio", d["roundshield"]["description_pt"])
        self.assertIn("missiles", d["kite"]["description"])
        self.assertIn("Ridge helm", d["hood"]["description"])
        self.assertIn("kg a mais", d["greaves"]["description_pt"])
        self.assertIn("mana", d["robe"]["description"])
        self.assertIn("Anna's", d["knot"]["description"])
        self.assertEqual(d["green"]["pt"], "Frasco de vigor")
        self.assertEqual(d["arrow"]["slot_pt"], "Munição")
        self.assertEqual(d["bowcase"]["pt"], "Aljava")
        self.assertEqual(d["boltcase"]["title"], "Bolt case")

    def test_relabel_and_comments(self):
        rows = changed("YardKit.cpp", 'TEXT("Espada de dois gumes")',
                       r'/* Weapon("fake"); */ TEXT( "Espada, \"luz\" // mar" )')
        self.assertEqual(rows[0]["pt"], 'Espada, "luz" // mar')
        rows = changed("YardCollectionDraw.cpp", 'TEXT("Virote")', 'TEXT("Virote de teste")')
        self.assertEqual(rows[-3]["pt"], "Virote de teste")

    def test_drift(self):
        for file, before, after, error in (
            ("YardCollection.cpp", '"sword","axe"', '"axe","sword"', "order"),
            ("YardCollection.cpp", '"sword","axe"', '"axe","axe"', "unique"),
            ("YardCollection.cpp", ',"boltcase"', '', "44"),
            ("YardShowcase.cpp", "Span=24", "Span=18", "timing"),
            ("YardShowcase.cpp", "InItem%12", "InItem%8", "timing"),
            ("YardKit.cpp", 'Weapon("sword"', 'Weapon("axe"', "Duplicate"),
            ("YardKit.cpp", 'Slot("charm"', 'Slot("neck"', "slots"),
            ("YardKit.cpp", 'TEXT("Espada de dois gumes")', 'TEXT("")', "Portuguese"),
            ("YardKit.cpp", 'Note("robe"', 'Other("robe"', "Note"),
            ("Yard.h", "DetailPT.IsEmpty()", "true", "predicate"),
            ("YardCollectionDraw.cpp", "!Piece->PlainArmour()", "true", "armour comparisons"),
            ("YardKit.cpp", 'Armor("boots"', 'Other("boots"', "inventory"),
            ("YardCollectionDraw.cpp", 'Id=="arrow")return T', 'Id=="other")return T', "Title"),
        ):
            with self.subTest(file=file, before=before), self.assertRaisesRegex(ValueError, error):
                changed(file, before, after)
        with self.assertRaisesRegex(ValueError, "YardShowcase.cpp"):
            pieces.load(SOURCE / "missing")


if __name__ == "__main__":
    unittest.main()
