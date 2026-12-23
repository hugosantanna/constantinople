"""Fig Court release checks. Run against the assembled First Hill campaign."""
from collections import Counter
from hashlib import sha256
from math import ceil,dist
import json
import struct

import numpy as np
import shapely as shp
from shapely.geometry import Polygon,LineString,Point

from campaign import SOURCE,DEST
from campaign_area import REGION
from campaign_life import sample
from campaign_plan import read
from fig_plan import TREES,HOUSES,SPURS,UPHILL,CROSS,EAST,ground
from fig_lane import views,walks
from fig_routes import circuits,key
from sight import Probe,read_mesh

BOUNDS=((185.,-495.,-45.),(339.,-341.,24.))


def fabric(scene):
    plans=scene['figCourt']['plots']
    assert len(HOUSES)==len(plans)==len({r['work'] for r in plans})==8
    assert scene['figCourt']['trees']==len(TREES)==28
    for house,record in zip(HOUSES,plans):
        assert house.key==record['name'] and np.allclose(house.plan(),record['plan'])
    shapes=[Polygon(r['plan']) for r in plans]
    assert min(a.distance(b) for i,a in enumerate(shapes) for b in shapes[i+1:])>2.
    reserved=shp.union_all([Polygon(r['polygon']) for r in read('LandmarkRegister')])
    old=read('Quarters')
    footprint=shp.box(190,-430,310,-332)
    lots=[Polygon(x['envelope']) for x in old['lots'] if footprint.contains(Point(*x['pose'][:2]))]
    lots.extend(Polygon(x['plan']) for x in read('Campaign/Courts')['plots'])
    lots.extend(Polygon(x['plan']) for x in scene['harbourStreet']['plots'])
    roads=[line.buffer(r['width']*.5) for r in old['streets'] for v in r['paths']
           if len(v)>1 and footprint.intersects(line:=LineString(v))]
    assert lots and roads
    occupied=shp.union_all(lots+roads)
    # Include all roof overhangs and trim in the clearance test. The beds and
    # connecting paths run between the houses and may meet existing lanes.
    gaps=[]
    for name,*pose in scene['actors']:
        if not name.startswith('FH_Fig'):
            continue
        assert pose[:7]==[0.,0.,0.,0.,1.,1.,1.]
        vertices,_=read_mesh(name,DEST)
        hull=shp.convex_hull(shp.multipoints(vertices['pos'][:,:2]))
        assert REGION.contains(hull)
        gap=reserved.distance(hull)
        assert gap>2.,(name,gap)
        if name.startswith('FH_FigHouse'):
            assert gap>5. and occupied.distance(hull)>1.5,(name,gap,occupied.distance(hull))
        gaps.append(gap)
    assert len(gaps)==18
    assert all(Point(x,y).distance(reserved)>.5 for x,y,*_ in TREES)
    print('Fig Court',len(shapes),'buildings,',len(gaps),'meshes, site clearance %.3f m'%min(gaps))


def routes(folder,manifest):
    meta=manifest['scenicPopulation']
    raw=(folder/meta['file']).read_bytes()
    assert sha256(raw).hexdigest()==meta['sha256']
    magic,n=struct.unpack_from('<ii',raw)
    assert magic==115091
    index=8
    for _ in range(n):
        count,pop,zone,speed,yaw=struct.unpack_from('<3i2f',raw,index)
        points=np.frombuffer(raw,'<f4',count*3,index+20).reshape(-1,3)*.01
        start=index+20+12*count
        index=start+pop*20
        members=[]
        for j in range(start,index,20):
            model,flags=struct.unpack_from('<ii',raw,j)
            # The fishing kit can re-index models. Match the stable name,
            # flags and all remaining bytes including phase and pace.
            members.append((manifest['people'][model]['key'],flags,raw[j+8:j+20]))
        yield points,(zone,speed,yaw,members)
    assert index==len(raw)


def scenic(scene):
    original=json.loads((SOURCE/'world.json').read_bytes())
    inner=REGION.buffer(-2.)
    old=[(pts,meta) for pts,meta in routes(SOURCE,original)
         if shp.contains_xy(inner,*pts[:,:2].T).all()]
    new=list(routes(DEST,scene))
    assert len(old)==len(new)
    revised=circuits()
    traffic={}
    night=0
    for (before,people),(after,new_people) in zip(old,new):
        assert people==new_people
        name=key(before)
        if name is None:
            assert np.array_equal(before,after)
            continue
        line=revised[name]
        assert name not in traffic and len(after)==len(line)
        assert np.allclose(np.asarray(line),after,atol=.0001,rtol=0.)
        loop=LineString(np.vstack([after,after[0]]))
        assert inner.contains(loop) and loop.is_simple
        assert min(dist(a,b) for a,b in zip(line,line[1:]+line[:1]))>.10
        traffic[name]=len(people[-1])
        night+=sum(flags&1 for _,flags,_ in people[-1])
    assert traffic==dict(north=6,garden=6,terrace=4,alley=2) and night==4
    print('Scenic',len(old),'loops,',len(traffic),'rerouted,',sum(traffic.values()),
          'residents including',night,'after dark. Other paths unchanged.')
    return revised


