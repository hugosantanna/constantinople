"""Measure the serialized terrain, not only the mathematical surface.

Run after bake. --study reads just the new background pieces from the
isolated StudyBlock and the unmodified neighbours from the last bake.
"""
from pathlib import Path
import sys, struct
import numpy as np
import stonework as sw
import district_land as land
from sight import rtcore_scene, TriangleMesh

def mesh(name,study):
    root=sw.OUT/'StudyBlock'/'Scene' if study and name in ('Peninsula','SouthSea') else sw.DATA
    with (root/(name+'.regia')).open('rb') as f:
        magic,nv,nf,nm=struct.unpack('<4i',f.read(16))
        assert magic==115023 and nv>0 and nf>0
        v=np.fromfile(f,sw.VERTEX,nv)
        t=np.fromfile(f,'<i4',nf*4).reshape((-1,4))
    return v,t

def seam(first,second,axis,value,lo,hi,study):
    curves=[]
    other=1-axis
    for name in (first,second):
        v,_=mesh(name,study)
        p=v['pos']
        a=p[(p[:,axis]==value)&(p[:,other]>=lo)&(p[:,other]<=hi)]
        assert len(a)>1,(name,value)
        order=a[:,other].argsort()
        curves.append((a[order,other],a[order,2]))
    # Ignore underwater culling on either triangulation. Probe both sets
    # of vertices, including intermediate points on the denser side.
    worst=0.
    for (x,h),(u,k) in (curves,curves[::-1]):
        sample=(x>=u[0])&(x<=u[-1])&(h>=land.SEA-.05)
        assert sample.any(),(first,second)
        worst=max(worst,float(abs(h[sample]-np.interp(x[sample],u,k)).max()))
    print(first,second,'edge mismatch',round(worst,5),'m')
    assert worst<.002

def audit(study=False):
    seam('Peninsula','Slopes',0,72.,-306.,6248.,study)
    seam('Peninsula','Sykai',1,-306.,-4918.,72.,study)
    seam('SouthSea','Propontis',0,287.,96.,13632.,study)
    seam('SouthSea','GoldenHorn',1,96.,-6144.,287.,study)
    engine=rtcore_scene.EmbreeScene()
    keep=[]
    for name in ('Peninsula','BaseGround','Slopes','Sykai'):
        v,t=mesh(name,study)
        keep.append(TriangleMesh(engine,np.ascontiguousarray(v['pos'],'f'),
            np.ascontiguousarray(t[:,:3],'i')))
    rng=np.random.default_rng(1150144)
    a=rng.uniform([-4889.,-305.],[71.99,4930.],(35000,2))
    b=rng.uniform([-366.,-250.],[464.,916.],(25000,2))
    c=rng.uniform([-4917.,-3449.],[71.,-306.],(27000,2))
    xy=np.vstack((a,b,c))
    xy=xy[land.dry(*xy.T,.1)]
    assert len(xy)>20000
    o=np.column_stack((xy,np.full(len(xy),128.))).astype('f')
    d=np.tile([0.,0.,-1.],(len(xy),1)).astype('f')
    hit=engine.run(o,d,output=True)
    assert (hit['geomID']>=0).all()
    err=abs((128.-hit['tfar'])-land.ground_z(*o[:,:2].T))
    print(len(xy),'dry vertical probes, max discrepancy',round(float(err.max()),5),'m')
    assert err.max()<.005,xy[err.argmax()]
    assert not land.dry(-80.,1350.) and not land.dry(-5001.,-90.)
    assert np.all(np.diff(land.ground_z(-183.,np.array([562.,625.,685.])))<0.)
    print('Peninsula and south sea checks passed')

if __name__=='__main__':
    audit('--study' in sys.argv)
