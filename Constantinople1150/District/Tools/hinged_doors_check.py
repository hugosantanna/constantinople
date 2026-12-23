"""Exercise First Hill door mounts without starting the editor or baking a city."""
import argparse
from collections import Counter
import json
from math import cos, radians, sin
from pathlib import Path
import re
import tempfile

import numpy as np
import stonework as sw
import monastery_fronts as fronts
from hinged_doors import bakehouse
from mason import Frame
from monastery_church_body import WIDTH
from monastery_church_front import EXON, PORTAL_HALF, WEST, leaves, portal
from monastery_front_check import geometry
from monastery_site import NAOS, at


def mounts():
    """Read actual runtime dimensions, so an art or code change can fail this proof."""
    source = (Path(__file__).resolve().parents[1]/'Source/Regia/HingedDoors.cpp').read_text('utf8')
    rows = re.findall(r'\{TEXT\("(\w+)"\),([^{}]+?),(true|false)\}', source)
    specs = {}
    for name, values, domestic in rows:
        span, depth, height, sill, arc, seconds = [float(v.rstrip('f')) for v in values.split(',')]
        assert seconds > 0. and 0. < abs(arc) < 180.
        specs[name] = (span*.01, depth*.01, height*.01, sill*.01, arc, domestic == 'true')
    assert len(specs) == 8
    return specs


def fixture():
    leaves()
    f = Frame(sw.Piece('DoorTestChurch'), (EXON+WEST)*.5, 0., NAOS, 90.)
    portal(f, PORTAL_HALF*2, WIDTH, 3.193, True)
    bakehouse(Frame(sw.Piece('DoorTestHouse'), 42., 18., -.72, -153.), 2.34)
    homes = fronts.register()
    # Nine placements share six sets of art. Exercise copies on opposite
    # sides of the street without importing the campaign scene generator.
    for i, k in enumerate((0, 1, 3, 4, 2, 5, 0, 5, 4)):
        front = Frame(None, 13.*i, 52., 1., 37. if i<6 else 217.)
        at(front, homes[k]['door'], *fronts.HINGE, static=False, style='AbbeyLatch')
    from monastery_rooms import cell, SLEEP, PIN
    from monastery_residence import cell_leaf
    leaf = cell_leaf()
    for j in SLEEP:
        at(cell(j), leaf, *PIN, static=False, style='CellLatch')
    from quay_plan import PLOTS
    for plot in PLOTS:
        if plot.opening in ('room','home'):
            at(plot.frame(), homes[plot.finish]['door'], -.62,.076,0.,static=False,style='StreetLatch')
    from stable_parts import PALACE, finishes, source, tack_door
    tack_door(source(PALACE), finishes({'materials': {}}))
    return dict(actors=sw.chunks, meshes=sw.mesh_records)


def axis(degrees):
    return np.array([cos(radians(degrees)), sin(radians(degrees)), 0.])


def check_frontages(world):
    """The city walk must test the current district, including its eastern streets."""
    source = Path(__file__).resolve().parents[1]/'Source/Regia/FirstHillFrontages.h'
    native = {k: int(v) for k, v in
              re.findall(r'constexpr\s+int\s+(\w+)\s*=\s*(\d+)\s*;', source.read_text('utf8'))}
    types = world['eastHouseholds']['types']
    actors = world['actors']
    street = Counter(r[-1] for r in actors)
    blinds, bars = (Counter(tuple(r[1:8]) for r in actors if r[-1] == tag)
                     for tag in ('QuayBlind', 'QuayBar'))
    assert blinds == bars and all(n == 1 for n in blinds.values()), 'Unpaired or doubled blind'
    assert all(not r[-2] for r in actors if r[-1] in ('QuayBlind', 'QuayBar')), 'Fixed counter'
    landing = sum(r[0] == 'FH_BoukoleonStoreBlind' and r[-1] == 'QuayBlind' for r in actors)
    bread = sum(r[0] == 'FH_PalaceRationBlind' and r[-1] == 'QuayBlind' for r in actors)
    expected = dict(AbbeyHomes=street['AbbeyLatch'], MonasteryCells=street['CellLatch'],
                    TackRooms=street['TackLatch'],
                    QuayRooms=street['StreetLatch']-types['room'], EastRooms=types['room'],
                    QuayCounters=street['QuayBlind']-types['counter']-landing-bread,
                    EastCounters=types['counter'], BoukoleonCounters=landing,
                    KitchenCounters=bread)
    assert native == expected, ('First Hill frontage counts need review', native, expected)
    print('First Hill', 2+sum(street[t] for t in ('AbbeyLatch', 'CellLatch', 'StreetLatch', 'TackLatch')),
          'entrances and', len(blinds), 'counter pairs')


