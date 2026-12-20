"""Read the original district guide sheets and the development menu offline.

No Unreal import, generator execution, batch evaluation or asset copying.
Each portable art/<id>.png points back to its District-relative source sheet.
"""
from __future__ import annotations

import ast
import hashlib
from pathlib import Path
import re
import struct
import zlib


GUIDE = "Tools/guide.py"
CRYPT = "Tools/grove_map.py"
HILL = "Tools/campaign_guide.py"
MENU = "Tools/ChapterMenu.cmd"

# guide.py also calls galata_guide.sheets and places.pages. install.py imports
# these files as /Game/Guide/<stem>. Keep the known stems when LFS is absent.
PAIRS = {
    "Arrival": ("Arrival controls", "Introduces walking, the map, help and language selection."),
    "Galata": ("Galata views", "Compares the two skylines and shows how to operate the harbour chain."),
    "Keys": ("Explore the city", "Lists movement, travel, interaction and camera controls."),
    "Options": ("Walk settings", "Labels the seven settings and the controls for changing them."),
    "Place": ("Full city · place names", "Shows the title of each area as the visitor enters it."),
    "Plan": ("Full city · district map", "Pairs the numbered destinations with the walking routes."),
    "Read": ("Reading panels", "Presents the guide text for points of interest in the district."),
    "Sources": ("Sources and reconstruction", "Explains the evidence and interpretation behind the mosaics."),
}
SHARED = {
    "Actions": ("Interaction prompts", "Groups 14 bakery and reading prompts by input device and language."),
    "AreaShade": ("Area title backdrop", "Shades the view behind a place name."),
    "Messages": ("Save and settings notices", "Pairs English and Portuguese notices for saved views and settings."),
    "Neighbourhood": ("Full city · local map", "Supplies the street plan around the visitor for the corner map."),
    "SettingsValues": ("Setting values", "Supplies the numbers for each position in the settings menu."),
    "Visitor": ("Map marker", "Marks the visitor’s location and facing direction."),
}
HILL_PAIRS = {
    "FHPlace": ("First Hill · place names", "Lists the place titles available inside the First Hill boundary."),
    "FHPlan": ("First Hill · district map", "Marks the routes to Mangana Grove and the Hippodrome in the smaller district."),
}


def _read(district: Path, relative: str) -> bytes:
    path = district / relative
    try:
        if not path.resolve().is_relative_to(district.resolve()):
            return b""
        data = path.read_bytes()
    except (OSError, RuntimeError):
        return b""
    if data.startswith(b"version https://git-lfs.github.com/spec/v1"):
        return b""
    return data


def _dimensions(data: bytes) -> tuple[int, int] | None:
    """Check the PNG envelope and header without decompressing the artwork."""
    if not data.startswith(b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR") or len(data) < 45:
        return None
    if not data.endswith(b"\0\0\0\0IEND\xaeB\x60\x82"):
        return None
    if zlib.crc32(data[12:29]) != int.from_bytes(data[29:33], "big"):
        return None
    width, height = struct.unpack_from(">II", data, 16)
    return (width, height) if width and height else None


def _message_slices(source: bytes, width: int, height: int) -> list[dict]:
    """Read the literal pairs in captions() without importing its dependencies."""
    try:
        tree = ast.parse(source)
        fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "captions")
        values = next(n.value for n in fn.body if isinstance(n, ast.Assign)
                      and any(isinstance(t, ast.Name) and t.id == "hints" for t in n.targets))
        pairs = ast.literal_eval(values)
    except (StopIteration, SyntaxError, ValueError, TypeError):
        return []
    if not isinstance(pairs, (list, tuple)) or len(pairs) * 2 * 76 != height:
        return []
    slices = []
    for pair in pairs:
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            return []
        for lang, text in zip(("en", "pt-BR"), pair):
            if not isinstance(text, str) or not text.isprintable() or "\\" in text or "/" in text:
                return []
            row = len(slices)
            slices.append(dict(row=row, lang=lang, text=text, x=0, y=row * 76, width=width, height=76))
    return slices


def _paired(pairs, owner):
    for name, (title, purpose) in pairs.items():
        for suffix, lang in (("EN", "en"), ("PT", "pt-BR")):
            yield name + suffix, title, purpose, lang, owner


