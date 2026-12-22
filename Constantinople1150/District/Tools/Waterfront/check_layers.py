"""Blender CLI. Check the animated tunic against the hose in authored or captured poses."""
import argparse
import json
from pathlib import Path
import sys

import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Quaternion
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from fitting_poses import samples


def layer(data,ranges,zmin,zmax):
    vertices=[]
    bones=[]
    weights=[]
    triangles=[]
    offset=0
    for key,lo,hi,start,end in ranges:
        vertices.append(data[key+'_v'][lo:hi])
        bones.append(data[key+'_bones'][lo:hi])
        weights.append(data[key+'_weights'][lo:hi]/255.)
        triangles.append(data[key+'_f'][start:end]-lo+offset)
        offset+=hi-lo
    v,b,w,f=map(np.concatenate,(vertices,bones,weights,triangles))
    # Cull sections far from the hem before deforming the vertices.
    faces=v[f][:,:,2]
    mask=(faces.max(1)>zmin)&(faces.min(1)<zmax)
    ix,tri=np.unique(f[mask],return_inverse=True)
    tri=tri.reshape(-1,f.shape[1]).tolist()
    v,b,w=v[ix],b[ix],w[ix]
    def deform(r,t):
        p=np.einsum('nki,nk->ni',np.einsum('nkij,nj->nki',r[b],v)+t[b],w)
        return BVHTree.FromPolygons(p.tolist(),tri,all_triangles=f.shape[1]==3)
    return deform


def verify(folder,extra=None):
    info=json.loads((folder/'body.json').read_text('utf8'))
    with np.load(folder/'body.npz') as file:
        data={k:file[k] for k in file.files}
    named=info['sections']
    tunic=layer(data,named['tunic']+named['hem'],.21,.89)
    hose=layer(data,named['hose'],.21,.89)
    hip=layer(data,named['tunic'],.78,1.04)
    purse=layer(data,named['purse']+named['bag seams'],.78,1.04)
    # Hands are quads. Include the leather loop in the hand check only,
    # since it intentionally wraps around the belt at the tunic surface.
    hand=layer(data,[('Hands',0,len(data['Hands_v']),0,len(data['Hands_f']))],-2.,3.)
    gear=layer(data,named['girdle']+named['buckle']+named['punch']+
               named['purse']+named['bag seams']+named['keeper'],0.,3.)
    motion,poses,label=samples(info,data,extra)
    collisions=[]
    caught=[]
    snagged=[]
    for n,(key,sample) in enumerate(zip(motion,poses)):
        if n and n%240==0:
            print(label,n,'tested, hose',len(collisions),'purse',len(caught),'hand',len(snagged),flush=True)
        r=np.array([Quaternion(q).to_matrix()[:] for q in sample[:,[3,0,1,2]]])
        p=sample[:,4:].astype(float)*.01
        for i,parent in enumerate(data['parents']):
            if parent>=0:
                p[i]=r[parent]@p[i]+p[parent]
                r[i]=r[parent]@r[i]
        t=p-np.einsum('nij,nj->ni',r,data['heads'])
        pairs=tunic(r,t).overlap(hose(r,t))
        if pairs:
            collisions.append((key,len(pairs),pairs[0]))
        bags=hip(r,t).overlap(purse(r,t))
        if bags:
            caught.append((key,len(bags),bags[0]))
        fingers=hand(r,t).overlap(gear(r,t))
        if fingers:
            snagged.append((key,len(fingers),fingers[0]))
    if caught or collisions or snagged:
        raise ValueError(f'{label} of {len(motion)} poses, hose {len(collisions)}, purse {len(caught)}. '
                         f'Hand and gear {len(snagged)}. First contacts {collisions[:3]} {caught[:3]} {snagged[:3]}')
    print(f'PASS hose and purse clear tunic and hands clear gear in {len(motion)} {label} poses')


if __name__=='__main__':
    if not bpy.app.background:
        raise RuntimeError('Use Blender in background mode')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--motion',type=Path,help='Pose file prepared by street_motion.py')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    verify(args.folder,args.motion)
