"""Jointed masonry in front of simple collision. All measures are in metres.

A face points along local +Y. Fractures change the outline of individual stones.
Pores, tooling, the small vine cut and salt efflorescence live in the material.
"""
from random import Random

import stonework as sw


def frieze(t, x, y, z, width, height=.36, tint=.93):
    """A carved facing on a single stone string. Keep the top rail level."""
    a, b = x-width/2, x+width/2
    t.box('PalatineVein', x, y+.011, z-.021, width+.009, .092, height+.042, .012, c=tint)
    front = y+.060
    repeat = max(1, round(width/(4.*height)))
    t.face('PalatineVine', [(a,front,z), (a,front,z+height), (b,front,z+height), (b,front,z)],
           tint, [(0.,1.), (0.,0.), (repeat,0.), (repeat,1.)])


def stone(t, rng, left, right, bottom, top, y, projection, tint, surface='PalatineBlock'):
    """One face, with eight broken corners, bevel facets and a crown.

    The open back is sunk in the parent wall. A larger chipped corner exposes
    the darker backing. Use a private random stream to keep other props fixed.
    """
    u, v = sw.matfactors(surface)
    ox, oy = rng.random(), rng.random()
    x, z = (left+right)*.5, (bottom+top)*.5
    half, rise = (right-left)*.5, (top-bottom)*.5
    h = min(half, rise)
    grain = rng.uniform(.62, .93)*tint
    # Clockwise in X/Z gives the seaward normal +Y.
    corners = []
    crack = rng.randrange(7)
    for i, (sx, sz) in enumerate(((-1,1), (1,1), (1,-1), (-1,-1))):
        cut = h*rng.uniform(.069,.234)
        if crack == i:
            cut *= 2.34
        a, b = (sx*(half-cut), sz*rise), (sx*half, sz*(rise-cut*rng.uniform(.42,1.46)))
        corners.extend((a,b) if i%2 else (b,a))
    foot, lip, cap = [], [], []
    tilt = rng.uniform(-.27,.27)
    for dx,dz in corners:
        bevel = min(h*.26, rng.uniform(.52,1.78)*projection*.59)
        p = projection * rng.uniform(.88, 1.04) * (1.+tilt*dx/half)
        foot.append((x+dx, y-.021, z+dz))
        lip.append((x+dx, y+.48*p, z+dz))
        cap.append((x+dx*(1.-bevel/half), y+p, z+dz*(1.-bevel/rise)))
    centre = (x, y+1.018*projection, z)
    def front(pts, shade):
        uv = [(ox+a/u,oy-c/v) for a,b,c in pts]
        t.face(surface, pts, grain*shade, uv)
    for i,j in enumerate(range(-1,7)):
        t.face(surface, [foot[j],foot[i],lip[i],lip[j]], grain*.78)
        front([lip[j],lip[i],cap[i]], .96)
        front([lip[j],cap[i],cap[j]], .96)
        front([cap[j],cap[i],centre], 1.)


def dress(t, x, y, z, width, height, rows=2, gauge=.83, depth=.052, key='', tint=1., surface='PalatineBlock'):
    """Bond adjacent courses across a plinth, opening or projecting pier."""
    rng = Random(sw.seedfor('ashlar '+repr((key, t.x,t.y,t.z,t.a,x,y,z))))
    left, right = x-width/2, x+width/2
    count = max(1, round(width/gauge))
    for j in range(rows):
        base = z+height*j/rows
        end = z+height*(j+1)/rows
        step = width/count
        splits = [left]
        for i in range(1, count+(j%2 if count>1 else 0)):
            splits.append(left+(i-(j%2)*.5+rng.uniform(-.123,.123))*step)
        splits.append(right)
        for a,b in zip(splits,splits[1:]):
            stone(t,rng,a+.006,b-.006,base+.006,end-.006,y,
                  depth*rng.uniform(.73,1.23),tint,surface)


def tide(t, centre, length, front, sea, u0=0.):
    """Wet masonry goes from 1.25 m above sea to .75 m below it."""
    x, x1 = centre-length/2, centre+length/2
    low, high = sea-.75, sea+1.25
    u1 = u0 + length/4.8
    t.face('BoukoleonPlinth', [(x,front,low),(x,front,high),(x1,front,high),(x1,front,low)],
           .93, [(u0,1.),(u0,0.),(u1,0.),(u1,1.)])
