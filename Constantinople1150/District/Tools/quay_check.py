"""Independent geometry and activity checks for the harbour slope.

Run after campaign.py. Heights and distances are metres. Includes a
street-section measurement on the mounted route, not a visibility metric.
"""
from collections import Counter
import json

import numpy as np
import shapely as shp
from shapely.geometry import Polygon

from campaign import DEST
from campaign_life import sample
from campaign_plan import read
from quay_plan import PLOTS
from quay_views import walks
from riding_path import sample as ride, approach, SPACING
from sight import Probe, read_mesh

BOUNDS=((296.,-447.,-46.),(448.,-315.,9.))


def occupied(scene):
    street=scene['harbourStreet']
    plots=street['plots']
    assert len(plots)==len(PLOTS)==21
    assert len(set(p['work'] for p in plots))==len(plots)
    names=set(street['visits'])
    residents=[r for r in read('Campaign/Activity')['residents'] if r['task'] in names]
    assert len(names)==len(residents)==25
    assert sum(r['day'] for r in residents)==23
    assert sum(len(r['points'])>1 for r in residents)==8
    bearers=[r for r in residents if r['torch']]
    assert {r['task']:scene['people'][r['model']]['key'] for r in bearers}=={
        'warehouse watch':'Clerk','rounds on the slope':'Wayfarer'}
    # Watch indices address the binary stream. Confirm the full patrol route
    # survives indexing alongside directly authored work at the bakery.
    import struct
    visits=(DEST/'Visits.regiapath').read_bytes()
    version,count=struct.unpack_from('<ii',visits)
    assert version==115081 and count==scene['population']
    offset=8
    found=[]
    for i in range(count):
        model,expression,flags,n=struct.unpack_from('<4i',visits,offset)
        for torch in bearers:
            if i not in scene['watch'] or model!=torch['model'] or n!=len(torch['points']):continue
            pts=np.frombuffer(visits,'<f4',n*5,offset+44).reshape(-1,5)
            if np.allclose(pts[:,:3]*.01,np.asarray(torch['points'])[:,:3],rtol=0.,atol=.0001):
                assert not flags&3 and expression==0
                found.append(torch['task'])
        offset+=44+20*n
    assert sorted(found)==sorted(r['task'] for r in bearers),found
    # The imperial quay and the east quarter also have native closing
    # blinds and latches. Count this street by location. Pair them globally.
    work=Counter(row[-1] for row in scene['actors'] if not row[-2] and
        all(lo<=v<=hi for lo,v,hi in zip(BOUNDS[0],row[1:4],BOUNDS[1])) and
        (row[0].startswith(('FH_QuayLeaf','FH_Blind')) or row[-1]=='StreetLatch'))
    assert work==street['parts']==dict(HillShutterL=17,HillShutterR=17,StreetLatch=8,
                                        QuayBlind=8,QuayBar=8),work
    for row in scene['actors']:
        if row[-1]=='QuayBlind':
            assert row[7]==1. and any(r[1:8]==row[1:8] and r[-1]=='QuayBar' for r in scene['actors'])
    assert sum(a[-1]=='DoorWick' for a in scene['actors'])==sum(l[3]=='DoorLamp' for l in scene['lights'])
    print('Harbour road',len(plots),'addresses,',len(residents),'occupations,',dict(work))


def clear_fabric(scene,folder):
    # Test the actual roofs and trim as well as the plans checked by
    # campaign_integrity. Only the two game-design corridors are buildable.
    edge=shp.box(*BOUNDS[0][:2],*BOUNDS[1][:2])
    reserves=shp.union_all([Polygon(r['polygon']) for r in read('LandmarkRegister')
              if r['id'] not in ('sea-road','mangana-gate') and edge.intersects(Polygon(r['polygon']))])
    closest=float('inf')
    count=0
    for name,*info in scene['actors']:
        if not name.startswith(('FH_QuayUpper','FH_QuayLower','FH_QuayCloth','FH_QuayService')):
            continue
        assert info[:7]==[0.,0.,0.,0.,1.,1.,1.]
        v,f=read_mesh(name,folder)
        pts=v['pos'][:,:2]
        # Convex hulls may cross a curved buffer even when the actual mesh
        # is clear. Require the full plan of each affected triangle to pass.
        rect=shp.box(*pts.min(0),*pts.max(0))
        if rect.distance(reserves)>2.:continue
        hull=shp.convex_hull(shp.multipoints(pts))
        dist=hull.distance(reserves)
        if dist<.5:
            faces=shp.polygons(pts[f[:,:3]])
            dist=float(np.min(shp.distance(faces,reserves)))
        assert dist>.5,(name,dist)
        closest=min(closest,dist)
        count+=1
    assert count>0
    print('Clearance to registered sites including eaves, at least %.2f m'%closest)


def passable(pr):
    a=np.arange(36)*np.pi/18.
    directions=np.c_[np.cos(a),np.sin(a),np.zeros_like(a)]
    for name,rows in walks().items():
        pts=sample([p[1:] for p in rows],.086)
        d,k=pr.cast(pts+[0.,0.,.68],[0.,0.,-1.])
        err=np.abs(d-.68)
        assert err.max()<.095,(name,pts[err.argmax()],err.max())
        d,k=pr.cast(pts[:,None,None]+np.array([.64,1.47])[:,None,None]*[0.,0.,1.],directions)
        i,j,l=np.unravel_index(d.argmin(),d.shape)
        assert d.min()>.43,(name,pts[i],pr.names[k[i,j,l]],d.min())
        above,k=pr.cast(pts+[0.,0.,.45],[0.,0.,1.])
        assert above.min()>1.47,(name,pts[above.argmin()],above.min())
        print(name,'ground error %.3f, minimum side clearance %.3f'%(err.max(),d.min()))


def cross_section(pr,world):
    route=ride(approach(world),.49,5.6)
    arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(route[:,:2],axis=0),axis=1))]
    forward=np.gradient(route,axis=0)
    forward[:,2]=0.
    forward/=np.linalg.norm(forward,axis=1)[:,None]
    keep=(arc>=57.)&(arc<=189.)
    side=np.cross(forward[keep],[0.,0.,1.])
    t=route[keep].copy()
    d,k=pr.cast(t+[0.,0.,1.],[0.,0.,-1.])
    assert np.abs(d-1.).max()<.45
    t[:,2]+=1.-d
    d,k=pr.cast((t+[0.,0.,3.])[:,None],np.stack([side,-side],1))
    opened=np.sum(d.min(1)>12.)*SPACING
    print('Open on both sides within 12 m at +3 m, %.1f of %.1f m'%(opened,len(t)*SPACING))
    assert opened<=39.
    head,k=pr.cast(t+[0.,0.,.8],[0.,0.,1.])
    assert head.min()>2.02,(t[head.argmin()],pr.names[k[head.argmin()]],head.min())


def check():
    world=json.loads((DEST/'world.json').read_bytes())
    occupied(world)
    clear_fabric(world,DEST)
    pr=Probe(False,bounds=BOUNDS,manifest=world,folder=DEST)
    passable(pr)
    cross_section(pr,world)


if __name__=='__main__':
    check()
