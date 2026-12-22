"""Make an offline reference copy of Regia UI sources using only the standard library.

Run inside Constantinople1150/Interface. Use --screen for a single task,
--area for a catalogue, or neither for the whole interface. No engine required.
"""

import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
import map_scope

ROOT = Path(__file__).resolve().parents[2]
UI = Path("Constantinople1150/Interface")
REGIA = UI.parent / "District/Source/Regia"
TOOLS = UI.parent / "District/Tools"
OUTPUT = Path("Work/Interface")
SLUG = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*")
UNIT = re.compile(r"[A-Za-z][A-Za-z0-9_]*\.(?:cpp|h|inl)")
INCLUDE = re.compile(r'^\s*#\s*include\s+"([A-Za-z][A-Za-z0-9_]*\.(?:h|inl))"', re.M)
PRIVATE = re.compile(r"(?i)\b[a-z]:[\\/]|\\\\[\w.-]+\\|"
                     r"(?<![^\s'\"=:(<\[])/(?!Game/|Script/|Engine/|Regia/)[\w.-]+/[\w.-]+")
OWNERS = {
    "Destinations.inl": "guide.py", "MapProjection.inl": "guide.py",
    "HillMap.inl": "campaign_guide.py", "HillBounds.inl": "campaign_guide.py",
    "BasilicaSite.inl": "basilica_site.py",
    "GuideSites.inl": "places.py", "TideModel.inl": "tide_model.py",
    "ChainRig.inl": "galata_barrier.py", "GalataViews.inl": "galata_site.py",
    "Spouts.inl": "wells.py", "AgoraLines.inl": "agora_voice.py",
}
# Only these two standard installation examples are replaced. Reject other
# machine-local paths, including any in a raw screen or native source file.
ENGINE = re.compile(rb"[A-Za-z]:\\(?:Program Files\\Epic Games|Epic)\\UE_\d+(?:\.\d+)+")
TOKEN = re.compile(r"[A-Za-z0-9_-]{1,80}")
AREAS = {
    "armoury": "Loadouts, gear, talents and collection",
    "city": "Street prompts, maps and printed guides",
    "combat": "Training, hunts and combat feedback",
    "collection": "Equipment gallery in four views",
    "options": "Pause, controls and preferences",
    "story": "Arrival, investigations and chapter progression",
    "trade": "Street life, trade and inspection tools",
}


def safe(root, relative):
    """Check each path component, including Windows junctions and dangling links."""
    if relative.anchor or ".." in relative.parts:
        raise ValueError("Expected a repository-relative path")
    path = root
    for part in relative.parts:
        path = path / part
        try:
            info = path.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError("Links and junctions are not accepted")
    return path


def read(root, relative):
    path = safe(root, relative)
    if not path.is_file() or path.stat().st_size > 4_000_000:
        raise ValueError(f"Missing or oversized source {relative.as_posix()}")
    data = path.read_bytes()
    visible = ENGINE.sub(b"<UNREAL_ENGINE>", data) if relative.name == "README.md" or relative.suffix == ".ps1" else data
    try:
        text = visible.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError(f"Expected UTF-8 source {relative.as_posix()}") from None
    # PalaceBoot observes the map's internal Unreal package name. Accept only
    # this exact literal in its native owner, never an arbitrary path prefix.
    scan = text.replace('TEXT("/OldCity/FirstHill")', '') if relative == REGIA / "PalaceBoot.h" else text
    if (re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", text) or PRIVATE.search(scan)
            or (relative.suffix == ".json" and PRIVATE.search(json.dumps(json.loads(text), ensure_ascii=False)))
            or text.startswith("version https://git-lfs.github.com/")):
        raise ValueError(f"Cannot export binary, pointer or private content in {relative.as_posix()}")
    return data, text


def revision(root):
    if (root / ".git").exists():
        try:
            result = subprocess.run(["git", "-C", str(root), "rev-parse", "--verify", "HEAD"],
                                    capture_output=True, timeout=5)
            value = result.stdout.strip()
            if result.returncode == 0 and re.fullmatch(rb"[0-9a-f]{40}(?:[0-9a-f]{24})?", value):
                return value.decode("ascii")
        except (OSError, subprocess.TimeoutExpired):
            pass
    return "unknown"


