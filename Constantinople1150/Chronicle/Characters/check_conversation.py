"""Sample the unladen hands in conversational poses against the actual clothes."""
import argparse
import json
from pathlib import Path

import numpy as np

from charge_check import require, skinned
from check import File, OUTPUT
from check_shawl import part, intersections
from contact import Surface


def digits(actor,attr,tris):
    """Separate the active hand without mistaking the webs for contact."""
    side = '_r' if actor.key=='anna' else '_l'
    main = np.argmax(attr['WEIGHTS_0'],axis=1)
    joint = attr['JOINTS_0'][np.arange(len(main)),main]
    for label in ('thumb','index','middle','ring','pinky','hand'):
        bones = [j for k,j in actor.nodes.items() if k.startswith(label) and k.endswith(side)]
        mask = np.isin(joint,bones)
        faces = tris[mask[tris].all(axis=1)]
        require(len(faces),f'No {label} triangles in the pointing hand')
        yield part(attr,faces)


def self_contact(pieces):
    # Keep only the faces unambiguously belonging to each digit or palm.
    # Excluding the webs avoids declaring a shared boundary a collision.
    data = [(v,e,Surface([(v,f)])) for v,f,e in pieces]
    return sum(intersections(target,v,e) for i,(v,e,_) in enumerate(data)
               for j,(_,_,target) in enumerate(data) if i!=j)


def assess(actor,full):
    rest = actor.transforms()[0]
    hands,body,fingers = [],[],[]
    for node,attr,tris in actor.meshes():
        view,finish = (node['extras'][key] for key in ('view','finish'))
        if view=='arms' and finish.startswith('Portrait'):
            hands.append(part(attr,tris))
            fingers.extend(digits(actor,attr,tris))
        elif view=='body':
            body.append(part(attr,tris))
    require(hands and body,'Missing hand skin or torso')
    for name in ('idle','talk','point'):
        duration = actor.meta[name]['seconds']
        if full:
            x,r = actor.transforms(name,midpoints=True)
        else:
            x,r = actor.transforms(name,sample_times=np.linspace(0.,duration,13))
        errors = []
        for i,(xyz,rot) in enumerate(zip(x,r)):
            def pose(parts):
                return [(skinned(a,rest,xyz,rot,used),f,e) for a,used,f,e in parts]
            arm,clothes = pose(hands),pose(body)
            # The fingers can disappear into the hip bag between the widely
            # spaced tunic triangles. Cast edges in both directions.
            count = 0
            for first,second in ((arm,clothes),(clothes,arm)):
                target = Surface((v,f) for v,f,e in second)
                count += sum(intersections(target,v,e) for v,f,e in first)
            time = duration*i/(len(x)-1)
            if name=='point':
                hits = self_contact(pose(fingers))
                require(not hits,f'{actor.key} folded fingers have {hits} skin edge hits at {time:.4f} s')
            if count:
                errors.append((count,time))
        if errors:
            n,t = max(errors)
            raise ValueError(f'{actor.key} {name} hands intersect clothing at {len(errors)} poses, '
                             f'worst {n} edge hits at {t:.4f} s')
        print(f'OK  {actor.key} {name}, {len(x)} poses')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder',type=Path,default=OUTPUT)
    parser.add_argument('--all-frames',action='store_true')
    args = parser.parse_args()
    manifest = json.loads((args.folder/'manifest.json').read_text('utf8'))
    for role in ('anna','leon','irene'):
        assess(File(args.folder,role,manifest['assets'][role]),args.all_frames)
