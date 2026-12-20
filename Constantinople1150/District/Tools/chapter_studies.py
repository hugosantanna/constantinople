"""Build the local Chapter I art review. Open the resulting index.html directly."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import struct
from urllib.parse import quote
import zlib

HERE = Path(__file__).resolve().parent
# Windows are fractions of an unedited reference sheet. Each has a readable label.
STUDIES = {
    "Tally": {
        "title": "Bread tally",
        "kind": "Market prop",
        "material": "Cast bronze",
        "note": "Three short strokes rise to the right across an upright loaf. The reverse stays plain.",
        "details": "The design calls for a 71.6 mm disk. The sampled mesh spans 67.4 × 68.1 mm. The edge study exaggerates its depth.",
        "regions": {"Front": [0, 0, .5, .539], "Reverse": [.5, 0, .5, .539],
                    "Edge": [0, .54, .5, .46], "Stamp": [.5, .54, .5, .46]},
    },
    "Bell": {
        "title": "Broken vespers bell",
        "kind": "Shrine prop",
        "material": "Bronze, linen and iron",
        "note": "A single fracture crosses the lip beside the split pomegranate. Indigo linen binds the pierced ears.",
        "details": "Use the front to place the knot on the viewer’s left. Check that the crack continues through both ribs and that the clapper hangs inside the mouth.",
        "regions": {"Front": [0, 0, .332, .478], "Reverse": [.334, 0, .331, .478],
                    "Side": [.667, 0, .333, .478], "Underside": [0, .482, .428, .518],
                    "Knot": [.432, .482, .568, .518]},
    },
    "Attendant": {
        "title": "Burial attendant",
        "kind": "Character",
        "material": "Flax, leather and iron",
        "note": "Two long keys sit at the attendant’s left hip. A tear in the flax hem falls over the same knee.",
        "details": "Check the stoop, crooked nose, soot-dark sleeves and cool points of light in the eyes. Keep the left side consistent through the turn.",
        "regions": {"Front": [.04, 0, .235, 1], "Side": [.282, 0, .162, 1],
                    "Back": [.449, 0, .251, 1], "Face": [.734, 0, .243, .468],
                    "Profile": [.72, .474, .26, .513], "Keys": [.144, .30, .093, .247]},
    },
}


def district_root() -> Path:
    for parent in HERE.parents:
        for location in (parent, parent / "Constantinople1150" / "District"):
            if (location / "Regia.uproject").is_file():
                return location
    raise ValueError("Specify --studies and --output when running outside the project.")


def png_size(data: bytes) -> list[int]:
    """Validate the container before claiming a PNG is available in the review."""
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise ValueError("Expected a PNG image.")
    offset, has_pixels = 8, False
    while offset + 12 <= len(data):
        length, tag = struct.unpack_from(">I4s", data, offset)
        end = offset + 8 + length
        if end + 4 > len(data) or zlib.crc32(data[offset+4:end]) != int.from_bytes(data[end:end+4], "big"):
            raise ValueError("Truncated PNG or incorrect chunk checksum.")
        if tag == b"IDAT" and length:
            has_pixels = True
        if tag == b"IEND" and has_pixels and end + 4 == len(data):
            width, height = struct.unpack_from(">II", data, 16)
            if 0 < width <= 32768 and 0 < height <= 32768:
                return [width, height]
        offset = end + 4
    raise ValueError("Incomplete PNG.")


def relative(path: Path, folder: Path) -> str:
    """Escape spaces, #, %, question marks and non-ASCII characters for file URLs."""
    return quote(Path(os.path.relpath(path.resolve(), folder.resolve())).as_posix(), safe="/")


def build(studies: Path, output: Path, proofs=(), bundle=False):
    """Generate an HTML index, optionally copying the exact inputs to a portable folder."""
    studies, output = studies.resolve(), output.resolve()
    if output.suffix.lower() != ".html":
        raise ValueError("Choose an HTML output filename.")
    if bundle and output.parent.exists() and any(output.parent.iterdir()):
        raise ValueError("Choose a new or empty folder for a portable bundle.")
    copies = {}

    def link(path, destination):
        if bundle:
            copies[destination] = path
            return quote(destination, safe="/")
        return relative(path, output.parent)

    def image(path, destination):
        data = path.read_bytes()
        try:
            size = png_size(data)
        except ValueError as exc:
            raise ValueError(f"{path.name} failed inspection. {exc}") from exc
        return dict(src=link(path, destination), size=size, digest=hashlib.sha256(data).hexdigest())

    cards = {}
    for key, specification in STUDIES.items():
        folder = studies / key
        docs = [f for f in folder.iterdir() if f.name.lower() == "prompt.md" and f.is_file()]
        if len(docs) != 1:
            raise ValueError(f"Expected a single Prompt.md for {key}.")
        note = docs[0].read_text(encoding="utf-8-sig")
        original = image(folder / f"{key}.png", f"Studies/{key}/{key}.png")
        if original["digest"] not in re.findall(r"\b[0-9a-f]{64}\b", note.lower()):
            raise ValueError(f"Check the documented original SHA-256 for {key}.")
        guide = folder / "Model.md" if key == "Attendant" else studies / "GrainStand.md"
        cards[key] = dict(**specification, key=key,
                          guide=link(guide, "Studies/"+guide.relative_to(studies).as_posix()) if guide.is_file() else None,
                          doc=link(docs[0], f"Studies/{key}/{docs[0].name}"),
                          original=original, proofs=[])
    for kind, key, label, path in proofs:
        if key not in cards or kind not in ("mesh", "unreal", "peer") or not label.strip():
            raise ValueError("Use mesh, unreal or peer and one of Tally, Bell or Attendant with a label.")
        stack = cards[key]["proofs"]
        record = image(Path(path), f"Proof/{key}/{len(stack)+1:02d}-{kind}.png")
        if any(item["digest"] == record["digest"] for card in cards.values()
               for item in [card["original"], *card["proofs"]]):
            raise ValueError(f"A source or proof is repeated for {key}. Check the supplied file.")
        stack.append(dict(kind=kind, label=label, **record))

    template = (HERE / "chapter_studies.html.in").read_text(encoding="utf8")
    marker = "/*CHAPTER_DATA*/[]"
    if template.count(marker) != 1:
        raise ValueError("Missing data slot in the review template.")
    data = json.dumps(list(cards.values()), ensure_ascii=True, separators=(",", ":")).replace("<", "\\u003c")
    page = template.replace(marker, data)
    output.parent.mkdir(parents=True, exist_ok=True)
    for relative_name, path in copies.items():
        target = output.parent / relative_name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(path.read_bytes())
    output.write_text(page, encoding="utf8", newline="\n")
    return list(cards.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--studies", type=Path, help="Root with Tally, Bell and Attendant subfolders")
    parser.add_argument("--output", type=Path, help="HTML filename, default Checks/ChapterStudies/index.html")
    parser.add_argument("--bundle", action="store_true", help="Copy exact sources and proofs beside the new index")
    parser.add_argument("--proof", nargs=4, action="append", default=[],
                        metavar=("KIND", "ASSET", "LABEL", "PNG"),
                        help="Repeat with mesh for a CPU projection, unreal for an engine frame or peer for another study")
    args = parser.parse_args()
    try:
        source = args.studies or district_root() / "Art/Original/Studies"
        page = args.output or district_root() / "Checks/ChapterStudies/index.html"
        records = build(source, page, args.proof, args.bundle)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(f"{len(records)} original studies, {sum(len(card['proofs']) for card in records)} comparisons. Open {page}.")


if __name__ == "__main__":
    main()
