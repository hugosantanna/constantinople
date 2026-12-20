"""Measure resident coverage on exported paths and tagged runtime samples.

Run without --trace to probe the initial distribution. See Docs/CityAudit.md
for interpretations and limits. No renderer, generators or game files written.
"""
import argparse
import csv
from dataclasses import dataclass
from hashlib import sha256
import io
import json
import math
from pathlib import Path
import struct
import sys
import numpy as np
import shapely as geo

from city_audit import Audit, Scene, require
from city_audit_scene import residents
from city_audit_sight import framed, unobstructed


DEFAULT = ('ManganaWalk', 'Garden', 'GardenWalk', 'Enclosure', 'Embassy', 'Audience',
           'WellLane', 'MarketDay', 'WalkHouses', 'QuarterFlight', 'LandmarkFlight', 'PalaceFlight',
           'FaceFlight')
HEADER = ('t,stop,night,flight,eyeX,eyeY,eyeZ,yaw,pitch,hfov,walkerX,walkerY,walkerZ,'
          'visit,model,x,y,z,visible,inside,seated,lod,rendered,passing,extension').split(',')


@dataclass
class Frame:
    name: str
    eye: np.ndarray
    angles: tuple
    night: bool
    flight: bool = False
    t: float = 0.
    walker: tuple = ()
    length: float = 0.
    cut: bool = False
    route: str = ''


def route_probes(key, stops, spacing):
    """Midpoint quadrature over horizontal distance plus explicit stop cameras."""
    require(stops and any(s[1:4] != [0, 0, 0] for s in stops),
            f'{key} has no usable camera positions. Use --trace for scripted views.')
    out = []
    eye = np.array([s[1:4] for s in stops], float) + [0., 0., 1.699]
    require(np.isfinite(eye), f'{key} camera position')
    for j, stop in enumerate(stops):
        fov = stop[9] if len(stop) > 9 and type(stop[9]) in (int, float) else 82.
        angles = stop[5], stop[4], fov
        require(1. < fov < 179. and np.isfinite(angles).all(), f'{key} angle or field of view')
        if j > 0 and not stop[7]:
            distance = np.linalg.norm((eye[j]-eye[j-1])[:2])
            n = math.ceil(distance/spacing)
            for k in range(n):
                p = eye[j-1] + (eye[j]-eye[j-1])*((k+.5)/n)
                out.append(Frame('', p, angles, stop[8], length=distance/n, route=key))
        out.append(Frame(stop[0], eye[j], angles, stop[8], cut=bool(stop[7]), route=key))
    return out


def sight(scene, cast, frames, sample, visit, pos, aspect):
    """Frames on walks use 360-degree proximity. Named views use a real frustum."""
    eye = np.array([f.eye for f in frames])[sample]
    direct = np.array([f.length == 0 for f in frames])[sample]
    angles = np.array([f.angles for f in frames])[sample].T
    target = np.repeat(pos, 2, axis=0)
    target[:, 2] += (cast.height[visit, None] * [1., .64]).ravel()
    origin = np.repeat(eye, 2, axis=0)
    inside = ~np.repeat(direct, 2) | framed(target-origin, *np.repeat(angles, 2, axis=1), aspect)
    clear = np.zeros(len(target), bool)
    if inside.any():
        clear[inside] = unobstructed(scene, origin[inside], target[inside])
    return inside.reshape(-1, 2).any(1), clear.reshape(-1, 2).any(1)


def longest_empty(frames, occupied):
    """Longest contiguous span of unoccupied midpoint cells, excluding warps."""
    last = peak = 0.
    start = None
    for i, (f, present) in enumerate(zip(frames, occupied)):
        if f.cut or present:
            last = 0.
        if not f.length or present:
            continue
        if not last:
            first = i
        last += f.length
        if last > peak:
            peak, start = last, first
    return round(peak, 2), None if start is None else np.round(frames[start].eye[:2], 2).tolist()