def catalogue(root, area, screen):
    folder = safe(root, UI / "Screens")
    rows, seen, catalogues = [], set(), {}
    for file in sorted(folder.glob("*.json")):
        name = file.stem
        if area and name != area:
            continue
        if not SLUG.fullmatch(name):
            raise ValueError("Invalid catalogue name")
        rel = file.relative_to(root)
        data, text = read(root, rel)
        entries = json.loads(text)
        if not isinstance(entries, list):
            raise ValueError(f"Expected an array in {file.name}")
        for row in entries:
            fields = ("id", "title", "pt", "purpose", "open", "check")
            if (not isinstance(row, dict) or set(row) != {*fields, "sources", "shot", "frame"}
                    or not all(isinstance(row[k], str) and row[k].strip() for k in fields)
                    or not SLUG.fullmatch(row["id"]) or row["id"] in seen):
                raise ValueError(f"Invalid or duplicate screen in {file.name}")
            seen.add(row["id"])
            sources = row["sources"]
            if not isinstance(sources, list) or not sources or not all(
                    isinstance(s, str) and UNIT.fullmatch(s) and not Path(s).is_reserved() for s in sources):
                raise ValueError(f"Invalid source name in {file.name}")
            shot, frame = row["shot"], row["frame"]
            if not ((shot is None and frame is None) or
                    (isinstance(shot, str) and re.fullmatch("[A-Za-z0-9]+", shot)
                     and type(frame) is int and frame >= 0)):
                raise ValueError(f"Invalid capture in {file.name}")
            if not screen or row["id"] == screen:
                rows.append(dict(area=name, **row))
                catalogues[rel.as_posix()] = hashlib.sha256(data).hexdigest()
    if not rows:
        raise ValueError("No matching screens. Check the area and screen ID.")
    return rows, catalogues


def dependencies(root, rel, text):
    if rel == TOOLS / "guide.py" and "galata_guide" in text:
        return [TOOLS / "galata_guide.py"]
    if rel.parent != REGIA:
        return []
    # Follow only module-local quoted includes. Engine and generated UHT
    # headers are outside this reference. Never follow an arbitrary include path.
    names = set(INCLUDE.findall(text))
    if rel.suffix == ".cpp":
        names.add(rel.stem + ".h")
    return [REGIA / name for name in sorted(names)
            if not Path(name).is_reserved() and safe(root, REGIA / name).is_file()]


