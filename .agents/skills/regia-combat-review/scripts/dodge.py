"""Review sampled Bell Vault dodge poses from verified rendered Yard receipts."""
import argparse
import json
import math
from pathlib import Path

from contact import FPS, receipt, require, timeline
import joints
from motion import POINTS, subtract


BOOTS = ('ankle_l', 'ankle_r', 'toe_l', 'toe_r')
TORSO = ('shoulder_l', 'shoulder_r', 'pelvis')


def sockets(lines, states):
    """Keep holes visible. A missing motion or stride row is not an idle pose."""
    body, legs = {}, {}
    for line in lines:
        if not line.startswith(('motion ', 'stride ')):
            continue
        parts = line.split()
        require(len(parts) > 2, 'Incomplete joint sample')
        f = int(parts[1])
        if parts[0] == 'stride':
            require(f not in legs, f'Repeated stride frame {f}')
            legs[f], = joints.footwork([line], states, f)
            continue
        xyz = list(map(float, parts[2:]))
        require(f not in body and 0 <= f < len(states) and len(xyz) == 3*len(POINTS)
                and all(map(math.isfinite, xyz)), f'Invalid or repeated motion frame {f}')
        row = body[f] = {k: joints.triple(xyz, 3*i) for i, k in enumerate(POINTS)}
        require(math.dist(row['shoulder_l'], row['shoulder_r']) > 1, f'Collapsed shoulders at {f}')
    for f in legs.keys() & body.keys():
        require(body[f]['feet'] == legs[f]['root'], f'Root mismatch at {f}')
    return body, legs


def changes(f, states, legs):
    """Consecutive 3D steps in the room and after subtracting root translation."""
    if f-1 not in legs or f not in legs:
        return []
    a, b = legs[f-1], legs[f]
    return [dict(frames=[f-1, f], part=k, clock_ms=round((states[f]['clock']-states[f-1]['clock'])*1000),
                 root_cm=round(math.dist(a['root'], b['root']), 2),
                 world_cm=round(math.dist(a[k], b[k]), 2),
                 pose_cm=round(math.dist(subtract(a[k], a['root']), subtract(b[k], b['root'])), 2))
            for k in BOOTS]


