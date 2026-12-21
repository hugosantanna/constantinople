"""Check the campaign detail pass against the original survey and art.

These tests check the asset and placement contracts. They do not convert a
hypothetical decoration into an attested historical object.
"""
import json
from collections import Counter

import cv2
import numpy as np

import stonework as sw
from campaign import DEST, SOURCE
from campaign_mesh import load
from justinian_rider import CAST, STUDY
from mesh_record import matches_piece


def inspect(key,rec):
    path=DEST/(key+'.regia')
    attributes={k:v for k,v in rec.items() if k!='hash'}
    assert matches_piece(key,attributes,path.read_bytes(),rec['hash']),key
    v,f=load(path)
    assert not rec['collision'] and not rec['proxy'] and len(f)==rec['triangles']
    assert np.isfinite(v['uv']).all()
    assert np.isfinite(v['normal']).all()
    assert set(f[:,3])==set(range(len(rec['materials']))),key
    return v,f


def west(world,source):
    leaves=json.loads((DEST.parent/'WestLeaves.json').read_text('utf8'))
    before=[r for r in source['actors'] if r[0].startswith('Metalwork')]
    old=Counter(tuple(row) for row in before)
    observed=Counter()
    signs={}
    for i,origin,name in leaves:
        row=world['actors'][i]
        assert row[0]==name and name.startswith('FH_West')
        observed[(origin,*row[1:])]+=1
        a,b=source['meshes'][origin],world['meshes'][name]
        assert a['collision']==b['collision']==False
        assert np.allclose(np.asarray(a['bbox'])[:,[0,2]],np.asarray(b['bbox'])[:,[0,2]],atol=.0001)
        assert abs(np.array(b['bbox'])[:,1]).max()<=.2651
        v,f=inspect(name,b)
        if 'FH_ChasedInlay' in b['materials']:
            assert row[2]>35. and origin=='MetalworkImperialPassage'
            ids=f[f[:,3]==b['materials'].index('FH_ChasedInlay'),:3]
            assert len(ids)==4
            # The letters are visible to a visitor between the two leaves.
            angle=np.deg2rad(row[4])
            axis=-np.sin(angle)*v['normal'][ids,1]
            side=int(row[1]>-43.27)
            assert np.all(axis*(1-2*side)>.96)
            uv=v['uv'][ids]
            assert np.all((uv[:,:,0]>.5*side)&(uv[:,:,0]<.5*(side+1)))
            for half in (0,1):
                patch=uv[np.floor(uv[:,:,1].mean(1)*2)==half]
                assert len(patch)==2 and np.isclose(np.ptp(patch[:,:,1]),.5)
            # Sloping an open leaf must not mirror or invert a monogram.
            assert np.all(np.diff(uv[:,:2,1])*np.diff(v['pos'][ids[:,:2],2])<=0.)
            signs[side]=name
    assert not (observed-old)
    assert len(leaves)==len(set(i for i,_,_ in leaves))==34
    assert set(signs)=={0,1}
    assert observed+Counter(tuple(a) for a in world['actors'] if a[0].startswith('Metalwork'))==old
    # The originals carry the doors' collision, threshold and mosaics.
    for key in ('ImperialWall','SouthPorch','PorchPassage','GreatDome','DomeTransitions'):
        assert world['meshes'][key]==source['meshes'][key],key
    print(len(leaves),'leaves,',len(set(k for _,_,k in leaves)),'models, two silvered leaves on outer south threshold')


def metals(world):
    keys=[k for k in world['materials'] if k.startswith('FH_Chased')]
    assert len(keys)>=5
    for name in keys:
        recipe=world['materials'][name]
        for k,ext in zip(('colorMap','normalMap','armMap'),'CNM'):
            assert recipe[k]==name+'_'+ext
            a=cv2.imread(str(sw.TEXTURES/(recipe[k]+'.png')),cv2.IMREAD_UNCHANGED)
            assert a is not None and a.ndim==3 and a.shape[2]==3 and a.dtype==np.uint8
            if ext=='N':
                v=a.astype('f')/127.5-1.
                assert np.abs(np.linalg.norm(v,axis=2)-1.).max()<.016,name
                assert a[:,:,0].min()>=127 and a[:,:,1:].std()>2.1,name
            if ext=='M':
                assert a[:,:,0].mean()>115. and a[:,:,1].std()>3.
                if name=='FH_ChasedInlay':
                    assert a.shape[:2]==(2048,2048)
                    # Distinct silver channels in every compass circle.
                    c=cv2.imread(str(sw.TEXTURES/(recipe['colorMap']+'.png')))
                    cast=(c[:,:,0].astype('i')-c[:,:,2]>-10)&(c[:,:,0]>151)
                    tiles=cast.reshape(4,512,2,1024).transpose(0,2,1,3).reshape(8,-1)
                    assert np.all((tiles.mean(1)>.05)&(tiles.mean(1)<.22))
                    for i,tile in enumerate(tiles):
                        assert all(np.mean(tile!=other)>.028 for other in tiles[:i])
    print(len(keys),'independent metal sets,',len(keys)*3,'checked maps')


