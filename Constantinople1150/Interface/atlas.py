"""Review Regia's native interface. All output stays under the ignored Work/Interface."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

from catalogue import HERE, DISTRICT, ID, LANGS, catalogue, plan, route_plan, check_baked, require, save, read, wire
import rehearsal
import steps
import map_scope


def selection(cmd):
    cmd.add_argument("--area", nargs="+", help="One or more Screens file stems")
    cmd.add_argument("--journey", help="Only screens in this guided player journey")
    cmd.add_argument("--screen", nargs="+", help="One or more stable screen IDs")
    cmd.add_argument("--shot", nargs="+", help="Only these Yard scripts")


def resolution(cmd):
    cmd.add_argument("--size", type=int, nargs=2, default=(1600, 900), metavar=("W", "H"))


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="action", required=True)
    for action in ("check", "plan"):
        c = commands.add_parser(action, help="Validate the system" if action == "check" else "List exact frames")
        c.add_argument("--json", action="store_true")
        if action == "plan":
            selection(c)
    commands.choices["check"].add_argument("--baked", nargs="?", type=Path, metavar="FOLDER",
                                         const=DISTRICT / "Saved" / "DistrictReview",
                                         help="Check both languages against local inspection route files")
    c = commands.add_parser("new", help="Copy a variant into a new independent directory")
    c.add_argument("name")
    c.add_argument("--from", dest="base", default="regia")
    c = commands.add_parser("import-style", help="Validate a reviewer's JSON and add it as a new variant")
    c.add_argument("file", type=Path)
    c = commands.add_parser("play", help="Launch a native Windows preview with a new isolated profile")
    c.add_argument("--windows", type=Path, required=True)
    c.add_argument("--variant", default="regia")
    c.add_argument("--entry", choices=["walk", "arrival", "inventory", "gallery", "valley", "expedition"], default="walk")
    c.add_argument("--lang", choices=LANGS, default="en")
    resolution(c)
    c = commands.add_parser("capture", help="Run a stamped Windows build and register its confirmed images")
    selection(c)
    resolution(c)
    c.add_argument("--windows", type=Path, required=True)
    c.add_argument("--variant", nargs="+", default=["regia"])
    c.add_argument("--lang", nargs="+", choices=LANGS, default=["en"])
    c.add_argument("--keep-going", action="store_true", help="Finish independent routes after an assertion fails")
    c.add_argument("--resume", action="store_true", help="Skip complete local shots for this exact package")
    c = commands.add_parser("walk", help="Record named district stops with the native inspector at 1600 x 900")
    c.add_argument("--windows", type=Path, required=True)
    c.add_argument("--variant", nargs="+", default=["regia"])
    c.add_argument("--lang", nargs="+", choices=LANGS, default=["en"])
    c.add_argument("--route", nargs="+", help="Only these inspection routes")
    c.add_argument("--journey", help="Only stops in this guided player journey")
    c.add_argument("--route-folder", type=Path, default=DISTRICT / "Saved" / "DistrictReview")
    c.add_argument("--keep-going", action="store_true")
    c.add_argument("--resume", action="store_true", help="Skip complete local walks for this exact package")
    c = commands.add_parser("register", help="Recheck and register an earlier successful Yard group")
    c.add_argument("group")
    c.add_argument("--yard-root", type=Path, default=rehearsal.YARD,
                   help="The Checks/Yard folder selected with Yard.ps1 -YardRoot")
    c.add_argument("--variant", required=True)
    c.add_argument("--lang", choices=LANGS, required=True)
    c.add_argument("--shot", nargs="+", required=True)
    c = commands.add_parser("build", help="Build a local offline comparison gallery")
    resolution(c)
    c.add_argument("--edition", default="Review", help="Folder name under Work/Interface")
    c.add_argument("--journey", help="Publish only this player journey and its screens in play order")
    c.add_argument("--library", type=Path, action="append", default=[],
                   help="Also read a collaborator's Work/Interface/Takes")
    c.add_argument("--peer", nargs=2, metavar=("VARIANT", "CHECKOUT"), action="append", default=[],
                   help="Read only this variant and its screenshots from another worktree")
    c.add_argument("--source", action="store_true", help="Include a portable book of this checkout's UI implementation")
    c.add_argument("--commit", help="Include only native captures of this tested revision")
    c.add_argument("--require-all", action="store_true", help="Require both languages for every selected style")
    c.add_argument("--strict", action="store_true", help="Require Regia EN and PT images for every scripted state")
    c.add_argument("--open", action="store_true", help="Open index.html when complete")
    c.add_argument("--zip", action="store_true", help="Also package the offline gallery")
    c.add_argument("--png", action="store_true", help="Keep original lossless media even with FFmpeg present")
    for name in ("check", "plan", "play", "capture", "walk", "register", "build"):
        commands.choices[name].add_argument("--map", choices=map_scope.LEVELS,
                                          help="Default to the package level or, without a package, the full district")
    return p


def peers(requests, styles):
    """Read data from other branches without importing or running their code."""
    selected = {}
    for name, root in requests:
        require(ID.fullmatch(name) and len(name) <= 32 and name != "regia" and name not in selected,
                "Choose a distinct peer variant. Keep Regia as the common reference.")
        folder = Path(root).resolve(strict=True)
        path = rehearsal.safe_path(folder, "Constantinople1150", "Interface", "Variants", name, "style.json")
        style = read(path)
        require(style["id"] == name, "Peer folder and style ID differ")
        spec = dict(style, wire=wire(style))
        require(name not in styles or styles[name] == spec, f"Two variants claim {name}. Rename one before comparing.")
        takes = rehearsal.safe_path(folder, "Work", "Interface", "Takes")
        require(takes.is_dir(), f"No captured takes for {name}. Run atlas.py capture in the other checkout.")
        selected[name] = takes
        styles[name] = spec
    return selected


def add_style(style, styles):
    """Never replace a checked-out variant or accept a supplied native payload."""
    wire(style)
    key = style["id"]
    require(key not in styles, f"The variant {key} already exists. Give the new study a different ID.")
    folder = rehearsal.safe_path(HERE / "Variants", key)
    require(folder.resolve().parent == HERE.resolve() / "Variants", "Choose a local variant directory")
    folder.mkdir()  # An existing directory, even an empty one, belongs to its author.
    save(folder / "style.json", style)
    print(f"Edit Variants/{key}/style.json and run atlas.py check.")


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        system, rows, styles = catalogue()
        if hasattr(args, "map"):
            stamp = read(args.windows / "RegiaBuild.json") if hasattr(args, "windows") else None
            args.level = map_scope.choose(args.map, stamp)
            rows = map_scope.apply(system, rows, read(HERE / "maps.json"), args.level)
            if args.action == "play" and args.level == "FirstHill":
                require(args.entry != "valley", "The valley is part of the full district package")
            if args.action == "play" and args.entry == "expedition":
                require(args.level == "FirstHill", "Expeditions require a First Hill package")
        if getattr(args, "journey", None):
            tour = next((j for j in system["journeys"] if j["id"] == args.journey), None)
            require(tour, "Choose a journey ID in journeys.json")
            by_id = {row["id"]: row for row in rows}
            rows = [by_id[step["screen"]] for step in tour["steps"]]
            if args.action == "build":
                system["journeys"] = [tour]
        if hasattr(args, "size"):
            w, h = args.size
            require(640 <= w <= 7680 and 360 <= h <= 4320, "Unsupported review size")
        if getattr(args, "resume", False):
            require(all(v in styles for v in args.variant), f"Choose from {list(styles)}")
            args.resume = rehearsal.completed(system, {k: styles[k] for k in args.variant},
                                               args.windows, tuple(getattr(args, "size", (1600, 900))))
        if args.action == "check":
            manual = [r["id"] for r in rows if not r["shot"] and not r.get("stop")]
            report = dict(schema=1, ok=True, level=args.level, screens=len(rows), scripted=len(rows) - len(manual),
                          manual=manual, families=len(system["families"]), variants=list(styles),
                          routes=len(plan(system, rows)), walks=len(system["walks"]),
                          journeys=[j["id"] for j in system.get("journeys", [])],
                          sources=len({s for r in rows for s in r["sources"]}))
            if args.baked:
                report["rehearsals"] = len(system.get("rehearsals", {}))
                report["baked"] = check_baked(args.baked, {lang: route_plan(rows, lang) for lang in LANGS})
            if args.json:
                print(json.dumps(report))
            else:
                print(f"PASS {len(rows)} screens, {report['scripted']} scripted, {len(manual)} manual, "
                      f"{len(styles)} styles and {report['sources']} linked sources")
                if args.baked:
                    print(f"PASS {report['baked']['samples']} named walk samples across both languages")
        elif args.action == "walk":
            require(all(v in styles for v in args.variant), f"Choose from {list(styles)}")
            plans = {lang: route_plan(rows, lang, args.route) for lang in args.lang}
            check_baked(args.route_folder, plans, resume=args.resume, variants=args.variant)
            for lang, jobs in plans.items():
                rehearsal.walk(jobs, args, lang, styles)
        elif args.action in ("capture", "plan"):
            jobs = [] if args.journey and not any(r["shot"] for r in rows) and not any(
                (args.area, args.shot, args.screen)) else plan(system, rows, area=args.area, shots=args.shot, ids=args.screen)
            if args.action == "capture":
                require(all(v in styles for v in args.variant), f"Choose from {list(styles)}")
                if jobs:
                    rehearsal.capture(jobs, args, styles)
                elif any(r.get("stop") for r in rows):
                    print("This journey uses named district stops. Use atlas.py walk --journey " + args.journey)
                else:
                    print("This journey has manual screens. Check the observations before assigning frames.")
            elif args.json:
                print(json.dumps(jobs))
            else:
                for job in jobs:
                    samples = "prepare home chest without rendering" if job.get("logic_only") else job["samples"]
                    flags = "  " + " ".join(job["flags"]) if job.get("flags") else ""
                    print(f"{job['shot']:16}  {job['frames']:4} ticks    {samples}{flags}")
                if args.journey:
                    for row in rows:
                        if not row["shot"] and not row.get("stop"):
                            print(f"{row['id']:16}  manual observation")
                    for lang in LANGS:
                        for job in route_plan(rows, lang):
                            print(f"{job['route']:16}  {lang:>5} walk stops   {job['samples']}")
        elif args.action == "new":
            key = args.name
            require(ID.fullmatch(key) and len(key) <= 32 and key not in styles and args.base in styles,
                    "Choose a new lower-case ID up to 32 characters and a valid base")
            style = dict(styles[args.base], id=key, title=key.replace("-", " ").title(),
                         subtitle="Design study", description="Describe the question this study will answer.")
            del style["wire"]
            add_style(style, styles)
        elif args.action == "import-style":
            file = args.file
            require(file.suffix.lower() == ".json" and file.is_file() and file.stat().st_size <= 65536,
                    "Choose a style JSON file up to 64 KiB")
            add_style(read(file), styles)
        elif args.action == "register":
            require(args.variant in styles, "Unknown style")
            for shot in args.shot:
                require(shot in system["shots"], f"Unknown shot {shot}")
                count = rehearsal.record(args.group, shot, styles[args.variant], args.lang,
                                         yard=args.yard_root,
                                         recipe=steps.for_style(system.get("rehearsals", {}).get(shot), args.variant),
                                         level=args.level,
                                         screens=system.get("daphne", {}).get(shot))
                print(f"Verified {count} images from {shot}")
        elif args.action == "play":
            require(args.variant in styles, "Unknown style")
            rehearsal.play(args, styles)
        elif args.action == "build":
            from publish import build
            require(not args.commit or re.fullmatch("[a-f0-9]{7,40}", args.commit), "Use a Git revision")
            args.peer_takes = peers(args.peer, styles)
            build(args, system, rows, styles)
        return 0
    except (KeyError, OSError, ValueError, TypeError, RecursionError) as exc:
        if getattr(args, "json", False):
            print(json.dumps({"schema": 1, "ok": False, "error": str(exc)}))
        else:
            print(f"Interface check failed. {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
