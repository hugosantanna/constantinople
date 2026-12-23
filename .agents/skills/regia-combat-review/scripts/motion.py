"""Measure the player's melee transitions in two rendered Bell Vault takes at 30 Hz."""
import argparse
from collections import defaultdict
from itertools import groupby
import json
import math
from pathlib import Path
import re

from contact import FPS, receipt, require, timeline
import joints


# Lengths in cm per displayed frame, rotations in degrees per displayed frame.
# Never divide a pose difference by the combat clock. It stops during hit pause.
POINTS = 'feet root tip pelvis shoulder_l shoulder_r elbow_r'.split()  # root = haft in joints
METRICS = ('tip_cm', 'haft_cm', 'blade_deg', 'stance_deg', 'after_turn_cm',
           'both_low_cm', 'shoulders_deg', 'pelvis_cm', 'elbow_cm', 'support_elbow_cm')


def subtract(a, b):
    return tuple(x - y for x, y in zip(a, b))


def yaw(a, b, key):
    """Shortest signed planar rotation of a directed joint pair."""
    x, y, _ = subtract(a[key + '_r'], a[key + '_l'])
    u, v, _ = subtract(b[key + '_r'], b[key + '_l'])
    if min(math.hypot(x, y), math.hypot(u, v)) < 1:
        return None
    return math.atan2(x*v - y*u, x*u + y*v)


def step(a, b):
    """Remove translation but retain facing changes. Preserve world space for toes."""
    def move(key, origin='feet'):
        return math.dist(subtract(a[key], a[origin]), subtract(b[key], b[origin]))

    va, vb = (subtract(p['tip'], p['root']) for p in (a, b))
    length = math.hypot(*va) * math.hypot(*vb)
    require(length > .01, 'Degenerate melee weapon axis')
    cosine = sum(x*y for x, y in zip(va, vb)) / length
    result = dict(tip_cm=move('tip'), haft_cm=move('root'),
                  blade_deg=math.degrees(math.acos(max(-1., min(1., cosine)))))
    if 'ankle_l' in a and 'ankle_l' in b:
        turn = yaw(a, b, 'ankle')
        if turn is not None:
            result['stance_deg'] = abs(math.degrees(turn))
            # What remains if the prior tip simply turned with the stance?
            x, y, z = subtract(a['tip'], a['feet'])
            c, s = math.cos(turn), math.sin(turn)
            result['after_turn_cm'] = math.dist((x*c-y*s, x*s+y*c, z), subtract(b['tip'], b['feet']))
        toes = ('toe_l', 'toe_r')
        if all(abs(p[t][2]) <= 3 for t in toes for p in (a, b)):
            result['both_low_cm'] = min(math.dist(a[t][:2], b[t][:2]) for t in toes)
    if 'pelvis' in a and 'pelvis' in b:
        result['pelvis_cm'] = move('pelvis')
        result['elbow_cm'] = move('elbow_r', 'shoulder_r')
        if 'elbow_l' in a and 'elbow_l' in b:
            result['support_elbow_cm'] = move('elbow_l', 'shoulder_l')
        shoulders = yaw(a, b, 'shoulder')
        if shoulders is not None:
            result['shoulders_deg'] = abs(math.degrees(shoulders))
    return {k: round(v, 2) for k, v in result.items()}


