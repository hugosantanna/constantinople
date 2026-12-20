"""Local coordinates in metres. See Docs/Mangana.md for the evidence grades.

The origin of the shore frame is the project map's harbour gate. U runs
along the curtain towards the headland. V points out towards the strait.
The playable route, elevations and landing geometry are design choices.
"""

from math import cos, sin, radians
import numpy as np

SEA = -34.20
GATE = (424.87, -398.90)
YAW = -102.8
HIGH = -30.97
WHARF = -32.92
APRON, TOE = 10., 21.
RAMP = 10.5
INLAND = -16.
MOLE = 59.
BERTH = (0., MOLE-1.4)
CA, SA = cos(radians(YAW)), sin(radians(YAW))


def shore(u, v):
    return GATE[0] + CA*u - SA*v, GATE[1] + SA*u + CA*v


def coast(x, y):
    a, b = x-GATE[0], y-GATE[1]
    return a*CA+b*SA, b*CA-a*SA


# Station pairs alternate level terraces and grades. A straight transverse
# cut at each break lets the stone lane, kerbs and retaining walls meet.
ROAD = (
    (100., -259.65, 2.16), (106., -259.65, 2.16),
    (134., -275., -2.45), (154., -275., -2.45),
    (192., -299., -9.23), (213., -299., -9.23),
    (250., -325., -15.68), (268., -325., -15.68),
    (301., -360., -22.45), (323., -360., -22.45),
    (356., -370., -27.22), (371., -370., -27.22),
    (394., -388., HIGH), (*shore(0., INLAND), HIGH))
X, Y, Z = np.asarray(ROAD).T
# Depth to each side of the centre line on the level landings.
SHELVES = ((5., 5.), (18., 13.), (13., 19.), (16., 22.),
           (22., 18.), (19., 12.))
RADIUS = 5.


def reference(x, y):
    """Surface datum for survey rays, including both load ramps on the quay."""
    u, v = coast(x, y)
    road = np.interp(x, X, Z)
    apron = HIGH+(WHARF-HIGH)*np.clip((v-APRON)/(TOE-APRON), 0., 1.)
    # The two strips behind the roofed stands are low promenades, even
    # alongside the top of the cart ramps. A sloping survey origin here
    # would look over their seaward parapets and report a false opening.
    apron = np.where((np.abs(u)>RAMP) & (v>APRON), WHARF, apron)
    return np.where((v >= INLAND-1.) & (np.abs(u) < 64.), apron, road)


def cut(x, y, terrain):
    """Recess the visual hill at roadbeds and cut a basin for the quay.

    The distant relief has a coarser spacing than the traversable meshes.
    Include a margin around the foundations and taper back to the original
    heights beyond it. Keep the rest of the source relief unchanged.
    """
    u, v = coast(x, y)
    width = np.full_like(x, RADIUS+6., dtype=float)
    for i, pair in enumerate(SHELVES):
        between = (x > X[2*i]-6.) & (x < X[2*i+1]+6.)
        width = np.where(between, max(pair)+6., width)
    d = np.maximum(np.abs(y-np.interp(x, X, Y))-width,
                   np.maximum(X[0]-x-3., x-X[-1]-6.))
    z = np.interp(x, X, Z)-1.55 + np.maximum(0., d)*.51
    # A shallow, scalloped beach remains outside the edges of the wharf.
    bank = np.maximum(np.abs(u)-40., INLAND-6.-v)
    bank = np.maximum(bank, v-84.)
    bed = HIGH-1.4 - 4.6*np.clip((v-7.)/17., 0., 1.) + np.maximum(0., bank)*.37
    return np.minimum(terrain, np.minimum(z, bed))


# U, V, local heading, overall length and beam. The same hull stations
# are used to place the boat, define her frame sections and cut a wake.
MERCHANT = (0., 62.22, 0., 15.66, 5.2)
COASTER = (-24.11, 37.15, 90., 9.24, 2.64)
SKIFFS = ((24.11, 37.67, -89., 5.71, 1.853),
          (-5.16, 40.43, 89., 4.87, 1.63),
          (7.88, 32.12, 181., 5.67, 1.817))


def breadth(t):
    """Fair section envelope. t = -1 at the stern and +1 at the stem."""
    return (1.-.17*t)*(1.-t*t)*(.997+.228*t*t)
