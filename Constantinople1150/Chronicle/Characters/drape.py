"""Fit the lower tunic to the actor in every pose, without a runtime solver.

The District figures expose eight panels below the belt. A longer split step
can move the knees well outside that rest shape. Fit a stack of rings around
the moving leg capsules and share the result with braid, apron and repairs.
The rig stores the result as ordinary skin transforms. The solve is stateless
so a loop closes exactly and an editor can scrub poses in either direction.
"""
from __future__ import annotations

from math import ceil, tau

import numpy as np

from kit import ease

COUNT = 16
ANGLES = np.arange(COUNT) * tau / COUNT
RADIAL = np.stack((np.sin(ANGLES), np.cos(ANGLES)), axis=1)
PLANES = np.maximum(RADIAL @ RADIAL.T, 1.e-6)


def reserve(o, names, rest, parent):
    """Extend the glTF rig. Skin indices switch to 16 bits above joint 255."""
    h = o.rig
    n = len(names)
    first = len(h.H)
    for j, name in enumerate(names):
        if name in h.b:
            raise ValueError('Duplicate drape node ' + name)
        h.names.append(name)
        h.b[name] = j + first
    h.P = np.r_[h.P, np.full(n, h.b[parent], dtype='i')]
    h.H = np.vstack([h.H, rest])
    h.offsets = np.vstack([h.offsets, rest - h.H[h.b[parent]]])
    for i,(m,v,w,t,f,c,N) in enumerate(o.buffers):
        extended = np.pad(w.astype('f', copy=False), ((0,0), (0,n)))
        o.buffers[i] = m,v,extended,t,f,c,N
    return np.arange(first,first+n)


def capsules(p):
    """Representative 3D discs along each trouser leg, heel and raised toe."""
    scale = p.rig.k
    hips, knees, feet = (np.stack([p.pos(name + side) for side in ('_l','_r')])
                         for name in ('thigh','calf','foot'))
    foot_orientation = p.R[[p.rig.b['foot_l'], p.rig.b['foot_r']]]
    shoe = np.stack((foot_orientation @ [0,.086,-.019], foot_orientation @ [0,.163,-.039])) * scale
    centres = np.concatenate((np.linspace(hips,knees,10),
                              np.linspace(knees,feet,11)[1:], feet[None]+shoe))
    widths = np.array([.085,.083,.083,.082,.081,.078,.074,.069,.066,.064,
                       .067,.073,.074,.073,.070,.066,.064,.062,.059,.055,.060,.047])
    return centres, widths * scale


