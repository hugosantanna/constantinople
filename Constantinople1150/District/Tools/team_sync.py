"""Compare the current work with the team without applying any changes."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]


def git(*args: str) -> str:
    # Report paths only. Suppress repeated checkout EOL notices while
    # preserving the user's configured checks on every write.
    flags = ["-c", "core.safecrlf=false"] if args[0] == "diff" else []
    process = subprocess.run(["git", *flags, *args], cwd=ROOT, stdout=subprocess.PIPE)
    if process.returncode:
        raise RuntimeError(f"Git {args[0]} failed ({process.returncode})")
    return process.stdout.decode("utf-8", errors="replace").rstrip("\n")


def paths(*args: str) -> set[str]:
    return set(filter(None, git(*args).split("\0")))


def edits() -> set[str]:
    # Include renames as delete + add so both halves take part in comparisons.
    return (paths("diff", "--no-renames", "--name-only", "-z", "HEAD", "--") |
            paths("ls-files", "--others", "--exclude-standard", "-z"))


@dataclass
class Difference:
    name: str
    commit: str
    ahead: int
    incoming: int
    files: set[str]
    overlap: set[str]


def compare(name: str, head: str, local_edits: set[str]) -> Difference:
    tip = git("rev-parse", "--verify", "refs/remotes/origin/" + name + "^{commit}")
    local, incoming = map(int, git("rev-list", "--count", "--left-right", head + "..." + tip).split())
    files, overlap = set(), set()
    if incoming:
        base = git("merge-base", head, tip)
        files = paths("diff", "--no-renames", "--name-only", "-z", base, tip, "--")
        own = paths("diff", "--no-renames", "--name-only", "-z", base, head, "--") | local_edits
        overlap = files & own
    return Difference(name, tip, local, incoming, files, overlap)


def describe(change: Difference) -> None:
    print(f"origin/{change.name}   {change.commit[:10]}   {change.ahead} local commits   "
          f"{change.incoming} incoming   {len(change.files)} paths   {len(change.overlap)} shared")
    if not change.incoming:
        return
    print("  " + git("show", "-s", "--format=%an | %s", change.commit))
    for filename in sorted(change.overlap):
        print("  * " + filename)
    other = sorted(change.files - change.overlap)
    for filename in other[:6]:
        print("    " + filename)
    if len(other) > 6:
        print(f"    ... and {len(other) - 6} more")


def report(fetch: bool) -> None:
    if fetch:
        git("fetch", "--no-tags", "--no-write-fetch-head", "--no-recurse-submodules", "origin",
            "refs/heads/*:refs/remotes/origin/*")
    else:
        print("Offline comparison using cached tracking refs")
    head = git("rev-parse", "HEAD")
    current = git("branch", "--show-current")
    work = edits()
    print(f"{current or 'detached'}   {head[:10]}   {len(work)} uncommitted paths")
    branches = git("for-each-ref", "--sort=-committerdate", "--format=%(refname:strip=3)",
                   "refs/remotes/origin/").splitlines()
    if "main" not in branches:
        raise RuntimeError("No origin/main tracking ref. Check the remote and fetch again.")
    order = ["main"] + [name for name in branches if name not in {"main", "HEAD"}]
    seen = set()
    for name in order:
        delta = compare(name, head, work)
        # Cover every tracking ref, including new branches that have not
        # reached main. Quietly group aliases and already-integrated history.
        if name in ("main", current) or (delta.incoming and delta.commit not in seen):
            describe(delta)
        seen.add(delta.commit)
    print("Review shared paths (*). The working tree, index and local branches are unchanged.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Compare existing tracking refs only")
    try:
        report(not parser.parse_args().offline)
    except (OSError, RuntimeError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
