"""Finish the named cast's skin, iris and reflections on the district material charts.

District coordinates run X across the head, Y forward and Z up. The sampling
and optical alignment leave the skin topology and every joint unchanged.
"""
from __future__ import annotations

import cv2
import numpy as np
from scipy.spatial.transform import Rotation

from kit import ease
import groom


def sample_mask(chart, sx, sy, faces):
    """Filter wrinkle colour over the projected area of each skin vertex."""
    points = np.stack((sx,sy),axis=1).astype('f')
    a,b,c = points[faces].transpose(1,0,2)
    u,v = (b-a).T,(c-a).T
    area = np.abs(u[0]*v[1]-u[1]*v[0])/6.
    total = np.bincount(faces.ravel(), np.repeat(area,3), minlength=len(points))
    # The expression chart is a planar projection, so adjacent triangles
    # may map to one pixel. Use the finest level there. On wide patches a
    # tiny freckle sampled once can tint a whole region like a bruise.
    mip = np.clip(np.log2(np.maximum(1.,np.sqrt(total)*.48)),0.,5.)
    result = np.zeros((len(points),3))
    for level in range(6):
        if level:
            chart = cv2.pyrDown(chart)
        weight = np.clip(1.-abs(mip-level),0.,1.)
        idx = np.flatnonzero(weight>0.)
        if len(idx):
            uv = points[idx]/(1<<level)
            vals = cv2.remap(chart,uv[:,None,:],None,cv2.INTER_LINEAR,
                             borderMode=cv2.BORDER_REPLICATE)
            result[idx] += vals[:,0]*weight[idx,None]
    return result


def alignment(o):
    """Fit the iris to the available opening on this particular adult head.

    All source globes start 2.48 mm below their joint. The eyelid opening
    sits still lower on some faces. Taking the midpoint across both fitted
    rims avoids an upward stare, especially when looking up from a nod.
    """
    face = groom.Shell(o.buffers[o.pieces['visible'][0]])
    middle = []
    for i,eye in enumerate(o.a.eye):
        x,high,low = groom.rims(o,face,eye,i,1. if eye[0]>0 else -1.)
        middle.append(np.mean((high+low)[np.abs(x)<1.55])*.5)
    shift = round(float(np.clip(-2.12-np.mean(middle),0.,1.56)),2)
    # The upper lid descends slightly in every listening pose. Centre the
    # pupil a fraction below the open guide so it stays below that lid.
    return Rotation.from_rotvec([-shift/15.4,0.,0.]).as_matrix()


def iris(o):
    """Shade the limbus and corners while retaining radial iris colour."""
    turn = alignment(o)
    for i,eye in enumerate(o.a.eye):
        centre = eye - [0.,0.,.00248*o.k]

        def align(idx,color):
            mat,v,w,uv,f,c,n = o.buffers[idx]
            o.buffers[idx] = mat,centre+(v-centre)@turn.T,w,uv,f,color,n@turn.T

        key,glint = o.pieces['eyes'][2*i:2*i+2]
        _,v,_,_,_,col,_ = o.buffers[key]
        if len(v)!=19*49:
            raise ValueError('Check the fitted portrait globe')
        rgb = col.copy().reshape(19,49,3)
        dx,_,dz = ((v-centre)*1000./o.k).reshape(19,49,3).transpose(2,0,1)
        below = ease((.9-dz)/5.)
        rgb[4:8] *= (1.13+.28*below[4:8])[...,None]
        # The limbus grades into the whites over roughly a millimetre.
        rgb[8] = .78*rgb[8]+.31*rgb[7]
        rgb[9] = .71*rgb[9]+.29*rgb[10]*.16
        rgb[10] *= .32
        rgb[11] *= .69
        rgb[12:] *= .76
        edge = ease((abs(dx)-6.5)/7.1)
        upper = ease((dz+.8)/6.1)
        rgb[10:] *= (1.-.44*edge[10:]-.17*upper[10:])[...,None]
        rgb[10:] *= np.array([1.,.98,.975])
        align(key,rgb.reshape(-1,3))
        # The material adds a moving highlight. Keep the two small painted
        # reflections subordinate and unequal, including in soft shade.
        for j,amount in ((glint,.66),(o.pieces['sheen'][i],.23)):
            align(j,o.buffers[j][5]*amount)
