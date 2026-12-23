"""Read-only First Hill checks for signed garden meshes, routes and doors."""
import argparse
from collections import Counter
import json
from pathlib import Path
import struct

import numpy as np
import shapely as shp

from campaign_area import REGION
from first_hill_garden_art import PREFIX, POTS
from mesh_record import matches_piece
from riding_path import courses
from stonework import OUT
from surface_policy import check_architecture


def paths(scene, name):
    raw=(scene/(name+'.regiapath')).read_bytes()
    token,n=struct.unpack_from('<2i',raw)
    assert n and token==dict(Visits=115081,Scenic=115091)[name]
    i=8
    for _ in range(n):
        if name=='Visits':
            count=struct.unpack_from('<i',raw,i+12)[0]
            header,span,extra=44,5,0
        else:
            count,people=struct.unpack_from('<2i',raw,i)
            header,span,extra=20,3,people*20
        route=np.frombuffer(raw,'<f4',count*span,i+header).reshape(-1,span)[:,:2]*.01
        i+=header+count*span*4+extra
        yield shp.LineString(np.vstack((route,route[0]))) if count>1 else shp.Point(route[0])


def shape(actor, box):
    _,x,y,_,yaw,k,l=actor[:7]
    t=np.radians(yaw)
    c,s=np.cos(t),np.sin(t)
    (u,v,_),(a,b,_)=box
    return shp.Polygon(np.array([[u,v],[a,v],[a,b],[u,b]])@[[k*c,k*s],[-l*s,l*c]]+[x,y])


def check(world, scene, art=None):
    """Use full horizontal footprints, including the handles and the bloom."""
    art=art or scene
    models={k:r for k,r in world['meshes'].items() if k.startswith(PREFIX)}
    check_architecture(models,world['materials'])
    actors=[a for a in world['actors'] if a[0].startswith(PREFIX)]
    inventory=Counter(a[0] for a in actors)
    assert len(models)==12 and models.keys()==inventory.keys()
    poses={(k,*a[:7]) for k,*a in actors}
    assert len(poses)==len(actors), 'Duplicate garden instance'
    thresholds=set(map(tuple,world['gardenThresholds']))
    assert thresholds<=poses and len(thresholds)==len(world['gardenThresholds'])
    plots=[]
    for k,row in models.items():
        meta=row.copy()
        signature=meta.pop('hash')
        assert matches_piece(k,meta,(art/(k+'.regia')).read_bytes(),signature),k
        assert row['proxy']==row['collision']==k.endswith('Body'),k
    for a in actors:
        k=a[0]
        if k.endswith('Body'):
            assert (k[:-4],*a[1:8]) in poses,k
            continue
        footprint=shape(a,models[k]['bbox'])
        assert REGION.contains(footprint),a
        # East Gardens properties include planted wall recesses and high
        # ledges. Their support and clearances are checked in 3D by
        # east_check.py. Test every street planter by its own baked pose.
        if tuple(a[:8]) in thresholds:
            assert k[len(PREFIX):] in (*POTS,'grape')
            assert (k+'Body',*a[1:8]) in poses,a
            plots.append(footprint)
    assert len(plots)==len(thresholds)>=55
    runs=[*paths(scene,'Visits'),*paths(scene,'Scenic')]
    tree=shp.STRtree(runs)
    foot=min(p.distance(runs[tree.nearest(p)]) for p in plots)
    ride=shp.LineString(courses(world)[0][:,:2])
    riding=min(p.distance(ride) for p in plots)
    from mangana_home import site,DOOR
    from hinged_doors import SHOP_HALF,SHOP_Y
    swept=[]
    for side in (-1,1):
        hinge=DOOR+side*SHOP_HALF
        arc=np.linspace(0.,np.radians(101.),35)
        edge=[site().pt(hinge-side*SHOP_HALF*np.cos(t),SHOP_Y+SHOP_HALF*np.sin(t),0.) for t in arc]
        swept.append(shp.Polygon([site().pt(hinge,SHOP_Y,0.),*edge]).buffer(.172))
    doorway=min(q.distance(p) for p in plots for q in swept)
    assert foot>.48 and riding>1. and doorway>.1,(foot,riding,doorway)
    print(len(plots),'planters with proxies,',len(runs),'paths')
    print('Margins in metres for pedestrians, donkey, shop doors',
          *[round(v,3) for v in (foot,riding,doorway)])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scene',type=Path,default=OUT/'Campaign'/'Scene')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Run the checks without -O')
    check(json.loads((args.scene/'world.json').read_bytes()),args.scene)
