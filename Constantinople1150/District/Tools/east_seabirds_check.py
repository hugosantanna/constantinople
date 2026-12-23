"""CPU checks of the authored gull geometry and native control points.

Run directly for an isolated temporary bake or pass --scene to inspect an
assembled First Hill world. Navigation, visibility and motion in Unreal
still need the game check in Docs/EastSeabirds.md.
"""
import argparse
import ast
import json
from pathlib import Path
import re
import struct
from tempfile import TemporaryDirectory

import numpy as np

from boukoleon_ships_routes import LAUNCH, NET
import east_seabirds as gulls
from marmara_site import SEA, local
import stonework as sw


def read_paths():
    source = (sw.ROOT/'Source/Regia/EastSeabirds.cpp').read_text('utf8')
    controls = {}
    for key,body in re.findall(r'constexpr FPoint (\w+)\[\]=\{(.*?)\};',source,re.S):
        rows = ast.literal_eval('['+body.replace('{','(').replace('}',')')+']')
        controls[key] = np.array(rows,float)
    paths = [(key,*ast.literal_eval(parameters)) for key,parameters in
             re.findall(r'\{(\w+),UE_ARRAY_COUNT\(\1\),([^}]+)\}',source)]
    assert len(paths)==4
    return controls,paths


def ease(a,b,x):
    t = np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)


def route(controls,path,t):
    # Independent numerical sampling of the native uniform cubic spline.
    name,step,start,scale,dusk = path
    path = controls[name]
    laps = t/step+start
    u = laps%len(path)
    k = u.astype(int)
    a = (u-k)[:,None]
    b = 1.-a
    landing = (name=='Fishing') & (laps%(3*len(path))<len(path))

    def point(j):
        n = (k+j)%len(path)
        if name!='Fishing':
            return path[n]
        return np.where(landing[:,None],controls['Pile'][n],path[n])

    p = (point(-1)*b**3+point(0)*(4-6*a*a+3*a**3)+
         point(1)*(4-6*b*b+3*b**3)+point(2)*a**3)/6.
    strength = np.where(landing,ease(1.,2.83,np.abs(u-4.5)-.5),1.)
    phase = start*3.4
    gust = np.column_stack((1.79*np.sin(.211*t+phase),1.47*np.cos(.302*t-phase),
                            .61*np.sin(.427*t+phase)))
    return p+gust*strength[:,None]


def routes():
    curves,paths = read_paths()
    t = np.arange(0.,1800.,1./40)
    previous = []
    distances = []
    for i,path in enumerate(paths):
        p = route(curves,path,t)
        x,y,z = p.T
        speed = np.linalg.norm(np.diff(p,axis=0),axis=1)*40.
        assert np.isfinite(p).all() and speed.max()<15.,path
        assert y.min()>12. and y.max()<92.,path
        assert not np.any((abs(x-LAUNCH[0])<8.) & (abs(y-LAUNCH[1])<4.) & (z<10.))
        assert not np.any((abs(x-NET[0])<8.) & (abs(y-NET[1])<5.) & (z<3.8))
        assert not np.any((z<4.3) & (x>-17.)), 'oar traffic'
        assert not np.any((abs(abs(x)-20.6)<4.) & (abs(y-60.85)<4.) & (z<7.))
        if i<2:
            sound = ((-1.65,19.96,9.69),(-63.16,23.45,8.))[i]
            assert np.linalg.norm(p[:1200]-sound,axis=1).min()<8.
        if path[0]=='Fishing':
            contact = (t>5.) & (t<6.5)
            np.testing.assert_allclose(p[contact]-[-80.44,37.,1.785],0.,atol=1e-8)
            assert np.count_nonzero(z<1.80)<len(t)*.06
        distances.extend(np.linalg.norm(p-q,axis=1).min() for q in previous)
        previous.append(p)
    assert min(distances)>1.8
    print('Sampled four routes for 1,800 s at 40 Hz. Minimum centre separation %.2f m.'%min(distances))


def mesh(path):
    with path.open('rb') as source:
        magic,nv,nf,nm = struct.unpack('<4i',source.read(16))
        assert magic==115023
        v = np.fromfile(source,sw.VERTEX,nv)
        f = np.fromfile(source,'<i4',nf*4).reshape(-1,4)
    return v,f


def geometry(folder,city):
    tagged = [r for r in city['actors'] if r[-1].startswith('MarmaraGull')]
    assert len(tagged)==24 and len({r[-1] for r in tagged})==24
    assert city['materials'][gulls.PLUME]['groveMask']
    count = 0
    for j,part in enumerate(gulls.PARTS):
        name = 'FH_MarmaraGull'+part
        record = city['meshes'][name]
        assert record['materials']==[gulls.PLUME]
        assert not any(record[k] for k in ('nanite','df','cast','collision','proxy'))
        for i in range(4):
            row = next(r for r in tagged if r[-1]==f'MarmaraGull{i}X{j}')
            assert row[0]==name and row[8]>=132. and not row[9]
        v,f = mesh(folder/(name+'.regia'))
        count += len(f)
        p = v['pos'][f[:,:3]]
        normals = v['normal'][f[:,:3]].mean(1)
        area = np.cross(p[:,2]-p[:,0],p[:,1]-p[:,0])
        assert np.all((area*normals).sum(1)>0.),name
        if part=='Feet':
            a = np.radians(93.)
            sole = np.sin(a)*v['pos'][:,0]+np.cos(a)*v['pos'][:,2]-.022
            assert abs(1.785+sole.min()-1.61)<.0001
    assert count<=1100
    print('Verified 24 movable pieces and %d unique triangles.'%count)
    if 'FH_BoukoleonLanding' in city['meshes']:
        v,_ = mesh(folder/'FH_BoukoleonLanding.regia')
        x,y = local(*v['pos'][:,:2].T)
        at = np.hypot(x+80.44,y-37.)<.14
        assert abs(v['pos'][at,2].max()-SEA-1.61)<.001
        print('Western pile top agrees with the deployed feet.')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scene',type=Path)
    scene = parser.parse_args().scene
    routes()
    if scene:
        geometry(scene,json.loads((scene/'world.json').read_bytes()))
    else:
        with TemporaryDirectory(prefix='EastGulls-') as scratch:
            sw.DATA = Path(scratch)
            city = dict(materials={},meshes=sw.mesh_records,actors=sw.chunks)
            gulls.build(city)
            geometry(sw.DATA,city)
