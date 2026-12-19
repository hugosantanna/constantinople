"""A camera-relative pair of arms sharing the traveller's hands and sockets.

A literal camera at the eyes makes the hand disappear under the frame. Moving
the whole world actor leaves detached shoulders on-screen. Keep the elbow,
wrist and finger tracks intact and pivot each arm around a camera-space root.
"""
from __future__ import annotations

from math import cos, sin, tau
from types import SimpleNamespace

import numpy as np
from scipy.spatial.transform import Rotation

from gltf import Model
from kit import LR, angle
from performance import DUEL, beat, socket


def arm_joints(rig):
    include = {0}
    for i,name in enumerate(rig.names):
        if name.startswith('upperarm_') or rig.P[i] in include - {0}:
            include.add(i)
    return np.array(sorted(include),dtype='i')


class FirstPerson:
    def __init__(self, o):
        source = o.rig
        self.k = o.k
        self.selection = arm_joints(source)
        names = [source.names[i] for i in self.selection]
        lookup = {key:i for i,key in enumerate(names)}
        origin = source.H[source.b['head']]-[0.,0.,.036*o.k]
        heads = source.H[self.selection]-origin
        heads[0] = 0.
        parents = np.array([lookup.get(source.names[source.P[i]],0) for i in self.selection],dtype='i')
        parents[0] = -1
        delta = heads-heads[parents]
        delta[0] = 0.
        rig = SimpleNamespace(H=heads, names=names, b=lookup, P=parents, offsets=delta)
        self.origin = origin
        self.model = Model('player_view')
        self.model.skin(rig,{'grip'+side:socket(source,side) for side,_ in LR})
        self.right = [i for i,key in enumerate(names) if key.endswith('_r')]
        self.ready = None

    def mesh(self, material, v, w, uv, f, c, n):
        weights = w[:,self.selection].copy()
        for s,g in LR:
            # Sleeve caps used the clavicle on the third-person skeleton.
            # Wrap them onto the corresponding shoulder of this shorter rig.
            mask = g*v[:,0]>0.
            missing = 1.-weights[mask].sum(1)
            weights[mask,self.model.rig.b['upperarm'+s]] += np.maximum(0.,missing)
        self.model.primitive('arms_'+material,material,v-self.origin,weights,uv,f,c,n,view='arms')

    def sample(self, name, t, pose, local):
        armature = self.model.rig
        sample = local[self.selection].copy()
        sample[0] = [0.,0.,0.,1.,0.,0.,0.]
        cycle = sin(tau*t)
        for side,sign in LR:
            shoulder = 'upperarm'+side
            root = armature.b[shoulder]
            basis = pose.R[pose.rig.b[shoulder]]
            offset = np.array([sign*.21,.032,-.138])
            pitch, yaw, roll = 0.,0.,0.
            if name in DUEL:
                pitch = 19. if sign<0 else (25. if name.startswith('armed_') else 6.)
                if sign<0:
                    if name=='attack':
                        pitch -= 7.6*beat(t,.10,.423,.61,.968)
                    if name=='heavy':
                        pitch -= 22.*beat(t,.043,.329,.373,.522)
                        pitch -= 6.1*beat(t,.351,.48,.691,.949)
                    if name=='guard':
                        pitch = 15.
                    if name=='dodge':
                        pitch -= 9.*beat(t,.018,.27,.58,.967)
                    if name=='hit':
                        roll += 9.*beat(t,.04,.25,.438,.872)
                else:
                    pitch += 5.*float(name=='guard')
                    pitch -= 7.*float(name=='yield')*beat(t,.24,.48,.81,1.16)
                if name.startswith('armed_') and sign<0:
                    # Restrict motion at the edge of the player's view. Keep
                    # the grip while the world model takes the longer stride.
                    gain = 1. if name.endswith('run') else .52
                    sample[self.right] = self.ready[self.right]
                    basis = Rotation.from_quat(self.ready[root,:4]).as_matrix()
                    pitch = gain*4.6*cos(2*tau*t-.26)
                    roll += gain*3.8*cycle
                    yaw += gain*2.1*sin(tau*t-.17)
                    offset += gain*np.array([.013*cycle,.009*cycle,.014*cos(2*tau*t-.5)])
            elif name=='run':
                pitch = 23.
            elif name=='walk':
                pitch = 13.
            elif name=='interact':
                pitch = 39.*beat(t,.04,.373,.68,.982)
            elif name=='point':
                pitch = 26.*beat(t,.066,.318,.674,.961)
            elif name=='inspect':
                pitch = 46.*beat(t,.04,.355,.68,.982)
            elif name=='talk':
                pitch = 25.
            turn = angle(yaw) @ angle(roll,'Y') @ angle(pitch,'X')
            sample[root,:4] = Rotation.from_matrix(turn @ basis).as_quat()
            sample[root,4:] = offset * (100.*self.k)
        if name=='ready' and t==0.:
            self.ready = sample.copy()
        return sample

    def save(self):
        return self.model.save(kind='view', source='player', anchor='camera',
                               sockets=['grip_r','grip_l'])
