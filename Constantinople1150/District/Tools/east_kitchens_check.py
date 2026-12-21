"""Check the baked palace kitchens, all five joins and both walks at the bridge."""
import argparse
from collections import Counter
import json
from math import dist
from pathlib import Path
import struct

import numpy as np

import east_kitchens
from east_kitchens_bridge import landing
from mesh_record import matches_piece
import sight
from stonework import OUT
from surface_policy import check_architecture


def shell(scene,folder):
    keys=('Terraces','Lanes','Bakehouse','Arcade','Greengrocer','House',
          'Press','Store','Crossing','ReceptionStair')
    expected={f'FH_Kitchen{name}{end}':1 for name in keys for end in ('','Body')}
    expected.update(FH_PalaceRations=1,FH_PalaceRationsBody=1)
    expected.update(FH_PalaceRationBlind=1,FH_PalaceRationRail=1)
    expected['FH_KitchenDraught']=2
    counts=Counter(r[0] for r in scene['actors'] if r[0] in expected)
    assert counts==expected,counts
    materials={k:scene['meshes'][k] for k in expected}
    check_architecture(materials,scene['materials'])
    for name,row in materials.items():
        desc=row.copy()
        signature=desc.pop('hash')
        assert matches_piece(name,desc,(folder/(name+'.regia')).read_bytes(),signature),name
        assert desc['proxy']==desc['collision']==name.endswith('Body'),name
        v,f=sight.read_mesh(name,folder)
        xyz=v['pos']
        assert np.isfinite(xyz).all() and np.isfinite(v['uv']).all(),name
        assert len(f)==desc['triangles'] and f[:,:3].max()<len(xyz)
        tri=xyz[f[:,2::-1]]
        normals=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        assert np.all(np.sum(normals*v['normal'][f[:,2::-1]].mean(1),axis=1)>.0),name
        if desc['nanite']:
            assert all(scene['materials'][key].get('opacity',1.)>=1.
                       for key in desc['materials']),name
        if name=='FH_KitchenDraught':
            continue
        over=(xyz[:,0]<=33.)&(xyz[:,1]>=300.)&(xyz[:,1]<=337.)
        assert np.all(xyz[over,2]>=-2.551),name


def ration_cover(scene):
    """The four folds must meet the same moving rail without striking the wares."""
    cloth,rail=('FH_PalaceRationBlind','FH_PalaceRationRail')
    rows=[next(p for p in scene['actors'] if p[0]==name) for name in (cloth,rail)]
    assert [r[-1] for r in rows]==['QuayBlind','QuayBar']
    assert rows[0][1:8]==rows[1][1:8] and not any(r[-2] for r in rows)
    x,y,z=rows[0][1:4]
    assert rows[0][4:8]==[0.,1.,1.,1.]
    lower,upper=np.asarray(scene['meshes'][cloth]['bbox'])
    rail_low,rail_high=np.asarray(scene['meshes'][rail]['bbox'])
    assert np.all(upper[:2]-lower[:2]>[4.36,1.25])
    # Runtime scales the cloth around the top spindle. The spar is rigid.
    for fraction in np.linspace(0.,1.,121):
        hem=lower[2]*max(.013,fraction)
        assert rail_low[2]-1.51*fraction<=hem<=rail_high[2]-1.51*fraction
    assert z+rail_low[2]>east_kitchens.HIGH+2.22
    assert .76<z+rail_low[2]-1.51-east_kitchens.HIGH<.85
    goods=[]
    for name,u,v,h,angle,kx,ky,kz,*_ in scene['actors']:
        if abs(x-u)>2.2 or abs(y-v)>.65 or not name.startswith(('BreadBatch','Ware_','ReedGrain')):
            continue
        box=np.max(np.abs(scene['meshes'][name]['bbox']),axis=0)*[kx,ky,kz]
        a=np.radians(angle)
        extents=np.abs([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])@box[:2]
        assert np.all(np.abs([x-u,y-v])+extents<[2.15,.60]),name
        assert h+box[2]<z+rail_low[2],name
        goods.append(name)
    assert len(goods)==14 and sum(k.startswith('BreadBatch') for k in goods)==8