def segment(frames, states, pulse, body, legs):
    first, last = frames[0], frames[-1]
    next_state = states[last+1] if last+1 < len(states) else None
    previous = states[first-1]['action'] if first else None
    after = next_state['action'] if next_state else None
    motion = [f for f in frames if f in body]
    stride = [f for f in frames if f in legs]
    both = [f for f in motion if f in legs]
    clocks = [states[f]['clock'] for f in frames]
    require(all(a <= b for a, b in zip(clocks, clocks[1:])), f'Clock reversed in dodge at {first}')
    roots = {f: body[f]['feet'] if f in body else legs[f]['root'] for f in frames if f in body or f in legs}
    path = None
    if first != last and first in roots and last in roots:
        dx, dy, _ = subtract(roots[last], roots[first])
        net = math.hypot(dx, dy)
        path = dict(net_xy_cm=round(net, 2),
                    heading_deg=round(math.degrees(math.atan2(dy, dx)), 2) if net > .1 else None)

    # Z is measured from the room floor by DelveStage. Shoulder and boot
    # centres are sockets, so these ranges do not measure skin or blade clearance.
    def bounds(rows, selected, key):
        if not selected:
            return None
        pairs = [(rows[f][key][2], f) for f in selected]
        return dict(min_cm=min(pairs)[0], min_frame=min(pairs)[1],
                    max_cm=max(pairs)[0], max_frame=max(pairs)[1])

    heights = {k: bounds(body, motion, k) for k in TORSO + ('tip',)}
    heights.update({k: bounds(legs, stride, k) for k in BOOTS})
    above = [f for f in both if min(legs[f][k][2] for k in BOOTS) > body[f]['pelvis'][2]]
    inverted = [f for f in above if body[f]['pelvis'][2] > max(body[f][k][2] for k in TORSO[:2])]
    steps = [row for f in frames[1:] for row in changes(f, states, legs)]
    adjacent = [changes(f, states, legs) for f in (first, last+1)]
    peaks = {k: max(steps, key=lambda row: row[k], default=None) for k in ('world_cm', 'pose_cm')}
    phase = [legs[f]['phase'] for f in stride]
    # Estimate the next sample from the observed phase slope. A 30 Hz
    # recording can switch actions before it ever shows phase 1.
    exit_note = 'unknown'
    if not next_state:
        exit_note = 'end_of_recording'
    elif after in ('stagger', 'hit', 'down') or next_state['hp'] <= 0:
        exit_note = 'hurt_or_down'
    elif after == 'dodge':
        exit_note = 'new_dodge_or_phase_reset'
    elif len(stride) == len(frames) and clocks[-1] > clocks[0] and next_state['clock'] >= clocks[-1]:
        slope = (phase[-1]-phase[0]) / (clocks[-1]-clocks[0])
        if slope > 0:
            projected = phase[-1] + (next_state['clock']-clocks[-1]) * slope
            exit_note = 'early_change' if projected < .99 else 'near_expected_end'
    bounds_f = [stride[0], stride[-1]] if stride else None
    return dict(frames=[first, last], clock_s=[clocks[0], clocks[-1]],
                elapsed_observed_ms=round(1000*(clocks[-1]-clocks[0])),
                frozen_links=sum(a == b for a, b in zip(clocks, clocks[1:])),
                weapon=states[first]['weapon'], previous=previous, next=after,
                event=pulse, exit=exit_note, path=path,
                coverage=dict(frames=len(frames), motion=len(motion), stride=len(stride), paired=len(both),
                              missing_motion=[f for f in frames if f not in body],
                              missing_stride=[f for f in frames if f not in legs],
                              boot_links=len(steps)//len(BOOTS)),
                stride_frames=bounds_f, phase_bounds=[phase[0], phase[-1]] if stride else None,
                travel_cm=[legs[f]['travel'] for f in bounds_f] if stride else None,
                heights=heights, boots_above_hips=above if both else None,
                inverted_frames=inverted if both else None, boot_peaks=peaks,
                entry=max(adjacent[0], key=lambda row: row['pose_cm'], default=None),
                exit_step=max(adjacent[1], key=lambda row: row['pose_cm'], default=None))


def read(path):
    run, identity, _, lines = receipt(path)
    request = run['request']
    require(run['renderer'] == 'offscreen' and not request.get('logic_only'), 'Expected a rendered run')
    states, events = timeline(lines, request['frames'])
    require(all(math.isfinite(s['clock']) for s in states), 'Invalid combat clock')
    body, legs = sockets(lines, states)
    pulses = {}
    for f, group in events.items():
        for event in group:
            if event['kind'] == 'dodge' and event['actor'] == 0:
                require(f not in pulses, f'Repeated dodge event at {f}')
                pulses[f] = event
    groups = []
    for f, state in enumerate(states):
        if state['action'] != 'dodge':
            continue
        reset = f in legs and f-1 in legs and legs[f]['phase'] < legs[f-1]['phase']
        if not groups or f != groups[-1][-1]+1 or f in pulses or reset:
            groups.append([])
        groups[-1].append(f)
    # Older receipts omit later opt-in switches such as VaultForce.
    # Match the effective pilot settings, and retain every enabled mode.
    controls = {k: v for k, v in request.items() if k in ('frames', 'view') or (k.startswith('vault_') and v)}
    return dict(identity=identity, controls=controls, fps=FPS,
                dodges=[segment(g, states, pulses.pop(g[0], None), body, legs) for g in groups],
                events_without_dodge_pose=sorted(pulses))


def inspect(path, before=None):
    now = read(path)
    if before:
        prior = read(before)
        require(prior['identity']['shot'] == now['identity']['shot'] and prior['controls'] == now['controls'],
                'Match shot, duration, view and vault controls before comparing')
        now['before'] = prior
    now['interpretation'] = (
        'Clock bounds cover sampled dodge frames. XY heading follows net root displacement from +X toward +Y. '
        'Boot peaks use consecutive frames. Pose removes translation and retains turning. '
        'Inversion requires all four boot sockets above the pelvis and both shoulders below it. '
        'Heights are sockets above the room floor. An exit estimate cannot establish completion. '
        'Compare different fights separately.')
    return now


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run', type=Path)
    parser.add_argument('--before', type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(inspect(args.run, args.before), indent=2, allow_nan=False))
    except (OSError, ValueError, KeyError, TypeError) as problem:
        parser.error(str(problem))
