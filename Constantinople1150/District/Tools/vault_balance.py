"""Compare two complete Bell Vault walks, independent of locale and rendering."""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json
import re
import statistics
from hashlib import sha256
from pathlib import Path

from yard_balance import GROUP, ROOT, find_report as find_full_report


def find_report(group: str | None, root: Path = ROOT) -> Path:
    """Explicit names can refer to a commandlet. Unnamed runs still select the full suite."""
    if not group or not GROUP.fullmatch(group):
        return find_full_report(group, root)
    folder = root / 'Checks/Yard' / group / 'VaultOnly'
    if not folder.exists():
        return find_full_report(group, root)
    if ((folder.parent / 'Check').exists() or
            (root / 'Saved/DistrictReview/Yard' / group / 'Check').exists()):
        raise ValueError(f'Name {group} also identifies a Yard check. Use separate group names.')
    report = 'Saved/DistrictReview/VaultCheck/result.txt'
    proof = folder / 'run.json'
    path = folder / report
    if not proof.is_file() or not path.is_file():
        raise ValueError(f'Incomplete CheckVault report for {group}.')
    run = json.loads(proof.read_text(encoding='utf-8-sig'))
    if (not isinstance(run, dict) or run.get('schema') != 1 or run.get('target') != 'commandlet'
            or run.get('group') != group or run.get('result') != report or run.get('exit_code') != 0
            or run.get('status') != 'passed' or run.get('result_sha256') != sha256(path.read_bytes()).hexdigest()):
        raise ValueError(f'Failed or changed CheckVault report for {group}.')
    return path

MODES = ('Passage', 'Solo', 'Pack')
TARGETS = (6, 1, 8)
WEAPONS = ('sword', 'axe', 'longsword', 'mace', 'staff', 'spear', 'bow', 'longbow',
           'crossbow', 'emberblade', 'froststaff')
RUN = re.compile(r'vault (run|delayed) mode=([012]) weapon=(\w+) phase=([1234]) hp=(\d+) '
                 r'time=(\d{1,2}\.\d{2}) damage=(\d+) hits=(\d+) kills=(\d+) '
                 r'chain=(\d+) parries=(\d+) attacks=(\d+) casts=(\d+)'
                 r'(?: frames=([048]) taken=(\d+)(?: combat=(\d+) packed=(\d+) streak=(\d+) peak=(\d+) pairs=(\d+))?)?')
TOTAL = re.compile(r'Bell Vault checks=([1-9]\d*) pass=1 live=(\d+) won=(\d+)')
KEYS = tuple((mode, weapon) for weapon in WEAPONS for mode in MODES)


@dataclass(frozen=True)
class Pressure:
    combat: int
    packed: int
    streak: int
    peak: int
    pairs: int


@dataclass(frozen=True)
class Trial:
    outcome: str
    seconds: float
    hp: int
    damage: int
    contacts: int
    kills: int
    chain: int
    parries: int
    attacks: int
    casts: int
    frames: int = 0
    taken: int | None = None
    spacing: Pressure | None = None


def parse(text: str, delay: int = 0) -> dict[tuple[str, str], Trial]:
    lines = text.strip().splitlines()
    if not lines or lines[-1] != 'success=1' or sum(x.startswith('success=') for x in lines) != 1:
        raise ValueError('Expected a single completed Unreal Check.')
    groups = {0: {}, 4: {}, 8: {}}
    total = None
    for line in lines:
        if line.startswith('FAILED'):
            raise ValueError(line)
        if line.startswith('Bell Vault checks='):
            match = TOTAL.fullmatch(line)
            if not match or total is not None:
                raise ValueError('Missing or duplicate Bell Vault totals.')
            _, live, won = map(int, match.groups())
            total = live, won
        if not line.startswith(('vault run ', 'vault delayed ')):
            continue
        match = RUN.fullmatch(line.casefold())
        if not match:
            raise ValueError(f'Malformed trial {line!r}.')
        tag, mode, weapon, phase, hp, seconds, *rest = match.groups()
        *counts, frames, taken = rest[:9]
        spacing = None
        if rest[9] is not None:
            spacing = Pressure(*map(int, rest[9:]))
            if (not 0 < spacing.combat <= 1350 or not 0 <= spacing.streak <= spacing.packed <= spacing.combat
                    or (spacing.peak >= 3) != bool(spacing.packed) or bool(spacing.streak) != bool(spacing.packed)
                    or spacing.peak > TARGETS[int(mode)] or spacing.pairs > int(taken)):
                raise ValueError('Inconsistent spacing controls.')
        offset = int(frames or 0)
        if (tag == 'delayed') != bool(offset):
            raise ValueError('Inconsistent delay in trial.')
        rows = groups[offset]
        key = MODES[int(mode)], weapon
        trial = Trial({'1': 'timed out', '2': 'at bell', '3': 'won', '4': 'fell'}[phase],
                      float(seconds), int(hp), *map(int, counts), offset,
                      int(taken) if taken is not None else None, spacing)
        if (key in rows or key not in KEYS or not 0 < trial.seconds <= 45.01
                or not 0 < trial.chain <= trial.contacts or not trial.attacks or not trial.damage
                or trial.kills > TARGETS[int(mode)] or trial.kills > trial.contacts
                or (trial.outcome == 'won' and trial.kills != TARGETS[int(mode)])
                or (phase == '2' and (mode != '0' or trial.kills != 5))
                or (phase == '4') != (trial.hp == 0)):
            raise ValueError(f'Unknown, duplicate or inconsistent trial {line!r}.')
        rows[key] = trial
    # Old captures only contain instant trials. A modern capture must
    # include all three complete sets, even when viewing just one of them.
    instant = groups[0]
    if instant.keys() != set(KEYS) or total != (len(KEYS), sum(t.outcome == 'won' for t in instant.values())):
        raise ValueError('Expected all 33 distinct trials and matching native victory totals.')
    modern = bool(groups[4] or groups[8]) or any(t.taken is not None for t in instant.values())
    if modern and (any(rows.keys() != set(KEYS) for rows in groups.values()) or
                   any(t.taken is None for t in instant.values())):
        raise ValueError('Expected all 33 trials at each input delay.')
    if len({t.spacing is None for rows in groups.values() for t in rows.values()}) > 1:
        raise ValueError('Incomplete spacing controls.')
    if not groups.get(delay):
        raise ValueError(f'No complete trials with {delay} delayed frames in this capture.')
    return groups[delay]


