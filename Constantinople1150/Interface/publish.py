"""Assemble the review locally, with native receipts, fonts and no server."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import subprocess
import webbrowser
import zipfile

from catalogue import HERE, ROOT, DISTRICT, WORK, LANGS, require, save, digest, read, exposures
from rehearsal import safe_name, safe_path, TAKES, collect
import artwork
import sourcebook


def embed(data):
    # Script data may include notes from another contributor.
    return (json.dumps(data, ensure_ascii=False, separators=(",", ":"))
            .replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026"))


def transcode(infile, out, ffmpeg, cache=None):
    # A file of the right size can contain a previous edit or unfinished copy.
    # Only reuse a conversion we previously verified for this exact source.
    expected = cache if ffmpeg else digest(infile)
    if expected and out.is_file() and digest(out) == expected:
        return expected
    if ffmpeg:
        temp = out.with_suffix(".temp.webp")
        args = [ffmpeg, "-loglevel", "error", "-nostdin", "-y", "-i", str(infile),
                "-frames:v", "1", "-c:v", "libwebp", "-compression_level", "3", "-quality", "94", str(temp)]
        result = subprocess.run(args, stdin=subprocess.DEVNULL)
        require(result.returncode == 0 and temp.stat().st_size > 256, "WebP encoding failed. Try --png.")
        temp.replace(out)
    else:
        shutil.copyfile(infile, out)
    actual = digest(out)
    require(ffmpeg or actual == expected, "Lossless image copy failed")
    return actual


def journey_filters(system, rows):
    """Keep filters in native order and omit categories with no stops."""
    areas = {row["area"] for row in rows}
    subset = dict(system, families=[f for f in system["families"] if f["id"] in areas])
    if "pieces" in system:
        seen = {row["piece"]["id"] for row in rows if row.get("piece")}
        subset["pieces"] = [key for key in system["pieces"] if key in seen]
    return subset


def build(args, system, rows, variants):
    safe_name(args.edition)
    require(args.edition.lower() not in {"profiles", "takes", "sourcebook"}, "Reserved edition name")
    destination = safe_path(WORK, args.edition)
    require(not destination.exists() or (destination / ".regia-review").is_file(),
            "Choose a new edition. This directory belongs to another project.")
    # A peer owns one named column. Never let their baseline or any stale
    # takes previously captured in this checkout enter that column.
    peers = getattr(args, "peer_takes", {})
    local = {k: v for k, v in variants.items() if k not in peers}
    images = collect(system, local, [TAKES, *args.library], tuple(args.size), revision=args.commit)
    for key, library in peers.items():
        images.update(collect(system, {key: variants[key]}, [library], tuple(args.size), revision=args.commit))
    selected = {}
    coverage = {}
    encoder = None if args.png else shutil.which("ffmpeg")
    suffix = ".webp" if encoder else ".png"
    for row in rows:
        row["views"] = {}
        for variant in variants:
            for locale in LANGS:
                view = variant + "/" + locale
                coverage.setdefault(view, 0)
                stop = row.get("stop")
                complete = True
                for angle, frame in exposures(row):
                    location = (stop["route"], stop[locale]) if stop else (row["shot"], frame)
                    item = images.get((variant, locale, *location))
                    if not item:
                        complete = False
                        continue
                    name = view + ("/" + str(angle) if angle else "")
                    _, original, key, receipt = item
                    asset = "media/" + key + suffix
                    row["views"][name] = {k: receipt[k] for k in ("commit", "binary", "proof", "captured", "group")}
                    row["views"][name].update(file=asset, png=key)
                    selected[asset] = original
                coverage[view] += int(complete)
    expected = sum(1 for r in rows if r["shot"] or r.get("stop"))
    if args.strict or getattr(args, "require_all", False):
        required = variants if getattr(args, "require_all", False) else ["regia"]
        for variant in required:
            for lang in LANGS:
                require(coverage[variant + "/" + lang] == expected,
                        f"Missing {variants[variant]['title']} {lang} captures. Check the coverage report.")
    destination.mkdir(parents=True, exist_ok=True)
    safe_path(destination, ".regia-review").write_text("Regia interface review v1\n", encoding="ascii")
    safe_path(destination, "media").mkdir(exist_ok=True)
    cache = safe_path(destination, ".media.json")
    encoded = read(cache) if cache.is_file() else {}
    require(isinstance(encoded, dict), "Invalid local media cache")
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = {name: pool.submit(transcode, orig, safe_path(destination, name), encoder, encoded.get(name))
                   for name, orig in selected.items()}
        verified = {name: future.result() for name, future in futures.items()}
    save(cache, verified)
    for row in rows:
        for view in row["views"].values():
            # Native PNG and portable WebP are separate evidence. Keep both digests.
            view["media_sha256"] = verified[view["file"]]
    files = set(selected)
    context = None
    if getattr(args, "source", False):
        import hashlib
        book, payload = sourcebook.prepare(ROOT, journey=getattr(args, "journey", None),
                                           level=system.get("level", "HagiaSophia"))
        sourcebook.finish(payload)
        sourcebook.check_sources(ROOT, book)
        key = "book-" + hashlib.sha256(payload["SHA256SUMS"]).hexdigest()[:16]
        sourcebook.publish(safe_path(destination, key), payload)
        files.update(key + "/" + name for name in payload)
        context = dict(folder=key, revision=book["revision"], files=len(book["files"]))
    # The printed guide is authored separately from the live panels. Keep its
    # pixels and the launch menu with the reference, outside capture coverage.
    references = artwork.load(DISTRICT)
    for page_info in references["pages"]:
        name = page_info["file"]
        output = safe_path(destination, name)
        output.parent.mkdir(exist_ok=True)
        source = safe_path(DISTRICT, page_info["source"])
        require(transcode(source, output, None) == page_info["sha256"], "Artwork changed while exporting")
        files.add(name)
    base = DISTRICT / "Art/Reference/Fonts"
    fonts = {"CormorantGaramond": "Display", "SourceSans3": "Text"}
    embedded = []
    for stem, use in fonts.items():
        folder = base / stem
        ttf = folder / (stem + "[wght].ttf")
        license_file = folder / "OFL.txt"
        if ttf.is_file() and ttf.stat().st_size > 100000 and license_file.is_file():
            for infile, file in [(ttf, use + ".ttf"), (license_file, stem + "-OFL.txt")]:
                shutil.copyfile(infile, safe_path(destination, file))
                files.add(file)
            embedded.append(use)
    if getattr(args, "journey", None):
        system = journey_filters(system, rows)
    data = {"system": system, "rows": rows, "variants": variants, "size": list(args.size),
            "coverage": coverage, "expected": expected, "fonts": embedded, "art": references,
            "sourcebook": context, "peers": sorted(peers), "generators": sourcebook.OWNERS,
            "format": "WebP preview" if encoder else "Original PNG"}
    template = HERE / "Viewer"
    html = (template / "index.html").read_text("utf-8")
    css = "\n".join((template / file).read_text("utf-8") for file in ("review.css", "palette.css", "region.css"))
    js = "\n".join((template / file).read_text("utf-8") for file in ("palette.js", "region.js", "review.js"))
    html = (html.replace("/* REVIEW_CSS */", css)
            .replace("/* REVIEW_JS */", js)
            .replace("<!-- REVIEW_DATA -->", embed(data)))
    page = safe_path(destination, "index.html")
    page.write_text(html, encoding="utf-8")
    save(safe_path(destination, "review.json"), data)
    files.update(("index.html", "review.json"))
    if args.zip:
        archive = destination.with_suffix(".zip")
        require(not archive.is_symlink(), "Choose an unlinked archive name")
        pending = archive.with_suffix(".building")
        require(not pending.exists(), "An archive is already being prepared")
        try:
            with zipfile.ZipFile(pending, mode="x", compression=zipfile.ZIP_DEFLATED, compresslevel=3) as zipped:
                for file in sorted(files):
                    zipped.write(safe_path(destination, file), file)
            with zipfile.ZipFile(pending) as check:
                require(set(check.namelist()) == files and not check.testzip(), "Review archive validation failed")
            pending.replace(archive)
        finally:
            pending.unlink(missing_ok=True)
        print(f"Archive {archive}  SHA-256 {digest(archive)}")
    print(f"{len(rows)} screens, {expected} scripted, {len(selected)} unique images at {args.size[0]}x{args.size[1]}")
    for view, count in coverage.items():
        print(f"{view:<28}{count:4} / {expected}")
    print(page)
    if args.open:
        if os.name == "nt":
            os.startfile(page)
        else:
            webbrowser.open(page.as_uri())
