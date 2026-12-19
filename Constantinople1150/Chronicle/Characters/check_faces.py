"""Audit facial controls on exported vertices and compare unchanged body motion."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from check import File, OUTPUT, expect
from face_shape import FIELD, LIMIT, ZERO, affected, field, read


def neutral(xyz,profile):
    guess = xyz.copy()
    if profile:
        for j in range(16):
            shift = field(guess,profile['anchors'],profile['values'])
            delta = xyz-shift-guess
            guess += delta
            if np.max(np.abs(delta))<5.e-6:
                break
    return guess


def vertex_metrics(attrs,tri,profile,old=None):
    """Measure inversion, area and displacement on the actual packed surface."""
    origin = np.asarray(profile['origin'])
    mm = profile['mm']
    xyz = (attrs['POSITION']-origin)/mm
    base = neutral(xyz,profile)
    active = np.max(abs(xyz-base),axis=1)>1.e-6
    args = profile['anchors'],profile['values']
    shift = field(base,*args)
    residue = np.linalg.norm(base+shift-xyz,axis=1)
    expect(residue.max()<.001,'Could not recover neutral face within 1 µm')
    expect(np.max(abs(field(base,profile['anchors'],ZERO)))==0.,'Non-neutral zero controls')
    if old is not None:
        other,prior = old
        raw = (other['POSITION']-origin)/mm
        error = np.linalg.norm(neutral(raw,prior)-base,axis=1).max()
        expect(error<.001,f'Underlying vertex changed {error:.5f} mm')
    selected = tri[active[tri].any(axis=1)]
    if len(selected):
        def area(points):
            a,b,c = points[selected].transpose(1,0,2)
            return np.cross(b-a,c-a)
        rest,posed = area(base),area(xyz)
        squared = (rest*rest).sum(1)
        ok = squared>1.e-7
        ratio = (rest[ok]*posed[ok]).sum(1)/squared[ok]
        expect(ratio.min(initial=1.)>.24,'Face control folds a triangle')
    return residue.max(),np.linalg.norm(shift,axis=1).max(),int(active.sum())


def compare_rig(actor,old):
    expect(actor.meta==old.meta,'Face study changed the clip catalogue')
    expect(actor.nodes==old.nodes,'Unexpected scene or joint change')
    expect(actor.item['sockets']==old.item['sockets'],'Socket mismatch')
    for name in (None,*actor.meta):
        for a,b in zip(actor.transforms(name),old.transforms(name)):
            expect(np.array_equal(a,b),f'Pose changes in {name}')


def assess(actor,values,reference=None):
    face = actor.item.get('face')
    expect(face and face['version']==1 and face.get('field')==FIELD,
           'Missing or outdated face controls on '+actor.key)
    expect(face==actor.doc['asset']['extras']['face'],'GLB face differs from manifest')
    expect(face['values']==values and values.keys()==LIMIT.keys(),'Mismatched controls')
    expect(abs(face['mm']-actor.item['height']/1731.)<1.e-9,'Face scale mismatch')
    rest = actor.transforms()[0]
    eyes = rest[0,[actor.nodes['globe_l'],actor.nodes['globe_r']]]
    expect(np.linalg.norm(np.mean(eyes,axis=0)-face['origin'])<1.e-6,'Mismatched eye centres')
    if reference:
        compare_rig(actor,reference)
        prior = reference.item.get('face')
        if prior and any(prior['values'].values()):
            expect(prior.get('field')==FIELD,'Incompatible baseline field')
        meshes = {node['name']:(attr,tri) for node,attr,tri in reference.meshes()}
    results = []
    for node,attr,tri in actor.meshes():
        name = node['name']
        old = None
        detail = node['extras']
        finish = detail['finish']
        shaped = detail['view']=='head' and affected(finish)
        expect(np.isfinite(attr['NORMAL']).all(),'Invalid normals')
        if reference:
            other,indices = meshes.pop(name)
            expect(np.array_equal(indices,tri),'Changed triangle topology')
            expect(other.keys()==attr.keys(),'Changed vertex streams')
            fixed = ('JOINTS_0','WEIGHTS_0')
            if 'TEXCOORD_0' in attr:
                fixed += ('TEXCOORD_0',)
            if not shaped:
                fixed += ('POSITION','NORMAL')
            for key in fixed:
                expect(np.array_equal(other[key],attr[key]),f'Changed {name}/{key}')
            old = (other,prior)
        if shaped:
            results.append(vertex_metrics(attr,tri,face,old))
    expect(len(results)>=3,'Missing head, hair or mouth')
    if reference:
        expect(not meshes,'Missing geometry from the original actor')
    error,travel,count = np.array(results).T
    print(f'OK  {actor.key:12}  {int(count.sum()):6} adjusted vertices, '
          f'peak {travel.max():.2f} mm, inverse residual {error.max():.6f} mm',flush=True)


def stress(actor):
    """Replay endpoint combinations on reconstructed skin and oral meshes."""
    import copy
    from contact import portrait_contact
    from speech_check import speech

    face = actor.item['face']
    scale = face['mm']
    origin = np.asarray(face['origin'])
    parts = []
    for node,attr,tris in actor.meshes():
        if not node['name'].startswith(('head_Portrait','head_Iris','head_Mouth')):
            continue
        raw = None
        if node['name']!='head_Iris':
            raw = neutral((attr['POSITION']-origin)/scale,face)
        parts.append((node,attr,tris,raw))

    def test(**changes):
        values = {**face['values'],**changes}
        posed = []
        for node,attr,tris,raw in parts:
            if raw is not None:
                shaped = raw+field(raw,face['anchors'],values)
                attr = dict(attr,POSITION=(origin+scale*shaped).astype('f'))
            posed.append((node,attr,tris))
        trial = copy.copy(actor)
        trial.meshes = lambda:iter(posed)
        return trial

    rest = actor.transforms()[0]
    x,r = actor.transforms('idle')
    for lid in (-1.,1.):
        trial = test(orbit=-1.,cheek=-1.,hood=lid)
        portrait_contact(trial,x,r,rest,True)
    x,r = actor.transforms('talk')
    for lips in (-1.,1.):
        for width in (-1.,1.):
            trial = test(lips=lips,width=width,chin=lips,slope=-width,fold=width)
            speech(trial,x,r,rest,True)
    print(f'OK  {actor.key} endpoint tests, 2 eye and 4 mouth profiles',flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--folder',type=Path,default=OUTPUT)
    choice = p.add_mutually_exclusive_group()
    choice.add_argument('--faces',type=Path)
    choice.add_argument('--neutral-faces',action='store_true')
    p.add_argument('--baseline',type=Path,help='Same cast and clips before editing these profiles')
    p.add_argument('--only',nargs='+')
    p.add_argument('--stress',action='store_true',help='Check eye and mouth contact at control limits')
    opt = p.parse_args()
    recipe = read()
    if opt.faces:
        recipe.update(read(opt.faces))
    if opt.neutral_faces:
        recipe = dict.fromkeys(recipe,ZERO)

    def library(folder):
        return json.loads((folder/'manifest.json').read_text('utf8'))['assets']

    assets = library(opt.folder)
    old = library(opt.baseline) if opt.baseline else {}
    roles = opt.only or [k for k in recipe if k in assets]
    expect(roles,'No named profiles selected')
    for key in roles:
        reference = File(opt.baseline,key,old[key]) if opt.baseline else None
        actor = File(opt.folder,key,assets[key])
        assess(actor,recipe[key],reference)
        if opt.stress:
            stress(actor)


if __name__=='__main__':
    main()
