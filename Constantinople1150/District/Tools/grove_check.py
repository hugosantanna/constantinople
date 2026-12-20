"""Check the final Mangana scene and optionally the actual Unreal review records.

Run after baking. Pass --review with the directory containing GroveLoop/,
GroveDusk/, CryptWalk/, CryptNight/ and GroveHours/ to check a game build.
"""
import argparse
import csv
from itertools import pairwise
import json
from math import ceil, cos, dist, radians, sin
from pathlib import Path

import numpy as np
from shapely.geometry import box, LineString, MultiLineString, Point

from laneaudit import decode as visits
from scenic_check import decode as scenery
from stonework import DATA, OUT, VERTEX
from streetscape import Streets


DISTRICT = Path(__file__).resolve().parents[1]
REVIEW = DISTRICT / 'Saved' / 'DistrictReview'
DEAD = {'GraveWalker', 'VaultWarden', 'TombBearer', 'AshShroud'}


def read(file):
    return json.loads(file.read_text(encoding='utf8'))


def require(condition, message):
    if not np.all(condition):
        raise ValueError(message)


def check_undergrowth(actors, residents):
    # Use the full horizontal extent of each exported mesh, independently
    # of its rotation. Leave space for the resident's arms and clothing.
    routes = MultiLineString([r['route'][:, :2] for r in residents])
    extents = {}
    for name in ('GroveBramble','GroveFern','GroveGrass','GroveRush'):
        file = DATA/(name+'.regia')
        version, count, _, _ = np.fromfile(file, dtype='<i4', count=4)
        require(version == 115023 and count > 0, f'Unreadable planting {name}')
        vertices = np.fromfile(file, dtype=VERTEX, count=count, offset=16)
        extents[name] = np.linalg.norm(vertices['pos'][:, :2], axis=1).max()
    gaps = [routes.distance(Point(x,y))-extents[name]*max(abs(sx),abs(sy))
            for name,x,y,_,yaw,sx,sy,*rest in actors if name in extents]
    require(gaps and min(gaps) > .42, 'Undergrowth reaches a porch route')
    print('Smallest planting clearance along the household paths:', round(min(gaps),3), 'm')


def check_banks(world):
    # Use exported triangle heights. The street survey measures the lane
    # above this slope and cannot establish whether a root meets the ground.
    records = read(OUT / 'GroveBanks.json')
    require({r[0] for r in records} == {'bridge','stairs'}, 'Missing planted approach')
    path = LineString([p[1:3] for p in read(OUT / 'GroveLoop.json')['path']])
    actors = {tuple(a[:8]) for a in world['actors']}
    require(('Slopes',0.,0.,0.,0.,1.,1.,1.) in actors, 'Check relief coordinates')
    file = DATA / 'Slopes.regia'
    version,n,f,_ = np.fromfile(file, dtype='<i4', count=4)
    require(version == 115023, 'Unknown relief mesh format')
    v = np.fromfile(file, dtype=VERTEX, count=n, offset=16)['pos']
    faces = np.fromfile(file, dtype='<i4', count=4*f, offset=16+n*VERTEX.itemsize)
    tri = v[faces.reshape(-1,4)[:,:3]].astype(float)
    lo, hi = tri.min(axis=1), tri.max(axis=1)
    sample = (hi[:,0]>105) & (lo[:,0]<256) & (lo[:,1]<-185) & (hi[:,1]>-306)
    tri, lo, hi = tri[sample], lo[sample,:2], hi[sample,:2]
    margin, sinks, radius = [], [], {}
    for _,key,x,y,z,yaw,scale in records:
        parts = [key+'Bark', key+'Leaves'] if key in ('Fig','Orchard') else [key]
        for model in parts:
            placement = (model, *[round(p,5) for p in (x,y,z,yaw,scale,scale,scale)])
            require(placement in actors, f'Missing plant on the approach at {x:.2f}, {y:.2f}')
            if model not in radius:
                mesh = DATA / (model+'.regia')
                count = np.fromfile(mesh,dtype='<i4',count=2)[1]
                pos = np.fromfile(mesh,dtype=VERTEX,count=count,offset=16)['pos']
                radius[model] = np.linalg.norm(pos[:,:2],axis=1).max()
            margin.append(path.distance(Point(x,y))-radius[model]*scale)
        heights = []
        for a,b,c in tri[((lo <= (x,y)) & (hi >= (x,y))).all(axis=1)]:
            u,t = np.linalg.solve(np.column_stack((b-a,c-a))[:2], (x,y)-a[:2])
            if u>=-1e-7 and t>=-1e-7 and u+t<=1.+1e-7:
                heights.append(a[2]+u*(b[2]-a[2])+t*(c[2]-a[2]))
        require(heights, f'No terrain under {key} at {x:.2f}, {y:.2f}')
        sinks.append(max(heights)-z)
    require(min(sinks) > .01 and max(sinks)<.54, 'Floating or buried verge vegetation')
    require(min(margin) > 2.65, 'Approach plants overhang the path')
    print('Verge plants',len(records),'minimum path clearance',round(min(margin),3),
          'm, root depths',round(min(sinks),3),round(max(sinks),3),'m')


