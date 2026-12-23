"""Return four ambient circuits to the surface of the occupied hillside.

Source street actors and the large city stay intact. Replace only point
arrays of the four identifiable background walks in the First Hill cut.
"""
from math import ceil,dist
from itertools import pairwise
import struct

import numpy as np
from fig_plan import BEND,CROSS,UPHILL,EAST,SPURS,FOOT,LAND,SIDE,DROP,ground
from monastery_site import point


# Bounding rectangles (metres) in the original path stream. People and
# row order can change without accidentally targeting another street.
BEFORE={
    (211.93,-421.88,289.92,-390.71):'north',
    (237.66,-432.09,325.36,-398.14):'garden',
    (263.34,-442.14,320.64,-418.67):'terrace',
    (283.24,-449.99,315.69,-440.07):'alley',
}


def round_corners(line):
    """Cut the tip of a turn while keeping the route inside its lane."""
    result=[]
    for i,c in enumerate(line):
        a,b=line[i-1],line[(i+1)%len(line)]
        t=min(.79,dist(c,a)*.32,dist(c,b)*.32)
        left,right=(np.array(c)+(np.array(q)-c)*(t/dist(c,q)) for q in (a,b))
        result.extend([left,.25*(left+right)+.5*np.array(c),right])
    return result


def graded(line):
    out=[]
    for a,b in pairwise(line+[line[0]]):
        n=max(1,ceil(dist(a,b)/1.04))
        for x,y in np.linspace(a,b,n,endpoint=False):
            out.append((x,y,ground(x,y)+.018))
    return out


def alley():
    # Outbound and return walkers each have their own track, including
    # on the new seven-step descent. Check the seam as well as the steps.
    run=[]
    for s in (-1.,1.):
        half=[point(x,y+s*.421) for x,y in BEND]
        side=SIDE+s*.421
        half.extend([point(LAND,side),point(FOOT,side,-DROP+.058)])
        for x,y in ((264.88,-391.19+s*.47),(262.37,-389.82+s*.441)):
            half.append((x,y,ground(x,y)+.014))
        if s<0:
            run.extend(half)
            x,y=261.93,-389.82
            run.append((x,y,ground(x,y)+.014))
        else:
            run.extend(reversed(half))
    return run+[point(-101.64,100.)]


def circuits():
    # Retain the old uphill turn. The return continues to the fruit sellers
    # and the west lane instead of crossing the cooper's ground floor.
    north=[(211.99,-421.54),(212.45,-421.88),(239.25,-412.76),
           (255.46,-405.96),(260.35,-403.97),(260.96,-402.38),
           (261.54,-397.52),(261.64,-394.93),*SPURS[2][-2::-1],
           (240.44,-399.17),(242.40,-404.11),(243.67,-408.85),
           (238.75,-411.53),(212.41,-420.75)]
    garden=[(244.52,-409.48),(253.81,-405.51),(259.66,-402.86),
            (259.93,-399.67),(260.95,-395.04),*EAST[3:],
            *CROSS[-2:5:-1],*reversed(UPHILL[4:7]),
            (239.94,-394.89),(241.86,-398.95),(243.42,-403.42)]
    terrace=[(-103.04,106.86),(-103.04,72.37),(-96.55,61.94),(-89.37,59.31),
             (-73.68,59.24),(-72.91,59.79),(-73.63,60.31),(-88.79,60.34),
             (-95.85,62.95),(-98.32,66.14),(-100.97,72.06),(-100.98,106.86),(-101.96,108.11)]
    return dict(north=graded(round_corners(north)),garden=graded(round_corners(garden)),
                terrace=[point(*p) for p in round_corners(terrace)],alley=alley())


def key(coords):
    bounds=(*coords[:,:2].min(axis=0),*coords[:,:2].max(axis=0))
    return next((name for survey,name in BEFORE.items() if dist(survey,bounds)<.035),None)


def redirected(source,name,line):
    n=struct.unpack_from('<i',source)[0]
    header=struct.pack('<i',len(line))+source[4:20]
    assert len(line)>2 and 0<n<16385 and name in BEFORE.values()
    return header+(np.asarray(line)*100.).astype('<f4').tobytes()+source[20+12*n:]
