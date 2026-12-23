"""Validate screen ownership, native style data and the supported capture routes."""
from __future__ import annotations

from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re

import daphne

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DISTRICT = HERE.parent / "District"
SOURCE = DISTRICT / "Source" / "Regia"
TOOLS = DISTRICT / "Tools"
WORK = ROOT / "Work" / "Interface"
ID = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*")
ROLES = "Ivory Gold Honey Brass Ink Slate Mist Smoke Edge Light Up Down Azure Rose".split()
FIELDS = {"id", "title", "pt", "purpose", "open", "check", "sources", "shot", "frame"}
LANGS = ("en", "pt-BR")
ANGLES = (0, 90, 180, 270)


def exposures(row):
    """Offsets are relative to the item's authored display angle, not the world."""
    if "piece" in row:
        return [(angle, row["frame"] + angle // 15) for angle in ANGLES]
    return [(0, row["frame"])]


def require(value, reason):
    if not value:
        raise ValueError(reason)


def unique(pairs):
    out = {}
    for key, value in pairs:
        require(key not in out, f"Repeated JSON field {key}")
        out[key] = value
    return out


def read(path):
    try:
        return json.loads(path.read_text("utf-8-sig"), object_pairs_hook=unique)
    except (OSError, ValueError) as exc:
        raise ValueError(f"{path.name} is missing or unreadable ({exc})") from exc


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".part")
    temp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temp.replace(path)


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def text_fields(item, fields, label):
    for key in fields:
        value = item.get(key)
        require(isinstance(value, str) and value.strip() and len(value) < 1000,
                f"Check {key} for {label}")


def wire(style):
    """Return the exact 45-byte startup payload understood by InterfaceStyle.cpp."""
    require(isinstance(style, dict), "A style must be a JSON object")
    name = style.get("id")
    require(isinstance(name, str) and ID.fullmatch(name) and len(name) <= 32
            and not re.fullmatch(r"con|prn|aux|nul|com[1-9]|lpt[1-9]", name),
            "Choose a short lower-case variant ID usable as a Windows folder")
    text_fields(style, ["title", "subtitle", "description"], name)
    for field in ("title", "subtitle", "description"):
        require(all(c.isprintable() for c in style[field]), f"Use a single line of text for {name} {field}")
    require(set(style) == {"id", "title", "subtitle", "description", "shape", "palette"},
            f"Unknown or missing fields for {name}")
    colors = style["palette"]
    require(isinstance(colors, dict) and set(colors) == set(ROLES), f"{name} needs all 14 existing colour roles")
    for role, color in colors.items():
        require(isinstance(color, str) and re.fullmatch(r"[a-f0-9A-F]{6}", color),
                f"Use six sRGB hex digits for {name} {role}")
    shape = style["shape"]
    require(isinstance(shape, dict) and set(shape) == {"corners", "stroke", "flower"}, f"Invalid shape fields in {name}")
    for key, low, high in (("corners", 0, 175), ("stroke", 65, 180)):
        require(type(shape[key]) is int and low <= shape[key] <= high,
                f"{name} {key} must be a whole percentage between {low} and {high}")
    require(isinstance(shape["flower"], bool), f"{name} flower must be true or false")
    return ("".join(colors[key] for key in ROLES).lower()
            + bytes([shape["corners"], shape["stroke"], int(shape["flower"])]).hex())


def check_native(default):
    painter = (SOURCE / "YardMenuPaint.h").read_text("utf-8")
    target = (SOURCE / "InterfaceStyle.cpp").read_text("utf-8")
    actual = re.search(r"Targets\[\]\s*=\s*\{([^}]+)\}", target)
    require(actual and re.findall(r"&(\w+)", actual[1]) == ROLES,
            "Native style channel order changed. Check the interface codec.")
    for role in ROLES:
        m = re.search(rf"inline FTint {role}=Pigment\(0x([0-9a-fA-F]{{6}})([^)]*)\);", painter)
        require(m and m[1].lower() == default["palette"][role].lower()
                and m[2] == (",.6f" if role == "Edge" else ""),
                f"Regia {role} differs from the native default")
    require(default["shape"] == dict(corners=100, stroke=100, flower=True)
            and "CornerScale=1.f,StrokeScale=1.f" in painter and "Ornament=true" in painter,
            "Check native default shape settings")


def check_screen(row, system, seen, source=SOURCE):
    require(isinstance(row, dict) and set(row) == FIELDS, "Screen fields must match Screens/city.json")
    key = row["id"]
    text_fields(row, ("id", "title", "pt", "purpose", "open", "check"), key)
    require(ID.fullmatch(key) and key not in seen, f"Invalid or repeated screen ID {key}")
    paths = row["sources"]
    require(isinstance(paths, list) and paths and len(paths) == len(set(paths)), f"Check sources for {key}")
    for filename in paths:
        require(isinstance(filename, str) and re.fullmatch(r"[A-Za-z0-9_]+\.(h|cpp|inl)", filename)
                and (source / filename).resolve().parent == source and (source / filename).is_file(),
                f"{key} has a missing or invalid Regia source {filename}")
    if row["shot"] is None:
        require(row["frame"] is None, f"Manual screen {key} cannot name a frame")
    else:
        shot, frame = row["shot"], row["frame"]
        require(shot in system["shots"], f"Register {shot} for {key} in system.json")
        require(type(frame) is int and 0 <= frame < system["shots"][shot],
                f"{key} falls outside {shot}")
    seen.add(key)


def check_journeys(tours, screen_ids):
    require(isinstance(tours, list) and tours, "Add a player journey")
    seen = set()
    for tour in tours:
        require(isinstance(tour, dict) and set(tour) == {"id", "title", "purpose", "steps"},
                "Expected a journey ID, title, purpose and steps")
        text_fields(tour, ("id", "title", "purpose"), "journey")
        name = tour["id"]
        require(ID.fullmatch(name) and name not in seen, f"Invalid or repeated journey ID {name}")
        seen.add(name)
        steps = tour["steps"]
        require(isinstance(steps, list) and len(steps) >= 2, f"Add steps to {name}")
        visited = set()
        for step in steps:
            require(isinstance(step, dict) and set(step) == {"screen", "action"}, f"Check a step in {name}")
            text_fields(step, ("screen", "action"), name)
            key = step["screen"]
            require(key in screen_ids and key not in visited, f"Unknown or repeated screen {key} in {name}")
            visited.add(key)


def catalogue():
    system = read(HERE / "system.json")
    require(system["version"] == 1 and set(system["roles"]) == set(ROLES), "Check system.json version and roles")
    families = [area["id"] for area in system["families"]]
    require(len(set(families)) == len(families), "Duplicate family in system.json")
    require(all(ID.fullmatch(area) for area in families), "Check family IDs")
    dirs = {p.stem for p in (HERE / "Screens").glob("*.json")}
    require(dirs == set(families), f"Check screen families {sorted(dirs ^ set(families))}")
    yard = (TOOLS / "Yard.ps1").read_text("utf-8-sig")
    runner = yard.split("[string]$Shot=", 1)[0]
    for shot, frames in system["shots"].items():
        require(re.fullmatch("[A-Za-z0-9]+", shot) and f"'{daphne.native(shot)}'" in runner and shot not in ("Check", "TestSteps")
                and type(frames) is int and 1 <= frames <= 5400, f"Invalid Yard route {shot}")
        if shot in daphne.ROUTES:
            require("[int]$DaphneSeed" in yard and "[switch]$DaphneRisk" in yard and 600 <= frames <= 3600,
                    f"Check palace flags and duration for {shot}")
    system["daphne"] = {}
    seen = set()
    rows = []
    for area in families:
        path = HERE / "Screens" / (area + ".json")
        items = read(path)
        require(isinstance(items, list) and items, f"Empty screen family {area}")
        for row in items:
            check_screen(row, system, seen)
            if row["shot"] in daphne.ROUTES or row["id"] in daphne.STOPS:
                key, shot = row["id"], row["shot"]
                require(key in daphne.STOPS and shot in (None, daphne.STOPS[key][0]), f"Wrong palace route for {key}")
                if shot:
                    assigned = system["daphne"].setdefault(shot, {})
                    frame = str(row["frame"])
                    require(frame not in assigned, f"Repeated palace frame for {key}")
                    assigned[frame] = key
            rows.append(dict(row, area=area))
    stops = read(HERE / "stops.json")
    require(set(stops) <= seen, "An inspection stop has no matching screen")
    for row in rows:
        if row["id"] in stops:
            stop = stops[row["id"]]
            require(set(stop) == {"route", *LANGS} and row["shot"] is None
                    and all(re.fullmatch(r"[A-Za-z0-9_-]{1,64}", name) for name in stop.values())
                    and stop["route"] not in system["shots"], f"Check the named inspection stop for {row['id']}")
            row["stop"] = stop
    system["walks"] = sorted({s["route"] for s in stops.values()})
    if "collection" in families:
        import pieces
        objects = pieces.load(SOURCE)
        panels = [r for r in rows if r["area"] == "collection"]
        require(len(objects) == len(panels) and system["shots"]["Collection"] == 24 * len(objects),
                "Match the gallery panels and frame count to the native collection")
        for row, piece in zip(panels, objects):
            key = piece["id"]
            require(row["id"] == "piece-" + key and row["shot"] == "Collection"
                    and all(row[k] == piece[k] for k in ("title", "pt", "frame")),
                    f"Check the gallery card and native order for {key}")
            row["piece"] = piece
        system["pieces"] = [item["id"] for item in objects]
    from steps import attach
    attach(HERE / "Rehearsals", SOURCE, system, rows)
    require(not system["rehearsals"] or "'TestSteps'" in runner, "Register TestSteps in Yard.ps1")
    system["journeys"] = read(HERE / "journeys.json")
    check_journeys(system["journeys"], seen)
    variants = {}
    for path in sorted((HERE / "Variants").glob("*/style.json")):
        style = read(path)
        key = style["id"]
        require(key == path.parent.name and key not in variants, "Style ID and directory must agree")
        variants[key] = dict(style, wire=wire(style))
    require("regia" in variants, "Missing Regia reference variant")
    check_native(variants["regia"])
    return system, rows, {"regia": variants.pop("regia"), **variants}


def baked_labels(route, path, fixed):
    """Check the same input contract as InterfaceWalk.ps1 before the first launch."""
    def valid(key):
        return (isinstance(key, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,80}", key)
                and not re.fullmatch(r"CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9]", key, re.I))

    require(valid(route) and path and path.is_file() and not path.is_symlink()
            and path.stat().st_size <= 1048576, f"Missing or unsafe baked route {route}.json")
    data = read(path)
    marks = data.get("stops") if isinstance(data, dict) else None
    require(isinstance(marks, list) and marks, f"Expected camera stops in {route}.json")
    labels, seen = [], set()
    for i, mark in enumerate(marks):
        require(isinstance(mark, list) and len(mark) in (9, 10, 11)
                and valid(mark[0]) and mark[0].lower() not in seen
                and all(type(n) in (int, float) and -float("inf") < n < float("inf")
                        for n in mark[1:7] + mark[9:10])
                and all(type(flag) is bool for flag in mark[7:9] + mark[10:])
                and (len(mark) < 11 or not mark[10] or mark[8]),
                f"Invalid or repeated stop {i + 1} in {route}.json")
        require(not fixed or mark[7], f"Expected a fixed camera for {route}/{mark[0]}")
        labels.append(mark[0])
        seen.add(mark[0].lower())
    return labels


def check_baked(folder, plans, *, resume=False, variants=()):
    """Preflight each distinct pending walk once, including locale-specific stops."""
    wanted = defaultdict(dict)
    for lang, jobs in plans.items():
        for job in jobs:
            route, samples = job["route"], job["samples"]
            if resume and variants and all((v, lang, route, s) in resume[1] for v in variants for s in samples):
                continue
            wanted[route][lang] = samples
    files = {p.name: p for p in folder.iterdir() if p.suffix == ".json"} if wanted else {}
    runner = (TOOLS / "InterfaceWalk.ps1").read_text("utf-8-sig")
    mode = (SOURCE / "DistrictMode.cpp").read_text("utf-8-sig")
    fixed = re.search(r"bool\s+ArchitecturalView\([^{]+\{([^}]*)\}", mode)
    require(fixed, "Check the native architectural camera routes in DistrictMode.cpp")
    cameras = set(re.findall(r'Route\s*==\s*TEXT\("(\w+)"\)', fixed[1]))
    # Event shots have their own names between camera stops. Read the literal
    # allow lists from the launcher and verify the native emitters still agree.
    emitters = {"BreadTrade": "TradeReview", "MarketDay": "PotteryReview",
                "QuayTrade": "PotteryReview", "SeaDrop": "WaterReview"}
    total = 0
    for route, requests in wanted.items():
        labels = baked_labels(route, files.get(route + ".json"), route in cameras)
        available = {key for key in labels if not key.startswith("_")}
        if route in emitters:
            if route == "BreadTrade":
                require(len(labels) == 5, "TradeReview requires five camera stops in BreadTrade.json")
            branch = re.search(r"(?m)^\s*'" + route + r"'\s*\{([^}]+)\}", runner)
            require(branch, f"Check the {route} shot list in InterfaceWalk.ps1")
            available = set(re.findall(r"'([\w-]+)'", branch[1]))
            code = (SOURCE / (emitters[route] + ".cpp")).read_text("utf-8-sig")
            code = re.sub(r"//[^\n]*|/\*.*?\*/", "", code, flags=re.S)
            calls = " ".join(re.findall(r"\b(?:Advance|Next)\(([^;]+)\);", code))
            native = set(re.findall(r'TEXT\("([A-Za-z0-9][\w-]*)"\)', calls))
            native.update(re.findall(r'TEXT\("([\w-]+)\.png"\)', code))
            require(available == native, f"Check {route} event shots {sorted(available ^ native)}")
        if route == "CisternViews":
            # UseStone opens the Stones text and is required even without a card.
            actions = iter(labels)
            for key in ("UseDoor", "UseNorth", "UseSouth", "UseStone", "Stones", "UseExit", "Street"):
                require(key in actions, f"Missing or out of order {key} in CisternViews.json")
        for lang, samples in requests.items():
            if route == "Flight":
                # Flight.cpp fixes language by leg and sends 1 and 3 to Saved/Views.
                require(len(labels) == 4, "Expected four camera stops in Flight.json")
                available = {labels[2 if lang == "pt-BR" else 0]}
            missing = sorted(set(samples) - available)
            require(not missing, f"Unknown {lang} shots {missing} for {route}.json")
            total += len(samples)
    return dict(routes=len(wanted), samples=total)


def route_plan(rows, lang, routes=None):
    groups = defaultdict(set)
    for row in rows:
        stop = row.get("stop")
        if stop and (not routes or stop["route"] in routes):
            groups[stop["route"]].add(stop[lang])
    if routes:
        require(set(routes) == set(groups), f"Unknown route {set(routes) - set(groups)}")
    return [{"route": route, "samples": sorted(samples)} for route, samples in groups.items()]


def plan(system, rows, *, area=None, shots=None, ids=None):
    groups = defaultdict(set)
    for key, requested in (("area", area), ("id", ids), ("shot", shots)):
        if requested:
            missing = set(requested) - {r[key] for r in rows}
            require(not missing, f"Unknown {key} {sorted(missing)}")
    for row in rows:
        if area and row["area"] not in area or ids and row["id"] not in ids:
            continue
        shot = row["shot"]
        if shot and (not shots or shot in shots):
            groups[shot].update(frame for _, frame in exposures(row))
    require(groups, "This selection contains no scripted screens. Follow the manual instructions.")
    if "TestExpeditionLoad" in groups:
        # Yard restores the chest from a successful first walk in this same group.
        # Group both takes together even for a reordered or reload-only selection.
        groups["TestExpedition"] = groups.pop("TestExpedition", set())
        groups["TestExpeditionLoad"] = groups.pop("TestExpeditionLoad")
    for shot, selected in groups.items():
        require(len(selected) <= 256, f"Split {shot} into smaller selections")
    jobs = []
    for shot, selected in groups.items():
        job = {"shot": shot, "frames": system["shots"][shot], "samples": sorted(selected)}
        if selected:
            require(0 <= min(selected) and max(selected) < job["frames"], f"Check sampled frames in {shot}")
        else:
            require(shot == "TestExpedition", f"Missing frames in {shot}")
            job["logic_only"] = True
        if shot in system.get("rehearsals", {}):
            recipe = system["rehearsals"][shot]
            job["steps"] = recipe["steps"]
            if "variants" in recipe:
                job["variant_steps"] = {key: item["steps"] for key, item in recipe["variants"].items()}
        if shot in daphne.ROUTES:
            job["native"] = daphne.native(shot)
            job["flags"] = daphne.flags(shot)
            job["screens"] = {str(n): system["daphne"][shot][str(n)] for n in job["samples"]}
        jobs.append(job)
    return jobs
