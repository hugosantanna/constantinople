"""Read-only checks on the complete ground survey and shoreline materials.

Run after world.py and guide.py. Checks here supplement in-engine walks
and the saved day, evening, moving-wave and over-the-shoulder images.
"""

import json
from math import dist,pi
from pathlib import Path
import numpy as np
import cv2
from stonework import DATA,OUT,TEXTURES
from headcheck import route,check_footpath
from shore_plan import (GATE,BERTH,ROAD,SEA,WHARF,HIGH,MERCHANT,SKIFFS,
                        COASTER,shore,coast,reference)
from streetscape import Streets
from water_material import COMPONENTS


def checked_waves(w):
    water=w['materials']['Marmara']
    assert not w['meshes']['Propontis']['collision']
    assert not w['meshes']['Propontis']['nanite']
    assert w['meshes']['Propontis']['triangles']>100000
    assert w['meshes']['PebbleBed']['triangles']>10000
    assert water['metal']==0. and water['waves'] and water['marine']
    for k in [*water['marine'].values(),water['normalMap'],w['materials']['TideCedar']['growth']]:
        im=cv2.imread(str(TEXTURES/(k+'.png')))
        assert im is not None and min(im.shape[:2])>=1024 and np.std(im[:,:,1])>6.,k
    # All shading groups on each small hull must sample the same wave
    # centre. The visitor and the walkable carrier have no vertex motion.
    for i,(name,spec) in enumerate(zip(['LittleCoaster']+['MarketSkiff'+str(j) for j in range(3)],
                                      [COASTER,*SKIFFS])):
        centre=shore(*spec[:2])
        for m in w['meshes'][name]['materials']:
            assert dist(centre,w['materials'][m]['launch'][:2])<.0001,(name,m)
    for m in w['meshes']['GlassCarrier']['materials']:
        assert not w['materials'][m].get('launch')
    # Conservative upper bound on horizontal distortion of the wave train.
    steepness=sum(2*pi*h/length for _,length,h,_ in COMPONENTS)
    assert steepness*.36<1.
    print('Water triangles',w['meshes']['Propontis']['triangles'],
          'maximum sum of wave amplitudes',round(sum(t[2] for t in COMPONENTS),3),'m')


def checked_routes(grid):
    for name in ('ManganaWalk','ManganaDusk'):
        check_footpath(grid,name,True)
        path=route(name)
        assert sum(dist(s[1:3],GATE)<.07 for s in path)==2
        assert len([s for s in path if dist(s[1:3],shore(*BERTH))<.1])==1
        assert all(p[8]==(name=='ManganaDusk') for p in path)
        assert max(p[3] for p in path)-min(p[3] for p in path)>35.
        assert sum(dist(a[1:3],b[1:3]) for a,b in zip(path,path[1:]))>1400.
    for name in ('Boarding','Moorings'):
        check_footpath(grid,name)
        assert not any(s[7] for s in route(name)[1:])
    for key in ('ShoreViews','ShoreDusk','ShoreShoulder','TideWatch'):
        for s in route(key):
            z,d=grid.terrain(np.array([s[1:3]]))
            assert d[0]>.11 and abs(z[0]-s[3])<.137,(key,s[0],z,d)
    points=[r[:2] for r in ROAD]+[shore(u,v) for u,v in
        [(0,0),(0,8.),(0,15.),(0,25.),(0,44.),BERTH]]
    p=np.array(points)
    z,d=grid.terrain(p)
    assert np.max(abs(z-reference(*p.T)))<.084 and np.min(d)>.31,(z,d)
    assert abs(z[-1]-WHARF)<.03 and abs(z[-6]-HIGH)<.03
    _,u=coast(*p[-1])
    assert u>57.
    from guide import stops,world
    assert len(stops())==len(route('Landmarks'))
    assert dist(stops()[-1][-1],route('Landmarks')[-1][1:3])<.03
    for pt in (p[-1],GATE,(-269.,195.),(98.,254.)):
        x,y=world(*pt)
        assert 669<x<2008 and 33<y<1121,(pt,x,y)
    with np.load(OUT/'MapAll.npz') as survey:
        assert not survey['edge'].any(),'exposed walking edge'
    print('Connected ground',round(grid.free.sum()*grid.step**2,2),'m2')
    print('Pier end in district metres',p[-1].round(3),'deck above water',round(z[-1]-SEA,3),'m')


def run():
    w=json.loads((DATA/'world.json').read_text('utf8'))
    checked_waves(w)
    checked_routes(Streets(False))


if __name__=='__main__':run()
