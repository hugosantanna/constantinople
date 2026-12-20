"""Compare the current work with the team without applying any changes."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from functools import cache
from hashlib import sha256
from itertools import combinations
import json
import os
from pathlib import Path
import stat
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]


def git(*args: str, cwd: Path | None = None) -> str:
    # Report paths only. Suppress repeated checkout EOL notices while
    # preserving the user's configured checks on every write.
    flags = ["-c", "core.safecrlf=false"] if args[0] == "diff" else []
    # Do not let an inspection refresh another contributor's index.
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_NO_LAZY_FETCH="1")
    process = subprocess.run(["git", *flags, *args], cwd=cwd or ROOT, env=env,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if process.returncode:
        if args == ("worktree", "list", "--porcelain", "-z") and process.returncode == 129:
            # Older Git has only the line-oriented porcelain format.
            return "\0".join(git("worktree", "list", "--porcelain").splitlines())
        sys.stderr.write(process.stderr.decode("utf-8", errors="replace"))
        raise RuntimeError(f"Git {args[0]} failed ({process.returncode})")
    if args[0] == "fetch" and process.stderr:
        sys.stderr.write(process.stderr.decode("utf-8", errors="replace"))
    return process.stdout.decode("utf-8", errors="replace").rstrip("\n")


def paths(*args: str, cwd: Path | None = None) -> set[str]:
    output = git(*args) if cwd is None else git(*args, cwd=cwd)
    return set(filter(None, output.split("\0")))


def edits(cwd: Path | None = None) -> set[str]:
    # Include renames as delete + add so both halves take part in comparisons.
    # Keep staged changes even if the working copy was edited back to HEAD.
    return (paths("diff", "--no-renames", "--name-only", "-z", "HEAD", "--", cwd=cwd) |
            paths("diff", "--cached", "--no-renames", "--name-only", "-z", "HEAD", "--", cwd=cwd) |
            paths("ls-files", "--others", "--exclude-standard", "-z", cwd=cwd))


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


@dataclass
class Worktree:
    folder: Path
    branch: str
    head: str
    locked: bool
    status: str
    dirty: set[str]


def inventory(local_edits: set[str]) -> list[Worktree]:
    result = []
    records = git("worktree", "list", "--porcelain", "-z")
    for record in records.rstrip("\0").split("\0\0"):
        fields = {}
        for line in record.split("\0"):
            key, _, value = line.partition(" ")
            fields[key] = value
        folder = Path(fields["worktree"])
        branch = fields.get("branch", "").removeprefix("refs/heads/")
        head = fields.get("HEAD", "")
        dirty = set()
        if "bare" in fields:
            status = "bare"
        elif "prunable" in fields or not (folder / ".git").exists():
            status = "missing"
        elif not head or not head.strip("0"):
            status = "unborn"
        else:
            try:
                dirty = local_edits if folder == ROOT else edits(folder)
                status = "ok"
            except (OSError, RuntimeError):
                status = "unavailable"
        result.append(Worktree(folder, branch, head, "locked" in fields, status, dirty))
    return result


def fingerprint(folder: Path, name: str) -> tuple[str, str] | None:
    """Compare bytes on disk. Report unreadable and changing files as unknown."""
    path = folder / name
    try:
        # A tracked directory may have been replaced by an external link.
        if not path.parent.resolve().is_relative_to(folder.resolve()):
            return None
        info = path.lstat()
    except FileNotFoundError:
        return "deleted", ""
    except (OSError, RuntimeError):
        return None
    try:
        if stat.S_ISLNK(info.st_mode):
            return "link", os.readlink(path)
        if not stat.S_ISREG(info.st_mode):
            return None
        digest = sha256()
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
        after = path.lstat()
        if (info.st_ino, info.st_mtime_ns, info.st_size) != (after.st_ino, after.st_mtime_ns, after.st_size):
            return None
        return "file", digest.hexdigest()
    except OSError:
        return None


def local_report(local_edits: set[str]) -> dict:
    """Compare every pair, including siblings when the integrator is clean."""
    trees = inventory(local_edits)

    @cache
    def base_of(first: str, second: str) -> str:
        return first if first == second else git("merge-base", first, second)

    @cache
    def committed(base: str, tip: str) -> set[str]:
        if base == tip:
            return set()
        return paths("diff", "--no-renames", "--name-only", "-z", base, tip, "--")

    # Cache only within a single observation. Identical handoffs are common.
    content = cache(fingerprint)
    entries = [dict(id=i, current=t.folder == ROOT, branch=t.branch or None, head=t.head or None,
                    locked=t.locked, status=t.status, edits=sorted(t.dirty))
               for i, t in enumerate(trees)]
    overlaps = []
    for i, j in combinations(range(len(trees)), 2):
        a, b = trees[i], trees[j]
        if a.status != "ok" or b.status != "ok":
            continue
        changes = dict(left=i, right=j, identical=[], different=[], unknown=[])
        try:
            base = base_of(*sorted((a.head, b.head)))
            left = a.dirty | committed(base, a.head)
            right = b.dirty | committed(base, b.head)
        except (OSError, RuntimeError):
            # An orphan branch may not share a starting point with the rest.
            changes["incomplete"] = True
            left, right = a.dirty, b.dirty
        shared = sorted(left & right)
        for name in shared:
            before, after = content(a.folder, name), content(b.folder, name)
            if before is None or after is None:
                changes["unknown"].append(name)
            elif before == after:
                changes["identical"].append(name)
            else:
                changes["different"].append(name)
        if changes.get("incomplete") or shared:
            overlaps.append(changes)
    return dict(worktrees=entries, overlaps=overlaps)


def describe_worktrees(local: dict) -> None:
    print("Local worktrees (working copies, including untracked files)")
    for tree in local["worktrees"]:
        flags = [key for key in ("current", "locked") if tree[key]]
        if tree["status"] != "ok":
            flags.append(tree["status"])
        else:
            flags.append(f"{len(tree['edits'])} uncommitted paths")
        print(f"  [{tree['id']}] {tree['branch'] or 'detached'}   {(tree['head'] or '')[:10]}   "
              + ", ".join(flags))
    for pair in local["overlaps"]:
        print(f"  [{pair['left']}] and [{pair['right']}]   {len(pair['different'])} differing   "
              f"{len(pair['identical'])} identical   {len(pair['unknown'])} unreadable")
        if pair.get("incomplete"):
            print("    Incomplete history comparison. Only uncommitted paths compared.")
        for kind, mark in (("different", "*"), ("unknown", "?"), ("identical", "=")):
            for filename in pair[kind]:
                print(f"    {mark} {filename}")


def report(fetch: bool, *, worktrees: bool = False, as_json: bool = False) -> None:
    if fetch:
        git("fetch", "--no-tags", "--no-write-fetch-head", "--no-recurse-submodules", "origin",
            "refs/heads/*:refs/remotes/origin/*")
    elif not as_json:
        print("Offline comparison using cached tracking refs")
    head = git("rev-parse", "HEAD")
    current = git("rev-parse", "--abbrev-ref", "HEAD")
    if current == "HEAD":
        current = ""
    work = edits()
    if not as_json:
        print(f"{current or 'detached'}   {head[:10]}   {len(work)} uncommitted paths")
    branches = git("for-each-ref", "--sort=-committerdate", "--format=%(refname:strip=3)",
                   "refs/remotes/origin/").splitlines()
    if "main" not in branches:
        raise RuntimeError("No origin/main tracking ref. Check the remote and fetch again.")
    order = ["main"] + [name for name in branches if name not in {"main", "HEAD"}]
    seen = set()
    remotes = []
    for name in order:
        delta = compare(name, head, work)
        # Cover every tracking ref, including new branches that have not
        # reached main. Quietly group aliases and already-integrated history.
        if as_json:
            remotes.append(dict(vars(delta), files=sorted(delta.files), overlap=sorted(delta.overlap)))
        elif name in ("main", current) or (delta.incoming and delta.commit not in seen):
            describe(delta)
        seen.add(delta.commit)
    local = local_report(work) if worktrees else {}
    if as_json:
        print(json.dumps(dict(schema=1, offline=not fetch, branch=current or None, head=head,
                              edits=sorted(work), remotes=remotes, **local), indent=2))
        return
    if worktrees:
        describe_worktrees(local)
    print("Review shared paths (*). The working tree, index and local branches are unchanged.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Compare existing tracking refs only")
    parser.add_argument("--worktrees", action="store_true", help="Also compare all local worktrees in pairs")
    parser.add_argument("--json", action="store_true", help="Print the complete report as JSON")
    try:
        options = parser.parse_args()
        report(not options.offline, worktrees=options.worktrees, as_json=options.json)
    except (OSError, RuntimeError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
