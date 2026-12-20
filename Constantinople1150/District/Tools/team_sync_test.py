"""Local regression tests for the read-only branch report. No remote access."""

from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from subprocess import CompletedProcess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import team_sync


class TeamSyncTest(unittest.TestCase):
    def test_shared_paths_include_untracked_and_local_commits(self):
        def git(*args):
            if args[:2] == ("rev-parse", "--verify"):
                return "remote"
            if args[0] == "rev-list":
                return "3\t2"
            if args[0] == "merge-base":
                return "base"
            if args[0] == "ls-files":
                return "New part.cpp\0"
            if args[0] == "diff":
                self.assertIn("--no-renames", args)
                if "base" not in args:
                    return "Street.cpp\0"
                if "remote" in args:
                    return "Street.cpp\0Ação.cpp\0New part.cpp\0New asset.png\0"
                return "Ação.cpp\0"
            self.fail(args)

        with patch.object(team_sync, "git", side_effect=git):
            delta = team_sync.compare("painting", "head", team_sync.edits())
        self.assertEqual((delta.ahead, delta.incoming), (3, 2))
        self.assertEqual(delta.overlap, {"Ação.cpp", "Street.cpp", "New part.cpp"})
        self.assertEqual(delta.files - delta.overlap, {"New asset.png"})

    def test_offline_and_new_branch(self):
        with patch.object(team_sync, "git", side_effect=["here", "yard", "yard\nHEAD\nother\nmain"]) as git, \
             patch.object(team_sync, "edits", return_value=set()), \
             patch.object(team_sync, "compare", side_effect=[
                 team_sync.Difference("main", "a", 1, 0, set(), set()),
                 team_sync.Difference("yard", "b", 0, 0, set(), set()),
                 team_sync.Difference("other", "c", 2, 1, {"fabric"}, set())]), \
             patch.object(team_sync, "describe") as describe, redirect_stdout(StringIO()):
            team_sync.report(False)
        self.assertNotIn("fetch", [call.args[0] for call in git.call_args_list])
        self.assertEqual([call.args[0].name for call in describe.call_args_list], ["main", "yard", "other"])

    def test_no_current_claim_when_fetch_fails(self):
        with patch.object(team_sync, "git", side_effect=RuntimeError("network failed")) as git, \
             self.assertRaisesRegex(RuntimeError, "network failed"):
            team_sync.report(True)
        self.assertEqual(git.call_count, 1)
        self.assertEqual(git.call_args.args[0], "fetch")

    def test_clean_ancestor_skips_diff(self):
        with patch.object(team_sync, "git", side_effect=["ancestor", "4\t0"]) as git:
            change = team_sync.compare("other", "here", {"local"})
        self.assertEqual(change.files, set())
        self.assertEqual(git.call_count, 2)

    def test_offline_json_is_complete_and_has_no_console_preamble(self):
        remote = team_sync.Difference("main", "remote", 0, 1, {"a", "b"}, {"b"})
        output = StringIO()
        with patch.object(team_sync, "git", side_effect=["tip", "HEAD", "main"]) as git, \
             patch.object(team_sync, "edits", return_value={"b"}), \
             patch.object(team_sync, "compare", return_value=remote), redirect_stdout(output):
            team_sync.report(False, as_json=True)
        report = json.loads(output.getvalue())
        self.assertEqual(report["schema"], 1)
        self.assertTrue(report["offline"])
        self.assertIsNone(report["branch"])
        self.assertNotIn("worktrees", report)
        self.assertEqual(report["remotes"][0]["files"], ["a", "b"])
        self.assertEqual(report["remotes"][0]["overlap"], ["b"])
        self.assertNotIn("fetch", [call.args[0] for call in git.call_args_list])

    def test_staged_path_kept_when_restored_on_disk(self):
        with patch.object(team_sync, "git", side_effect=["", "staged\0", "new\0"]) as git:
            self.assertEqual(team_sync.edits(), {"staged", "new"})
        self.assertIn("--cached", git.call_args_list[1].args)
        self.assertIn("--exclude-standard", git.call_args_list[2].args)

    def test_old_git_fallback_preserves_spaces_and_reports_missing_checkout(self):
        older = ("worktree /a folder\nHEAD deadbee\ndetached\n\n"
                 "worktree /other folder\nHEAD c0ffee\nbranch refs/heads/other\n")
        with patch.object(team_sync.subprocess, "run", side_effect=[
                CompletedProcess([], 129, b"", b"unknown option -z"),
                CompletedProcess([], 0, older.encode(), b"")]) as run, \
             patch.object(Path, "exists", return_value=False):
            trees = team_sync.inventory(set())
        self.assertEqual([t.folder.name for t in trees], ["a folder", "other folder"])
        self.assertEqual([t.status for t in trees], ["missing", "missing"])
        self.assertEqual([t.branch for t in trees], ["", "other"])
        self.assertNotIn("-z", run.call_args.args[0])
        self.assertEqual(run.call_args.kwargs["env"]["GIT_OPTIONAL_LOCKS"], "0")

    def test_sibling_handoffs_without_current_edits_or_private_paths(self):
        with TemporaryDirectory() as home:
            roots = [Path(home) / part for part in ("integrator", "first tree", "second")]
            for root in roots:
                (root / ".git").mkdir(parents=True)
            first, second = roots[1:]
            for folder in (first, second):
                (folder / "Ação.cpp").write_bytes(b"unchanged handoff")
                (folder / "new part.cpp").write_bytes(folder.name.encode())
            (second / "old").write_bytes(b"reintroduced")
            listing = ("worktree " + str(roots[0]) + "\0HEAD a\0branch refs/heads/main\0\0"
                       "worktree " + str(first) + "\0HEAD a\0branch refs/heads/one\0locked private reason\0\0"
                       "worktree " + str(second) + "\0HEAD a\0detached\0\0")

            def git(*args, cwd=None):
                if args[0] == "worktree":
                    return listing
                self.assertIn(cwd, roots[1:])
                if args[0] == "ls-files":
                    return "new part.cpp\0"
                self.assertEqual(args[0], "diff")
                return "Ação.cpp\0old\0gone\0"

            with patch.object(team_sync, "ROOT", roots[0]), patch.object(team_sync, "git", side_effect=git):
                local = team_sync.local_report(set())
            self.assertEqual(local["overlaps"], [dict(left=1, right=2, identical=["Ação.cpp", "gone"],
                                                      different=["new part.cpp", "old"], unknown=[])])
            self.assertTrue(local["worktrees"][0]["current"])
            self.assertTrue(local["worktrees"][1]["locked"])
            self.assertIsNone(local["worktrees"][2]["branch"])
            self.assertNotIn(Path(home).name, json.dumps(local))
            self.assertNotIn("private reason", json.dumps(local))

    def test_committed_and_uncommitted_edits_use_pair_merge_base(self):
        trees = [team_sync.Worktree(Path("a"), "first", "123", False, "ok", set()),
                 team_sync.Worktree(Path("b"), "second", "456", False, "ok", {"same"}),
                 team_sync.Worktree(Path("c"), "", "123", False, "unavailable", set())]
        with patch.object(team_sync, "inventory", return_value=trees), \
             patch.object(team_sync, "git", side_effect=["base", "same\0other\0", "other\0"]) as git, \
             patch.object(team_sync, "fingerprint", side_effect=[None, None, ("file", "a"), ("file", "a")]):
            local = team_sync.local_report(set())
        self.assertEqual(git.call_args_list[0].args, ("merge-base", "123", "456"))
        self.assertEqual(local["overlaps"][0]["unknown"], ["other"])
        self.assertEqual(local["overlaps"][0]["identical"], ["same"])
        self.assertEqual(local["worktrees"][2]["status"], "unavailable")

    def test_unrelated_heads_do_not_hide_dirty_overlap(self):
        trees = [team_sync.Worktree(Path(name), name, name, False, "ok", {"shared"}) for name in ("a", "b")]
        with patch.object(team_sync, "inventory", return_value=trees), \
             patch.object(team_sync, "git", side_effect=RuntimeError("no merge base")), \
             patch.object(team_sync, "fingerprint", side_effect=[("file", "a"), ("file", "b")]):
            pair = team_sync.local_report(set())["overlaps"][0]
        self.assertTrue(pair["incomplete"])
        self.assertEqual(pair["different"], ["shared"])

    def test_unknown_if_outside_tree_or_changing_during_read(self):
        with TemporaryDirectory() as home:
            root = Path(home)
            source = root / "work.cpp"
            source.write_bytes(b"v1")
            before = source.stat()
            source.write_bytes(b"revised")
            with patch.object(Path, "lstat", side_effect=[before, source.stat()]):
                self.assertIsNone(team_sync.fingerprint(root, source.name))
            self.assertIsNone(team_sync.fingerprint(root, "../other.cpp"))
            (root / "submodule").mkdir()
            self.assertIsNone(team_sync.fingerprint(root, "submodule"))


if __name__ == "__main__":
    unittest.main()
