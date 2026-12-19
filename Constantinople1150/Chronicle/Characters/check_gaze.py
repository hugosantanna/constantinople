"""Measure where the animated lids, iris and pupils meet on exported meshes."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from charge_check import skinned
from check import File, OUTPUT, expect
from contact import Surface
from gaze import FOCUS, VERSION


class Aperture:
    """Project through the skin onto the globe without relying on its pigment."""

    def __init__(self, actor):
        self.actor = actor
        self.rest = actor.transforms()[0]
        self.head = actor.nodes['head']
        self.eyes = [actor.nodes['globe_'+s] for s in ('l','r')]
        self.mm = actor.item['height']/1731.
        for node,attr,tri in actor.meshes():
            if node['name'].startswith('head_Portrait'):
                self.skin,self.face = attr,tri
            if node['name']=='head_Iris':
                self.globe = attr
                self.centre = []
                # In the packed circular grid, rings 0…9 cover pupil and
                # iris, ring 10 ends the light transition near the limbus.
                # Exclude both small glints from the aperture measurement.
                ring = np.full(len(attr['POSITION']),-1)
                for j in self.eyes:
                    ids = np.flatnonzero(attr['JOINTS_0'][:,0]==j)
                    ring[ids[:19*49]] = np.repeat(np.arange(19),49)
                    self.centre.append(ids[:49])
                ids = ring[tri]
                self.iris = tri[(ids>=0).all(1)&(ids<=10).all(1)]
                self.white = tri[(ids>=10).all(1)]
                expect(len(self.white) and len(self.iris),'Missing iris or sclera')

    def sample(self, xyz, rot, view, step=.20):
        """Test a 40 × 22 mm window at each pupil with the actual camera."""
        inverse = rot[self.head].T
        centre = xyz[self.head]

        def surface(attr):
            world = skinned(attr,self.rest,xyz,rot,slice(None))
            return (world-centre)@inverse.T@view[:3,:3]/self.mm

        face,eye = surface(self.skin),surface(self.globe)
        pupil = eye[self.centre].mean(1)
        # The window is in the camera orientation, through the centre of
        # each pupil. The projection remains perspective, even in close-up.
        u,h = np.meshgrid(np.arange(-20.,20.,step),np.arange(-11.,11.,step))
        grid = np.stack([u,h,h*0.],axis=-1)
        centres = (pupil[:,None,None,:]+grid).reshape(-1,3)
        observer = view[:3,3]@view[:3,:3]/self.mm
        start = np.tile(observer.astype('f'),(len(centres),1))
        rays = np.ascontiguousarray(centres-observer,'f')
        scene = Surface([(face,self.face),(eye,self.iris),(eye,self.white)])
        raw = Surface([(eye,self.iris)])

        def project(scene):
            hit = scene.scene.run(start,rays,output=True)
            return hit['geomID'].reshape(2,*u.shape)

        visible = project(scene)
        full = project(raw)==0
        mid = abs(u)<.45
        results = []
        for index in (0,1):
            exposed = visible[index]>0
            through = exposed & mid
            opened = float(exposed.sum(axis=0).max()*step)
            if not np.any(through):
                results.append(dict(opening=round(opened,2),top=None,bottom=None,iris=None))
                continue
            coloured = full[index] & mid
            above = h[coloured].max()-h[through].max()
            below = h[through].min()-h[coloured].min()
            area = np.sum(visible[index]==1)*100./exposed.sum()
            results.append(dict(opening=round(opened,2),top=round(float(above),2),
                                bottom=round(float(below),2),iris=round(float(area),2)))
        return results

    def on_stage(self, pose, view):
        """Sample the final world transforms acquired by speaker_review."""
        n = len(self.actor.doc['nodes'])
        xyz = np.zeros((n,3))
        rotation = np.broadcast_to(np.eye(3),(n,3,3)).copy()
        for name,values in pose.items():
            if name in self.actor.nodes:
                i = self.actor.nodes[name]
                mat = np.asarray(values).reshape(4,4).T
                xyz[i] = mat[:3,3]
                rotation[i] = mat[:3,:3]
        for j in ('head','lid_l','lid_r','globe_l','globe_r'):
            expect(j in pose,'Capture missing '+j)
        return self.sample(xyz,rotation,np.asarray(view).reshape(4,4).T)

    def front(self):
        p,r = self.actor.transforms('idle',sample_times=[.53])
        mid = (p[0,self.eyes].mean(0)-p[0,self.head])@r[0,self.head]
        view = np.eye(4)
        view[:3,3] = mid + [0.,0.,FOCUS]
        return self.sample(p[0],r[0],view)

def convergence(actor, clip, time):
    eyes = [actor.nodes['globe_'+s] for s in ('l','r')]
    head = actor.nodes['head']
    x,r = actor.transforms(clip,sample_times=time)
    local = r[:,head].transpose(0,2,1)
    rays = (local[:,None]@r[:,eyes])[:,:,:,2]
    directions = rays[:,:,0]/rays[:,:,2]
    spacing = np.einsum('fa,fa->f',x[:,eyes[0]]-x[:,eyes[1]],local[:,0])
    return (directions[:,1]-directions[:,0])/spacing


def compare(actor, reference):
    expect(actor.nodes==reference.nodes,'New joint or geometry node')
    expect(actor.meta==reference.meta,'Changed clip timing')
    keep = [j for k,j in actor.nodes.items() if not k.startswith(('globe_','lid_'))]
    for name in (None,*actor.meta):
        for a,b in zip(actor.transforms(name),reference.transforms(name)):
            expect(np.array_equal(a[:,keep],b[:,keep]),f'Unexpected change outside the eye rig in {name}')


def assess(actor, reference=None):
    gaze = actor.item.get('gaze',{})
    expect(gaze.get('version')==VERSION,'Incomplete gaze controls on '+actor.key)
    expect(gaze==actor.doc['asset']['extras'].get('gaze'),'Inconsistent gaze version')
    if reference:
        compare(actor,reference)
    rest = convergence(actor,'idle',[.53])[0]
    expect(abs(1./rest-FOCUS)<.02,'Check the listening distance')
    for clip,cue in actor.meta.items():
        if not clip.startswith('show_') and clip not in ('check_letter','return_purse','rub_coin','save_bowl'):
            continue
        focus = convergence(actor,clip,np.linspace(0.,cue['seconds'],37))
        expect(focus.min()>-.01,f'Outward gaze in {clip}')
        expect(focus.max()>1.,f'Prop glance too distant in {clip}')
    metrics = Aperture(actor).front()
    for eye in metrics:
        expect(4.<eye['opening']<9. and eye['iris'] is not None,'Resting eye aperture')
        expect(min(eye['top'],eye['bottom'])>=.35,'Exposed sclera above or below iris at rest')
    print(f'OK  {actor.key:<12s}  focus {1./rest:.3f} m, aperture '
          + ' / '.join(str(eye['opening']) for eye in metrics)+' mm',flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--folder',type=Path,default=OUTPUT)
    p.add_argument('--baseline',type=Path,help='Same cast and clips before changing eye performance')
    p.add_argument('--only',nargs='+')
    args = p.parse_args()

    def catalog(folder):
        return json.loads((folder/'manifest.json').read_text('utf8'))['assets']

    assets = catalog(args.folder)
    old = catalog(args.baseline) if args.baseline else {}
    roles = args.only or [k for k,d in assets.items() if d['kind']=='actor']
    expect(roles,'No named adults in this library')
    for role in roles:
        reference = File(args.baseline,role,old[role]) if args.baseline else None
        assess(File(args.folder,role,assets[role]),reference)


if __name__=='__main__':
    main()