def optional_inputs(root, rows, scoped):
    for folder in (Path(), UI.parent, UI, TOOLS.parent, TOOLS, REGIA):
        for name in ("AGENTS.md", "CLAUDE.md", "README.md"):
            yield folder / name
    yield Path("PROJECT_SCOPE.md")
    yield Path("Develop.cmd")
    yield UI.parent / "Docs/AgentWorkflow.md"
    yield UI.parent / "Docs/BellBelow.md"
    yield UI.parent / "Rebuild.ps1"
    yield TOOLS.parent / "Regia.uproject"
    yield REGIA / "Regia.Build.cs"
    yield REGIA / "InterfaceStyle.cpp"
    yield REGIA / "InterfaceSteps.cpp"
    yield REGIA / "YardMenuType.h"
    yield TOOLS / "install.py"
    if not scoped:
        yield UI / "journeys.json"
    sources = {name for row in rows for name in row["sources"]}
    if not scoped or sources & {"Guide.cpp", "HillMap.inl"}:
        yield REGIA / "HillInterior.cpp"
        for recipe in ("guide.py", "places.py", "galata_guide.py", "grove_map.py", "grove_site.py",
                       "campaign_guide.py", "campaign_area.py", "campaign_lanes.py", "basilica_site.py"):
            yield TOOLS / recipe
    if not scoped or sources & {"Passers.cpp", "StreetLife.cpp", "SquareVoices.inl", "StreetStories.cpp", "StreetTalk.cpp"}:
        # Preserve the complete literal dialogue check, including the cast order.
        for name in ("StreetLife.cpp", "SquareVoices.inl", "StreetStories.cpp", "StreetTalk.h"):
            yield REGIA / name
        for name in ("street_textcheck.py", "wardrobe.py", "routines.py", "square.py", "squarefolk.py"):
            yield TOOLS / name
    if not scoped or "StreetTalk.cpp" in sources:
        for name in ("YardJournal.cpp", "YardJournalText.cpp", "Bakehouse.cpp"):
            yield REGIA / name
    if not scoped or any(source.startswith("YardModels") for source in sources):
        yield UI.parent / "Docs/ModelReview.md"
        for unit in ("YardModels", "YardModelsStage", "YardModelsControl", "YardModelsDraw", "YardModelsWalk",
                     "Yard", "YardCapture", "YardArms", "YardPose", "YardCreature", "YardShowcase",
                     "YardBattle", "YardHunt", "YardProfile", "YardTrees", "YardKit"):
            yield REGIA / (unit + ".cpp")
    if not scoped or "YardMenu.cpp" in sources:
        yield REGIA / "Yard.cpp"
        yield REGIA / "YardFittings.cpp"
    palace = any(row["id"].startswith("daphne-") for row in rows)
    expedition = palace or any(row["id"].startswith("expedition-") for row in rows)
    if not scoped or expedition or any(source.startswith("Delve") for source in sources):
        for unit in ("Delve", "DelveWalk", "DelveStage", "DelveDoor", "DelveMotion", "DelvePlayer",
                     "DelveStrike", "DelveEnemies", "DelveSound", "DelveFX", "DelveMarks", "DelveHUD",
                     "DelveTuning", "DelveGround", "DelveCheck", "DelveHall", "DelveTrail", "DelveSurface",
                     "Yard", "YardArms", "YardPose", "YardCapture", "YardAudio"):
            yield REGIA / (unit + ".cpp")
        yield UI.parent / "Docs/ManganaHome.md"
        yield UI.parent / "Docs/BellVault.md"
        yield TOOLS / "home_walk.py"
        yield TOOLS / "BellVault.ps1"
        yield TOOLS / "vault_balance.py"
    if not scoped or expedition:
        for unit in ("CryptResident", "CryptChest", "CryptWalk", "CryptRun", "CryptStore", "CryptLoot",
                     "CryptLayout", "CryptThreats", "CryptMap", "CryptRoute", "CryptBalance", "CryptCheck",
                     "DelveExpedition"):
            yield REGIA / (unit + ".cpp")
        yield UI.parent / "Docs/ManganaExpeditions.md"
        yield UI.parent / "Docs/CryptExpedition.md"
        yield UI.parent / "Docs/CryptExpeditionReview.md"
        yield TOOLS / "crypt_balance.py"
        yield TOOLS / "crypt_receipt.py"
        yield TOOLS / "yard_balance.py"
        yield TOOLS / "CheckVault.ps1"
        yield TOOLS / "home_check.py"
        yield TOOLS / "CryptExpedition.cmd"
        yield TOOLS / "BellVault.cmd"
    if not scoped or palace:
        for unit in ("DaphneVisit", "DaphneTrail", "DaphnePanel", "DaphneWalk", "DaphneSound", "DaphneMechanisms"):
            yield REGIA / (unit + ".cpp")
        yield REGIA / "DaphneWinch.h"
        for recipe in ("palace_workshop", "palace_deposits", "palace_guardians", "palace_vaults", "palace_routes"):
            yield TOOLS / (recipe + ".py")
        yield UI.parent / "Docs/DaphneExpeditions.md"
        yield UI.parent / "Docs/Daphne1150.json"
        yield UI.parent / "Docs/UpperPalace.md"
    if not scoped or any("HillInteriorHUD.cpp" in row["sources"] or "HillMap.inl" in row["sources"] for row in rows):
        for name in ("FirstHill.md", "FirstHillCampaign.md", "BasilicaCistern.md"):
            yield UI.parent / "Docs" / name
    routes = {row.get("stop", {}).get("route") for row in rows}
    for group, recipes in (
            ({"CisternViews"}, ("campaign_rooms.py", "basilica_site.py", "basilica_hall.py",
                                "basilica_works.py", "basilica_check.py", "surface_policy.py")),
            ({"GroveHours", "GroveFlight"}, ("grove_village.py", "grove_paths.py", "grove_houses.py", "grove_access.py")),
            ({"CryptWalk", "CryptNight"}, ("grove_crypt.py",)),
            ({"GroveLoop", "GroveDusk"}, ("grove_access.py", "coastwalk.py")),
            ({"TrackViews", "Racecourse", "RaceDusk"}, ("campaign_walk.py",)),
            ({"CityLife", "CivicFaces"}, ("city_cast.py",))):
        if not scoped or routes & group:
            for recipe in recipes:
                yield TOOLS / recipe
    areas = {row["area"] for row in rows}
    for area, units in (
            ("armoury", ["YardSave", "YardPose", "YardForge", "YardForgeTools", "YardCreature"]),
            ("story", ["ChapterState", "StreetTalkTest", "ArrivalTest", "YardJournalTrace"]),
            ("city", ["StreetTalkTest", "InterfaceWalk"])):
        if not scoped or area in areas:
            for unit in units:
                yield REGIA / (unit + ".cpp")
    for name in ("Design.md", "Implementation.md", "Rehearsals/README.md", "system.json", "stops.json",
                 "atlas.py", "catalogue.py", "steps.py", "rehearsal.py", "publish.py", "artwork.py", "pieces.py",
                 "maps.json", "map_scope.py", "daphne.py",
                 "Viewer/index.html", "Viewer/review.js", "Viewer/review.css",
                 "Viewer/region.js", "Viewer/region.css",
                 "Viewer/palette.js", "Viewer/palette.css", "feedback.py", "illustrate.py"):
        yield UI / name
    for name in ("ChapterMenu.cmd", "Package.ps1", "HillPackage.ps1", "Run.ps1", "BuildStamp.ps1",
                 "Activity.ps1", "Yard.ps1", "YardRun.ps1", "InterfaceWalk.ps1"):
        yield TOOLS / name
    for shot, unit in (("TestCampaign", "CampaignProof"), ("TestInterface", "InterfaceWalk"),
                       ("TestLoadout", "LoadoutWalk"),
                       ("TestWarnings", "PauseTest"), ("TestReturning", "ArrivalTest"),
                       ("TestArchive", "ArchiveWalk"), ("TestShowroom", "ShowroomWalk")):
        if not scoped or any(row["shot"] == shot for row in rows):
            yield REGIA / (unit + ".cpp")
    for row in rows:
        yield UI / "Screens" / (row["area"] + ".json")
    for variant in safe(root, UI / "Variants").glob("*"):
        if SLUG.fullmatch(variant.name):
            yield UI / "Variants" / variant.name / "style.json"
            keys = UI / "Variants" / variant.name / "rehearsals.json"
            if safe(root, keys).is_file():
                yield keys


