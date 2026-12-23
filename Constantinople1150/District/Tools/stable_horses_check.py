"""Test all four resident LODs and the animated silhouette in each stall."""
import json
import struct
import numpy as np
from scipy.spatial.transform import Rotation

import ensemble
import stonework as sw
from stable_horses import STALLS
from stable_motion import NAMES
from stable_sites import PALACE


def inspect_mesh(data,record):
    magic,bones,surfaces,lods=struct.unpack_from('<4i',data)
    assert (magic,bones,surfaces,lods)==(115071,len(NAMES),len(record['materials']),4)
    start=16
    bind=[]
    for j,label in enumerate(NAMES):
        name,parent,*p=struct.unpack_from('<32si3f',data,start)
        assert name.rstrip(b'\0').decode()==label and parent==(0 if j else -1)
        start+=48
        bind.append(p)
    hi=None
    counts=[]
    for level in range(lods):
        n,m=struct.unpack_from('<2i',data,start)
        start+=8
        v=np.frombuffer(data,dtype=ensemble.PERSON,count=n,offset=start)
        start+=v.nbytes
        f=np.frombuffer(data,dtype='<i4',count=4*m,offset=start).reshape((-1,4))
        start+=f.nbytes
        assert m>1000 and (not counts or m<counts[-1][1])
        assert 0<=f[:,:3].min() and f[:,:3].max()<n
        assert np.array_equal(np.unique(f[:,3]),np.arange(surfaces))
        assert (v['weights'].sum(axis=1)==255).all() and v['bones'].max()<bones
        p=v['corner']
        assert np.isfinite(p['uv']).all() and np.isfinite(p['pos']).all()
        a,b,c=p['pos'][f[:,:3]].transpose(1,0,2)
        norm=p['normal'][f[:,:3]].mean(1)
        assert (np.einsum('ij,ij->i',np.cross(c-a,b-a),norm)>0).all(),level
        assert -.006<p['pos'][:,2].min()<.006
        if level==0:
            hi=v
        counts.append([n,m])
    assert counts==record['lods'] and start==len(data)
    assert sw.digest(data+json.dumps(record['materials']).encode())==record['hash']
    return np.asarray(bind)*.01,hi


def sweep(coat,bind,v,poses):
    x,y,z,angle=STALLS[coat]
    c,s=sw.rot(1.,0.,angle)
    to_plot=np.array([[c,-s,0.],[-s,-c,0.],[0.,0.,1.]])
    assert np.allclose(np.linalg.norm(poses[:,:,:4],axis=2),1.)
    assert np.allclose(poses[:,0],(0.,0.,0.,1.,0.,0.,0.))
    # Compare the loop seam to a real frame step. A cut at the loop is
    # visible even on distant horses, especially at the tips of the ears.
    jumps=np.linalg.norm(np.diff(np.r_[poses,poses[:1]],axis=0),axis=2)
    assert (jumps[-1]<=jumps[:-1].max(0)*1.1+.0001).all()
    lo=np.array([np.inf]*3)
    hi=-lo
    base=v['corner']['pos']
    foot=base[:,2]<.10
    assert np.all(v['bones'][foot,0]==0) and np.all(v['weights'][foot,0]==255)
    assert (np.ptp(poses[:,1,4])>.95 and np.ptp(poses[:,8,1])>.05 and
            np.ptp(poses[:,6,0])>.1 and np.ptp(poses[:,5,0])>.1)
    # A linear skin is a convex combination. Transform an oriented local
    # bound per joint at every pose, using every vertex it influences.
    # This is deliberately conservative even at a shoulder or tail seam.
    for joint,b in enumerate(bind):
        mask=((v['bones']==joint)&(v['weights']>0)).any(axis=1)
        local=base[mask]-b
        limits=zip(local.min(0),local.max(0))
        bounds=np.array(np.meshgrid(*limits)).reshape(3,-1).T
        samples=poses[:,joint]
        turns=Rotation.from_quat(samples[:,:4]).as_matrix()
        placed=bounds@turns.transpose(0,2,1)+samples[:,None,4:]*.01
        xyz=placed@to_plot.T+[x,y,z]
        lo=np.minimum(lo,xyz.min((0,1)))
        hi=np.maximum(hi,xyz.max((0,1)))
    # The front rail and rear manger must remain outside the entire sweep.
    middle=1.95 if coat=='Bay' else 8.95
    gap=min(lo[1]-1.314,6.-hi[1],lo[0]-(middle-1.43),middle+1.43-hi[0])
    print(coat,len(poses),'keys, bounds',lo.round(3),hi.round(3),'clearance',round(gap,3))
    assert lo[2]>-.01 and hi[2]<2.31 and gap>.065


def check(world,scene):
    raw=(scene/world['motions']).read_bytes()
    marker,count,first=struct.unpack_from('<3i',raw)
    assert marker==115078 and count==len(world['people'])
    start=12
    measured=set()
    for i,r in enumerate(world['people'][:first]):
        name=r['key']
        n,stride=struct.unpack_from('<if',raw,start)
        start+=8
        assert n==r['bones'] and stride>0
        for j in range(6 if name=='Wayfarer' else 3):
            steps,duration=struct.unpack_from('<if',raw,start)
            start+=8
            if j==0 and name.startswith('FH_Stall'):
                coat=name[len('FH_Stall'):]
                assert coat in STALLS and coat not in measured
                assert i<world['riding']['model'] and 24*duration==steps<=1024
                measured.add(coat)
                bind,v=inspect_mesh((scene/(name+'.person')).read_bytes(),r)
                poses=np.frombuffer(raw,'<f4',7*steps*n,start).reshape(steps,n,7)
                sweep(coat,bind,v,poses)
                anchor,=[a for a in world['actors'] if a[-1]=='Stall'+coat]
                x,y,z,turn=STALLS[coat]
                assert np.allclose(anchor[1:5],(*PALACE.at(x,y,z),PALACE.yaw+turn),
                                   rtol=0.,atol=.00001)
                assert world['meshes'][anchor[0]]['proxy']
            start+=steps*n*28
    assert measured==set(STALLS)


if __name__=='__main__':
    scene=sw.OUT/'Campaign'/'Scene'
    check(json.loads((scene/'world.json').read_bytes()),scene)
