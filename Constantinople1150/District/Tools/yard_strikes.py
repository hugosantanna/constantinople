"""Compare native TestGear contacts against their source frames and sound cues."""
from __future__ import annotations

import argparse
import csv
import math
from dataclasses import dataclass
from pathlib import Path

from yard_balance import find_report


# Keep this order in sync with SetDuel in YardCapture.cpp. The test makes a
# new Warden and a stationary Breaker for each weapon, then attacks on frame 7.
WEAPONS = ('sword', 'axe', 'longsword', 'mace', 'staff', 'spear',
           'bow', 'longbow', 'crossbow', 'emberblade', 'froststaff')
SPAN, INPUT, FPS = 60, 7, 30


@dataclass(frozen=True)
class Strike:
    start_cm: float
    input_frame: int
    impact: int
    first_hp: float
    later_hp: float

    @property
    def delay(self):
        return self.impact - self.input_frame


def parse(log: str, cues: str, stamps: str) -> dict[str, Strike]:
    size = SPAN * len(WEAPONS)
    if stamps.strip().split() != ['TestGear', '120', str(size)]:
        raise ValueError(f'Expected one complete {size}-frame TestGear take.')
    rows = log.strip().lower().splitlines()
    if (not rows or rows[-1] != 'complete=1' or
            sum(s.startswith('complete=') for s in rows) != 1 or
            any(s.startswith('failed') for s in rows)):
        raise ValueError('Unreal did not finish this take cleanly.')
    frames = [s.split() for s in rows if s[:1].isdigit()]
    if len(frames) != size or any(len(s) != 12 or s[0] != str(i) or s[1] != 'arena'
                                  or s[-1] != 'fight' for i, s in enumerate(frames)):
        raise ValueError('Expected all arena frames in order, starting at zero.')
    events = csv.DictReader(cues.strip().lower().splitlines(), delimiter='\t')
    if events.fieldnames != ['frame', 'kind', 'actor', 'weapon', 'spell', 'frames']:
        raise ValueError('Unexpected Yard.tsv header.')
    contact = {}
    for cue in events:
        if cue['kind'] != 'impact':
            continue
        key = cue['weapon']
        if (key not in WEAPONS or key in contact or cue['actor'] != '0'
                or not (cue['frame'] or '').isdigit()):
            raise ValueError(f'{key} has an unexpected impact cue.')
        contact[key] = int(cue['frame'])

    result = {}
    for index, key in enumerate(WEAPONS):
        begin = index * SPAN
        part = frames[begin:begin + SPAN]
        hp = [float(row[9]) for row in part]
        gap = float(part[0][10])
        player = float(part[0][5])
        changed = any(row[2] != key or row[6] != 'longsword' or row[5] != frames[0][5]
                      for row in part)
        if (not math.isfinite(gap) or gap <= 0 or not math.isfinite(player) or player <= 0 or changed
                or part[0][9] != frames[0][9] or any(not math.isfinite(v) or v < 0 for v in hp)
                or any(b > a for a, b in zip(hp, hp[1:]))):
            raise ValueError(f'{key} has a different kit, missing reset or invalid HP or gap.')
        action = 'draw' if key in ('bow', 'longbow') else 'light'
        if any(row[3] != 'idle' for row in part[:INPUT]) or part[INPUT][3] != action:
            raise ValueError(f'{key} did not start {action} at frame {begin + INPUT}.')
        first = next((i for i, value in enumerate(hp) if value < hp[0]), None)
        if first is None or first <= INPUT or contact.get(key) != begin + first:
            raise ValueError(f'{key} first health loss and impact sound disagree or are missing.')
        result[key] = Strike(gap, begin + INPUT, begin + first,
                             round(hp[0] - hp[first], 1), round(hp[first] - hp[-1], 1))
    return result


def describe(rows, before=None):
    print('Warden against a reset practice target. One input per weapon at 30 Hz.')
    print('Start is the initial gap. Hit is the capture frame. Delay includes draw and flight.')
    print('First HP is health lost at contact. Later HP is further loss before the reset.')
    print('Weapon       Start cm   Hit   Delay ms   First HP   Later HP')
    for key, s in rows.items():
        print(f'{key:<12} {s.start_cm:8.1f} {s.impact:5} {1000*s.delay/FPS:10.0f}'
              f' {s.first_hp:10.1f} {s.later_hp:10.1f}')
    if before is None:
        return
    changed = [k for k, v in rows.items() if before[k] != v]
    print(f'\n{len(changed)} of {len(rows)} weapons changed from the earlier take.')
    for key in changed:
        a, b = before[key], rows[key]
        ticks = b.delay-a.delay
        print(f'{key:<12} gap {b.start_cm-a.start_cm:+.1f} cm   '
              f'delay {ticks:+d} {"frame" if abs(ticks) == 1 else "frames"}   first {b.first_hp-a.first_hp:+.1f} HP   '
              f'later {b.later_hp-a.later_hp:+.1f} HP')


def read(group):
    path = find_report(group, shot='TestGear')
    print(path)
    return parse(*(p.read_text(encoding='utf-8-sig') for p in
                   (path, path.with_name('Yard.tsv'), path.with_name('stamps.tsv'))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--group', help='Name of a TestGear group, defaults to the newest report')
    parser.add_argument('--before', help='Earlier group for timing and damage differences')
    args = parser.parse_args()
    try:
        describe(read(args.group), read(args.before) if args.before else None)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
