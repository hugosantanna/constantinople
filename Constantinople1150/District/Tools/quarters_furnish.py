"""Find room for outdoor work, gardens and shade without reducing access."""
from dataclasses import dataclass
from math import atan2, degrees, hypot
from random import Random

import numpy as np
import shapely as shp
from shapely.strtree import STRtree

import district_land as land
from mason import Frame
from quarters_plan import DOORS
from quarters_yards import LIBRARY, prototypes
from stonework import chunks, mesh_records, place, seedfor


@dataclass
class Candidate:
    source: int
    slot: str
    kind: str
    corners: list
    origin: tuple
    yaw: float
    scale: tuple


def propose(lots):
    edges = ('Herbs','Paling','Trellis','Sheets','Drying')
    gardens = ('Arbour','Fig','Fig','Cypress','Herbs','Trellis')
    small = ('Jars','Produce')
    trading = ('Shade','Stall','Produce','Jars')
    choices = []
    size = {}
    for name in LIBRARY:
        lo,hi = np.asarray(mesh_records['YardSet'+name]['bbox'])[:,:2]
        size[name] = (lo+hi)*.5,hi-lo
    for index,q in enumerate(lots):
        if not q.near or not q.levels:
            continue
        home = Frame(None,q.x,q.y,0.,q.yaw)
        rng = Random(seedfor('outdoor/'+str(q.block)+'/'+str(q.seed)))
        hx,hy = q.width*.5,q.depth*.5
        gate = DOORS[q.seed%8]*q.width/10.5
        active = hypot(q.x+183,q.y+49)<205.
        def suggest(kind,slot,side,space,offset):
            centre,(w,d) = size[kind]
            sx = min(rng.uniform(.83,1.119),space/w)
            if sx<.75:
                return
            sy = rng.uniform(.806,1.027)
            sz = rng.uniform(.871,1.069)
            if slot.startswith('front'):
                # Leave the approach from gate to street on the correct side.
                x = side*(hx-.216-w*sx*.5)
                y = hy+.184+d*sy*.5+offset
                delta = 0.
            elif slot=='side':
                x = side*(hx+.226+d*sy*.5+offset)
                y = rng.uniform(-.32,.84)*hy
                delta = -90.*side
            else:
                x = rng.uniform(-.88,.88)*hx
                y = -hy-.26-d*sy*.5-offset
                delta = 180.
            angle = rng.uniform(-3.,3.) if slot.startswith('front') else rng.uniform(-8.,8.)
            frame = home.sub(x,y,0.,delta+angle)
            u,v = w*sx*.5+.023,d*sy*.5+.023
            bounds = [frame.pt(a,b,0.)[:2] for a,b in ((-u,-v),(u,-v),(u,v),(-u,v))]
            origin = frame.pt(-centre[0]*sx,-centre[1]*sy,0.)[:2]
            choices.append(Candidate(index,slot,kind,bounds,origin,frame.a,(sx,sy,sz)))

        if rng.random()<(.96 if active else .636):
            side = -1 if gate>0 or (gate==0 and rng.random()<.5) else 1
            width = hx-side*gate-1.62
            stock = trading if rng.random()<.306 else edges
            suggest(rng.choice(stock),'front',side,width,rng.uniform(.02,.211))
            suggest(rng.choice(small),'front',side,width,.024)
            if rng.random()<(.43 if active else .14):
                suggest(rng.choice(edges+small),'front2',-side,hx+side*gate-1.62,.04)
        if rng.random()<(.96 if active else .75):
            side = rng.choice((-1,1))
            suggest(rng.choice(gardens+edges),'side',side,9.,rng.uniform(.058,.583))
            suggest(rng.choice(edges),'side',-side,9.,.108)
        if rng.random()<(.88 if active else .512):
            suggest(rng.choice(gardens),'back',0,9.,rng.uniform(.21,3.89))
    return choices


def protected_paths(survey):
    """The short approach strip belongs to each doorway, including unpaved ones."""
    return shp.linestrings([[q['door'][:2],q['access']['path'][-1] if 'access' in q else q['facing']]
                            for q in survey if q['levels']])