def audit(world):
    specs = mounts()
    moving = [r for r in world['actors'] if r[-1] in specs]
    rooms = world.get('eastHouseholds', {}).get('types', {}).get('room', 0)
    assert len(moving) == 28+rooms, [(r[0], r[-1]) for r in moving]
    assert sum(r[-1]=='TackLatch' for r in moving) == 1
    assert {r[-1] for r in moving} == set(specs)
    homes = [r for r in moving if r[-1] == 'AbbeyLatch']
    assert sorted(Counter(r[0] for r in homes).values()) == [1, 1, 1, 2, 2, 2]
    assert len({tuple(r[1:4]) for r in homes}) == 9, 'Overlapping hinge pins'
    cells = [r for r in moving if r[-1] == 'CellLatch']
    assert len(cells) == 6 and len({r[0] for r in cells}) == 1
    assert len({tuple(r[1:4]) for r in homes+cells}) == 15
    shops = [r for r in moving if r[-1] == 'StreetLatch']
    assert len(shops) == 8+rooms and len({tuple(r[1:4]) for r in homes+cells+shops}) == 23+rooms
    singles, pairs = [], []
    for name, x, y, z, yaw, sx, sy, sz, limit, static, style in moving:
        rec = world['meshes'][name]
        assert not any((static, limit, rec['collision'], rec['proxy'], rec['df'], rec['nanite'])), name
        assert (sx, sy, sz) == (1., 1., 1.), name
        span, depth, height, sill, arc, domestic = specs[style]
        pos, _ = geometry(name, False)
        assert np.isclose(pos[:, 2].min(), sill) and np.isclose(pos[:, 2].max(), height+sill), name
        assert np.max(abs(pos[:, 1])) <= depth+.0001, (name, 'hardware beyond the guard')
        assert span-.005 <= pos[:, 0].max() <= span+.0001, (name, 'latch seam')
        closed = yaw if domestic else yaw-arc
        along = axis(closed)
        seam = np.array([x, y, z])+along*span
        # Project both the rotating guard and all handle vertices on the
        # closed opening. At full travel only the near edge can intrude.
        projected = pos[:, 0]*cos(radians(arc))-pos[:, 1]*sin(radians(arc))
        clear = span-max(depth, float(projected.max()))
        assert clear > .77, (name, clear)
        if domestic:
            singles.append(clear)
        else:
            pairs.append((style, seam, along, clear))
    assert len(singles) == 24+rooms and len(pairs) == 4
    print('%d houses, %d cells, %d street doors (%d east) and one tack room, minimum opening %.3f m' %
          (len(homes), len(cells), len(shops), rooms, min(singles)))
    for first, second, required in (('GeorgeNorth', 'GeorgeSouth', 3.), ('BakeLeft', 'BakeRight', 1.6)):
        (_, a, u, left), (_, b, v, right) = [r for r in pairs if r[0] in (first, second)]
        assert np.allclose(a, b, atol=.0025, rtol=0.) and u.dot(v) < -.999, (first, second, a, b)
        assert left+right >= required, (first, second, left+right)
        print(first, second, 'meet closed and clear %.3f m open' % (left+right))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scene', type=Path, help='read an existing First Hill world.json')
    args = parser.parse_args()
    if args.scene:
        sw.DATA = args.scene.parent
        world = json.loads(args.scene.read_bytes())
        sw.mesh_records.update(world['meshes'])
        check_frontages(world)
        audit(world)
    else:
        with tempfile.TemporaryDirectory(prefix='RegiaDoorCheck_') as folder:
            sw.DATA = Path(folder)
            audit(fixture())
