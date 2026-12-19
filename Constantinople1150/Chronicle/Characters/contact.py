"""Measure presentation grips on the exact skin and prop triangles in the GLBs.

Like District's gripcheck, this samples contact by ray tracing from mesh
vertices. Multiple short directions work on the board and tablet as well as
on a convex loaf. The result estimates local gaps. It cannot establish that
every point inside a triangle is clear of the article.
"""
from itertools import product

from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
import numpy as np


class Article:
    def __init__(self, model):
        self.scene = rtcore_scene.EmbreeScene()
        self.meshes = []
        xyz,rot = model.transforms()
        for node,attr,faces in model.meshes():
            i = model.nodes[node['name']]
            points = attr['POSITION'] @ rot[0,i].T+xyz[0,i]
            self.meshes.append(TriangleMesh(self.scene,points.astype('f'),faces.astype('i')))
        directions = np.array([p for p in product((-1.,0.,1.),repeat=3) if any(p)])
        self.rays = directions/np.linalg.norm(directions,axis=1)[:,None]
        self.sheet = model.key.startswith('selvedge')

    def gaps(self, points):
        directions = np.tile(self.rays,(len(points),1)).astype('f')
        origins = np.repeat(points,len(self.rays),axis=0).astype('f')
        hit = self.scene.run(origins,directions,output=True)
        valid = hit['geomID']>=0
        length = np.where(valid,hit['tfar'],np.inf)
        nearest = length.reshape(len(points),-1).argmin(1)+np.arange(len(points))*len(self.rays)
        # Back-face hits on a solid estimate penetration. Either face of the
        # thin tape is a valid contact, including the individual frays.
        if self.sheet:
            return length[nearest]
        behind = (hit['Ng'][nearest]*directions[nearest]).sum(1)>0.
        signed = np.where(valid[nearest] & behind,-1.,1.)
        return length[nearest]*signed


class Hands:
    def __init__(self, actor, rest):
        self.item = actor.nodes['item']
        v,j,w = [],[],[]
        for node,attr,_ in actor.meshes():
            if node['extras']['view']=='arms' and node['extras']['finish'].startswith('Portrait'):
                v.append(attr['POSITION'])
                j.append(attr['JOINTS_0'])
                w.append(attr['WEIGHTS_0'])
        joints = np.vstack(j)
        hand = {i for name,i in actor.nodes.items() if
                name.startswith(('hand_','thumb_','index_','middle_','ring_','pinky_'))}
        active = np.isin(joints[:,0],list(hand))
        self.j = joints[active]
        self.w = np.vstack(w)[active]/255.
        self.p = np.vstack(v)[active,None,:]-rest[0,self.j]
        self.tips = {}
        for digit in ('thumb','index'):
            for side in ('l','r'):
                name = f'{digit}_03_{side}'
                subset = self.j[:,0]==actor.nodes[name]
                if np.count_nonzero(subset)<10:
                    raise ValueError('Missing fingertip skin on '+name)
                self.tips[name] = subset

    def relative(self, xyz, rot, frame):
        at = xyz[frame,self.j]+np.einsum('vjad,vjd->vja',rot[frame,self.j],self.p)
        skin = np.sum(self.w[:,:,None]*at,axis=1)
        return (skin-xyz[frame,self.item]) @ rot[frame,self.item]

    def test(self, xyz, rot, meta, article, full=False):
        hold = round(meta['hold']/meta['seconds']*(len(xyz)-1))
        worst = 0.
        for frame in range(len(xyz)) if full else (0,hold,len(xyz)-1):
            skin = self.relative(xyz,rot,frame)
            for key in meta['props']:
                gaps = article(key).gaps(skin)
                if gaps.min()<-.0035:
                    raise ValueError(f'Hand passes {-1000*gaps.min():.1f} mm through {key} at frame {frame}')
                for tip,subset in self.tips.items():
                    gap = gaps[subset].min()
                    if gap>.0035:
                        raise ValueError(f'{tip} is {gap*1000:.1f} mm off {key} at frame {frame}')
                    worst = max(worst,abs(gap))
        return worst
