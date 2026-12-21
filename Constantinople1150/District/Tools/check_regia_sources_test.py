"""Synthetic COFF checks for check_regia_sources.py. No build or engine required."""

from contextlib import redirect_stderr, redirect_stdout
import hashlib
from io import StringIO
import os
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch

import check_regia_sources as guard


def obj(files, *, big=False, kind=3, offset=None):
    """Put file checksums before their string table, as in a /Z7 object."""
    def subsection(code, payload):
        return struct.pack("<II", code, len(payload)) + payload + bytes(-len(payload) % 4)

    names, checks = b"\0", b""
    for name, value in files.items():
        index = len(names) if offset is None else offset
        names += name.encode() + b"\0"
        checks += struct.pack("<IBB", index, 32, kind) + hashlib.sha256(value).digest() + b"\0\0"
    symbols = struct.pack("<I", 4) + subsection(0xF4, checks) + subsection(0xF3, names)
    header = (struct.pack("<HHHH36xI8x", 0, 0xffff, 2, 0x8664, 1) if big
              else struct.pack("<HH16x", 0x8664, 1))
    section = struct.pack("<8s8xII16x", b".debug$S", len(symbols), len(header) + 40)
    return header + section + symbols


class SourceGuardTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.project = Path(temporary.name).resolve() / "scratch district"
        self.root = self.project / "Intermediate/Build/Win64/x64"
        self.src = self.project / "Source/Regia"
        self.src.mkdir(parents=True)
        self.files = {"A.cpp": b"int a=1;\r\n", "B.cpp": b"int b=1;\r\n",
                      "Shared.h": b"int shared;\n", "Guide.inl": b"int index;\n"}
        for name, content in self.files.items():
            (self.src / name).write_bytes(content)
        for target, (folder, response) in guard.TARGETS.items():
            path = self.root / response
            path.parent.mkdir(parents=True, exist_ok=True)
            (self.root / folder).mkdir(parents=True, exist_ok=True)
            inputs = [self.unit(target, unit).as_posix() for unit in ("A", "B")]
            path.write_text("".join(f'"{name}"\n' for name in inputs + ["Engine/Core/Unrelated.obj"]),
                            encoding="utf-16" if target == "development" else "utf-8-sig")
            self.unit(target, "A").write_bytes(obj(self.records("A"), big=True))
            self.unit(target, "B").write_bytes(obj(self.records("B")))

    def unit(self, target="shipping", unit="A"):
        return self.root / guard.TARGETS[target][0] / (unit + ".cpp.obj")

    def records(self, unit):
        prefix = "C:\\other worktree\\SOURCE\\Regia\\"
        return {prefix + unit + ".cpp": self.files[unit + ".cpp"],
                prefix + "SHARED.h": self.files["Shared.h"],
                prefix + "Guide.inl": self.files["Guide.inl"],
                "Engine/Source/Core.h": b"outside module"}

    def run_guard(self, status=0, target="both"):
        output = StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            code = guard.main(["--project", str(self.project), "--target", target])
        self.assertEqual(code, status, output.getvalue())
        return output.getvalue()

    def test_linked_inputs_only_and_mixed_coff(self):
        self.unit(unit="Orphan").write_bytes(b"unlinked")
        text = self.run_guard()
        for target in guard.TARGETS:
            self.assertIn(f"PASS {target} - 2 objects, 6 compiler checksums, 4 local files", text)

    def test_older_same_size_edit_is_stale_and_left_untouched(self):
        source = self.src / "A.cpp"
        source.write_bytes(b"int a=2;\r\n")
        os.utime(source, (1_000_000_000, 1_000_000_000))
        self.assertLess(source.stat().st_mtime_ns, self.unit().stat().st_mtime_ns)
        before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in self.project.rglob("*") if p.is_file()}
        text = self.run_guard(1)
        self.assertIn("STALE shipping a.cpp in A.cpp.obj", text)
        self.assertIn("STALE development a.cpp in A.cpp.obj", text)
        self.assertEqual(before, {p: (p.read_bytes(), p.stat().st_mtime_ns)
                                  for p in self.project.rglob("*") if p.is_file()})

    def test_one_stale_consumer_suffices(self):
        rows = self.records("B")
        for name in rows:
            if name.endswith((".h", ".inl")):
                rows[name] = b"old"
        self.unit(unit="B").write_bytes(obj(rows))
        text = self.run_guard(1)
        self.assertIn("STALE shipping shared.h in B.cpp.obj", text)
        self.assertIn("STALE shipping guide.inl in B.cpp.obj", text)
        self.assertIn("PASS development", text)
        self.assertNotIn("in A.cpp.obj", text)

    def test_no_fallback_when_link_evidence_is_missing(self):
        path = self.root / guard.TARGETS["shipping"][1]
        path.unlink()
        self.run_guard(2)
        path.write_text('"Engine/Unrelated.obj"\n', encoding="utf8")
        self.run_guard(2)
        path.write_text(f'"{self.unit().as_posix()}"\n', encoding="utf8")
        self.assertIn("no linked evidence for b.cpp", self.run_guard(2))
        self.unit().unlink()
        self.run_guard(2)

    def test_local_build_can_live_on_a_different_volume(self):
        folder = self.root / guard.TARGETS["shipping"][0]
        actual = Path.resolve
        physical = self.project.parent / "separate volume" / guard.TARGETS["shipping"][0]
        def redirected(path, *args, **kwargs):
            if path == folder:
                return physical
            return actual(path, *args, **kwargs)
        with patch.object(Path, "resolve", redirected):
            self.assertIn("PASS shipping", self.run_guard(0))
            rsp = self.root / guard.TARGETS["shipping"][1]
            before = rsp.read_text(encoding="utf-8-sig")
            rsp.write_text(before.replace(folder.as_posix(), physical.as_posix()), encoding="utf8")
            self.assertIn("PASS shipping", self.run_guard(0))
            rsp.write_text(before.replace(self.root.as_posix(), "E:/other/build/x64", 1), encoding="utf8")
            self.assertIn("foreign Regia link path", self.run_guard(2))

    def test_foreign_link_cannot_use_same_named_local_object(self):
        path = self.root / guard.TARGETS["shipping"][1]
        text = path.read_text(encoding="utf-8-sig")
        path.write_text(text.replace(self.root.as_posix(), "E:/another/build/x64", 1), encoding="utf8")
        self.assertIn("foreign Regia link path for A.cpp.obj", self.run_guard(2))

    def test_wrong_source_or_incomplete_compiler_record(self):
        rows = self.records("A")
        for bad in (b"", obj(rows)[:-1], obj(rows, kind=1), obj(rows, offset=99999),
                    obj(self.records("B")), obj({"Engine/Source/Other.cpp": b""}),
                    obj(rows).replace(b".debug$S", b".debug$T")):
            self.unit().write_bytes(bad)
            with self.subTest(length=len(bad)):
                self.assertIn("ERROR shipping", self.run_guard(2, "shipping"))

    def test_source_changed_during_inspection(self):
        original = guard.local_checksums

        def change_during_scan(data):
            (self.src / "Shared.h").write_bytes(b"mid-scan change")
            yield from original(data)

        with patch.object(guard, "local_checksums", change_during_scan):
            self.assertIn("inputs changed during inspection", self.run_guard(2, "shipping"))


if __name__ == "__main__":
    unittest.main()