def samples(lines, states):
    """Reuse joints for the posed weapon and feet. The optional body rows span idle too."""
    body, blades, strides, support = {}, {}, {}, {}
    tables = {'motion': body, 'blade': blades, 'stride': strides, 'support': support}
    for line in lines:
        if not line.startswith(('motion ', 'blade ', 'stride ', 'support ')):
            continue
        parts = line.split()
        require(len(parts) >= 3, 'Incomplete pose row')
        frame = int(parts[1])
        table = tables[parts[0]]
        require(0 <= frame < len(states) and frame not in table,
                f'Invalid or repeated {parts[0]} frame {frame}')
        if table is body:
            values = list(map(float, parts[2:]))
            require(len(values) == 3*len(POINTS) and all(map(math.isfinite, values)),
                    f'Invalid motion coordinates at {frame}')
            pose = {k: joints.triple(values, 3*i) for i, k in enumerate(POINTS)}
            require(math.dist(pose['shoulder_l'], pose['shoulder_r']) > 1,
                    f'Collapsed shoulder sockets at {frame}')
            body[frame] = pose
        elif table is support:
            values = tuple(map(float, parts[2:]))
            require(len(values) == 3 and all(map(math.isfinite, values)),
                    f'Invalid support elbow coordinates at {frame}')
            support[frame] = values
        else:
            table[frame] = line

    require(not body or len(body) == len(states), 'Partial motion trace')
    expected = {s['frame'] for s in states if s['action'] in ('light', 'heavy')
                and s['weapon'] not in ('bow', 'longbow', 'crossbow')}
    if blades or body or strides.keys() & expected:
        require(expected == blades.keys(), 'Missing or unexpected melee blade frame')
    if strides and blades:
        require(blades.keys() <= strides.keys(), 'Partial melee stride trace')
    if support:
        paired = {'longsword', 'staff', 'spear', 'froststaff'}
        require(body and support.keys() == {f for f in blades if states[f]['weapon'] in paired},
                'Partial or unexpected support elbow trace')
        for f, elbow in support.items():
            body[f]['elbow_l'] = elbow
    poses = dict(body)
    signature = []
    # Gather one stroke at a time so joints.analyse remains linear over a long film.
    batches = []
    origin = 0.
    for f in sorted(blades):
        fields = blades[f].split()
        require(len(fields) >= 5, 'Incomplete blade row')
        start = states[f]['clock'] - float(fields[4])
        if not batches or f != batches[-1][-1]+1 or abs(start - origin) > .002:
            batches.append([])
            origin = start
        batches[-1].append(f)
    for i, frames in enumerate(batches):
        rows = [blades[f] for f in frames] + [strides[f] for f in frames if f in strides]
        data = joints.analyse(rows, states, frames[0])
        swing = data['swing']
        require(len(swing) == len(frames) and (not strides or len(data['stride']) == len(frames)),
                f'Broken stroke at {frames[0]}')
        for j, row in enumerate(swing):
            f = row['frame']
            pose = body.get(f, {})
            if body:
                require(all(pose[k] == row[k] for k in POINTS[:3]), f'Motion disagrees with blade at {f}')
            poses[f] = dict(pose, **row, stroke=i)
            if strides:
                foot = data['stride'][j]
                require(foot['root'] == row['feet'], f'Stride disagrees with blade at {f}')
                poses[f].update({k: foot[k] for k in ('ankle_l', 'ankle_r', 'toe_l', 'toe_r', 'beat')})
        targets = tuple(k for k, _ in groupby(row['actor'] for row in swing))
        signature.append((swing[0]['weapon'], swing[0]['action'], poses[frames[0]].get('beat'), targets))
    return poses, signature, dict(motion=len(body), blade=len(blades), stride=len(strides.keys() & expected),
                                  attacks=len(signature), melee_frames=len(expected), support=len(support))


def category(a, b, held):
    if 'stroke' not in a:
        return 'entry'
    if 'stroke' not in b:
        return 'exit'
    if a['stroke'] != b['stroke']:
        if not a['actor'] or not b['actor']:
            return 'link_unknown'
        return 'link_switch' if a['actor'] != b['actor'] else 'link_same'
    if held:
        return 'pause'
    # Keep the interval crossing scheduled contact and its immediate neighbours
    # separate. A fast release may be desirable even with a large tip jump.
    if b['ms'] < -1000/FPS:
        return 'load'
    if a['ms'] > 1000/FPS:
        return 'recovery'
    return 'release'


