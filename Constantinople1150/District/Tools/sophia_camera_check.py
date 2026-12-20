"""Compare packaged shoulder-camera samples with the visible church meshes.

Pass the Saved/DistrictReview directory produced by PackagedTest -Shoulder
-CheckCrowd. Use a bake of the same revision. A sweep hit in Unreal just
shortens the camera arm. Here an obstruction means that a rendered wall
or fitting lies across the near plane or between it and the visitor.
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

import sight
import stonework as sw


def camera_rays(records,aspect,near):
    def values(*keys):
        return np.array([[float(row[key]) for key in keys] for row in records])

    eye=values('eyeX','eyeY','eyeZ')
    walker=values('walkerX','walkerY','walkerZ')
    yaw,pitch,fov=np.radians(values('yaw','pitch','hfov')).T
    assert np.isfinite([eye,walker]).all() and np.isfinite([yaw,pitch,fov]).all()
    assert np.all((fov>0.)&(fov<np.pi))
    # The Unreal camera has +X forward, +Y right and a horizontal FOV.
    forward=np.column_stack((np.cos(yaw)*np.cos(pitch),np.sin(yaw)*np.cos(pitch),np.sin(pitch)))
    right=np.column_stack((-np.sin(yaw),np.cos(yaw),np.zeros_like(yaw)))
    up=np.cross(forward,right)
    u,v=np.mgrid[-1.:1.:9j,-1.:1.:7j].reshape(2,-1)
    plane=u[None,:,None]*right[:,None,:]+v[None,:,None]/aspect*up[:,None,:]
    face=eye[:,None,:]+near*(forward[:,None,:]+np.tan(fov*.5)[:,None,None]*plane)
    # Walker positions refer to the capsule centre. Aim inside the upper
    # torso to avoid counting the ground under the visitor as an obstruction.
    return eye,walker+[0.,0.,.438],face


def check(scene,records,aspect,near):
    eye,torso,face=camera_rays(records,aspect,near)
    for part,start in [('lens',eye),('shoulder',torso)]:
        origin=start[:,None,:]
        delta=face-origin
        length=np.linalg.norm(delta,axis=2)
        assert np.all(length>0.)
        d,index=scene.cast(origin,delta/length[:,:,None])
        bad=d<length
        if bad.any():
            i,j=np.argwhere(bad)[0]
            pos=start[i]+delta[i,j]*(d[i,j]/length[i,j])
            name=scene.names[index[i,j]]
            raise AssertionError((part,records[i]['t'],records[i]['stop'],name,
                                  pos.round(4).tolist(),int(bad.sum())))
    return len(eye),2*face.shape[0]*face.shape[1]


def review(root,key,world,folder,first_hill,near):
    path=root/key
    report=(path/'result.txt').read_text('utf8').splitlines()
    info=dict(line.split('=',1) for line in report if '=' in line)
    assert info['passed']=='1' and info['thirdPerson']=='1' and int(info['chaseFrames'])>0,key
    assert int(info.get('firstHill','0'))==int(first_hill),key
    poses=json.loads((root/(key+'.json')).read_bytes())['stops']
    assert len(poses)==int(info['stops']) and poses
    # The sentinel row represents the camera even in an empty court.
    with (path/'crowd.csv').open(encoding='utf-8-sig',newline='') as src:
        trace=[r for r in csv.DictReader(src) if r['visit']=='-1']
    assert [r['stop'] for r in trace if r['stop']]==[s[0] for s in poses],key
    # Ignore launch and initial loading. Do include the first marked stop.
    rows=trace[next(i for i,r in enumerate(trace) if r['stop']):]
    assert all(r['flight']=='0' for r in rows)
    loc=np.array([[float(r[p+c]) for c in 'XYZ'] for r in rows for p in ('eye','walker')])
    bounds=(loc.min(0)-1.,loc.max(0)+1.)
    scene=sight.Probe(bounds=bounds,manifest=world,folder=folder)
    views,rays=check(scene,rows,float(info['width'])/float(info['height']),near)
    print(key,views,'camera samples,',rays,'clear rays')


def main():
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('review',type=Path)
    args.add_argument('--campaign',action='store_true')
    args.add_argument('--routes',nargs='+',choices=('Through','EastPorches','Thresholds','Font','Arcades','Ambo',
                               'Bay','PierVaults','Returns','HallVaults','NaveStart'),
                      default=('Through','EastPorches','Thresholds'))
    params=args.parse_args()
    source=Path(__file__).resolve().parents[1]/'Config'/'DefaultEngine.ini'
    near,=[float(line.split('=')[1])*.01 for line in source.read_text('utf8').splitlines()
           if line.startswith('NearClipPlane=')]
    assert 0.<near<=.1
    folder=sw.OUT/'Campaign'/'Scene' if params.campaign else sw.DATA
    world=json.loads((folder/'world.json').read_bytes())
    for key in params.routes:
        review(params.review,key,world,folder,params.campaign,near)


if __name__=='__main__':main()
