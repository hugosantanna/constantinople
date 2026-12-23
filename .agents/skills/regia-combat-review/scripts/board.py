"""Measure the regular sword against the Sentinel shield in a rendered Vault take."""
import argparse
import json
from pathlib import Path

import joints
import strike
from contact import participants, receipt, require, timeline
try:
    import numpy as np
    from numpy.linalg import norm
except ModuleNotFoundError as exc:
    if __name__ == '__main__' and exc.name == 'numpy':
        raise SystemExit('Shield geometry needs NumPy. Use strike.py for point distances.') from exc
    raise
import board_mesh as mesh


SOURCE = Path(strike.__file__).resolve().parents[4] / 'Constantinople1150/District/Source/Regia'
# Native Point rounds to .01 cm. Each point can move <.00867 cm. The three
# 30 cm shield axes give <=.001 Frobenius error, <=.002 after rigid fitting.
# At 45 cm this costs <.10 cm including origin. The hilt, 85.6 cm tip and
# projected roll contribute <.04 cm including blade width. Round up jointly.
PAD = .15


def dot(x, y):
    return np.sum(x * y, axis=-1)


def divide(x, y):
    return np.divide(x, y, out=np.zeros_like(x), where=abs(y) > 1e-15)


def nearest(start, end, faces):
    """One segment per triangle, or broadcast a single segment across all."""
    a, b, c = faces.transpose(1, 0, 2)
    start, end = np.broadcast_to(start, a.shape), np.broadcast_to(end, a.shape)
    d, normal = end-start, np.cross(b-a, c-a)
    dd, nn = dot(d, d), dot(normal, normal)
    best = np.full(len(faces), np.inf)
    line, face = np.zeros_like(a), np.zeros_like(a)

    def keep(p, q, valid=True):
        square = dot(p-q, p-q)
        use = valid & (square < best)
        best[use], line[use], face[use] = square[use], p[use], q[use]

    sides = ((a, b), (b, c), (c, a))

    def inside(point):
        valid = nn > 1e-14
        for u, v in sides:
            valid &= dot(np.cross(v-u, point-u), normal) >= -1e-11
        return valid

    # Crossing and projected endpoints in the face interior.
    denom = dot(normal, d)
    t = divide(dot(normal, a-start), denom)
    point = start + d * t[:, None]
    keep(point, point, (abs(denom) > 1e-15) & (t >= 0) & (t <= 1) & inside(point))
    for p in (start, end):
        q = p + normal * divide(dot(normal, a-p), nn)[:, None]
        keep(p, q, inside(q))
    # Interior and boundary minima between the segment and each triangle edge.
    for u, v in sides:
        e = v-u
        ee, de = dot(e, e), dot(d, e)
        r, s = dot(u-start, d), dot(u-start, e)
        det = dd*ee - de*de
        t, g = divide(ee*r-de*s, det), divide(de*r-dd*s, det)
        keep(start+d*t[:, None], u+e*g[:, None],
             (det > 1e-14) & (t >= 0) & (t <= 1) & (g >= 0) & (g <= 1))
        for p in (start, end):
            keep(p, u + e * np.clip(divide(dot(p-u, e), ee), 0, 1)[:, None])
        keep(start + d * np.clip(divide(r, dd), 0, 1)[:, None], u)
    return np.sqrt(best), line, face


def clearance(blade, target, hilt, axis):
    """Return minimum, a witness pair and the shield triangle index."""
    gap, foot, face = nearest(hilt + axis*6.75, hilt + axis*mesh.TIP, target)
    # Opposite fuller ridges are within .57 cm of any axial point. Thus one
    # is at most hypot(axis gap, .57) away. The blade fits a 2.7 cm cylinder.
    limit = np.hypot(gap.min(), .57) + 1e-6
    indices = np.flatnonzero(gap <= limit + 2.7)
    # Projection on any unit axis bounds a triangle pair from below. Use
    # the closest shield-to-spine direction for each candidate shield face.
    direction = divide(face[indices]-foot[indices], gap[indices, None])
    minimum = np.einsum('ijd,id->ij', target[indices], direction).min(1)
    lower, upper = target[indices].min(1)-limit, target[indices].max(1)+limit
    best = (np.inf, None, None, None)
    for offset in range(0, len(blade), 64):
        chunk = blade[offset:offset+64]
        mask = ((chunk.min(1)[:, None] <= upper) & (chunk.max(1)[:, None] >= lower)).all(2)
        i, j = np.nonzero(mask)
        bound = minimum[j] - np.einsum('ijd,id->ij', chunk[i], direction[j]).max(1)
        use = bound <= min(limit, best[0] + 1e-6)
        i, j = i[use], j[use]
        if not len(i):
            continue
        for reverse in (False, True):
            first, second = chunk[i], target[indices[j]]
            if reverse:
                first, second = second, first
            for k in range(3):
                distances, p, q = nearest(first[:, k], first[:, (k+1) % 3], second)
                z = distances.argmin()
                if distances[z] < best[0]:
                    if reverse:
                        p, q = q, p
                    best = (distances[z], p[z], q[z], indices[j[z]])
                    if best[0] == 0:
                        return best
    require(best[0] <= limit, 'No valid blade witness within geometric bound')
    return best


