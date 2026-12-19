"""The weaver's folded note and a cheap offcut of similar size.

Draft in millimetres across the desk. The two cloth borders and the five
remaining stitches keep the loom spacing of the first bread token.
"""
from __future__ import annotations

from functools import lru_cache
from math import pi

import cv2
import numpy as np

from gltf import jpeg
from kit import colour, stonework, unit
from objects import cord, fibres, relief, thread, transform
from props import Stock


PACKETS = ('letter','decoy')
STITCHES = ((-17,-13),(-11,-7),(-5,-1),(1,4.3),(5.3,8.6),(9.6,17.6))
CENTRE = np.array([-3.,-2.])


@lru_cache(None)
def handled():
    """Fine fibre clusters, short scrapes and an old water mark."""
    rng = np.random.default_rng(1150551)
    n = 512
    y,x = np.mgrid[0.:1.:n*1j,0.:1.:n*1j]
    grit = fibres(rng,n,n)
    broad = .42*fibres(rng,n,12)+.26*fibres(rng,n,37)
    streak = cv2.resize(rng.standard_normal((n,n//8),dtype='f'),(n,n))
    hair = np.zeros((n,n),'f')
    for _ in range(4203):
        p = rng.integers(n,size=2)
        q = p+np.rint(rng.normal([2.,0.],[4.,2.])).astype(int)
        cv2.line(hair,tuple(p),tuple(q),rng.uniform(-.35,1.),1)
    hair = cv2.GaussianBlur(hair,(0,0),.41)
    mark = np.hypot(1.2*(x-.86),y-.16)+.006*broad
    rim = np.exp(-((mark-.161)/.006)**2)
    stain = np.clip((.162-mark)/.022,0.,1.)
    pigment = np.maximum(0.,.54*broad+.21*grit+.16*streak-.2)
    tone = .992+.049*broad+.026*grit+.017*streak-.14*hair-.056*rim
    rgb = tone[...,None]*[235.,217.,181.]
    rgb -= (stain+.59*pigment)[...,None]*[9.,18.,23.]
    normal = relief(.12*grit+.065*streak+.6*hair+.23*broad-.038*rim,.61)
    return {'Slip_C':jpeg(rgb,94),'Slip_N':normal}


def bend(x,y):
    """Allow a little spring at the curled corners. The grips lie in the flats."""
    wave = .22*np.sin(.114*x+.14*y)+.11*np.cos(.18*x-.08*y)
    stress = (.91*np.sin(.12*x+.06*y)+.35*np.cos(.25*x+.12*y))*(y/33.)**2
    ridge = .43*np.exp(-((x+.48*y+24.)/2.6)**2)
    return wave+stress+ridge


def tie(y):
    return 9.+.167*y+.47*np.sin(.21*y)


def gather(x,y):
    d = x-tie(y)
    ripples = np.sin(.72*d+.153*y)+.48*np.cos(1.16*d-.08*y)
    return .28*ripples+.57*np.tanh((np.abs(d)-4.4)/4.)


def wrapper(item,rag):
    """One sheet turned back twice, with a visible cut edge inside each roll."""
    # Start under the upper flap. Continue up and over the back, roll up
    # underneath the lower corners, then tuck the lower leaf into the fold.
    s = np.linspace(0.,1.,9)
    upper = np.column_stack((6.+24.2*s,2.07+.64*(1.-s)**3+.16*s))
    a = np.linspace(0.,pi,11)[1:-1]
    top = np.column_stack((30.2+2.38*np.sin(a),-.15+2.38*np.cos(a)))
    rear = np.column_stack((np.linspace(30.2,-30.6,22),np.full(22,-2.53)))
    bottom = np.column_stack((-30.6-1.87*np.sin(a),-.66-1.87*np.cos(a)))
    inner = np.column_stack((np.linspace(-30.6,22.,19),np.full(19,1.21)))
    y,z = np.concatenate((upper,top,rear,bottom,inner)).T
    center = np.stack((y,z),axis=1)
    y,z = y[:,None],z[:,None]
    x = np.linspace(-50.,50.,39)[None,:]
    corner = (np.abs(x)/50.)**9*(np.abs(y)/32.6)**5
    near = np.zeros_like(y)
    near[:len(upper),0] = (1.-s)**3
    crease = np.exp(-((x+12.5+.15*y)/1.06)**2)
    edge = (np.abs(x)/50.)**13
    rough = (.26*np.sin(.8*y+.04*x)+.11*np.cos(1.74*y-.13*x))
    xx = x+edge*rough-.047*x*corner
    yy = y+.061*np.sin(.23*x+.03*y)-.043*y*corner
    yy += near*(.054*x+.44*np.sin(.19*x+.4)+.13*np.sin(.97*x))
    zz = z+bend(xx,yy)+crease*.24
    if rag:
        zz += np.sign(z)*gather(xx,yy)
        yy += near*(1.72*np.sin(.34*x)-.077*x)+rough*edge
    p = np.stack((xx,yy,zz),axis=-1)
    normal = unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))
    q = p-normal*(.52 if rag else .34)
    # Vertex shading keeps warm finger rubs on the cut end, a narrow contact
    # shadow under the lip and the two sides of an old vertical crease.
    shade = .97-.091*edge-.058*crease+.025*np.sin(.64*xx-.12*yy)
    shade -= .072*np.exp(-((xx+13.3+.15*yy)/1.26)**2)
    shade -= .24*np.exp(-((yy-6.-.054*xx)/2.04)**2)*(z>0)*(z<1.45)
    shade -= .37*((yy>6.+.054*xx)&(z>0)&(z<1.45))
    shade += .053*near-.071*corner
    if rag:
        shade -= .27*np.exp(-((xx-tie(yy))/2.03)**2)
        shade += .061*np.sin(.71*xx+.13*yy)
    else:
        on = np.maximum(np.abs(xx-CENTRE[0])-28.,np.abs(yy-CENTRE[1])-20.)
        shade -= .32*np.clip(1.-(on+1.)/3.,0.,1.)*(z>0)
    tint = colour(0xd9bb8d if rag else 0xffffff)
    mat = 'Flax' if rag else 'Slip'
    travel = np.r_[0.,np.linalg.norm(np.diff(center,axis=0),axis=1).cumsum()][:,None]
    uv = np.stack((.5+xx/108.,.98-(travel+yy-y)/166.),axis=-1)
    item.sheet(mat,p*.001,'stock',shade[...,None]*tint,cyclic=False,uv=uv)
    item.sheet(mat,q*.001,'stock',.52*shade[...,None]*tint,cyclic=False,uv=uv,flip=True)
    for a,b,rev in ((p[0],q[0],True),(p[-1],q[-1],False),
                    (p[:,0],q[:,0],False),(p[:,-1],q[:,-1],True)):
        item.sheet(mat,.001*np.stack((a,b)),'stock',tint*.73,cyclic=False,flip=rev,scale=.082)
    if rag:
        # Two picks remain visible where the weft has pulled free of the hem.
        for i,tone in ((0,0x826447),(1,0xf2d29b)):
            thread(item,(p[i]+.14*normal[i])*.001,.00021,tone,n=5)
        for j in range(1,p.shape[1]-1):
            along = np.linspace(0.,1.,6)
            path = p[0,j]+np.column_stack((.49*np.sin(6.*along+j),-(1.73+.74*np.sin(j))*along,
                                           .59*np.sin(4.*along)))
            thread(item,path*.001,np.linspace(.00019,.00007,6),0xc9ab7f,n=3)


def patch(x,y,h=0.):
    """The offcut rests across the flap, tethered at its upper corner."""
    x,y,h = np.broadcast_arrays(x,y,h)
    xx = x+CENTRE[0]+.39*np.sin(.46*y+.46*x)*(x/28.)**8
    yy = y+CENTRE[1]+.29*np.sin(.23*x)+.11*np.cos(.32*x-.4*y)
    light = 1.03+.51*np.tanh((yy-3.)/2.24)
    zz = bend(xx,yy)+2.03+light+.18*np.cos(.44*x+.24*y)+.12*np.sin(.92*y+.06*x)
    zz += .57*(x/28.)**6*np.cos(.32*y)+.21*(y/20.)**6*np.cos(.61*x)
    return .001*np.stack((xx,yy,zz+h),axis=-1)


def knot():
    """Centre of the crossed yellow thread, in the displayed glTF frame."""
    return patch(20.7,12.5,2.08)


def darn(item):
    x = np.linspace(-28.,28.,39)[None,:]
    y = np.linspace(-20.,20.,65)[:,None]
    p = patch(x,y,.117*np.cos(.85*pi*y))
    col = np.broadcast_to(colour(0xf3dfa9),p.shape).copy()
    stripe = np.abs(y[:,0])
    col[(stripe>13.2)&(stripe<17.1)] = colour(0x477695)
    col[(stripe>17.5)&(stripe<18.8)] = colour(0x618396)
    shade = .93+.061*np.sin(.29*x+.13*y)+.032*np.sin(.71*x-.29*y)
    # A distressed line under the missing final stitch. Emphasise the two
    # punctures without leaving a sixth piece of gold on the blue stripe.
    line = np.exp(-((x-.728*y)/1.24)**2)
    shade -= line*(np.abs(y)<18.)*np.where(y<=9.,.18,.06)
    item.sheet('Flax',p,'stock',col*shade[...,None],cyclic=False,scale=.145)
    for i in (0,5,11,53,59,64):
        thread(item,p[i],.00023,0xb9a277 if i in (0,64) else 0x25485b,n=5)
    for end in (-1,1):
        t = np.linspace(0.,1.,6)
        for i in range(38):
            yi = i*1.032-19.45
            path = patch(end*(27.64+t*(1.75+.48*np.sin(7*i))),
                         yi+.37*np.sin(t*7.+i),.12+.32*np.sin(t*6.+i*.75))
            thread(item,path,np.linspace(.00019,.00006,6),
                   0x588298 if 13.2<abs(yi)<17.1 else 0xe9d29a,n=3)
    for i,(lo,hi) in enumerate(STITCHES):
        t = np.linspace(0.,1.,15)
        y = lo+(hi-lo)*t
        x = .728*y+.21*np.sin(12.*t+i)
        if i==5:
            for j in (0,-1):
                at = patch(x[j],y[j],.112)
                item.bead('Thread',at,'stock',[.00092,.00083,.00021],0x623f26,n=9,m=4)
            continue
        thread(item,patch(x,y,.64+.32*np.sin(pi*t)),.00095,0x75431d,n=6)
        for strand in (-1.,1.):
            warp = .29*strand*np.cos(6*pi*t)
            pts = patch(x+warp,y-.72*warp,1.32+.23*strand*np.sin(6*pi*t))
            thread(item,pts,.00057,0xf0a62e,n=5)
    # Thread through two holes in all the layers. The ends cross on top,
    # tied off short. There was never enough for a loop around the whole note.
    tones = (0xf8bd43,0xc88028,0xeba137)
    for x,y,d in ((19.,12.,-1.),(22.4,11.7,1.)):
        under = patch(x,y,-7.1)
        over = patch(x,y,.36)
        item.bead('Thread',over,'stock',[.00116,.00098,.00032],0x74451f,n=8,m=4)
        cord(item,[under,over,patch(x-.49*d,y+.08,.89),patch(20.7,y+.44,1.21+.31*d),
                   patch(20.7-.48*d,y+1.,1.91),patch(20.7+.53*d,y+.35,2.26),
                   patch(20.7+.59*d,y-.46,1.68),patch(20.7+1.54*d,y-1.4,1.49),
                   patch(20.7+3.18*d,y-2.53,1.28)],.00057,tones)
    cord(item,[patch(19.,12.,-7.1),patch(20.,12.,-7.45),patch(21.6,11.8,-7.51),
               patch(22.4,11.7,-7.1)],.00054,tones)


def bind(item):
    """A loose strand of unbleached cord around the spare bundle."""
    tones = (0xf6dfa9,0x92704d,0xc6a477)
    def at(y,z,dx=0.):
        x = tie(y)+dx
        return .001*np.array([x,y,bend(x,y)+z])
    front = [at(6.,4.53),at(8.,3.67),at(12.,3.02),at(20.,2.98),at(28.,2.92),
             at(31.,2.77),at(32.8,1.89),at(33.42,-.41),at(32.51,-2.32)]
    rear = [at(y,-3.22) for y in np.linspace(30.,-30.,17)]
    end = [at(-32.36,-2.7),at(-33.34,-.66),at(-32.6,1.26),
           at(-30.,1.87),at(-23.,1.86),at(-14.,1.94),at(-6.,1.95),
           at(.41,2.31),at(3.4,3.78),at(6.,4.53)]
    cord(item,front+rear+end,.00119,tones)
    for d in (-1.,1.):
        strand = [(1.24,4.28,-.72),(4.,4.17,-1.49),(6.51,4.45,-1.73),
                  (7.14,5.,-.23),(6.78,5.94,1.1),(5.32,6.15,1.63),
                  (3.19,4.88,2.87),(-1.52,2.74,4.69),(-6.7,3.26,7.63),
                  (-12.46+2.4*d,2.84,8.75)]
        cord(item,[at(y+.51*d,z+.64*d,x*d) for y,z,x in strand],.0011,tones)


def make(key,model):
    if key not in PACKETS:
        raise ValueError(key)
    item = Stock(key)
    real = key=='letter'
    if real:
        model.resource.update(handled())
        stonework.finish('Slip',0xffffff,.87,colorMap='Slip_C',normalMap='Slip_N')
    wrapper(item,not real)
    if real:
        darn(item)
        model.node('cord',translation=knot().tolist())
    else:
        bind(item)
    transform(item,0,np.eye(3)[[0,2,1]],[0.,0.,0.])
    return item,dict(kind='evidence',origin='centre',unit='metre',
                     displayNormal='+Z',forward='+Z',up='+Y',
                     inspect=dict(size=.083,pitch=7,yaw=-6),
                     **({'sockets':['cord']} if real else {}),
                     closure='yellow' if real else 'flax',
                     stitches=5 if real else 0,missing=6 if real else None)
