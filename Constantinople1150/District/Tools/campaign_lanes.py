"""First Hill infill in the game's original metre frame. All lanes are invented.

The main circuit runs from the quay to the crossing at the dyers' steps,
south through the drying yards, then west up the valley to the burial lane.
"""
from itertools import pairwise
from math import dist
import numpy as np
import shapely as shp
from shapely.geometry import LineString, Polygon, Point, box
from shapely.ops import orient

import stonework as sw
from campaign_mesh import EAST_EXIT, GARDEN_EXIT, QUAY_EXIT
from campaign_connections import BRIDGE, STAIR
from district_land import eastern_grid, ground_z
from shore_plan import shore

PORT, DYES, CLOSE = 'Porters','Dyers','Cypress'
WASH = {PORT:'Marmara', DYES:'Mangana', CLOSE:'East'}
TITLES = {PORT:('Porters’ Courts','Pátios dos carregadores'),
          DYES:('Dyers’ Steps','Escada dos tintureiros'),
          CLOSE:('Cypress Close','Vila dos ciprestes')}

# Keep the inherited route through the cypress rows and between the graves.
GARDEN = [(224.,-106.),(224.,-97.3),(223.2,-94.3),(223.71,-88.2),
          (224.6,-82.),(224.,-73.),(GARDEN_EXIT,-66.)]
WALK = [(227.,-170.7),(236.,-170.6),(243.,-171.1),(250.,-172.8),
        (264.,-173.7),(271.2,-173.5),(278.3,-173.4),(284.,EAST_EXIT)]
QUAY = [shore(BRIDGE[-1][0],QUAY_EXIT),(423.,-339.),(422.,-313.),
        (410.,-289.),(410.,-263.),(406.,-244.),(392.,-223.),
        (382.,-200.),(379.,-182.),(374.,-168.)]
STEPPED = [(STAIR[-1][0],EAST_EXIT),(337.,EAST_EXIT),(355.,-170.),QUAY[-1]]
DRYING = [STEPPED[1],(335.,-150.),(337.,-129.),(347.,-107.),
          (343.,-85.),(340.,-65.),(326.,-46.),(314.,-30.)]
LANE = [GARDEN[-1],(224.,-53.),(226.,-39.),(224.,-23.),(247.,-20.),
        (268.,-23.),(293.,-29.),DRYING[-1]]
# Each court is asymmetrical, with an edge for stalls and a through lane.
COURTS = {PORT:[(410.,-263.,24.,22.),(391.,-221.,17.,17.)],
          DYES:[(337.,EAST_EXIT,23.,21.),(346.,-109.,21.,19.)],
          CLOSE:[(224.,-23.,21.,20.),(269.,-23.,15.,15.)]}

# Walk off the tree-lined terrace on five ordinary streets. New runs
# follow the contours rather than tracing the rectangular relief patch.
UP=[(176.,-202.6),(169.,-198.),(164.,-196.9),(161.6,-185.),
    (156.,-174.),(148.,-159.),(144.,-142.),(143.,-124.),(147.,-104.),
    (154.,-79.),(168.,-58.),(177.,-50.),(188.,-46.),(203.,-45.),
    (210.,-38.),(208.,-29.),(204.,-26.)]
FRUIT=[(173.,-203.55),(173.51,-207.5),(165.9,-214.7),(166.,-223.),
       (178.,-230.),(189.,-238.),(198.,-245.),(208.,-250.)]
LOW=[(274.53,-173.55),(274.19,-168.41),(280.25,-165.56),(284.5,-160.5),
     (287.,-144.),(291.,-133.),(296.,-124.),(301.,-118.),(309.,-114.),(317.,-122.)]
WELL=[(224.,-70.),(215.,-64.),(205.,-58.),(190.,-56.),(168.,-58.)]
VINES=[(224.,-65.),(237.,-62.),(245.,-57.),(256.,-53.),(272.,-49.),
       (285.,-46.),(288.,-32.),(293.,-29.)]
def garden_lanes():
    return [(3.04,UP),(2.55,FRUIT),(2.76,LOW),(3.01,WELL),(2.94,VINES)]

