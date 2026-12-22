"""Drive the existing Unreal runner. Never operate the user's editor or save slot."""
from __future__ import annotations

from datetime import datetime, timezone
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import uuid

from catalogue import DISTRICT, TOOLS, WORK, LANGS, digest, read, require, save
import daphne
import steps
import map_scope

YARD = DISTRICT / "Checks" / "Yard"
TAKES = WORK / "Takes"
SAFE = re.compile(r"[A-Za-z0-9_-]{1,64}")
SHA = re.compile("[0-9a-f]{64}")


def safe_path(folder, *parts):
    base = folder.resolve()
    child = folder.joinpath(*parts)
    require(child.resolve().is_relative_to(base), "A path escaped the review directory")
    return child


def safe_name(name):
    require(isinstance(name, str) and SAFE.fullmatch(name), f"Invalid take name {name}")
    return name


def label(variant, lang):
    now = datetime.now(timezone.utc).strftime("%m%d%H%M%S")
    return f"UI_{variant}_{lang[:2]}_{now}_{uuid.uuid4().hex[:5]}"


def shell():
    ps = shutil.which("pwsh") or shutil.which("powershell.exe")
    require(ps, "PowerShell is required for Windows captures")
    return ps


def pack(windows):
    base = windows.resolve(strict=True)
    shipping = base / "Regia/Binaries/Win64/Regia-Win64-Shipping.exe"
    require((base / "Regia.exe").is_file() and shipping.is_file(), "Choose a packaged Regia Windows folder")
    return shipping


def command(job, windows, group, style, lang, size, *, level="HagiaSophia"):
    virtual = safe_name(job["shot"])
    shot = "TestSteps" if job.get("steps") else daphne.native(virtual)
    args = [shell(), "-NoProfile", "-NonInteractive", "-File", str(TOOLS / "Yard.ps1"),
            "-Windows", str(windows.resolve()), "-Group", safe_name(group), "-Shot", shot,
            "-Frames", str(job["frames"]),
            "-Style", style["wire"], "-Width", str(size[0]), "-Height", str(size[1])]
    require(lang in LANGS, "Use en or pt-BR")
    if virtual in daphne.ROUTES:
        require(level == "FirstHill" and shot == "TestExpedition" and job["samples"],
                "Use the First Hill palace route with selected frames")
        args.extend(daphne.flags(virtual))
    if job.get("logic_only"):
        require(virtual == "TestExpedition" and level == "FirstHill" and not job["samples"],
                "Only an expedition setup can run without images")
        args.append("-LogicOnly")
    else:
        args.extend(("-Samples", "_".join(map(str, job["samples"]))))
    if level == "FirstHill":
        args.append("-FirstHill")
    if lang == "pt-BR":
        args.append("-Portuguese")
    if job.get("steps"):
        args.extend(("-Steps", job["steps"]))
    return args


def png_size(file):
    with file.open("rb") as stream:
        header = stream.read(24)
        stream.seek(-12, os.SEEK_END)
        end = stream.read()
    require(header[:8] == b"\x89PNG\r\n\x1a\n" and header[12:16] == b"IHDR"
            and end == b"\x00\x00\x00\x00IEND\xaeB\x60\x82", f"Incomplete screenshot {file.name}")
    return struct.unpack(">II", header[16:24])


