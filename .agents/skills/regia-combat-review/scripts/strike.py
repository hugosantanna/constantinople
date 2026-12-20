"""Audit the posed edge, target and locked spark of native Bell Vault player strikes."""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
from statistics import median

from contact import DAMAGE, participants, receipt, require, timeline
import joints


GAPS = ('edge_mark_cm', 'flash_edge_cm', 'flash_mark_cm')


def leads(states, events):
    """Only the first outgoing damage pulse of a melee swing can own the lead spark."""
    result = {}
    for f, batch in events.items():
        s = states[f]
        if s['action'] not in ('light', 'heavy') or s['weapon'] in ('bow', 'longbow', 'crossbow'):
            continue
        for swing, event in zip(batch, batch[1:]):
            if (swing['kind'] == 'swing' and swing['actor'] == swing['target'] == 0
                    and event['actor'] == 0 and event['kind'] in DAMAGE and event['target'] > 0):
                result[event['serial']] = (f, event)
                break
    return result


def distances(blade, mark, flash):
    root, tip = blade['root'], blade['tip']
    length = math.dist(root, tip)
    require(length > .01, 'Degenerate weapon axis')
    # Leave this projection unclamped. A negative value places the mark behind the hand.
    axis = sum((p-a)*(b-a) for p, a, b in zip(mark, root, tip)) / length

    def gap(point):
        if blade['weapon'] in ('axe', 'mace'):
            return math.dist(point, tip)
        return joints.nearest(point, root, tip)

    return dict(axis_cm=round(axis, 2), length_cm=round(length, 2),
                edge_mark_cm=round(gap(mark), 2), flash_edge_cm=round(gap(flash), 2),
                flash_mark_cm=round(math.dist(flash, mark), 2))


def measure(lines, states, events, serial=None):
    require(all(math.isfinite(s['clock']) for s in states), 'Invalid combat clock')
    actors = participants(lines, states)
    hits = leads(states, events)
    blades, tracks = {}, defaultdict(list)
    boards, roles = {}, {}
    previous = -1
    for line in lines:
        if line.startswith('board '):
            fields = line.split()
            require(len(fields) == 19, 'Expected five board landmarks')
            frame, serial_id, owner = map(int, fields[1:4])
            require(0 <= frame < len(states) and frame not in boards and
                    all(math.isfinite(float(value)) for value in fields[4:]),
                    f'Invalid or repeated board at {frame}')
            boards[frame] = serial_id, owner
            continue
        if line not in ('blade', 'edge') and not line.startswith(('blade ', 'edge ')):
            continue
        words = line.split()
        require(len(words) > 1, 'Truncated strike sample')
        f = int(words[1])
        if words[0] == 'blade':
            require(f not in blades, f'Repeated blade on frame {f}')
            blades[f] = joints.analyse([line], states, f)['swing'][0]
            continue

        require(len(words) == 11 and previous < f, f'Invalid or repeated edge frame {f}')
        previous = f
        key, foe = map(int, words[2:4])
        role = words[4].casefold()
        xyz = list(map(float, words[5:]))
        require(key > 0 and key in hits and all(map(math.isfinite, xyz)), f'Invalid pulse or point at {f}')
        when, event = hits[key]
        require(when <= f and event['target'] == foe and (not actors or foe in actors),
                f'Wrong target or early edge for pulse {key}')
        if role == 'breach':
            require(event['kind'] in ('hit', 'crit') and actors.get(foe) == 'sentinel'
                    and boards.get(f) == (key, foe), f'Unconfirmed guard break at {f}')
        else:
            require(role == ('shield' if event['kind'] == 'guard' else 'chest'), f'Wrong target role at {f}')
        require(roles.setdefault(key, role) == role, f'Changed target role on pulse {key}')
        require(when in blades and f in blades, f'Missing blade for pulse {key} at {f}')
        first, blade = blades[when], blades[f]
        require(first['actor'] == blade['actor'] == foe and first['weapon'] == blade['weapon']
                and first['action'] == blade['action'] and abs(first['start'] - blade['start']) <= .002
                and min(first['ms'], blade['ms']) >= -.1, f'Edge disagrees with fired lead blade at {f}')
        mark, flash = joints.triple(xyz, 0), joints.triple(xyz, 3)
        require(role != 'chest' or mark == blade['chest'], f'Wrong posed chest at {f}')
        history = tracks[key]
        drift = None
        if history and history[0]['frame'] == when:
            drift = round(math.dist(flash, history[0]['flash']), 2)
        history.append(dict(frame=f, contact_ms=blade['ms'], mark=mark, flash=flash, drift_cm=drift,
                            **distances(blade, mark, flash)))

    contacts, grouped = [], defaultdict(list)
    for key, history in tracks.items():
        f, event = hits[key]
        blade = blades[f]
        role = roles[key]
        initial = history[0] if history[0]['frame'] == f else None
        later = [row for row in history if row['drift_cm'] is not None]
        peak = max(later, key=lambda s: s['drift_cm'], default=None)
        row = dict(serial=key, frame=f, weapon=blade['weapon'], action=blade['action'], kind=event['kind'],
                   creature=actors.get(event['target']), contact_ms=blade['ms'],
                   foe=event['target'], target=role, edge='tip' if blade['weapon'] in ('axe', 'mace') else 'segment',
                   at_contact=bool(initial), samples=len(history), last=history[-1]['frame'],
                   gaps=history[-1]['frame']-f+1-len(history), drift_cm=peak and peak['drift_cm'],
                   drift_frame=peak and peak['frame'],
                   **{k: initial and initial[k] for k in (*GAPS, 'axis_cm', 'length_cm')})
        contacts.append(row)
        if initial:
            grouped[row['weapon'], role].append(row)

    groups = []
    for (weapon, role), rows in sorted(grouped.items()):
        drifts = [s['drift_cm'] for s in rows if s['drift_cm'] is not None]
        groups.append(dict(weapon=weapon, target=role, n=len(rows), held=len(drifts),
                           max_drift_cm=max(drifts, default=None),
                           median={k: round(median(s[k] for s in rows), 2) for k in GAPS},
                           peak={k: max(s[k] for s in rows) for k in GAPS},
                           peak_serial={k: max(rows, key=lambda s: s[k])['serial'] for k in GAPS}))
    missing = [key for key, (f, _) in hits.items() if key not in tracks or tracks[key][0]['frame'] != f]
    result = dict(groups=groups, contacts=contacts, missing_contact_serials=missing)
    if not hits:
        result['unavailable'] = 'No outgoing player melee hit, critical or guard pulse.'
    elif not tracks:
        result['unavailable'] = 'No recorded lead poses. Use a rendered melee take with edge rows.'
    if serial is not None:
        require(serial in tracks, f'No recorded edge samples for serial {serial}')
        result['selected'] = serial
        result['track'] = tracks[serial]
    return result