def precinct(world,source):
    def at(data,key):
        return Counter(tuple(row[1:]) for row in data['actors'] if row[0]==key)
    issues=Counter(tuple(pair) for pair in json.loads((DEST.parent/'CivicFittings.json').read_text('utf8')))
    for host,label,count,material in (
            ('GroveCryptEntryCarving','Crypt',1,'FH_Cypress'),
            ('CourtLeafChalke','Chalke',2,'FH_ChasedChalke'),
            ('CourtLeafGardenHall','Peacock',2,'FH_ChasedPeacock'),
            (CAST,'Augustaion',1,'FH_ChasedLaurel')):
        key='FH_Fitting'+label
        assert issues.pop((host,key))==count
        origin=STUDY if host==CAST else host
        assert at(source,origin)==at(world,host)==at(world,key) and sum(at(world,key).values())==count
        if host==CAST:
            from justinian_check import verify
            verify(world,source,SOURCE,DEST)
        else:
            assert world['meshes'][host]==source['meshes'][host]
        m=world['meshes'][key]
        v,f=inspect(key,m)
        assert material in m['materials'] and host in world['surfaceOverrides']
        if label=='Augustaion':
            # Twelve registers of twelve swags, sixteen quads per span.
            ids=f[f[:,3]==m['materials'].index(material),:3]
            centres=v['pos'][ids].mean(1)
            shaft=centres[centres[:,2]>8.]
            assert len(shaft)==12*12*16*2
            assert np.all(np.bincount(np.rint((shaft[:,2]-9.6)/2.061).astype(int))==384)
        if label in ('Chalke','Peacock'):
            ids=f[f[:,3]==m['materials'].index(material),:3]
            # Both approach directions have plaques on the applied lozenges.
            sides=v['pos'][ids,1].mean(1)
            assert len(sides)>8 and (sides>0).sum()==(sides<0).sum()
    assert not issues
    assert world['surfaceOverrides']['GroveCryptEntryCarving']['GroveWrack']=='FH_GraveWood'
    assert all(world['surfaceOverrides'][key]['Proconnesian']=='FH_Tread'
               for key in ('Augustaion',CAST))
    for k in ('FH_GuardianNorth','FH_GuardianSouth'):
        inspect(k,world['meshes'][k])
        assert len(at(world,k))==1
    print('Six aligned fittings, 144 swags, two cast lions')


def waterworks(world):
    cellar=json.loads((DEST/'FH_Basilica.json').read_text('utf8'))
    template={}
    for data,key in ((world,'FH_BasilicaDoor'),(cellar,'FH_BasilicaGallery')):
        m=data['meshes'][key]
        v,f=inspect(key,m)
        for material in ('FH_WaterOak','FH_ChasedRosette','FH_ChasedWater','FH_ChasedFillet'):
            ids=f[f[:,3]==m['materials'].index(material),:3]
            uv=v['uv'][ids]
            # Ring pulls use the standard world-projected metal finish.
            # Their triangles must agree after the doorway has rotated.
            p=v['pos'][ids].astype('d')
            size=np.linalg.norm(np.roll(p,1,axis=1)-p,axis=2)
            assert len(ids)>0 and np.allclose(size,template.setdefault(material,size),atol=3e-5)
            if material!='FH_ChasedFillet':
                assert np.allclose(uv,template.setdefault(material+'_uv',uv)),(key,material)
            if material=='FH_WaterOak':
                # Each plank carries its own twelfth of the carving.
                assert uv[:,:,0].min()>=0 and uv[:,:,0].max()<=1
                wide=np.ptp(uv[:,:,1],axis=1)>.95
                groups=np.floor(uv[wide,:,0].mean(1)*12).astype(int)
                assert len(np.unique(groups))==12
                assert np.max(np.ptp(uv[wide,:,0],axis=1))<1/12
    print('Matching oak relief and bronze fittings on both sides of the cistern transition')


def check():
    if not __debug__:raise ValueError('Run with assertions enabled')
    world=json.loads((DEST/'world.json').read_text('utf8'))
    source=json.loads((SOURCE/'world.json').read_text('utf8'))
    metals(world)
    west(world,source)
    precinct(world,source)
    waterworks(world)


if __name__=='__main__':
    check()