APPROACHES = {
    # Model, closes at night, walking route.
    'Watch dyers bend': ('Clerk', False, True),
    'Outer arch rounds': ('PalaceGuard', False, True),
    'Inner arch rounds': ('GardenGuard', False, True),
    'Water for the dyers': ('WaterCarrier', True, True),
    'Resting bale carrier': ('BalePorter', True, False),
    'Market stair watch': ('WatchCaptain', False, True),
}


def approach_ids():
    names = [r['label'] for r in read(OUT / 'Neighbours.json')]
    require(all(names.count(label) == 1 for label in APPROACHES), 'Missing or repeated road post')
    return {label: names.index(label) for label in APPROACHES}


def check_approaches(world, roster, survey, area):
    walk = LineString([p[1:3] for p in read(OUT / 'GroveLoop.json')['path']])
    others, margins = [], []
    for name, index in approach_ids().items():
        model, day, moving = APPROACHES[name]
        actor = roster[index]
        require(world['people'][actor['model']]['key'] == model and actor['day'] == int(day),
                f'Wrong clothing or schedule for {name}')
        require((index in world['watch']) == (model == 'Clerk'), f'Incorrect torch on {name}')
        points = actor['route'][:, :3]
        require((len(points) > 1) == moving, f'Wrong activity for {name}')
        line = LineString(points[:, :2]) if moving else Point(points[0, :2])
        require(line.distance(walk) > .90 and not line.intersects(area), f'{name} crosses the ward')
        require(all(line.distance(other) > .90 for other in others), f'Crowded post at {name}')
        others.append(line)
        # Include the closing segment of the loop and inspect the whole
        # path. A clear turn at either end cannot guarantee a clear arch.
        for a,b in zip(points, np.roll(points,-1,axis=0)):
            segment = np.linspace(a, b, 2+ceil(dist(a, b)/.046))
            heights, free = survey.terrain(segment[:, :2])
            require((free > .4) & (abs(heights-segment[:, 2]) < .04), f'Floor or parapet at {name}')
        margins.append(line.distance(walk))
    print('Nearest approach route to the player line:', round(min(margins), 3), 'm')