def distribution(scene, audit, cast, root, routes, spacing, aspect):
    frames = []
    for name in routes:
        require(name.isidentifier(), 'Invalid route name')
        source = root / 'District/Saved/DistrictReview' / (name + '.json')
        frames.extend(route_probes(name, audit.load(source)['stops'], spacing))
    xyz = np.stack([p[0] for p in cast.courses])
    eye = np.stack([f.eye for f in frames])
    distances = np.array([f.length for f in frames])
    # Use plan distances and height separation for local encounters. Use
    # straight line range from the camera to the pivot for aerial views.
    samples, visits, ranges = [], [], []
    for start in range(0, len(eye), 256):
        offset = eye[start:start+256, None] - xyz
        d = np.linalg.norm(offset, axis=2)
        horizontal = np.linalg.norm(offset[:, :, :2], axis=2)
        walk = distances[start:start+256, None] > 0.
        keep = np.where(walk, (horizontal <= 24.) & (abs(offset[:, :, 2]-1.699) <= 3.), d < 120.)
        i, v = np.where(keep)
        samples.append(i+start)
        visits.append(v)
        ranges.append(np.where(walk[i, 0], horizontal[i, v], d[i, v]))
    i, v, distance = map(np.concatenate, (samples, visits, ranges))
    _, clear = sight(scene, cast, frames, i, v, xyz[v], aspect)
    # This envelope says where a course passes nearby at any time. It
    # makes no assertion about direction, occupancy or attainable timing.
    courses = [geo.LineString(p[:, :2]) if len(p) > 1 else geo.Point(p[0, :2]) for p in cast.courses]
    a, b = geo.STRtree(courses).query(geo.points(eye[:, :2]), predicate='dwithin', distance=12.)
    summary = audit.data['routes'] = {}
    on_path = distances > 0
    for night in (False, True):
        phase = 'night_filter' if night else 'day'
        allowed = ~cast.day if night else np.ones(len(cast.day), bool)
        def tally(mask):
            return np.bincount(i[allowed[v] & mask], minlength=len(frames))

        potential = np.bincount(a[allowed[b]], minlength=len(frames))
        near = tally(distance <= 12.)
        close = tally(clear & (distance <= 12.))
        standard = tally(clear & (distance < 69.3))
        extra = tally(clear & (distance >= 69.3) & ~cast.inside[v])
        for name in routes:
            take = np.array([f.route == name for f in frames])
            local = [f for f in frames if f.route == name]
            walk = take & on_path
            indices = np.flatnonzero(take & ~on_path)
            output = summary.setdefault(name, {})[phase] = {}
            if walk.any():
                total = distances[walk].sum()
                def coverage(counts):
                    return round(100*distances[walk & (counts > 0)].sum()/total, 2)

                gap, xy = longest_empty(local, (standard > 0)[take] & on_path[take])
                seen = v[walk[i] & allowed[v] & clear]
                output['path'] = dict(metres=round(total, 2), probes=int(sum(walk)),
                                      start12_pct=coverage(near), course12_plan_pct=coverage(potential),
                                      clear12_pct=coverage(close), clear24_pct=coverage(standard),
                                      max_empty24_m=gap, first_empty_cell_xy=xy,
                                      clear24_visits=len(set(seen)), clear24_models=len(set(cast.model[seen])))
            output['views'] = [
                dict(stop=frames[k].name, authored_night=bool(frames[k].night),
                     clear_standard=int(standard[k]), clear_outer_pool=int(extra[k]))
                for k in indices]
            output['views_standard'] = int(sum(standard[indices] > 0))
            output['views_outer_only'] = int(sum((extra[indices] > 0) & (standard[indices] == 0)))
    audit.note('Starts and course extents only. Night removes day-only visits. No elapsed time simulated.')
    audit.note('Walk percentages in route metres. Named views count stops with a clear head or torso ray.')
    audit.note('Outer pool is a geometric possibility at 69.3–120 m before runtime selection or limits.')


