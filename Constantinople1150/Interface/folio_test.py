"""Offline contract for the opt-in native Folio. No claim about rendered pixels."""
from __future__ import annotations

import hashlib
from pathlib import Path
import re
import struct
import unittest

from catalogue import DISTRICT, HERE, read, wire


class FolioContract(unittest.TestCase):
    def test_the_review_and_player_request_the_same_style(self):
        source = (DISTRICT / "Source/Regia/InterfaceStyle.cpp").read_text("utf8")
        variants = {p.parent.name: wire(read(p)) for p in (HERE / "Variants").glob("*/style.json")}
        start = source.index("const TCHAR* FolioStyle()")
        value = re.search(r'return TEXT\("([0-9a-f]{90})"\)', source[start:])
        self.assertIsNotNone(value)
        self.assertEqual(value[1], variants["folio"])
        self.assertNotEqual(value[1], variants["regia"])
        for script in ("BellVault", "FirstHillMenu"):
            commands = (DISTRICT / "Tools" / f"{script}.ps1").read_text("utf8")
            self.assertIn("[switch]$Folio", commands)
            self.assertIn("if($Folio){$flags+='-RegiaFolio'}", commands)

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
