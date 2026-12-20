"""Attach selected Unreal captures to a prepared sourcebook before refreshing book.json and finishing."""

import hashlib
import json
import os
from pathlib import Path
import re
import stat

LIMIT = 64 << 20
UI = "source/Constantinople1150/Interface/"
SLUG = r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*"
HASHES = ("commit", "binary", "proof", "png", "media_sha256")
PAGE = "ILLUSTRATIONS.md"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    fields = {}
    for key, value in pairs:
        require(key not in fields, "Duplicate review field")
        fields[key] = value
    return fields


def local(path, limit, *, remaining=None):
    """Read a bounded, regular local file without traversing symlinks or junctions."""
    require(not str(path).startswith(("\\\\", "//")), "Choose a local review")
    path = Path(os.path.abspath(path))
    try:
        for part in (*reversed(path.parents), path):
            meta = part.lstat()
            require(not stat.S_ISLNK(meta.st_mode)
                    and not getattr(meta, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT,
                    "Review links and junctions are unsupported")
        require(stat.S_ISREG(meta.st_mode) and meta.st_nlink == 1 and 0 < meta.st_size <= limit,
                "Missing, linked or oversized review file")
        if remaining is not None:
            require(meta.st_size <= remaining,
                    f"The illustrated book is oversized (limit {LIMIT >> 20} MiB). "
                    "Build a WebP gallery with FFmpeg on PATH and omit --png, or select fewer screens or languages.")
        with path.open("rb") as stream:
            data = stream.read(meta.st_size + 1)
        require(len(data) == meta.st_size, "Review changed while reading")
        return data
    except OSError:
        raise ValueError("Missing or unreadable review file") from None


def dimensions(data, png):
    """Check container signatures, declared length and viewport without opening a decoder."""
    if png:
        require(len(data) >= 45 and data.startswith(b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR")
                and data.endswith(b"\0\0\0\0IEND\xaeB\x60\x82"), "Invalid PNG preview")
        return [int.from_bytes(data[i:i+4], "big") for i in (16, 20)]
    require(len(data) >= 30 and data[:4] == b"RIFF" and data[8:12] == b"WEBP"
            and int.from_bytes(data[4:8], "little") + 8 == len(data), "Invalid WebP preview")
    tag = data[12:16]
    if tag == b"VP8X":
        return [1 + int.from_bytes(data[i:i+3], "little") for i in (24, 27)]
    if tag == b"VP8L" and data[20] == 47:
        bits = int.from_bytes(data[21:25], "little")
        return [1 + ((bits >> shift) & 16383) for shift in (0, 14)]
    require(tag == b"VP8 " and data[23:26] == b"\x9d\x01\x2a", "Invalid WebP frame")
    return [int.from_bytes(data[i:i+2], "little") & 16383 for i in (26, 28)]


def target(row, published):
    key = row["id"]
    step, stop = row.get("rehearsal"), row.get("stop")
    shot = "Steps-" + step["id"] if step else row["shot"]
    frame = step["frame"] if step else row["frame"]
    fields = ("area", "title", "pt", "purpose", "sources", "open", "check")
    require(all(row[k] == published.get(k) for k in fields)
            and published.get("stop") == stop and published.get("rehearsal") == (step and step["id"])
            and published.get("shot") == shot and published.get("frame") == frame
            and type(published.get("frame")) is type(frame), f"Different screen or capture target for {key}")
    route = stop["route"] if stop else shot
    require(route and re.fullmatch(r"[A-Za-z0-9_-]+", route), f"No native capture route for {key}")
    return route, frame, stop


def attach(book, payload, review: Path, variants: list[str], languages: list[str]):
    """Mutate both objects only after all requested views pass. Caller serializes book.json."""
    require("SHA256SUMS" not in payload and PAGE not in payload and "illustrations" not in book,
            "Use a fresh unfinished sourcebook")
    require(variants and len(set(variants)) == len(variants) and all(re.fullmatch(SLUG, v) for v in variants)
            and languages and len(set(languages)) == len(languages)
            and set(languages) <= {"en", "pt-BR"}, "Choose unique variants and languages")
    require(review.name == "review.json", "Select a local review.json")
    try:
        data = json.loads(local(review, 16 << 20), object_pairs_hook=unique)
        system = data["system"]
        import map_scope
        require(map_scope.level(system) == map_scope.level(book), "The review and sourcebook use different maps")
        require(system["project"] == "Regia" and type(system["version"]) is int
                and system["version"] == 1, "Expected Regia v1")
        size = data["size"]
        require(isinstance(size, list) and len(size) == 2 and all(type(i) is int and 0 < i <= 8192 for i in size),
                "Invalid review viewport")
        for v in variants:
            style = data["variants"].get(v)
            require(isinstance(style, dict) and style.get("id") == v, f"Missing variant {v}")
            palette = payload.get(f"{UI}Variants/{v}/style.json")
            if palette:
                require(all(style.get(k) == val for k, val in json.loads(palette).items()), f"Style changed for {v}")
        rows = unique((r["id"], r) for r in data["rows"])
        fixtures = json.loads(payload[UI + "system.json"])["fixtures"]
        require(isinstance(fixtures, dict), "Invalid local fixture catalogue")
    except (KeyError, TypeError, AttributeError, UnicodeError, RecursionError, json.JSONDecodeError):
        raise ValueError("Invalid review or missing local system catalogue") from None

    images, digests, records = {}, {}, []
    budget = LIMIT - sum(map(len, payload.values()))
    lines = ["# Unreal interface captures", "", "[Screen index](INDEX.md) · [Full hashes](book.json)", "",
             f"Each {size[0]} × {size[1]} image is a native render. "
             f"[Fixture labels]({UI}system.json) identify supplied game state. "
             "Capture commits can differ from the source revision.", ""]
    for row in book["screens"]:
        key, area = row["id"], row["area"]
        require(re.fullmatch(SLUG, key) and re.fullmatch(SLUG, area) and key in rows,
                f"Missing or invalid review screen {key}")
        page = f"screens/{area}.md"
        require(f"## {key}\n".encode() in payload.get(page, b""), "Missing offline screen anchor")
        published = rows[key]
        route, frame, stop = target(row, published)
        views = published.get("views")
        require(isinstance(views, dict), f"Missing views for {key}")
        piece = key.startswith("piece-")
        require(not piece or (route == "Collection" and area == "collection"), "Invalid equipment target")
        lines.extend([f"## [{key}]({page}#{key})", ""])
        for variant in variants:
            for lang in languages:
                for angle in ((0, 90, 180, 270) if piece else (0,)):
                    name = f"{variant}/{lang}" + (f"/{angle}" if angle else "")
                    view = views.get(name)
                    require(isinstance(view, dict), f"Missing {key} {name}")
                    require(all(isinstance(view.get(k), str) and re.fullmatch(
                        r"[a-f0-9]{40}" if k == "commit" else r"[a-f0-9]{64}", view[k]) for k in HASHES),
                        f"Missing capture hashes for {key} {name}. Rebuild the review with media_sha256.")
                    path, png = view.get("file"), view["png"]
                    base = "media/" + png
                    require(path in (base + ".webp", base + ".png") and path not in payload,
                            "Unsafe or occupied review media path")
                    original = path.endswith(".png")
                    if path not in images:
                        media = local(review.parent / path, 16 << 20, remaining=budget)
                        require(dimensions(media, original) == size, "Preview does not match review viewport")
                        images[path] = media
                        digests[path] = hashlib.sha256(media).hexdigest()
                        budget -= len(media)
                    digest = digests[path]
                    require(digest == view["media_sha256"] and (not original or digest == png),
                            f"Media digest mismatch for {key} {name}")
                    actual = None if stop else frame + angle // 15
                    marker = stop[lang] if stop else None
                    require(not stop or re.fullmatch(r"[A-Za-z0-9_-]+", marker), "Invalid capture stop")
                    fixture = route in fixtures
                    records.append(dict(screen=key, variant=variant, lang=lang, shot=route, frame=actual,
                                        stop=marker, angle=angle if piece else None, fixture=fixture, size=size,
                                        file=path, **{k: view[k] for k in HASHES}))
                    require(len(records) <= 512, "Select fewer screens or styles")
                    capture = f"stop {marker}" if stop else f"frame {actual}"
                    label = f"{variant} · {lang} · {route} · {capture}" + (f" · {angle}°" if piece else "")
                    kind = "Unreal fixture" if fixture else "Native Unreal"
                    lines.extend([f"**{label}** · {kind} · build `{view['binary'][:12]}` · commit `{view['commit']}`",
                                  "", f"![{key} {label}]({path})", "",
                                  f"PNG `{png[:12]}` · media `{digest[:12]}` · proof `{view['proof'][:12]}`", ""])
    body = "\n".join(lines).encode()
    link = f"\n[View {len(records)} captures]({PAGE})\n".encode()
    updated = json.dumps(dict(book, illustrations=records), indent=2, ensure_ascii=False).encode()
    budget += len(payload.get("book.json", b""))
    require(records and len(body) + len(link) + len(updated) + 1 <= budget,
            "Empty or oversized illustrated book. Select fewer screens.")
    first, _, rest = payload["INDEX.md"].partition(b"\n")
    book["illustrations"] = records
    payload.update(images)
    payload[PAGE] = body
    payload["INDEX.md"] = first + b"\n" + link + rest