def _sheets(district: Path):
    for name, (title, purpose) in SHARED.items():
        yield name, title, purpose, "both", GUIDE
    yield from _paired(PAIRS, GUIDE)
    # A source checkout can lack generated PNGs. Use the recipes to distinguish
    # a pending bake from stale outputs left over after switching branches.
    hill = bool(_read(district, HILL))
    if hill or _read(district, CRYPT):
        yield ("CryptPlan", "Mangana crypt · floor plan",
               "Traces the lower floor and stairs. The turquoise arrow points back to the street.", "both", CRYPT)
    if hill:
        yield ("FHNeighbourhood", "First Hill · local map",
               "Supplies the corner map inside the First Hill boundary.", "both", HILL)
        yield from _paired(HILL_PAIRS, HILL)


def _menu_lines(lines: list[str]) -> tuple[list[str], str, list[str]]:
    # Stop before the diagnostic and error branches. Never expand variables,
    # display command lines or expose the directory selected for a profile.
    visible = []
    for i, raw in enumerate(lines):
        line = raw.lstrip()
        choice = re.fullmatch(r'choice\s+/C\s+([A-Z0-9]+)\s+/N\s+/M\s+"([ A-Z0-9.-]+)"', line, re.I)
        if choice:
            visible.append(choice[2].rstrip())
            return visible, choice[1], lines[i + 1:]
        if line.lower() == "echo.":
            visible.append("")
        elif line.lower().startswith("echo ") and re.fullmatch(r"[\w .,'()-]+(?: / [\w .,'()-]+)?", line[5:]):
            visible.append(line[5:].rstrip())
    return [], "", []


def _mode_rules(lines: list[str]) -> dict[int, dict[str, str]]:
    # The menu uses direct assignments and a parenthesised preview branch.
    rules = {0: {}}
    block = 0
    for raw in lines:
        line = raw.strip()
        if line.lower().startswith(("if /i ", "start ")):
            break
        if line == ")":
            block = 0
            continue
        mode = block
        branch = re.fullmatch(r'if\s+"%MODE%"=="([1-9][0-9]*)"\s+(.+)', line, re.I)
        if branch:
            mode, line = int(branch[1]), branch[2]
            if line == "(":
                block = mode
                continue
        setting = re.fullmatch(r'set\s+"(SLOT|FLAGS)=(.*)"', line, re.I)
        if setting:
            rules.setdefault(mode, {})[setting[1].upper()] = setting[2]
    return rules


def _launcher(data: bytes) -> dict:
    visible, keys, body = _menu_lines(data.decode("utf-8-sig", errors="replace").splitlines())
    menu = dict(owner=MENU, lines=visible, entries=[], missing=[])
    if not keys:
        menu["missing"].append(MENU)
        return menu
    rules = _mode_rules(body)
    for i, key in enumerate(keys, 1):
        if key.upper() == "Q":
            continue
        mode = {**rules[0], **rules.get(i, {})}
        slot, flags = mode.get("SLOT", ""), mode.get("FLAGS", "").split()
        if (i not in rules or not re.fullmatch(r"[A-Za-z0-9_-]+", slot)
                or any(not re.fullmatch(r"-[A-Za-z][A-Za-z0-9]*", flag) for flag in flags)):
            menu["missing"].append(f"{MENU}#{key}")
            continue
        menu["entries"].append(dict(key=key, slot=slot, flags=flags))
    return menu


def load(district: Path) -> dict:
    """Return portable page records and the external launcher's visible menu."""
    pages, missing = [], []
    for name, title, purpose, lang, owner in sorted(_sheets(district)):
        folder = "Checks/Campaign/Guide" if owner == HILL else "Art/Guide"
        source = f"{folder}/{name}.png"
        data = _read(district, source)
        size = _dimensions(data)
        if not size:
            missing.append(source)
            continue
        page = dict(id=name, title=title, purpose=purpose, owner=owner, lang=lang, source=source,
                    width=size[0], height=size[1], sha256=hashlib.sha256(data).hexdigest(),
                    file=f"art/{name}.png")
        if name == "Messages":
            page["slices"] = _message_slices(_read(district, GUIDE), *size)
        pages.append(page)
    return dict(schema=1, pages=pages, missing=missing, launcher=_launcher(_read(district, MENU)))