def jobs(scene):
    names=scene['figCourt']['visits']
    rows=[r for r in read('Campaign/Activity')['residents'] if r['task'] in names]
    assert len(rows)==len(set(names))==6
    assert all(r['day'] and not r['torch'] for r in rows)
    assert sum(len(r['points'])>1 for r in rows)==3
    actors=(DEST/'Visits.regiapath').read_bytes()
    version,count=struct.unpack_from('<ii',actors)
    assert version==115081 and count==scene['population']
    offset=8
    found=Counter()
    for _ in range(count):
        model,_,flags,n=struct.unpack_from('<4i',actors,offset)
        for r in rows:
            if model!=r['model'] or n!=len(r['points']):continue
            a=np.frombuffer(actors,'<f4',n*5,offset+44).reshape(-1,5)
            if np.allclose(a[:,:3]*.01,np.asarray(r['points'])[:,:3],atol=.0001,rtol=0.):
                assert flags&1
                found[r['task']]+=1
        offset+=44+20*n
    assert found==Counter(names),(found,names)
    return rows


def entrances():
    # Independently retrace every work-bay stair from real terrain to the
    # sill and then inside. Three-bay houses have a single central stair.
    for house in HOUSES:
        frame=house.frame()
        pitch=(house.width-.514)/(house.bays or 2)
        for i,x in enumerate([0.] if house.bays==3 else [-pitch*.5,pitch*.5]):
            run=1.24
            for _ in range(5):
                drop=frame.z-ground(*frame.pt(x,run,0.)[:2])
                steps=max(2,ceil(drop/.168))
                run=steps*.303
            assert .0<drop/steps<=.168
            yield house.key+str(i),[frame.pt(x,run,-drop),frame.pt(x,0.,0.),frame.pt(x,-.758,0.)]


def clearances(scene,visits,paths):
    probe=Probe(False,bounds=BOUNDS,manifest=scene,folder=DEST)
    angles=np.arange(40)*np.pi/20.
    directions=np.c_[np.cos(angles),np.sin(angles),np.zeros_like(angles)]
    def trace(label,line):
        pts=sample(line,.052)
        down,_=probe.cast(pts+[0.,0.,.68],[0.,0.,-1.])
        error=np.abs(down-.68)
        assert error.max()<.095,(label,pts[error.argmax()],error.max())
        origin=pts[:,None,None]+np.array([.64,1.47])[:,None,None]*[0.,0.,1.]
        side,ids=probe.cast(origin,directions)
        i,j,k=np.unravel_index(side.argmin(),side.shape)
        assert side.min()>.52,(label,pts[i],probe.names[ids[i,j,k]],side.min())
        up,_=probe.cast(pts+[0.,0.,.45],[0.,0.,1.])
        assert up.min()>1.47,(label,pts[up.argmin()],up.min())
        return len(pts),float(side.min()),float(error.max())
    checks={}
    for name,line in paths.items():
        checks[name]=trace(name,line+line[:1])
    for r in visits:
        pts=[p[:3] for p in r['points']]
        checks[r['task']]=trace(r['task'],pts+pts[:1])
    for i,route in enumerate((CROSS,EAST,UPHILL,*SPURS)):
        checks[i]=trace(i,[(*p,ground(*p)) for p in route])
    for name,route in walks().items():
        checks[name]=trace(name,[p[1:] for p in route])
    # Even stationary reviews place a live walking pawn at each camera.
    # Catch an off-deck or airborne photo stop before opening Unreal.
    cameras=list(views())
    assert len({c[0] for c in cameras})==len(cameras)==12
    for name,x,y,z,*_ in cameras:
        checks[name]=trace(name,[(x,y,z)])
    doors=dict(entrances())
    assert len(doors)==14
    for name,line in doors.items():
        checks[name]=trace(name,line)
    print('Checked %d paths and stops, %d samples. Side clearance %.3f m, floor error %.3f m.'%
          (len(checks),sum(r[0] for r in checks.values()),min(r[1] for r in checks.values()),
           max(r[2] for r in checks.values())))


def check():
    world=json.loads((DEST/'world.json').read_bytes())
    fabric(world)
    clearances(world,jobs(world),scenic(world))


if __name__=='__main__':
    check()
