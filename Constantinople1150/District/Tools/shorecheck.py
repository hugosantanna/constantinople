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
    assert w['meshes']['PebbleBed']['collision']
    posts=w['meshes']['WetPosts']
    assert posts['collision'] and posts['proxy']
    drops=w['meshes']['JetDrop']
    assert not drops['collision'] and drops['materials']==['Spindrift']
    limits=np.asarray(w['meshes']['TimberPier']['wetSupports'])
    assert limits.shape[0]>32 and limits.shape[1]==3 and np.isfinite(limits).all()
    assert min(limits[:,2])>0.
    u,v,_,_,beam=MERCHANT
    assert np.any((abs(limits[:,0]-u)<.1)&(abs(limits[:,1]-v)<.1)&(limits[:,2]>.3*beam))
    assert 'outer' in water['marine']
    assert water['metal']==0. and water['waves'] and water['marine']
    for k in [*water['marine'].values(),water['normalMap'],w['materials']['TideCedar']['growth']]:
        im=cv2.imread(str(TEXTURES/(k+'.png')))
        assert im is not None and min(im.shape[:2])>=1024 and np.std(im[:,:,1])>6.,k
    from tide_model import verify,CRAFT,eyes
    from sight import read_mesh
    from mason import Frame
    verify()
    for i,(name,spec,mass) in enumerate(CRAFT):
        hull=w['meshes'][name]
        assert not hull['nanite'] and 4<=len(hull['convex'][0])<=64
        poses=[row for row in w['actors'] if row[-1]=='Berth'+str(i)]
        assert len(poses)==1 and not poses[0][-2] and poses[0][0]==name
        assert dist(shore(*spec[:2]),poses[0][1:3])<.0001
        assert abs(poses[0][3]-SEA)<.0001
        for j in range(2):
            tags=[p for p in w['actors'] if p[-1]=='PierLine%d_%d'%(i,j)]
            assert len(tags)==1 and not tags[0][-2]
            line=tags[0]
            points=read_mesh(line[0])[0]['pos']
            # Use the actual line ends after clipping. The wire radius
            # leaves at most 3.6 cm between its vertices and the cleat.
            grip=Frame(None,*poses[0][1:5]).pt(*eyes(i)[j])
            assert np.min(np.linalg.norm(points,axis=1))<.04
            assert np.min(np.linalg.norm(points+line[1:4]-grip,axis=1))<.04
        assert all('launch' not in w['materials'][k] for k in hull['materials'])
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
    for key in ('ShoreViews','ShoreDusk','ShoreShoulder','TideWatch','WetDetails',
                'WatchLight','LampRange','DockShift','QuayFilm'):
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


def checked_neighbours(w):
    # Read the walking survey, including daylight restrictions. Other
    # districts may add residents on either side of this group.
    visits=json.loads((OUT/'Neighbours.json').read_text('utf8'))
    labels={r['label']:r for r in visits}
    begin=visits.index(labels['Wine shop keeper'])
    original=visits.index(labels['Castle yard'])+1
    end=visits.index(labels['To the orchards'])+1
    district=visits[begin:end]
    moving=[r for r in district if r['count']>1]
    assert len(district)>=91 and len(moving)>=62 and all(not r['warning'] and r['minFree']>.19 for r in district)
    required={'To the dyer','Down to the well','On the last hill','Salt load',
              'Where the catch lands','Passing the quay','Bringing bales in',
              'Ramp runner','Castle yard'}
    assert required<={v['label'] for v in moving}
    for key in required:
        visit=labels[key]
        assert visit['speed']>0. and len(visit['xy'])>=2
        assert max(dist(a,b) for a in visit['xy'] for b in visit['xy'])>5.,key
    after_dark={r['label'] for r in visits[begin:original] if not r['day']}
    assert after_dark=={'Wine shop keeper','Gate attendant','Pilot','Resting porter','On the last hill'}
    from dockhands import KIDS,ORCHARD,DESIGNS
    from firebrands import watch
    assert w['watch']==watch(visits) and len(w['watch'])>=33
    assert sum(not r['day'] for r in district)>=33
    for child in (*KIDS,*ORCHARD):
        row=labels[child]
        assert row['day'] and row['count']>20 and row['minFree']>.74
        assert w['people'][row['model']]['key']==child
    jobs={w['people'][r['model']]['key'] for r in district}
    assert set(DESIGNS)<=jobs
    assert not w['meshes']['PineBrand']['collision']
    assert w['materials']['BrandFire']['brand']
    print(len(district),'new placements,',len(moving),'routes,',
          sum(not r['day'] for r in district),'present after dusk')


def run():
    w=json.loads((DATA/'world.json').read_text('utf8'))
    checked_waves(w)
    checked_routes(Streets(False))
    checked_neighbours(w)
    from dockcheck import checked_stock
    checked_stock(w)


if __name__=='__main__':run()