def add_stops(root, rows):
    rel = UI / "stops.json"
    if not safe(root, rel).is_file():
        return
    stops = json.loads(read(root, rel)[1])
    if not isinstance(stops, dict):
        raise ValueError("Expected named routes in stops.json")
    for row in rows:
        if row["id"] in stops:
            stop = stops[row["id"]]
            if (not isinstance(stop, dict) or set(stop) != {"route", "en", "pt-BR"} or row["shot"]
                    or not all(isinstance(x, str) and TOKEN.fullmatch(x) for x in stop.values())):
                raise ValueError("Invalid named stop")
            row["stop"] = stop


def cite_catalogue(text, rows):
    """Locate original JSON objects without changing strings, spacing or nesting."""
    decoder = json.JSONDecoder()
    at, found = text.index("[") + 1, {}
    for entry in json.loads(text):
        while text[at] in " \t\r\n,":
            at += 1
        _, end = decoder.raw_decode(text, at)
        found[entry["id"]] = (at, end)
        at = end
    selected = len(rows) != len(found)
    for row in rows:
        start, end = found[row["id"]]
        row["lines"] = [1 + text.count("\n", 0, point) for point in (start, end)]
    if selected:
        return ("[\n" + ",\n".join(text[slice(*found[r["id"]])] for r in rows) + "\n]\n").encode()
    return None


