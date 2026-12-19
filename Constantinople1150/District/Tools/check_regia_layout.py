"""Check Regia's Win64 /Z7 object layouts before packaging. No Unreal or LLVM needed.

From the repository root, after UBT finishes, run
    python Constantinople1150/District/Tools/check_regia_layout.py --target both
    python Constantinople1150/District/Tools/check_regia_layout.py --self-test

--objects accepts a saved x64 tree or a single Regia object folder. Use --rsp
to supply its original link response. Without one, a scan covers every .obj
in that folder, including unlinked leftovers. Each target is checked separately.

Exit 0 means agreement among repeated definitions, 1 means a layout conflict,
2 means missing, incomplete or unsupported evidence. This detects differences
in size and direct data-member names and byte offsets. It cannot prove source
freshness, detect a wholly stale build or validate a packaged executable.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path
import re
import struct
import sys
from typing import NamedTuple

TARGETS = {
    "shipping": ("UnrealGame/Shipping/Regia", "Regia/Shipping/Regia-Win64-Shipping.exe.rsp"),
    "development": ("UnrealEditor/Development/Regia", "UnrealEditor/Development/Regia/UnrealEditor-Regia.dll.rsp"),
}
# Regia alone. No engine-wide scan, recursive response expansion or PDB loads.
MIB = 1024 * 1024
MAX_FILES, MAX_FILE, MAX_TOTAL = 512, 64 * MIB, 1024 * MIB
MAX_RECORDS = 300_000
DECLARATION = re.compile(
    rb"^(?:struct|class)\s+(?:REGIA_API\s+)?([AFUI]\w+)\b(?:\s+final)?(?=\s*(?:\{|:))", re.M
)


class EvidenceError(ValueError):
    """The supplied inputs cannot establish a consistent set of layouts."""


class Layout(NamedTuple):
    size: int
    fields: tuple[tuple[str, int], ...]


def read_bounded(path: Path, limit: int) -> bytes:
    size = path.stat().st_size
    if size > limit:
        raise EvidenceError(f"{path.name} exceeds the {limit} byte scan limit")
    with path.open("rb") as stream:
        data = stream.read(size + 1)
    if len(data) != size:
        raise EvidenceError(f"{path.name} changed while reading, retry after the build")
    return data


def local_names(project: Path) -> set[bytes]:
    headers = sorted((project / "Source/Regia").glob("*.h"))
    if not 0 < len(headers) <= MAX_FILES:
        raise EvidenceError("expected the Regia project's Source/Regia/*.h files")
    names = {name for h in headers for name in DECLARATION.findall(read_bounded(h, MIB))}
    if not names:
        raise EvidenceError("found no local class or struct definitions")
    return names


def response_names(data: bytes, target: str) -> list[str]:
    encoding = "utf-16" if data.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    suffix = "/" + TARGETS[target][0].lower() + "/"
    names = set()
    for line in data.decode(encoding).splitlines():
        entry = line.strip().strip('"').replace("\\", "/")
        directory, _, name = entry.rpartition("/")
        if not name.lower().endswith(".obj"):
            continue
        if directory and not ("/" + directory.lower() + "/").endswith(suffix):
            continue
        # Resolve only basenames inside the selected folder, including for
        # response files copied from a different build machine.
        if name != Path(name).name or ":" in name or "\0" in name:
            raise EvidenceError("invalid object name in link response")
        names.add(name)
    if not names:
        raise EvidenceError(f"link response has no {target} Regia object inputs")
    return sorted(names)


def type_sections(data: bytes):
    """Read only the CodeView type sections of AMD64 COFF or BigObj files."""
    big = data.startswith(b"\x00\x00\xff\xff")
    if big:
        machine = struct.unpack_from("<H", data, 6)[0]
        count = struct.unpack_from("<I", data, 44)[0]
        start = 56
    else:
        machine, count = struct.unpack_from("<HH", data)
        start = 20 + struct.unpack_from("<H", data, 16)[0]
    if machine != 0x8664 or count > 100_000 or start + count * 40 > len(data):
        raise EvidenceError("unsupported or truncated Win64 COFF header")
    total = 0
    for offset in range(start, start + count * 40, 40):
        if data[offset:offset + 8] != b".debug$T":
            continue
        size, pos = struct.unpack_from("<II", data, offset + 16)
        total += size
        if pos < start + 40 * count or pos + size > len(data) or size < 8 or total > len(data):
            raise EvidenceError("invalid .debug$T extent")
        if data[pos:pos + 4] != b"\x04\x00\x00\x00":
            raise EvidenceError("expected C13 CodeView types")
        yield data[pos:pos + size]
    if not total:
        raise EvidenceError("missing .debug$T, check MSVC /Z7 settings")


def numeric(data: bytes, pos: int) -> tuple[int, int]:
    leaf = struct.unpack_from("<H", data, pos)[0]
    pos += 2
    if leaf < 0x8000:
        return leaf, pos
    code = {0x8000: "b", 0x8001: "h", 0x8002: "H", 0x8003: "i",
            0x8004: "I", 0x8009: "q", 0x800A: "Q"}.get(leaf)
    if not code:
        raise EvidenceError(f"unsupported CodeView numeric leaf {leaf:#x}")
    return struct.unpack_from("<" + code, data, pos)[0], pos + struct.calcsize(code)


def members(lists: dict[int, bytes], index: int) -> tuple[tuple[str, int], ...]:
    """Read LF_MEMBER only. Other field-list records still affect alignment."""
    fields, seen = [], set()
    while index:
        if index in seen or index not in lists or len(seen) >= 64:
            raise EvidenceError(f"missing or cyclic LF_FIELDLIST {index:#x}")
        seen.add(index)
        block = lists[index]
        index = pos = 0
        while pos < len(block):
            kind, attr = struct.unpack_from("<HH", block, pos)
            start = pos
            pos += 8  # kind, attributes or padding, type index
            if kind == 0x1404:  # LF_INDEX continues a long field list
                index = struct.unpack_from("<I", block, start + 4)[0]
            elif kind in (0x1400, 0x151A):  # base class or interface
                _, pos = numeric(block, pos)
            elif kind in (0x1401, 0x1402):  # virtual bases
                _, pos = numeric(block, pos + 4)
                _, pos = numeric(block, pos)
            elif kind == 0x1409:  # virtual function table pointer
                pass
            elif kind in (0x150D, 0x150E, 0x150F, 0x1510, 0x1511, 0x1512):
                if kind == 0x150D:  # LF_MEMBER
                    offset, pos = numeric(block, pos)
                if kind == 0x1511 and ((attr >> 2) & 7) in (4, 6):
                    pos += 4  # introducing virtual method
                end = block.find(b"\0", pos)
                if end < 0:
                    raise EvidenceError("unterminated field-list name")
                if kind == 0x150D:
                    fields.append((block[pos:end].decode("utf-8"), offset))
                pos = end + 1
            else:
                raise EvidenceError(f"unsupported field-list leaf {kind:#x}")
            pos = (pos + 3) & ~3
            if pos > len(block) or len(fields) > 16_384:
                raise EvidenceError("invalid field-list length")
    return tuple(fields)


def definitions(section: bytes, wanted: set[bytes]):
    """Resolve local LF_CLASS / LF_STRUCTURE records after a possible PCH."""
    lists, classes = {}, []
    pos, index, records = 4, 0x1000, 0
    while pos < len(section):
        length, kind = struct.unpack_from("<HH", section, pos)
        end = pos + 2 + length
        records += 1
        if length < 2 or end > len(section) or records > MAX_RECORDS:
            raise EvidenceError(f"bad CodeView record at {pos:#x} or too many records")
        pos += 4
        if kind == 0x1509:  # LF_PRECOMP reserves the PCH's type indices
            if pos + 12 > end:
                raise EvidenceError("truncated LF_PRECOMP")
            first, count = struct.unpack_from("<II", section, pos)
            index = first + count
        elif kind == 0x1515:  # LF_TYPESERVER2
            raise EvidenceError("external type server, rebuild with MSVC /Z7")
        else:
            if kind == 0x1203:  # LF_FIELDLIST
                lists[index] = section[pos:end]
            elif kind in (0x1504, 0x1505):
                if pos + 18 > end:
                    raise EvidenceError("truncated CodeView class")
                props, field_list = struct.unpack_from("<HI", section, pos + 2)
                if not props & 0x80:  # skip forward declarations
                    size, name_at = numeric(section, pos + 16)
                    stop = section.find(b"\0", name_at, end)
                    if stop < 0:
                        raise EvidenceError("unterminated CodeView class name")
                    name = section[name_at:stop]
                    if name in wanted:
                        classes.append((name.decode(), size, field_list))
            index += 1
        pos = end
    for name, size, field_list in classes:
        try:
            yield name, Layout(size, members(lists, field_list))
        except EvidenceError as error:
            raise EvidenceError(f"{name}: {error}") from error


def collect(paths: list[Path], names: set[bytes]):
    if not 0 < len(paths) <= MAX_FILES:
        raise EvidenceError(f"expected 1 to {MAX_FILES} Regia object files, found {len(paths)}")
    groups = defaultdict(lambda: defaultdict(set))
    missing = [p.name for p in paths if not p.is_file()]
    if missing:
        raise EvidenceError(f"missing {len(missing)}/{len(paths)} input objects: "
                            f"{', '.join(missing[:8])}. Retry after the target links.")
    stamps = {p: p.stat().st_mtime_ns for p in paths}
    total = 0
    for path in paths:
        try:
            data = read_bounded(path, MAX_FILE)
            total += len(data)
            if total > MAX_TOTAL:
                raise EvidenceError("combined Regia objects exceed 1 GiB")
            for section in type_sections(data):
                for name, layout in definitions(section, names):
                    groups[name][layout].add(path.name)
        except (OSError, UnicodeError, struct.error, EvidenceError) as error:
            raise EvidenceError(f"{path.name}: {error}") from error
    for path, stamp in stamps.items():
        if path.stat().st_mtime_ns != stamp:
            raise EvidenceError(f"{path.name} changed during inspection, retry after the build")
    return groups


def report(target: str, groups, count: int, show=()) -> int:
    repeated = [name for name, variants in groups.items()
                if len(set().union(*variants.values())) > 1]
    conflicts = sorted(name for name, variants in groups.items() if len(variants) > 1)
    if not repeated and not conflicts:
        raise EvidenceError("no repeated Regia type definitions, unable to compare object layouts")
    for name in sorted(set(conflicts).union(show)):
        if name not in groups:
            raise EvidenceError(f"no definition of {name} in these objects")
        variants = groups[name]
        all_fields = dict.fromkeys(key for layout in variants for key, _ in layout.fields)
        offsets = [dict(layout.fields) for layout in variants]
        keys = [key for key in all_fields if name in show or
                len({values.get(key) for values in offsets}) > 1]
        print(f"  {'CONFLICT' if name in conflicts else 'DETAIL'} {name}")
        if len(keys) > 8 and name not in show:
            print(f"    Showing 8 of {len(keys)} differing fields. Use --show {name} for all offsets.")
            keys = keys[:8]
        for layout, files in sorted(variants.items()):
            fields = dict(layout.fields)
            detail = ", ".join(f"{key}=" + (f"0x{fields[key]:X}" if key in fields else "absent")
                               for key in keys)
            print(f"    sizeof={layout.size}" + (f", {detail}" if detail else ""))
            print(f"      {', '.join(sorted(files))}")
    print(f"{target}: {'FAIL' if conflicts else 'PASS'} - {count} objects, "
          f"{len(groups)} local types, {len(repeated)} repeated, {len(conflicts)} conflicting")
    if conflicts:
        print("Recompile the affected Regia sources and their header consumers together, "
              "relink, then repeat this check before running the packaged tests.")
    return int(bool(conflicts))


def inspect_target(project: Path, target: str, names: set[bytes], objects: Path | None = None,
                   response: Path | None = None, show=()) -> int:
    subdir, relative_rsp = TARGETS[target]
    root = objects or project / "Intermediate/Build/Win64/x64"
    folder = root / subdir
    if objects and not folder.exists() and any(objects.glob("*.obj")):
        folder = objects
        if folder.as_posix().lower().endswith(subdir.lower()):
            root = folder.parent.parent.parent
    if not folder.is_dir():
        raise EvidenceError(f"missing object folder {folder}")
    rsp = response or root / relative_rsp
    if response is None and not rsp.exists() and (folder / rsp.name).is_file():
        rsp = folder / rsp.name
    inputs = None
    if rsp.is_file() or response:
        inputs = read_bounded(rsp, 8 * MIB)
        paths = [folder / name for name in response_names(inputs, target)]
        print(f"{target}: using {rsp.name} link inputs")
    else:
        print(f"{target}: WARNING no link response, scanning all .obj files including unlinked leftovers")
        paths = sorted(folder.glob("*.obj"))
    groups = collect(paths, names)
    if (inputs is None and rsp.is_file()) or (inputs is not None and read_bounded(rsp, 8 * MIB) != inputs):
        raise EvidenceError("link response changed during inspection, retry after the build")
    return report(target, groups, len(paths), show)


def self_test() -> None:
    """Exercise both COFF headers, PCH index remapping and equal-size drift."""
    pack = struct.pack

    def record(kind, payload):
        pad = (-len(payload)) % 4
        payload += bytes(0xF0 + i for i in range(pad, 0, -1))
        return pack("<HH", len(payload) + 2, kind) + payload

    def sample(offset, big, size=784):
        fields = [(b"Pieces", offset), (b"Sockets", offset + 0x50)]
        if offset == 0x90:
            fields.insert(0, (b"TightCamera", 0x88))
        block = b""
        for name, value in fields:
            block += pack("<HHIH", 0x150D, 3, 0x74, value) + name + b"\0"
            block += bytes(0xF0 + i for i in range((-len(block)) % 4, 0, -1))
        data = pack("<I", 4)
        data += record(0x1509, pack("<III", 0x1000, 0x2000, 0) + b"test.pch\0")
        data += record(0x1203, block)
        data += record(0x1505, pack("<HHIIIH", len(fields), 0, 0x3000, 0, 0, size) + b"FYardFigure\0")
        data += record(0x1505, pack("<HHIIIH", 0, 0x80, 0, 0, 0, 0) + b"FYardFigure\0")
        if big:
            header = pack("<HHHH36xI8x", 0, 0xFFFF, 2, 0x8664, 1)
        else:
            header = pack("<HH16x", 0x8664, 1)
        section = pack("<8s8xII16x", b".debug$T", len(data), len(header) + 40)
        return header + section + data

    def read(obj):
        return dict(definitions(next(type_sections(obj)), {b"FYardFigure"}))

    a, b = sample(0x88, False), sample(0x90, True)
    old = Layout(784, (("Pieces", 0x88), ("Sockets", 0xD8)))
    new = Layout(784, (("TightCamera", 0x88), ("Pieces", 0x90), ("Sockets", 0xE0)))
    if read(a) != {"FYardFigure": old} or read(b) != {"FYardFigure": new} or old == new:
        raise AssertionError("equal-size layout conflict was missed")
    if read(a) == read(sample(0x88, False, size=800)):
        raise AssertionError("size-only conflict was missed")
    if read(a) != read(sample(0x88, True)):
        raise AssertionError("equivalent COFF and BigObj layouts disagree")
    rsp = b'"X:/x64/UnrealGame/Shipping/Regia/Active.cpp.obj"\n"Core/Orphan.cpp.obj"\n'
    if response_names(rsp, "shipping") != ["Active.cpp.obj"]:
        raise AssertionError("response filtering failed")
    try:
        read(b[:-1])
    except EvidenceError:
        pass
    else:
        raise AssertionError("truncated input accepted")
    print("PASS CodeView reader, equal-size conflict, link filtering and truncation checks")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--target", type=str.lower, choices=[*TARGETS, "both"], default="shipping")
    parser.add_argument("--project", type=Path, help="directory containing Regia.uproject")
    parser.add_argument("--objects", type=Path, help="alternate x64 tree or single target Regia directory")
    parser.add_argument("--rsp", type=Path, help="saved link response for one target")
    parser.add_argument("--show", action="append", default=[], metavar="TYPE", help="show all offsets for TYPE")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        self_test()
        return 0
    if args.target == "both" and (args.rsp or (args.objects and any(args.objects.glob("*.obj")))):
        parser.error("a single response or object directory requires one target")
    project = args.project or next((p for p in Path(__file__).resolve().parents if (p / "Regia.uproject").is_file()),
                                   Path("Constantinople1150/District"))
    try:
        names = local_names(project)
    except (OSError, EvidenceError) as error:
        print(f"ERROR {error}", file=sys.stderr)
        return 2
    status = 0
    for target in TARGETS if args.target == "both" else (args.target,):
        try:
            status = max(status, inspect_target(project, target, names, args.objects, args.rsp, args.show))
        except (OSError, UnicodeError, EvidenceError) as error:
            print(f"{target}: ERROR {error}", file=sys.stderr)
            status = 2
    return status


if __name__ == "__main__":
    raise SystemExit(main())