def check_result(trace, cast, audit):
    path = trace.with_name('result.txt')
    if not path.is_file():
        audit.warn('Missing result.txt. Trace completion and visit checksum unverified.')
        return
    text = path.read_text(encoding='utf-8-sig')
    info = dict(line.split('=', 1) for line in text.splitlines() if '=' in line)
    audit.check(info.get('passed') == '1', 'Runtime review did not report success')
    if 'visitCount' in info:
        require(int(info['visitCount']) == len(cast.model), 'Runtime visitor count differs from export')
    if 'visitCrc32' in info:
        require(info['visitCrc32'].upper() == cast.crc, 'Runtime visit CRC differs from export')
    else:
        audit.warn('Runtime visit checksum absent. Matching model indices alone cannot date a trace.')


def read_trace(text, cast):
    rows = csv.reader(io.StringIO(text, newline=''))
    require(next(rows, []) == HEADER, 'Unexpected crowd.csv header')
    frames, ids, visits, positions, flags = [], [], [], [], []
    prefix = None
    seen = set()
    for line, row in enumerate(rows, 2):
        require(len(row) == len(HEADER), f'Malformed crowd.csv row {line}')
        visit, model = map(int, row[13:15])
        if visit == -1:
            require(model == -1 and row[18] == '0', f'Invalid sentinel at row {line}')
            t, (night, flight) = float(row[0]), tuple(map(int, row[2:4]))
            values = np.array(row[4:13], float)
            require(np.isfinite(values).all() and 1. < values[5] < 179. and math.isfinite(t) and t >= 0
                    and night in (0, 1) and flight in (0, 1), f'Invalid camera at row {line}')
            require(not frames or frames[-1].t <= t, 'Clock moved backwards')
            frames.append(Frame(row[1], values[:3], tuple(values[3:6]), bool(night),
                                bool(flight), t, tuple(values[6:])))
            prefix = row[:13]
            seen.clear()
            continue
        require(prefix == row[:13] and visit not in seen, f'Missing sentinel or repeated visit at {line}')
        require(0 <= visit < len(cast.model) and model == cast.model[visit],
                f'Wrong bake at row {line}, visit {visit} has unexpected model {model}')
        seen.add(visit)
        visible, inside, seated, lod, recent, passing, extension = map(int, row[18:])
        require(visible == 1 and seated == cast.seated[visit] and lod >= 0
                and {inside, recent, passing, extension} <= {0, 1}, f'Bad actor flags at {line}')
        require(not (frames[-1].night and cast.day[visit]), f'Day-only visit at night, row {line}')
        pos = np.array(row[15:18], float)
        require(np.isfinite(pos), f'Invalid position at row {line}')
        ids.append(len(frames)-1)
        visits.append(visit)
        positions.append(pos)
        flags.append((inside, lod, recent, passing, extension))
    require(bool(frames), 'No runtime samples')
    return (frames, np.array(ids, int), np.array(visits, int),
            np.array(positions, float).reshape(-1, 3), np.array(flags, int).reshape(-1, 5))


def observed_change(frames, ids, visit, positions):
    """Compare the same visit at successive samples. Skip re-entries and long gaps."""
    moving = np.zeros(len(ids), bool)
    excess = np.zeros(len(ids), bool)
    latest = {}
    for k, (sample, key) in enumerate(zip(ids, visit)):
        j = latest.get(key)
        latest[key] = k
        if j is None or ids[j]+1 != sample:
            continue
        dt = frames[sample].t - frames[ids[j]].t
        if not .05 <= dt <= .8:
            continue
        distance = np.linalg.norm(positions[k, :2]-positions[j, :2])
        moving[k] = distance > .02
        excess[k] = distance > 4.*dt
    return moving, excess


def no_candidates(frames, take, occupied):
    """Elapsed span between matching empty samples, with no bridging cuts."""
    start, longest, first = None, 0., None
    for i, frame in enumerate(frames):
        if not take[i] or occupied[i]:
            start = None
            continue
        if start is not None:
            gap = frame.t-frames[i-1].t
            if gap > .8 or np.linalg.norm(frame.eye-frames[i-1].eye) > 5.:
                start = None
        if start is None:
            start = frame.t
        if frame.t-start > longest:
            first, longest = start, frame.t-start
    return round(longest, 3), first


