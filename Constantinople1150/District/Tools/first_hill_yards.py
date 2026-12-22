"""First Hill workyards, broken orchard and close ground vegetation.

Use the free strips in the street survey. Distances are design metres.
Keep a clear line through each crossing, the west stair, the Fig paths, the
sea-road reserve and the middle of the landing. Nothing covers a drain.
"""
from collections import Counter
from math import cos, pi, sin, tau

import numpy as np
import shapely as shp

import stonework as sw
import campaign_lanes
from district_land import ground_z
from fig_paths import paths as garden_paths
from first_hill_garden_art import leaflet
from mason import Frame, dim, shade
from street_goods import BONE, WELD, posy
import lane_workshop as kit
import marmara_site as mole


# Location, orientation, half-length, half-depth, maximum height. Each
# envelope was checked against paths and occupied footprints before design.
# Yaw along the work, positive local Y faces the street.
STALLS = {
    'DyeRack': (332.,-181.65,0.,1.67,.70,2.75,kit.dye_rack),
    'Hanks': (340.8,-181.53,0.,1.125,.84,2.5,kit.dye_bench),
    'Weaver': (331.96,-166.94,180.,1.425,.61,1.22,kit.skein_table),
}
PORTERS = {
    'Hampers': (418.84,-298.64,116.565,.90,.465,.68,kit.basket_stack),
    'Mending': (418.96,-294.61,116.565,1.64,.825,1.60,kit.cord_frame),
    'Sailcloth': (416.61,-288.74,105.,1.90,1.,2.12,kit.porter_table),
}
# Keep the imperial quay's civic axis untouched. Lashings and fenders
# stand on the existing *outer* breakwater, whose level differs from it.
QUAY = {
    'Fenders': (*mole.world(-84.67,30.,1.)[:2],mole.ANGLE-90.,2.005,.475,1.7,kit.mole),
    'Mooring': (*mole.world(-80.88,35.11,1.)[:2],mole.ANGLE+90.,.76,.345,.61,kit.mooring),
}
# Leave a view through the canopy above the arbor and between the farms.
# No trunk at the eastern tip, already touched by the old fig branches.
TREES=(
    (227.17,-351.73,'Orchard',.93,137.),
    (241.40,-357.96,'Fig',1.02,33.),
    (247.00,-358.35,'GroveCypressFork',.563,214.),
    (256.92,-362.09,'Fig',.889,276.),
    (262.74,-367.13,'Orchard',1.064,109.),
    (268.92,-373.86,'GroveCypressLean',.54,23.),
    (308.81,-178.63,'GroveCypressHigh',.493,113.),
)


def trades():
    placed={}
    for name,(x,y,a,hx,hy,ceiling,builder) in {**STALLS,**PORTERS,**QUAY}.items():
        z=mole.SEA+1. if name in QUAY else float(ground_z(x,y))+(.019 if name in STALLS else 0.)
        key='FH_Workyard'+name
        f=Frame(sw.Piece(key,df=False))
        b=Frame(sw.Piece(key+'Body','Proxy'))
        builder(f,b)
        f.mesh.save(at=(x,y,z),yaw=a,limit=89.)
        b.mesh.save(at=(x,y,z),yaw=a)
        for obj in (f,b):
            lo,hi=sw.mesh_records[obj.mesh.name]['bbox']
            if max(abs(lo[0]),hi[0])>hx or max(abs(lo[1]),hi[1])>hy or hi[2]>ceiling:
                raise ValueError((key,'outside survey',lo,hi))
        placed[name]=[round(float(u),5) for u in (x,y,z,a)]
    return placed


def low_grass(f,tall,colour):
    """Randomly bent and tapering grass blades with dark roots."""
    shade0=dim(shade(colour),.37)
    for i in range(f.rng.randrange(8,16)):
        q=f.sub(a=i*137.5+f.rng.uniform(-13.,13.))
        d=q.rng.uniform(.02,.11)
        h=tall*q.rng.uniform(.63,1.17)
        w=q.rng.uniform(.004,.011)
        root=q.rng.uniform(.009,.036)
        bend=d*(.29+.11*sin(i))
        tip=dim(shade(colour),f.rng.uniform(.97,1.33))
        q.face('VineGreen',[(root,-w,-.013),(root,w,-.013),(root+bend,w,.63*h),
                            (root+bend,-w,.63*h)],[shade0,shade0,shade(colour),shade(colour)])
        q.face('VineGreen',[(root+bend,-w,.63*h),(root+bend,w,.63*h),(d,-.009,h)],
               [shade(colour),shade(colour),tip])


def wayside(f,centre,w,d,height,kind):
    """Local bursts of foliage, bare gaps and rough stones, rooted in the slope."""
    x,y=centre
    rng=f.rng
    for j in range(round(11+w*d*13)):
        u=x+.34*w*sin(j*2.413)*rng.uniform(.13,1.)
        v=y+.36*d*cos(j*1.923)*rng.uniform(.24,1.)
        h=float(ground_z(u,v))
        p=f.sub(u,v,h-.006,rng.uniform(0,360))
        if j%9==3:
            for i in range(4):
                leaflet(p.sub(a=i*94),rng.uniform(.084,.164),.112,.044,.036,(135,179,87))
        elif j%7==0:
            r=rng.uniform(.056,.143)
            p.round('Rubble' if j%2 else 'GrovePaleStone',0,0,-.44*r,r,1.28*r,8,c=.59+.29*rng.random())
        elif j%5==2:
            posy(p.sub(k=.72*height),kind,6)
        else:
            low_grass(p,rng.uniform(.092,.243)*height,(156,171,62) if j%3 else (99,148,73))


