"""Offline checks. Run python -B sourcebook_test.py in the Interface folder."""

from contextlib import redirect_stdout
import hashlib
from io import StringIO
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile

import sourcebook as sb


class SourcebookTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name).resolve()
        self.source = self.repo / "checkout"
        self.code = self.source / sb.REGIA
        self.code.mkdir(parents=True)
        self.book = self.repo / sb.OUTPUT / "Sourcebook"
        self.screens = self.source / sb.UI / "Screens"
        self.screens.mkdir(parents=True)
        (self.source / sb.UI / "Design.md").write_text("Regia", encoding="utf8")
        self.draw = self.code / "Guide.cpp"
        self.draw.write_bytes(b'#include "Guide.h"\r\n#include "GuideSites.inl"\r\n')
        (self.code / "Guide.h").write_text('#include "Guide.h"\n#include "Engine.h"\n')
        (self.code / "GuideSites.inl").write_text("123")
        (self.code / "Duel.cpp").write_text("456")
        (self.source / sb.TOOLS).mkdir()
        (self.source / sb.TOOLS / "places.py").write_text("raise SystemExit(9)")
        self.map = dict(id="city-map", title="Map", pt="Mapa da praça", purpose="Find sites.",
                        open="M", check="Labels fit.", sources=["Guide.cpp"], shot="TestGuide", frame=0)
        self.write("city", [self.map])
        self.write("combat", [dict(self.map, id="duel", sources=["Duel.cpp"], shot=None, frame=None)])

    def write(self, area, entries):
        (self.screens / (area + ".json")).write_text(json.dumps(entries), encoding="utf8")

    def run_cli(self, *opts, ok=True):
        output = StringIO()
        with redirect_stdout(output):
            code = sb.main(["--root", str(self.source), "--json", *opts], repo=self.repo)
        message = json.loads(output.getvalue())
        self.assertEqual(code, 0 if ok else 1, message)
        self.assertEqual(message["ok"], ok)
        return message

    def test_expedition_scope_follows_both_the_chest_and_the_descent(self):
        chest = dict(self.map, area="combat", id="expedition-chest", sources=["CryptChest.cpp"])
        selected = set(sb.optional_inputs(self.source, [chest], True))
        for path in (sb.REGIA / "CryptStore.cpp", sb.REGIA / "CryptWalk.cpp", sb.REGIA / "DelveHUD.cpp",
                     sb.REGIA / "CryptThreats.cpp", sb.TOOLS / "CryptExpedition.cmd",
                     sb.REGIA / "CryptMap.cpp", sb.REGIA / "CryptRoute.cpp", sb.TOOLS / "home_check.py",
                     sb.UI.parent / "Docs/ManganaExpeditions.md", sb.UI.parent / "Docs/CryptExpedition.md"):
            self.assertIn(path, selected)
        city = set(sb.optional_inputs(self.source, [dict(self.map, area="city")], True))
        self.assertNotIn(sb.REGIA / "CryptWalk.cpp", city)

    def test_journey_keeps_player_order_and_relevant_catalogues(self):
        key = self.map["id"]
        steps = [dict(screen="duel", action="Finish a bout."), dict(screen=key, action="Check the map.")]
        tour = dict(id="sparring", title="After the bout", purpose="Return to the city.", steps=steps)
        other = dict(tour, id="other", steps=steps[::-1])
        rel = sb.UI / "journeys.json"
        (self.source / rel).write_text(json.dumps([other, tour]), "utf-8")
        self.run_cli("--journey", "no-trip", ok=False)
        self.run_cli("--journey", "sparring", "--area", "city", ok=False)
        info = self.run_cli("--journey", "sparring")
        self.assertEqual(info["screens"], 2)
        book = json.loads((self.book / "book.json").read_text("utf-8"))
        self.assertEqual([row["id"] for row in book["screens"]], ["duel", key])
        self.assertEqual(book["journey"], tour)
        file = book["files"][rel.as_posix()]
        self.assertEqual(json.loads((self.book / file["snapshot"]).read_text("utf-8")), [tour])
        index = (self.book / "INDEX.md").read_text("utf-8")
        self.assertLess(index.index("Finish a bout."), index.index("Check the map."))

    def test_exact_sources_navigation_and_owners(self):
        info = self.run_cli()
        self.assertEqual(info["screens"], 2)
        self.assertEqual(info["revision"], "unknown")
        self.assertEqual(self.repo / info["index"], self.book / "INDEX.md")
        book = json.loads((self.book / "book.json").read_text("utf8"))
        self.assertIn("Mapa da praça", (self.book / "INDEX.md").read_text("utf8"))
        self.assertIn("Manual walkthrough", (self.book / "screens/combat.md").read_text("utf8"))
        sites = book["files"][(sb.REGIA / "GuideSites.inl").as_posix()]
        self.assertEqual(sites["edit"], (sb.TOOLS / "places.py").as_posix())
        self.assertIn((sb.REGIA / "Guide.h").as_posix(), book["files"])
        self.assertIn((sb.UI / "Design.md").as_posix(), book["files"])
        for path, entry in book["files"].items():
            self.assertIn(entry["edit"], book["files"])
            data = (self.book / entry["snapshot"]).read_bytes()
            self.assertEqual(data, (self.source / path).read_bytes())
            self.assertEqual(hashlib.sha256(data).hexdigest(), entry["sha256"])
        for file in self.book.rglob("*"):
            if file.is_file():
                self.assertNotIn(self.repo.as_posix(), file.read_text("utf8"))
            if file.suffix == ".md":
                for link in re.findall(r"\]\(([^)#]+)", file.read_text("utf8")):
                    self.assertTrue((file.parent / link).is_file(), link)
        self.assertFalse((self.source / "Work").exists())

    def test_hill_text_and_generated_edit_paths(self):
        self.write("city", [dict(self.map, sources=["Guide.cpp", "GuideSites.inl"])])
        rules = {f"{world}_only_{field}": [] for world in ("district", "hill")
                 for field in ("ids", "routes", "shots", "journeys")}
        rules["hill_overrides"] = {"city-map": {"open": "Open with View."}}
        (self.source / sb.UI / "maps.json").write_text(json.dumps(rules))
        (self.source / sb.UI / "stops.json").write_text("{}")
        (self.source / sb.TOOLS / "basilica_site.py").write_text("STREET = ()")
        (self.code / "HillInterior.cpp").write_text("Approach")
        for level in ("FirstHill", "HagiaSophia"):
            book, payload = sb.prepare(self.source, screen="city-map", level=level)
            page = payload["screens/city.md"].decode()
            self.assertIn("edit [places.py]", page)
            self.assertEqual("hill_overrides.city-map" in page, level == "FirstHill")
            self.assertEqual(book["screens"][0].get("map_fields", []), ["open"] if level == "FirstHill" else [])
            self.assertIn((sb.TOOLS / "basilica_site.py").as_posix(), book["files"])
            self.assertIn((sb.REGIA / "HillInterior.cpp").as_posix(), book["files"])

    def test_scoped_action_sources(self):
        for file in ("Yard.cpp", "YardMenu.cpp", "StreetTalk.cpp", "StreetLife.cpp", "CampaignProof.cpp",
                     "YardJournal.cpp", "SquareVoices.inl", "StreetStories.cpp"):
            (self.code / file).write_text("fixture")
        (self.source / sb.TOOLS / "street_textcheck.py").write_text("raise SystemExit(9)")
        self.write("city", [dict(self.map, id="reply", sources=["StreetTalk.cpp"], shot="TestCampaign"),
                            dict(self.map, id="gear", sources=["YardMenu.cpp"])])
        reply, _ = sb.prepare(self.source, screen="reply")
        gear, _ = sb.prepare(self.source, screen="gear")
        for file in ("YardJournal.cpp", "CampaignProof.cpp", "StreetLife.cpp", "SquareVoices.inl", "StreetStories.cpp"):
            self.assertIn((sb.REGIA / file).as_posix(), reply["files"])
        self.assertIn((sb.TOOLS / "street_textcheck.py").as_posix(), reply["files"])
        self.assertNotIn((sb.REGIA / "Yard.cpp").as_posix(), reply["files"])
        self.assertIn((sb.REGIA / "Yard.cpp").as_posix(), gear["files"])
        self.assertNotIn((sb.TOOLS / "street_textcheck.py").as_posix(), gear["files"])

    def test_filtering_and_invalid_selection(self):
        self.run_cli("--screen", "duel", "--area", "city", ok=False)
        self.run_cli("--area", "missing", ok=False)
        self.assertFalse(self.book.exists())
        for choice in (("--area", "combat"), ("--screen", "duel")):
            self.assertEqual(self.run_cli(*choice)["screens"], 1)
        self.assertFalse(list(self.book.rglob("Guide*")))
        result = self.run_cli("--area", "city", "--out", "City")
        self.assertEqual(result["index"], "Work/Interface/City/INDEX.md")

    def test_no_replacement_or_output_escape(self):
        self.run_cli()
        self.run_cli()
        index = self.book / "INDEX.md"
        index.write_text("private notes")
        for path in ("Sourcebook", "../escape", str(self.draw), str(self.repo.parent / "outside")):
            self.run_cli("--out", path, ok=False)
        self.assertEqual(index.read_text(), "private notes")
        self.assertTrue(self.draw.read_bytes().startswith(b"#include"))
        self.assertFalse((self.repo / "Work/escape").exists())

    def test_foreign_files_do_not_join_an_edition(self):
        self.run_cli()
        notes = self.book / "screens" / "private.txt"
        notes.write_text("local notes")
        self.run_cli(ok=False)
        self.assertEqual(notes.read_text(), "local notes")

    def test_reject_untrusted_catalogue(self):
        for name in ("../Guide.h", str(self.draw), "Guide.dll", "Guide.cpp:extra", "nested/Guide.h"):
            self.write("city", [dict(self.map, sources=[name])])
            self.run_cli(ok=False)
        self.write("city", [self.map, self.map])
        self.run_cli(ok=False)
        self.assertFalse(self.book.exists())

    def test_reject_binary_pointer_and_host_paths(self):
        for sample in (b"\0image", b"\xff\xfe", b"version https://git-lfs.github.com/spec/v1",
                       b"C:\\Users\\private", b"/home/alice/secret", b"\\\\server\\secret", b"/etc/passwd"):
            self.draw.write_bytes(sample)
            self.run_cli(ok=False)
        self.assertFalse(self.book.exists())

    def test_only_the_native_first_hill_package_literal_is_public(self):
        rel = sb.REGIA / "PalaceBoot.h"
        unit = self.source / rel
        original = 'Name.Contains(TEXT("/OldCity/FirstHill"))'
        unit.write_text(original)
        self.assertEqual(sb.read(self.source, rel)[1], original)
        for private in ('TEXT("/OldCity/FirstHill/private")', original + ' "/home/alice/file"'):
            unit.write_text(private)
            with self.assertRaises(ValueError):
                sb.read(self.source, rel)

    def test_cited_selection_and_context(self):
        ui = self.source / sb.UI
        data = dict(self.map, id="city-ferry", shot=None, frame=None)
        self.write("city", [self.map, data])
        raw = json.dumps(data, ensure_ascii=False, indent=2)
        text = "[\n" + json.dumps(self.map) + ",\n" + raw + "\n]"
        (self.screens / "city.json").write_bytes(text.encode())
        (self.source / "CLAUDE.md").write_text("See AGENTS")
        (self.source / "AGENTS.md").write_text("Use Unreal")
        (ui / "README.md").write_text("Controls")
        (ui / "system.json").write_text("{}")
        (ui / "Variants/regia").mkdir(parents=True)
        (ui / "Variants/regia/style.json").write_text("{}")
        (ui / "Rehearsals").mkdir()
        for name in ("Ferry", "Other"):
            (ui / ("Rehearsals/" + name + ".json")).write_text("{}")
        stops = {"city-ferry": {"route": "Ferry", "en": "Pier", "pt-BR": "Cais"},
                 "duel": {"route": "Other", "en": "West", "pt-BR": "West"}}
        (ui / "stops.json").write_text(json.dumps(stops))
        (self.source / sb.TOOLS / "ChapterMenu.cmd").write_text("menu")
        (self.source / sb.TOOLS / "InterfaceWalk.ps1").write_text("inspect")
        self.run_cli("--screen", "city-ferry")
        source = self.book / "source"
        for name in ("CLAUDE.md", "AGENTS.md", sb.UI / "README.md", sb.TOOLS / "ChapterMenu.cmd",
                     sb.TOOLS / "InterfaceWalk.ps1"):
            self.assertTrue((source / (str(name) + ".txt")).is_file())
        self.assertEqual((source / sb.UI / "Screens/city.json").read_bytes(), ("[\n" + raw + "\n]\n").encode())
        self.assertTrue((source / sb.UI / "Rehearsals/Ferry.json").is_file())
        self.assertFalse((source / sb.UI / "Rehearsals/Other.json").exists())
        self.assertEqual(list(json.loads((source / sb.UI / "stops.json").read_bytes())), ["city-ferry"])
        self.assertTrue((source / sb.UI / "Variants/regia/style.json").is_file())
        self.assertTrue((source / sb.UI / "system.json").is_file())
        book = json.loads((self.book / "book.json").read_bytes())
        self.assertEqual(book["screens"][0]["lines"], [3, 2 + len(raw.splitlines())])
        self.assertIn("Cais", (self.book / "screens/city.md").read_text("utf8"))
        self.assertIn("CLAUDE.md", (self.book / "CONTEXT.md").read_text("utf8"))

    def test_engine_example_and_freshness(self):
        doc = self.source / "README.md"
        doc.write_bytes(b"Engine\nD:\\Epic\\UE_5.9\n")
        self.run_cli()
        book = json.loads((self.book / "book.json").read_bytes())
        row = book["files"]["README.md"]
        self.assertEqual(row["form"], "engine path omitted")
        self.assertNotEqual(row["original_sha256"], row["sha256"])
        self.assertEqual((self.book / row["snapshot"]).read_bytes(), b"Engine\n<UNREAL_ENGINE>\n")
        doc.write_text("changed")
        with self.assertRaisesRegex(ValueError, "Changed during export"):
            sb.check_sources(self.source, book)
        doc.write_text("C:\\Users\\private\\note")
        self.run_cli("--out", "Private", ok=False)

    def test_portable_verified_zip(self):
        info = self.run_cli("--zip")
        path = self.repo / info["archive"]
        self.assertEqual(info["zip_sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
        self.assertEqual(self.run_cli("--zip"), info)
        out = self.repo / "elsewhere"
        with zipfile.ZipFile(path) as archive:
            self.assertIsNone(archive.testzip())
            archive.extractall(out)
        verify = [sys.executable, "-B", str(out / "verify.py")]
        self.assertEqual(subprocess.run(verify, cwd=out, capture_output=True).returncode, 0)
        (out / "INDEX.md").write_text("accidental edit")
        self.assertNotEqual(subprocess.run(verify, cwd=out, capture_output=True).returncode, 0)
        path.write_bytes(b"other")
        self.run_cli("--zip", ok=False)
        self.assertEqual(path.read_bytes(), b"other")

    def test_reject_linked_source_and_destination(self):
        try:
            (self.code / "Alias.cpp").symlink_to(self.draw)
            (self.repo / "Work").symlink_to(self.source, target_is_directory=True)
        except OSError:
            self.skipTest("Symlink creation unavailable on this machine")
        self.run_cli(ok=False)
        self.write("city", [dict(self.map, sources=["Alias.cpp"])])
        with self.assertRaises(ValueError):
            sb.snapshot(self.source, [dict(self.map, area="city", sources=["Alias.cpp"])])
        self.assertFalse((self.source / "Interface").exists())


if __name__ == "__main__":
    unittest.main()
