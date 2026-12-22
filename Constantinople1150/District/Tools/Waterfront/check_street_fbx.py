"""Blender CLI. Verify the full joint trajectories after reading the exported FBXs."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import bpy
from mathutils import Quaternion
import numpy as np


def joints(poses,parents):
    rotations=np.array([Quaternion(q).to_matrix()[:] for q in poses[:,[3,0,1,2]]])
    points=poses[:,4:].astype(float)*.01
    for i,parent in enumerate(parents):
        if parent>=0:
            points[i]=rotations[parent]@points[i]+points[parent]
            rotations[i]=rotations[parent]@rotations[i]
    return points


def check(folder):
    if not bpy.app.background or bpy.data.filepath:
        raise RuntimeError('Start a fresh background Blender without a file')
    root=folder.parent
    meta=json.loads((folder/'motion.json').read_text('utf8'))
    body=json.loads((root/'Inputs/body.json').read_text('utf8'))
    with np.load(root/'Inputs/body.npz') as arrays:
        parents=arrays['parents']
    path=root/'Inputs/street.npz'
    if hashlib.sha256(path.read_bytes()).hexdigest()!=meta['street']:
        raise ValueError('Wrong fitted motion file')
    with np.load(path) as data:
        tracks={name:data[key] for name,key in [('StreetIdle','Idle'),('StreetWalk','Walk'),
                                              ('StreetJog','Pace50'),('StreetRun','Run')]}
    names=body['bones']
    keep=[i for i,n in enumerate(names) if not n.startswith(('globe_','lid_'))]
    if set(meta['ranges'])!=set(tracks) or len(names)!=65:
        raise ValueError('Expected all four fitted loops on the resident skeleton')
    for name,(start,end) in meta['ranges'].items():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene=bpy.context.scene
        scene.render.fps=meta['fps']
        src=folder/(name+'.fbx')
        if hashlib.sha256(src.read_bytes()).hexdigest()!=meta['sha256'][src.name]:
            raise ValueError('Changed FBX '+src.name)
        bpy.ops.wm.fbx_import(filepath=str(src))
        arm,=[obj for obj in scene.objects if obj.type=='ARMATURE']
        if set(names)!=set(arm.pose.bones.keys()):
            raise ValueError('Joint names changed in '+name)
        first,last=arm.animation_data.action.frame_range
        count=end+1-start
        if abs(last-first-count)>.001:
            raise ValueError('Wrong loop length '+name)
        worst=0.
        keys=tracks[name]
        for tick in range(count+1):
            f=first+tick
            scene.frame_set(int(f),subframe=f-int(f))
            pts=np.array([(arm.matrix_world@arm.pose.bones[n].matrix).translation[:] for n in names])
            t=tick*len(keys)/count
            i=int(t)
            a=keys[i%len(keys)].astype(float)
            b=keys[(i+1)%len(keys)].astype(float)
            b[np.sum(a[:,:4]*b[:,:4],axis=1)<0,:4]*=-1.
            q=a+(t-i)*(b-a)
            q[:,:4]/=np.linalg.norm(q[:,:4],axis=1,keepdims=True)
            ref=joints(q,parents)
            error=np.linalg.norm(pts[keep]-ref[keep],axis=1)*1000.
            if not np.isfinite(error).all() or error.max()>.25:
                raise ValueError((name,tick,names[keep[error.argmax()]],error.max()))
            worst=max(worst,float(error.max()))
        print(f'PASS {name} {count+1} frames, maximum joint difference {worst:.5f} mm')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    check(p.parse_args(sys.argv[sys.argv.index('--')+1:]).folder)