def compare(rows, before=None):
    table = []
    for mode, weapon in KEYS:
        now = rows[mode, weapon]
        data = {'mode': mode, 'weapon': weapon, **asdict(now)}
        if before is not None:
            prior = before[mode, weapon]
            if prior.frames != now.frames:
                raise ValueError('Compare trials at the same input delay.')
            data['before_outcome'] = prior.outcome
            data['change_seconds'] = (round(now.seconds - prior.seconds, 2)
                                      if now.outcome == prior.outcome == 'won' else None)
        table.append(data)
    return table


def describe(rows, before=None):
    print('Bell Vault    One automated control policy, fixed encounters')
    frames = rows[KEYS[0]].frames
    if frames:
        print(f'Inputs delayed by {frames} frames at 30 Hz ({frames * 1000 / 30:.0f} ms).')
    print('Weapon            Passage          Solo           Pack')
    values = compare(rows, before)
    for weapon in WEAPONS:
        cells = []
        for row in values:
            if row['weapon'] != weapon:
                continue
            cell = f"{row['seconds']:.2f}s" if row['outcome'] == 'won' else row['outcome']
            if row.get('change_seconds') is not None:
                cell += f" {row['change_seconds']:+.2f}"
            cells.append(f'{cell:>15}')
        print(f'{weapon:<11}', *cells)
    for mode in MODES:
        wins = [rows[mode, weapon].seconds for weapon in WEAPONS if rows[mode, weapon].outcome == 'won']
        typical = f'{statistics.median(wins):.2f}s median' if wins else 'no successful times'
        losses = [rows[mode, weapon].taken for weapon in WEAPONS]
        cost = f'    median damage taken {statistics.median(losses)}' if None not in losses else ''
        pressure = [rows[mode, weapon].spacing for weapon in WEAPONS]
        crowded = ''
        if None not in pressure and mode != 'Solo':
            fraction = statistics.median(100 * p.packed / p.combat for p in pressure)
            crowded = f'    median crowded {fraction:.1f}%'
            longest = max(p.streak for p in pressure)
            if longest:
                kits = ', '.join(w for w, p in zip(WEAPONS, pressure) if p.streak == longest)
                crowded += f'    longest stretch {longest / 30:.2f}s ({kits})'
        print(f'{mode:<10} {len(wins):>2}/{len(WEAPONS)} won    {typical}{cost}{crowded}')
    print('Time counts combat steps and excludes impact pauses and the walk to the bell.')
    if before is not None:
        print('Signed changes in seconds compare wins only. Negative means faster.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--group', help='Yard Check group. Defaults to the latest result.')
    parser.add_argument('--before', help='Earlier Check group using the same player policy.')
    parser.add_argument('--delay', type=int, choices=(0, 4, 8), default=0,
                        help='Compare decisions delayed by this many 30 Hz frames.')
    parser.add_argument('--json', action='store_true', help='Return every trial including hit and cast counts.')
    args = parser.parse_args()
    try:
        rows = parse(find_report(args.group).read_text(encoding='utf-8-sig'), args.delay)
        before = parse(find_report(args.before).read_text(encoding='utf-8-sig'), args.delay) if args.before else None
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(compare(rows, before), indent=2))
    else:
        describe(rows, before)


if __name__ == '__main__':
    main()