def staff(records,raw):
    """Cross-check the actual packed walks, including pauses and the return."""
    rows=[r for r in records if r['ward']=='KitchenCourts']
    assert len(rows)==len({r['task'] for r in rows})==30
    assert sum(len(r['points'])>1 for r in rows)==14
    assert sum(r['day'] for r in rows)==25
    lane=[r for r in records if r['ward']=='Bread lane']
    assert len(lane)==8 and all(r['day'] for r in lane)
    assert sum(len(r['points'])>1 for r in lane)==3
    rows.extend(lane)
    assert len({r['task'] for r in rows})==len(rows)
    tag,n=struct.unpack_from('<ii',raw)
    assert tag in (115075,115081)
    index={}
    i=8
    for j in range(n):
        _,_,day,count=struct.unpack_from('<4i',raw,i)
        i+=44
        x,y=struct.unpack_from('<ff',raw,i)
        if 1600.<=x<10600. and 19900.<=y<35550.:
            key=(round(x),round(y),day&255,count)
            index.setdefault(key,[]).append(i)
        i+=20*count
    walks={}
    for r in rows:
        points=np.asarray(r['points'])
        x,y=np.asarray(points[0,:2]*100.,dtype='<f4')
        n=len(points)
        key=(round(x),round(y),int(r['day']),n)
        candidates=index.get(key,[])
        expected=np.zeros((n,4))
        expected[:,:points.shape[1]]=points
        expected[:,:3]*=100.
        assert sum(np.allclose(np.frombuffer(raw,'<f4',5*n,offset).reshape(-1,5)[:,:4],
                               expected,atol=.008,rtol=0.)
                   for offset in candidates)==1,r['task']
        walk=points[:,:3].tolist()
        walks[r['task']]=walk+walk[:1] if n>1 else walk
    return walks


def sample(walk):
    lines=[np.linspace(a,b,int(dist(a,b)/.119)+2,endpoint=False)
           for a,b in zip(walk,walk[1:])]
    return np.concatenate([*lines,[walk[-1]]])


def widths(routes):
    """Check centre and edges at the same grade on each primary flight."""
    west=routes['KitchenStreet']
    upper=routes['KitchenReception']
    wide={'West':west[:5],'South':west[4:],
          'Store':routes['KitchenStores'][:7],
          'Delivery':routes['KitchenDelivery'][:2],
          'Gallery':routes['KitchenDelivery'][3:9],
          'Lower':routes['KitchenWine'][3:5],
          'Bridge':upper[1:4],'Reception':upper[3:11]}
    for name,leg in wide.items():
        x,y,_=np.subtract(leg[-1],leg[0])
        perp=np.array([-y,x,.0])/np.hypot(x,y)
        pts=sample(leg)[:,None,:]+perp*np.linspace(-2.993,2.993,17)[:,None]
        yield name,pts.reshape(-1,3)
    yield 'Landing',np.array([(x,y,landing(x,y)) for y in np.linspace(199.847,211.54,74)
                              for x in np.linspace(101.079,105.966,34)])


def walk(probe,name,pts,margin=.0):
    up=np.array([.0,.0,1.])
    for direction in (up,-up):
        d,ids=probe.cast(pts+up*.174,direction)
        bad=d<1.936 if direction[2]>0 else np.abs(d-.174)>.014
        if bad.any():
            i=bad.argmax()
            raise AssertionError((name,pts[i],probe.names[ids[i]],d[i]))
    if margin:
        theta=np.arange(16)*np.pi/8.
        directions=np.c_[np.cos(theta),np.sin(theta),np.zeros_like(theta)]
        for z in (.361,.96,1.658):
            d,ids=probe.cast(pts[:,None,:]+up*z,directions)
            if d.min()<margin:
                i,j=np.unravel_index(d.argmin(),d.shape)
                raise AssertionError((name,pts[i],probe.names[ids[i,j]],d[i,j]))
    return len(pts)


def check(scene,folder,activity,visits):
    shell(scene,folder)
    ration_cover(scene)
    routes=east_kitchens.walks()
    people=staff(activity,visits)
    probe=sight.Probe(False,bounds=([15.,198.,-12.],[109.,357.,9.]),
                      manifest=scene,folder=folder)
    n=sum(walk(probe,k,sample(route),.436) for k,route in routes.items())
    n+=sum(walk(probe,k,sample(route),.518) for k,route in people.items())
    n+=sum(walk(probe,k,pts) for k,pts in widths(routes))
    # Leave a full shoulder of clearance at both sides of the service road.
    west=next(pts for name,pts in widths(routes) if name=='West')
    n+=walk(probe,'Rations',west[(west[:,0]>=19.) & (west[:,0]<=54.)],.436)
    print('Palace kitchens',len(routes),'walks,',len(people),'workers,',n,'ground and headroom checks')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--scene',type=Path,default=OUT/'Campaign'/'Scene')
    root=cli.parse_args().scene
    if not __debug__:
        cli.error('Run without -O to keep assertions active.')
    check(json.loads((root/'world.json').read_bytes()),root,
          json.loads((root.parent/'Activity.json').read_bytes())['residents'],
          (root/'Visits.regiapath').read_bytes())