def inspect(group, shot, style, lang, yard=YARD, *, expected=None, recipe=None, level=None):
    """Trust only the freshly verified packaged take, never a matching filename."""
    virtual = safe_name(shot)
    require(bool(recipe) == virtual.startswith(steps.PREFIX), "Identify the exact rehearsal for this take")
    shot = "TestSteps" if recipe else daphne.native(virtual)
    base = safe_path(yard, safe_name(group), safe_name(shot))
    run = read(safe_path(base, "run.json"))
    stamp, req, evidence = run["build"], run["request"], run["evidence"]
    require(run["schema"] == 1 and run["status"] == "passed" and run["exit_code"] == 0
            and run["renderer"] == "offscreen" and run["target"] in ("packaged", "launcher")
            and run["shot"] == shot and run["group"] == group and run["language"] == lang
            and not any(req.get(key) for key in ("logic_only", "system_font", "clean", "night", "meet_at_well"))
            and req["view"] == "Player" and req["style"] == style["wire"]
            and stamp["stamp"] == "verified" and re.fullmatch("[0-9a-f]{40}", stamp["git_commit"])
            and SHA.fullmatch(stamp["shipping_sha256"]), f"Unverified or mismatched package/route for {shot}")
    result = safe_path(base, "Saved", "DistrictReview", "Yard", group, shot, "result.txt")
    require(digest(result) == evidence["result_sha256"] and not evidence["failed_lines"],
            f"Changed or failed {shot} result")
    lines = result.read_text("utf-8-sig").splitlines()
    actual = map_scope.match(stamp, lines, level)
    samples = req["samples"]
    require([x for x in lines if x.startswith("complete=")] == ["complete=1"]
            and [x for x in lines if x.startswith("UI style ")] == ["UI style v1 " + req["style"]]
            and [x for x in lines if x.startswith("UI samples ")] == ["UI samples v1 " + samples]
            and not any(line.startswith("FAILED") for line in lines),
            f"Missing native confirmations in {shot}")
    require(re.fullmatch(r"[0-9]{1,4}(_[0-9]{1,4}){0,255}", samples), f"Bad sample list for {shot}")
    frames = [int(index) for index in samples.split("_")]
    require(sorted(set(frames)) == frames and len(frames) == evidence["images_checked"]
            and frames[-1] < req["frames"], f"Image count or range differs in {shot}")
    size = req["width"], req["height"]
    if expected is not None:
        require(frames == expected["samples"] and list(size) == list(expected["size"])
                and stamp["git_commit"] == expected["commit"] and stamp["shipping_sha256"] == expected["binary"],
                f"Requested frames, resolution or build changed during {shot}")
    hashes = evidence.get("image_sha256")
    if virtual in daphne.ROUTES:
        require(actual == "FirstHill" and hashes, f"Missing First Hill image receipts for {virtual}")
        palace = daphne.verify(virtual, req, lines)
    elif shot in ("TestExpedition", "TestExpeditionLoad"):
        require(not any(req.get(k) for k in ("daphne_seed", "daphne_risk", "daphne_retreat", "expedition_walk"))
                and not any(s.startswith("daphne seed=") for s in lines),
                "Keep the Bell Vault shortcut separate from other expedition routes")
    if recipe:
        probes = [f"PASS rehearsal frame={at} {state}" for at, state in recipe["checks"]]
        require(hashes and req["steps"] == recipe["steps"]
                and req["frames"] == int(recipe["steps"].split("@", 1)[0])
                and [x for x in lines if x.startswith("UI rehearsal ")] == ["UI rehearsal v1 " + recipe["steps"]]
                and [x for x in lines if x.startswith("PASS rehearsal ")] == [*probes, "PASS rehearsal controls"],
                "Missing or mismatched controller input or observation")
    if hashes is not None:
        require(isinstance(hashes, dict) and set(hashes) == set(map(str, frames)),
                f"Incomplete screenshot receipts for {shot}")
    files = {}
    for frame in frames:
        image = safe_path(base, result.parent, f"{shot}_{frame:05d}.png")
        require(png_size(image) == size, f"Unexpected screenshot size for {image.name}")
        if hashes is not None:
            require(hashes[str(frame)] == digest(image), f"Changed screenshot {image.name}")
        files[frame] = image
    info = dict(schema=1, level=actual, variant=style["id"], style=req["style"], lang=lang, group=group, shot=virtual,
                size=list(size), commit=stamp["git_commit"], binary=stamp["shipping_sha256"],
                proof=evidence["result_sha256"], captured=run["finished_utc"], images={})
    if recipe:
        info["steps_sha256"] = steps.identity(recipe["steps"])
    if virtual in daphne.ROUTES:
        info["daphne"] = palace
    if shot == "Collection":
        info["pieces"] = collection_ids(lines, req["frames"])
    return info, files


def collection_ids(lines, frames):
    """A piece can only be identified by the native mesh log of this recording."""
    order = []
    for line in lines:
        if line.startswith("piece "):
            # Unreal FNames can retain the casing of an earlier use of the same name.
            match = re.fullmatch(r"piece (\d+) ([A-Za-z][A-Za-z0-9]*) triangles=[1-9][0-9]* extent=.+", line)
            require(match and int(match[1]) == len(order), "Missing or misplaced turntable mesh")
            order.append(match[2].lower())
    require(order and len(set(order)) == len(order) and frames == len(order) * 24
            and f"PASS turntable {len(order)}" in lines, "Check the native collection sequence")
    return order


