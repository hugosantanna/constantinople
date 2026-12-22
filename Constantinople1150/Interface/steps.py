"""Compile bounded, observable controller itineraries from Rehearsals/*.json."""
from __future__ import annotations

import hashlib
import re

from catalogue import ID, require, read, text_fields

PREFIX = "Steps-"


def vocabulary(text):
    keys = re.search(r"const FKey Allowed\[\]\s*=\s*\{([^}]+)\}", text)
    states = re.findall(r'States\.Add\(TEXT\("([a-z][-a-z.0-9]+)"\)', text)
    require(keys and states and len(states) == len(set(states)), "Check the native rehearsal vocabulary")
    # Underscores delimit events, including in the native TestSteps parser.
    return {key.replace("_", "") for key in re.findall(r"EKeys::(\w+)", keys[1])}, set(states)


def encode(recipe, allowed, predicates):
    require(isinstance(recipe, dict) and set(recipe) == {"id", "title", "frames", "keys", "checks", "screens"},
            "Expected id, title, frames, keys, checks and screens in a rehearsal")
    text_fields(recipe, ("id", "title"), "rehearsal")
    key, frames, presses, checks = (recipe[k] for k in ("id", "frames", "keys", "checks"))
    require(ID.fullmatch(key) and len(key) <= 32, "Use a short lower-case rehearsal ID")
    require(type(frames) is int and 1 <= frames <= 3600, f"Check {key} length")
    require(isinstance(presses, list) and 1 <= len(presses) <= 192, f"Check {key} input count")
    require(isinstance(checks, list) and 1 <= len(checks) <= 64, f"Check {key} observation count")
    last = -1
    ends = {}
    for press in presses:
        require(isinstance(press, list) and len(press) == 3, f"Bad key in {key}")
        start, button, duration = press
        require(type(start) is int and type(duration) is int and isinstance(button, str)
                and button in allowed and start >= max(0, last) and start > ends.get(button, -1)
                and duration >= 1 and start + duration < frames, f"Check timing or unsupported key {press} in {key}")
        if button == "F12":
            require(button not in ends and duration == 1, "One optional in-game photo per rehearsal")
        last = start
        ends[button] = start + duration
    last = -1
    seen = set()
    for check in checks:
        require(isinstance(check, list) and len(check) == 2, f"Bad observation in {key}")
        at, state = check
        require(type(at) is int and max(0, last) <= at < frames and isinstance(state, str)
                and state in predicates and (at, state) not in seen, f"Unknown or repeated observation {check} in {key}")
        require(not any(a <= at <= a+n for a, _, n in presses),
                f"Observe {key} at {at} after all keys have been released")
        seen.add((at, state))
        last = at
    selected = recipe["screens"]
    require(isinstance(selected, dict) and selected and all(type(frame) is int and frame in {t for t, _ in checks}
            for frame in selected.values()), f"Every selected screen in {key} needs a native observation")

    def rows(items):
        return "_".join(".".join(map(str, row)) for row in items)

    code = f"{frames}@{rows(presses)}@{rows(checks)}"
    require(len(code) <= 3800, f"Split the {key} rehearsal into shorter scenes")
    return code


def identity(code):
    return hashlib.sha256(code.encode("ascii")).hexdigest()


def for_style(recipe, variant):
    """A changed layout can need different keys to reach the same observation."""
    return recipe.get("variants", {}).get(variant, recipe) if recipe else None


def inputs(data, changes, allowed, predicates):
    """Permit only substitutions or omissions of the named existing presses."""
    keys = list(data["keys"])
    require(isinstance(changes, list) and changes, "Expected a list of rehearsal key changes")
    touched = set()
    for edit in changes:
        require(isinstance(edit, list) and len(edit) == 3, "Expected tick, original key and new key")
        tick, old, new = edit
        require(type(tick) is int and isinstance(old, str) and (new is None or isinstance(new, str))
                and (tick, old) not in touched, "Invalid or repeated key change")
        touched.add((tick, old))
        index = next((i for i, row in enumerate(data["keys"]) if row[:2] == [tick, old]), None)
        require(index is not None, f"Recheck {data['id']} at {tick}. The original press changed.")
        keys[index] = None if new is None else [tick, new, keys[index][2]]
    return encode(dict(data, keys=[k for k in keys if k]), allowed, predicates)


def attach(folder, source, system, rows):
    paths = sorted(folder.glob("*.json"))
    system["rehearsals"] = {}
    if not paths:
        return
    allowed, predicates = vocabulary((source / "InterfaceSteps.cpp").read_text("utf-8"))
    ids = {row["id"]: row for row in rows}
    layouts = {}
    variants = folder.parent / "Variants"
    for layout in sorted(variants.glob("*/rehearsals.json")):
        key = layout.parent.name
        require(ID.fullmatch(key) and layout.resolve().parent == variants.resolve() / key
                and (layout.parent / "style.json").is_file(), "Use the variant's own rehearsal inputs")
        changes = read(layout)
        require(isinstance(changes, dict) and changes and set(changes) <= {path.stem for path in paths},
                f"Unknown or missing rehearsal for {key}")
        layouts[key] = changes
    for path in paths:
        require(path.resolve().parent == folder.resolve(), "Rehearsal outside Rehearsals")
        data = read(path)
        code = encode(data, allowed, predicates)
        shot = PREFIX + data["id"]
        require(data["id"] == path.stem and shot not in system["shots"] and shot not in system["walks"],
                f"Conflicting rehearsal ID in {path.name}")
        system["shots"][shot] = data["frames"]
        recipe = dict(title=data["title"], steps=code, checks=data["checks"], sha256=identity(code))
        for variant, changes in layouts.items():
            if data["id"] in changes:
                alternate = inputs(data, changes[data["id"]], allowed, predicates)
                recipe.setdefault("variants", {})[variant] = dict(
                    steps=alternate, sha256=identity(alternate), checks=data["checks"])
        system["rehearsals"][shot] = recipe
        for name, frame in data["screens"].items():
            row = ids.get(name)
            require(row and not row["shot"] and not row.get("stop"), f"Unknown or already assigned screen {name}")
            row.update(shot=shot, frame=frame, rehearsal=data["id"])