def paths(include_garden=True):
    return {
        PORT:[(4.54,QUAY),(3.76,[(410.,-263.),(389.,-264.),(368.,-274.),(360.,-294.)]),
              (3.28,[(410.,-263.),(430.,-260.),(445.,-243.),(442.,-218.),(416.,-217.),(392.,-223.)]),
              (3.28,[(410.,-289.),(389.,-286.),(389.,-264.),(394.,-244.),(406.,-244.)]),
              (3.,[(389.,-264.),(375.,-247.),(377.,-233.),(392.,-223.)]),
              (3.54,[(442.,-218.),(447.,-198.),(440.,-169.),(417.,-165.),(397.,-170.),QUAY[-1]]),
              (3.3,[(416.,-217.),(419.,-190.),(417.,-165.)])],
        DYES:[(4.16,STEPPED),(3.96,DRYING),
              (3.18,[(392.,-223.),(365.,-216.),(338.,-222.),(335.,-201.),STEPPED[1]]),
              (2.94,[(365.,-216.),(358.,-196.),(355.,-170.),(359.,-144.),(337.,-129.)]),
              (2.96,[QUAY[-1],(383.,-144.),(373.,-121.),(347.,-107.)]),
              (2.98,[(347.,-107.),(326.,-98.),(317.,-122.),(319.,-148.),(335.,-150.)]),
              (3.27,[(373.,-121.),(382.,-97.),(369.,-78.),(343.,-85.)]),
              (3.24,[(369.,-78.),(356.,-52.),(326.,-46.)])],
        CLOSE:[(3.47,LANE),(2.71,[(224.,-23.),(204.,-26.),(181.,-20.),(166.,0.),(188.,10.),
                                  (213.,8.),(224.,-23.)]),
               (2.86,[(213.,8.),(239.,13.),(247.,-20.)]),
               (2.94,[(239.,13.),(265.,7.),(268.,-23.)]),
               (3.03,[(265.,7.),(289.,2.),(293.,-29.)]),
               (3.14,[(289.,2.),(306.,-.8),(314.,-30.)])]+(garden_lanes() if include_garden else [])
    }


def precincts(include_garden=True):
    result={}
    # Let the little gardens and work yards break the street grid.
    for key,lines in paths(include_garden).items():
        pieces=[LineString(route).buffer(w/2,quad_segs=4,join_style=2,mitre_limit=1.41)
                for w,route in lines]
        pieces.extend(box(x-w*.5,y-d*.5,x+w*.5,y+d*.5) for x,y,w,d in COURTS[key])
        result[key]=shp.union_all(pieces).simplify(.021)
    return result


def triangles(region):
    """Intersect each lane with the two exact triangles of every relief cell.

    Survey and surface use the same diagonal. A single interpolation across
    several cells makes entire stretches of lane sink under the visible hill.
    """
    xs,ys,_=eastern_grid()
    x0,y0,x1,y1=region.bounds
    cx=xs[(xs>=x0-4.1)&(xs<x1)]
    cy=ys[(ys>=y0-6.1)&(ys<y1)]
    x,y=np.meshgrid(cx,cy)
    a=np.column_stack((x.ravel(),y.ravel()))
    b,c,d=a+(4.,0.),a+(0.,6.),a+(4.,6.)
    cells=shp.polygons(np.concatenate((np.stack((a,b,c),axis=1),np.stack((b,d,c),axis=1))))
    shp.prepare(region)
    for cut in shp.intersection(cells[shp.intersects(region,cells)],region):
        if cut.is_empty or cut.area<1.e-6:
            continue
        for part in shp.get_parts(cut):
            if part.geom_type!='Polygon' or part.area<1.e-6:
                continue
            part=orient(part)
            rings=[np.array(r.coords)[:-1] for r in (part.exterior,*part.interiors)]
            vertices=np.vstack(rings)
            ends=np.cumsum([len(r) for r in rings],dtype=np.uint32)
            ix=sw.earcut.triangulate_float64(vertices,ends).reshape(-1,3)
            yield vertices,ix


def paving(mesh, mat, region, tint):
    pieces=[]
    base=0
    corners=[]
    for vertices,ix in triangles(region):
        pieces.append(vertices)
        corners.append(ix+base)
        base+=len(vertices)
    if not pieces:
        return
    xy=np.vstack(pieces)
    faces=np.vstack(corners)
    z=ground_z(*xy.T)
    pos=np.column_stack((xy,z+.019))
    # Preserve the grade of each surface for light under low sun.
    corners=pos[faces]
    ns=np.cross(corners[:,1]-corners[:,0],corners[:,2]-corners[:,0])
    assert np.all(ns[:,2]>-1e-6)
    ns/=np.maximum(np.linalg.norm(ns,axis=1,keepdims=True),1.e-9)
    order=faces.ravel()
    uv=xy[order]/np.asarray(sw.matfactors(mat))[:2]
    colours=np.full((len(order),4),255,dtype=np.uint8)
    # Let whole patches weather together, across repeat boundaries.
    x,y=xy[order].T
    wear=.911+.069*np.sin(.269*x+.572*y)+.051*np.cos(1.12*x-.365*y)
    colours[:,:3]=np.clip(255*tint*wear[:,None],0,255).astype('u1')
    mesh.raw(mat,pos[order],np.repeat(ns,3,axis=0),uv,
             np.arange(len(order),dtype=np.int32).reshape(-1,3),colours)


def streets(areas):
    # Inset once around the union so a kerb never cuts across a junction.
    from hill_finish import PAVING,VERGE
    from hill_verges import edge as dress_edge
    plan=shp.union_all(list(areas.values()))
    edge=plan.difference(plan.buffer(-.153,quad_segs=2))
    inner=plan.difference(edge)
    near=Polygon()
    for key,area in areas.items():
        p=sw.Piece('FH_'+key+'Paving',df=False,cast=False)
        cover=area.difference(near)
        paving(p,PAVING[key],cover.intersection(inner),.962)
        paving(p,VERGE,cover.intersection(edge),.936)
        p.save()
        near=near.union(area)
    return dress_edge(plan)
