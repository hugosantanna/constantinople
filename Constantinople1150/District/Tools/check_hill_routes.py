"""Read-only proof for a 115081 city or First Hill Scene directory.

Run python -B Tools/check_hill_routes.py Checks/Campaign/Scene --hill. The grids are the baked resident
surveys. Collision and sight checks still need the live TestCampaign walk.
"""
import argparse
import ast
from collections import Counter
import json
from math import dist, hypot
from pathlib import Path
import struct


def bakery_stations(records, friends=None):
    """Bind repeated costumes to their own counter, regardless of actor order."""
    # Only the generated Vines Lane cast can reuse the Mese costumes. Match
    # the actual XYZ in metres so a duplicate seller at either till still fails.
    home = {friend['key']: friend['at'] for friend in friends or ()}
    if friends is not None:
        assert len(friends) == 3 and set(home) == {'BreadSeller', 'BreadBuyer', 'Kneader'}
    stations, resident = {}, {}
    for key, point, flags, inside in records:
        assert inside > 0, (key, point, 'outside First Hill')
        lookup = stations
        if key in home and dist([v * .01 for v in point], home[key]) < .001:
            assert flags == 0, (key, 'wrong home shift')
            lookup = resident
        assert key not in lookup, ('duplicate station', key, point)
        lookup[key] = (*point[:2], flags & 1, inside)
    assert resident.keys() == home.keys(), ('missing home station', home.keys() - resident.keys())
    assert {'Kneader', 'OvenHand', 'BreadSeller', 'BreadBuyer'} <= stations.keys()
    assert not stations['BreadSeller'][2]
    assert hypot(stations['BreadSeller'][0] + 13755, stations['BreadSeller'][1] - 13297) < 5
    return len(stations), len(resident)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scene', type=Path)
    parser.add_argument('--area', type=Path, default=Path(__file__).with_name('campaign_area.py'),
                        help='read a different compiled-map boundary definition')
    parser.add_argument('--hill', action='store_true', help='require the First Hill roles and every paired drill')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Run these checks without Python optimisation (-O)')
    area = ast.parse(args.area.read_text('utf8'))
    rim = next(ast.literal_eval(node.value) for node in area.body
               if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') == 'RIM')
    edges = tuple(zip(rim, rim[1:] + rim[:1]))

    def margin(x, y):
        return min(((b-a)*(y-u) - (v-u)*(x-a)) / hypot(b-a, v-u)
                   for (a, u), (b, v) in edges)


    world = json.loads((args.scene / 'world.json').read_text('utf8'))
    people = [entry['key'] for entry in world['people']]
    raw = (args.scene / 'Visits.regiapath').read_bytes()
    cursor = 0

    def take(fmt):
        nonlocal cursor
        record = struct.Struct('<' + fmt)
        result = record.unpack_from(raw, cursor)
        cursor += record.size
        return result


    tag, count = take('2i')
    assert tag == 115081 and count == world['population']
    rows, voices, stations, roles = [], {}, [], Counter()
    harvest = []
    drills = []
    for i in range(count):
        costume, expression, flags, n, facing, *_ = take('4i7f')
        voice, part = (flags >> 2) & 63, flags >> 8
        assert 0 <= part <= 15 and 0 <= voice <= 12 and 0 < n <= 8096
        assert not part or (not voice and not flags & 2 and expression <= 1)
        roles[part] += 1
        points = [take('5f') for j in range(n)]
        x, y = points[0][:2]
        inside = min(margin(x0 * .01, y0 * .01) for x0, y0, *_ in points)
        rows.append((costume, inside))
        if args.hill and part == 4:
            assert flags == 1025 and n == 1 and points[0][3] == 0.
            drills.append((people[costume], *[v*.01 for v in points[0][:3]], facing))
        if args.hill and part == 12:
            assert people[costume] == 'FH_VineCarrier' and flags & 1
            pauses = [p for p in points if p[3] > 0.]
            assert len(pauses) == 2 and pauses[0] == points[0]
            harvest.append(tuple(value * .01 for p in pauses for value in p[:2]))
        if voice:
            assert n == 1 and voice not in voices
            voices[voice] = (x, y, flags & 1, inside)
        if expression == 2:
            assert n == 1
            stations.append((people[costume], points[0][:3], flags, inside))

    assert set(voices) == set(range(1, 13)) and min(row[3] for row in voices.values()) > 0
    house = args.scene.parent / 'ManganaHome.json'
    friends = json.loads(house.read_text('utf8'))['friends'] if args.hill and house.is_file() else None
    mese, loft = bakery_stations(stations, friends)
    print('workstations', mese, 'in the original district,', loft, 'at Vines Lane')
    assert voices[5][2] and voices[6][2]
    assert hypot(voices[5][0] + 16920, voices[5][1] - 15195) < 240
    assert hypot(voices[6][0] + 16920, voices[6][1] - 15195) < 240
    homes, = take('i')
    for k in range(homes):
        index, seed, duty, marks, size = take('5i')
        assert rows[index][0] == len(people) - homes + k and rows[index][1] > 0
        cursor += size + 12 * marks

    floors, = take('i')
    survey = []
    for _ in range(floors):
        z, width, height, x, y, step = take('f2i3f')
        survey.append((x, y, width, height, step, cursor))
        cursor += width * height
    assert cursor == len(raw)
    print('actors', count, 'inside', sum(m > 0 for _, m in rows), 'voices', len(voices),
          'homes', homes, 'floors', floors, 'roles', dict(sorted(roles.items())))
    if args.hill:
        assert all(m > 0 for _, m in rows)
        assert set(roles) == set(range(16))
        # The same rig has two jobs. Keep the vineyard round and verify
        # that the fruit court has its own loading and unloading stops.
        expected = [(285.64, -492.69, 305.32, -477.98)]
        if 'figCourt' in world:
            expected.append((249.12, -381.89, 257.39, -379.69))
        assert tuple(roles[i] for i in range(10,16)) == (1,4,len(expected),1,2,3)
        assert all(dist(a, b) < .04 for a, b in zip(sorted(harvest), sorted(expected)))
        print('Verified independent fruit deliveries', len(harvest))
        pairs = [(52.5, 169.5, -.347), (-200.74, 264.6, -.33)]
        if 'eastPalaceJobs' in world:
            pairs.append((139.685, 558.12, -15.))
        assert (roles[1], roles[4], roles[6], roles[7], roles[8]) == (16, 2*len(pairs), 1, 1, 10)
        # Each pair faces inwards across the authored 1.45 m exercise gap.
        for x,y,z in pairs:
            for rig,dx,yaw in (('DrillEast',0.,0.),('DrillWest',1.45,180.)):
                assert sum(name==rig and dist(p,(x+dx,y,z,yaw))<.002 for name,*p in drills)==1,(rig,x,y)
        print('Verified drill positions and headings',len(pairs),'pairs')

    for label, path in (('well', [(-17301, 15356), (-16920, 15195)]),
                        ('bakery', [(-14162, 12872), (-14077, 13133), (-13871, 13124)])):
        tested = 0
        for (a, u), (b, v) in zip(path, path[1:]):
            for k in range(101):
                px, py = a + (b-a)*k/100, u + (v-u)*k/100
                samples = []
                for x, y, width, height, step, start in survey:
                    ix, iy = round((px-x)/step), round((py-y)/step)
                    if 0 <= ix < width and 0 <= iy < height:
                        samples.append(raw[start + iy*width + ix])
                assert any(samples), (label, px, py, samples)
                tested += 1
        print(label, tested, 'samples clear in the baked survey')


if __name__ == "__main__":
    main()