def check_population(porch_test=None):
    world = read(DATA / 'world.json')
    grove = read(OUT / 'Grove.json')
    manifest = read(OUT / 'GrovePeople.json')
    area = box(*grove['footprint'])
    require(area.area == 120 * 156, 'Unexpected size of the burial ward')
    origin = np.array(grove['origin'])
    leaves = [a for a in world['actors'] if a[-1] == 'GroveLatch']
    homes = grove['homes']
    require(len(homes) == manifest['doorways'] == len(leaves) == 16, 'Incomplete frontage')
    require(all(not row[-2] for row in leaves), 'Static leaf in the level')
    require(len({tuple(a[1:4]) for a in leaves}) == 16, 'Duplicate door hinge')
    roster = visits((DATA / 'Visits.regiapath').read_bytes())
    require(len(roster) == world['population'], 'Incomplete cast')
    residents, night = [], []
    for index, actor in enumerate(roster):
        role = actor['day'] >> 8
        model = world['people'][actor['model']]['key']
        require((model in DEAD) == (role in (2, 3)), f'Wrong role for {model} at visit {index}')
        x, y = actor['route'][:, :2].T
        left, bottom, right, top = area.bounds
        here = (x > left) & (x < right) & (y > bottom) & (y < top)
        if role in (1, 2, 3):
            require(here, f'Visit {index} leaves the ward')
            require(not actor['day'] & 1, f'Visit {index} disabled before curfew')
            if role == 1:
                residents.append(actor)
            else:
                night.append((role, model, actor))
        else:
            require(~here, f'Unrelated visitor {index} in the ward')
    require(len(residents) == len(homes), 'Missing household')
    street = Streets(False)
    courses = []
    for i, (resident, (x, y, angle, _)) in enumerate(zip(residents, homes, strict=True)):
        a = radians(angle)
        tangent = np.array([cos(a), sin(a)])
        outward = np.array([-sin(a), cos(a)])
        centre = np.array([x, y]) + origin[:2]
        hinge = centre - .62*tangent + .117*outward
        require(any(dist(leaf[1:3], hinge) < .001 and leaf[4] == angle and
                    abs(leaf[3] - origin[2]) < .001 for leaf in leaves), f'Hinge {i} misplaced')
        path = resident['route'][:, :2] - centre
        along = path @ outward
        require(resident['route'][0, 3] == 1., f'Outdoor stop index {i}')
        require(2. < abs(path[0] @ tangent) < 2.8 and abs(path[1:] @ tangent) < .001,
                f'Resident {i} misses the workstation or doorway')
        require(along[0] > 1.7 and along[1] > 1.9 and along[-1] < -1.3 and
                (np.diff(along[1:]) < 0).all(), f'Resident {i} never steps inside')
        segment = np.linspace(path[0], path[1], 101) + centre
        heights, free = street.terrain(segment)
        require((free >= .34) & (abs(heights-origin[2]) <= .02),
                f'Daytime household route {i} obstructed')
        spans = np.linalg.norm(np.diff(path,axis=0),axis=1)
        length = spans.sum()
        courses.append(f"{resident['pause']} {spans[0]*100} {length*100}")
        require(length/3.56 < 1.76 and resident['pause']+.47+3.56 < 5.03,
                f'Resident {i} too fast or misses curfew')
    check_undergrowth(world['actors'], residents)
    check_banks(world)
    check_approaches(world, roster, street, area)
    if porch_test:
        import subprocess
        subprocess.run([porch_test.resolve()], input='\n'.join(courses)+'\n', text=True, check=True)
    require(len(night) == len(manifest['night']) == 26, 'Night cast size')
    require(sum(role == 3 for role, _, _ in night) == 6, 'Expected six below ground')
    require({model for _, model, _ in night} == DEAD, 'Missing night model')
    stairs = 0
    for i, ((role, model, actor), entry) in enumerate(zip(night, manifest['night'], strict=True)):
        course = actor['route']
        require(entry['model'] == model and entry['inside'] == (role == 3), f'Night role {i}')
        require(abs(actor['pause'] - entry['arrival']) < .0001, f'Night delay {i}')
        require(np.allclose(course[:, :3], entry['path'], atol=.0001, rtol=0.), f'Night path {i}')
        turn = entry['turn']
        require(course[0, 3] == turn and 0 <= turn < len(course)-1, f'Invalid turn {i}')
        if role == 3:
            require(course[:, 2] < origin[2]-6, f'Vault path {i} above floor')
        else:
            require(actor['pause'] > 6 and abs(course[turn:, 2] - origin[2]).max() < .01,
                    f'Lane patrol {i} has a premature or buried loop')
            if turn:
                stairs += 1
                dz = np.diff(course[:turn+1, 2])
                require((dz >= -.001) & (dz < .181), f'Bad step on ascent {i}')
                require(dz.sum() > .3, f'Ascent {i} starts above the stairs')
    require(stairs == 6, 'Expected six figures taking the crypt stairs')
    scenic = scenery((DATA / 'Scenic.regiapath').read_bytes(),
                     read(OUT / 'ScenicPopulation.json'), world)
    for row, line, *_ in scenic:
        require(not line.intersects(area), f"Scenic route {row['id']} crosses the ward")
    print('Mangana population: 16 doors and households, 20 lane and 6 vault patrols, 6 stair ascents')