def roadside(lots, blocks, streets):
    """Furnish the larger pockets on the first prospective playable hill."""
    homes = {}
    for index,q in enumerate(lots):
        if q.near and q.levels:
            homes.setdefault(q.block,[]).append(index)
    tree = STRtree(blocks)
    focus = shp.Point(-203.,-31.)
    for record in streets:
        for path in record['paths']:
            axis = shp.LineString(path)
            if axis.distance(focus)>199.:
                continue
            seed = 'verge/%d/%d/%d' % (record['street'],round(path[0][0]),round(path[0][1]))
            rng = Random(seedfor(seed))
            station = rng.uniform(3.,8.)
            while station < axis.length-2.:
                x,y = axis.interpolate(station).coords[0]
                u,v = axis.interpolate(station+1.).coords[0]
                station += rng.uniform(6.2,11.8)
                if hypot(x+203,y+31)>199.:
                    continue
                angle = degrees(atan2(v-y,u-x))
                for side in (-1,1):
                    edge = Frame(None,x,y,0.,angle+(180. if side>0 else 0.))
                    # Choose a tall clump if there is room, a low wall or
                    # counter for a narrow return. No piece crosses a lane.
                    for stock in (('Fig','Cypress','Arbour'),('Herbs','Trellis','Stall','Shade')):
                        kind = rng.choice(stock)
                        lo,hi = np.array(mesh_records['YardSet'+kind]['bbox'])[:,:2]
                        a,b = (lo+hi)*.5
                        sx,sy,sz = rng.uniform(.87,1.16),rng.uniform(.80,1.05),rng.uniform(.86,1.14)
                        hw,hd = (hi-lo)*[sx*.5,sy*.5]+.023
                        frame = edge.sub(0.,-record['width']*.5-hd-rng.uniform(.61,1.38),
                                         0.,rng.uniform(-9.,9.))
                        centre = shp.Point(frame.x,frame.y)
                        hits = tree.query(centre,predicate='within')
                        if len(hits)!=1 or hits[0] not in homes:
                            continue
                        gap,index = min((hypot(lots[i].x-frame.x,lots[i].y-frame.y),i)
                                        for i in homes[hits[0]])
                        if gap>24.:
                            continue
                        bounds = [frame.pt(dx,dy,0.)[:2] for dx,dy in ((-hw,-hd),(hw,-hd),(hw,hd),(-hw,hd))]
                        origin = frame.pt(-a*sx,-b*sy,0.)[:2]
                        yield Candidate(index,'return',kind,bounds,origin,frame.a,(sx,sy,sz))


def build(lots, blocks, streets, survey, barriers, views):
    prototypes()
    options = propose(lots)
    options.extend(roadside(lots,blocks,streets))
    if not options:
        return []
    corners = np.asarray([f.corners for f in options])
    candidate = shp.polygons(corners)
    shp.prepare(blocks)
    ok = shp.contains(blocks[[lots[f.source].block for f in options]],candidate)
    occupied = shp.polygons([q['envelope'] for q in survey])
    worn = np.asarray([shp.Polygon(r['footprint'][0],r['footprint'][1:]) for r in streets])
    stops = [shp.Point(r[1:3]) for r in views]
    for group,gap in ((barriers,.916),(occupied,.133),(worn,.166),
                      (protected_paths(survey),.821),(stops,1.864)):
        hit,_ = STRtree(group).query(candidate,predicate='dwithin',distance=gap)
        ok[hit] = False
    xy = np.concatenate((corners,corners.mean(axis=1,keepdims=True)),axis=1)
    x,y = xy.transpose(2,0,1)
    h = land.ground_z(x,y)
    ok &= land.dry(x,y,2.).all(axis=1)
    ok &= np.ptp(h,axis=1)<np.asarray([LIBRARY[f.kind][3] for f in options])
    # Resolve proposals once and in source order. A fallback for the other
    # side of a building cannot displace a neighbour that was already kept.
    a,b = STRtree(candidate).query(candidate,predicate='dwithin',distance=.179)
    near = [[] for _ in options]
    for i,j in zip(a,b):
        if i<j:
            near[i].append(j)
    used = set()
    records = []
    for i,f in enumerate(options):
        if not ok[i] or (f.source,f.slot) in used:
            continue
        used.add((f.source,f.slot))
        ok[near[i]] = False
        lot = lots[f.source]
        limit = LIBRARY[f.kind][2]
        z = float(h[i].mean())
        if f.kind in ('Jars','Produce','Drying'):
            z = (.71*float(h[i].min())+.29*z)-.011
        key = 'YardSet'+f.kind
        place(key,(*f.origin,z),f.yaw,f.scale,limit=limit)
        records.append(dict(model=key,pose=chunks[-1][1:8],limit=limit,kind=f.kind,
                            source=[lot.block,lot.seed],position=f.slot,
                            envelope=np.round(f.corners,5).tolist()))
    return records
