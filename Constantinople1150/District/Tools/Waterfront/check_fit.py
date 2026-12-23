"""Validate the dressed source motion, independently of the Unreal driver."""
from argparse import ArgumentParser
from itertools import product
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

from fitting_poses import samples


AXES=np.array(list(product((-1.,0.,1.),repeat=3)))[:13]
AXES/=np.linalg.norm(AXES,axis=1,keepdims=True)


def close(a,fa,b,fb,d=8.):
    """Conservative near-contact screen in millimetres. Keep whole faces."""
    if np.any(np.maximum(a.min(0)-b.max(0),b.min(0)-a.max(0))>d):
        return False
    def crop(v,f,other):
        tri=v[f]
        keep=((tri.min(1)<=other.max(0)+d)&(tri.max(1)>=other.min(0)-d)).all(1)
        return tri[keep].reshape(-1,3)@AXES.T
    A,B=crop(a,fa,b),crop(b,fb,a)
    return bool(len(A) and len(B) and np.all(A.min(0)<=B.max(0)+d) and np.all(B.min(0)<=A.max(0)+d))


def piece(data,ranges):
    xyz=[]
    bones=[]
    weights=[]
    faces=[]
    offset=0
    for mat,lo,hi,start,end in ranges:
        xyz.append(data[mat+'_v'][lo:hi]*1000.)
        bones.append(data[mat+'_bones'][lo:hi])
        weights.append(data[mat+'_weights'][lo:hi]/255.)
        f=data[mat+'_f'][start:end]
        if f.min()<lo or f.max()>=hi:
            raise ValueError(f'Bad range for {mat}, {lo}:{hi}')
        faces.append(f-lo+offset)
        offset+=hi-lo
    v,b,w,f=map(np.concatenate,(xyz,bones,weights,faces))
    np.testing.assert_allclose(w.sum(1),1.)
    if not np.isfinite(v).all():
        raise ValueError('Non-finite mesh coordinates')
    def deform(R,T):
        points=np.einsum('nkij,nj->nki',R[b],v)+T[b]
        return np.einsum('nki,nk->ni',points,w)
    return deform,f


def pose(sample,data):
    r=Rotation.from_quat(sample[:,:4]).as_matrix()
    p=sample[:,4:].astype(float)*10.
    for i,parent in enumerate(data['parents']):
        if parent>=0:
            p[i]=r[parent]@p[i]+p[parent]
            r[i]=r[parent]@r[i]
    return r,p-np.einsum('nij,nj->ni',r,data['heads']*1000.)


def check(work,extra=None):
    meta=json.loads((work/'body.json').read_text('utf8'))
    with np.load(work/'body.npz') as archive:
        data={k:archive[k] for k in archive.files}
    fit=meta['sections']
    hands={}
    for side,g in [('+X',1),('-X',-1)]:
        indices=np.flatnonzero(g*data['Hands_v'][:,0]>0)
        match=(g*data['Hands_v'][data['Hands_f'],0]>0).all(1)
        f=data['Hands_f'][match]
        hand={k:data[k][indices] for k in ('Hands_v','Hands_bones','Hands_weights')}
        hand['Hands_f']=np.searchsorted(indices,f)
        hands[side]=piece(hand,[('Hands',0,len(indices),0,len(f))])
    if sum(len(f) for _,f in hands.values())!=len(data['Hands_f']):
        raise ValueError('The two hands are joined')
    if np.count_nonzero(data['Hands_nails'])!=92:
        raise ValueError('Unexpected number of mapped nail faces')
    bag=piece(data,fit['purse']+fit.get('keeper',[])+fit['bag seams'])
    belt=piece(data,fit['girdle']+fit['buckle']+fit['punch'])
    shoes=piece(data,fit['shoes']+fit['sole'])
    pose_names,poses,label=samples(meta,data,extra)
    candidates=[]
    contacts=[]
    nearest={}
    tests=0
    for sample,frame in zip(poses,pose_names):
        rt=pose(sample,data)
        # Running includes flight. A planted sole is only required on the
        # original studio tracks, where at least one foot supports the body.
        if not extra:
            contacts.append(float(shoes[0](*rt)[:,2].min()))
        gear=[(name,fn(*rt),f) for name,(fn,f) in [('purse',bag),('belt',belt)]]
        for side,(fn,fa) in hands.items():
            a=fn(*rt)
            tree=cKDTree(a)
            for name,b,fb in gear:
                tests+=1
                key=side+' '+name
                lower=max(np.maximum(a.min(0)-b.max(0),b.min(0)-a.max(0)))
                if key not in nearest or nearest[key][0]>lower:
                    distance=float(tree.query(b)[0].min())
                    nearest[key]=min(nearest.get(key,(np.inf,None)),(distance,frame))
                if close(a,fa,b,fb):
                    candidates.append((frame,key))
    # Keep the negative control independent of the actual clearance.
    if not close(a,fa,b+(a[fa[0,0]]-b[fb[0,0]]),fb):
        raise AssertionError('Artificial hand contact went undetected')
    if contacts and (not np.isfinite(contacts).all() or max(map(abs,contacts))>2.5):
        raise ValueError('A weighted sole moved over 2.5 mm from the floor')
    if candidates:
        raise ValueError(f'Review possible gear contacts within 8 mm: {candidates[:8]}')
    if contacts:
        print(f'PASS {len(contacts)} source poses, lowest sole from {min(contacts):.2f} to {max(contacts):.2f} mm')
    print(f'PASS {label}, {tests} hand and equipment pairs cleared 8 mm screen, artificial contact detected')
    for label,(distance,frame) in nearest.items():
        print(f'{label} closest vertices {distance:.2f} mm at {frame[0]} sample {frame[1]}')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('inputs',type=Path,help='Checks/Waterfront or a study Inputs directory')
    p.add_argument('--motion',type=Path,help='Check hand clearance on fitted or captured poses')
    opts=p.parse_args()
    check(opts.inputs,opts.motion)