def record(group, shot, style, lang, *, yard=YARD, library=TAKES, expected=None, recipe=None, level=None,
           screens=None):
    info, files = inspect(group, shot, style, lang, yard, expected=expected, recipe=recipe, level=level)
    if shot in daphne.ROUTES:
        selected = {frame: screens[str(frame)] for frame in files if screens and str(frame) in screens}
        require(selected, f"No assigned frames found for {shot}")
        for frame, screen in selected.items():
            require(daphne.matches(info, screen, frame), f"Check the native timing for {screen} at frame {frame}")
    return store_take(info, files, library)


def store_take(info, files, library=TAKES):
    folder = safe_path(library, info["group"], info["shot"])
    folder.mkdir(exist_ok=True, parents=True)
    for frame, file in files.items():
        key = digest(file)
        # Keep one lossless source. A linked PNG survives removal of its scratch
        # profile and a changed file will fail verification before publication.
        target = safe_path(folder, key + ".png")
        if not target.exists():
            try:
                os.link(file, target)
            except OSError:
                shutil.copyfile(file, target)
        require(digest(target) == key, f"Broken local screenshot {file.name}")
        info["images"][str(frame)] = key
    save(safe_path(folder, "take.json"), info)
    return len(files)


def inspect_walk(base, group, job, style, lang, *, expected=None):
    route = safe_name(job["route"])
    run = read(safe_path(base, "run.json"))
    stamp, evidence = run["build"], run["evidence"]
    size = run["width"], run["height"]
    require(run["schema"] == 1 and run["exit_code"] == 0 and run["status"] == "passed"
            and run["target"] == "launcher" and run["renderer"] == "offscreen"
            and run["route"] == route and run["language"] == lang and run["style"] == style["wire"]
            and stamp["stamp"] == "verified" and re.fullmatch("[0-9a-f]{40}", stamp["git_commit"])
            and SHA.fullmatch(stamp["shipping_sha256"]) and size == (1600, 900),
            f"Unverified or mismatched packaged walk {route}")
    root = safe_path(base, "Saved", "DistrictReview")
    result = safe_path(root, route, "result.txt")
    require(digest(result) == evidence["result_sha256"] and evidence["stops"] > 0
            and digest(safe_path(root, route + ".json")) == evidence["route_sha256"],
            f"District evidence changed for {route}")
    lines = result.read_text("utf-8-sig").splitlines()
    actual = map_scope.match(stamp, lines, map_scope.level(expected) if expected is not None else None)
    if expected is not None:
        require(all(stamp[k] == expected[k] for k in ("git_commit", "shipping_sha256")),
                f"Requested package changed during {route}")
    values = {"passed": 1, "width": size[0], "height": size[1], "stops": evidence["stops"]}
    require(all([x for x in lines if x.startswith(k + "=")] == [f"{k}={v}"] for k, v in values.items())
            and not any(re.match(r"^(FAILED|portraitGaps=(?!0$))", x) for x in lines)
            and [x for x in lines if x.startswith("UI style ")] == ["UI style v1 " + style["wire"]],
            f"Incomplete district result for {route}")
    files = {}
    require(sorted(s["name"] for s in run["shots"]) == sorted(job["samples"]), "Missing requested route stop")
    for shot in run["shots"]:
        name = safe_name(shot["name"])
        file = safe_path(root, route, name + ".png")
        require(shot["language"] == lang and png_size(file) == size and shot["sha256"] == digest(file),
                f"Check {route} {name} image or language")
        files[name] = file
    info = dict(schema=1, level=actual, variant=style["id"], style=style["wire"], lang=lang, group=group, shot=route,
                size=list(size), commit=stamp["git_commit"], binary=stamp["shipping_sha256"],
                proof=evidence["result_sha256"], captured=run["finished_utc"], images={})
    return info, files


