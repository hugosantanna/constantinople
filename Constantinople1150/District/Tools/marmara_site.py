"""Boukoleon registration. Local positive Y is towards the Sea of Marmara.

The old city pin belongs inside the great stair. Move only the face seaward
to clear the existing streets. Keep the old coast in the full city survey.
"""
from contextlib import contextmanager
from math import cos, radians, sin

import numpy as np

PIN = (43.610003, 732.630308)
SEA = -34.2
ANGLE = -32.5
C, S = cos(radians(ANGLE)), sin(radians(ANGLE))
X, Y = PIN[0]-15*S, PIN[1]+15*C
QUAY = 1.4
GALLERY = 11.
TERRACE = 16.
# Proposed line of the seaward curtain. Stations in the frame of the quay.
# Expose its foot on the original flat foreshore but keep the inland road.
WEST = ((-174.,12.74),(-125.,12.74))
EAST = ((125.,12.74),(193.,12.74),(261.,22.74),(328.,17.74),(395.,-3.26))
# Inland station, bottom level, horizontal length, rise and number of risers.
STAIRS = ((0., QUAY, 7.2, 3.2, 20), (9., 4.6, 7.2, 3.2, 20),
          (18., 7.8, 7.2, 3.2, 20), (30., GALLERY, 5., 2.5, 16),
          (37., 13.5, 5., 2.5, 16))


def world(x, y, z=0.):
    return X+C*x-S*y, Y+S*x+C*y, SEA+z


def local(x, y):
    a, b = x-X, y-Y
    return a*C+b*S, -a*S+b*C


@contextmanager
def station(name):
    from palace_mason import pair
    with pair('Boukoleon'+name, SEA) as (p,q):
        yield p.sub(X,Y,a=ANGLE), q.sub(X,Y,a=ANGLE)


def cutback(vertices):
    """Lower the old foreshore only where the masonry and basin require it.

    Both terrain sheets use this same continuous function at their join.
    The sea plane is already present in the city. No new water actor, trench
    across a lane or duplicate ground plane. Leave remote vertices untouched.
    """
    points = vertices['pos']
    mask = (points[:,1] > 450.) & (points[:,0] < 486.) & (points[:,0] > -175.)
    x,y,z = points[mask].T
    u,v = local(x,y)

    def fall(t):
        a = np.clip(t, 0., 1.)
        return 1.-a*a*(3.-2.*a)

    # Recede more gently along the walls outside the two moles. The western
    # service gate is at sea level farther inland than the imperial stair.
    gate = fall((abs(u+66.)-5.)/10.)
    shore = fall((np.abs(u)-107.-np.clip(v*.19,0.,9.))/19.)
    a = shore*fall((-v-5.-24.*gate)/17.)*fall((v-78.)/12.)
    # Blend the basin into the wall instead of retaining a rectangular
    # tongue of upland beside the quay. Both sides of the campaign rim use
    # this operation on the same vertices. Do not touch inland street beds.
    sx,sy=zip(*(WEST+EAST))
    offset=v-np.interp(u,sx,sy)
    strength=fall((-u-178.)/34.)*fall((u-393.)/25.)*fall((v-92.)/17.)
    strength*=1.-fall((np.abs(u)-108.)/12.)
    cut=(1.-fall((offset+3.2)/9.6))*strength
    points[mask,2] = z+np.minimum(SEA-4.8-z,0.)*np.maximum(a,cut)
