"""Offline contract for the opt-in native Folio. No claim about rendered pixels."""
from __future__ import annotations

import hashlib
from pathlib import Path
import re
import struct
import unittest

from catalogue import DISTRICT, HERE, read, wire


class FolioContract(unittest.TestCase):
    def test_iron_polish_keeps_its_own_native_and_atlas_selection(self):
        source = (DISTRICT / "Source/Regia/InterfaceStyle.cpp").read_text("utf8")
        values = {p.parent.name: wire(read(p)) for p in (HERE / "Variants").glob("*/style.json")}
        value = values.pop("iron-polish")
        self.assertNotIn(value, values.values())
        start = source.index("const TCHAR* IronPolishStyle()")
        self.assertIn(f'return TEXT("{value}")', source[start:].split("}", 1)[0])
        self.assertIn('TEXT("RegiaIronPolish")', source)
        self.assertIn("Wire=IronPolishStyle();", source)

    def test_the_review_and_player_request_the_same_style(self):
        source = (DISTRICT / "Source/Regia/InterfaceStyle.cpp").read_text("utf8")
        variants = {p.parent.name: wire(read(p)) for p in (HERE / "Variants").glob("*/style.json")}
        start = source.index("const TCHAR* FolioStyle()")
        value = re.search(r'return TEXT\("([0-9a-f]{90})"\)', source[start:])
        self.assertIsNotNone(value)
        self.assertEqual(value[1], variants["folio"])
        self.assertNotEqual(value[1], variants["regia"])
        for script in ("BellVault", "FirstHillMenu", "Yard"):
            commands = (DISTRICT / "Tools" / f"{script}.ps1").read_text("utf8")
            self.assertIn("[switch]$Folio", commands)
            self.assertIn("if($Folio){$flags+='-RegiaFolio'}", commands)

    def test_iron_is_distinct_and_the_review_uses_the_live_player_switch(self):
        source = (DISTRICT / "Source/Regia/InterfaceStyle.cpp").read_text("utf8")
        values = {p.parent.name: wire(read(p)) for p in (HERE / "Variants").glob("*/style.json")}
        start = source.index("const TCHAR* IronStyle()")
        player = re.search(r'return TEXT\("([0-9a-f]{90})"\)', source[start:])
        self.assertIsNotNone(player)
        self.assertEqual(values["iron"], player[1])
        self.assertNotIn(player[1], [v for k, v in values.items() if k != "iron"])
        for script in ("BellVault", "FirstHillMenu", "Yard"):
            commands = (DISTRICT / "Tools" / f"{script}.ps1").read_text("utf8")
            self.assertIn("[switch]$Iron", commands)
            self.assertIn("if($Iron){$flags+='-RegiaIron'}", commands)
            self.assertIn("if($Folio -and $Iron)", commands)

    def test_roundels_cover_the_live_equipment_spells_talents_and_callings(self):
        source = DISTRICT / "Source/Regia"
        kit = (source / "YardKit.cpp").read_text("utf8")
        people = (source / "ArrivalDraw.cpp").read_text("utf8")
        code = (source / "Folio.cpp").read_text("utf8")
        manifest = people.split("FAnswer Manifest[]={", 1)[1].split("};", 1)[0]
        roles = set(re.findall(r'^\s*\{TEXT\("(\w+)"\)', manifest, flags=re.M))
        gear = set(re.findall(r'\b(?:Weapon|Armor|Art)\("(\w+)"', kit))
        self.assertEqual(6, len(roles))
        self.assertEqual(43, len(gear))
        lessons = (source / "YardTrees.cpp").read_text("utf8")
        studies = re.findall(r'Study\("(\w+)","(\w+)"', lessons)
        emblems = {symbol for pair in studies for symbol in pair}
        self.assertEqual(18, len(emblems))
        turntable = (source / "YardCollection.cpp").read_text("utf8")
        items = re.search(r'Catalogue=\{([^}]+)\}', turntable)
        catalogue = set(re.findall(r'"(\w+)"', items[1]))
        self.assertEqual(44, len(catalogue))
        hunt = (source / "YardHunt.cpp").read_text("utf8")
        roster = hunt.split("Roster[]={", 1)[1].split("};", 1)[0]
        quarry = set(re.findall(r'^\s*\{"(\w+)"', roster, flags=re.M))
        self.assertEqual(8, len(quarry))
        markers = quarry | {"bell", "house", "gate", "lamp", "mount", "yard", "victory", "defeat", "dummy"}
        symbols = roles | gear | emblems | catalogue | markers | {"swordkite", "ingot", "silver", "amber", "trophy"}
        marks = re.findall(r'\{"(\w+)",EPlate::(\w+),(\d+),(\d+),(\d+)\}', code)
        self.assertEqual(symbols, {m[0] for m in marks})
        self.assertEqual(len(symbols), len(marks))
        crops = {}
        for subject, sheet, cx, cy, radius in marks:
            x, y, r = int(cx), int(cy), int(radius)
            self.assertTrue(0 < r <= min(x, y, 1536 - x, 1024 - y), subject)
            for px, py, pr in crops.setdefault(sheet, []):
                self.assertGreaterEqual((px - x)**2 + (py - y)**2, (pr + r)**2, subject)
            crops[sheet].append((x, y, r))
        for sheet, circles in crops.items():
            self.assertEqual(6, len(circles), sheet)
            data = (DISTRICT / f"Art/Folio/{sheet}.png").read_bytes()[:24]
            if data.startswith(b"version https://git-lfs"):
                continue
            self.assertEqual((1536, 1024), struct.unpack(">II", data[16:24]), sheet)

    def test_every_illustration_is_staged_and_credited(self):
        root = DISTRICT / "Art/Folio"
        declared = {row["file"]: row for row in read(DISTRICT.parent / "SourceFiles.json")}
        module = (DISTRICT / "Source/Regia/Regia.Build.cs").read_text("utf8")
        implementation = (DISTRICT / "Source/Regia/Folio.cpp").read_text("utf8")
        credits = (root / "README.md").read_text("utf8")
        private = (DISTRICT / "Tools/HillPackage.ps1").read_text("utf8")
        self.assertIn("Copy-HillDirectory 'Art/Folio'", private)
        self.assertIn("$(ProjectDir)/Art/Folio/", module)
        staging = re.search(r'foreach\(string Page in new string\[\]\{(.+?)\}', module)
        self.assertIsNotNone(staging)
        names = re.findall(r'"([A-Za-z]+)"', staging[1])
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(set(names), {p.stem for p in root.glob("*.png")})
        self.assertEqual(set(names), {Path(p).stem for p in declared if p.startswith("District/Art/Folio/")})
        page_ids = re.search(r"enum class EPlate\s*:\s*uint8 \{([^}]+)\}",
                             (DISTRICT / "Source/Regia/Folio.h").read_text("utf8"))[1]
        labels = [s.strip() for s in page_ids.split(",")]
        mapping = re.search(r"Names\[\]=\{([^}]+)\}", implementation)[1]
        self.assertEqual(re.findall(r'TEXT\("([A-Za-z]+)"\)', mapping), labels[:-1])
        self.assertEqual(set(labels[:-1]), set(names))
        for name in names:
            file = root / f"{name}.png"
            self.assertIn(f"]({file.name})", credits)
            data = file.read_bytes()
            record = declared["District/Art/Folio/" + file.name]
            if data.startswith(b"version https://git-lfs.github.com/spec/v1"):
                self.assertIn(f"oid sha256:{record['sha256']}".encode(), data)
                self.assertIn(f"size {record['size']}".encode(), data)
                continue
            self.assertEqual(len(data), record["size"])
            self.assertEqual(hashlib.sha256(data).hexdigest(), record["sha256"])
            self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
            w, h = struct.unpack(">II", data[16:24])
            self.assertGreaterEqual(min(w, h), 512)


if __name__ == "__main__":
    unittest.main()
