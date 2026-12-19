"""Read the native Bronze Yard matchup check without launching another game."""
from __future__ import annotations

import argparse
import itertools
import re
from dataclasses import dataclass
from pathlib import Path
from statistics import median


ROOT = Path(__file__).resolve().parents[1]
GROUP = re.compile(r'[a-zA-Z0-9_-]+')
STARTS = ('warden', 'breaker', 'scout', 'lancer', 'sage', 'duelist')
LEVELS = ('easy', 'regular', 'expert')
KEYS = tuple(itertools.product(LEVELS, STARTS, STARTS))
TOTALS = re.compile(r'checks=(\d+) duels=(\d+) finished=(\d+) attackerWins=(\d+)')
DUEL = re.compile(r'duel (\w+) (\w+) (\w+) (\d{1,3}\.\d{2}) winner=([01])')


@dataclass(frozen=True)
class Bout:
    seconds: float
    won: bool


def find_report(group: str | None, root: Path = ROOT, shot: str = 'Check') -> Path:
    """Prefer the latest run. A failed run must remain visible."""
    if group and not GROUP.fullmatch(group):
        raise ValueError('Use a Yard check group name or omit it for the latest report.')
    if shot not in ('Check', 'TestGear'):
        raise ValueError('Choose Check or TestGear.')
    yard = Path('Saved/DistrictReview/Yard')
    reports = []
    for entry in (root / 'Checks/Yard').glob((group or '*') + '/' + shot):
        path = entry / yard / entry.parent.name / shot / 'result.txt'
        if path.is_file():
            reports.append(path)
    reports.extend((root / yard).glob((group or '*') + '/' + shot + '/result.txt'))
    if not reports:
        command = 'Develop.cmd CheckYard' if shot == 'Check' else 'Yard.ps1 -Shot TestGear -Frames 660'
        raise ValueError(f'No {shot} report for {group or "this district"}. Run {command} first.')
    if group and len(reports) > 1:
        raise ValueError(f'Multiple reports named {group}. Give editor and packaged runs distinct groups.')
    return max(reports, key=lambda path: path.stat().st_mtime_ns)


def parse(text: str) -> dict[tuple[str, str, str], Bout]:
    rows = {}
    totals = None
    lines = text.strip().splitlines()
    if not lines or lines[-1] != 'success=1':
        raise ValueError('The Unreal check did not pass. Inspect result.txt before comparing.')
    for line in lines:
        if line.startswith('checks='):
            match = TOTALS.fullmatch(line)
            if not match or totals is not None:
                raise ValueError('Missing or ambiguous Unreal totals.')
            totals = tuple(map(int, match.groups()))
        if not line.startswith('duel '):
            continue
        match = DUEL.fullmatch(line.casefold())
        if not match:
            raise ValueError(f'Incomplete or malformed bout at {line!r}.')
        level, player, trainer, time, winner = match.groups()
        key = level, player, trainer
        if key not in KEYS or key in rows or float(time) <= 0:
            raise ValueError(f'Unknown, duplicate or invalid matchup at {line!r}.')
        rows[key] = Bout(float(time), winner == '0')
    if len(rows) != len(KEYS):
        raise ValueError(f'Expected {len(KEYS)} unique duels, got {len(rows)}.')
    wins = sum(b.won for b in rows.values())
    if not totals or totals[0] <= 0 or totals[1:] != (len(rows), len(rows), wins):
        raise ValueError('Unreal totals disagree with the duel records.')
    return rows


def describe(rows, before=None):
    print('Scripted light attacks against Leon. Columns are trainer builds.')
    print('W and L show the attacking script. Times are duel clocks in seconds.')
    print('Each pairing runs once per level. These are regression checks, not player odds.')
    for level in LEVELS:
        series = [rows[k] for k in KEYS if k[0] == level]
        print(f'\n{level.capitalize()}   {sum(b.won for b in series)}/{len(series)} wins'
              f'   median {median(b.seconds for b in series):.2f}s')
        print('Player   ' + ''.join(f'{name:>9}' for name in STARTS) + '   wins')
        for start in STARTS:
            matches = [rows[level, start, other] for other in STARTS]
            cells = [f'  {"W" if b.won else "L"}{b.seconds:6.2f}' for b in matches]
            print(f'{start:<9}' + ''.join(cells) + f'    {sum(b.won for b in matches)}/6')
    if before is not None:
        flips = [k for k in KEYS if before[k].won != rows[k].won]
        changed = [k for k in KEYS if before[k] != rows[k]]
        print(f'\n{len(changed)} changed bouts, {len(flips)} winner changes.')
        # Print all flips and the largest timing changes independently.
        order = sorted(changed, key=lambda k: abs(rows[k].seconds-before[k].seconds), reverse=True)
        for k in dict.fromkeys(flips + order[:5]):
            a, b = before[k], rows[k]
            print(f'{" / ".join(k)}   {"W" if a.won else "L"} {a.seconds:.2f}'
                  f' -> {"W" if b.won else "L"} {b.seconds:.2f}   {b.seconds-a.seconds:+.2f}s')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--group', help='Name passed to Yard.ps1, defaults to newest report')
    parser.add_argument('--before', help='Compare with a previous group')
    args = parser.parse_args()

    def load(group):
        file = find_report(group)
        print(file)
        return parse(file.read_text(encoding='utf-8-sig'))

    try:
        rows = load(args.group)
        before = load(args.before) if args.before else None
    except (OSError, ValueError) as e:
        parser.error(str(e))
    describe(rows, before)


if __name__ == '__main__':
    main()
