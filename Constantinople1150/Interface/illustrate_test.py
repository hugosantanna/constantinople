"""Run python -B -m unittest -v illustrate_test. No renderer, executable or capture library required."""

from base64 import b64decode
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import stat
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import illustrate as api

WEBP = b64decode("UklGRiIAAABXRUJQVlA4IBYAAAAwAQCdASoBAAEADsD+JaQAA3AAAAAA")
PNG = b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=")


class IllustrateTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory(dir=Path(__file__).resolve().parent)
        self.addCleanup(tmp.cleanup)
        self.review = Path(tmp.name) / "review.json"
        self.review.with_name("media").mkdir()
        self.screen = dict(id="piece-kite", area="collection", shot="Collection", frame=312,
                           title="Shield", pt="Escudo", open="Press B.", check="Study the edge.",
                           purpose="Show the kite.", sources=["Yard.cpp"])
        self.book = dict(screens=[self.screen], revision="a" * 40)
        self.payload = {"INDEX.md": b"# Index\n\nContents\n", "book.json": b"{}",
                        "screens/collection.md": b"## piece-kite\n",
                        api.UI + "system.json": b'{"fixtures":{"TestArchive":"A checkpoint."}}',
                        api.UI + "Variants/regia/style.json": b'{"id":"regia"}'}
        self.views = {}
        self.row = dict(self.screen, views=self.views)
        self.data = dict(system=dict(project="Regia", version=1), size=[1, 1], notes="private",
                         variants={"regia": {"id": "regia"}, "peer": {"id": "peer"}},
                         rows=[self.row, {"id": "other", "views": {"regia/en": {"file": "../trap"}}}])
        self.put()

    def put(self, raw=WEBP, png=None):
        digest = sha256(raw).hexdigest()
        png = png or (digest if raw == PNG else "d" * 64)
        name = f"media/{png}." + ("png" if raw == PNG else "webp")
        self.file = self.review.parent / name
        self.file.write_bytes(raw)
        for variant in self.data["variants"]:
            for lang in ("en", "pt-BR"):
                for suffix in ("", "/90", "/180", "/270"):
                    self.views[f"{variant}/{lang}{suffix}"] = dict(
                        file=name, png=png, media_sha256=digest, binary="a" * 64, commit="e" * 40,
                        proof="c" * 64, group="private", note="private")

    def route(self, **fields):
        self.screen.update(id="journal", area="story", shot=None, frame=None)
        self.screen.update(fields)
        self.row.update(self.screen)
        self.payload["screens/story.md"] = b"## journal\n"

    def run_attach(self, variants=("regia",), langs=("en",)):
        self.review.write_text(json.dumps(self.data), encoding="utf8")
        api.attach(self.book, self.payload, self.review, list(variants), list(langs))

    def fails(self, pattern):
        before = deepcopy((self.book, self.payload))
        with self.assertRaisesRegex(ValueError, pattern):
            self.run_attach()
        self.assertEqual(before, (self.book, self.payload))

    def test_angles_languages_and_deduplicated_assets(self):
        self.run_attach(("regia", "peer"), ("pt-BR", "en"))
        items = self.book["illustrations"]
        self.assertEqual(len(items), 16)
        self.assertEqual([(x["angle"], x["frame"]) for x in items[:4]],
                         [(0, 312), (90, 318), (180, 324), (270, 330)])
        self.assertEqual(sum(name.startswith("media/") for name in self.payload), 1)
        page = self.payload[api.PAGE].decode()
        self.assertEqual(page.count("!["), 16)
        self.assertIn("screens/collection.md#piece-kite", page)
        self.assertIn("peer · pt-BR", page)
        self.assertIn("e" * 40, page)
        self.assertNotIn("private", page + json.dumps(items))
        self.assertIn(api.PAGE.encode(), self.payload["INDEX.md"].splitlines()[2])
        self.fails("unfinished")

    def test_png_fixture_and_single_language(self):
        self.put(PNG)
        self.route(shot="TestArchive", frame=90)
        self.run_attach(langs=("pt-BR",))
        item, = self.book["illustrations"]
        self.assertTrue(item["fixture"])
        self.assertEqual((item["lang"], item["frame"], item["angle"]), ("pt-BR", 90, None))
        self.assertEqual(self.payload[item["file"]], PNG)
        self.assertIn(b"Unreal fixture", self.payload[api.PAGE])

    def test_keyboard_route(self):
        self.route(rehearsal={"id": "trial", "frame": 134})
        self.row.update(shot="Steps-trial", rehearsal="trial", frame=134)
        self.run_attach()
        self.assertIn(b"Steps-trial", self.payload[api.PAGE])

    def test_named_stop(self):
        self.route(stop={"route": "BreadTrade", "en": "Carrying", "pt-BR": "CarryPT"})
        self.run_attach(langs=("pt-BR",))
        item, = self.book["illustrations"]
        self.assertEqual((item["stop"], item["frame"]), ("CarryPT", None))

    def test_missing_angle_and_stale_target(self):
        self.row["frame"] += 1
        self.fails("capture target")
        self.row["frame"] -= 1
        del self.views["regia/en/270"]
        self.fails("regia/en/270")
        self.data["rows"].append(self.row)
        self.fails("Duplicate")

    def test_paths_digests_and_unstamped_reviews(self):
        view = self.views["regia/en/180"]
        name = view["file"]
        for bad in ("../secret", "/media/other.webp", "https://site.invalid/secret", name + ":hidden"):
            view["file"] = bad
            self.fails("Unsafe")
        view["file"] = name
        view["media_sha256"] = "0" * 64
        self.fails("digest mismatch")
        del view["media_sha256"]
        self.fails("Rebuild")
        self.put(PNG, "d" * 64)
        self.fails("digest mismatch")

    def test_invalid_container_and_changed_bytes(self):
        self.file.write_bytes(WEBP[:-1] + bytes([WEBP[-1] ^ 1]))
        self.fails("digest mismatch")
        self.put(b"<html>invalid</html>")
        self.fails("Invalid WebP")

    def test_canonical_style_and_fixture(self):
        self.payload[api.UI + "Variants/regia/style.json"] = b'{"id":"regia","shape":{"corners":20}}'
        self.fails("Style changed")
        self.data["variants"]["regia"]["shape"] = {"corners": 20}
        self.data["system"]["fixtures"] = {"Collection": "private"}
        self.run_attach()
        self.assertFalse(any(x["fixture"] for x in self.book["illustrations"]))

    def test_link_and_size_guards(self):
        original = Path.lstat

        def lstat(path):
            if path == self.file.parent:
                return SimpleNamespace(st_mode=stat.S_IFDIR, st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT)
            return original(path)

        with patch.object(Path, "lstat", lstat):
            self.fails("links")
        with patch.object(api, "LIMIT", 30):
            self.fails("oversized.*omit --png")
        self.data["size"] = [512, 512]
        self.fails("viewport")

    def test_book_budget_is_distinct_from_file_limit(self):
        size = self.file.stat().st_size
        with self.assertRaisesRegex(ValueError, "oversized review file"):
            api.local(self.file, size - 1, remaining=0)
        with self.assertRaisesRegex(ValueError, "64 MiB.*WebP"):
            api.local(self.file, size, remaining=size - 1)
        self.assertEqual(api.local(self.file, size, remaining=size), WEBP)

    def test_manual_and_invalid_styles(self):
        self.route()
        self.fails("No native")
        for variants, langs in [(("../unsafe",), ("en",)), (("regia",), ("pt",)), (("regia", "regia"), ("en",))]:
            with self.assertRaisesRegex(ValueError, "unique"):
                self.run_attach(variants, langs)


if __name__ == "__main__":
    unittest.main()