def check_walks():
    itinerary = read(OUT / 'GroveLoop.json')
    street = Streets(False)
    with np.load(OUT / 'MapAll.npz') as survey:
        require(not survey['edge'].any(), 'Reachable ground meets an open edge')
    lengths = {}
    for day, evening in (('GroveLoop', 'GroveDusk'), ('CryptWalk', 'CryptNight')):
        stops = read(REVIEW / (day+'.json'))['stops']
        dark = read(REVIEW / (evening+'.json'))['stops']
        expected = [p[:4] for p in stops]
        if day == 'CryptWalk':
            # The evening circuit goes round the other way to test both
            # directions through the two aisles and burial recesses.
            expected = [[label, 2*threshold[0]-x, y, z] for label, x, y, z in expected]
        require(expected == [p[:4] for p in dark], f'{day} and {evening} differ')
        for name, route, night in ((day, stops, False), (evening, dark, True)):
            require(all(p[7] == (i == 0) and p[8] == night for i, p in enumerate(route)),
                    f'Wrong hour or a teleport after the start in {name}')
            lengths[name] = (len(route), sum(dist(p[1:4], q[1:4]) for p,q in pairwise(route)))
        if day == 'CryptWalk':
            require(stops[0][1:4] == stops[-1][1:4] == threshold, 'Crypt disconnected from porch')
            require(min(p[3] for p in stops) < threshold[2]-6., 'Walk misses lower level')
            indoors = LineString([p[1:3] for p in stops if p[3] < threshold[2]-6.])
            continue
        require([p[:4] for p in stops] == itinerary['path'], 'Guide and engine routes differ')
        threshold = next(p[1:4] for p in stops if p[0] == 'Crypt')
        require(stops[0][0] == 'Pier' and stops[-1][0] == 'HillNorth', 'Wrong endpoints')
        require(lengths[day][1] < 1000 and itinerary['metres']['Crypt'] < 500, 'Opening walk length')
        for a,b in pairwise(stops):
            # The outdoor survey has one height per cell. The separate crypt
            # tests cover the lower floor and the return flight.
            n = ceil(dist(a[1:3], b[1:3])/.04)
            z, clear = street.terrain(np.linspace(a[1:3], b[1:3], n+1))
            require((clear >= .108).all() and abs(np.diff(z)).max() <= .205,
                    f'Broken surface between {a[0]} and {b[0]}')
    # Measure the full segment including the turning points, independently
    # of the timing and speed of the visitor in the recorded walks.
    outdoors = LineString([p[1:3] for p in itinerary['path']])
    gaps = []
    for i, actor in enumerate(read(OUT / 'GrovePeople.json')['night']):
        patrol = np.array(actor['path'])[actor['turn']:]
        walk = indoors if actor['inside'] else outdoors
        gap = walk.distance(LineString(patrol[:, :2]))
        require(gap >= .69, f'Patrol {i} turns {gap:.3f} m from the visitor line')
        gaps.append(gap)
        if not actor['inside']:
            for p, q in pairwise(patrol):
                sample = np.linspace(p, q, 1+ceil(dist(p, q)/.045))
                height, free = street.terrain(sample[:, :2])
                require((free >= .34) & (abs(height-sample[:, 2]) <= .02),
                        f'Patrol {i} clips a street obstacle')
    print('Closest settled patrol to walking line:', round(min(gaps), 3), 'm')
    print('Continuous walking routes:', {k:(n, round(m, 2)) for k,(n,m) in lengths.items()})
    return lengths