def switch_window(steps):
    """A turn blended one frame earlier or later should still appear in the audit."""
    by_frame = {r['frame']: r for r in steps}
    keep = set()
    for row in steps:
        if row['phase'] != 'link_switch':
            continue
        keep.add(row['frame'])
        for direction, phase in ((-1, 'recovery'), (1, 'load')):
            for offset in range(1, 4):
                f = row['frame'] + offset*direction
                if f not in by_frame or by_frame[f]['phase'] != phase:
                    break
                keep.add(f)
    return [by_frame[f] for f in sorted(keep)]


def exit_paths(steps, states, poses):
    """Follow an interrupted cut for 200 ms of display time, including its exit step."""
    paths = []
    for row in steps:
        if row['phase'] != 'exit':
            continue
        start = row['frame']
        window = []
        stop = 'window'
        for f in range(start, start + 6):
            if f >= len(states):
                stop = 'end'
                break
            prev, cur = states[f-1], states[f]
            if (prev['weapon'] != cur['weapon'] or prev['phase'] != cur['phase']
                    or cur['clock'] < prev['clock']):
                stop = 'reset'
                break
            if 'stroke' in poses[f]:
                stop = 'next_cut'
                break
            window.append(dict(frame=f, action=cur['action'], **step(poses[f-1], poses[f])))
        paths.append(dict(frame=start, weapon=row['weapon'], beat=row['beats'][0],
                          target=row['targets'][0], stop=stop, steps=window))
    return paths


def longsword_grip(lines, states, poses):
    """Compare the registered static mesh against the independently logged rig."""
    trace = {}
    for line in lines:
        if not line.startswith('grip '):
            continue
        match = re.fullmatch(
            r'grip SM_Rosette_Regia M_Rosette lods=3 side=0 '
            r'haft_cm=([\d.]+) tip_cm=([\d.]+) right_cm=([\d.]+) left_cm=([\d.]+) frame=(\d+)', line)
        require(match, 'Malformed longsword grip or unexpected asset')
        frame = int(match[5])
        errors = tuple(map(float, match.groups()[:4]))
        require(frame not in trace and all(0 <= error <= .050 for error in errors),
                f'Invalid or repeated grip measurement at {frame}')
        trace[frame] = errors
    if not trace:  # Older builds and logic takes lack mesh observations.
        return None
    expected = {s['frame'] for s in states if s['weapon'] == 'longsword' and s['action'] in ('light', 'heavy')}
    require(trace.keys() == expected, 'Partial or unexpected longsword grip trace')
    for frame in trace:
        p = poses.get(frame, {})
        require('left' in p and 'right' in p, f'Missing posed hands at {frame}')
        root, tip = p['root'], p['tip']
        reach = math.dist(root, tip)
        # Blade positions are rounded to 0.01 cm. Mesh distances use 0.001 cm.
        require(abs(reach - 105.2) <= .12, f'Unexpected longsword reach at {frame}')
        rear = [x - 25.5 * (y-x) / reach for x, y in zip(root, tip)]
        require(math.dist(root, p['right']) <= .12 and math.dist(rear, p['left']) <= .15,
                f'Hands disagree with the posed longsword at {frame}')
    keys = ('haft_cm', 'tip_cm', 'right_cm', 'left_cm')
    return dict(frames=len(trace), peak={key: max(row[i] for row in trace.values())
                                         for i, key in enumerate(keys)})


