"""Offline atlas checks. Run python -B -X utf8 atlas_test.py in Interface."""

from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from types import SimpleNamespace
import struct
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import zipfile
import zlib

import atlas
import catalogue as cat
import daphne
import map_scope
import publish
import rehearsal as rec


SIZE = (1600, 900)
REV = "ab" * 20
BINARY = "c3" * 32
TIME = "2026-12-20T01:54:48.1648796Z"
ROLES = "Ivory Gold Honey Brass Ink Slate Mist Smoke Edge Light Up Down Azure Rose".split()
STYLE = dict(id="regia", title="Regia", subtitle="Street", description="Lamp light.",
             shape=dict(corners=100, stroke=100, flower=True),
             palette={name: f"{i:02X}C0FF" for i, name in reversed(list(enumerate(ROLES)))})
SYSTEM = dict(version=1, roles={role: role for role in ROLES}, families=[dict(id="city")],
              shots={"TestPause": 576}, walks=["Flight"])
STOP = {"route": "Flight", "en": "Bakery", "pt-BR": "Dusk"}
SCREEN = dict(id="city-pause", title="Pause", pt="Pausa", purpose="Pause the walk.",
              open="Esc", check="Resume has focus.", sources=["PauseMenu.cpp"], shot="TestPause", frame=12)


def png(value, width=1600, height=900):
    """Produce valid, distinct, solid greyscale PNGs without an image library."""
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))

    header = struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)
    pixels = (b"\0" + bytes([value]) * width) * height
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) +
            chunk(b"IDAT", zlib.compress(pixels, 1)) + chunk(b"IEND", b""))


