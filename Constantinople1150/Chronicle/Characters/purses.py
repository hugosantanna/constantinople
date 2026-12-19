"""Two undyed leather purses tied in exactly the same way.

The weight of the second one fills the lower folds and broadens its base.
The neck, knot, loop, strands and the two cut ends use the same pattern.
Coordinates below are in mm, in District axes. The origin is the middle
of the evidence so the player can inspect both with one camera setup.
"""
from __future__ import annotations

from math import pi, tau

import numpy as np
from scipy.interpolate import PchipInterpolator

from kit import colour, unit
from props import Stock


PURSES = ('purse_light','purse_heavy')
PINCH = np.array([.041, .020, .029])
BASE = -.052
FLAX = (0xe8ce96,0xb38c58,0xf7deb0)


def bag(heavy):
    # Height, width, depth, gather amplitude, colour to show through wear.
    # Follow the outside from the base seam, curl over the rim and finish
    # in shadow inside the cinched opening.
    sections = [
        (-52., .13,.12,.0,.57),
        (-52.,11., 9.,.04,.72),
        (-50.,24.,19.,.27,.98),
        (-47.,32.,24.,.55,1.1),
        (-42.,37.,27.,.96,.78),
        (-39.,38.3,27.9,.99,1.14),
        (-35.,39.,28.6,1.12,.83),
        (-29.,40.,29.1,1.46,.97),
        (-17.,39.3,27.,1.89,.96),
        (-6.,35.,23.,2.8,.94),
        (6.,28.,18.8,3.24,.99),
        (16.,20.,14.8,2.61,1.01),
        (20.,16.2,12.7,1.72,.8),
        (23.,14.1,11.7,.79,.58),
        (26.,13.9,11.5,.62,.65),
        (29.,14.3,11.9,.86,.58),
        (32.,16.1,12.3,1.4,.76),
        (36.,18.7,13.2,2.06,.98),
        (42.,23.2,15.9,3.22,1.24),
        (46.,25.,17.9,3.97,1.34),
        (46.7,24.,17.,3.75,1.68),
        (45.9,23.1,16.2,3.7,.88),
        (42.,21.8,14.1,3.16,.65),
        (31.,13.4,10.1,.96,.24),
        (25.,9.,6.,.46,.19),
        (24.,.17,.16,.0,.14)]
    spline = PchipInterpolator(np.arange(len(sections)),sections,axis=0)

    def cut(t,a):
        z,rx,ry,width,wear = np.moveaxis(spline(t),-1,0)
        basin = np.clip((20.-z)/32.,0.,1.)*np.clip((z+52.)/9.,0.,1.)
        if heavy:
            rx,ry = rx+7.6*basin,ry+9.4*basin
            width *= 1.-.32*basin
        # A little extra material caught in the two tight creases at each side.
        phase = 8.*a+.078*z+.32*np.sin(5.*a+.056*z)+.52*np.cos(3.*a-.026*z)
        pleat = np.sin(phase)+.55*np.cos(2.*phase+.44)+.49*np.sin(5.*a+.3)
        r = width*pleat
        # Worn, softened edges of partially overlapping stacks of small coins.
        coins = 0.
        for az,h in ((.37,-24.),(1.19,-35.),(1.85,-27.),(2.18,-19.),(4.42,-29.),(5.3,-26.)):
            radius = np.hypot(69.*np.sin(.5*(a-az)),z-h)
            coins += np.exp(-.013*radius**2)+.48*np.exp(-.32*(radius-7.2)**2)
        r += (.83+.5*heavy)*coins*basin
        rim = np.clip((z-32.)/14.,0.,1.)
        uneven = rim*(1.91*np.cos(4.*a)+2.41*np.sin(3.*a-.3))
        sway = basin*(1.2*np.cos(3.*a+.044*z)+1.05*np.sin(2.*a))
        x = np.cos(a)*(rx+r)+sway
        y = np.sin(a)*(ry+r)+.43*sway
        v = np.stack([x,y,z+uneven+.35*sway],-1)
        shade = (1.+.124*pleat+.052*np.cos(3.*a+.17*z))*wear
        return v,shade
    return cut


