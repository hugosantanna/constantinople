"""Compare MSVC /Z7 source checksums with this checkout after UBT finishes.

    python -B -X utf8 Tools/check_regia_sources.py --target both

Checks Win64 Regia link inputs, including local headers and inline files.
The compiler recorded SHA-256 over the original bytes, so copying an older
timestamp cannot conceal a change. No cache, baseline or source writes.
This checks the linked objects' inputs. It cannot attest an executable,
the cook, generated headers, engine code, compiler flags or C++ layouts.

Exit 0 for a match, 1 for stale inputs, 2 for incomplete or unsupported data.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
from pathlib import Path
import struct
import sys

from check_regia_layout import (EvidenceError, MAX_FILE, MAX_FILES, MAX_TOTAL, MIB,
                                TARGETS, read_bounded, response_names)


def checksum_tables(data: bytes) -> tuple[bytes, bytes]:
    """Find the CodeView C13 string and file checksum tables in an AMD64 object."""
    big = data.startswith(b"\0\0\xff\xff")
    if big:
        machine = struct.unpack_from("<H", data, 6)[0]
        count = struct.unpack_from("<I", data, 44)[0]
        start = 56
    else:
        machine, count = struct.unpack_from("<HH", data)
        start = 20 + struct.unpack_from("<H", data, 16)[0]
    end = start + 40 * count
    if machine != 0x8664 or count > 100_000 or end > len(data):
        raise EvidenceError("unsupported Win64 COFF header")
    tables = {}
    total = 0
    for offset in range(start, end, 40):
        if data[offset:offset + 8] != b".debug$S":
            continue
        size, pos = struct.unpack_from("<II", data, offset + 16)
        stop = pos + size
        total += size
        if pos < end or stop > len(data) or size < 4 or total > len(data) or data[pos:pos+4] != b"\4\0\0\0":
            raise EvidenceError("invalid CodeView symbol section")
        pos += 4
        while pos < stop:
            kind, size = struct.unpack_from("<II", data, pos)
            pos += 8
            if pos + size > stop:
                raise EvidenceError("truncated CodeView subsection")
            if kind in (0xF3, 0xF4):
                if kind in tables or size > 8 * MIB:
                    raise EvidenceError("repeated or oversized file table")
                tables[kind] = data[pos:pos + size]
            pos += (size + 3) & ~3
    if not tables.get(0xF3) or not tables.get(0xF4):
        raise EvidenceError("missing /Z7 CodeView source checksums")
    return tables[0xF3], tables[0xF4]


def local_checksums(data: bytes):
    strings, checks = checksum_tables(data)
    pos = 0
    while pos < len(checks):
        offset, size, kind = struct.unpack_from("<IBB", checks, pos)
        pos += 6
        end = strings.find(b"\0", offset)
        if end < 0 or pos + size > len(checks) or (offset and strings[offset-1]):
            raise EvidenceError("invalid CodeView source entry")
        filename = strings[offset:end].decode("utf-8").replace("\\", "/").casefold()
        _, marker, relative = ("/" + filename).rpartition("/source/regia/")
        # Treat paths in compiler records as labels only. All file reads come
        # from the enumerated local module, regardless of the recorded drive.
        if marker:
            if kind != 3 or size != 32:
                raise EvidenceError(f"expected a SHA-256 checksum for {relative}")
            yield relative, checks[pos:pos + size]
        pos = (pos + size + 3) & ~3


def source_hashes(project: Path):
    root = project / "Source/Regia"
    hashes = {}
    for path in root.rglob("*"):
        if path.suffix.lower() not in {".cpp", ".h", ".inl"}:
            continue
        key = path.relative_to(root).as_posix().casefold()
        if key in hashes or len(hashes) >= MAX_FILES or not path.resolve().is_relative_to(root.resolve()):
            raise EvidenceError(f"unexpected local source {key}")
        hashes[key] = hashlib.sha256(read_bounded(path, MIB)).digest()
    if not any(name.endswith(".cpp") for name in hashes):
        raise EvidenceError("missing Regia C++ sources")
    return hashes


def inspect_target(project: Path, target: str) -> int:
    root = project / "Intermediate/Build/Win64/x64"
    folder, response = (root / p for p in TARGETS[target])
    link = read_bounded(response, 8 * MIB)
    names = response_names(link, target)
    if len(names) > MAX_FILES:
        raise EvidenceError("too many Regia link inputs")
    # The layout reader also supports archived responses from other machines.
    # A live build must never substitute a same-named object from this checkout.
    encoding = "utf-16" if link.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    # UBT names the lexical checkout path when Intermediate is a junction
    # onto a build volume. Only the two exact spellings for this directory
    # are local. Never follow paths supplied by a linker response.
    physical = folder.resolve()
    expected = {physical.as_posix().casefold(), folder.absolute().as_posix().casefold()}
    suffix = "/" + TARGETS[target][0].casefold()
    for line in link.decode(encoding).splitlines():
        directory, _, name = line.strip().strip('"').replace("\\", "/").rpartition("/")
        if name in names and ("/" + directory.casefold()).endswith(suffix) and directory.casefold() not in expected:
            raise EvidenceError(f"foreign Regia link path for {name}")
    objects = [folder / name for name in names]
    sources = source_hashes(project)
    stamps = {p: p.stat().st_mtime_ns for p in objects}
    stale = defaultdict(set)
    covered = set()
    total = records = 0
    for path in objects:
        try:
            data = read_bounded(path, MAX_FILE)
            total += len(data)
            if total > MAX_TOTAL:
                raise EvidenceError("combined Regia objects exceed 1 GiB")
            local = set()
            for name, digest in local_checksums(data):
                records += 1
                local.add(name)
                if sources.get(name) != digest:
                    stale[name].add(path.name)
            unit = path.stem.casefold()
            if not local or (unit in sources and unit not in local):
                raise EvidenceError("missing Regia translation unit evidence")
            covered.update(local)
        except (ValueError, struct.error) as error:
            raise EvidenceError(f"{path.name} - {error}") from error
    if (folder.resolve() != physical or any(path.stat().st_mtime_ns != stamp for path, stamp in stamps.items())
            or link != read_bounded(response, 8 * MIB) or sources != source_hashes(project)):
        raise EvidenceError("inputs changed during inspection, retry after the build")
    missing = sorted(name for name in sources.keys() - covered if name.endswith(".cpp"))
    if missing:
        raise EvidenceError(f"no linked evidence for {', '.join(missing[:8])}")
    for name, owners in sorted(stale.items()):
        print(f"STALE {target} {name} in {', '.join(sorted(owners))}")
    print(f"{'FAIL' if stale else 'PASS'} {target} - {len(objects)} objects, "
          f"{records} compiler checksums, {len(covered)} local files, {len(stale)} stale")
    return int(bool(stale))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--target", choices=[*TARGETS, "both"], default="shipping")
    parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args(argv)
    status = 0
    for target in TARGETS if args.target == "both" else (args.target,):
        try:
            status = max(status, inspect_target(args.project, target))
        except (OSError, EvidenceError) as error:
            print(f"ERROR {target} - {error}", file=sys.stderr)
            status = 2
    if status:
        print("Rebuild the affected Regia targets and recheck before using this build.", file=sys.stderr)
    return status


if __name__ == "__main__":
    raise SystemExit(main())
