"""St George of Mangana, First Hill only. Work in metres, east and south.

The two positions in LandmarkRegister are approximate inventory anchors.
They are not a geodetic survey. See Docs/StGeorge.md for the distinction
between the measured substructures and the reconstruction above them.
"""
from math import atan2, degrees, dist

import stonework as sw
from mason import Frame

EAST = (316.91566943864404, -547.5779382556022)
WEST = (260.59300515251573, -508.020290604205)
BEARING = degrees(atan2(EAST[1]-WEST[1], EAST[0]-WEST[0]))
COURT = -dist(EAST, WEST)
LEVEL = -18.40
UPPER = 2.10
NAOS = .32
CRYPT = -6.
SOUTH = CRYPT-1.50
CISTERN = UPPER-5.45
ORIGIN = Frame(None, *EAST, LEVEL, BEARING)
# Outer retaining walls cover the entire edge of this cut.
TERRACE = (-90., -25., 22., 58.)
# Ordinary dwellings replaced by authored frontages. Keep other quarters.
LANE = (-152., 42., -68., 116.)
PRESS = (-55., 52.)
WING = (-19., 30.)


def point(x, y, z=0.):
    return ORIGIN.pt(x, y, z)


def local(x, y, z=LEVEL):
    u, v = x-EAST[0], y-EAST[1]
    return ORIGIN.c*u+ORIGIN.s*v, ORIGIN.c*v-ORIGIN.s*u, z-LEVEL


def inside(rect, x, y, margin=0.):
    return rect[0]-margin < x < rect[2]+margin and rect[1]-margin < y < rect[3]+margin


def quay_bay():
    """Open the uphill rail in the seventh incline, clear of both houses."""
    from shore_plan import ROAD, RADIUS
    a, b = ROAD[7:9]
    x,y,z = (u+(v-u)*.75 for u,v in zip(a,b))
    return Frame(None, x,y-RADIUS,z-.012, degrees(atan2(b[1]-a[1], b[0]-a[0])))


def replace_plot(row):
    if not row[0].startswith(('QuarterHome', 'QuarterJoinery', 'YardSet')):
        return False
    x, y, _ = local(*row[1:3])
    return inside(LANE,x,y) or inside(TERRACE,x,y)


def excavate(v, f, opening):
    """Keep the full study intact. Cut through sloping paths AND hillside.

    A vertex-only height change leaves large triangles crossing the chambers.
    Use the same six-plane clip as the street doors. Stop a little under the
    outer masonry to hide both edges even where the uphill soil is highest.
    """
    x0,y0,x1,y1 = TERRACE
    base = ORIGIN.sub((x0+x1)/2, (y0+y1)/2)
    return opening(v,f,base,(x1-x0)/2-.23,(y1-y0)/2-.23,(y1-y0)/2-.23,29.,29.)


def frame(name, mode='Art', **settings):
    # Keep local coordinates in the stored meshes. This also aligns courses
    # and timber grain with St George rather than Hagia Sophia’s axis.
    return Frame(sw.Piece('FH_George'+name, mode, **settings))


def pair(name):
    return frame(name), frame(name+'Body','Proxy')


def finish(*parts, limit=0.):
    for p in parts:
        p.mesh.save(at=point(0,0), yaw=BEARING, limit=limit)


def at(p, key, x=0., y=0., z=0., yaw=0., scale=1., limit=0., static=True, style=''):
    sw.place(key,point(*p.pt(x,y,z)),BEARING+p.a+yaw,scale,limit,static,style)


def lamp(p, x,y,z, kind='Oil', lumens=110, radius=480, temperature=2390):
    sw.lamp(point(*p.pt(x,y,z)),kind,lumens,radius,temperature)


def facts():
    return dict(east=EAST,west=WEST,yaw=BEARING,level=LEVEL,terrace=TERRACE,
                domedBay=[10.,10.],westCourt=COURT,undercroft=CRYPT,
                lowerHall=SOUTH,upperGarden=UPPER,reservoir=CISTERN,
                wineHouse=point(*PRESS),closedWing=point(*WING))