def walk(jobs, args, lang, styles):
    require(os.name == "nt", "Run the district inspection on Windows")
    exe = pack(args.windows)
    stamp = read(args.windows / "RegiaBuild.json")
    require(stamp["schema"] == 1 and digest(exe) == stamp["shipping_sha256"], "Check the packaged executable")
    require(map_scope.level(stamp) == args.level, "The map changed before inspection")
    failed = []
    for variant in args.variant:
        style = styles[variant]
        group = label(variant, lang)
        for job in jobs:
            route = safe_name(job["route"])
            if already_seen(args, stamp, variant, lang, route, job["samples"]):
                continue
            profile = safe_path(DISTRICT / "Checks" / "Interface", group, route)
            print(f"{group}  {route}  {len(job['samples'])} stops", flush=True)
            argv = [shell(), "-NoProfile", "-NonInteractive", "-File", str(TOOLS / "InterfaceWalk.ps1"),
                    "-Windows", str(args.windows.resolve()), "-RouteFolder", str(args.route_folder.resolve()),
                    "-Route", route, "-Output", str(profile), "-Samples", ",".join(job["samples"]),
                    "-Style", style["wire"]]
            if lang == "pt-BR":
                argv.append("-Portuguese")
            result = subprocess.run(argv, stdin=subprocess.DEVNULL)
            try:
                require(result.returncode == 0, f"District walk failed for {route}")
                store_take(*inspect_walk(profile, group, job, style, lang, expected=stamp))
            except (ValueError, OSError, KeyError) as error:
                print(error, file=sys.stderr)
                if not args.keep_going or not (profile / "run.json").is_file():
                    raise
                failed.append(group + "/" + route)
    require(not failed, f"Failed walks {', '.join(failed)}")


def collect(system, styles, folders, size, *, revision=None, binary=None):
    """Select the latest verified matching frame. Keep other revisions labelled."""
    chosen = {}
    for root in folders:
        for manifest in sorted(root.glob("*/*/take.json")):
            require(manifest.resolve().is_relative_to(root.resolve()), "External manifest link")
            meta = read(manifest)
            if map_scope.level(meta) != map_scope.level(system):
                continue
            key, lang, shot = meta["variant"], meta["lang"], meta["shot"]
            if key not in styles or meta["style"] != styles[key]["wire"] or meta["size"] != list(size):
                continue
            if revision and not meta["commit"].startswith(revision):
                continue
            if binary and meta["binary"] != binary:
                continue
            if shot in daphne.ROUTES and shot not in system.get("daphne", {}):
                continue
            if "daphne" in meta and shot not in daphne.ROUTES:
                continue
            if shot == "Collection" and system.get("pieces") and meta.get("pieces") != system["pieces"]:
                continue
            if shot.startswith(steps.PREFIX):
                recipe = steps.for_style(system.get("rehearsals", {}).get(shot), key)
                if not recipe or meta.get("steps_sha256") != recipe["sha256"]:
                    continue
            walk = shot in system.get("walks", [])
            require(meta["schema"] == 1 and lang in LANGS and (walk or shot in system["shots"])
                    and safe_name(meta["group"]) == manifest.parent.parent.name
                    and manifest.parent.name == shot and re.fullmatch("[0-9a-f]{40}", meta["commit"])
                    and SHA.fullmatch(meta["binary"]) and SHA.fullmatch(meta["proof"]),
                    f"Invalid take metadata in {manifest.parent.name}")
            captured = datetime.fromisoformat(re.sub(r"(\.\d{6})\d+", r"\1", meta["captured"]).replace("Z", "+00:00"))
            require(captured.tzinfo, "Capture time needs a time zone")
            for index, sha in meta["images"].items():
                require(SHA.fullmatch(sha) and (SAFE.fullmatch(index) if walk else re.fullmatch(r"[0-9]{1,4}", index)),
                        "Invalid frame digest")
                if shot in daphne.ROUTES and not daphne.matches(meta, system["daphne"][shot].get(index), int(index)):
                    continue
                slot = key, lang, shot, index if walk else int(index)
                if slot not in chosen or captured > chosen[slot][0]:
                    path = safe_path(manifest.parent, sha + ".png")
                    chosen[slot] = (captured, path, sha, meta)
    for _, file, sha, _ in chosen.values():
        require(file.is_file() and digest(file) == sha and png_size(file) == size, f"Changed image {file.name}")
    return chosen


def completed(system, styles, windows, size):
    """Only skip proven images from this checkout's takes of this exact binary."""
    stamp = read(windows / "RegiaBuild.json")
    sha = digest(pack(windows))
    require(map_scope.level(stamp) == map_scope.level(system), "Check the map before resuming")
    require(stamp["schema"] == 1 and re.fullmatch("[0-9a-f]{40}", stamp["git_commit"])
            and sha == stamp["shipping_sha256"], "Check the package before resuming")
    images = collect(system, styles, [TAKES], size, revision=stamp["git_commit"], binary=sha)
    return stamp, set(images)


