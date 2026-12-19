"""One sightline for the Galata showcase and the city planner.

The surveyed camera is in church metres. The tower anchor uses map AEQD
east/south, derived from the footprint as recorded in Docs/Galata.md.
The protected foreground is an art-direction constraint, not evidence for
an ancient street or for the visibility of the later Genoese tower in 1150.
"""
from math import hypot

GENOESE = (-486.7, -1921.4)
ROAD_VIEW = (140.408, -276.096, -2.462)


def foreground(local, reach=365., radius=2.3):
    from shapely.geometry import LineString
    x,y,_ = ROAD_VIEW
    a,b = local(*GENOESE)
    length = hypot(a-x,b-y)
    t = min(reach / length, 1.)
    return LineString([(x,y),(x+(a-x)*t,y+(b-y)*t)]).buffer(radius,cap_style=2)