def inspect(path, serial=None):
    run, identity, _, lines = receipt(path)
    require(run['renderer'] != 'nullrhi' or not any(l.startswith('edge ') for l in lines),
            'Unexpected edge poses on a headless receipt')
    states, events = timeline(lines, run['request']['frames'])
    return dict(identity=identity, **measure(lines, states, events, serial))


def summary(report):
    info = report['identity']
    yield f"{info['group']}/{info['shot']}   {info['target']}   {info['binary'][:12]}   distances in cm"
    if 'unavailable' in report:
        yield report['unavailable']
    selected = report.get('selected')
    if report['missing_contact_serials'] and selected is None:
        yield 'No contact sample for serials ' + ', '.join(map(str, report['missing_contact_serials']))

    def values(row):
        return '  '.join(f'{row[k]:10.2f}' if row[k] is not None else '         -' for k in (*GAPS, 'drift_cm'))

    if report['contacts']:
        yield 'frame  serial  weapon       target  foe   edge-mark  flash-edge  flash-mark   max-drift  creature'
    for row in report['contacts']:
        if selected is not None and row['serial'] != selected:
            continue
        yield (f"{row['frame']:5}  {row['serial']:6}  {row['weapon']:11}  "
               f"{row['target']:6}  {row['foe']:3}  {values(row)}  {row['creature'] or '-'}")
    if selected is not None:
        yield 'frame   edge-mark  flash-edge  flash-mark       drift        axis      length'
        for sample in report['track']:
            yield f"{sample['frame']:5}  {values(sample)}  {sample['axis_cm']:10.2f}  {sample['length_cm']:10.2f}"


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run', type=Path, help='Yard run.json')
    parser.add_argument('--serial', type=int, help='Include all observed poses for this lead pulse')
    parser.add_argument('--text', action='store_true', help='Print a compact contact table')
    args = parser.parse_args()
    try:
        data = inspect(args.run, args.serial)
        print('\n'.join(summary(data)) if args.text else json.dumps(data, indent=2, allow_nan=False))
    except (OSError, KeyError, ValueError, TypeError) as error:
        parser.error(str(error))
