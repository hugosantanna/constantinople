"""Verify the coat, original motion rig and optional in-engine review."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import struct

import numpy as np

import stonework as sw
import traveller_trial as fit


def unpack(payload):
    magic,n,sections,levels=struct.unpack_from('<4i',payload)
    assert magic==115071 and levels==4
    cursor=16+48*n
    rig=payload[16:cursor]
    for _ in range(levels):
        v,t=struct.unpack_from('<2i',payload,cursor)
        cursor+=8
        pts=np.frombuffer(payload,fit.POINT,v,cursor)
        cursor+=v*fit.POINT.itemsize
        faces=np.frombuffer(payload,'<i4',3*t+t,cursor).reshape(t,4)
        cursor+=16*t
        assert faces[:,:3].min()>=0 and faces[:,:3].max()<v
        assert set(faces[:,3])==set(range(sections))
        assert pts['bones'].max()<n and (pts['weights'].sum(axis=1)==255).all()
        yield rig,pts,faces
    assert cursor==len(payload)


def geometry(source,scene=None):
    base=json.loads((source/'world.json').read_bytes())
    row,=[r for r in base['people'] if r['key']=='Wayfarer']
    original=(source/'Wayfarer.person').read_bytes()
    coat,record,splits=fit.fit(original,row)
    if scene:
        world=json.loads((scene/'world.json').read_bytes())
        assert row in world['people'] and all(r['key']!=fit.KEY for r in world['people'])
        assert world['trialCostume']==record
        assert (scene/(fit.KEY+'.person')).read_bytes()==coat
        assert world['materials'][record['materials'][-1]]==base['materials'][record['materials'][-1].removeprefix('PortraitHead_')]
    assert record['materials'][:-1]==row['materials']
    skin=row['materials'].index(record['materials'][-1].removeprefix('PortraitHead_'))
    for level,(plain,fitted) in enumerate(zip(unpack(original),unpack(coat),strict=True)):
        rig,v0,f0=plain
        replacement,v1,f1=fitted
        assert rig==replacement
        for field in ('bones','weights'):
            assert np.array_equal(v0[field],v1[field][:len(v0)])
        assert np.array_equal(f0[:,:3],f1[:len(f0),:3])
        moved=f0[:,3]!=f1[:len(f0),3]
        assert (f0[moved,3]==skin).all()
        assert (f1[:len(f0),3][moved]==len(row['materials'])).all()
        points=v1['corner']['pos']
        assert points[f1[f1[:,3]==skin,:3],2].max()<1.20
        assert points[f1[f1[:,3]==len(row['materials']),:3],2].min()>1.34
        pos=v0['corner']['pos']
        free=(np.abs(pos[:,0])>=.308)|(pos[:,2]>=1.48)|(pos[:,2]<=.4)
        free[f0[np.isin(f0[:,3],[skin,row['materials'].index('Lock'),row['materials'].index('Iris')]),:3]]=True
        assert np.array_equal(pos[free],points[:len(v0)][free])
        waist=(np.abs(pos[:,0])<.17)&(pos[:,2]>.96)&(pos[:,2]<1.04)
        assert waist.any() and np.allclose(points[:len(v0)][waist],pos[waist]*[.913,.885,1.])
        # Check the outward normal on every new triangle, including the
        # turned edge on the inner lip and the small rings of the brooch.
        extra=f1[len(f0):,:3]
        assert extra.min()>=len(v0)
        a,b,c=(points[extra[:,i]] for i in range(3))
        cross=np.cross(c-a,b-a)
        normals=v1['corner']['normal'][extra].mean(axis=1)
        assert np.all(np.sum(cross*normals,axis=1)>0.),level
    return dict(bones=record['bones'],hash=record['hash'],headAndHandTriangles=splits)


def rendered(log,photos,stock,street=False):
    data=log.read_bytes()
    text=data.decode('utf-16' if data.startswith((b'\xff\xfe',b'\xfe\xff')) else 'utf-8-sig',errors='replace')
    assert 'REGIA start '+('TravellerStreet' if street else 'TravellerStudy') in text
    fitted='REGIA portrait traveller fitted'
    visible='REGIA portrait traveller visible'
    if stock:
        assert fitted not in text and visible not in text
    else:
        assert fitted+' finishes=6 frames=0 moving=1' in text
        assert re.search(visible+r' lod=0 grooms=[1-9]\d* finishes=6 moving=1',text)
        assert 'REGIA traveller using standard costume' not in text
    hashes=set()
    route=fit.street() if street else fit.review()
    for index,stop in enumerate(route):
        label=stop[0]
        assert re.search(rf'REGIA leg {index} {label} at .*grounded=1',text),label
        shot=(photos/(label+'.png')).read_bytes()
        assert shot[:8]==b'\x89PNG\r\n\x1a\n' and shot[12:16]==b'IHDR' and shot[-8:-4]==b'IEND',label
        width,height=struct.unpack_from('>2I',shot,16)
        assert width>0 and height>0
        hashes.add(sha256(shot).digest())
    assert len(hashes)==len(route)
    return dict(standard=stock,distinctFrames=len(hashes))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--district',type=Path,default=sw.ROOT)
    parser.add_argument('--base-only',action='store_true',help='Fit against the full city before baking First Hill.')
    parser.add_argument('--log',type=Path,help='Check the Unreal TravellerStudy log and all seven captures.')
    parser.add_argument('--photos',type=Path,help='Override the isolated TravellerStudy capture directory.')
    parser.add_argument('--stock',action='store_true',help='Expect the standard traveller in this review.')
    parser.add_argument('--street',action='store_true',help='Check the longer-lens TravellerStreet route.')
    args=parser.parse_args()
    if not args.log and (args.stock or args.photos or args.street):
        parser.error('--stock, --street and --photos require --log')
    district=args.district
    report=geometry(district/'Art/Scene',None if args.base_only else district/'Checks/Campaign/Scene')
    if args.log:
        route='TravellerStreet' if args.street else 'TravellerStudy'
        report['review']=rendered(args.log,args.photos or district/'Saved/DistrictReview'/route,args.stock,args.street)
    print(json.dumps(report,indent=1))


if __name__=='__main__':
    main()
