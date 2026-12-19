"""Fit the two hands of each fighter to the actual diameter of a wrapped grip.

Solve once on the right in grip space, then reflect the result into the left.
Local X crosses the palm, Y follows the shaft, Z points towards the fingers.
The fit uses millimetres and degrees. Runtime poses use metres and radians.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

from gltf import compact_weights
from kit import between, motion, unit


FINGERS = ('index','middle','ring','pinky','thumb')
NAMES = [f'{finger}_0{j}' for finger in FINGERS for j in (1,2,3)]
# Turn the thumb pad towards the fingers, spreading the roll along the
# second and third phalanges. The first phalanx stays against the palm.
THUMB_ROLL = np.radians([0.,-31.,-31.])


def directions(p):
    azimuth = np.vstack((p[2:14].reshape(4,3),p[18::2]))
    elevation = np.vstack((np.tile(p[14:18,None],(1,3)),p[19::2]))
    a,e = np.radians(azimuth),np.radians(elevation)
    return np.stack((np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)),axis=2)


def turn(a,b):
    """Short rotations between corresponding unit vectors."""
    v = np.cross(a,b)
    x,y,z = v.reshape(-1,3).T
    skew = np.zeros((len(x),3,3))
    skew[:,1,0],skew[:,0,1] = z,-z
    skew[:,2,0],skew[:,0,2] = -y,y
    skew[:,2,1],skew[:,1,2] = x,-x
    scale = np.maximum(1.e-8,1.+(a*b).sum(-1).reshape(-1,1,1))
    return (np.eye(3)+skew+(skew@skew)/scale).reshape(*a.shape[:-1],3,3)


class Pads:
    """Render just the hand skin during fitting. Keep the exported weights."""
    def __init__(self,outfit,offset,frame):
        rig,a = outfit.rig,outfit.a
        basis = frame[:,[0,2,1]]
        names = [name+'_r' for name in NAMES]
        indices = [rig.b[name] for name in names]
        _,v,w,*_ = outfit.buffers[outfit.pieces['visible'][0]]
        wrist = a.joint('hand_r')
        anchor = wrist+offset
        chosen = np.linalg.norm(v-wrist,axis=1)<.218
        joints,weights,_ = compact_weights(w[chosen])
        points = v[chosen]
        delta = (points[:,None,:]-rig.H[joints])@basis*1000.
        # Pack the fixed part of the skinning calculation into one matrix.
        # The proximal forearm can stay rigid during this local fit.
        coeff = np.zeros((len(points),len(indices),4))
        for j,bone in enumerate(indices):
            u,z = np.where(joints==bone)
            coeff[u,j,:3] = delta[u,z]*weights[u,z,None]/255.
            coeff[u,j,3] = weights[u,z]/255.
        fixed = 1.-coeff[:,:,3].sum(1)
        self.palm = ((points-anchor)@basis)*1000.*fixed[:,None]
        self.section = np.argmax(coeff[:,:,3],axis=1)
        self.section[coeff[:,:,3].max(1)<.5] = len(indices)
        self.skin = coeff.reshape(len(points),-1)
        self.base = ((rig.H[indices[::3]]-anchor)@basis)*1000.
        steps = np.diff(rig.H[indices].reshape(-1,3,3),axis=1)
        self.length = np.linalg.norm(steps,axis=2)*1000.
        axes = np.stack([a.joint(name,True)-a.joint(name) for name in names])
        self.original = (unit(axes)@basis).reshape(5,3,3)

    def posed(self,p):
        q = directions(p)
        rot = turn(self.original,q)
        rot[4] = Rotation.from_rotvec(q[4]*THUMB_ROLL[:,None]).as_matrix()@rot[4]
        transforms = np.empty((5,3,4,3))
        transforms[:,:,:3] = np.swapaxes(rot,-1,-2)
        transforms[:,0,3] = self.base
        reach = np.cumsum(q[:,:2]*self.length[:,:,None],axis=1)
        transforms[:,1:,3] = self.base[:,None,:]+reach
        points = self.skin@transforms.reshape(-1,3)+self.palm
        return points-[p[0],0.,p[1]]


@dataclass
class Handle:
    shift: np.ndarray
    direction: np.ndarray

    def anchor(self,offset,frame,side):
        sign = 1. if side=='_r' else -1.
        return offset+frame@[sign*self.shift[0],self.shift[1],0.]

    def curl(self,p,s,g,palm,frame,amount):
        """Turn each joint independently, retaining the original bone lengths."""
        a = p.rig.a
        for j,name in enumerate(NAMES):
            key = name+s
            original = a.joint(key,True)-a.joint(key)
            x,y,z = self.direction[j]
            goal = frame@[-g*x,z,y]
            target = between(unit(original),unit(goal),amount)
            rot = motion.vector_rotation(original,target)
            if j>=12:
                twist = unit(target)*(g*amount*THUMB_ROLL[j-12])
                rot = Rotation.from_rotvec(twist).as_matrix()@rot
            p.bone(key,palm@rot,world=True)


def fit(outfit,offset,frame,radius=16.94):
    """Find the smallest comfortable change from the initial loose grasp."""
    hand = Pads(outfit,offset,frame)
    # Parameters are two cross-section offsets, three azimuths per finger,
    # the four lateral spreads and an azimuth/elevation pair per thumb joint.
    thumb = np.array([[25.,14.,18.],[25.,29.,11.],[6.,29.,-4.]])
    angles = np.degrees(np.column_stack((
        np.arctan2(thumb[:,0],thumb[:,1]),
        np.arctan2(thumb[:,2],np.linalg.norm(thumb[:,:2],axis=1)))))
    spread = np.degrees(np.arctan([-.029,-.002,-.048,-.103]))
    base = np.r_[0.,0.,29.,78.,154.,63.,126.,185.,74.,119.,179.,70.,113.,154.,
                 spread,angles.ravel()]
    span = np.r_[15.,12.,np.tile([18.,26.,28.],4),np.full(4,7.),19.,12.,21.,11.,15.,16.]
    initial = np.r_[10.9,1.8,24.,68.,133.,56.,112.,160.,68.,104.,157.,58.,90.,130.,
                    spread,76.,26.,47.,18.,21.,-12.]
    # The thumb base stays clear. Encourage fingertip pressure more strongly
    # than knuckle pressure. The butt and the basket share the same grip.
    sections = [*range(12),13,14,15]
    goals = radius+np.array([12.,1.,0.,3.,0.,.5,3.,0.,0.,3.,.5,0.,.7,.1,.4])
    force = [.065,.34,.82,.16,.81,.75,.14,.72,.89,.085,.48,.82,.45,1.1,.8]
    def error(p):
        v = hand.posed(p)
        radial = np.hypot(v[:,0],v[:,2])
        nearest = np.full(16,np.inf)
        np.minimum.at(nearest,hand.section,radial)
        pressure = np.minimum(0.,radial-radius-.08)
        joints = p[2:14].reshape(4,3)
        bend = np.diff(joints,axis=1)
        # A small separating plane keeps the thumb from crossing the middle
        # finger. Reserve space under the palm for the worn linen winding.
        opposing = v@[.12,.36,-1.]
        gap = opposing[hand.section==14].min()-opposing[hand.section==5].max()
        # Draw the outer fingers together as the pads take the weight.
        pads = v[hand.section==5].mean(0)-v[hand.section==14].mean(0)
        return np.concatenate((
            (p[14:18]-[-2.1,-.9,1.48,6.1])*.95,
            [.6*max(np.linalg.norm(pads)-26.,0.)],
            (p[[0,18,19]]-[11.98,76.,26.])*[6.,.73,.54],
            [np.minimum(0.,gap-1.25)*3.7],
            np.maximum(joints[2:,0]-[54.,59.],0.)*.58,
            pressure*1.65,(p-base)/span,(nearest[sections]-goals)*force,
            np.maximum(bend-[97.,77.],0.).ravel()*.46,
            np.minimum(bend-[23.,19.],0.).ravel()*.29))
    lower,upper = base-span*2.,base+span*2.
    lower[:2],upper[:2] = [5.,-14.],[15.,9.]
    result = least_squares(error,initial,bounds=(lower,upper),max_nfev=160,
                           ftol=3.e-6,xtol=1.e-6,gtol=3.e-6)
    values = np.round(result.x,1)
    return Handle(np.round(result.x[:2],2)*.001,directions(values).reshape(-1,3))