def hide(item,heavy):
    shape = bag(heavy)
    a = np.linspace(0.,tau,104,endpoint=False)[None,:]
    t = np.linspace(0,25,58)[:,None]
    v,shade = shape(t,a)
    tones = colour(0xc28250)*shade[...,None]
    item.sheet('WrappedHide',v*.001,'stock',tones,scale=.118)
    # A separate piece cut for the bottom, with an uneven foot seam.
    a = np.linspace(0.,tau,185)
    def point(u,h,r):
        p,_ = shape(h+.096*np.sin(2.*u+.6),u)
        normal = np.stack([np.cos(u),np.sin(u),0.*u-.37],-1)
        return (p+np.asarray(r)[...,None]*normal)*.001
    path = point(a,4.56,.44)
    item.tube('WrappedHide',path,'stock',.00086,0x63361f,n=5)
    for i in range(46):
        f = np.linspace(0.,1.,6)
        u = tau*(i+.19+.63*f)/46.
        z = 4.96+.15*f+.044*np.sin(12.*u)
        path = point(u,z,.16+.79*np.sin(pi*f))
        item.tube('Thread',path,'stock',.00044,0xd7ab70,n=4)


def twist(item,controls,rad=1.91,fray=False):
    """Three plies with a constant lay along the measured cord."""
    pts = np.asarray(controls)
    dist = np.r_[0.,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    t = np.linspace(0.,dist[-1],max(17,round(1.03*dist[-1])))
    path = PchipInterpolator(dist,pts,axis=0)(t)
    tangent = unit(np.gradient(path,axis=0))
    # Project the first normal as we follow the centre line. A fixed world
    # axis flips abruptly where the loop doubles back toward the knot.
    across = np.empty_like(path)
    across[0] = np.eye(3)[np.argmin(abs(tangent[0]))]
    for i,d in enumerate(tangent):
        x = across[max(0,i-1)]
        across[i] = x-d*np.dot(d,x)
        across[i] /= np.linalg.norm(across[i])
    around = np.cross(tangent,across)
    end = np.clip(1.+(t-dist[-1])/5.,0.,1.)**2 if fray else np.zeros_like(t)
    for i,tint in enumerate(FLAX):
        angle = tau*(t/(rad*6.4)+i/3.)
        outward = across*np.cos(angle[:,None])+around*np.sin(angle[:,None])
        ply = path+(.5*rad+1.6*end[:,None])*outward
        item.tube('Thread',ply*.001,'stock',.000604*rad*(1.-.83*end),tint,n=5)
        if fray:
            u = np.linspace(0.,1.,6)[:,None]
            for s in (-1.,1.):
                tuft = ply[-3]+u*(.76*s*outward[-1]+(3.3+.42*i+.25*s)*tangent[-1])
                tuft += .47*np.sin(4.*u)*s*around[-1]
                item.tube('Thread',tuft*.001,'stock',.00024*(1.-.79*u[:,0]),tint,n=3)


def tie(item):
    # Two complete turns around the same narrow throat. The end nearest
    # the hand is tucked behind the bight and comes through the small eye.
    a = np.linspace(.96,.96+tau*2,111)
    neck = np.column_stack((15.63*np.cos(a),13.16*np.sin(a),
                            np.linspace(21.9,30.2,len(a))-.65*np.sin(a)))
    twist(item,neck)
    twist(item,[(8,10,29),(13,14,30),(18,14,28),(18,10,23),(12,11,21),
                (10,16,23),(13,19,28),(17,16,32),(16,12,30),(14,11,24),
                (15,14,20),(21,21,15),(27,23,6),(29,24,-4),(33,24,-11)],fray=True)
    twist(item,[(10,12,22),(15,15,26),(21,16,28),(31,18,30),1000*PINCH,
                (44,20,25),(41,20,21),(32,19,19),(22,18,20),
                (14,16,23),(9,16,28),(8,15,30),(9,12,25),
                (8,18,21),(7,22,12),(12,28,1),(16,34,-7)],fray=True)


def make(key):
    if key not in PURSES:
        raise ValueError('Unknown purse '+key)
    heavy = key=='purse_heavy'
    item = Stock(key)
    hide(item,heavy)
    tie(item)
    meta = dict(kind='evidence',origin='centre',unit='metre',up='+Y',forward='+Z',
                displayNormal='+Z',inspect=dict(size=.126,pitch=8,yaw=0),
                tie=PINCH[[0,2,1]].tolist(),base=BASE,load='heavy' if heavy else 'light')
    return item,meta