def snapshot(root, rows, scoped=False, catalogues=None, tour=None):
    pending = {REGIA / name for row in rows for name in row["sources"]}
    add_stops(root, rows)
    pending.update(p for p in set(optional_inputs(root, rows, scoped)) if safe(root, p).is_file())
    if tour:
        pending.add(UI / "journeys.json")
    routes = {row.get("stop", {}).get("route") or row["shot"] for row in rows}
    for route in safe(root, UI / "Rehearsals").glob("*.json"):
        if not TOKEN.fullmatch(route.stem) or route.is_reserved():
            raise ValueError("Unsafe rehearsal name")
        data = json.loads(read(root, route.relative_to(root))[1])
        selected = data.get("screens", {}) if isinstance(data, dict) else {}
        matched = False
        for row in rows:
            if row["id"] in selected:
                frame = selected[row["id"]]
                if row["shot"] or "stop" in row or "rehearsal" in row or type(frame) is not int or frame < 0:
                    raise ValueError("Check duplicate or invalid rehearsal assignment")
                row["rehearsal"] = {"id": route.stem, "frame": frame}
                matched = True
        if not scoped or route.stem in routes or matched:
            pending.add(route.relative_to(root))
    files, payload = {}, {}
    while pending:
        rel = pending.pop()
        name = rel.as_posix()
        if name in files:
            continue
        raw, text = read(root, rel)
        original = hashlib.sha256(raw).hexdigest()
        data, form = raw, "exact"
        if rel.suffix == ".json":
            content = json.loads(text)
            if rel.parent == UI / "Screens":
                if catalogues and catalogues.get(name) != original:
                    raise ValueError("Catalogue changed during export. Please retry.")
                subset = cite_catalogue(text, [row for row in rows if row["area"] == rel.stem])
                if subset is not None:
                    data, form = subset, "selected objects"
            elif rel == UI / "journeys.json" and tour:
                if tour not in content:
                    raise ValueError("Journey changed during export. Please retry.")
                data = (json.dumps([tour], indent=2, ensure_ascii=False) + "\n").encode()
                form = "selected journey"
            elif rel == UI / "stops.json":
                selected = {r["id"]: r["stop"] for r in rows if "stop" in r}
                if not isinstance(content, dict) or selected != {r["id"]: content[r["id"]] for r in rows if r["id"] in content}:
                    raise ValueError("Named stops changed during export. Please retry.")
                if content != selected:
                    data = (json.dumps(selected, indent=2, ensure_ascii=False) + "\n").encode()
                    form = "selected stops"
        elif text != raw.decode("utf-8-sig"):
            data, form = ENGINE.sub(b"<UNREAL_ENGINE>", raw), "engine path omitted"
        links = dependencies(root, rel, text)
        pending.update(links)
        edit = TOOLS / OWNERS[rel.name] if rel.name in OWNERS else rel
        if edit != rel:
            pending.add(edit)
        dest = "source/" + name + ("" if rel.suffix == ".json" else ".txt")
        payload[dest] = data
        files[name] = dict(snapshot=dest, edit=edit.as_posix(), sha256=hashlib.sha256(data).hexdigest(),
                           original_sha256=original, form=form, bytes=len(data),
                           lines=len(text.splitlines()), includes=[p.as_posix() for p in links])
    return dict(sorted(files.items())), payload


def context(files):
    groups = {
        "Contributor guidance": lambda p: p.suffix == ".md",
        "Screen definitions, styles and routes": lambda p: p.suffix == ".json",
        "Rehearsals and builds": lambda p: (
            p.suffix in {".ps1", ".cmd", ".uproject", ".cs"} or p.parent == UI
            or p.stem in {"InterfaceWalk", "LoadoutWalk", "InterfaceStyle"}),
    }
    lines = ["# Using this reference offline", "", "[Screen index](INDEX.md) · [Machine-readable map](book.json)", "",
             "1. Find a screen ID in the index. Follow its local links to the catalogue entry and owning code.",
             "2. Cite the repository path, original line range and source digest. Use the original hash when "
             "checking another checkout. Local edits can differ from the recorded Git revision.",
             "3. Check the screen in both languages. Record which actions you tried, the revision, the result "
             "and any remaining gaps. Capture targets describe how to inspect a state.", "",
             "All links in these navigation pages work relative to the extracted folder. The raw documents "
             "contain repository links. Look up their destinations by path in the source directory. "
             "Each `.txt` suffix keeps code and instructions as reference text.", "",
             "A filtered catalogue contains only the selected objects. Its citations keep the original file's "
             "line numbers. `<UNREAL_ENGINE>` replaces installation path examples. The file table in "
             "`book.json` records each transformation and both hashes.", "",
             "From the extracted directory, run `python -B verify.py` to check the files against "
             "[SHA256SUMS](SHA256SUMS). Check the archive digest against a trusted copy from the sender.", ""]
    for heading, include in groups.items():
        rows = [f"- [`{rel}`]({item['snapshot']})" for rel, item in files.items() if include(Path(rel))]
        if rows:
            lines.extend([f"## {heading}", "", *rows, ""])
    return "\n".join(lines).encode()


