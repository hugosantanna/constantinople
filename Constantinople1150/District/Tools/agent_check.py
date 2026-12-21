"""Fast offline checks for a source checkout. No engine, bake or virtual environment.

    python -B -X utf8 Constantinople1150/District/Tools/agent_check.py [--json]

Run the printed command from the repository root for a full failure trace.
This checks sources and test fixtures. It cannot certify a build or a walk.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
TOOLS = Path("Constantinople1150/District/Tools")
ATLAS = Path("Constantinople1150/Interface/atlas.py")


@dataclass(frozen=True)
class Suite:
    name: str
    script: str
    remedy: str
    args: tuple[str, ...] = ()


# Explicit commands only. In particular, never discover tests by running every
# script in Tools. The editor suite uses mock responses, the scene uses fixtures.
SUITES = (
    Suite("yard-evidence", "YardEvidenceTest.ps1", "Compare the native exercise catalogue with YardEvidence.ps1."),
    Suite("yard-receipts", "YardRunTest.ps1", "Review the launch and failure records in YardRun.ps1."),
    Suite("longsword", "Longsword/prepare_test.py", "Check the Rosette master, import tags and playable hand spacing."),
    Suite("district-inspection", "InterfaceWalkTest.ps1", "Check isolated routes, locales and image evidence."),
    Suite("first-hill-menu", "FirstHillMenuTest.ps1", "Check First Hill modes, private profiles and the package stamp."),
    Suite("private-cook", "CookReceiptTest.ps1", "Check the First Hill cook receipt and preservation safeguards."),
    Suite("vault-launcher", "BellVaultTest.ps1", "Check Bell Vault loadouts, isolated sessions and build stamps."),
    Suite("runner", "agent_check_test.py", "Check the offline runner, command list and report format."),
    Suite("sync", "team_sync_test.py", "Check branch, worktree and shared path handling in team_sync.py."),
    Suite("layout-reader", "check_regia_layout.py", "Check the CodeView reader against the synthetic objects.",
          ("--self-test",)),
    Suite("source-reader", "check_regia_sources_test.py", "Check compiler source checksums against synthetic objects."),
    Suite("editor-selection", "editor_selection_test.py", "Check the mocked editor selection protocol."),
    Suite("scene-lookup", "scene_lookup_test.py", "Check actor grouping, bounds and recipe references.",
          ("LookupTest", "ReferenceTest")),
    Suite("arrival-text", "arrival_textcheck.py", "Compare the bilingual arrival register, input hints and headings."),
    Suite("texture-boundaries", "surface_policy_test.py", "Check tiling wood and bounded mosaics."),
    Suite("map-guidance", "guide_layout_test.py", "Check city and First Hill map pins, callouts and controls."),
    Suite("street-text", "street_textcheck.py", "Check dialogue pairs, role assignments and subtitle lengths."),
    Suite("street-reader", "street_textcheck_test.py", "Compare the dialogue reader with its fixtures."),
    Suite("chapter-balance", "chapter_balance_test.py", "Check encounter totals and their report format."),
    Suite("chapter-studies", "chapter_studies_test.py", "Check image evidence, labels and relative paths."),
    Suite("yard-balance", "yard_balance_test.py", "Check duel pairing totals and the balance reader."),
    Suite("vault-balance", "vault_balance_test.py", "Check the Bell Vault trials, input delays and combat time comparisons."),
    Suite("crypt-balance", "crypt_balance_test.py", "Check room rolls, pilot settings and paired deposits."),
    Suite("crypt-receipts", "crypt_receipt_test.py", "Check both home chest slots, returns and upgrade receipts."),
    Suite("crypt-progress", "crypt_progress_test.py", "Check the four guardian drops and a resident carried between builds."),
    Suite("daphne-receipts", "daphne_receipt_test.py", "Check both palace paths, defeat and retreat."),
    Suite("hill-stations", "check_hill_routes_test.py", "Keep the Vines Lane and Mese workstations independent."),
    Suite("hunt-balance", "yard_hunt_balance_test.py", "Check the creature roster and hunt report reader."),
    Suite("strikes", "yard_strikes_test.py", "Check contact frames, health changes and weapon cues."),
    Suite("interface", "atlas.py", "Review the screen definitions and atlas diagnostics.", ("check", "--json")),
    Suite("interface-publishing", "atlas_test.py", "Check styles, screenshot receipts and review archives."),
    Suite("interface-steps", "steps_test.py", "Check input timing, receipts and peer selection."),
    Suite("interface-art", "artwork_test.py", "Check guide artwork and the development launcher inventory."),
    Suite("interface-book", "sourcebook_test.py", "Check code links, source snapshots and export safety."),
    Suite("interface-feedback", "feedback_test.py", "Check merged reviews, conflicting decisions and stale images."),
    Suite("interface-pieces", "pieces_test.py", "Check gallery order, item labels, equipment slots and rotation frames."),
    Suite("interface-illustrations", "illustrate_test.py", "Check exported previews against the native screen, frame, size and hashes."),
)


def shell() -> str | None:
    return next((name for name in ("pwsh", "powershell.exe") if shutil.which(name)), None)


def check(suite: Suite, root: Path, powershell: str | None, timeout: int) -> dict:
    start = perf_counter()
    script = (ATLAS.parent if suite.name.startswith("interface") else TOOLS) / suite.script
    ps = script.suffix == ".ps1"
    prefix = [powershell or "pwsh", "-NoProfile", "-NonInteractive", "-File"] if ps else [
        "python", "-B", "-E", "-S", "-X", "utf8"]
    command = [*prefix, script.as_posix(), *suite.args]

    def result(status: str, detail: str, code: int | None = None) -> dict:
        return dict(name=suite.name, status=status, elapsed_ms=round((perf_counter() - start) * 1000),
                    command=command, exit_code=code, detail=detail)

    if ps and not powershell:
        return result("skipped", "PowerShell is optional. Install pwsh to run this suite.")
    if not (root / script).is_file():
        return result("missing", f"Restore {script.as_posix()} from the matching checkout.")

    # Keep the public report independent of workstation paths, environment and
    # private fixture contents. Raw child output is available by rerunning one command.
    argv = command if ps else [sys.executable, *command[1:]]
    try:
        run = subprocess.run(argv, cwd=root, stdin=subprocess.DEVNULL, capture_output=True,
                             encoding="utf-8", errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired:
        return result("timeout", f"Exceeded {timeout}s. Run the suite alone to locate the delay.")
    except OSError:
        return result("error", f"Could not start {command[0]}. Check its installation and permissions.")
    output = run.stdout + "\n" + run.stderr
    if run.returncode:
        failure = re.search(r"^(?:FAIL|ERROR): (test_\w+)\b", output, re.M)
        detail = (failure[1] + ". " if failure else "") + suite.remedy
        return result("failed", detail, run.returncode)
    detail = ""
    if script == ATLAS:
        try:
            data = json.loads(run.stdout)
        except ValueError:
            data = None
        if not isinstance(data, dict) or data.get("ok") is not True:
            return result("failed", "Atlas did not confirm success. " + suite.remedy, 0)
    elif suite.script.endswith("_test.py"):
        count = re.search(r"^Ran ([1-9]\d*) tests? in ", output, re.M)
        if not count or "OK" not in output.splitlines():
            return result("failed", "Missing completed unit tests. " + suite.remedy, 0)
        detail = f"{count[1]} tests"
    elif not re.search(r"^PASS\b", output, re.M):
        return result("failed", "Missing PASS marker. " + suite.remedy, 0)
    elif ps or suite.name == "street-text":
        count = re.search(r"^PASS ([1-9]\d*)\b", output, re.M)
        if not count:
            return result("failed", "Expected a positive count. " + suite.remedy, 0)
        detail = count[1] + (" tests" if ps else " text pairs")
    return result("passed", detail, 0)


def report(root: Path = ROOT, timeout: int = 30) -> dict:
    start = perf_counter()
    powershell = shell()
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda s: check(s, root, powershell, timeout), SUITES))
    passed = sum(item["status"] == "passed" for item in results)
    skipped = sum(item["status"] == "skipped" for item in results)
    failed = len(results) - passed - skipped
    return dict(schema=1, ok=failed == 0, elapsed_ms=round((perf_counter() - start) * 1000),
                passed=passed, skipped=skipped, failed=failed, suites=results)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--json", action="store_true", help="Print one JSON report, including failed checks")
    parser.add_argument("--timeout", type=int, default=30, help="Seconds per suite (default 30)")
    args = parser.parse_args(argv)
    if args.timeout < 1:
        parser.error("--timeout must be a positive number of seconds")
    data = report(timeout=args.timeout)
    if args.json:
        print(json.dumps(data, indent=2))
    else:
        for row in data["suites"]:
            print(f"{row['status'].upper():8} {row['name']:18} {row['elapsed_ms']:5} ms  {row['detail']}".rstrip())
            if row["status"] not in ("passed", "skipped"):
                print("  " + " ".join(row["command"]))
        print(f"Offline checks in {data['elapsed_ms']} ms. {data['passed']} passed, "
              f"{data['skipped']} skipped, {data['failed']} failed.")
    return 0 if data["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
