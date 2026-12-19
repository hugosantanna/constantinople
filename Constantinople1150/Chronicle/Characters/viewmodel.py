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
import carry
import defence
import drill
import post


def pair_mount(name, t, pose, k):
    """Both shoulder roots share one transform so the palms cannot shear apart."""
    middle = .5*(pose.pos('upperarm_r')+pose.pos('upperarm_l'))
    pitch = 16.5
    lateral = -.056
    forward = .042
    low = -.086
    if name=='guard':
        pitch,lateral = 9.,-.012
    elif name=='attack':
        throw = beat(t,.156,.428,.627,.88)
        pitch -= 12.6*throw
        lateral += .045*throw
        low += .015*throw
        forward -= .086*throw+.049*beat(t,.033,.139,.252,.357)
    elif name=='heavy':
        loft = beat(t,.071,.274,.361,.476)
        throw = beat(t,.358,.476,.669,.874)
        pitch -= 31.*loft+11.6*throw
        lateral += .105*throw
        low += .022*throw
        forward -= .093*throw+.052*beat(t,.031,.126,.295,.422)
    elif name.startswith('armed_'):
        pitch += 3.5
    elif name=='dodge':
        forward -= .052*beat(t,.035,.18,.71,.955)
    elif name=='hit':
        pitch -= 5.*beat(t,.04,.24,.541,.832)
    elif name=='yield':
        pitch -= 16.*beat(t,.32,.59,.927,1.3)
    return middle,angle(pitch,'X'),k*np.array([lateral,forward,low])


def arm_joints(rig):
    include = {0}
    for i,name in enumerate(rig.names):
        if name.startswith('upperarm_') or rig.P[i] in include - {0}:
            include.add(i)
    return np.array(sorted(include),dtype='i')


class FirstPerson:
    def __init__(self, o, folder=None, item=None):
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
        self.model = Model('player_view',folder)
        slots = {'grip'+side:socket(source,side) for side,_ in LR}
        if item is not None:
            slots['item'] = item
        self.sockets = ['grip_r','grip_l']+(['item'] if item is not None else [])
        self.model.skin(rig,slots)
        self.right = [i for i,key in enumerate(names) if key.endswith('_r')]
        self.ready = None

    def mesh(self, material, v, w, uv, f, c, n, *, target=None):
        weights = w[:,self.selection].copy()
        for s,g in LR:
            # Sleeve caps used the clavicle on the third-person skeleton.
            # Wrap them onto the corresponding shoulder of this shorter rig.
            mask = g*v[:,0]>0.
            missing = 1.-weights[mask].sum(1)
            weights[mask,self.model.rig.b['upperarm'+s]] += np.maximum(0.,missing)
        (target or self.model).primitive('arms_'+material,material,v-self.origin,weights,uv,f,c,n,view='arms')

    def sample(self, name, t, pose, local, *, anchor=None):
        armature = self.model.rig
        sample = local[self.selection].copy()
        sample[0] = [0.,0.,0.,1.,0.,0.,0.]
        if name.startswith('staff_') or name in defence.CLIPS or name in post.PLAYER:
            if name in drill.CLIPS:
                pivot,turn,offset = drill.mount()
            elif name in post.PLAYER:
                pivot,turn,offset = post.mount(pose,name,t,self.k)
            elif name in defence.CLIPS:
                pivot,turn,offset = defence.mount(pose,name,t,self.k,anchor)
            else:
                pivot,turn,offset = pair_mount(name[6:],t,pose,self.k)
            for side,_ in LR:
                shoulder = 'upperarm'+side
                root = armature.b[shoulder]
                basis = pose.R[pose.rig.b[shoulder]]
                sample[root,:4] = Rotation.from_matrix(turn @ basis).as_quat()
                sample[root,4:] = 100.*(offset+turn@(pose.pos(shoulder)-pivot))
            return sample
        cycle = sin(tau*t)
        for side,sign in LR:
            shoulder = 'upperarm'+side
            root = armature.b[shoulder]
            basis = pose.R[pose.rig.b[shoulder]]
            offset = np.array([sign*.21,.032,-.138])
            pitch, yaw, roll = 0.,0.,0.
            if name in carry.CLIPS and sign<0:
                turn,offset = carry.mount(pose,self.k)
                sample[root,:4] = Rotation.from_matrix(turn @ basis).as_quat()
                sample[root,4:] = 100.*offset
                continue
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

    def save(self,appearance,swatches):
        return self.model.save(kind='view', source='player', anchor='camera',
                               appearance=appearance,swatches=swatches,sockets=self.sockets)