def markdown(book):
    rows, files = book["screens"], book["files"]
    index = ["# Constantinople 1150 · Unreal interface · " + map_scope.NAMES[map_scope.level(book)], "",
             f"Revision `{book['revision']}` · {len(rows)} screens · {len(files)} source snapshots", "",
             "[Contributor notes, palettes, rehearsal routes and verification](CONTEXT.md)", "",
             "Open a screen below for the controls, visual checks and owning code. "
             "Review English and Brazilian Portuguese. Use the requested frames as capture targets "
             "and record actual test results separately.", "",
             "Use this book for reading. Make changes in the working tree at the listed paths. "
             "HEAD identifies the checkout and may differ from local edits. "
             "[book.json](book.json) records exact SHA-256 hashes, dependencies and catalogue mappings.", ""]
    for rel, item in files.items():
        if Path(rel).parent == UI and Path(rel).suffix == ".md":
            index.append(f"- [{Path(rel).stem}]({item['snapshot']})")
    if "journey" in book:
        tour = book["journey"]
        areas = {r["id"]: r["area"] for r in rows}
        index.extend(["", f"## {tour['title']}", "", tour["purpose"], ""])
        for i, step in enumerate(tour["steps"], 1):
            name = step["screen"]
            index.append(f"{i}. [{name}](screens/{areas[name]}.md#{name}) · {step['action']}")
    index.extend(["", "## Screens", ""])
    pages = {"CONTEXT.md": context(files)}
    for area in sorted({r["area"] for r in rows}):
        title = AREAS.get(area, area.capitalize())
        page = f"screens/{area}.md"
        index.extend([f"### [{title}]({page})", ""])
        detail = [f"# {title}", "", "[Source index](../INDEX.md)", ""]
        for row in (r for r in rows if r["area"] == area):
            key = row["id"]
            names = f"{row['title']} · {row['pt']}"
            index.append(f"- [{key}]({page}#{key}) · {names}")
            capture = f"`{row['shot']}` frame {row['frame']}" if row["shot"] else "Manual walkthrough"
            if row["area"] == "collection" and row["shot"] == "Collection":
                capture = "`Collection` · " + " · ".join(
                    f"{angle}° frame {row['frame'] + angle // 15}" for angle in (0, 90, 180, 270))
            if "rehearsal" in row:
                step = row["rehearsal"]
                route = files[(UI / "Rehearsals" / (step["id"] + ".json")).as_posix()]
                capture = f"[Steps-{step['id']}](../{route['snapshot']}) frame {step['frame']} · isolated keyboard rehearsal"
            if "stop" in row:
                stop = row["stop"]
                capture = f"`{stop['route']}` · EN `{stop['en']}` · PT-BR `{stop['pt-BR']}`"
                route = files.get((UI / "Rehearsals" / (stop["route"] + ".json")).as_posix())
                if route:
                    capture += f" · [Route](../{route['snapshot']})"
            rel = (UI / "Screens" / (area + ".json")).as_posix()
            cite = files[rel]
            line = f"L{row['lines'][0]}–L{row['lines'][1]}"
            origin = f"[`{rel}`](../{cite['snapshot']}) · {line} · `{cite['original_sha256'][:12]}`"
            if row.get("map_fields"):
                rules = (UI / "maps.json").as_posix()
                fields = ", ".join(row["map_fields"])
                origin += f" · First Hill {fields} in [`{rules}`](../{files[rules]['snapshot']}) under `hill_overrides.{key}`"
            links = []
            for source in row["sources"]:
                path = (REGIA / source).as_posix()
                item = files[path]
                link = f"[{source}](../{item['snapshot']})"
                edit = item["edit"]
                if edit != path:
                    link += f" (edit [{Path(edit).name}](../{files[edit]['snapshot']}))"
                links.append(link)
            detail.extend([f"## {key}", "", f"**{names}**", "", row["purpose"], "",
                           f"- **Open** {row['open']}", f"- **Check** {row['check']}",
                           f"- **Capture** {capture}", "- **Code** " + " · ".join(links),
                           f"- **Source** {origin}", ""])
        pages[page] = "\n".join(detail).encode()
        index.append("")
    index.extend(["## Source directory", "",
                  "Hashes identify the exported bytes. For generated tables, edit the linked generator first.", ""])
    for rel, item in files.items():
        direct = f"- [`{rel}`]({item['snapshot']})"
        edit = item["edit"]
        if edit != rel:
            direct += f" → [`{edit}`]({files[edit]['snapshot']})"
        label = "" if item["form"] == "exact" else " · " + item["form"]
        index.append(direct + f" · `{item['sha256'][:12]}`" + label)
    pages["INDEX.md"] = ("\n".join(index) + "\n").encode()
    return pages


