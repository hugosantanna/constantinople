"""Local regression tests for the read-only branch report. No remote access."""

from contextlib import redirect_stdout
from io import StringIO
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


if __name__ == "__main__":
    unittest.main()