def already_seen(args, stamp, variant, lang, route, samples):
    if not getattr(args, "resume", False):
        return False
    expected, done = args.resume
    require(stamp == expected, "The package changed while resuming")
    if not all((variant, lang, route, sample) in done for sample in samples):
        return False
    print(f"Verified earlier  {variant}  {lang}  {route}  {len(samples)} samples", flush=True)
    return True


def pending_jobs(jobs, args, stamp, variant, lang):
    pending = {job["shot"]: job for job in jobs if not job.get("logic_only")
               and not already_seen(args, stamp, variant, lang, job["shot"], job["samples"])}
    if "TestExpeditionLoad" in pending and "TestExpedition" not in pending:
        # A resumed screenshot does not supply the two saves in the new group.
        first = next(job for job in jobs if job["shot"] == "TestExpedition")
        pending["TestExpedition"] = dict(first, samples=[], logic_only=True)
    return [pending[job["shot"]] for job in jobs if job["shot"] in pending]


def capture(jobs, args, styles):
    require(os.name == "nt", "Run native captures on the Windows machine")
    shipping = pack(args.windows)
    sha = digest(shipping)
    stamp = read(args.windows / "RegiaBuild.json")
    require(stamp["schema"] == 1 and stamp["shipping_sha256"] == sha, "Build stamp and executable differ")
    require(map_scope.level(stamp) == args.level, "The map changed before capture")
    failures = []
    for variant in args.variant:
        style = styles[variant]
        for lang in args.lang:
            group = label(variant, lang)
            for job in pending_jobs(jobs, args, stamp, variant, lang):
                shot = job["shot"]
                if variant in job.get("variant_steps", {}):
                    job = dict(job, steps=job["variant_steps"][variant])
                if shot == "TestExpeditionLoad" and group + "/TestExpedition" in failures:
                    continue
                code = job.get("steps")
                # Each palace walk writes TestExpedition in Yard. Keep its saves
                # and screenshots out of the Bell Vault and the other seed.
                folder = label(variant, lang) if code or shot in daphne.ROUTES else group
                detail = "prepare home chest" if job.get("logic_only") else f"{len(job['samples'])} frames"
                print(f"{folder}  {shot}  {detail}", flush=True)
                result = subprocess.run(command(job, args.windows, folder, style, lang, args.size, level=args.level),
                                        stdin=subprocess.DEVNULL)
                try:
                    require(result.returncode == 0, f"Unreal check failed for {shot}")
                    if job.get("logic_only"):
                        continue
                    expected = dict(samples=job["samples"], size=args.size, commit=stamp["git_commit"], binary=sha)
                    recipe = None
                    if code:
                        checks = [entry.split(".", 1) for entry in code.split("@")[2].split("_")]
                        recipe = dict(steps=code, checks=checks)
                    count = record(folder, shot, style, lang, expected=expected, recipe=recipe, level=args.level,
                                   screens=job.get("screens"))
                    require(count == len(job["samples"]), "Incomplete capture")
                except (ValueError, OSError, KeyError) as error:
                    print(error, file=sys.stderr)
                    failures.append(folder + "/" + shot)
                    # Avoid retrying preflight failures while a player is active.
                    native = "TestSteps" if code else daphne.native(shot)
                    if not (YARD / folder / native / "run.json").is_file() or not args.keep_going:
                        raise
    require(not failures, f"Inspect these failed runs {', '.join(failures)}")


def play(args, styles):
    require(os.name == "nt", "Play a Windows development build on its host")
    exe = pack(args.windows)
    variant = styles[args.variant]
    profile = WORK / "Profiles" / label(variant["id"], args.lang)
    profile.mkdir(parents=True)
    options = {"walk": ["-DistrictWalk"], "arrival": ["-Arrival"], "inventory": ["-BronzeYard"],
               "gallery": ["-BronzeYard", "-YardGallery"], "valley": ["-ChapterOne", "-NoYardSave", "-DistrictWalk"],
               "expedition": ["-ManganaHome", "-Expedition", "-NoYardSave", "-DistrictWalk"]}
    cmd = [str(exe), *options[args.entry], "-RegiaStyle=" + variant["wire"], "-UserDir=" + str(profile),
           "-windowed", f"-ResX={args.size[0]}", f"-ResY={args.size[1]}"]
    if args.lang == "pt-BR":
        cmd.append("-PT")
    subprocess.Popen(cmd, cwd=args.windows, stdin=subprocess.DEVNULL)
    print(f"Started {variant['title']} in a new test profile {profile.name}")
