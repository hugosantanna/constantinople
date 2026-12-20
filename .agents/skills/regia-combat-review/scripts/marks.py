"""Measure a floating label independently of camera motion in a rendered Vault take."""
import argparse
import collections
import itertools
import json
import math
from pathlib import Path

from contact import receipt, require, timeline


def measure(lines, events, width, height):
    """Screen coordinates and movement are in pixels of the original take."""
    require(width > 0 and height > 0, "Invalid viewport")
    narrow = width < height * 1.28
    scale = min(width / (756 if narrow else 1160), height / (1000 if narrow else 760))
    sources = {e['serial']: (i, e) for i, batch in events.items() for e in batch}
    frames = collections.defaultdict(dict)
    tracks = collections.defaultdict(list)
    for line in lines:
        if not line.startswith('mark '):
            continue
        _, frame, serial, kind, target, *raw = line.split()
        i, key = int(frame), int(serial)
        value, age, x, y, u, v, w, h, alpha = map(float, raw)
        require(key in sources and 0 <= i < len(events), "Unknown event or frame")
        when, event = sources[key]
        require(when <= i and kind.casefold() == event['kind'] and int(target) == event['target']
                and abs(value - event['amount']) < .052, f"Caption changed event {key}")
        require(key not in frames[i] and (not tracks[key] or tracks[key][-1]['frame'] < i),
                f"Duplicate or reversed label on frame {i}")
        require(all(map(math.isfinite, (value, age, x, y, u, v, w, h, alpha))) and
                0 <= age <= 1 and 0 <= alpha <= 1 and w > 0 and h > 0 and
                w-.1 <= u <= width-w+.1 and h-.1 <= v <= height-h+.1, f"Bad mark on frame {i}")
        row = dict(frame=i, age=age, anchor=[x, y], centre=[u, v], radius=[w, h], alpha=alpha)
        frames[i][key] = row
        tracks[key].append(row)
    require(tracks, "No caption trace. Use a new rendered take with damage numbers enabled.")
    overlaps, jumps, gaps = [], [], []
    for i, frame in frames.items():
        for (a, p), (b, q) in itertools.combinations(frame.items(), 2):
            if min(p['alpha'], q['alpha']) < .15:
                continue
            # Ignore roundoff to hundredths of a pixel in each measurement.
            if all(abs(p['centre'][j] - q['centre'][j]) < p['radius'][j] + q['radius'][j] - .05
                   for j in range(2)):
                overlaps.append(dict(frame=i, serials=[a, b]))

    def offset(row):
        x, y = row['anchor']
        u, v = row['centre']
        age = row['age']
        return u-x, v-y + age * (104 - 24*age) * scale

    for key, rows in tracks.items():
        for p, q in zip(rows, rows[1:]):
            if q['frame'] != p['frame'] + 1:
                gaps.append(dict(serial=key, before=p['frame'], after=q['frame']))
                continue
            require(p['age'] <= q['age'], f"Reversed age for {key}")
            if min(p['alpha'], q['alpha']) < .15:
                continue
            a, b = offset(p), offset(q)
            event = sources[key][1]
            # Older takes allowed the projection to drag labels off the HUD.
            # Keep that comparison and separately report displacement beyond
            # the current cap on camera following in DelveMarks::Place.
            dt = min(q['age'] - p['age'], .075) * scale
            dx, dy = (v-u for u, v in zip(p['anchor'], q['anchor']))
            follow_x = min(max(dx, -245*dt), 245*dt)
            follow_y = min(max(dy, -180*dt), 54*dt)
            jumps.append(dict(frame=q['frame'], serial=key, kind=event['kind'], value=event['amount'],
                              screen=round(math.dist(p['centre'], q['centre']), 2),
                              anchor=round(math.hypot(dx, dy), 2),
                              adjustment=round(math.hypot(b[0]-a[0]+dx-follow_x, b[1]-a[1]+dy-follow_y), 2),
                              residual=round(math.dist(a, b), 2)))
    def worst(field):
        return sorted(jumps, key=lambda step: -step[field])[:10]

    def p95(field):
        return sorted(step[field] for step in jumps)[math.ceil(.95*len(jumps))-1] if jumps else None

    return dict(total_marks=len(tracks), visible_steps=len(jumps), frames=len(frames),
                overlap_count=len(overlaps), overlaps=overlaps[:10], gap_count=len(gaps), gaps=gaps[:10],
                largest=worst('residual'), fastest=worst('screen'), adjusted=worst('adjustment'),
                p95_screen=p95('screen'), p95_adjustment=p95('adjustment')), tracks


def inspect(path, serial=None):
    run, identity, _, lines = receipt(path)
    _, events = timeline(lines, run['request']['frames'])
    report, tracks = measure(lines, events, *identity['size'])
    if serial is not None:
        require(serial in tracks, f"No rendered mark for serial {serial}")
        report['track'] = tracks[serial]
    return dict(identity=identity, **report)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run', type=Path)
    parser.add_argument('--serial', type=int, help='Include every sample of one event')
    opts = parser.parse_args()
    try:
        print(json.dumps(inspect(opts.run, opts.serial), indent=2, allow_nan=False))
    except (OSError, KeyError, ValueError, TypeError) as problem:
        parser.error(str(problem))