def garden():
    body=Frame(sw.Piece('FH_WorkyardTreesBody','Proxy'))
    for x,y,key,k,a in TREES:
        z=float(ground_z(x,y))-.102*k
        for m in ([key+'Bark',key+'Leaves'] if key in ('Orchard','Fig') else [key]):
            sw.place(m,(x,y,z),a,k,limit=206.)
        body.drum('Collision',x,y,z,.158*k,2.091*k,n=10)
    body.mesh.save()

    f=Frame(sw.Piece('FH_WorkyardFig',df=False))
    for x,y,w,d,h,c in ((250.82,-376.94,.78,.78,1.,BONE),
                        (247.,-377.61,.846,.78,.766,WELD),
                        (245.63,-377.12,.694,.66,.824,BONE),
                        (224.86,-384.54,1.94,.86,1.42,(217,113,95)),
                        (273.29,-379.91,.79,.74,.956,BONE)):
        wayside(f,(x,y),w,d,h,c)
    for x,y,_,k,a in TREES[:-1]:
        wayside(f,(x,y),.66,.614,k,BONE)
    f.mesh.save(limit=79.)
    g=Frame(sw.Piece('FH_WorkyardStair',df=False))
    for x,y,w,d in ((314.15,-177.08,2.69,1.26),(312.21,-168.68,2.01,1.127),(308.81,-178.63,.71,.64)):
        wayside(g,(x,y),w,d,1.32,WELD if x>313 else BONE)
    g.mesh.save(limit=82.)


def margins(name,shape,fig=False,window=None):
    """Follow actual outer edges. Roots sit outside the kerb. Broken groups
    rather than an outline, with a few pebbles just inside the paving.
    """
    f=Frame(sw.Piece('FH_Workyard'+name,cast=False,df=False))
    rng=f.rng
    # A loose collar of very short herbs. No collision or raised decals.
    count=Counter()
    shrub,stone=[],[]
    lines=shape.boundary
    if window is not None:
        lines=lines.intersection(window)
    for edge in shp.get_parts(lines):
        dist=0.
        while dist<edge.length:
            dist+=rng.uniform(.42,1.43)
            x,y=edge.interpolate(dist).coords[0]
            # Plenty of undisturbed stretches. The breaks should be at the
            # scale of a doorway and a courtyard, not every other paver.
            weight=.46*sin(x*.915+y*.609)+.47*cos(x*.348-y*.617)+.3*cos(1.749*y)
            if weight<.05 or rng.random()>.71:
                continue
            for _ in range(rng.randint(3,8)):
                u,v=x+rng.gauss(0.,.362),y+rng.gauss(0.,.292)
                shrub.append((u,v))
            if weight>.39:
                for _ in range(rng.randint(4,9)):
                    stone.append((x+rng.gauss(0.,.191),y+rng.gauss(0.,.227)))
    root=shape.buffer(.166 if fig else .011,quad_segs=3)
    shp.prepare(root)
    for group,grass in ((shrub,True),(stone,False)):
        pts=np.asarray(group)
        inside=shp.contains_xy(root,*pts.T)
        z=ground_z(*pts.T)+np.where(inside,0. if fig else .019,0.)
        for (x,y),on,h in zip(pts,inside,z):
            p=f.sub(x,y,float(h),rng.uniform(0,360))
            if grass:
                if not on:
                    low_grass(p,rng.uniform(.052,.158),rng.choice(((149,163,72),(90,143,77),(180,150,77))))
                    count['clumps']+=1
            else:
                r=rng.uniform(.015,.048)
                p.round('Bedrock' if rng.random()<.68 else 'Rubble',0,0,-.593*r,
                        r,rng.uniform(.98,1.46)*r,6,c=rng.uniform(.54,.88))
                count['stones']+=1
    if not count['clumps']:
        raise ValueError('bare margin '+name)
    f.mesh.save(limit=52.)
    return count


def build(world):
    start=len(sw.chunks)
    before=set(sw.mesh_records)
    spots=trades()
    garden()
    areas=campaign_lanes.precincts()
    plan=shp.union_all(list(areas.values()))
    data=margins('CourtEdge',garden_paths(),True)
    # Shared street junctions stay free of a line of grass. Limit the
    # close work to the arrival roads, around the stairs and at the crossing.
    for key,x,y,r in (('PortEdge',417.,-298.,39.),('DyeEdge',338.,-171.,42.),
                      ('ShadeEdge',229.,-28.,33.)):
        zone=shp.Point(x,y).buffer(r)
        data+=margins(key,plan,window=zone)
    new={k:m for k,m in sw.mesh_records.items() if k not in before}
    assert not set(new).intersection(world['meshes'])
    world['actors'].extend(sw.chunks[start:])
    world['meshes'].update(new)
    return dict(seats=spots,trees=len(TREES),low=dict(data),models=len(new),
                triangles=sum(m['triangles'] for m in new.values()))