def measure(lines, states, frame=None):
    require(frame is None or 0 <= frame < len(states), 'Frame outside take')
    require(all(math.isfinite(s['clock']) for s in states), 'Invalid combat clock')
    poses, signature, counts = samples(lines, states)
    groups = defaultdict(list)
    steps = []
    for f in range(1, len(states)):
        a, b = poses.get(f-1, {}), poses.get(f, {})
        if not a or not b or ('stroke' not in a and 'stroke' not in b):
            continue
        prev, cur = states[f-1], states[f]
        if prev['phase'] != cur['phase'] or prev['weapon'] != cur['weapon'] or prev['clock'] > cur['clock']:
            continue  # No continuity across a reset, loadout change or room transition.
        phase = category(a, b, prev['clock'] == cur['clock'])
        row = dict(frame=f, phase=phase, weapon=cur['weapon'],
                   beats=[p.get('beat', s['action']) for p, s in ((a, prev), (b, cur))],
                   targets=[p.get('actor') for p in (a, b)], **step(a, b))
        groups[phase].append(row)
        steps.append(row)

    if window := switch_window(steps):
        groups['switch_window'] = window
    peaks = {}
    for phase, group in groups.items():
        maxima = {}
        for key in METRICS:
            samples_for_key = [(r[key], -r['frame']) for r in group if key in r]
            if samples_for_key:
                value, neg = max(samples_for_key)
                maxima[key] = dict(value=value, frame=-neg, n=len(samples_for_key))
        peaks[phase] = dict(steps=len(group), peak=maxima)
    links = [s for s in steps if s['phase'].startswith('link_')]
    result = dict(counts=counts, phases=peaks, largest_links=sorted(links, key=lambda r: -r['tip_cm'])[:5])
    grip = longsword_grip(lines, states, poses)
    if grip:
        result['longsword_grip'] = grip
    # Keep these later actions out of the strike peaks and pairwise deltas.
    # A return to idle and a roll after the same cut are different decisions.
    if counts['motion']:
        result['exits'] = exit_paths(steps, states, poses)
    if not steps:
        result['unavailable'] = ('No melee in this take' if not counts['melee_frames']
                                 else 'No consecutive melee poses. Use a rendered take with joint samples.')
    if frame is not None:
        result['near'] = [s for s in steps if abs(s['frame'] - frame) <= 3]
    return result, signature


def read(path, frame):
    run, identity, _, lines = receipt(path)
    request = run['request']
    states, _ = timeline(lines, request['frames'])
    result, signature = measure(lines, states, frame)
    result['identity'] = identity
    conditions = {k: v for k, v in request.items() if k.startswith('vault_') and v}
    result['controls'] = conditions
    return result, signature


def inspect(path, before=None, frame=None, *, require_grip=False):
    now, strokes = read(path, frame)
    if require_grip:
        require('longsword_grip' in now, 'No rendered longsword strike with native grip measurements')
    if before is None:
        return now
    prior, old = read(before, None)
    require(prior['identity']['shot'] == now['identity']['shot'] and prior['controls'] == now['controls'],
            'Match the shot and vault options for a comparison')
    now['before'] = prior
    # A changed fight can replace the hardest turn with a different target.
    # Show both measurements, but withhold deltas for unmatched sequences.
    if not old or not strokes or old != strokes:
        now['comparison'] = 'Unmatched strokes or targets. Review each take separately.'
        return now
    now['comparison'] = 'Peak after minus peak before by phase. Compare the indicated frames.'
    now['delta'] = {}
    for phase, group in now['phases'].items():
        then = prior['phases'].get(phase, {}).get('peak', {})
        if then:
            now['delta'][phase] = {k: round(v['value'] - then[k]['value'], 2)
                                   for k, v in group['peak'].items() if k in then}
    return now


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run', type=Path, help='Rendered Yard run.json')
    parser.add_argument('--before', type=Path, help='Baseline run.json with the same shot and vault switches')
    parser.add_argument('--frame', type=int, help='Include transitions ending within three frames of this frame')
    parser.add_argument('--require-grip', action='store_true', help='Require the current take to measure both Rosette grips')
    args = parser.parse_args()
    try:
        print(json.dumps(inspect(args.run, args.before, args.frame, require_grip=args.require_grip),
                         indent=2, allow_nan=False))
    except (OSError, KeyError, ValueError, TypeError) as problem:
        parser.error(str(problem))
