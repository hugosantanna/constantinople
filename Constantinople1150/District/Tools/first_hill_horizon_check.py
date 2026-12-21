"""Check the actual First Hill surface after campaign.py, before import."""
from collections import Counter
import json
from math import ceil,dist

import numpy as np

import first_hill_horizon as horizon
from campaign_area import RIM
from campaign_mesh import SEA_RIM, WATER, planes, load
from shore_plan import SEA
from sight import rtcore_scene,TriangleMesh
import stonework as sw


class Survey:
    def __init__(self,folder,keys):
        self.engine=rtcore_scene.EmbreeScene()
        self.parts=[]
        for key in keys:
            v,f=load(folder/(key+'.regia'))
            self.parts.append(TriangleMesh(self.engine,np.ascontiguousarray(v['pos'],'f'),
                                           np.ascontiguousarray(f[:,:3],'i')))

    def height(self,xy):
        start=np.column_stack((xy,np.full(len(xy),252.))).astype('f')
        rays=np.tile([0.,0.,-1.],(len(xy),1)).astype('f')
        hits=self.engine.run(start,rays,output=True)
        return np.where(hits['geomID']>=0,252.-hits['tfar'],SEA-100.)


def strips(rim,spacing):
    for (a,b,_),u,v in zip(planes(rim),rim,rim[1:]+rim[:1]):
        centre=np.linspace(u,v,ceil(dist(u,v)/spacing))[2:-2]
        normal=np.array([a,b])
        yield centre,normal


def terrain(core,folder):
    inner=Survey(core,['FH_'+name for name in horizon.LAND])
    outer=Survey(folder,[horizon.PREFIX+name for name in horizon.LAND])
    worst=0.
    eyes=0
    dry=0
    for points,normal in strips(RIM,.1):
        # Probe 6 mm either side, including the campaign-only shoreline.
        inside=inner.height(points+.006*normal)
        outside=outer.height(points-.006*normal)
        dry+=int(np.count_nonzero(inside>SEA))
        eyes+=len(inside)
        error=np.abs(np.maximum(inside,SEA)-np.maximum(outside,SEA))
        worst=max(worst,float(error.max()))
        assert error.max()<.02,(points[error.argmax()],error.max())
        assert np.all(outer.height(points+.006*normal)<=SEA),'land overlaps playable ground'
    assert dry>8000,'expected a substantial land edge'
    return outer,dict(edges=len(RIM),pairs=eyes,dry=dry,errorMetres=round(worst,6))


def water(core,folder):
    inner=Survey(core,['FH_'+key for key in sorted(WATER)])
    outer=Survey(folder,[horizon.PREFIX+'Sea'])
    pairs=0
    for p,n in strips(SEA_RIM,.75):
        assert abs(inner.height(p+.031*n)-SEA).max()<.002
        assert abs(outer.height(p-.031*n)-SEA).max()<.002
        assert np.all(outer.height(p+.031*n)<SEA-1.),'ocean overlaps the strait'
        pairs+=len(p)
    theta=np.arange(1440)*np.pi/720.
    lines=np.stack([np.cos(theta),np.sin(theta)],axis=-1)
    remote=np.vstack([observer+length*lines for observer in ((0.,0.),(462.,-394.),(51.,745.),(-214.,551.))
                      for length in (6240.,11000.,17000.,23000.,24800.)])
    assert abs(outer.height(remote)-SEA).max()<.002,'hole in distant water'
    return dict(edgePairs=pairs,horizons=len(remote),reachMetres=24800)


def placement(world,ground):
    samples=[]
    groups=Counter()
    for key,x,y,z,angle,sx,sy,sz,limit,static,tag in world['actors']:
        if not key.startswith(horizon.PREFIX):
            continue
        meta=world['meshes'][key]
        assert static and not tag and not meta['proxy'] and not meta['collision'],key
        groups[key]+=1
        if key.startswith(horizon.PREFIX+'Roof') or key.startswith(horizon.PREFIX+'Tree'):
            lo,hi=np.array(meta['bbox'])
            rx,ry=np.maximum(abs(lo),abs(hi))[:2]*[sx,sy]
            assert horizon.fit(x,y,angle,rx,ry),(key,x,y)
            if key.startswith(horizon.PREFIX+'Roof'):
                samples.append((x,y,z+lo[2]*sz,z+hi[2]*sz))
        if not key.startswith(horizon.PREFIX+'Roof2'):
            assert not meta['cast'],key
        assert not meta['df'],key
    assert groups[horizon.PREFIX+'Kastellion']==1
    assert len(samples)>1000 and len(groups)<100
    q=np.asarray(samples)
    ground_z=ground.height(q[:,:2])
    good=(q[:,2]<=ground_z)&(ground_z<q[:,3])&(ground_z>SEA)
    assert good.all(),q[~good][:5]
    return dict(meshes=len(groups),placements=groups.total(),roofs=len(samples),
                uniqueTriangles=sum(world['meshes'][k]['triangles'] for k in groups))


def check():
    folder=sw.OUT/'Campaign'/'Scene'
    world=json.loads((folder/'world.json').read_bytes())
    ground,land=terrain(folder,folder)
    print(json.dumps(dict(terrain=land,water=water(folder,folder),
                          placement=placement(world,ground)),indent=1))


if __name__=='__main__':
    check()
