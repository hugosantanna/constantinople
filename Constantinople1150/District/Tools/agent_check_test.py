"""Offline tests of the suite runner. No subprocess, editor or package required."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

import agent_check as runner


SCRIPTS = {suite.name: suite for suite in runner.SUITES}
PRIVATE = "C:/Users/private/worktree"


def completed(output="Ran 1 test in 0.01s\nOK\n", exit_code=0):
    return subprocess.CompletedProcess([], exit_code, output, PRIVATE)


class AgentCheckTests(unittest.TestCase):
    def setUp(self):
        def mock(target, **kwargs):
            item = patch(target, **kwargs)
            self.addCleanup(item.stop)
            return item.start()

        self.process = mock("subprocess.run", return_value=completed())
        self.present = mock("pathlib.Path.is_file", return_value=True)
        self.exists = mock("pathlib.Path.exists", return_value=True)
        self.which = mock("shutil.which", return_value=None)

    def check(self, name, shell=None):
        return runner.check(SCRIPTS[name], Path(PRIVATE), shell, 7)

    def test_python_uses_current_interpreter_and_relative_script(self):
        self.process.return_value = completed("Ran 9 tests in 0.02s\nOK")
        result = self.check("scene-lookup")
        args = self.process.call_args
        self.assertEqual(result["detail"], "9 tests")
        self.assertEqual(args.args[0][0], sys.executable)
        self.assertEqual(args.args[0][-2:], ["LookupTest", "ReferenceTest"])
        self.assertIn("-B", args.args[0])
        self.assertIn("-S", args.args[0])
        self.assertEqual(args.kwargs["timeout"], 7)
        self.assertFalse(args.kwargs.get("shell"))
        self.assertEqual(result["command"][0], "python")
        self.assertNotIn(PRIVATE, json.dumps(result))

    def test_powershell_optional_with_windows_fallback(self):
        self.assertIsNone(runner.shell())
        self.assertEqual(self.check("yard-evidence")["status"], "skipped")
        self.process.assert_not_called()
        self.which.side_effect = lambda name: PRIVATE if name == "powershell.exe" else None
        self.process.return_value = completed("PASS 85 synthetic Yard evidence tests")
        row = self.check("yard-evidence", runner.shell())
        self.assertEqual(row["detail"], "85 tests")
        self.assertEqual(row["command"][0], "powershell.exe")
        self.assertIn("-NoProfile", row["command"])
        self.assertNotIn(PRIVATE, json.dumps(row))

    def test_missing_required_including_interface_and_receipt_suites(self):
        self.present.return_value = False
        self.exists.return_value = False
        self.assertEqual(self.check("interface")["status"], "missing")
        self.assertEqual(self.check("interface-steps")["status"], "missing")
        self.assertEqual(self.check("street-text")["status"], "missing")
        for suite in ("crypt-balance", "crypt-receipts", "crypt-progress", "daphne-receipts"):
            with self.subTest(suite=suite):
                self.assertEqual(self.check(suite)["status"], "missing")
        self.assertEqual(self.check("yard-receipts", "pwsh")["status"], "missing")
        self.exists.return_value = True
        self.assertEqual(self.check("yard-receipts", "pwsh")["status"], "missing")
        self.process.assert_not_called()

    def test_existing_atlas_requires_positive_json_and_clean_exit(self):
        for payload, code, status in [('{"ok":true}', 0, "passed"), ('{"ok":true}', 2, "failed"),
                                      ('{"ok":false}', 0, "failed"), ("{}", 0, "failed"),
                                      ("null", 0, "failed"), (PRIVATE, 0, "failed")]:
            with self.subTest(payload=payload, code=code):
                self.process.return_value = completed(payload, code)
                row = self.check("interface")
                self.assertEqual(row["status"], status)
                self.assertEqual(row["command"][-3:], ["Constantinople1150/Interface/atlas.py", "check", "--json"])
                self.assertNotIn(PRIVATE, json.dumps(row))

    def test_timeout_and_launch_error_distinct(self):
        self.process.side_effect = [subprocess.TimeoutExpired([PRIVATE], 7), OSError(PRIVATE)]
        timeout, error = self.check("sync"), self.check("layout-reader")
        self.assertEqual(timeout["status"], "timeout")
        self.assertIn("7s", timeout["detail"])
        self.assertEqual(error["status"], "error")
        self.assertNotIn(PRIVATE, json.dumps([timeout, error]))

    def test_all_results_preserved_after_failure(self):
        def run(args, **kwargs):
            return completed("PASS CodeView") if "--self-test" in args else completed(f"FAIL: test_selection ({PRIVATE})\n", 1)

        self.process.side_effect = run
        with patch.object(runner, "SUITES", [SCRIPTS["sync"], SCRIPTS["layout-reader"]]):
            report = runner.report(Path(PRIVATE))
        self.assertEqual((report["passed"], report["failed"]), (1, 1))
        self.assertFalse(report["ok"])
        self.assertNotIn(PRIVATE, json.dumps(report))
        self.assertIn("test_selection", json.dumps(report))
        self.assertEqual([row["name"] for row in report["suites"]], ["sync", "layout-reader"])
        self.assertTrue(all(row["elapsed_ms"] >= 0 for row in report["suites"]))

    def test_empty_success_cannot_hide_missing_checks(self):
        for name in ("sync", "arrival-text", "street-text", "yard-evidence"):
            with self.subTest(name=name):
                self.process.return_value = completed("")
                self.assertEqual(self.check(name, "pwsh")["status"], "failed")
        self.process.return_value = completed("Ran 0 tests in 0s\nOK")
        self.assertEqual(self.check("sync")["status"], "failed")
        self.process.return_value = completed("PASS 0 EN/pt-BR pairs")
        self.assertEqual(self.check("street-text")["status"], "failed")

    def test_no_shell_does_not_skip_python_checks(self):
        with patch.object(runner, "SUITES", [SCRIPTS["sync"], SCRIPTS["yard-evidence"]]):
            data = runner.report(Path(PRIVATE))
        self.assertTrue(data["ok"])
        self.assertEqual((data["passed"], data["skipped"], data["failed"]), (1, 1, 0))
        self.process.assert_called_once()

    def test_json_stdout_and_exit_status(self):
        for present, status in ((True, 0), (False, 1)):
            self.present.return_value = present
            with patch.object(runner, "SUITES", [SCRIPTS["sync"]]), redirect_stdout(StringIO()) as output:
                self.assertEqual(runner.main(["--json"]), status)
            data = json.loads(output.getvalue())
            self.assertEqual(data["schema"], 1)
            self.assertEqual(data["ok"], present)
            self.assertNotIn(PRIVATE, output.getvalue())

    def test_rejects_custom_commands_and_unbounded_time(self):
        for args in (["--exec", "other.py"], ["--timeout", "0"], ["--timeout", "-1"]):
            with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                runner.main(args)
        self.process.assert_not_called()


if __name__ == "__main__":
    unittest.main()
