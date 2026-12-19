"""Measure mounted practice handles against exported palms, fingers and wraps.

Use the real wood, hide, metal and thread triangles. Keep the second staff hand
in the first hand's coordinate system so hand-spacing drift is visible.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from charge_check import require, skinned
from check import File, OUTPUT
from contact import Article, Surface


def samples(v,f):
    """Include the centres and edges of skin triangles over the shaft."""
    near = np.linalg.norm(v[:,[0,2]],axis=1)<.026
    faces = f[near[f].any(1)]
    edges = np.column_stack((faces.ravel(),faces[:,[1,2,0]].ravel()))
    edges = np.unique(np.sort(edges,axis=1),axis=0)
    return np.vstack((v[near],v[edges].mean(1),v[faces].mean(1)))


def finger_tags(actor,attr):
    slots = attr['JOINTS_0']
    best = attr['WEIGHTS_0'].argmax(1)
    bones = slots[np.arange(len(slots)),best]
    names = [node['name'].split('_')[0] for node in actor.doc['nodes']]
    return np.asarray(names)[bones]


def overlap(v,f,tags):
    """The old opposed thumb passed between the surfaces of the middle finger."""
    first = f[(tags[f]=='thumb').all(1)]
    rest = f[np.isin(tags[f],['index','middle','ring','pinky']).all(1)]
    other = Surface([(v,rest)])
    p = v[first].reshape(-1,3)
    d = v[first[:,[1,2,0]]].reshape(-1,3)-p
    hit = other.scene.run(p.astype('f'),d.astype('f'),output=True)
    return np.count_nonzero((hit['geomID']>=0)&(hit['tfar']<=1.))


def pads(actor,side,wrap):
    bind = actor.transforms()[0]
    wrist = bind[0,actor.nodes['hand'+side]]
    for source in (actor,wrap):
        if source is None:
            continue
        for node,a,f in source.meshes():
            extra = node['extras']
            if extra['view']!='arms':
                continue
            if source is actor and not extra['finish'].startswith('Portrait'):
                continue
            subset = np.linalg.norm(a['POSITION']-wrist,axis=1)<.218
            indices = np.flatnonzero(subset)
            faces = f[subset[f].all(1)]
            if not len(faces):
                continue
            tri = np.searchsorted(indices,faces)
            fingers = finger_tags(actor,a)[indices] if source is actor else None
            yield a,indices,tri,fingers


def measure(actor,weapon,article,wrap):
    right = actor.nodes['grip_r']
    held = dict(_r=list(pads(actor,'_r',wrap)))
    if weapon=='staff':
        held['_l'] = list(pads(actor,'_l',wrap))
    bind = actor.transforms()[0]
    deepest,loosest = np.inf,-np.inf
    wraps,gap,pierced = np.inf,0.,0
    for action in ('ready','guard','attack','heavy','armed_run','dodge'):
        key = ('staff_' if weapon=='staff' else '')+action
        clip = actor.meta[key]
        time = clip.get('contact',.37*clip['seconds'])
        xyz,rot = actor.transforms(key,sample_times=[time])
        x,r = xyz[0],rot[0]
        for side,parts in held.items():
            for attr,selected,tri,tags in parts:
                v = skinned(attr,bind,x,r,selected)
                local = (v-x[right])@r[right]
                cloud = samples(local,tri)
                if not len(cloud):
                    require(tags is None,f'{actor.key}/{key} {side} far from grip')
                    continue
                close = article.gaps(cloud).min()
                if tags is None:
                    wraps = min(wraps,close)
                    continue
                deepest = min(deepest,close)
                loosest = max(loosest,close)
                if action=='ready':
                    pierced += overlap(local,tri,tags)
                    for finger in ('index','middle','ring','pinky','thumb'):
                        gap = max(gap,article.gaps(local[tags==finger]).min())
    return deepest,loosest,gap,wraps,pierced


def check(folder):
    manifest = json.loads((folder/'manifest.json').read_text('utf8'))['assets']
    def load(key):
        return File(folder,key,manifest[key]) if key in manifest else None
    stock = {k:Article(load(k)) for k in ('staff','baton','sword')}
    for key in ('player','player_view','leon'):
        actor = load(key)
        wraps = load('wraps_view' if key=='player_view' else 'wraps') if key!='leon' else None
        for weapon,surface in stock.items():
            low,high,gap,bands,crossed = measure(actor,weapon,surface,wraps)
            item = f'{key}/{weapon}'
            linen = f', wraps {bands*1000:.2f} mm' if np.isfinite(bands) else ''
            print(f'{item} contact {1000*low:+.2f} to {1000*high:+.2f} mm'
                  f', digit gap ≤ {1000*gap:.2f} mm{linen}, thumb crossings {crossed}')
            require(low>-.0015 and high<.0018,item+' loses contact with handle')
            require(gap<.003 and bands>-.0019,item+' finger or wrap clearance')
            require(crossed==0,item+' thumb crosses a finger')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder',type=Path,default=OUTPUT)
    check(parser.parse_args().folder)