def trace_summary(scene, audit, cast, trace, aspect):
    contents = trace.read_bytes()
    audit.data['inputs']['crowd.csv'] = sha256(contents).hexdigest()
    check_result(trace, cast, audit)
    frames, i, v, pos, flags = read_trace(contents.decode('utf-8-sig'), cast)
    inside, lod, recent, passing, extension = flags.T
    active = np.array([f.flight for f in frames])
    mode = np.array([f.night for f in frames])
    audit.check(~extension.astype(bool) | active[i], 'Aerial extension outside flight')
    require(np.all(lod < np.array([len(m['lods']) for m in scene.world['people']])[cast.model[v]]),
            'Detail level outside model roster')
    in_frame, clear = sight(scene, cast, frames, i, v, pos, aspect)
    moved, jumps = observed_change(frames, i, v, pos)
    def count(mask):
        return np.bincount(i[mask], minlength=len(frames))

    totals = np.bincount(i, minlength=len(frames))
    # A close passer behind the camera and a distant sightline across a
    # square answer different questions about a quiet stretch of street.
    eyes = np.asarray([frame.eye for frame in frames])
    nearby = count(np.linalg.norm(pos - eyes[i], axis=1) <= 24.)
    seen, submitted, extra = count(clear), count(in_frame), count(extension == 1)
    recent_clear, new = count(clear & (recent == 1)), count(clear & (extension == 1))
    displaced = count(clear & moved)
    if np.max(extra) > 32:
        audit.warn('More than 32 extended residents submitted at one sample. Review the flight limit.')
    if jumps.any():
        k = np.flatnonzero(jumps)[0]
        audit.warn(f'{jumps.sum()} paired samples exceed 4 m/s in plan. Inspect visit {v[k]} '
                   f'at {frames[i[k]].t:.3f} s for repositioning or timing.')
    gaps = int(np.count_nonzero(np.diff([f.t for f in frames]) > .8))
    if gaps:
        audit.warn(f'{gaps} gaps in the recording longer than 0.8 s.')
    results = audit.data['runtime'] = {}
    for night in (False, True):
        for aerial in (False, True):
            take = (mode == night) & (active == aerial)
            if not take.any():
                continue
            sample_ids = take[i]
            qualified = sample_ids & clear
            n = int(sum(take))
            phase = ('night' if night else 'day') + ('_flight' if aerial else '_ground')
            span, start = no_candidates(frames, take, seen)
            quiet, since = no_candidates(frames, take, nearby)
            results[phase] = dict(
                samples=n, submitted_samples=int(np.count_nonzero(totals[take])),
                within24_samples=int(np.count_nonzero(nearby[take])),
                max_outside24_s=quiet, outside24_start_s=since,
                framed_samples=int(np.count_nonzero(submitted[take])),
                clear_samples=int(np.count_nonzero(seen[take])),
                clear_and_recent_samples=int(np.count_nonzero(recent_clear[take])),
                displaced_clear_samples=int(np.count_nonzero(displaced[take])),
                median_clear=float(np.median(seen[take])), max_clear=int(seen[take].max()),
                max_empty_span_s=span, empty_start_s=start,
                clear_visits=len(set(v[qualified])), clear_models=len(set(cast.model[v[qualified]])),
                clear_displaced_visits=len(set(v[qualified & moved])),
                clear_passing_visits=len(set(v[qualified & (passing == 1)])),
                clear_seated_visits=len(set(v[qualified & cast.seated[v]])),
                clear_inside_visits=len(set(v[qualified & (inside == 1)])),
                clear_lod_rows=np.bincount(lod[qualified]).tolist(),
                extension_peak=int(np.max(extra[take])),
                extension_clear_samples=int(np.count_nonzero(new[take])),
                extension_only_samples=int(np.count_nonzero(take & (new > 0) & (new == seen))))
    audit.data['samples'] = [
        dict(t=frame.t, stop=frame.name, night=frame.night, flight=frame.flight,
             eye=frame.eye.tolist(), yaw_pitch_hfov=frame.angles, submitted=int(totals[k]),
             within24=int(nearby[k]), in_frame=int(submitted[k]), clear=int(seen[k]),
             clear_recent=int(recent_clear[k]),
             clear_displaced=int(displaced[k]), extension=int(extra[k]), clear_extended=int(new[k]))
        for k, frame in enumerate(frames)]
    audit.note('Submitted components are range candidates. Clear samples test points against fixed geometry.')
    audit.note('Within 24 m uses the 3D distance from the camera to the submitted position in any direction. '
               'It includes actors behind walls.')
    audit.note('Displaced means over 2 cm in plan at successive recorded poses 0.05–0.8 s apart. '
               'Recent means WasRecentlyRendered(0.21), which can include other views.')