def destination(repo, arg):
    base = repo / OUTPUT
    path = Path(arg or "Sourcebook")
    if not path.anchor:
        path = repo / path if path.parts[:2] == OUTPUT.parts else base / path
    if not path.is_relative_to(base) or path == base:
        raise ValueError("Choose a book name under Work/Interface")
    for part in path.relative_to(base).parts:
        if not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*", part) or part.endswith(".") or Path(part).is_reserved():
            raise ValueError("Invalid output folder name")
    return safe(repo, path.relative_to(repo))


def publish(dest, payload):
    # An edition is immutable. Repeating an identical export is harmless.
    if dest.exists():
        parents = {d for k in payload for d in Path(k).parents}
        expected = parents | {Path(k) for k in payload}
        if (dest.is_dir() and all(safe(dest, Path(k)).is_file() and (dest / k).stat().st_size == len(v)
                                  and (dest / k).read_bytes() == v for k, v in payload.items())
                and all(p.relative_to(dest) in expected for d in parents for p in (dest / d).iterdir())):
            return
        raise ValueError("The destination is occupied. Use --out with a new book name.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        stage = Path(tmp) / "book"
        for rel, data in payload.items():
            file = stage / rel
            file.parent.mkdir(parents=True, exist_ok=True)
            with file.open("xb") as stream:
                stream.write(data)
        stage.rename(dest)


VERIFY = b'''"""Verify an extracted sourcebook without the game or a Git checkout."""
from hashlib import sha256
from pathlib import Path
import stat
import sys

base = Path(__file__).resolve().parent

def entries(folder):
    for p in folder.iterdir():
        meta = p.lstat()
        if p.is_symlink() or getattr(meta, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            sys.exit("Unexpected link in book")
        if p.is_dir():
            yield from entries(p)
        elif p.name != "SHA256SUMS" or p.parent != base:
            yield p.relative_to(base).as_posix(), sha256(p.read_bytes()).hexdigest()

files = sorted(entries(base))
actual = "".join(f"{digest}  {name}\\n" for name, digest in files)
if actual != (base / "SHA256SUMS").read_text("ascii"):
    sys.exit("Checksum or file list mismatch")
print(f"Verified {len(files)} files.")
'''


def finish(payload):
    payload["verify.py"] = VERIFY
    payload["SHA256SUMS"] = "".join(
        f"{hashlib.sha256(data).hexdigest()}  {key}\n" for key, data in sorted(payload.items())
    ).encode("ascii")


def zip_bytes(payload):
    stream = BytesIO()
    with ZipFile(stream, "w") as archive:
        for name, data in sorted(payload.items()):
            info = ZipInfo(name)  # Fixed timestamp and no workstation attributes.
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, ZIP_DEFLATED, compresslevel=9)
    with ZipFile(stream) as archive:
        if archive.namelist() != sorted(payload) or any(archive.read(k) != v for k, v in payload.items()):
            raise ValueError("Archive verification failed")
    return stream.getvalue()


def check_sources(root, book):
    for name, item in book["files"].items():
        path = safe(root, Path(name))
        if (not path.is_file() or path.stat().st_size > 4_000_000
                or hashlib.sha256(path.read_bytes()).hexdigest() != item["original_sha256"]):
            raise ValueError(f"Changed during export. Retry after edits to {name} settle.")
    if revision(root) != book["revision"]:
        raise ValueError("Git revision changed during export. Please retry.")


def export(dest, payload, zipped, root, book):
    finish(payload)
    if not zipped:
        check_sources(root, book)
        publish(dest, payload)
        return None
    path = safe(dest.parent, Path(dest.name + ".zip"))
    data = zip_bytes(payload)
    exists = path.exists()
    if exists and (not path.is_file() or path.stat().st_size != len(data) or path.read_bytes() != data):
        raise ValueError("Archive destination occupied. Choose a new --out name.")
    check_sources(root, book)
    publish(dest, payload)
    if not exists:
        with path.open("xb") as stream:
            stream.write(data)
        if path.read_bytes() != data:
            raise ValueError("Written archive failed verification")
    return path, hashlib.sha256(data).hexdigest()


