"""Measure the resident's weapon and torso travel through a landed cut in a Yard trace."""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path

from contact import DAMAGE, FPS, participants, receipt, require, timeline
import motion
from strike import leads


def path(poses, times, frames, hit):
    """Use the most withdrawn and extended samples about the damage pose."""
    _, contact, duration = times[hit]
    start = .25 * contact
    end = contact + .60 * (duration - contact)
    if times[frames[0]][0] > start or times[frames[-1]][0] < end:
        return None

    def separation(f):
        # Ties prefer the sample nearest the hit, including during hit pause.
        return motion.step(poses[hit], poses[f])['blade_deg'], -abs(f-hit)

    before = [f for f in frames if f < hit and times[f][0] >= start]
    after = [f for f in frames if f > hit and times[hit][0] < times[f][0] <= end]
    if not before or not after:
        return None
    first, last = max(before, key=separation), max(after, key=separation)
    totals = defaultdict(float)
    missing = set()
    peaks = {}
    held = 0
    for g in range(first+1, last+1):
        f = g-1
        a, b = poses[f], poses[g]
        if times[f][0] == times[g][0]:
            held += 1
        step = motion.step(a, b)
        # Each step ends at g. On ties keep the first matching frame.
        side = 'approach_peak' if g <= hit else 'departure_peak'
        if side not in peaks or step['blade_deg'] > peaks[side]['blade_deg']:
            peaks[side] = dict(frame=g, blade_deg=step['blade_deg'], tip_cm=step['tip_cm'])
        for key in ('blade_deg', 'tip_cm', 'haft_cm', 'shoulders_deg', 'stance_deg'):
            if key in step:
                totals[key] += step[key]
            else:
                missing.add(key)
        totals['world_tip_cm'] += math.dist(a['tip'], b['tip'])
        totals['root_cm'] += math.dist(a['feet'], b['feet'])
    result = {k: round(v, 2) for k, v in totals.items()}
    result.update({k: None for k in missing})
    active = times[last][0] - times[first][0]
    return dict(frames=[first, last], holds=held, approach_deg=separation(first)[0],
                departure_deg=separation(last)[0], active_ms=round(active*1000, 1),
                display_ms=round((last-first)*1000/FPS, 1), **peaks, **result)


def measure(lines, states, events):
    poses, _, coverage = motion.samples(lines, states)
    actors = participants(lines, states)
    times = {}
    strokes = defaultdict(list)
    for row in lines:
        if row.startswith('blade '):
            parts = row.split()
            f = int(parts[1])
            times[f] = tuple(map(float, parts[4:7]))
            strokes[poses[f]['stroke']].append(f)
    hits = []
    seen = set()
    for serial, (f, event) in leads(states, events).items():
        require(f in times, f'Missing blade sample for pulse {serial}')
        pose = poses[f]
        key = pose['stroke']
        require(key not in seen, f'Repeated lead for stroke {key}')
        seen.add(key)
        frames = sorted(strokes[key])
        elapsed, contact, duration = times[f]
        require(0 < contact < duration and elapsed >= contact-.0001 and pose['actor'] == event['target'],
                f'Pulse {serial} does not match the struck target or scheduled contact')
        require(all(times[i][1:] == (contact, duration) for i in frames),
                f'Changed contact or duration at stroke {key}')
        require(all(times[i][0] <= times[i+1][0] for i in frames[:-1]),
                f'Reversed action clock at stroke {key}')
        readings = path(poses, times, frames, f)
        # The pose follows one opponent. Other numbers can light up at the
        # same instant, including an unrelated projectile or elemental tick.
        outgoing = [dict(e, creature=actors.get(e['target'])) for e in events[f]
                    if e['actor'] == 0 and e['target'] > 0 and e['kind'] in DAMAGE]
        hits.append(dict(frame=f, serial=serial, weapon=pose['weapon'], beat=pose.get('beat'),
                         action=pose['action'], kind=event['kind'], amount=event['amount'],
                         foe=pose['actor'], creature=actors.get(pose['actor']),
                         targets=sorted({poses[i]['actor'] for i in frames}),
                         outgoing_at_frame=outgoing,
                         contact_ms=round(contact*1000, 1), duration_ms=round(duration*1000, 1),
                         observed=readings))
    return dict(coverage=coverage, contacts=hits)


def inspect(file):
    run, identity, _, lines = receipt(file)
    req = run['request']
    require(run['renderer'] == 'offscreen' and not req.get('logic_only'), 'Expected a rendered run')
    states, events = timeline(lines, req['frames'])
    require(all(math.isfinite(s['clock']) for s in states), 'Invalid clock')
    controls = {k: v for k, v in req.items() if k in ('frames', 'view') or (k.startswith('vault_') and v)}
    return dict(identity=identity, controls=controls, **measure(lines, states, events),
                notes='Select the samples farthest in angle from impact, from 25% into wind-up through 60% of recovery. '
                      'Each peak marks the end frame of the largest angular step in that part of the path. '
                      'Targets are pose targets. Outgoing at frame includes all outgoing hit, crit and guard events '
                      'at contact, including any independent damage sources. '
                      'Null means a missing interval or joint. Angular travel sums unsigned changes of '
                      'the 3D haft-to-tip direction, including turns. Tip and haft remove translation. '
                      'World tip retains it. Use the displayed samples only. Compare the same move, '
                      'creature, contact type and heading. Check stance turns and the original frames.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run', type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(inspect(args.run), allow_nan=False, indent=2))
    except (OSError, ValueError, KeyError, TypeError) as problem:
        parser.error(str(problem))