def basis(points, weapon):
    """Rigid registration only. Reject missing, scaled, skewed and mirrored axes."""
    origin = points[0]
    columns = (points[1:4]-origin).T / 30
    require(np.isfinite(points).all() and norm(columns) < 2, 'Invalid shield coordinates')
    u, _, vt = np.linalg.svd(columns)
    rotation = u @ vt
    require(np.linalg.det(rotation) > 0 and norm(columns-rotation) <= .00101, 'Invalid shield axes')
    hilt = rotation.T @ (weapon['root']-origin)
    z = rotation.T @ (np.asarray(weapon['tip'])-weapon['root'])
    y = rotation.T @ (points[4]-weapon['root'])
    require(abs(norm(z)-mesh.TIP) < .018 and abs(norm(y)-30) < .018, 'Invalid sword or roll length')
    z = mesh.unit(z)
    require(abs(y @ z) < .031, 'Invalid sword roll axis')
    y = mesh.unit(y - z*(y @ z))
    return hilt, np.array([np.cross(y, z), y, z]), rotation


def inspect(path, serial=None):
    run, identity, _, lines = receipt(path)
    require(run['renderer'].casefold() != 'nullrhi', 'Expected a rendered combat take')
    states, events = timeline(lines, run['request']['frames'])
    actors = participants(lines, states)
    guards = {key: (frame, hit['target']) for key, (frame, hit) in strike.leads(states, events).items()
              if hit['kind'] == 'guard' and actors.get(hit['target']) == 'sentinel'
              and states[frame]['weapon'] == 'sword'}
    if serial is None:
        serial = next(iter(guards), None)
    require(serial in guards, 'Expected a regular sword guard against a Sentinel')
    impact, target = guards[serial]
    sample = strike.measure(lines, states, events, serial)
    edges = {row['frame']: row for row in sample['track']}
    require(impact in edges, 'Missing lead shield edge at impact')
    swing = joints.analyse(lines, states, impact)['swing']
    blades = {b['frame']: b for b in swing if b['actor'] == target}

    observed, previous = {}, -1
    for line in lines:
        if line != 'board' and not line.startswith('board '):
            continue
        fields = line.split()
        require(len(fields) == 19, 'Expected five board landmarks including weapon Y')
        frame, pulse, actor = map(int, fields[1:4])
        require(previous < frame < len(states), f'Invalid or repeated board frame {frame}')
        previous = frame
        if pulse != serial and frame not in blades:
            continue
        require(frame in blades and actor == target, f'Wrong stroke or target at frame {frame}')
        if frame < impact:
            require(pulse == -1 and blades[frame]['ms'] <= .1, f'Invalid approach at frame {frame}')
        else:
            require(pulse == serial and frame in edges, f'Wrong board serial or missing edge at frame {frame}')
        observed[frame] = np.array(fields[4:], float).reshape(5, 3)
    require(impact in observed, 'No five-point board trace at impact. Record a new rendered take.')
    require(mesh.fingerprint(SOURCE) == mesh.GEOMETRY, 'Stale geometry. Review WatchShield, Blade and FBench.')
    parts = mesh.shield()
    faces = np.concatenate(list(parts.values()))
    labels = np.repeat(list(parts), [len(v) for v in parts.values()])
    blade = mesh.sword()
    rows = []
    for frame, points in observed.items():
        hilt, axes, rotation = basis(points, blades[frame])
        edge = edges.get(frame)
        if edge:
            local = rotation.T @ (edge['mark']-points[0])
            require(norm(local-[14.585, 10.206, 24.639]) < .09,
                    f'Board disagrees with block_edge on frame {frame}. Check ShieldArm.')
        gap, p, q, index = clearance(blade @ axes + hilt, faces, hilt, axes[2])
        stage = 'approach' if frame < impact else 'impact' if frame == impact else 'recovery'
        rows.append(dict(frame=frame, stage=stage, contact_ms=blades[frame]['ms'],
                         mesh_gap_cm=round(float(gap), 4), part=str(labels[index]),
                         lower_cm=max(0., np.floor((gap-PAD)*1000)/1000),
                         upper_cm=np.ceil((gap+PAD)*1000)/1000,
                         station_cm=round(float((p-hilt) @ axes[2]), 3),
                         blade_local=p.round(4).tolist(), shield_local=q.round(4).tolist(),
                         edge_mark_cm=edge and edge['edge_mark_cm']))
    return dict(identity=identity, geometry=mesh.GEOMETRY, serial=serial, target=target, frame=impact,
                unobserved_frames=sorted(blades.keys()-observed.keys()),
                phases_missing=[s for s in ('approach', 'recovery') if not any(r['stage'] == s for r in rows)],
                track=rows)


def summary(result):
    identity = result['identity']
    yield (f"{identity['group']}/{identity['shot']}  {identity['target']}  {identity['binary'][:12]}"
           f"  guard {result['serial']}  target {result['target']}  cm")
    yield 'frame   phase       gap         bounds        station   shield part'
    for r in result['track']:
        yield (f"{r['frame']:5}   {r['stage']:8}  {r['mesh_gap_cm']:7.4f}  "
               f"{r['lower_cm']:7.3f}..{r['upper_cm']:7.3f}  {r['station_cm']:7.2f}   {r['part']}")
    if result['unobserved_frames']:
        yield 'No board sample on same-target blade frames ' + ', '.join(map(str, result['unobserved_frames']))
    if result['phases_missing']:
        yield 'No samples for ' + ', '.join(result['phases_missing'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run', type=Path, help='Yard run.json')
    parser.add_argument('--serial', type=int, help='Select a guard instead of the first sword guard')
    parser.add_argument('--text', action='store_true')
    args = parser.parse_args()
    try:
        report = inspect(args.run, args.serial)
        print('\n'.join(summary(report)) if args.text else json.dumps(report, indent=2, allow_nan=False))
    except (OSError, ValueError, KeyError, TypeError, np.linalg.LinAlgError) as exc:
        parser.error(str(exc))
