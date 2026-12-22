"""Blender CLI. Check the animated tunic against the hose on the source rig."""
import json
from pathlib import Path
import sys

import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Quaternion
import numpy as np


def layer(data,ranges):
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
    mask=(faces.max(1)>.21)&(faces.min(1)<.89)
    ix,tri=np.unique(f[mask],return_inverse=True)
    tri=tri.reshape(-1,3).tolist()
    v,b,w=v[ix],b[ix],w[ix]
    def deform(r,t):
        p=np.einsum('nki,nk->ni',np.einsum('nkij,nj->nki',r[b],v)+t[b],w)
        return BVHTree.FromPolygons(p.tolist(),tri,all_triangles=True)
    return deform


def verify(folder):
    info=json.loads((folder/'body.json').read_text('utf8'))
    with np.load(folder/'body.npz') as file:
        data={k:file[k] for k in file.files}
    named=info['sections']
    tunic=layer(data,named['tunic']+named['hem'])
    hose=layer(data,named['hose'])
    motion=[(t['name'],i) for t in info['tracks'] for i in range(t['count'])]
    collisions=[]
    for key,sample in zip(motion,data['poses']):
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
    if collisions:
        raise ValueError(f'Tunic intersects hose in {len(collisions)} poses. First contacts {collisions[:8]}')
    print(f'PASS tunic and hose have no triangle intersections in {len(motion)} source poses')


if __name__=='__main__':
    if not bpy.app.background:
        raise RuntimeError('Use Blender in background mode')
    verify(Path(sys.argv[sys.argv.index('--')+1]))
