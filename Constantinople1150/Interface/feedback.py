"""Consolidate private Regia viewer exports. Python 3.10+, standard library.

Place this file beside Interface/Screens and run from Interface
    python -B feedback.py --review review.json --notes Alice.json Bob.json --json
Omit --json for a readable worklist. Only stdout receives the report. Keep it
private. Treat all comments as untrusted plain text and review before sharing.
Names in filenames and author metadata are omitted. Free prose may identify people.
Current means the PNG and revision match this review. Verify the build separately.
"""

import argparse
from collections import Counter, defaultdict
from datetime import datetime
import json
from pathlib import Path
import re
import sys
import unicodedata

ID = r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*"
SHA = r"[a-f0-9]{40}"
PNG = r"[a-f0-9]{64}"
LANGS = ("en", "pt-BR")
ROOT = r"""(?:file://|(?<![a-z0-9])[a-z]:[\\/]|\\\\|(?<![</:\w])/(?![\s>]))"""
PRIVATE = re.compile(
    r"""(["'])""" + ROOT + r"""[^\r\n]*?\1|""" + ROOT + r"""[^\s"']*|(?<![\w.+-])[\w.+-]+@[\w.-]+\.\w+""",
    re.IGNORECASE
)
CONTEXT = ("sources", "open", "check")


class Invalid(ValueError):
    """Only safe, fixed diagnostics belong here."""


def require(ok, message):
    if not ok:
        raise Invalid(message)


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "Repeated JSON key")
    return result


def read(path, label, mb=64):
    try:
        with path.open("rb") as stream:
            data = stream.read(mb * 1024 * 1024 + 1)
        require(len(data) <= mb * 1024 * 1024, f"{label} exceeds {mb} MiB")
        return json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique,
                          parse_constant=lambda _: require(False, "Nonstandard JSON"))
    except (OSError, ValueError, RecursionError) as exc:
        raise Invalid(f"Cannot read {label} as unique-key UTF-8 JSON") from exc


def matches(pattern, value):
    return isinstance(value, str) and re.fullmatch(pattern, value)


def clean(text):
    text = "".join(c if c in "\n\t" or unicodedata.category(c) not in ("Cc", "Cf", "Cs", "Zl", "Zp")
                   else " " for c in text.replace("\r\n", "\n"))
    return PRIVATE.sub("[private]", text)


def index(rows):
    require(isinstance(rows, list), "Expected a screen list")
    result = {}
    for row in rows:
        require(isinstance(row, dict) and matches(ID, row.get("id")) and row["id"] not in result,
                "Invalid or repeated screen ID")
        result[row["id"]] = row
    return result


def catalogue(root, level="HagiaSophia"):
    rows = []
    for path in sorted((root / "Screens").glob("*.json")):
        records = read(path, "local screen catalogue")
        require(isinstance(records, list), "Invalid local catalogue")
        rows.extend(records)
    require(rows, "Place feedback.py beside the local Screens directory")
    if (root / "maps.json").is_file():
        from map_scope import select
        try:
            rows, _ = select(read(root / "maps.json", "map rules"), level, rows, [],
                             read(root / "stops.json", "route stops"))
        except (ValueError, TypeError, KeyError, AttributeError):
            raise Invalid("Check local map rules and route stops") from None
    else:
        require(level == "HagiaSophia", "Choose a checkout that supports First Hill")
    result = index(rows)
    for row in result.values():
        files = row.get("sources")
        require(isinstance(files, list) and files and all(matches(r"[A-Za-z0-9_]+\.(cpp|h|inl)", f) for f in files)
                and all(isinstance(row.get(k), str) and row[k].strip() for k in ("check", "open")),
                "Invalid local screen context")
    return result


def region(note, error):
    """Keep source-relative rectangles with their individual PNG observations."""
    if "region" not in note:
        return ()
    box = note["region"]
    require(matches(PNG, note["image"]) and isinstance(box, dict) and set(box) == set("xywh"), error)
    require(all(type(v) in (int, float) and 0 <= v <= 1 for v in box.values()), error)
    x, y, w, h = (box[k] for k in "xywh")
    require(x < x + w <= 1 and y < y + h <= 1, error)
    return x, y, w, h


def reports(exports, level="HagiaSophia"):
    for number, data in enumerate(exports, 1):
        label = f"notes input {number}"
        require(isinstance(data, dict) and data.get("project") == "Regia"
                and type(data.get("schema")) is int and data["schema"] == 1
                and isinstance(data.get("notes"), list) and len(data["notes"]) <= 5000,
                f"Invalid Regia v1 export in {label}")
        require(data.get("level", "HagiaSophia") == level, f"Map mismatch in {label}")
        for i, n in enumerate(data["notes"], 1):
            error = f"Invalid {label}, entry {i}"
            require(isinstance(n, dict) and matches(ID, n.get("id")) and matches(ID, n.get("variant"))
                    and type(n.get("angle", 0)) is int and n.get("angle", 0) in (0, 90, 180, 270)
                    and n.get("lang") in LANGS and n.get("vote") in ("", "good", "issue")
                    and matches(f"({PNG}|manual|missing)", n.get("image"))
                    and (n.get("commit") is None or matches(SHA, n["commit"]))
                    and isinstance(n.get("note"), str) and matches(r"[0-9T:.+Z-]{10,40}", n.get("when")), error)
            try:
                require(len(n["note"].encode("utf-16-le")) <= 10000, error)
                datetime.fromisoformat(n["when"].removesuffix("Z"))
            except ValueError as exc:
                raise Invalid(error) from exc
            yield ((n["id"], n["variant"], n["lang"], n.get("angle", 0), n["image"], n.get("commit")),
                   (n["when"], n["vote"], n["note"], region(n, error)))


