"""Offline scale, scope and material checks for First Hill wall finishes."""
import argparse
import copy
import json
from pathlib import Path

import cv2
import numpy as np

import historic_masonry as walls
import masonry_craft as craft
from stonework import OUT, TEXTURES


def sheet():
    """Side-by-side lighting proof made directly from the generators."""
    from house_proof import render
    import guide
    from PIL import Image
    labels={
        'Sophia':('Hagia Sophia', 'Broad fired brick and brick-rich mortar'),
        'Facing':('Reveals and arches', 'Rose-red clay with a narrow head joint'),
        'Drum':('Dome base','Long faces interspersed with headers'),
        'Atrium':('Court walls','Worn lime skim over brick'),
        'Precinct':('Service yards','Recessed courses behind the lime'),
        'Enclosure':('Palace enclosure','Grey limestone and brick bands'),
        'Palace':('Palace bays','Purple clay and pebble aggregate'),
        'Oven':('Bakehouse','Dark inclusions in fired clay'),
        'Vault':('Crypt','Damp stone and salt deposits'),
    }
    W,H=1776,1404
    page=guide.Canvas(W,H,'#10262e')
    ink='#f4eedf'
    brass='#e2b575'
    stone='#b2c4c4'
    page.text('CONSTANTINOPLE   /   1150',60,49,17,brass,weight=620,tracking=2.5)
    page.text('FIRST HILL    ·    MATERIAL STUDIES',W-60,49,17,brass,weight=620,
              tracking=2.5,anchor='rm')
    page.line([(60,76),(W-60,76)],'#607376',1)
    page.text('The walls of First Hill',60,134,65,ink,'title',600)
    page.text('Each sample spans 1.50 metres under the same light',W-60,144,
              23,stone,weight=430,anchor='rm')
    for j,(key,(title,caption)) in enumerate(labels.items()):
        x=60+560*(j%3)
        y=194+392*(j//3)
        w,h=536,280
        maps=craft.make(key,craft.BONDS[key].pixels)
        frame=render(maps,w*guide.S,h*guide.S,1.5,(.193,.481))
        page.img.paste(Image.fromarray(frame),guide.XY(x,y))
        page.text(title,x,y+h+37,32,ink,'title',615)
        page.text(caption,x,y+h+73,21,stone,weight=420)
        print('Proof',key,flush=True)
    folder=OUT/'Campaign'
    folder.mkdir(parents=True,exist_ok=True)
    page.img.convert('RGB').resize((W,H),Image.Resampling.LANCZOS).save(folder/'MasonryProof.png')
    print(folder/'MasonryProof.png')


def check(scene):
    # Retain the original slots and materials. The bake writes generated
    # textures to this worktree only, even when testing a different scene.
    world=json.loads((scene/'world.json').read_text('utf8'))
    original=copy.deepcopy(world)
    before=walls.sw.surfaces.copy()
    assignments=walls.register(world)
    assert walls.sw.surfaces==before
    recipes=world['materials']
    additions=set(recipes)-set(original['materials'])
    assert {k:v for k,v in world.items() if k!='materials'}=={
        k:v for k,v in original.items() if k!='materials'}
    assert all(v==recipes[k] for k,v in original['materials'].items()
               if not k.startswith(walls.PREFIX))
    assert all(k.startswith(walls.PREFIX) for k in additions)
    assert assignments==walls.register(world)
    if 'surfaceOverrides' in original:
        for model,slots in assignments.items():
            for slot,dest in slots.items():
                assert original['surfaceOverrides'][model][slot]==dest,(model,slot)
                assert original['materials'][dest]==recipes[dest]
    assert walls.sw.surfaces==before
    assert set(assignments['Weather_Bakehouse'])=={'OldBrick'}
    assert set(assignments['GreatDome'])=={'OldBrick','PaleBrick','RedBrick'}
    assert all(set(assignments[k])=={'GroveVaultAshlar02'} for k in walls.CRYPT)
    assert 'GroveCryptVaultsCarving' not in assignments
    expected={'OldBrick','PaleBrick','RedBrick','FiredPatch','GroveVaultAshlar02'}
    maps=set()
    targets=set()
    for model,slots in assignments.items():
        original_slots=original['meshes'][model]['materials']
        assert set(slots)<=expected and set(slots)<=set(original_slots),model
        for k,dest in slots.items():
            a=original['materials'][k]
            b=recipes[dest]
            assert tuple(a['metres'])==tuple(b['metres'])
            keep=lambda rec:{field:v for field,v in rec.items()
                             if field not in ('colorMap','normalMap','armMap')}
            assert keep(a)==keep(b),dest
            for channel,suffix in zip(('colorMap','normalMap','armMap'),'CNM'):
                name=b[channel]
                assert name.startswith(walls.PREFIX) and name.endswith('_'+suffix)
                maps.add(name)
            targets.add(dest)
    assert additions<=targets
    assert maps=={walls.PREFIX+k+'_'+s for k in craft.BONDS for s in 'CNM'}
    assert abs(craft.BONDS['Sophia'].beds[0].thickness-.048)<1e-6
    bed=craft.BONDS['Precinct'].beds[0]
    assert abs(4.52/bed.columns-bed.joint-.25)<.001 and bed.thickness==.025
    assert .045<bed.pitch-bed.thickness<.055
    for key,bond in craft.BONDS.items():
        assert abs(sum(b.pitch for b in bond.beds)-bond.metres)<1e-5,key
        for suffix in 'CNM':
            name=walls.PREFIX+key+'_'+suffix
            a=cv2.imread(str(TEXTURES/(name+'.png')),cv2.IMREAD_UNCHANGED)
            assert a is not None and a.shape==(bond.pixels,bond.pixels,3),name
            assert a.dtype==np.uint8 and np.ptp(a)>20,name
            # OpenCV reads BGR. Retain true normals and zero metal.
            if suffix=='N':
                assert a[:,:,0].min()>=127
                assert abs(((a.astype('f')/127.5-1.)**2).sum(2)-1.).max()<.019,name
            if suffix=='M':
                assert not a[:,:,0].any() and np.ptp(a[:,:,1])>20,name
            # Compare the periodic join to parallel interior texture edges.
            # A row may sit on a single large face or a whole mortar bed.
            for axis in (0,1):
                q=np.moveaxis(a,axis,0)
                seam=np.mean(cv2.absdiff(np.ascontiguousarray(q[0]),
                                         np.ascontiguousarray(q[-1])))
                ordinary=np.mean(abs(q[1::2].astype('i2')-q[::2]))
                assert seam<ordinary*2.5+1.,(name,axis,seam,ordinary)
    print(len(assignments),'models,',sum(map(len,assignments.values())),
          'slots,',len(targets),'surfaces,',len(maps),'maps')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scene',type=Path,default=OUT/'Campaign/Scene')
    parser.add_argument('--proof',action='store_true',help='Render the material comparison')
    if not __debug__:
        parser.error('Run with assertions enabled')
    args=parser.parse_args()
    check(args.scene)
    if args.proof:
        sheet()
