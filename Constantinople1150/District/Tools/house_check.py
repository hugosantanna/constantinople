"""Validate the actual campaign housing export and all generated PBR maps."""
import argparse
from collections import Counter
import json
from pathlib import Path

import cv2
import numpy as np

from campaign_mesh import load
from house_surfaces import (GROVE, LOCAL, PREFIX, RECIPES, SHOP, SHUTTER, SLOPE,
                            craft)
from mesh_record import matches_piece
from quarters_palette import SHOP_WASH
import stonework as sw


def check(scene,source,textures):
    w=json.loads((scene/'world.json').read_text('utf8'))
    report=json.loads((scene.parent/'HouseSurfaces.json').read_text('utf8'))
    raw=(source/'world.json').read_bytes()
    assert sw.digest(raw)==w['campaign']['source']
    master=json.loads(raw)
    del raw
    models=report['sources']
    assert len(models)==report['models']
    count=Counter(row[0] for row in w['actors'])
    areas=Counter()
    activity=Counter()
    faces=Counter()
    for name,old in models.items():
        ward=name.rsplit('_',1)[1]
        assert ward in craft.WASH and name.startswith('FH_') and count[name]>0,name
        local,slope,shop=LOCAL.fullmatch(old),SLOPE.fullmatch(old),SHOP.fullmatch(old)
        grove=GROVE.fullmatch(old)
        assert local or slope or shop or grove or old in SHUTTER,old
        if ((local or slope) and 'Joinery' not in old or
                shop and not shop[2] or grove):
            areas[ward]+=count[name]
        # These binary files are independent. The original and the new
        # FH_* copies are never written to a common path.
        a=(scene if old.startswith('FH_') else source)/(old+'.regia')
        b=scene/(name+'.regia')
        fields=dict(w['meshes'][name])
        signature=fields.pop('hash')
        assert matches_piece(name,fields,b.read_bytes(),signature),name
        assert not (fields['proxy'] or fields['collision']),name
        v0,f0=load(a)
        v,f=load(b)
        assert np.array_equal(f0[:,:3],f[:,:3]),name
        for key in ('pos','normal','detail'):
            assert np.array_equal(v0[key],v[key]),(name,key)
        assert np.isfinite(v['uv']).all()
        if shop and not shop[2]:
            old_paint=SHOP_WASH[int(shop[1])]
            base_slot=master['meshes'][old]['materials'].index(old_paint)
            ids=np.unique(f0[f0[:,3]==base_slot,:3])
            dye=master['materials'][old_paint]['color']
            expected=np.clip(v0['rgba'][ids,:3]*dye+.5,0,255).astype('u1')
            assert len(ids) and np.array_equal(v['rgba'][ids,:3],expected),name
            activity['shop washes']+=1
        slots=fields['materials']
        assert len(set(slots))==len(slots)
        use=Counter()
        for i,k in enumerate(slots):
            if (local or slope) and 'Joinery' not in old and (k=='Wood' or k.endswith('Timber')):
                tri=f[f[:,3]==i,:3]
                span=np.ptp(v['pos'][tri],axis=1)
                long=span[:,:2].max(1)
                beam=(long>7.)&(span[:,2]>.12)&(span[:,2]<.23)
                if beam.any():
                    uv=np.ptp(v['uv'][tri[beam]],axis=1)
                    metres=w['materials'][k]['metres']
                    assert np.allclose(uv*metres,np.stack((span[beam,2],long[beam]),axis=1),
                                       atol=1e-5),(name,'cross-grain beam')
                    activity['beam faces']+=count[name]*int(beam.sum())//2
            if not k.startswith(PREFIX):
                continue
            assert k in w['materials']
            ids=f[f[:,3]==i,:3]
            assert len(ids)
            uv=v['uv'][ids]
            a,b=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]
            jacobian=abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])
            assert np.all(jacobian>1e-10),(name,k,'collapsed texture')
            use[k[len(PREFIX):]]+=len(ids)
        if (local or slope) and 'Joinery' not in old:
            assert use['Door']+use['DoorPlain']==2,(name,'door')
            assert use['Screen']>=2 and use['Kiln']>=4,(name,'apertures')
            activity['framed doors']+=count[name]
            activity['carved doors']+=count[name]*int(use['Door']>0)
            activity['windows']+=count[name]*use['Screen']//2
        if use['Valance']:
            activity['awnings']+=count[name]
        if old in SHUTTER:
            activity['shutters']+=count[name]
        faces.update(use)
    assert areas==report['areas'] and areas.keys()==craft.WASH.keys()
    assert sum(count[k] for k in models)==report['instances']
    assert 0<activity['carved doors']<activity['framed doors']//2
    assert activity['beam faces']>0
    assert set(faces)==set(RECIPES)
    for name,rec in w['meshes'].items():
        if name not in models:
            assert not any(k.startswith(PREFIX) for k in rec['materials']),name
    for key,size in RECIPES.items():
        spec=w['materials'][PREFIX+key]
        for attr,slot in [('colorMap','C'),('normalMap','N'),('armMap','M')]:
            tex=spec[attr]
            assert tex==PREFIX+key+'_'+slot
            raw=cv2.imread(str(textures/(tex+'.png')),cv2.IMREAD_UNCHANGED)
            assert raw is not None and raw.shape==(size,size,3) and raw.dtype==np.uint8,tex
            assert np.ptp(raw)>10,tex
            if slot=='N':
                # OpenCV reads BGR, so B here is the tangent normal's Z.
                assert raw[...,0].min()>=127
                length2=((raw.astype('f')/127.5-1.)**2).sum(2)
                assert abs(length2-1.).max()<.019,tex
            if slot=='M':
                assert np.ptp(raw[...,1])>20 and raw[...,2].min()>30,tex
                if key not in ('Door','DoorPlain'):
                    assert not raw[...,0].any(),tex
    print('Campaign homes',sum(areas.values()),dict(areas))
    print('Applied details',dict(activity))
    print('Checked',len(models),'meshes,',sum(faces.values()),'textured triangles,',
          3*len(RECIPES),'maps')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scene',type=Path,default=sw.OUT/'Campaign/Scene')
    parser.add_argument('--source',type=Path,default=sw.ROOT/'Art/Scene')
    parser.add_argument('--textures',type=Path,default=sw.TEXTURES)
    if not __debug__:
        parser.error('Run with Python assertions enabled')
    args=parser.parse_args()
    check(args.scene,args.source,args.textures)
