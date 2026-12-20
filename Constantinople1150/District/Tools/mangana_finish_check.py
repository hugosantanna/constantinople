"""Check the eight campaign-only Mangana plates and optional scene binding."""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np

import mangana_finishes as art
import stonework as sw


def _channels(name):
    n=art.PIXELS[name]
    def read(channel):
        path=sw.TEXTURES/(name+'_'+channel+'.png')
        a=cv2.imread(str(path),cv2.IMREAD_UNCHANGED)
        assert a is not None and a.shape==(n,n,3) and a.dtype==np.uint8,path
        return a[:,:,::-1]

    colour=read('C')
    normal=read('N')
    orm=read('M')
    assert normal[:,:,2].min()>=127,name
    for block in np.array_split(normal,16):
        length2=((block.astype('f')/127.5-1.)**2).sum(2)
        assert abs(length2-1.).max()<.019,name
    assert np.ptp(colour)>35 and np.ptp(normal[:,:,0])>10,name
    ao,rough,metal=np.moveaxis(orm,2,0)
    assert ao.min()>=40 and np.ptp(rough)>20,name
    if name=='FG_Portal':
        x,y=(int(n*a) for a in art.PULL)
        assert metal.mean()>165 and metal[y,x]>150 and rough[y,x]<151
    else:
        assert not metal.any(),name
    if name=='FG_Cistern':
        # The waterline needs both a visible deposit and a wetter material.
        y=int(n*art.WATERLINE)
        assert rough[y+43:y+116].mean()<rough[y-290:y-155].mean()-30
        assert colour[y-3:y+4].mean()>colour[y+36:y+80].mean()+15
    if name in ('FG_Brick','FG_Cloister'):
        rows=colour[:,:,1].mean(1)
        spectrum=abs(np.fft.rfft(rows-rows.mean()))
        assert np.argmax(spectrum)==(36 if name=='FG_Brick' else 2),name
    if name=='FG_Sectile':
        green=colour[:,:,1].astype('i2')-colour[:,:,0]
        assert (green>12).mean()>.08
    if name=='FG_Wash':
        assert colour[:,:,2].mean()>colour[:,:,0].mean()
    # Inspect the wrap in raw albedo. The cut stone and metal leaf have
    # explicit perimeter joints, so compare opposing bevels as well.
    for axis in (0,1):
        q=np.moveaxis(colour,axis,0)
        join=abs(q[0].astype('i2')-q[-1]).mean()
        near=abs(q[1].astype('i2')-q[0]).mean()+abs(q[-1].astype('i2')-q[-2]).mean()
        usual=np.mean(abs(q[1::8].astype('i2')-q[::8]))
        assert join<max(3.*usual,1.2*near)+2.,(name,axis,join,near,usual)


def check(scene=None):
    sentinel={'color':[.56,.57,.58]}
    world={'materials':{'Preserve':sentinel}}
    before=dict(sw.surfaces)
    result=art.register(world)
    assert world['materials'].pop('Preserve') is sentinel
    assert set(world['materials'])==set(art.REPEAT)==set(art.PAINTERS)
    assert all(sw.surfaces[k] is rec for k,rec in before.items() if k not in art.REPEAT)
    assert result['textures']==24
    def mtimes():
        return [(sw.TEXTURES/(key+'_'+s+'.png')).stat().st_mtime_ns
                for key in art.REPEAT for s in 'CNM']
    saved=mtimes()
    assert art.register(world)==result and saved==mtimes()
    for key,metres in art.REPEAT.items():
        rec=world['materials'][key]
        assert sw.matfactors(key)==metres and rec==sw.surfaces[key]
        for attr,s in zip(('colorMap','normalMap','armMap'),'CNM'):
            assert rec[attr]==key+'_'+s
        _channels(key)
        # Verify that normals across strip boundaries are independent of
        # strip height. Include a final strip shorter than the others.
        a=art.make(key,96,strip=19)
        b=art.make(key,96,strip=48)
        assert all(np.array_equal(u,v) for u,v in zip(a,b)),key
        print('Checked',key,metres,flush=True)
    if scene is not None:
        active=json.loads((scene/'world.json').read_text('utf8'))
        slots={k for m in active['meshes'].values() for k in m['materials']}
        slots.update(k for rec in active.get('surfaceOverrides',{}).values() for k in rec.values())
        for name in art.REPEAT:
            assert name in slots,(name,'unbound material')
            assert active['materials'][name]==json.loads(json.dumps(world['materials'][name]))
        print('Verified all eight campaign material bindings')
    print('Checked 24 maps, periodic joins, metal masks, metric repeats and cache')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scene',type=Path,help='Also check this campaign Scene directory')
    parser.add_argument('--proof',action='store_true',help='Also render the two material studies')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Run with Python assertions enabled')
    cv2.setNumThreads(1)
    check(args.scene)
    if args.proof:
        from mangana_finish_proof import sheets
        sheets()
