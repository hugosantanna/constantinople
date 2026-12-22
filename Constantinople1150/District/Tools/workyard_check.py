"""Test the exported First Hill workyards independently of the placement code.

Use the actual walk, ride, resident and distant circulation paths. Distances
are conservative plan distances. Engine collision walks remain necessary.
"""
from math import cos, radians, sin
import json
import struct

import numpy as np
import shapely as shp

import stonework as sw
from campaign_mesh import load
from fig_check import routes
from laneaudit import decode

PREFIX='FH_Workyard'
PLACES=('DyeRack','Hanks','Weaver','Hampers','Mending','Sailcloth','Fenders','Mooring')
FLOOR=('CourtEdge','DyeEdge','PortEdge','ShadeEdge','Fig','Stair')


def loop(points):
    p=np.asarray(points)[:,:2]
    return shp.LineString(np.vstack([p,p[0]])) if len(p)>1 else shp.Point(p[0])


def people(scene,world):
    rows=decode((scene/'Visits.regiapath').read_bytes())
    assert len(rows)==world['population']
    for r in rows:
        yield loop(r['route'])


def traffic(scene,world):
    tracks=[*people(scene,world)]
    scenery=[loop(p) for p,_ in routes(scene,world)]
    data=(scene/'FH_Riding.regia').read_bytes()
    n,=struct.unpack_from('<i',data,56)
    ride=np.frombuffer(data,'<f4',3*n,60).reshape(n,3)/100
    assert n>20
    lines=[]
    for label in ('WardWalk','ManganaWalk','FigWalk','CellarWalk','HomeWalk',
                  'BoukoleonWest','PalaceQuay','FirstHillToSea'):
        stops=json.loads((sw.TESTS/(label+'.json')).read_bytes())['stops']
        lines.append(shp.LineString([s[1:3] for s in stops]))
    return {'visits':shp.STRtree(tracks),'distant':shp.STRtree(scenery),
            'walks':shp.STRtree(lines),'rider':shp.STRtree([shp.LineString(ride[:,:2])])}


def points(folder,actor,world):
    key,x,y,z,a,sx,sy,sz,*_=actor
    rec=world['meshes'][key]
    v,faces=load(folder/(key+'.regia'))
    assert len(faces)==rec['triangles'] and np.isfinite(v['pos']).all()
    assert len(v)>0 and faces[:,:3].min()>=0 and faces[:,:3].max()<len(v)
    assert np.allclose([v['pos'].min(0),v['pos'].max(0)],rec['bbox'],atol=.00006)
    for channel in ('normal','uv','detail'):
        assert np.isfinite(v[channel]).all(),(key,channel)
    c,s=cos(radians(a)),sin(radians(a))
    return (v['pos']*[sx,sy,sz])@np.array([[c,s,0],[-s,c,0],[0,0,1]])+[x,y,z]


def check(world,scene,folder=None):
    kit=folder or scene
    objects=[a for a in world['actors'] if a[0].startswith(PREFIX)]
    index={a[0][len(PREFIX):]:a for a in objects}
    assert len(index)==len(objects)
    assert set(index)==set(PLACES+FLOOR+('TreesBody',)+tuple(k+'Body' for k in PLACES))
    paths=traffic(scene,world)
    geometry={}
    for key,row in index.items():
        rec=world['meshes'][row[0]]
        proxy=key.endswith('Body')
        assert rec['collision']==rec['proxy']==proxy and row[9]
        assert (row[8]==0 if proxy else 0<row[8]<=90)
        geometry[key]=points(kit,row,world)
    shapes={}
    for key in PLACES:
        a,b=index[key],index[key+'Body']
        assert a[1:8]==b[1:8]
        p,q=geometry[key],geometry[key+'Body']
        for g in (p,q):
            assert g[:,2].min()<=a[3]+.001 and g[:,2].max()>a[3]+.22
        assert abs(p[:,2].max()-q[:,2].max())<.49,key
        shapes[key]=shp.convex_hull(shp.multipoints(np.vstack([p,q])[:,:2]))
    trees=geometry['TreesBody']
    for a in world['actors']:
        if a[0] not in ('FigBark','OrchardBark','GroveCypressFork','GroveCypressHigh',
                        'GroveCypressLean') or a[8]!=206.:
            continue
        d=np.hypot(trees[:,0]-a[1],trees[:,1]-a[2])
        if np.min(d)>.19:
            continue
        q=trees[d<.25]
        assert abs(q[:,2].min()-a[3])<.0001
        shapes['Tree'+str(len(shapes))]=shp.Point(a[1:3]).buffer(.18*a[5])
    assert len(shapes)==len(PLACES)+7
    shortest={}
    for label,lookup in paths.items():
        gap,key=min((shape.distance(lookup.geometries[lookup.nearest(shape)]),k)
                    for k,shape in shapes.items())
        assert gap>(1.36 if label=='rider' else .72),(label,key,gap)
        shortest[label]=(key,round(gap,3))
    for i,s in enumerate(shapes.values()):
        for t in list(shapes.values())[i+1:]:
            assert s.distance(t)>.48
    return dict(objects=len(index),tracks={k:len(v.geometries) for k,v in paths.items()},
                closest=shortest)


if __name__=='__main__':
    scene=sw.OUT/'Campaign'/'Scene'
    print(json.dumps(check(json.loads((scene/'world.json').read_bytes()),scene),indent=2))