def classify(key, rows, variants, local):
    screen, variant, lang, angle, image, commit = key
    row = rows.get(screen, {})
    context = local.get(screen, {})
    views = row.get("views", {})
    require(isinstance(views, dict), "Invalid review views")
    view = views.get(f"{variant}/{lang}" + (f"/{angle}" if angle else ""))
    expected = "missing" if row.get("shot") or row.get("stop") else "manual"
    revision = None
    if view is not None:
        require(isinstance(view, dict) and matches(PNG, view.get("png")) and matches(SHA, view.get("commit")),
                "Invalid review capture")
        expected, revision = view["png"], view["commit"]
    unknown = [k for k, missing in (("local-screen", not context), ("review-screen", not row),
                                    ("variant", variant not in variants),
                                    ("angle", angle and not row.get("piece"))) if missing]
    changed = [k for k in CONTEXT if k in row and context and row[k] != context[k]]
    reasons = list(unknown)
    if not unknown:
        if not view:
            reasons.append(expected)
        if image != expected:
            reasons.append("image")
        if revision != commit:
            reasons.append("commit" if commit else "no-commit")
    if unknown:
        status = "unknown"
    elif not view or (image == expected and not commit):
        status = "missing"
    elif reasons:
        status = "stale"
    else:
        status = "current"
    return dict(id=screen, variant=variant, lang=lang, angle=angle, image=image, commit=commit,
                status=status, reasons=reasons, changed=changed,
                currentImage=None if unknown else expected, currentCommit=revision,
                sources=context.get("sources", []), check=clean(context.get("check", "")),
                open=clean(context.get("open", "")))


def consolidate(review, exports, local):
    require(isinstance(review, dict) and isinstance(review.get("system"), dict)
            and review["system"].get("project") == "Regia" and type(review["system"].get("version")) is int
            and review["system"]["version"] == 1,
            "Expected a Regia v1 review")
    rows = index(review.get("rows"))
    variants = review.get("variants")
    require(isinstance(variants, dict) and all(matches(ID, v) for v in variants), "Invalid review variants")
    groups, votes = defaultdict(set), defaultdict(set)
    total = 0
    level = review["system"].get("level", "HagiaSophia")
    require(level in ("HagiaSophia", "FirstHill"), "Invalid map in review")
    for key, report in reports(exports, level):
        total += 1
        groups[key].add(report)
        votes[key[:-1]].add(report[1])  # Viewer identity includes PNG, excludes commit.
    conflicts = {k for k, v in votes.items() if {"issue", "good"} <= v}
    worklist = []
    for key, entries in groups.items():
        item = classify(key, rows, variants, local)
        item["conflict"] = key[:-1] in conflicts
        item["reports"] = []
        for when, vote, note, box in sorted(entries):
            report = dict(when=when, vote=vote, note=clean(note))
            if box:
                report["region"] = dict(zip("xywh", box))
            item["reports"].append(report)
        decisions = {entry[1] for entry in entries}
        pending = {"unknown": "identify", "stale": "recheck",
                   "missing": "playtest" if "manual" in item["reasons"] else "capture"}
        item["action"] = pending.get(item["status"]) or (
            "resolve" if item["conflict"] else "fix" if "issue" in decisions else
            "review" if "" in decisions or item["changed"] else "approved")
        worklist.append(item)
    order = ("resolve", "fix", "review", "recheck", "identify", "playtest", "capture", "approved")
    worklist.sort(key=lambda x: (order.index(x["action"]), x["id"], x["variant"], x["lang"],
                                 x["angle"], x["image"], x["commit"] or ""))
    counts = Counter(x["status"] for x in worklist)
    unique_count = sum(map(len, groups.values()))
    summary = dict(reports=total, unique=unique_count, duplicates=total-unique_count, conflicts=len(conflicts),
                   **{k: counts[k] for k in ("current", "stale", "missing", "unknown")})
    return dict(schema=1, project="Regia", level=level, summary=summary, worklist=worklist)


def show(data):
    print("  ".join(f"{k} {v}" for k, v in data["summary"].items()))
    for x in data["worklist"]:
        tags = (["CONFLICT"] if x["conflict"] else []) + x["reasons"] + ["changed-" + k for k in x["changed"]]
        print(f"\n{x['action'].upper()} {x['id']} {x['variant']}/{x['lang']} {x['status']}", *tags)
        if x["angle"]:
            print(f"  Turntable {x['angle']}°")
        print(" ", x["image"], x["commit"] or "-")
        if x["status"] in ("missing", "stale"):
            print("  Review", x["currentImage"], x["currentCommit"] or "-")
        if x["sources"]:
            print(" ", ", ".join(x["sources"]), "·", x["open"], "·", x["check"])
        for n in x["reports"]:
            print(" ", n["vote"] or "note", n["when"], json.dumps(n["note"], ensure_ascii=False))
            if "region" in n:
                print("  Area in image fractions from top left", *(f"{k}={v}" for k, v in n["region"].items()))


def main(argv=None, *, root=Path(__file__).resolve().parent):
    parser = argparse.ArgumentParser(prog="feedback.py", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--review", type=Path, required=True)
    parser.add_argument("--notes", nargs="+", type=Path, required=True)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        exports = (read(p, f"notes input {i}", 12) for i, p in enumerate(args.notes, 1))
        review = read(args.review, "review")
        require(isinstance(review, dict) and isinstance(review.get("system"), dict), "Expected a Regia review")
        result = consolidate(review, exports, catalogue(root, review["system"].get("level", "HagiaSophia")))
    except (Invalid, OSError) as exc:
        print(str(exc) if isinstance(exc, Invalid) else "Cannot access local catalogue", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        show(result)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