class Drape:
    def __init__(self, o):
        self.k = k = o.k
        self.pelvis = h = o.rig.b['pelvis']
        self.hip = o.rig.H[h]
        # Sample the actual circumference, preserving author changes to the cut.
        m,v,w,t,f,c,n = o.buffers[o.pieces['tunic'][0]]
        grid = v.reshape(-1, int(f[0,2]), 3)[:,:-1,:]
        centre = grid.mean(1)
        width = np.sqrt(2. * ((grid - centre[:,None])**2).mean(1))
        low = centre[0,2]
        high = self.hip[2] + .053*k
        rows = max(4, 1 + ceil((high-low)/(.141*k)))
        self.z = np.linspace(high,low,rows)
        self.fall = (high - self.z)/(high-low)
        self.cy = np.interp(self.z, centre[:,2], centre[:,1])
        cross = np.stack([np.interp(self.z, centre[:,2], width[:,i]) for i in (0,1)],axis=1)
        self.radius = 1. / np.linalg.norm(RADIAL / cross[:,None,:],axis=2)
        points = np.empty((rows,COUNT,3))
        points[:,:,:2] = RADIAL * self.radius[:,:,None]
        points[:,:,1] += self.cy[:,None]
        points[:,:,2] = self.z[:,None]
        self.rest = points
        names = [f'skirt_{i:02}_{j:02}' for i in range(rows) for j in range(COUNT)]
        self.index = reserve(o,names,points.reshape(-1,3),'pelvis').reshape(rows,COUNT)
        panels = [o.rig.b[f'fold_{i}'] for i in range(8)]
        # Derive angle from the original eight weights. Embroidered trim lies
        # slightly above the cloth and must follow the same seam, not drift.
        for mat,v,w,t,f,c,n in o.buffers:
            old = w[:,panels]
            live = np.flatnonzero(old.sum(1) > 1.e-6)
            if not len(live):
                continue
            nx,ny = (old[live] @ RADIAL[::2]).T
            x = (np.arctan2(nx,ny) * (COUNT/tau)) % COUNT
            y = np.clip((high - v[live,2]) * ((rows-1)/(high-low)),0.,rows-1.)
            i,j = y.astype(int),x.astype(int)
            w[live] = 0.
            for ri,rv in ((i,1.-(y-i)), (np.minimum(i+1,rows-1),y-i)):
                for ci,cv in ((j,1.-(x-j)), (j+1,x-j)):
                    w[live,self.index[ri,ci%COUNT]] += rv*cv

    def fit(self,p):
        k = self.k
        legs,width = capsules(p)
        root = p.J[self.pelvis]
        hips = p.R[self.pelvis]
        # The cloth hangs under gravity instead of following every pelvic tilt.
        yaw = np.arctan2(hips[1,0], hips[0,0])
        sn,cs = np.sin(yaw),np.cos(yaw)
        rotation = np.array([[cs,-sn],[sn,cs]])
        rays = RADIAL @ rotation.T
        drop = self.fall
        lift = (legs[9,:,2].max() - p.rig.a.joint('calf_l')[2] - (root[2]-self.hip[2]))/k
        flex = ease((lift - .041)/.2)
        split = ease((abs(legs[19,0,1]-legs[19,1,1])/k - .21)/.72)
        z = self.z + (root[2] - self.hip[2])*(1.-.32*drop)
        long = ease((.583 - self.z[-1]/k)/.39)
        z += k * (.086*flex + .044*split + .035*long*split) * drop**1.5
        z += k * long * .106 * flex * drop**2
        # Centre each ring between the two legs with some lag below the knee.
        centre = root[:2] + (self.cy - self.hip[1])[:,None] * rotation[:,1]
        nearest = np.abs(legs[None,:,:,2] - z[:,None,None])
        mix = np.exp(-np.square(nearest/(.098*k)))
        mean = np.einsum('ijl,jlc->ilc',mix,legs[:,:,:2]) / np.maximum(mix.sum(1)[:,:,None],1.e-6)
        shift = (mean.mean(1)-centre)*(.59*ease(drop/.51))[:,None]
        centre += np.clip(shift, -.08*k, .12*k)
        # Enclose the capsules with sixteen supporting planes. Intersect a
        # radial ray with that polygon for each sector of the dress pattern.
        limit = width[None,:,None] + .034*k
        dz = np.maximum(0., nearest - .034*k)
        safe = np.sqrt(np.maximum(0., limit**2-dz**2))
        # Taper the residual outside each slice for continuous motion.
        outside = np.maximum(0., dz-limit)
        safe = np.where(dz<limit*.72, safe, .694*limit - 1.037*(dz-.72*limit) - outside*.74)
        projections = legs[:,:,:2] @ rays.T
        support = (projections[None] + safe[:,:,:,None]).max(axis=(1,2)) - centre @ rays.T
        support = np.maximum(support, self.radius*.84)
        want = (support[:,None,:] / PLANES).min(axis=2)
        # Hem allowance and a bias cut distribute tension along the warp.
        extra = np.maximum(0., want - self.radius)
        for i in range(1,len(extra)):
            extra[i] = np.maximum(extra[i], extra[i-1] - .047*k)
        for i in range(len(extra)-2,0,-1):
            extra[i] = np.maximum(extra[i], extra[i+1] - .087*k)
        for _ in range(2):
            smooth = .48*extra + .26*np.roll(extra,1,axis=1) + .26*np.roll(extra,-1,axis=1)
            extra = np.maximum(.957*extra, smooth)
        extra[0] = 0.
        # Keep the top pin continuous across the belt. A small roll is enough
        # for the lower folds to catch changing light during a stride.
        target = np.empty_like(self.rest)
        target[:,:,:2] = centre[:,None,:] + rays * (self.radius+extra)[:,:,None]
        target[:,:,2] = z[:,None]
        fixed = root + (self.rest - self.hip) @ hips.T
        blend = ease(drop/.38)[:,None,None]
        target = fixed + blend*(target - fixed)
        p.J[self.index] = target
        p.hold[self.index] = True
        # Orient each weave patch in its new tangent plane without changing
        # the scale of the embroidery or the phase of the fine pleats.
        relief = np.gradient(extra, self.z, axis=0)
        twist = (np.roll(extra,-1,axis=1)-np.roll(extra,1,axis=1))/(2*tau/COUNT)
        turns = -np.arctan2(twist,self.radius+extra) * .6 + yaw
        slope = -np.arctan(relief) * .64
        side = np.stack([np.cos(turns - ANGLES), np.sin(turns - ANGLES),
                         np.zeros_like(slope)],axis=2)
        radial = np.stack([-side[:,:,1],side[:,:,0],np.zeros_like(slope)],axis=2)
        vertical = np.array([0.,0.,1.])
        up = vertical * np.cos(slope)[:,:,None] - radial * np.sin(slope)[:,:,None]
        basis = np.stack([side, np.cross(up,side), up],axis=-1)
        base = np.stack([np.stack([np.cos(ANGLES), -np.sin(ANGLES), np.zeros(COUNT)],axis=1),
                         np.stack([np.sin(ANGLES), np.cos(ANGLES), np.zeros(COUNT)],axis=1),
                         np.broadcast_to(vertical,(COUNT,3))],axis=1)
        p.R[self.index] = basis @ base
        p.R[self.index[0]] = hips
        return p
