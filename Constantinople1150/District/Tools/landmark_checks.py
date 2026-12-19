"""Cheap geographic checks, independent of the editor or a city bake."""
import argparse
import json
from pathlib import Path

import numpy as np
from shapely import points
from shapely.geometry import Polygon

import landmark_sites as sites


def check():
    zones = sites.reservations()
    assert len({z['id'] for z in zones}) == len(zones)
    assert all(z['grade'] in 'ABCDE' and z['source'] for z in zones)
    for z in zones:
        assert not sites.clear(*z['centre']), z['id']
        assert not sites.clear(*z['polygon'][0]), z['id']
        assert z['id'] in sites.conflicts(z['polygon']), z['id']
    # Regress against transposed axes, sign errors and a change of origin.
    for key,xy in [('sophia',(0.,0.)), ('eirene',(-7.1,-180.)),
                   ('hippodrome',(-183.7,413.)), ('constantine',(-640.6,387.)),
                   ('george',(230.9,-616.2)), ('pantokrator',(-2295.8,2.5))]:
        assert np.linalg.norm(np.subtract(sites.site(key)['centre'],xy)) < .2, key
    geo = sites.geography()
    for matrix in (geo.t,geo.m,geo.g):
        for key,pt in matrix.items():
            # The city study intentionally interpolates some stretch ends.
            if matrix is geo.m and (key<4 or key>98):continue
            if matrix is geo.g and key>107:continue
            assert not sites.clear(*sites.local(*pt)), (key,pt)
    for key in ('Q763854','Q742474','Q588892','Q139437125'):
        from shapely.geometry import Point
        assert Polygon(sites.site('hippodrome')['polygon']).covers(Point(sites.local(*geo.site(key))))
    # All corners and both street endpoints lie outside the reserve here.
    # An edge still crosses the protected aqueduct.
    footprint = ((-2158,392),(-2154,392),(-2154,458),(-2158,458))
    assert all(sites.clear(x,y) for x,y in footprint)
    assert not sites.clear_polygon(footprint)
    assert not sites.clear_path(footprint[1:3])
    assert 'valens' in sites.conflicts(footprint)
    assert sites.clear(-2158,392,4) and not sites.clear(-2158,392,16)
    assert sites.clear(-400,154,6)
    print(len(zones),'protected areas, coordinate and intersection checks passed')


def check_walk(folder):
    """Check the current build against the planning layer, without re-baking."""
    with np.load(folder/'MapAll.npz') as data:
        origin = [float(data['x']),float(data['y'])]
        step = float(data['unit'])
        y,x = np.nonzero(data['reach'][4::10,4::10])
    candidates = origin + (10*np.column_stack((x,y))+4)*step
    tree = sites._grid()[1]
    covered = np.zeros(len(candidates),bool)
    covered[tree.query(points(candidates),predicate='intersects')[0]] = True
    assert covered.all(), candidates[~covered][:8]
    residents = json.loads((folder/'Neighbours.json').read_text(encoding='utf-8'))
    for r in residents:
        for p in r['xy']:
            assert not sites.clear(*p), (r['label'],p)
    print(len(candidates),'walk samples, spacing',step*10,'m and',
          len(residents),'sets of route anchors covered')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--walk', type=Path, help='Checks folder of a district bake')
    args = parser.parse_args()
    check()
    if args.walk:
        check_walk(args.walk)
