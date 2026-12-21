"""Check First Hill stables in the exported scene. Repeat after every change
to a street, retaining wall, walking route, landmark, master or site grade.

The traffic test measures clearance in plan. Test collision in the engine too.
"""
import json

import numpy as np
from PIL import Image
from shapely import MultiPoint

import stable_paint as ink
import stonework as sw
from campaign_mesh import load
from stable_parts import LATCH, PIN
from stable_sites import BED, PALACE, PLOTS, weights
from workyard_check import points, traffic


def sheet(world, scene):
    with Image.open(sw.TEXTURES/(ink.MAP+'.png')) as image:
        atlas=np.array(image)
    assert atlas.shape==(ink.SIZE,ink.SIZE,4)
    for name,x,y,w,h in ink.MARKS:
        with Image.open(ink.ART/name) as art:
            assert np.array_equal(atlas[y:y+h,x:x+w],np.asarray(art)),name
    shed='FH_GeorgeStable'
    rec=world['meshes'][shed]
    v,f=load(scene/(shed+'.regia'))
    for key,under in ((ink.WALL,'FG_Wash'),(ink.BOARD,'OakBlue')):
        material=world['materials'][key]
        assert material['stableInk']==ink.MAP
        for k in ('colorMap','normalMap','armMap'):
            assert material[k] and material[k]==world['materials'][under][k]
        which=f[f[:,3]==rec['materials'].index(key),:3]
        q=v[np.unique(which)]
        assert which.shape==(2,3) and len(q)==4
        # One pixel per millimetre on the wall and the hanging board.
        extent=np.sort(np.ptp(q['pos'],axis=0))[-2:][::-1]
        size=np.ptp(q['detail'],axis=0)
        assert np.allclose(extent,size*ink.SIZE*.001,atol=.0001),key


def grade(world, scene):
    for model in ('FH_SlopeMarginsBody','FH_ShieldYard','FH_WatchRoad'):
        actor,=[a for a in world['actors'] if a[0]==model]
        p=points(scene,actor,world)
        w,_=weights(PALACE.local(p[:,:2])-PALACE.base[:2])
        assert not w.any(),model
    v,f=load(scene/'FH_Slopes.regia')
    assert world['meshes']['FH_Slopes']['collision']
    local=PALACE.local(v['pos'][:,:2])-PALACE.base[:2]
    centre=(abs(local)<=PALACE.base[:2]).all(axis=1)
    assert centre.sum()>120 and np.allclose(v['pos'][centre,2],BED,rtol=0,atol=.00001)
    # Opposite sides of an edge may have different UV or colour indices.
    pos,j=np.unique(v['pos'],axis=0,return_inverse=True)
    abc=j.ravel()[f[:,:3]]
    edges=np.vstack([abc[:,order] for order in ([0,1],[1,2],[2,0])])
    edges,count=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    gap=pos[edges[count!=2]]
    assert not (abs(gap[:,:,:2]-PALACE.centre[:2])<18.).all(axis=(1,2)).any()
    return int(centre.sum())


def architecture(world, scene):
    routes=traffic(scene,world)
    totals={}
    actors=world['actors']
    for plot in PLOTS:
        stats={}
        footprint=[]
        for proxy in (False,True):
            name='FH_Stable'+plot.name+('Body' if proxy else '')
            actor,=[a for a in actors if a[0]==name]
            assert np.allclose(actor[1:5],(*plot.centre,plot.yaw),rtol=0,atol=.00001)
            assert actor[5:10]==[1.,1.,1.,0.,True]
            rec=world['meshes'][name]
            assert rec['proxy']==proxy==rec['collision'] and rec['nanite']!=proxy
            xyz=points(scene,actor,world)
            stats['proxy' if proxy else 'art']=rec['triangles']
            if proxy:
                assert rec['materials']==['Collision']
                footprint=MultiPoint(xyz[:,:2]).convex_hull
            else:
                assert all(k.startswith('FH_Tack') and k in world['materials']
                           for k in rec['materials']),name
        clear={label:round(float(tree.geometries[tree.nearest(footprint)].distance(footprint)),3)
               for label,tree in routes.items()}
        assert min(clear.values())>=1.65,(plot.name,clear)
        totals[plot.name]=dict(**stats,clear=clear)
    pin,=[a for a in actors if a[-1]==LATCH]
    assert not pin[-2] and np.allclose(pin[1:5],(*PALACE.at(*PIN),PALACE.yaw),rtol=0,atol=.00001)
    return totals


if __name__=='__main__':
    scene=sw.OUT/'Campaign'/'Scene'
    world=json.loads((scene/'world.json').read_bytes())
    sheet(world,scene)
    print('Shed paintings verified. Palace bed vertices:',grade(world,scene))
    print(json.dumps(architecture(world,scene),indent=2))
