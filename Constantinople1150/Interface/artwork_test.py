"""In-memory fixtures for the offline artwork and development-menu inventory."""

import hashlib
import json
from pathlib import Path
import struct
import unittest
from unittest.mock import patch
import zlib

if __package__:
    from . import artwork
else:
    import artwork


PAGES = """
Actions AreaShade ArrivalEN ArrivalPT GalataEN GalataPT KeysEN KeysPT Messages
Neighbourhood OptionsEN OptionsPT PlaceEN PlacePT PlanEN PlanPT ReadEN ReadPT
SettingsValues SourcesEN SourcesPT Visitor
""".split()
HILL = "FHNeighbourhood FHPlaceEN FHPlacePT FHPlanEN FHPlanPT".split()
POINTER = b"version https://git-lfs.github.com/spec/v1\noid sha256:" + b"a" * 64 + b"\nsize 1234\n"
CAPTIONS = """raise RuntimeError("do not import the generator")
def captions():
    hints = [('View saved', 'Vista salva'), ('Settings restored', 'Opções restauradas')]
""".encode("utf-8")
MENU = r"""@echo off
set "PROFILES=%LOCALAPPDATA%\not-for-display"
echo.
echo    CHAPTER I
echo    1   Arrival
echo    7   Valley
echo    8   Second campaign
echo    Q   Close
echo %PROFILES%
choice /C 178Q /N /M "    Choose a game mode   "
if errorlevel 4 exit /b 0
set "MODE=%ERRORLEVEL%"
set "SLOT=BronzeYard"
set "FLAGS="
if "%MODE%"=="1" set "FLAGS=-Arrival"
if "%MODE%"=="2" (
    set "FLAGS=-ChapterOne -NoYardSave -DistrictWalk"
    set "SLOT=TheBellPreview"
)
if "%MODE%"=="3" set "SLOT=SecondVoyage"
if /i "%~2"=="--check" (
    echo diagnostics
    set "SLOT=not-for-display"
)
start "test" "%DISTRICT%\Regia.exe" %FLAGS% -UserDir="%PROFILES%\%SLOT%"
""".replace("\n", "\r\n").encode("ascii")


def png(width=2, height=3):
    def chunk(kind, payload):
        return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload))

    header = struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)
    pixels = zlib.compress(bytes((width + 1) * height))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", pixels) + chunk(b"IEND", b"")


def inventory(files):
    district = Path("fixture") / "District"

    def read(path):
        key = path.relative_to(district).as_posix()
        if key not in files:
            raise FileNotFoundError(key)
        return files[key]

    with patch.object(Path, "read_bytes", read):
        return artwork.load(district)


