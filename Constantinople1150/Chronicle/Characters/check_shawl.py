"""Check an exported shawl against the actual moving sleeves, tunic and hands."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

from charge_check import require, skinned
from check import File, OUTPUT
from contact import Surface


def panels(tris):
    """Identify disconnected sewn panels after the glTF material merge."""
    links = tris[:,[1,2,0]].ravel()
    mesh = coo_matrix((np.ones(len(links)),(tris.ravel(),links)))
    count,labels = connected_components(mesh,directed=False)
    return [tris[labels[tris[:,0]]==i] for i in range(count)]


def part(attr,tris):
    used,local = np.unique(tris,return_inverse=True)
    faces = local.reshape(-1,3)
    edges = np.column_stack((faces.ravel(),faces[:,[1,2,0]].ravel()))
    edges = np.unique(np.sort(edges,axis=1),axis=0)
    return attr,used,faces,edges


def intersections(scene,v,edges):
    """Trace just the finite segment of each edge against the other garment."""
    p = v[edges[:,0]].astype('f')
    d = (v[edges[:,1]]-v[edges[:,0]]).astype('f')
    hit = scene.scene.run(p,d,output=True)
    return np.count_nonzero((hit['geomID']>=0)&(hit['tfar']<=1.))


def assess(actor,full):
    rest = actor.transforms()[0]
    shawl,body = [],[]
    for node,attr,tris in actor.meshes():
        view,finish = (node['extras'][key] for key in ('view','finish'))
        if view=='head' and finish=='Homespun':
            # The shoulder wrap is the final sheet, below the existing hood.
            cloth = panels(tris)[-1]
            p = attr['POSITION'][np.unique(cloth)]
            seam = len(p)-len(np.unique(p,axis=0))
            require(seam>=12,'Expected a closed shawl with a UV seam up the back')
            shawl.append(part(attr,cloth))
        if view=='head' and finish=='Brocade':
            shawl.append(part(attr,panels(tris)[-1]))
        if view in ('arms','body') and finish=='Homespun':
            body.append(part(attr,tris))
        if view=='arms' and finish.startswith('Portrait'):
            body.insert(0,part(attr,tris))
    require(len(shawl)==2 and len(body)==3,'Missing cloth, binding, sleeve or hand')
    count,closest = 0,np.inf
    for name,meta in actor.meta.items():
        if full:
            xyz,rot = actor.transforms(name,midpoints=True)
        else:
            times = np.linspace(0.,meta['seconds'],7)
            xyz,rot = actor.transforms(name,sample_times=times)
        for i,(x,r) in enumerate(zip(xyz,rot)):
            def pose(parts):
                return [(skinned(attr,rest,x,r,used),f,e) for attr,used,f,e in parts]
            outer,inner = pose(shawl),pose(body)
            for a,b in ((outer,inner),(inner,outer)):
                target = Surface((v,f) for v,f,e in b)
                hits = sum(intersections(target,v,e) for v,f,e in a)
                elapsed = meta['seconds']*i/(len(xyz)-1)
                require(not hits,f'{name} at {elapsed:.4f} s has {hits} shawl intersections')
            cloth = np.vstack([v for v,f,e in outer])
            hands = inner[0][0]
            dist,_ = cKDTree(cloth).query(hands)
            closest = min(closest,dist.min())
            require(closest>.01,f'{name} hands brushing the shoulder wrap')
            count += 1
        print(f'OK  {name} across {len(xyz)} poses')
    print(f'OK  {count} poses, nearest sampled skin vertex {1000*closest:.1f} mm away')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder',type=Path,default=OUTPUT)
    parser.add_argument('--all-frames',action='store_true',help='Include every key and midpoint')
    args = parser.parse_args()
    manifest = json.loads((args.folder/'manifest.json').read_text('utf8'))
    assess(File(args.folder,'irene',manifest['assets']['irene']),args.all_frames)