def show(data):
    for text in data['observations']:
        print(text)
    if 'routes' in data:
        print('Route           phase          start12  course12  clear12  clear24   gap24 m   views +outer')
        for name, phases in data['routes'].items():
            for phase, row in phases.items():
                text = f'{name:<16}{phase:<15}'
                if 'path' in row:
                    p = row['path']
                    text += ''.join(f'{p[k]:8.1f}%' for k in
                                    ('start12_pct', 'course12_plan_pct', 'clear12_pct', 'clear24_pct'))
                    text += f'{p["max_empty24_m"]:9.1f}'
                else:
                    text += ' '*45
                print(f'{text}    {row["views_standard"]}/{len(row["views"])} +{row["views_outer_only"]}')
    for phase, row in data.get('runtime', {}).items():
        print(f'{phase} · {row["clear_samples"]}/{row["samples"]} clear, '
              f'{row["displaced_clear_samples"]} with displacement, '
              f'{row["extension_clear_samples"]} with an extended actor, '
              f'longest sampled empty span {row["max_empty_span_s"]} s, '
              f'{row["within24_samples"]}/{row["samples"]} within 24 m, '
              f'longest gap beyond 24 m {row["max_outside24_s"]} s')
    for row in data.get('samples', []):
        if row['stop']:
            print(f'{row["t"]:.3f} s  {row["stop"]}  submitted {row["submitted"]}, '
                  f'framed {row["in_frame"]}, clear {row["clear"]}, '
                  f'clear extended {row["clear_extended"]}')
    for category, label in [('warnings', 'REVIEW'), ('failures', 'FAIL')]:
        for message in data[category]:
            print(label, message)
    print('No inference of lit pixels, historical density or playability.')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2],
                     help='Constantinople1150 directory holding the matching export')
    group = cli.add_mutually_exclusive_group()
    group.add_argument('--route', action='append', help='Static route name, repeat to select several')
    group.add_argument('--trace', type=Path, help='crowd.csv from a matching -CheckCrowd run')
    cli.add_argument('--spacing', type=float, default=1., help='Maximum walk interval in metres')
    cli.add_argument('--aspect', type=float, default=16/9, help='Screen width divided by height')
    cli.add_argument('--json', action='store_true')
    args = cli.parse_args()
    audit = Audit('runtime trace' if args.trace else 'static starts')
    try:
        require(.1 <= args.spacing <= 10. and .3 < args.aspect < 5., 'Invalid spacing or aspect ratio')
        world = audit.load(args.root / 'District/Art/Scene/world.json')
        scene = Scene(args.root, world)
        cast = residents(audit, scene)
        audit.data.update(aspect=args.aspect, visit_crc32=cast.crc)
        if args.trace:
            trace_summary(scene, audit, cast, args.trace, args.aspect)
        else:
            audit.data['max_spacing_m'] = args.spacing
            distribution(scene, audit, cast, args.root,
                         list(dict.fromkeys(args.route or DEFAULT)), args.spacing, args.aspect)
    except (ValueError, OSError, IndexError, KeyError, TypeError, ImportError, struct.error, csv.Error) as exc:
        audit.check(False, f'Incomplete. {type(exc).__name__} {exc}')
    if args.json:
        print(json.dumps(audit.data, ensure_ascii=False, indent=2, allow_nan=False))
    else:
        show(audit.data)
    return int(bool(audit.data['failures']))


if __name__ == '__main__':
    sys.exit(main())
