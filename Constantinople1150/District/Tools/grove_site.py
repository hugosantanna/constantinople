"""Fictional burial lane off the road from Mangana to the First Hill.

Metres in the local Hagia Sophia frame. The doorway, walk, domestic frontage
and ground share a single datum. The terrace occupies whole cells of the
eastern relief. Its placement makes no archaeological claim.
"""
import numpy as np

X, Y, Z = 224., -123., -12.42
LEFT, RIGHT, FRONT, REAR = 164., 284., -222., -66.
BOUNDS = (LEFT, FRONT, RIGHT, REAR)
LOCAL = (LEFT-X, FRONT-Y, RIGHT-X, REAR-Y)
SHOULDER = 23.
UPPER = -203.55
TERRACE = 100.60
# Two complete bays of the right parapet on the dyers' incline.
BAYS = (3, 4)


def junction():
    from math import dist
    from shore_plan import ROAD, RADIUS
    a, b = ROAD[5:7]
    n = round(dist(a,b)/3.487)
    def sample(i):
        x,y,z = [p+(q-p)*i/n for p,q in zip(a,b)]
        return x, y+RADIUS, z
    return sample(BAYS[0]), sample(BAYS[-1]+1)


def reservation():
    from shapely.geometry import box
    return (box(*BOUNDS).buffer(SHOULDER)
            .union(box(TERRACE,UPPER-10.,LEFT,UPPER+10.))
            .union(box(X-16.,-311.,X+16.,FRONT)))


def clear(x,y,r):
    """Reserve space for graded shoulders, the two lanes and their walls."""
    return (inside(x,y,SHOULDER+r) or
            (TERRACE-r < x < LEFT+r and abs(y-UPPER) < 8.+r) or
            (abs(x-X)<9.+r and -311.-r<y<FRONT+r))


def inside(x, y, margin=0.):
    return ((x>=LEFT-margin) & (x<=RIGHT+margin) &
            (y>=FRONT-margin) & (y<=REAR+margin))


def walking_reference(x,y,ground):
    """Probe height for the street survey, not an extra floor.

    Use the burial ground's surface over the vaults. Below it the crypt's
    own two-storey checks and the physical routes test the lower floor.
    """
    from headland_plan import LEVEL
    a,b=junction()
    low=inside(x,y,.23)
    stairs=(x>=TERRACE-.01)&(x<=LEFT)&(abs(y-UPPER)<3.14)
    lane=(x>=X-6.)&(x<=X+6.)&(y>=-305.)&(y<=FRONT)
    if not (np.any(low) or np.any(stairs) or np.any(lane)):
        return ground
    ground=np.where(low,Z,ground)
    if np.any(stairs):
        u=(x[stairs]-TERRACE)/(LEFT-TERRACE)
        flight=np.minimum(4.,np.floor(np.maximum(0.,5.*u)))
        distance=(5.*u-flight)*(LEFT-TERRACE)/5.
        run=18*.486
        first=((LEFT-TERRACE)/5.-run)*.5
        fraction=np.clip((distance-first)/run,0.,1.)
        ground[stairs]=LEVEL+(Z-LEVEL)*(flight+fraction)/5.
    if np.any(lane):
        station=(a[1]+b[1])*.5
        u=np.clip((y[lane]-station)/(FRONT-station),0.,1.)
        x0=x[lane]-X
        h0=(a[2]+b[2])*.5
        cross=(x0+X-(a[0]+b[0])*.5)*(b[2]-a[2])/(b[0]-a[0])
        grade=h0+u*(Z-h0)+cross*np.maximum(0.,1.-7.*u)
        # The end of the spur is a skew cut across an inclined road.
        road_y=station+(x[lane]-(a[0]+b[0])*.5)*(b[1]-a[1])/(b[0]-a[0])
        ground[lane]=np.where(y[lane]<road_y,ground[lane],grade)
    return ground


def level(x, y, z):
    mask = inside(x, y, SHOULDER)
    a,b = x[mask],y[mask]
    d = np.hypot(np.maximum(0.,np.maximum(LEFT-a,a-RIGHT)),
                 np.maximum(0.,np.maximum(FRONT-b,b-REAR)))
    u = np.clip(d / SHOULDER, 0., 1.)
    z[mask] = Z + (z[mask]-Z)*u*u*(3.-2.*u)
    # Recess the coarse terrain just beneath the inclined walkway and its
    # flight of stone stairs. Match the grade again at the two thresholds.
    t = np.clip((x-TERRACE)/(LEFT-TERRACE),0.,1.)
    gap = np.maximum(abs(y-UPPER)-5., np.maximum(TERRACE-x,x-LEFT))
    z[:] = np.minimum(z,2.16+(Z-2.16)*t - 1.45*np.minimum(1.,(1.-t)*15.) + np.maximum(0.,gap)*.54)
    # On the dyers' side, the road deck and the grove meet over a natural
    # dip in the relief. Keep the earth under the stone foundation.
    a,b = junction()
    h = (a[2]+b[2])*.5
    v = (a[1]+b[1])*.5
    t = np.clip((y-v)/(FRONT-v),0.,1.)
    gap = np.maximum(abs(x-X)-6.,np.maximum(v-y,y-FRONT))
    z[:] = np.minimum(z,h+(Z-h)*t - 1.34*(1-t**7) + np.maximum(0.,gap)*.51)


def outside(xs, ys, v, f):
    # Whole cells only. Do not alter the diagonals sampled by buildings,
    # walkways or the immutable northern and eastern terrain seams.
    if not all(u in a for u,a in ((LEFT,xs),(RIGHT,xs),(FRONT,ys),(REAR,ys))):
        raise ValueError('Grove perimeter detached from relief grid')
    patch = np.all(inside(*v[:,:2].T)[f],axis=1)
    points = v[f[patch],:2]
    a,b,c = points.transpose(1,0,2)
    p,q = b-a,c-a
    area = np.abs(p[:,0]*q[:,1]-p[:,1]*q[:,0]).sum()*.5
    if abs(area-(RIGHT-LEFT)*(REAR-FRONT))>.001:
        raise ValueError('Grove opening area mismatch')
    return ~patch
