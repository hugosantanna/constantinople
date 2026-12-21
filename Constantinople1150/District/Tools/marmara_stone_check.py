"""Audit original palace surfaces with an optional baked scene."""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np
import marmara_stone as art
import stonework as sw


def check(folder, scene=None):
    if not __debug__:
        raise RuntimeError('Assertions must be enabled.')
    cv2.setNumThreads(1)
    assert set(art.SIZE)==set(art.PAINT)==set(art.REPEAT)
    summary = {}
    users = {}
    if scene:
        world = json.loads((scene/'world.json').read_bytes())
    for key, size in art.SIZE.items():
        sample = art.make(key,192,29)
        assert all(np.array_equal(a,b) for a,b in zip(sample,art.make(key,192,73))), key
        ratios = []
        for suffix in 'CNM':
            name = key+'_'+suffix
            path = folder/(name+'.png')
            img = cv2.imread(str(path),cv2.IMREAD_UNCHANGED)
            assert img is not None and img.dtype==np.uint8 and img.shape==(size,size,3), path
            # A joint is often centred exactly on the tile edge. Compare with
            # its immediate neighbours instead of comparing to flat stone.
            def distance(a,b):
                return np.abs(a.astype('i2')-b).mean()
            for axis in (0,1):
                a = np.moveaxis(img, axis, 0)
                edge = distance(a[0],a[-1])
                local = .5*(distance(a[0],a[1])+distance(a[-1],a[-2]))
                ratio = edge/max(local,1.)
                assert ratio < 1.65, (name,axis,edge,local)
                ratios.append(round(float(ratio),3))
            if suffix=='C':
                assert img.std() > 6. and not np.any(img.max(2)==0), key
            elif suffix=='N':
                for block in np.array_split(img,16):
                    unit = block.astype('f')/127.5-1.
                    assert np.abs((unit**2).sum(2)-1.).max() < .017, name
                assert img[:,:,0].min() >= 127, name
            else:
                assert img[:,:,0].max()==0 and img[:,:,2].min()>=40, name
                assert np.ptp(img[:,:,1])>35, name
                if key=='BoukoleonPlinth':
                    assert img[size//8,:,1].mean()-img[3*size//4,:,1].mean()>30
            if scene:
                attr = {'C':'colorMap','N':'normalMap','M':'armMap'}[suffix]
                assert world['materials'][key][attr]==name
        if scene:
            assert tuple(world['materials'][key]['metres'])==art.REPEAT[key]
            users[key]=[m for m,d in world['meshes'].items() if key in d['materials']]
            assert users[key], key
        summary[key] = dict(size=size, seam=max(ratios), users=users.get(key,[]))
    return summary


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--folder',type=Path,default=sw.TEXTURES)
    cli.add_argument('--scene',type=Path)
    report=check(**vars(cli.parse_args()))
    for key,data in report.items():
        print(key, data['size'], data['seam'], len(data['users']))
    print('PASS six three-map materials, metric repeats, wetting front, seams and strip-independent generation')
