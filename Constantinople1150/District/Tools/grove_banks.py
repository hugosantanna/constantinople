"""Planted slopes along the two public approaches to the burial ward.

An invented verge for the walk. The shade trees, low scrub and wind-bent
cypresses stay behind the parapets. Plant directly into the triangular relief
instead of projecting down from the raised road or the market stairs.
"""
from math import hypot
from random import Random

import numpy as np
import shapely as shp

from district_land import eastern_grid, interpolate
from grove_site import FRONT, LEFT, UPPER
from grove_trees import TREES, UNDERGROWTH
from landmark_sites import conflicts
from stonework import emit, OUT, place


def positions():
    from grove_access import deck, N

    rng = Random(112903)
    grid = eastern_grid()
    # The landing-road corridor includes the shoulders on either side.
    # Only its unbuilt bank can receive vegetation. The actual road,
    # houses, gates and every protected monument remain clear.
    bridge = shp.LineString([deck(i/N)[:2] for i in range(N+1)])
    gardens = [
        shp.box(214.2, -291., 239.7, FRONT-.7).difference(bridge.buffer(3.26)),
        shp.box(239.7, -300., 251.6, FRONT-1.4),
        shp.box(115., UPPER-9.88, LEFT-.67, UPPER-2.79),
        shp.box(115., UPPER+2.79, LEFT-.67, UPPER+9.88),
    ]
    forest = shp.union_all(gardens)
    # Use a conservative crown radius, measured in the exported plant
    # library. A canopy should never float over a route or a lamp.
    radii = dict(zip(TREES+UNDERGROWTH, (2.02,2.08,1.92,4.87,4.29,1.,.68,.66,.69)))
    radii.update(Fig=3.34, Orchard=2.91)
    stand = []
    patch = []
    for part,scarp in enumerate(gardens):
        left,bottom,right,top = scarp.bounds
        side = 'bridge' if part < 2 else 'stairs'
        for large,count in ((True,(23,14,8,8)[part]),(False,(188,93,91,91)[part])):
            accepted = 0
            for _ in range(count*48):
                if accepted >= count:
                    break
                x,y = rng.uniform(left,right), rng.uniform(bottom,top)
                if large:
                    cultivar = ('Orchard','Fig') if part == 1 else ('Fig',)
                    choices = (*TREES[:3],*TREES[:3],*TREES[3:],*cultivar,*cultivar)
                    key = rng.choice(choices)
                    scale = rng.uniform(.58,.99) if key in TREES else rng.uniform(.75,1.165)
                else:
                    key = rng.choices(UNDERGROWTH, weights=(3,4,5,4))[0]
                    scale = rng.uniform(.69,1.53)
                radius = radii[key]*scale
                pt = shp.Point(x,y)
                if not scarp.contains(pt) or forest.boundary.distance(pt) < radius:
                    continue
                if large:
                    if any(hypot(x-u,y-v) < max(3.69, .86*(r+radius)) for u,v,r in stand):
                        continue
                else:
                    if any(hypot(x-u,y-v)<.73 for u,v,r in stand):
                        continue
                    if any((x-u)**2+(y-v)**2 < .54**2 for u,v in patch):
                        continue
                footprint = shp.box(x-radius,y-radius,x+radius,y+radius)
                if set(conflicts(footprint.exterior.coords)) - {'sea-road'}:
                    continue
                root = (.48 if large else .38)*scale
                ground = interpolate(grid, x+np.array([0,root,-root,0.,0.]),
                                     y+np.array([0,0.,0.,root,-root]))
                # Sink the root on a cross-slope. Reject a step too large for
                # a single clump of grass to follow without floating blades.
                fall = float(ground[0]-min(ground))
                if not large and fall > .14*scale:
                    continue
                z = float(ground[0])-fall-(.091 if large else .028)*scale
                if large:
                    stand.append((x,y,radius))
                else:
                    patch.append((x,y))
                accepted += 1
                yield side, key, x, y, z, rng.uniform(-180.,180.), scale


def build():
    plantings = list(positions())
    for _,key,x,y,z,yaw,scale in plantings:
        if key in ('Orchard','Fig'):
            for part in ('Bark','Leaves'):
                place(key+part,(x,y,z),yaw,scale,limit=177.)
        else:
            place(key,(x,y,z),yaw,scale,limit=265. if key in TREES else 58.)
    emit(OUT/'GroveBanks.json', plantings)
    trees = sum(key not in UNDERGROWTH for _,key,*_ in plantings)
    print('Mangana approach planting',trees,'trees',len(plantings)-trees,'ground plants')