class ArtworkTest(unittest.TestCase):
    def test_guide_input_stays_in_district(self):
        with patch.object(Path, "read_bytes") as read:
            self.assertEqual(artwork._read(Path("fixture") / "District", "../external.png"), b"")
            read.assert_not_called()

    def test_crypt_and_hill_follow_their_recipes(self):
        files = {f"Art/Guide/{name}.png": png() for name in PAGES}
        # Stale sheets in an older checkout must not change its library.
        files.update({f"Checks/Campaign/Guide/{name}.png": png(i + 4, 8) for i, name in enumerate(HILL)})
        files.update({"Art/Guide/CryptPlan.png": png(512, 512), "Art/Guide/FHPlanEN.png": png(999, 5),
                      "Checks/Campaign/Guide/PlayerCapture.png": png()})
        self.assertEqual([p["id"] for p in inventory(files)["pages"]], PAGES)
        files["Tools/grove_map.py"] = b"raise SystemExit(1)"
        self.assertEqual(len(inventory(files)["pages"]), 23)
        files["Tools/campaign_guide.py"] = b"raise SystemExit(1)"
        content = inventory(files)
        pages = {p["id"]: p for p in content["pages"]}
        self.assertEqual(list(pages), sorted(PAGES + ["CryptPlan"] + HILL))
        self.assertFalse(content["missing"])
        self.assertEqual(len({p["file"] for p in pages.values()}), 28)
        self.assertEqual(pages["CryptPlan"]["owner"], "Tools/grove_map.py")
        self.assertEqual(pages["CryptPlan"]["lang"], "both")
        for stem in HILL:
            page, original = pages[stem], pages[stem[2:]]
            self.assertIn("Full city", original["title"])
            self.assertIn("First Hill", page["title"])
            self.assertEqual(page["lang"], original["lang"])
            self.assertEqual(page["owner"], "Tools/campaign_guide.py")
            self.assertEqual(page["source"], f"Checks/Campaign/Guide/{stem}.png")
            self.assertEqual(page["file"], f"art/{stem}.png")
            self.assertEqual(page["sha256"], hashlib.sha256(files[page["source"]]).hexdigest())
        self.assertNotIn("fixture", json.dumps(content))

    def test_partial_hill_reports_only_expected_paths(self):
        files = {"Tools/campaign_guide.py": b"# available", "Art/Guide/FHPlanPT.png": png(),
                 "Checks/Campaign/Guide/FHPlanPT.png": POINTER, "Checks/Campaign/Guide/FHPlaceEN.png": b"bad"}
        expected = {f"Art/Guide/{name}.png" for name in PAGES + ["CryptPlan"]}
        expected.update(f"Checks/Campaign/Guide/{name}.png" for name in HILL)
        self.assertEqual(set(inventory(files)["missing"]), expected)
        self.assertFalse(inventory(files)["pages"])

    def test_complete_guide(self):
        files = {f"Art/Guide/{stem}.png": png(i + 1, 3) for i, stem in enumerate(PAGES)}
        files["Tools/ChapterMenu.cmd"] = MENU
        content = inventory(files)
        self.assertEqual(content["schema"], 1)
        self.assertEqual(content["missing"], [])
        self.assertEqual([p["id"] for p in content["pages"]], PAGES)
        for i, page in enumerate(content["pages"]):
            stem = PAGES[i]
            lang = "en" if stem.endswith("EN") else "pt-BR" if stem.endswith("PT") else "both"
            self.assertEqual(page["lang"], lang)
            self.assertTrue(page["title"] and page["purpose"])
            self.assertEqual(page["owner"], "Tools/guide.py")
            self.assertEqual(page["file"], f"art/{stem}.png")
            self.assertEqual((page["width"], page["height"]), (i + 1, 3))
            digest = hashlib.sha256(files[f"Art/Guide/{stem}.png"]).hexdigest()
            self.assertEqual(page["sha256"], digest)
        self.assertNotIn("fixture", json.dumps(content))

    def test_absent_checkout_and_lfs_pointers(self):
        blank = inventory({})
        self.assertEqual(blank["pages"], [])
        self.assertEqual(blank["missing"], [f"Art/Guide/{stem}.png" for stem in PAGES])
        self.assertEqual(blank["launcher"]["missing"], ["Tools/ChapterMenu.cmd"])
        self.assertEqual(blank, inventory({"Art/Guide/PlanEN.png": POINTER, "Tools/ChapterMenu.cmd": POINTER}))

    def test_partial_checkout_excludes_bad_png_and_unlisted_files(self):
        bad_header = bytearray(png())
        bad_header[19] ^= 1
        content = inventory({
            "Art/Guide/Visitor.png": png(),
            "Art/Guide/PlanEN.png": bytes(bad_header),
            "Art/Guide/PlanPT.png": png()[:-1],
            "Art/Guide/GalataEN.png": png(0, 1),
            "Art/Guide/PlayerCapture.png": png(),
            "Art/Guide/KeysEN.png": POINTER,
        })
        self.assertEqual([p["id"] for p in content["pages"]], ["Visitor"])
        self.assertEqual(len(content["missing"]), 21)
        self.assertIn("Art/Guide/KeysEN.png", content["missing"])
        self.assertNotIn("PlayerCapture", json.dumps(content))

    def test_literal_caption_pairs_in_row_order(self):
        doc = inventory({"Tools/guide.py": CAPTIONS, "Art/Guide/Messages.png": png(720, 304)})
        slices = doc["pages"][0]["slices"]
        self.assertEqual([s["lang"] for s in slices], ["en", "pt-BR"] * 2)
        self.assertEqual([s["text"] for s in slices], ["View saved", "Vista salva", "Settings restored", "Opções restauradas"])
        for row, item in enumerate(slices):
            self.assertEqual((item["row"], item["x"], item["y"], item["width"], item["height"]),
                             (row, 0, row * 76, 720, 76))

    def test_no_caption_invention_when_generator_is_unavailable_or_changed(self):
        for source in (POINTER, b"def captions(): hints = read_private_file()", CAPTIONS):
            with self.subTest(source=source[:12]):
                doc = inventory({"Tools/guide.py": source, "Art/Guide/Messages.png": png(720, 152)})
                self.assertEqual(doc["pages"][0]["slices"], [])

    def test_visible_menu_and_ordinal_branches(self):
        menu = inventory({"Tools/ChapterMenu.cmd": MENU})["launcher"]
        self.assertEqual(menu["owner"], "Tools/ChapterMenu.cmd")
        self.assertEqual(menu["missing"], [])
        self.assertEqual(menu["lines"], ["", "   CHAPTER I", "   1   Arrival", "   7   Valley",
                                         "   8   Second campaign", "   Q   Close", "    Choose a game mode"])
        self.assertEqual(menu["entries"], [
            dict(key="1", slot="BronzeYard", flags=["-Arrival"]),
            dict(key="7", slot="TheBellPreview", flags=["-ChapterOne", "-NoYardSave", "-DistrictWalk"]),
            dict(key="8", slot="SecondVoyage", flags=[]),
        ])
        for private in ("not-for-display", "diagnostics", "PROFILES", "UserDir"):
            self.assertNotIn(private, json.dumps(menu))

    def test_private_or_unrecognised_mode_is_not_guessed(self):
        source = MENU.replace(b"SecondVoyage", b"%PROFILES%").replace(b"-Arrival", b"-Input=%PRIVATE%")
        menu = inventory({"Tools/ChapterMenu.cmd": source})["launcher"]
        self.assertEqual([row["key"] for row in menu["entries"]], ["7"])
        self.assertEqual(menu["missing"], ["Tools/ChapterMenu.cmd#1", "Tools/ChapterMenu.cmd#8"])
        self.assertNotIn("%", json.dumps(menu))


if __name__ == "__main__":
    unittest.main()
