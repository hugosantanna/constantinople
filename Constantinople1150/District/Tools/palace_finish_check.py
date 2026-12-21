"""Check four upper-palace maps and optionally their scene bindings."""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np

import palace_finishes as art
import stonework as sw


def _read(key,suffix):
    path=sw.TEXTURES/f'{key}_{suffix}.png'
    img=cv2.imread(str(path),cv2.IMREAD_UNCHANGED)
    n=art.PIXELS[key]
    assert img is not None and img.shape==(n,n,3) and img.dtype==np.uint8,path
    return img[:,:,::-1]


def _check_maps(key):
    col,normal,arm=[_read(key,c) for c in 'CNM']
    assert normal[:,:,2].min()>=127 and np.ptp(normal[:,:,0])>=25,key
    for block in np.array_split(normal,16):
        v=block.astype('f')/127.5-1.
        assert abs((v*v).sum(axis=2)-1.).max()<.019,key
    assert np.count_nonzero(col.max(axis=2)-col.min(axis=2)>20)>.2*col.shape[0]**2,key
    assert arm[:,:,0].min()>=40 and np.ptp(arm[:,:,1])>22,key
    metal=arm[:,:,2]
    if key=='DaphneLaurel':
        # Red thread has no interruptions or stray metallic highlights.
        mid=col.shape[0]//2
        assert np.min(col[mid,:,0].astype('i2')-col[mid,:,1])>60
        assert metal[mid].max()<10 and (metal>150).mean()>.22
    else:
        assert metal.max()==0,key
    for axis in (0,1):
        q=np.moveaxis(col,axis,0)
        edge=np.mean(abs(q[0].astype('i2')-q[-1]))
        near=np.mean(abs(q[0].astype('i2')-q[1]))+np.mean(abs(q[-1].astype('i2')-q[-2]))
        typical=np.mean(abs(q[::8].astype('i2')-q[1::8]))
        assert edge<max(3.*typical,1.3*near)+2.,(key,axis,edge,near,typical)


def check(scene=None):
    if not __debug__:
        raise RuntimeError('Use a Python interpreter with assertions enabled.')
    world={'materials':{}}
    before=dict(sw.surfaces)
    report=art.register(world)
    assert set(art.PAINTERS)==set(art.REPEAT)==set(world['materials'])
    assert report['textures']==12
    files=[sw.TEXTURES/(name+'_'+suffix+'.png') for name in art.REPEAT for suffix in 'CNM']
    mtimes=[path.stat().st_mtime_ns for path in files]
    assert art.register(world)==report and mtimes==[path.stat().st_mtime_ns for path in files]
    assert all(sw.surfaces[name] is desc for name,desc in before.items() if name not in art.REPEAT)
    for key,metres in art.REPEAT.items():
        assert sw.matfactors(key)==metres
        desc=world['materials'][key]
        for attr,suffix in zip(('colorMap','normalMap','armMap'),'CNM'):
            assert desc[attr]==key+'_'+suffix
        _check_maps(key)
        a=art.make(key,128,strip=29)
        b=art.make(key,128,strip=64)
        assert all(np.array_equal(u,v) for u,v in zip(a,b)),key
        print(key,metres,art.PIXELS[key],flush=True)
    if scene is not None:
        data=json.loads((scene/'world.json').read_bytes())
        for key,desc in world['materials'].items():
            assert data['materials'][key]==json.loads(json.dumps(desc)),key
            users=[k for k,v in data['meshes'].items() if key in v['materials']]
            assert users,key
            print(key,'meshes',len(users))
    print('Checked four finishes, repeats, physical channels, tile joins, strip joins and cache')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scene',type=Path,help='campaign Scene folder')
    check(parser.parse_args().scene)