class CatalogueTests(unittest.TestCase):
    def test_two_maps_have_complete_and_disjoint_story_routes(self):
        template, rows, _ = cat.catalogue()
        policy = cat.read(cat.HERE / "maps.json")
        books = {}
        for label in ("district", "first-hill"):
            system = deepcopy(template)
            cards = map_scope.apply(system, rows, policy, map_scope.choose(label))
            books[label] = {r["id"]: r for r in cards}
            hill = label == "first-hill"
            self.assertEqual(system["shots"]["TestCampaign"], 1890 if hill else 5400)
            self.assertEqual("GalataShow" in system["walks"], not hill)
            self.assertEqual("TrackViews" in system["walks"], hill)
            self.assertEqual("Steps-first-hill" in system["shots"], hill)
            encounters = {"TestVaultDoor", "TestVault", "VaultPack", "VaultSolo",
                          "TestExpedition", "TestExpeditionLoad"}
            self.assertEqual(encounters.intersection(system["shots"]), encounters if hill else set())
            self.assertEqual(encounters.intersection(system["fixtures"]), encounters if hill else set())
            self.assertEqual("vault-loft" in books[label], hill)
            self.assertEqual("vault-map" in books[label], hill)
            self.assertEqual("vault-keeper" in books[label], hill)
            self.assertEqual("vault-echo" in books[label], hill)
            self.assertEqual("vault-current" in books[label], hill)
            self.assertEqual("first-hill-expedition" in {j["id"] for j in system["journeys"]}, hill)
            self.assertEqual("first-hill-daphne" in {j["id"] for j in system["journeys"]}, hill)
            self.assertEqual(set(daphne.STOPS).intersection(books[label]), set(daphne.STOPS) if hill else set())
            if hill:
                tours = {j["id"]: [books[label][s["screen"]] for s in j["steps"]] for j in system["journeys"]}
                self.assertEqual([r["id"] for r in tours["first-hill-daphne"]], list(daphne.STOPS))
                palace = cat.plan(system, tours["first-hill-daphne"])
                self.assertEqual([(j["shot"], j["frames"], len(j["samples"])) for j in palace],
                                 [("DaphneWatchers", 2700, 5), ("DaphneCoffer", 2700, 7)])
                self.assertEqual([j["native"] for j in palace], ["TestExpedition", "TestExpedition"])
                self.assertEqual([j["flags"] for j in palace],
                                 [["-DaphneSeed", "1150"], ["-DaphneSeed", "1151", "-DaphneRisk"]])
                self.assertGreater(palace[-1]["samples"][-1], 2160)
                self.assertEqual([(j["shot"], j["frames"]) for j in cat.plan(system, tours["first-hill-expedition"])],
                                 [("TestExpedition", 2160), ("TestExpeditionLoad", 2160)])
            for screen in ("expedition-chest", "expedition-map", "expedition-offer", "expedition-routes",
                           "expedition-reload", "expedition-protected"):
                self.assertEqual(screen in books[label], hill)
            for screen in ("vault-return-cut", "vault-finish", "vault-guard", "vault-parry", "vault-evade", "vault-shatter"):
                self.assertEqual(screen in books[label], hill)
            self.assertEqual("campaign-unlocked" in books[label], not hill)
            self.assertEqual("knot-first-hill-ledger" in books[label], hill)
            self.assertEqual(sum(r["area"] == "options" for r in cards), 16 if hill else 15)
            self.assertEqual("MilionEntry" in system["walks"], hill)
            for screen, stop in (("city-milion-welcome", "Mese"), ("pause-milion-key-guide", "Augustaion")):
                self.assertEqual(screen in books[label], hill)
                if hill:
                    self.assertEqual(books[label][screen]["stop"],
                                     {"route": "MilionEntry", "en": stop, "pt-BR": stop})
            options = {r["id"] for r in cards if r["area"] == "options"}
            self.assertEqual(len(options - {"opening-mangana"}), 15)
            self.assertEqual("opening-mangana" in options, hill)
            if hill:
                self.assertIsNone(books[label]["opening-mangana"]["shot"])
            self.assertEqual({r["shot"] for r in cards if r["shot"]}, set(system["shots"]))
            for job in cat.plan(system, cards):
                self.assertLess(max(job["samples"]), job["frames"])
        self.assertEqual(set().union(*books.values()), {r["id"] for r in rows})
        self.assertNotEqual(books["district"]["city-quest-map"]["check"],
                            books["first-hill"]["city-quest-map"]["check"])

    def test_invalid_map_directives(self):
        system, rows, _ = cat.catalogue()
        policy = cat.read(cat.HERE / "maps.json")
        for key, bad in (("hill_only_ids", ["missing-card"]), ("hill_only_routes", ["GalataShow"]),
                         ("hill_only_journeys", []), ("hill_only_shots", ["TestPause"]),
                         ("hill_overrides", {"city-quest-map": {"sources": ["Test.cpp"]}})):
            with self.subTest(field=key), self.assertRaises(ValueError):
                for level in map_scope.NAMES:
                    map_scope.apply(deepcopy(system), rows, dict(policy, **{key: bad}), level)

    def test_native_map_confirmation_is_exact(self):
        echo = "UI map v1 FirstHill"
        self.assertEqual(map_scope.match({}, []), "HagiaSophia")
        stamp = dict(level="FirstHill")
        self.assertEqual(map_scope.match(stamp, ["PASS", echo]), "FirstHill")
        for lines in ([], [echo, echo], [echo, "UI map"], ["UI map v1 HagiaSophia"],
                      [echo.lower()], [echo + " "], ["UI map v2 FirstHill"]):
            with self.subTest(lines=lines), self.assertRaises(ValueError):
                map_scope.match(stamp, lines)
        for level in (None, "hill", [], 1):
            with self.assertRaises(ValueError):
                map_scope.choose(None, dict(level=level))

    def test_checkout_catalogue_and_native_defaults(self):
        system, rows, variants = cat.catalogue()
        self.assertEqual(list(variants)[0], "regia")
        default = deepcopy(variants["regia"])
        default["palette"]["Gold"] = "ffffff" if default["palette"]["Gold"] != "ffffff" else "000000"
        with self.assertRaises(ValueError):
            cat.check_native(default)
        self.assertEqual(len({r["id"] for r in rows}), len(rows))
        self.assertEqual({r["area"] for r in rows}, {f["id"] for f in system["families"]})
        jobs = cat.plan(system, rows)
        self.assertEqual({(j["shot"], n) for j in jobs for n in j["samples"]},
                         {(r["shot"], frame) for r in rows if r["shot"] for _, frame in cat.exposures(r)})
        for lang in cat.LANGS:
            self.assertEqual({j["route"] for j in cat.route_plan(rows, lang)}, set(system["walks"]))

    def test_turntable_requires_a_complete_native_mesh_ledger(self):
        row = dict(SCREEN, shot="Collection", frame=72, piece={"id": "mace"})
        self.assertEqual(cat.exposures(row), [(0, 72), (90, 78), (180, 84), (270, 90)])
        lines = ["piece 0 sword triangles=40 extent=X=1", "piece 1 axe triangles=71 extent=X=2",
                 "PASS turntable 2"]
        self.assertEqual(rec.collection_ids(lines, 48), ["sword", "axe"])
        self.assertEqual(rec.collection_ids([line.replace("axe", "Axe") for line in lines], 48), ["sword", "axe"])
        for bad in (lines[1:], lines[:-1], [lines[0], lines[1].replace("axe", "sword"), lines[2]],
                    [lines[0], lines[1].replace("=71", "=0"), lines[2]]):
            with self.assertRaises(ValueError):
                rec.collection_ids(bad, 48)
        with self.assertRaises(ValueError):
            rec.collection_ids(lines, 24)

    def test_style_byte_order_and_limits(self):
        rgb = b"".join(bytes([i, 192, 255]) for i in range(14))
        self.assertEqual(cat.wire(STYLE), (rgb + bytes([100, 100, 1])).hex())
        for corner, stroke in [(0, 65), (175, 180)]:
            shape = dict(corners=corner, stroke=stroke, flower=False)
            self.assertEqual(bytes.fromhex(cat.wire(dict(STYLE, shape=shape))), rgb + bytes([corner, stroke, 0]))
        for changes in [dict(corners=-1), dict(corners=176), dict(stroke=64), dict(stroke=181),
                        dict(corners=True), dict(stroke=100.0), dict(flower=1), dict(width=2)]:
            with self.subTest(shape=changes), self.assertRaises(ValueError):
                cat.wire(dict(STYLE, shape=dict(STYLE["shape"], **changes)))
        for changes in [dict(id="Bad"), dict(id="a"*33), dict(title=" "), dict(wire="extra"),
                        dict(palette={}), dict(palette=dict(STYLE["palette"], Gold="#abc123")),
                        dict(palette=dict(STYLE["palette"], Gold="abXX12"))]:
            with self.subTest(style=changes), self.assertRaises(ValueError):
                cat.wire(dict(STYLE, **changes))

    def test_owners_and_screen_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp).resolve()
            (source / "PauseMenu.cpp").touch()
            seen = set()
            cat.check_screen(SCREEN, SYSTEM, seen, source)
            with self.assertRaises(ValueError):
                cat.check_screen(SCREEN, SYSTEM, seen, source)
            bad = [dict(frame=i) for i in (-1, True, 12.0, 576)]
            bad += [dict(shot=None), dict(shot="Other"), dict(pt=""), dict(extra=0), dict(id="a--b")]
            bad += [dict(sources=paths) for paths in ([], ["../PauseMenu.cpp"], ["Missing.cpp"],
                    ["PauseMenu.cpp"] * 2, ["file.exe"], [str(source / "PauseMenu.cpp")])]
            for changes in bad:
                with self.subTest(fields=changes), self.assertRaises(ValueError):
                    cat.check_screen(dict(SCREEN, **changes), SYSTEM, set(), source)

    def test_route_and_frame_selection(self):
        rows = [dict(SCREEN, area="city", frame=42), dict(SCREEN, area="city", id="other"),
                dict(SCREEN, area="extra", id="also"), dict(SCREEN, area="extra", id="early", frame=0)]
        self.assertEqual(cat.plan(SYSTEM, rows), [dict(shot="TestPause", frames=576, samples=[0, 12, 42])])
        self.assertEqual(cat.plan(SYSTEM, rows, area=["extra"], ids=["other", "also"],
                                  shots=["TestPause"])[0]["samples"], [12])
        for filters in [dict(shots=["Other"]), dict(ids=["typo"]), dict(area=["x"]),
                        dict(area=["city"], ids=["early"])]:
            with self.subTest(filters=filters), self.assertRaises(ValueError):
                cat.plan(SYSTEM, rows, **filters)
        with self.assertRaises(ValueError):
            cat.plan(SYSTEM, [dict(rows[0], frame=i) for i in range(257)])
        with self.assertRaisesRegex(ValueError, "sampled frames"):
            cat.plan(SYSTEM, [dict(rows[0], frame=575, piece={})])
        stops = [dict(stop=STOP), dict(stop=STOP), dict(stop=dict(STOP, route="Other"))]
        for lang in cat.LANGS:
            self.assertEqual(cat.route_plan(stops, lang, ["Flight"]), [dict(route="Flight", samples=[STOP[lang]])])
        with self.assertRaises(ValueError):
            cat.route_plan(stops, "en", ["Flight", "missing"])

    def test_catalogue_rejects_conflicting_families_variants_and_stops(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(cat, "check_native"):
            ui = Path(temp).resolve()
            screens = ui / "Screens/city.json"
            system = ui / "system.json"
            stops = ui / "stops.json"
            style = ui / "Variants/regia/style.json"
            pair = [dict(screen="city-pause", action="Pause."), dict(screen="flight", action="Look down.")]
            tour = dict(id="pair", title="Meet the city", purpose="Explore controls.", steps=pair)
            journeys = ui / "journeys.json"
            files = {journeys: [tour], system: SYSTEM, screens: [SCREEN, dict(SCREEN, id="flight", shot=None, frame=None)],
                     stops: {"flight": STOP}, style: STYLE}
            for path, data in files.items():
                cat.save(path, data)
            with patch.object(cat, "HERE", ui):
                self.assertEqual(cat.catalogue()[1][1]["stop"], STOP)
                for path, bad in [(system, dict(SYSTEM, families=SYSTEM["families"] * 2)),
                                  (system, dict(SYSTEM, families=[dict(id="other")])),
                                  (system, dict(SYSTEM, shots={"Check": 576})),
                                  (system, dict(SYSTEM, shots={**SYSTEM["shots"], "TestSteps": 12})),
                                  (screens, []), (screens, [SCREEN, SCREEN]),
                                  (journeys, [tour, tour]), (journeys, [dict(tour, steps=pair * 2)]),
                                  (journeys, [dict(tour, steps=[pair[0], dict(pair[1], screen="old")])]),
                                  (journeys, [dict(tour, steps=[pair[0], dict(pair[1], action="")])]),
                                  (stops, {"missing": STOP}), (stops, {SCREEN["id"]: STOP}),
                                  (stops, {"flight": dict(STOP, route="TestPause")}),
                                  (stops, {"flight": dict(STOP, en="../outside")}),
                                  (style, dict(STYLE, id="other"))]:
                    cat.save(path, bad)
                    with self.subTest(file=path.name, value=bad), self.assertRaises(ValueError):
                        cat.catalogue()
                    cat.save(path, files[path])


class AtlasFixture(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.work = self.root / "review"
        self.yard = self.root / "yard"
        self.library = self.work / "Takes"
        self.style = dict(STYLE, wire=cat.wire(STYLE))
        self.styles = {"regia": self.style}
        self.rows = [dict(SCREEN, area="city"),
                     dict(SCREEN, id="city-flight", area="city", shot=None, frame=None, stop=STOP),
                     dict(SCREEN, id="city-manual", area="city", shot=None, frame=None)]
        self.stamp = dict(stamp="verified", git_commit=REV, shipping_sha256=BINARY, executable_sha256=BINARY)
        empty = {name + "_only_" + field: [] for field in ("ids", "shots", "routes", "journeys")
                 for name in ("district", "hill")}
        cat.save(self.root / "maps.json", dict(empty, hill_overrides={}))

    def cli(self, *args, ok=True):
        out, err = StringIO(), StringIO()
        system = dict(deepcopy(SYSTEM), journeys=deepcopy(getattr(self, "trips", [])))
        with patch.object(atlas, "catalogue", return_value=(system, deepcopy(self.rows), self.styles)), \
             patch.object(atlas, "HERE", self.root), \
             patch.multiple(publish, WORK=self.work, TAKES=self.library, DISTRICT=self.root / "District"), \
             redirect_stdout(out), redirect_stderr(err):
            status = atlas.main(args)
        self.assertEqual(status, 0 if ok else 1, out.getvalue() + err.getvalue())
        return out.getvalue()

    def yard_run(self, group="take", lang="en", frames=(12, 42), *, legacy=False, shot="TestPause"):
        base = self.yard / group / shot
        folder = base / "Saved/DistrictReview/Yard" / group / shot
        folder.mkdir(parents=True)
        samples = "_".join(map(str, frames))
        result = folder / "result.txt"
        result.write_text(f"UI style v1 {self.style['wire']}\nUI samples v1 {samples}\n"
                          "PASS isolated profile\ncomplete=1\n", encoding="utf-8-sig")
        hashes = {}
        for frame in frames:
            data = png(frame % 256)
            (folder / f"{shot}_{frame:05d}.png").write_bytes(data)
            hashes[str(frame)] = sha256(data).hexdigest()
        evidence = dict(result_sha256=cat.digest(result), images_checked=len(frames), failed_lines=0,
                        result=result.relative_to(base).as_posix(), pass_lines=1)
        if not legacy:
            evidence["image_sha256"] = hashes
        request = dict(style=self.style["wire"], samples=samples, frames=576, width=1600, height=900,
                       view="Player", step=1, fps=30, clean=False, system_font=False, logic_only=False,
                       meet_at_well=False, night=False, arrival=False, district_walk=False, mix=False)
        run = dict(group=group, shot=shot, language=lang, schema=1, status="passed", exit_code=0,
                   renderer="offscreen", target="packaged", request=request, build=deepcopy(self.stamp),
                   finished_utc=TIME, evidence=evidence)
        path = base / "run.json"
        cat.save(path, run)
        return path, result, run

    def record(self, group="take", lang="en", **kwargs):
        return rec.record(group, "TestPause", self.style, lang, yard=self.yard, library=self.library, **kwargs)

    def walk_run(self, lang="en"):
        base = self.root / ("walk-" + lang)
        folder = base / "Saved/DistrictReview/Flight"
        folder.mkdir(parents=True)
        name = STOP[lang]
        route = folder.with_suffix(".json")
        cat.save(route, dict(stops=[[s, 0, 0, 0, 0, 0, 1, False, True] for s in ("Bakery", "_Turn", "Dusk")]))
        result = folder / "result.txt"
        result.write_text(f"UI style v1 {self.style['wire']}\nwidth=1600\nheight=900\nstops=3\n"
                          "portraitGaps=0\npassed=1\n", encoding="utf8")
        image = folder / (name + ".png")
        image.write_bytes(png(91 if lang == "en" else 92))
        shot = dict(name=name, language=lang, sha256=cat.digest(image), path=image.relative_to(base).as_posix())
        evidence = dict(result_sha256=cat.digest(result), route_sha256=cat.digest(route), stops=3,
                        route=route.relative_to(base).as_posix(), result=result.relative_to(base).as_posix())
        run = dict(schema=1, target="launcher", renderer="offscreen", status="passed", exit_code=0,
                   route="Flight", width=1600, height=900, fps=30, language=lang, style=self.style["wire"],
                   request=dict(style=self.style["wire"], samples=[name], show_ui=True, mute=True),
                   build=deepcopy(self.stamp), finished_utc=TIME, evidence=evidence, shots=[shot])
        cat.save(base / "run.json", run)
        return base, result, run

    def inspect_walk(self, base, lang="en"):
        job = dict(route="Flight", samples=[STOP[lang]])
        return rec.inspect_walk(base, "walk-" + lang, job, self.style, lang)


class DaphneTests(AtlasFixture):
    def visit(self, shot):
        seed, risk, room = daphne.ROUTES[shot]
        # Synthetic observation times only. No checkout frame is inferred from this fixture.
        events = ("palace stair", "walked down to workshop", "winch unlatched", "winch balanced",
                  "route selected", "landmark on foot", "palace briefing and patrol", "banked at stairs",
                  "safe workshop landing", "workshop chest saved")
        lines = ["UI map v1 FirstHill", f"daphne seed={seed} rich={int(risk)} retreat=0 load=0"]
        lines += [f"PASS {i * 50} crypt {event}" for i, event in enumerate(events, 1)]
        if shot == "DaphneCoffer":
            # Replay the home menu delays relative to the synthetic deposit at 500.
            lines += ["PASS 541 crypt guardian bell required at forge", "PASS 590 crypt home travel controls",
                      "PASS 630 crypt home quit confirmation", "PASS 661 crypt ready to leave again"]
        lines += [f"daphne landmark 300 room={room}", "PASS expedition walk"]
        plan = daphne.propose(shot, [*lines, "complete=1"])
        path, result, run = self.yard_run(shot, frames=plan["samples"], shot="TestExpedition")
        result.write_text("\n".join(lines) + "\n" + result.read_text("utf-8-sig"), encoding="utf-8-sig")
        run["build"]["level"] = "FirstHill"
        run["request"].update(daphne_seed=seed, daphne_risk=risk, daphne_retreat=False,
                              expedition_walk=False, frames=2700)
        run["evidence"]["result_sha256"] = cat.digest(result)
        cat.save(path, run)
        return path, result, run, {str(frame): key for key, frame in plan["candidates"].items()}

    def test_coffer_home_pages_follow_the_deposit_and_close_before_resuming(self):
        shot = "DaphneCoffer"
        _, result, run, screens = self.visit(shot)
        lines = result.read_text("utf-8-sig").splitlines()
        meta = dict(shot=shot, daphne=daphne.verify(shot, run["request"], lines))
        for key, at, end in (("daphne-forge-bell", 541, 9), ("daphne-home-controls", 590, 12),
                             ("daphne-home-quit", 630, 12)):
            self.assertEqual(screens[str(at + 3)], key)
            for offset in range(-1, end + 2):
                self.assertEqual(daphne.matches(meta, key, at + offset), 0 <= offset <= end)
        for marker, previous in ((541, 500), (590, 541), (630, 590), (661, 630)):
            missing = [line for line in lines if not line.startswith(f"PASS {marker} ")]
            early = [line.replace(f"PASS {marker} ", f"PASS {previous - 1} ") for line in lines]
            for altered in (missing, early):
                with self.subTest(marker=marker), self.assertRaises(ValueError):
                    daphne.propose(shot, altered)

    def test_palace_receipts_are_distinct_from_each_other_and_the_bell_vault(self):
        system = dict(level="FirstHill", shots=dict.fromkeys(daphne.ROUTES, 2700), daphne={})
        for shot in daphne.ROUTES:
            _, _, run, assignments = self.visit(shot)
            system["daphne"][shot] = assignments
            with self.assertRaises(ValueError):
                rec.inspect(shot, "TestExpedition", self.style, "en", self.yard)
            expected = dict(samples=sorted(map(int, assignments)), size=SIZE, binary=BINARY, commit=REV)
            with self.assertRaises(ValueError):
                rec.inspect(shot, shot, self.style, "en", self.yard, expected=dict(expected, binary="0" * 64))
            self.assertEqual(rec.record(shot, shot, self.style, "en", yard=self.yard, library=self.library,
                                        expected=expected, screens=assignments), len(assignments))
        def images():
            return rec.collect(system, self.styles, [self.library], SIZE, revision=REV, binary=BINARY)
        self.assertEqual(len(images()), len(daphne.STOPS))
        self.assertEqual({k[2] for k in images()}, set(daphne.ROUTES))
        self.assertEqual({k[2] for k in images() if k[3] == 294}, set(daphne.ROUTES))
        path = self.library / "DaphneCoffer/DaphneCoffer/take.json"
        meta = cat.read(path)
        meta["daphne"]["ticks"]["daphne-coffer"] += 40
        cat.save(path, meta)
        self.assertNotIn(("regia", "en", "DaphneCoffer", 294), images())
        meta["daphne"]["risk"] = False
        cat.save(path, meta)
        self.assertEqual({k[2] for k in images()}, {"DaphneWatchers"})

    def test_assigning_palace_cards_preserves_both_map_plans(self):
        read = cat.read
        cards = read(cat.HERE / "Screens/combat.json")
        by_id = {row["id"]: row for row in cards}
        for shot in daphne.ROUTES:
            _, _, _, screens = self.visit(shot)
            for frame, screen in screens.items():
                by_id[screen].update(shot=shot, frame=int(frame))
        with patch.object(cat, "read", side_effect=lambda file: cards if file.name == "combat.json" else read(file)):
            template, rows, _ = cat.catalogue()
            for level in ("HagiaSophia", "FirstHill"):
                system = deepcopy(template)
                selected = map_scope.apply(system, rows, read(cat.HERE / "maps.json"), level)
                shots = {job["shot"] for job in cat.plan(system, selected)}
                planned = set(daphne.ROUTES) if level == "FirstHill" else set()
                self.assertEqual(shots.intersection(daphne.ROUTES), planned)
                self.assertEqual(set(system["daphne"]), planned)
            by_id["daphne-winch"]["shot"] = "TestExpedition"
            with self.assertRaisesRegex(ValueError, "Wrong palace route"):
                cat.catalogue()

    def test_guard_against_unrelated_or_shifted_native_proof(self):
        shot = "DaphneWatchers"
        path, result, run, screens = self.visit(shot)
        def inspect():
            rec.inspect(shot, shot, self.style, "en", self.yard)
        for change in (dict(daphne_seed=1151), dict(daphne_risk=True), dict(daphne_retreat=True),
                       dict(expedition_walk=True), dict(daphne_risk=0), dict(fps=60)):
            cat.save(path, dict(run, request=dict(run["request"], **change)))
            with self.subTest(change=change), self.assertRaises(ValueError):
                inspect()
        cat.save(path, run)
        with self.assertRaisesRegex(ValueError, "native timing"):
            rec.record(shot, shot, self.style, "en", yard=self.yard, library=self.library,
                       screens=dict(screens, **{"294": "daphne-winch"}))
        original = result.read_text("utf-8-sig")
        for old, new in (("room=3", "room=7"), ("rich=0", "rich=1"), ("load=0", "load=1"),
                         ("winch balanced", "other"), ("PASS 300", "PASS 250"), ("PASS expedition walk", "")):
            result.write_text(original.replace(old, new), encoding="utf-8-sig")
            run["evidence"]["result_sha256"] = cat.digest(result)
            cat.save(path, run)
            with self.subTest(old=old), self.assertRaises(ValueError):
                inspect()

    def test_palace_commands_have_independent_groups_and_resume_keys(self):
        system = dict(shots=dict.fromkeys(daphne.ROUTES, 2700), daphne={})
        system["shots"]["TestExpedition"] = 2160
        rows = [dict(SCREEN, shot="TestExpedition")]
        for shot in daphne.ROUTES:
            _, _, _, screens = self.visit(shot)
            system["daphne"][shot] = screens
            rows.extend(dict(SCREEN, id=key, shot=shot, frame=int(frame)) for frame, key in screens.items())
        jobs = cat.plan(system, rows)
        stamp = dict(self.stamp, schema=1, level="FirstHill")
        cat.save(self.root / "RegiaBuild.json", stamp)
        args = SimpleNamespace(windows=self.root, level="FirstHill", variant=["regia"], lang=["pt-BR"],
                               size=SIZE, resume=False, keep_going=False)
        with patch.object(rec, "os") as host, patch.object(rec, "shell", return_value="pwsh"), \
             patch.object(rec, "pack"), patch.object(rec, "digest", return_value=BINARY), \
             patch.object(rec.subprocess, "run") as run, redirect_stdout(StringIO()), \
             patch.object(rec, "record", side_effect=lambda *a, **kw: len(kw["expected"]["samples"])):
            host.name = "nt"
            run.return_value.returncode = 0
            rec.capture(jobs, args, self.styles)
            commands = [call.args[0] for call in run.call_args_list]
            self.assertEqual(len({cmd[cmd.index("-Group") + 1] for cmd in commands}), 3)
            for cmd in commands:
                self.assertTrue({"-Portuguese", "-FirstHill"} <= set(cmd))
                self.assertEqual(cmd[cmd.index("-Shot") + 1], "TestExpedition")
            self.assertNotIn("-DaphneSeed", commands[0])
            self.assertEqual([cmd[cmd.index("-Frames") + 1] for cmd in commands], ["2160", "2700", "2700"])
            for cmd, seed in zip(commands[1:], ("1150", "1151")):
                self.assertEqual(cmd[cmd.index("-DaphneSeed") + 1], seed)
                self.assertEqual("-DaphneRisk" in cmd, seed == "1151")
            args.resume = stamp, {("regia", "pt-BR", "DaphneWatchers", n) for n in jobs[1]["samples"]}
            self.assertEqual(rec.pending_jobs(jobs, args, stamp, "regia", "pt-BR"), [jobs[0], jobs[2]])


class CommandTests(AtlasFixture):
    def test_register_redirected_yard_checks_the_original_receipt(self):
        _, result, _ = self.yard_run()
        args = ["register", "take", "--yard-root", str(self.yard), "--variant", "regia",
                "--lang", "en", "--shot", "TestPause"]
        with patch.object(rec, "store_take", return_value=2) as store:
            self.assertIn("Verified 2 images", self.cli(*args))
            self.assertEqual(set(store.call_args.args[1]), {12, 42})
            result.write_text("changed", encoding="utf-8")
            self.cli(*args, ok=False)
            store.assert_called_once()

    def test_check_and_plan_reports(self):
        report = json.loads(self.cli("check", "--json"))
        self.assertTrue(report["ok"])
        self.assertEqual((report["screens"], report["scripted"], report["manual"]), (3, 2, ["city-manual"]))
        jobs = json.loads(self.cli("plan", "--screen", "city-pause", "--json"))
        self.assertEqual(jobs, [dict(shot="TestPause", frames=576, samples=[12])])
        for ident in ("city-manual", "unknown"):
            error = json.loads(self.cli("plan", "--screen", ident, "--json", ok=False))
            self.assertFalse(error["ok"])
            self.assertTrue(error["error"])

    def test_new_variant_and_bad_arguments(self):
        (self.root / "Variants").mkdir()
        self.cli("new", "lamp-blue")
        path = self.root / "Variants/lamp-blue/style.json"
        saved = cat.read(path)
        self.assertEqual((saved["id"], saved["title"]), ("lamp-blue", "Lamp Blue"))
        self.assertNotIn("wire", saved)
        self.assertEqual(cat.wire(saved), self.style["wire"])
        for args in [("new", "../other"), ("new", "regia"), ("new", "lamp-blue"), ("new", "a", "--from", "no"),
                     ("build", "--size", "639", "360"), ("build", "--commit", "HEAD")]:
            with self.subTest(args=args):
                self.cli(*args, ok=False)
        self.assertEqual(cat.read(path), saved)
        self.assertFalse(self.work.exists())

    def test_review_import_and_existing_directory(self):
        root = self.root / "Variants"
        root.mkdir()
        file = self.root / "first study.json"
        draft = dict(STYLE, id="new-teal", title="Azul-petróleo")
        cat.save(file, draft)
        self.cli("import-style", str(file))
        path = root / "new-teal/style.json"
        self.assertEqual(cat.read(path), draft)
        cat.save(file, dict(draft, title="Overwritten"))
        self.cli("import-style", str(file), ok=False)
        self.assertEqual(cat.read(path), draft)
        (root / "empty").mkdir()
        cat.save(file, dict(draft, id="empty"))
        self.cli("import-style", str(file), ok=False)
        self.assertFalse((root / "empty/style.json").exists())

    def test_bad_import_never_creates_a_variant(self):
        root = self.root / "Variants"
        root.mkdir()
        file = self.root / "sample.json"
        draft = dict(STYLE, id="lapis")
        cases = [dict(draft, id=k) for k in ("../escape", "regia", "con", "com1", "nul", [], None)]
        cases += [None, [], {}, dict(draft, wire="00"), dict(draft, shape=42), dict(draft, palette=[]),
                  dict(draft, description="unsafe\ncontrol"), dict(draft, shape=dict(draft["shape"], stroke=64))]
        for bad in cases:
            cat.save(file, bad)
            self.cli("import-style", str(file), ok=False)
        for bad in ('{"id":"other",' + json.dumps(draft)[1:], " " * 65537, "[" * 8000):
            file.write_text(bad)
            self.cli("import-style", str(file), ok=False)
        self.assertEqual(list(root.iterdir()), [])

    def test_native_command_without_launch(self):
        job = dict(shot="TestPause", frames=576, samples=[0, 12, 42])
        with patch.object(rec, "shell", return_value="mock-shell"):
            for lang in cat.LANGS:
                args = rec.command(job, self.root / "Built game", "capture", self.style, lang, SIZE)
                for key, value in {"-Samples": "0_12_42", "-Frames": "576", "-Style": self.style["wire"],
                                   "-Width": "1600", "-Height": "900", "-Shot": "TestPause"}.items():
                    self.assertEqual(args[args.index(key) + 1], value)
                self.assertEqual("-Portuguese" in args, lang == "pt-BR")

    def test_expedition_preview_uses_a_fresh_first_hill_profile(self):
        args = ["play", "--windows", str(self.root), "--entry", "expedition", "--lang", "pt-BR"]
        with patch.object(rec, "os") as host, patch.object(rec, "WORK", self.work), \
             patch.object(rec, "pack", return_value="Regia.exe"), patch.object(rec.subprocess, "Popen") as launch:
            host.name = "nt"
            cat.save(self.root / "RegiaBuild.json", self.stamp)
            self.cli(*args, ok=False)
            launch.assert_not_called()
            cat.save(self.root / "RegiaBuild.json", dict(self.stamp, level="FirstHill"))
            self.cli(*args)
            cmd = launch.call_args.args[0]
            self.assertTrue({"-ManganaHome", "-Expedition", "-NoYardSave", "-DistrictWalk", "-PT"} <= set(cmd))
            profile = next(Path(arg.split("=", 1)[1]) for arg in cmd if arg.startswith("-UserDir="))
            self.assertEqual(profile.parent, self.work / "Profiles")
            self.assertTrue(profile.is_dir())

    def test_expedition_reload_needs_a_passed_walk_in_the_same_group(self):
        system = dict(shots={"TestExpedition": 2000, "TestExpeditionLoad": 2160})
        rows = [dict(SCREEN, id="load", shot="TestExpeditionLoad"), dict(SCREEN, shot="TestExpedition")]
        both = cat.plan(system, rows)
        self.assertEqual([job["shot"] for job in both], ["TestExpedition", "TestExpeditionLoad"])
        first, load = cat.plan(system, rows, ids=["load"])
        self.assertEqual(first, dict(shot="TestExpedition", frames=2000, samples=[], logic_only=True))
        stamp = dict(self.stamp, schema=1, level="FirstHill")
        cat.save(self.root / "RegiaBuild.json", stamp)
        args = SimpleNamespace(windows=self.root, level="FirstHill", variant=["regia"], lang=["pt-BR"],
                               size=SIZE, resume=False, keep_going=False)
        with patch.object(rec, "os") as host, patch.object(rec, "shell", return_value="pwsh"), \
             patch.object(rec, "pack"), patch.object(rec, "digest", return_value=BINARY), \
             patch.object(rec.subprocess, "run") as run, patch.object(rec, "record", return_value=1) as record, \
             redirect_stdout(StringIO()):
            host.name = "nt"
            self.assertEqual(rec.pending_jobs(both, args, stamp, "regia", "pt-BR"), both)
            seen = {("regia", "pt-BR", "TestExpedition", 12)}
            args.resume = stamp, seen
            self.assertEqual(rec.pending_jobs(both, args, stamp, "regia", "pt-BR"), [first, load])
            run.return_value.returncode = 0
            rec.capture([first, load], args, self.styles)
            seed, reload = [call.args[0] for call in run.call_args_list]
            self.assertEqual(seed[seed.index("-Group")+1], reload[reload.index("-Group")+1])
            self.assertTrue({"-FirstHill", "-LogicOnly", "-Portuguese", "TestExpedition"} <= set(seed))
            self.assertNotIn("-Samples", seed)
            self.assertTrue({"-FirstHill", "-Portuguese", "-Samples", "12", "TestExpeditionLoad"} <= set(reload))
            self.assertNotIn("-LogicOnly", reload)
            record.assert_called_once()
            self.assertEqual(record.call_args.args[1], "TestExpeditionLoad")
            seen.add(("regia", "pt-BR", "TestExpeditionLoad", 12))
            self.assertEqual(rec.pending_jobs([first, load], args, stamp, "regia", "pt-BR"), [])
            seen.clear()
            run.reset_mock()
            run.return_value.returncode = 1
            args.keep_going = True
            cat.save(self.yard / "group/TestExpedition/run.json", dict(status="failed"))
            with patch.object(rec, "YARD", self.yard), patch.object(rec, "label", return_value="group"), \
                 redirect_stderr(StringIO()), self.assertRaisesRegex(ValueError, "group/TestExpedition"):
                rec.capture([first, load], args, self.styles)
            run.assert_called_once()
            record.assert_called_once()

    def bake(self, route, labels):
        marks = [[label, 1, 2, 3, 0., 0., .8, True, False] for label in labels]
        cat.save(self.root / (route + ".json"), {"stops": marks})
        return marks

    def test_baked_walk_preflight_before_either_language(self):
        args = ["--baked", str(self.root), "--json"]
        self.assertFalse(json.loads(self.cli("check", *args, ok=False))["ok"])
        labels = ["Bakery", "Vault", "Dusk", "Clear"]
        self.bake("Flight", labels)
        self.assertEqual(json.loads(self.cli("check", *args))["baked"], dict(routes=1, samples=2))
        self.bake("Flight", ["Bakery", "Dusk", "Vault", "Clear"])
        self.assertIn("pt-BR", json.loads(self.cli("check", *args, ok=False))["error"])
        cat.save(self.root / "RegiaBuild.json", self.stamp)
        with patch.object(rec, "walk") as walk:
            self.cli("walk", "--windows", str(self.root), "--route-folder", str(self.root),
                     "--lang", "en", "pt-BR", ok=False)
            walk.assert_not_called()
        self.bake("Flight", labels)
        self.cli("check", *args)

    def test_baked_names_and_action_stops(self):
        def check(route, sample):
            return cat.check_baked(self.root, {"en": [dict(route=route, samples=[sample])]})

        self.bake("BreadTrade", ["Street", "Counter", "Inspect", "Relight", "Return"])
        check("BreadTrade", "Carrying")
        with self.assertRaisesRegex(ValueError, "Counter"):
            check("BreadTrade", "Counter")
        actions = ["Rings", "UseDoor", "UseNorth", "UseSouth", "UseStone", "Stones", "UseExit", "Street"]
        self.bake("CisternViews", actions)
        check("CisternViews", "Stones")
        self.bake("CisternViews", [a for a in actions if a != "UseStone"])
        with self.assertRaisesRegex(ValueError, "UseStone"):
            check("CisternViews", "Stones")
        marks = self.bake("TrackViews", ["Approach", "_Away", "Return"])
        check("TrackViews", "Return")
        for key in ("_Away", "return", "missing"):
            with self.subTest(sample=key), self.assertRaises(ValueError):
                check("TrackViews", key)
        a = marks[0]
        for bad in ([], [a, ["approach", *a[1:]]], [a[:6]], [["CON", *a[1:]]],
                    [[a[0], float("nan"), *a[2:]]], [[*a[:7], 1, False]], [[*a, 77., True]]):
            cat.save(self.root / "TrackViews.json", {"stops": bad})
            with self.subTest(stops=bad), self.assertRaises(ValueError):
                check("TrackViews", "Approach")
        for route in ("../TrackViews", "trackviews"):
            with self.assertRaises(ValueError):
                check(route, "Approach")

    def test_walk_resume_and_fixed_views(self):
        job = {"en": [dict(route="GroveHours", samples=["Patrol"])]}
        resume = (None, {("regia", "en", "GroveHours", "Patrol")})
        result = cat.check_baked(self.root, job, resume=resume, variants=["regia"])
        self.assertEqual(result["routes"], 0)
        with self.assertRaisesRegex(ValueError, "GroveHours"):
            cat.check_baked(self.root, job, resume=resume, variants=["regia", "lapis"])
        mark = self.bake("GroveHours", ["Patrol"])[0]
        cat.check_baked(self.root, job)
        mark[7] = False
        cat.save(self.root / "GroveHours.json", dict(stops=[mark]))
        with self.assertRaisesRegex(ValueError, "fixed camera"):
            cat.check_baked(self.root, job)

    def test_select_only_requested_scenes_before_dispatch(self):
        (self.root / "dummy").mkdir()
        cat.save(self.root / "dummy/RegiaBuild.json", self.stamp)
        windows = ["--windows", str(self.root / "dummy")]
        with patch.object(rec, "capture") as capture, patch.object(rec, "walk") as walk:
            self.cli("capture", *windows, "--variant", "unknown", ok=False)
            self.cli("walk", *windows, "--route", "unknown", ok=False)
            capture.assert_not_called()
            walk.assert_not_called()
            self.cli("capture", *windows, "--screen", "city-pause", "--lang", "pt-BR")
            jobs, args, _ = capture.call_args.args
            self.assertEqual(jobs, [dict(shot="TestPause", frames=576, samples=[12])])
            self.assertEqual(args.lang, ["pt-BR"])
            self.bake("Flight", ["Bakery", "Vault", "Dusk", "Clear"])
            self.cli("walk", *windows, "--route-folder", str(self.root), "--route", "Flight", "--lang", "en", "pt-BR")
            self.assertEqual([(call.args[2], call.args[0]) for call in walk.call_args_list],
                             [(lang, [dict(route="Flight", samples=[STOP[lang]])]) for lang in cat.LANGS])
            cat.save(self.root / "dummy/RegiaBuild.json", dict(self.stamp, level="FirstHill"))
            self.cli("capture", *windows, "--screen", "city-pause", "--map", "district", ok=False)
            self.assertEqual(capture.call_count, 1)
            self.cli("capture", *windows, "--screen", "city-pause")
            self.assertEqual(capture.call_args.args[1].level, "FirstHill")

    def test_duplicate_json_and_path_escapes(self):
        path = self.root / "note.json"
        path.write_text('{"a":{"b":1,"b":2}}', encoding="utf8")
        with self.assertRaisesRegex(ValueError, "Repeated JSON field"):
            cat.read(path)
        for value in ("", "a" * 65, "../a", "a/b", "a\\b", "a:b", ".", "..", "a b"):
            with self.subTest(name=value), self.assertRaises(ValueError):
                rec.safe_name(value)
        for value in (path, "../note.json"):
            with self.assertRaises(ValueError):
                rec.safe_path(self.work, value)


class EvidenceTests(AtlasFixture):
    def test_package_map_excludes_a_matching_frame_from_the_other_city(self):
        path, result, run = self.yard_run()
        run["build"]["level"] = "FirstHill"
        cat.save(path, run)
        with self.assertRaisesRegex(ValueError, "native map"):
            self.record()
        with result.open("a", encoding="utf-8") as stream:
            stream.write("UI map v1 FirstHill\n")
        run["evidence"]["result_sha256"] = cat.digest(result)
        cat.save(path, run)
        with self.assertRaisesRegex(ValueError, "captured map"):
            self.record(level="HagiaSophia")
        self.assertEqual(self.record(level="FirstHill"), 2)
        self.assertFalse(rec.collect(SYSTEM, self.styles, [self.library], SIZE))
        self.assertEqual(len(rec.collect(dict(SYSTEM, level="FirstHill"), self.styles, [self.library], SIZE)), 2)

    def test_inspection_cannot_swap_package_between_walks(self):
        base, result, run = self.walk_run()
        with self.assertRaises(ValueError):
            rec.inspect_walk(base, "walk-en", dict(route="Flight", samples=[STOP["en"]]),
                             self.style, "en", expected=dict(self.stamp, level="FirstHill"))

    def test_resume_skips_only_complete_verified_samples(self):
        self.yard_run()
        self.record()
        rec.store_take(*self.inspect_walk(self.walk_run()[0]), library=self.library)
        package = self.root / "Package"
        package.mkdir()
        file = package / "RegiaBuild.json"
        stamp = dict(schema=1, git_commit=REV, shipping_sha256=BINARY)
        cat.save(file, stamp)
        with patch.object(rec, "TAKES", self.library), patch.object(rec, "pack", return_value="player"), \
             patch.object(rec, "digest", side_effect=lambda path: BINARY if path == "player" else cat.digest(path)):
            keys = rec.completed(SYSTEM, self.styles, package, SIZE)
            self.assertEqual(len(keys[1]), 3)
            self.assertEqual(rec.completed(SYSTEM, self.styles, package, (1280, 720))[1], set())
            cat.save(file, dict(stamp, git_commit="0" * 40))
            self.assertEqual(rec.completed(SYSTEM, self.styles, package, SIZE)[1], set())
            cat.save(file, dict(stamp, shipping_sha256="1" * 64))
            with self.assertRaises(ValueError):
                rec.completed(SYSTEM, self.styles, package, SIZE)
        self.assertEqual(rec.collect(SYSTEM, self.styles, [self.library], SIZE, binary="d" * 64), {})
        args = type("Request", (), dict(resume=keys))()
        def skip(*params):
            with redirect_stdout(StringIO()):
                return rec.already_seen(args, *params)
        self.assertTrue(skip(stamp, "regia", "en", "TestPause", [12, 42]))
        self.assertTrue(skip(stamp, "regia", "en", "Flight", ["Bakery"]))
        self.assertFalse(skip(stamp, "regia", "en", "TestPause", [12, 43]))
        self.assertFalse(skip(stamp, "regia", "pt-BR", "TestPause", [12]))
        self.assertFalse(skip(stamp, "lapis", "en", "TestPause", [12]))
        with self.assertRaises(ValueError):
            skip({}, "regia", "en", "TestPause", [12])

    def test_capture_matches_the_requested_job_before_registration(self):
        self.yard_run()
        expected = dict(samples=[12, 42], size=list(SIZE), commit=REV, binary=BINARY)
        for changes in [dict(samples=[12, 41]), dict(size=[1280, 720]), dict(commit="b"*40), dict(binary="0"*64)]:
            with self.subTest(field=list(changes)), self.assertRaises(ValueError):
                self.record(expected=dict(expected, **changes))
            self.assertFalse(self.library.exists())
        self.assertEqual(self.record(expected=expected), 2)

    def test_yard_receipt_identity(self):
        path, _, run = self.yard_run()
        fields = {"status": "pending", "exit_code": 3, "group": "wrong", "shot": "TestInterface",
                  "target": "editor", "renderer": "nullrhi", "language": "pt-BR",
                  "build.git_commit": "a" * 39, "build.shipping_sha256": "xyz", "build.stamp": "missing",
                  "request.style": "0" * 90, "request.view": "Free", "request.logic_only": True,
                  "request.clean": True, "request.system_font": True, "request.night": True,
                  "request.meet_at_well": True, "request.frames": 42, "request.samples": "12",
                  "evidence.images_checked": 1, "evidence.failed_lines": 1, "evidence.result_sha256": "0" * 64}
        for field, value in fields.items():
            candidate = deepcopy(run)
            section, _, name = field.rpartition(".")
            (candidate[section] if section else candidate)[name] = value
            cat.save(path, candidate)
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.record()
        self.assertFalse(self.library.exists())

    def test_native_echo_and_sample_order_even_when_hash_matches(self):
        path, result, run = self.yard_run(legacy=True)
        text = result.read_text("utf-8-sig")
        for original, changed in [("complete=1", "complete=0"), ("UI style v1", "UI style v2"),
                                  ("complete=1", "complete=0\ncomplete=1"), ("complete=1", "complete=1\ncomplete=1"),
                                  ("PASS", "UI style v1 wrong\nPASS"), ("PASS", "UI samples v1 42\nPASS"),
                                  ("UI samples v1", "no samples"), ("PASS", "FAILED"),
                                  ("12_42", "42_12"), ("12_42", "12_12"), ("12_42", "12,42")]:
            result.write_text(text.replace(original, changed), encoding="utf8")
            run["request"]["samples"] = changed if original == "12_42" else "12_42"
            run["evidence"]["result_sha256"] = cat.digest(result)
            cat.save(path, run)
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                self.record()

    def test_yard_png_hashes_and_old_receipts(self):
        path, result, run = self.yard_run()
        image = result.parent / "TestPause_00012.png"
        original = image.read_bytes()
        image.write_bytes(png(90))
        with self.assertRaises(ValueError):
            self.record()
        image.write_bytes(original)
        del run["evidence"]["image_sha256"]["42"]
        cat.save(path, run)
        with self.assertRaises(ValueError):
            self.record()
        del run["evidence"]["image_sha256"]
        cat.save(path, run)
        for bad in (original[:-12], b"bad!" + original[4:], png(12, width=800)):
            image.write_bytes(bad)
            with self.assertRaises(ValueError):
                self.record()
        image.write_bytes(original)
        with patch.object(rec.os, "link", side_effect=OSError):
            self.assertEqual(self.record(), 2)
        image.unlink()
        chosen = rec.collect(SYSTEM, self.styles, [self.library], SIZE)
        _, stored, key, receipt = chosen["regia", "en", "TestPause", 12]
        self.assertEqual((stored.read_bytes(), key), (original, sha256(original).hexdigest()))
        self.assertEqual((receipt["commit"], receipt["binary"], receipt["proof"]), (REV, BINARY, cat.digest(result)))

    def test_named_walk_binds_route_language_image_and_selected_scene(self):
        base, result, run = self.walk_run()
        info, files = self.inspect_walk(base)
        self.assertEqual((info["proof"], info["commit"], set(files)), (cat.digest(result), REV, {"Bakery"}))
        for changes in [dict(route="Unknown"), dict(style="0"*90), dict(language="pt-BR"),
                        dict(build=dict(self.stamp, stamp="missing")), dict(shots=[]),
                        dict(shots=[dict(run["shots"][0], language="pt-BR")]),
                        dict(shots=[dict(run["shots"][0], name="Dusk")])]:
            cat.save(base / "run.json", dict(run, **changes))
            with self.subTest(keys=list(changes)), self.assertRaises(ValueError):
                self.inspect_walk(base)
        cat.save(base / "run.json", run)
        for path in (result, result.parent.with_suffix(".json"), files["Bakery"]):
            original = path.read_bytes()
            path.write_bytes(png(32) if path.suffix == ".png" else original + b"\n")
            with self.subTest(changed=path.name), self.assertRaises(ValueError):
                self.inspect_walk(base)
            path.write_bytes(original)

    def test_walk_rejects_contradictory_native_results(self):
        base, result, run = self.walk_run()
        text = result.read_text("utf8")
        for old, new in [("width=1600", "width=800"), ("height=900", "height=720"), ("stops=3", "stops=2"),
                         ("portraitGaps=0", "portraitGaps=1"), ("passed=1", "passed=1\nFAILED landing"),
                         ("passed=1", "passed=0\npassed=1"), ("passed=1", "UI style v1 other\npassed=1")]:
            result.write_text(text.replace(old, new), encoding="utf8")
            run["evidence"]["result_sha256"] = cat.digest(result)
            cat.save(base / "run.json", run)
            with self.subTest(changed=new), self.assertRaises(ValueError):
                self.inspect_walk(base)

    def test_newest_frame_per_slot_and_revision_filter(self):
        self.yard_run("old")
        self.record("old")
        path, _, run = self.yard_run("fresh", frames=(12,))
        run["build"]["git_commit"] = "f" * 40
        run["finished_utc"] = "2026-12-20T01:00:00-01:00"
        cat.save(path, run)
        other = self.root / "partner"
        rec.record("fresh", "TestPause", self.style, "en", yard=self.yard, library=other)
        folders = [other, self.library]
        chosen = rec.collect(SYSTEM, self.styles, folders, SIZE)
        self.assertEqual({k[3]: v[3]["group"] for k, v in chosen.items()}, {12: "fresh", 42: "old"})
        pinned = rec.collect(SYSTEM, self.styles, folders, SIZE, revision=REV[:8])
        self.assertEqual([v[3]["group"] for v in pinned.values()], ["old", "old"])
        self.assertFalse(rec.collect(SYSTEM, self.styles, folders, SIZE, revision="0"*7))
        self.assertFalse(rec.collect(SYSTEM, self.styles, folders, (1280, 720)))
        self.assertFalse(rec.collect(SYSTEM, {"regia": dict(self.style, wire="0"*90)}, folders, SIZE))

    def test_damaged_take_and_bad_metadata(self):
        self.yard_run()
        self.record()
        path = self.library / "take/TestPause/take.json"
        take = cat.read(path)
        for changes in [dict(group="wrong"), dict(shot="Flight"), dict(captured="2026-12-20T12:34:56"),
                        dict(proof="x"*64), dict(commit="HEAD"), dict(binary=""), dict(lang="pt"),
                        dict(images={"12": "../outside"}), dict(images={"oops": take["images"]["12"]})]:
            cat.save(path, dict(take, **changes))
            with self.subTest(keys=list(changes)), self.assertRaises(ValueError):
                rec.collect(SYSTEM, self.styles, [self.library], SIZE)
        cat.save(path, take)
        (path.parent / (take["images"]["12"] + ".png")).write_bytes(png(88))
        with self.assertRaises(ValueError):
            rec.collect(SYSTEM, self.styles, [self.library], SIZE)


class ExportTests(AtlasFixture):
    def test_turntable_is_pending_until_all_angles_are_present(self):
        self.rows = [dict(self.rows[0], piece=dict(id="kite"))]
        for lang in cat.LANGS:
            frames = (12, 18, 24) if lang == "en" else (12, 18, 24, 30)
            self.yard_run(lang, lang, frames=frames)
            self.record(lang, lang)
        self.cli("build", "--png", "--strict", ok=False)
        self.cli("build", "--png")
        file = self.work / "Review/review.json"
        report = cat.read(file)
        self.assertEqual(report["coverage"], {"regia/en": 0, "regia/pt-BR": 1})
        self.assertNotIn("regia/en/270", report["rows"][0]["views"])
        self.yard_run("full", "en", frames=(12, 18, 24, 30))
        self.record("full", "en")
        self.cli("build", "--strict", "--png")
        report = cat.read(file)
        self.assertEqual(report["coverage"], {"regia/en": 1, "regia/pt-BR": 1})
        views = report["rows"][0]["views"]
        self.assertEqual(len(views), 8)
        self.assertEqual(len({entry["png"] for entry in views.values()}), 4)

    def test_journey_gallery_in_play_order(self):
        ids = [self.rows[i]["id"] for i in (2, 0)]
        trip = dict(id="loft", title="Loft", purpose="Inspect equipment.",
                    steps=[dict(screen=key, action="Look.") for key in ids])
        self.trips = [dict(trip, id="elsewhere"), trip]
        self.cli("build", "--journey", "outside", "--png", ok=False)
        self.cli("build", "--journey", "loft", "--png")
        report = cat.read(self.work / "Review/review.json")
        self.assertEqual(report["system"]["journeys"], [trip])
        self.assertEqual([row["id"] for row in report["rows"]], ids)
        self.assertEqual(report["expected"], 1)

    def test_refuse_reserved_foreign_and_incomplete_editions(self):
        notes = self.work / "Other/index.html"
        notes.parent.mkdir(parents=True)
        notes.write_bytes(b"private")
        for name in ("Takes", "profiles", "SOURCEBOOK", "../outside", "Other"):
            self.cli("build", "--png", "--edition", name, ok=False)
        self.assertEqual(notes.read_bytes(), b"private")
        for lang in cat.LANGS:
            self.yard_run(lang, lang)
            self.record(lang, lang)
        base, _, _ = self.walk_run()
        rec.store_take(*self.inspect_walk(base), library=self.library)
        self.cli("build", "--png", "--strict", "--zip", ok=False)
        self.assertFalse((self.work / "Review").exists())
        self.assertFalse((self.work / "Review.zip").exists())

    def test_complete_offline_export_and_repaired_media(self):
        for lang in cat.LANGS:
            group = "take-" + lang
            self.yard_run(group, lang)
            self.record(group, lang)
            base, _, _ = self.walk_run(lang)
            rec.store_take(*self.inspect_walk(base, lang), library=self.library)
        self.rows[-1]["title"] = "Pão </script><script>alert(1)</script> & café"
        args = ("build", "--png", "--zip", "--strict", "--commit", REV[:8])
        self.cli(*args)
        folder = self.work / "Review"
        report = cat.read(folder / "review.json")
        self.assertEqual(report["coverage"], {"regia/en": 2, "regia/pt-BR": 2})
        self.assertEqual((report["expected"], report["format"]), (2, "Original PNG"))
        pause, walk, manual = (r["views"] for r in report["rows"])
        self.assertEqual(manual, {})
        self.assertEqual(pause["regia/en"]["file"], pause["regia/pt-BR"]["file"])
        self.assertNotEqual(walk["regia/en"]["file"], walk["regia/pt-BR"]["file"])
        selected = {}
        for view in [*pause.values(), *walk.values()]:
            self.assertEqual((view["commit"], view["binary"]), (REV, BINARY))
            self.assertEqual(len(view["proof"]), 64)
            self.assertEqual(view["media_sha256"], view["png"])
            selected[view["file"]] = view["png"]
        self.assertEqual(len(selected), 3)
        page = (folder / "index.html").read_text("utf8")
        self.assertNotIn(self.rows[-1]["title"], page)
        self.assertIn(publish.embed(report), page)
        for marker in ("/* REVIEW_CSS */", "/* REVIEW_JS */", "<!-- REVIEW_DATA -->", str(self.root)):
            self.assertNotIn(marker, page)
        # Leave foreign material beside an edition and damage one cached PNG.
        (folder / "private.txt").write_bytes(b"local")
        stale = folder / pause["regia/en"]["file"]
        stale.write_bytes(png(87))
        self.cli(*args)
        with zipfile.ZipFile(folder.with_suffix(".zip")) as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(set(archive.namelist()), {"index.html", "review.json", *selected})
            for name, key in selected.items():
                self.assertEqual(sha256(archive.read(name)).hexdigest(), key)
                self.assertEqual(cat.digest(folder / name), key)
        self.assertEqual((folder / "private.txt").read_bytes(), b"local")

    def test_reuse_only_verified_webp_bytes(self):
        source = self.root / "original.png"
        source.write_bytes(png(72))
        preview = self.root / "cached.webp"
        encoded = b"synthetic preview" * 40
        expected = sha256(encoded).hexdigest()

        def encode(argv, **kwargs):
            Path(argv[-1]).write_bytes(encoded)
            return subprocess.CompletedProcess(argv, 0)

        with patch.object(publish.subprocess, "run", side_effect=encode) as encoder:
            self.assertEqual(publish.transcode(source, preview, "mock"), expected)
            self.assertEqual(publish.transcode(source, preview, "mock", expected), expected)
            self.assertEqual(encoder.call_count, 1)
            preview.write_bytes(b"x" * len(encoded))
            self.assertEqual(publish.transcode(source, preview, "mock", expected), expected)
            self.assertEqual(encoder.call_count, 2)
            self.assertEqual(preview.read_bytes(), encoded)


if __name__ == "__main__":
    unittest.main()
