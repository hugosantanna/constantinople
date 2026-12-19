"""Spread pronation along the forearm between a solved elbow and hand.

A single hand transform concentrates the entire roll into a few vertices
around the cuff. Two axial controls preserve the separate palm and elbow
solutions and travel with the same shortened rig in first person.
"""
from math import atan2, pi

import numpy as np
from scipy.spatial.transform import Rotation

from drape import reserve
from kit import LR, ease, unit

FRACTIONS = (.43,.91)


def names(side):
    return ['forearm_roll_1'+side,'forearm_roll_2'+side]


def equip(o):
    rig = o.rig
    for side,_ in LR:
        elbow = 'lowerarm'+side
        base = rig.H[rig.b[elbow]]
        axis = rig.H[rig.b['hand'+side]]-base
        points = base+np.outer(FRACTIONS,axis)
        first,second = reserve(o,names(side),points,elbow)
        for mat,vertices,w,*_ in o.buffers:
            share = w[:,rig.b[elbow]]
            active = share>0.
            if not active.any():
                continue
            t = (vertices[active]-base)@axis/(axis@axis)
            # Woven sleeves turn less than the skin underneath them.
            if mat!=o.skin:
                t *= .71
            a,b = ease((t-.045)/.471),ease((t-.516)/.464)
            w[active,first] = share[active]*(a-b)
            w[active,second] = share[active]*b
            share[active] *= 1.-a


def fit(p):
    rig = p.rig
    for side,_ in LR:
        elbow,hand = (rig.b[q+side] for q in ('lowerarm','hand'))
        axis = unit(rig.H[hand]-rig.H[elbow])
        q = Rotation.from_matrix(p.R[elbow].T@p.R[hand]).as_quat()
        twist = (2.*atan2(q[:3]@axis,q[3])+pi)%(2.*pi)-pi
        for name,weight in zip(names(side),FRACTIONS):
            p.bone(name,Rotation.from_rotvec(axis*(twist*weight)).as_matrix())
    return p
