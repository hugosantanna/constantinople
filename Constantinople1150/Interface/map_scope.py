"""One screen vocabulary for the two playable maps. Never mix their evidence."""
from __future__ import annotations

from catalogue import require, check_journeys

LEVELS = {"district": "HagiaSophia", "first-hill": "FirstHill"}
NAMES = {"HagiaSophia": "Full city", "FirstHill": "First Hill"}
FIELDS = {"title", "pt", "purpose", "open", "check"}
PREFIX = "UI map v1 "


def level(data):
    # Pre-First Hill receipts only supported the full district.
    value = data.get("level", "HagiaSophia")
    require(isinstance(value, str) and value in NAMES, "Unknown Regia map")
    return value


def match(stamp, lines, expected=None):
    """Validate the native entry separately from the package and requested map."""
    actual = level(stamp)
    if expected is not None:
        require(actual == expected, "The captured map does not match the selected package")
    entries = [s for s in lines if s.lower().startswith("ui map")]
    require(entries == [PREFIX + actual] or ("level" not in stamp and not entries),
            "Missing, conflicting or wrong native map confirmation")
    return actual


def choose(requested, stamp=None):
    if stamp is None:
        return LEVELS[requested or "district"]
    current = level(stamp)
    if requested:
        require(LEVELS[requested] == current, "Select the same map as the packaged build")
    return current


def select(policy, current, rows, tours, stops, *, verify=False):
    """Apply metadata after validation of the original, shared screen catalogue."""
    require(current in NAMES, "Select a supported native level")
    require(isinstance(policy, dict), "Missing map catalogue")
    expected = {name + "_only_" + field for name in ("hill", "district")
                for field in ("ids", "routes", "shots", "journeys")}
    require(set(policy) == expected | {"hill_overrides"}, "Unexpected map catalogue field")
    hill = current == "FirstHill"
    keys = {r["id"] for r in rows}
    hidden = "district" if hill else "hill"
    for field in ("ids", "routes", "shots", "journeys"):
        for prefix in ("district", "hill"):
            name = prefix + "_only_" + field
            values = policy.get(name)
            require(isinstance(values, list) and all(isinstance(v, str) and v for v in values)
                    and len(set(values)) == len(values), f"Check {name}")
        require(not set(policy["district_only_" + field]) & set(policy["hill_only_" + field]),
                f"Conflicting map rules for {field}")

    overrides = policy.get("hill_overrides")
    require(isinstance(overrides, dict) and all(isinstance(info, dict) and info
            and set(info) <= FIELDS and all(isinstance(v, str) and v.strip() for v in info.values())
            for info in overrides.values()), "Map overrides can only change visible instructions")
    if verify:
        for field, supported in (("ids", keys), ("shots", {r["shot"] for r in rows}),
                                 ("routes", {s["route"] for s in stops.values()}),
                                 ("journeys", {j["id"] for j in tours})):
            for prefix in ("district", "hill"):
                extra = set(policy[prefix + "_only_" + field]) - supported
                require(not extra, f"Unknown {prefix} {field} {sorted(extra)}")
        require(set(overrides) <= keys, "Unknown First Hill text override")

    def visible(row):
        return (row["id"] not in policy[hidden + "_only_ids"]
                and row["shot"] not in policy[hidden + "_only_shots"]
                and stops.get(row["id"], {}).get("route") not in policy[hidden + "_only_routes"])

    visible_rows = [dict(r, **(overrides.get(r["id"], {}) if hill else {})) for r in rows if visible(r)]
    ids = {r["id"] for r in visible_rows}
    if hill:
        for row in visible_rows:
            if row["id"] in overrides:
                row["map_fields"] = sorted(overrides[row["id"]])
        if verify:
            require(set(overrides) <= ids, "Override references a hidden district screen")
        require(all(row["shot"] != "TestCampaign" or row["frame"] < 1890 for row in visible_rows),
                "The First Hill campaign ends at frame 1889")
    visible_tours = [j for j in tours if j["id"] not in policy[hidden + "_only_journeys"]]
    if tours:
        check_journeys(visible_tours, ids)
    return visible_rows, visible_tours


def apply(system, rows, policy, current):
    stops = {r["id"]: r["stop"] for r in rows if "stop" in r}
    cards, tours = select(policy, current, rows, system["journeys"], stops, verify=True)
    if current == "FirstHill" and "TestCampaign" in system["shots"]:
        system["shots"]["TestCampaign"] = 1890
    used = {r["shot"] for r in cards if r["shot"]}
    for key in ("shots", "rehearsals", "daphne"):
        if key in system:
            system[key] = {k: v for k, v in system[key].items() if k in used}
    system["level"] = current
    system["map_title"] = NAMES[current]
    system["journeys"] = tours
    system["walks"] = sorted({r["stop"]["route"] for r in cards if "stop" in r})
    system["families"] = [f for f in system["families"] if any(c["area"] == f["id"] for c in cards)]
    local = system.pop("first_hill", None)
    if current == "FirstHill" and local:
        system["families"] = [dict(f, **local["story"]) if f["id"] == "story" else f
                              for f in system["families"]]
        system["fixtures"]["TestWarnings"] = local["warnings"]
    if "fixtures" in system:
        system["fixtures"] = {k: v for k, v in system["fixtures"].items() if k in used}
    return cards