def check_rounds(directory, name):
    posts = approach_ids()
    positions = {i: [] for i in posts.values()}
    with (directory / name / 'crowd.csv').open(encoding='utf-8-sig', newline='') as source:
        for sample in csv.DictReader(source):
            i = int(sample['visit'])
            if i in positions and sample['visible'] == '1':
                positions[i].append((float(sample['x']), float(sample['y'])))
    for post,index in posts.items():
        model, day, moving = APPROACHES[post]
        path = positions[index]
        if day and name == 'GroveDusk':
            require(not path, f'{post} present after closing')
            continue
        require(len(path) > 1, f'Missing {post} in {name}')
        if moving:
            minimum = 1.8 if model == 'WatchCaptain' else 6.
            require(np.linalg.norm(np.ptp(path, axis=0)) > minimum, f'{model} failed to walk in {name}')


def check_review(directory, lengths):
    for name in [*lengths, 'GroveHours']:
        lines = (directory / name / 'result.txt').read_text(encoding='utf-8-sig').splitlines()
        result = dict(row.split('=', 1) for row in lines if '=' in row)
        def expect(key, value):
            require(result.get(key) == str(value),
                    f'{name} expected {key}={value}, found {result.get(key)}')
        expect('passed', 1)
        expect('groveDoors', 16)
        entries = {'GroveLoop': 'ManganaPier', 'GroveDusk': 'GroveNight',
                   'CryptWalk': 'ManganaGrove'}
        if name in entries:
            expect('groveEntry', entries[name])
            expect('groveEntryShut', 16 if name == 'GroveDusk' else 0)
        expect('groveMistakes', 0)
        expect('portraitGaps', 0)
        if name in lengths:
            expect('contactFrames', 0)
            expect('groveArea', 1)
            expect('groveBelow', int(name in ('CryptWalk', 'CryptNight')))
            require(float(result['maxAirborneSec']) == 0, f'Lost the ground in {name}')
            require(float(result['maxFloorErrorCm']) < 5., f'Step height in {name}')
            stops, length = lengths[name]
            expect('stops', stops)
            require(.9*length < float(result['metres']) < 1.1*length, f'Wrong distance for {name}')
        if name in ('GroveLoop', 'GroveDusk'):
            expect('groveRoundTrip', 1)
            check_rounds(directory, name)
        if name == 'GroveLoop':
            expect('groveActiveHomes', 16)
            require(int(result['groveErrands']) >= 16, 'Missing work area return')
        if name in ('GroveLoop', 'CryptWalk'):
            expect('grovePeakShut', 0)
            expect('groveLane', 0)
            expect('groveVault', 0)
        else:
            expect('grovePeakShut', 16)
            expect('groveLane', 20)
            expect('groveVault', 6)
        if name == 'GroveHours':
            expect('grove.Open', '16,0,16,0,0')
            expect('grove.Patrol', '0,16,0,20,6')
            expect('grove.Clear', '0,16,0,0,0')
            expect('grove.OpenAgain', '16,0,16,0,0')
            expect('groveReopened', 16)
            expect('groveRemainingShut', 0)
        print(name, result['stops'], 'stops,', result['metres'], 'm,', result['comment'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--review', type=Path)
    parser.add_argument('--porch-test', type=Path, help='Local testporch.cpp executable')
    args = parser.parse_args()
    check_population(args.porch_test)
    walks = check_walks()
    if args.review:
        check_review(args.review, walks)
