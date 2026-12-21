"""Repeatable First Hill art cameras and independent support checks.

These are stills. In particular, the top of the stable roof, the quay wall
and the helicopter-height district views are not pedestrian route evidence.
"""
from collections import Counter
from math import cos, radians, sin
import json
import re

import numpy as np
import stonework as sw
from campaign_mesh import load
from quarters_plan import DOORS


SURVEY = (
    ('MilionEntry','Mese Augustaion'),
    ('HouseViews','Mese Market Porters Weave Dyers Cypress'),
    ('MarketLight','Approach Street Inside Walkup'),
    ('ShoreViews','FromWater Quay Passage Apron Merchant'),
    ('ShopViews','Rope Ledger TheCatch SpiceShop DyeYard'),
    ('WardViews','Lane Colour Dyers'),
    ('StableViews','Arrival Shed Apron Lane'),
    ('HomeViews','Street Open Bakery Counter Oven Room'),
    ('FigViews','FromTheBakery TheWell CrossLane'),
    ('GeorgeViews','West Portal'),
    ('EastHouseViews','StaffRoad FlowerSellers Pergola OrchardDescent LowerStreets EasternWay Ridgeway'),
    ('EastViews','SouthHill UpperGardens GardenArcade SigmaAxis WaterGardens KitchenGarden'),
    ('EastHarbourViews','Post HarbourColumns Shade Quay Harbour Loggias Facade'),
    ('HomeViews','Evening ByFire'),
    ('HouseViews','MeseDark'),
    ('WardViews','Lamps'),
)


def views():
    stops=[]
    for name, selected in SURVEY:
        points=json.loads((sw.TESTS/(name+'.json')).read_text('utf-8-sig'))['stops']
        for label in selected.split():
            p,=[r for r in points if r[0]==label]
            if not p[7] and name!='MilionEntry':
                raise ValueError('Expected fixed camera '+name+'/'+label)
            p[0]=f'A{len(stops):02d}'+label
            p[6]=2.25 if stops else 4.8
            p[7]=True
            stops.append(p)
    sw.inspection('FirstHillArt',stops)
    return stops


def components(scene,world):
    """Read the actual game buffers. Recheck finite data and material policy."""
    for name,rec in world['meshes'].items():
        if not name.startswith('FH_Lane_'):
            continue
        assert not rec['collision'] and not rec['proxy'] and rec['nanite'],name
        assert all(k in world['materials'] and not world['materials'][k].get('person')
                   for k in rec['materials']),name
        v,f=load(scene/(name+'.regia'))
        assert len(f)==rec['triangles'] and f[:,:3].min()>=0 and f[:,:3].max()<len(v),name
        for col in ('pos','normal','uv','detail'):
            assert np.isfinite(v[col]).all(),(name,col)
        p=v['pos']
        assert np.allclose([p.min(0),p.max(0)],rec['bbox'],atol=.00006),name
        yield name,p


def check(world,scene):
    # This check deliberately does not import the placement generator.
    # Work back from exported actors to support in unscaled house coordinates.
    actors=world['actors']
    homes=[a for a in actors if re.match('FH_(Quarter)?Joinery',a[0])]
    hinges=[a for a in actors if a[-1] in ('HillShutterL','HillShutterR')]
    kit=dict(components(scene,world))
    seen=set()
    counts=Counter()
    occupied=Counter()
    for a in actors:
        if a[0] not in kit:
            continue
        key,x,y,z,angle,sx,sy,sz,limit,static,_=a
        assert static and 0<limit<=75 and sz==1
        kind=re.match('FH_Lane_(Counter|End|Border|Rail|Pot)',key)[1]
        # All placements inherit the door frame transform including its
        # independent breadth and depth factors. Match the physical house.
        nearby=[h for h in homes if h[4:8]==a[4:8] and (h[1]-x)**2+(h[2]-y)**2<52]
        h,=nearby
        seen.add((h[1],h[2],kind))
        counts[kind]+=1
        family=h[0].split('_')[-1]
        occupied[family]+=1
        levels,k=map(int,h[0].split('_')[-2][-2:])
        c,s=cos(radians(angle)),sin(radians(angle))
        def local(u,v):
            return (((u-h[1])*c+(v-h[2])*s)/sx,((v-h[2])*c-(u-h[1])*s)/sy)
        u,v=local(x,y)
        height=z-h[3]
        p=kit[key]+np.array((u,v,height))
        lo=p.min(0)
        hi=p.max(0)
        assert 3.49<lo[1]<hi[1]<4.39 and max(abs(lo[0]),abs(hi[0]))<4.43,(key,lo,hi)
        side=1 if DOORS[k]<0 else -1
        if kind in ('Counter','End','Border'):
            assert abs(u-side*2.624)<1.06 and k%2==(kind!='Border')
            assert max(abs(lo[0]-side*2.624),abs(hi[0]-side*2.624))<1.275
            assert abs(height-(.59 if kind=='Border' else 1.151))<.0001
            assert lo[2]>.495 and hi[2]<2.06
            # Reject anything occupying a shutter's full swept disc above
            # its lower edge. This covers opening as well as parked leaves.
            above=p[:,2]>1.215
            for b in hinges:
                if abs(b[3]-h[3]-1.261)>.001 or b[4]!=angle:
                    continue
                bx,by=local(b[1],b[2])
                if abs(bx-u)>2.:
                    continue
                r=np.hypot((p[above,0]-bx)*sx,(p[above,1]-by)*sy)
                assert (r > np.hypot(.609*b[5],.065)+.015).all(),(key,b)
        elif kind=='Rail':
            assert k in (0,3,5) and levels>1 and abs(v-4.241)<.0001
            assert abs(height-4.255)<.0001 and lo[2]>3. and hi[2]<4.28
        else:
            assert k in (0,3,5) and levels>1 and abs(height-3.387)<.0001
            assert abs(lo[2]-3.387)<.0001 and hi[2]<4.14
    assert len(seen)==sum(counts.values())
    assert set(occupied)=={'Cypress','Dyers','Porters','Market','Mese','Gardens'}
    assert set(counts)=={'Counter','End','Rail','Pot','Border'}
    assert len(kit)==len({a[0] for a in actors if a[0] in kit})
    return dict(models=len(kit),parts=dict(counts),areas=dict(occupied),hinges=len(hinges))


if __name__=='__main__':
    scene=sw.OUT/'Campaign'/'Scene'
    district=json.loads((scene/'world.json').read_text('utf8'))
    print('Street survey',len(views()))
    print(json.dumps(check(district,scene),indent=2))