def prepare(root, area=None, screen=None, journey=None, *, level="HagiaSophia"):
    head = revision(root)
    rows, catalogues = catalogue(root, None, None)
    tours = json.loads(read(root, UI / "journeys.json")[1]) if journey else []
    if safe(root, UI / "maps.json").is_file():
        raw, text = read(root, UI / "maps.json")
        stops = json.loads(read(root, UI / "stops.json")[1])
        rows, tours = map_scope.select(json.loads(text), level, rows, tours, stops)
        policy_hash = hashlib.sha256(raw).hexdigest()
    elif level != "HagiaSophia":
        raise ValueError("This checkout predates the First Hill interface.")
    else:
        policy_hash = None
    rows = [r for r in rows if (not area or r["area"] == area) and (not screen or r["id"] == screen)]
    if not rows:
        raise ValueError("No matching screens. Check the map, area and screen ID.")
    tour = None
    if journey:
        if area or screen:
            raise ValueError("Choose a journey on its own.")
        from catalogue import check_journeys
        by_id = {row["id"]: row for row in rows}
        check_journeys(tours, by_id)
        tour = next((j for j in tours if j["id"] == journey), None)
        if not tour:
            raise ValueError("Unknown journey ID. Check journeys.json.")
        rows = [by_id[step["screen"]] for step in tour["steps"]]
    names = {(UI / "Screens" / (row["area"] + ".json")).as_posix() for row in rows}
    catalogues = {k: v for k, v in catalogues.items() if k in names}
    files, payload = snapshot(root, rows, bool(area or screen or tour), catalogues, tour)
    if policy_hash != files.get((UI / "maps.json").as_posix(), {}).get("original_sha256"):
        raise ValueError("Map rules changed during export. Please retry.")
    book = dict(schema=2, level=level, revision=head, catalogues=catalogues, screens=rows, files=files)
    if tour:
        book["journey"] = tour
    payload.update(markdown(book))
    payload["book.json"] = (json.dumps(book, ensure_ascii=False, indent=2) + "\n").encode()
    return book, payload


def main(argv=None, repo=ROOT):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--map", choices=map_scope.LEVELS, default="district")
    cli.add_argument("--area", help="Catalogue stem, for example story")
    cli.add_argument("--screen", help="Exact screen ID")
    cli.add_argument("--journey", help="One complete player journey across multiple screen families")
    cli.add_argument("--review", type=Path, help="Include verified images from a built review.json")
    cli.add_argument("--variant", nargs="+", help="Review styles to illustrate (default regia)")
    cli.add_argument("--lang", choices=["en", "pt-BR"], nargs="+", help="Image languages (default en)")
    cli.add_argument("--root", type=Path, default=repo, help="Read inputs from another repository checkout")
    cli.add_argument("--out", help="New book name under this checkout's Work/Interface (default Sourcebook)")
    cli.add_argument("--zip", action="store_true", help="Also save a verified ZIP beside the book")
    cli.add_argument("--json", action="store_true", help="Print a machine-readable summary")
    args = cli.parse_args(argv)
    try:
        root = args.root.resolve(strict=True)
        dest = destination(repo, args.out)
        book, payload = prepare(root, args.area, args.screen, args.journey, level=map_scope.choose(args.map))
        if args.review:
            import illustrate
            illustrate.attach(book, payload, args.review, args.variant or ["regia"], args.lang or ["en"])
            payload["book.json"] = (json.dumps(book, ensure_ascii=False, indent=2) + "\n").encode()
        elif args.variant or args.lang:
            raise ValueError("Choose a review.json with --review to include images.")
        archive = export(dest, payload, args.zip, root, book)
    except (OSError, ValueError) as exc:
        error = exc.strerror if isinstance(exc, OSError) else str(exc)
        if args.json:
            print(json.dumps(dict(ok=False, error=error)))
        else:
            print(f"Sourcebook error. {error}", file=sys.stderr)
        return 1
    index = (dest / "INDEX.md").relative_to(repo).as_posix()
    info = dict(ok=True, index=index, revision=book["revision"], screens=len(book["screens"]), files=len(book["files"]))
    if args.review:
        info["images"] = len(book["illustrations"])
    if archive:
        info.update(archive=archive[0].relative_to(repo).as_posix(), zip_sha256=archive[1])
    if args.json:
        print(json.dumps(info))
    else:
        print(f"{index}  ·  {info['screens']} screens, {info['files']} source files")
        if archive:
            print(f"{info['archive']}  ·  SHA-256 {info['zip_sha256']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
