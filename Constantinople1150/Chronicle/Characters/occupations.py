"""Clothing for the gallery and Milion, fitted to the two named adults.

The coloured edges and repairs are clues to occupation. None of the people,
the cut of these garments or the particular stitches are archaeological claims.
"""
from math import pi, tau

import numpy as np

from drape import Drape, reserve
from kit import LR, between, colour, ease, motion, tailor, unit
from tailoring import kerchief_fit


def linen(o):
    """A gathered kerchief long enough to wrap twice, tied behind her left ear."""
    k = o.k
    eye = np.mean(o.a.eye,axis=0)
    cream = colour(0xe9d4af)
    u = np.linspace(-pi,pi,133)[None,:]
    v = np.linspace(0.,1.,34)[:,None]
    # Tuck one corner into the nape. The other goes behind the left ear.
    wave = .0022*np.sin(11*u-7*v)+.0017*np.sin(22*u+17*v) + .0015*np.cos(8*u+21*v)
    back = ((1.-np.cos(u))*.5)**1.7
    edge = .045 - .145*(.5-.5*np.cos(u))**.91 + .006*np.sin(u*2.+.54)
    tilt = v*pi*.499
    x = -(.101+.012*back+wave)*np.sin(u)*np.cos(tilt) + .009*np.sin(tilt)
    y = (.124+.014*back+wave)*np.cos(u)*np.cos(tilt) - .074-.028*v
    z = edge*(1.-np.sin(tilt)) + .14*np.sin(tilt) + .54*wave*(1.-v)
    p = kerchief_fit(o,eye+k*np.stack([x,y,z],-1))
    p += k*.0033*unit(p-eye+k*np.array([0.,.078,-.012]))
    tint = cream*(.88+18.*wave)[...,None]
    o.sheet('Homespun',p,'head',tint,cyclic=False,scale=.24,tag='kerchief')
    # Follow the crown surface rather than placing a separate torus at eye level.
    t = np.linspace(0.,1.,16)[:,None]
    raised = .22 + .83*(1.+np.sin(2*u-.41))
    band = raised + t*(6.6 - 1.85*back + 1.16*np.sin(u+.56))
    row = np.floor(band).astype(int)
    column = np.arange(p.shape[1])
    q = between(p[row,column],p[row+1,column],band-row)
    radial = unit(q-eye+k*np.array([0.,.078,-.012]))
    gather = .0061 + .0033*np.sin(15.*t+1.54*np.sin(u+t)) + .0009*np.cos(26.*t-5.*u)
    gather[[0,-1]] = -.0005
    q += k*radial*gather[...,None]
    dye = cream*(.84+16.*gather)[...,None]
    dye[[1,13]] *= [.88,.78,.73]
    o.sheet('Homespun',q,'head',dye,cyclic=False,tag='kerchief',scale=.177)
    for row in (0,-1):
        o.tube('Homespun',q[row],'head',.00141*k,cream*.81,n=5,tag='kerchief')
    # A glimpse of the knot in profile. The free linen drops onto the back.
    start = eye+k*np.array([.079,-.151,-.032])
    o.bead('Homespun',start,'head',k*np.array([.031,.047,.033]),cream*.92,n=22,m=12,tag='kerchief')
    for side in (-1.,1.):
        f = np.linspace(0.,1.,32)[:,None]
        u = np.linspace(-1.,1.,24)[None,:]
        ripple = .0071*np.sin(8*u+2*f+.4*side)+.0034*np.sin(12*u-4.*f)
        x = side*.032*f + u*(.027+.023*f) + .016*np.sin(4*f) - .022*f
        y = -.024-.069*f+.013*u-.007*f**2+ripple+.008*side
        z = -(.26+.042*side)*f+u*.01+.009*np.sin(4*f-2*u)+.0012*np.cos(26*u)
        tail = start + k*np.stack([x,y,z],-1)
        wt = between(o.rig.weight('head'),o.rig.weight('spine_03'),ease((f-.3)/.43))
        tint = cream*(.87+9.4*ripple)[...,None]
        tint[-3] *= .61
        o.sheet('Homespun',tail,wt,tint,cyclic=False,tag='kerchief',scale=.19)
        for j in (0,-1):
            o.tube('Homespun',tail[:,j],wt[:,0],.00148*k,cream*.83,n=5,tag='kerchief')


def cuff(o,blue,repair=False):
    """A narrow blue thread once around each wrist, or a repaired red sleeve."""
    for i,(side,g) in enumerate(LR):
        if repair and g<0:
            continue
        slot = o.pieces['sleeves'][i]
        m,v,w,uv,f,c,n = o.buffers[slot]
        width = int(f[0,2])
        points,weights,normals = [a.reshape(-1,width,a.shape[1]) for a in (v,w,n)]
        if not repair:
            dye = c.reshape(-1,width,3).copy()
            dye[[3,4,5]] = colour(blue)*[.91,.92,.97]
            o.buffers[slot] = m,v,w,uv,f,dye.reshape(-1,3),n
            for j in (3,5):
                o.tube('Homespun',points[j]+normals[j]*o.k*.00061,weights[j],.00171*o.k,
                       blue,n=6,tag='cuff')
        else:
            # Six quick slanting repairs with the last stroke longer. This is
            # part of his clothing, distinct from the evidence in his hand.
            def sample(q):
                r = 2.11 + 5.8*q
                col = 7.7 + 6.3*q
                row,index = np.floor(r).astype(int),np.floor(col).astype(int)
                def at(array):
                    a = between(array[row,index],array[row,index+1],col-index)
                    b = between(array[row+1,index],array[row+1,index+1],col-index)
                    return between(a,b,r-row)
                return at(points)+unit(at(normals))*o.k*.0015,at(weights)
            for j in range(6):
                lo = j*.143
                path,wt = sample(np.linspace(lo,lo+(.113 if j<5 else .257),6))
                o.tube('Homespun',path,wt,.00114*o.k,0xc69542,n=5,tag='cuff')


def salt(o):
    """A salt-and-pepper beard, sun-darkened brow and a knotted ring finger."""
    grey = colour(0xa89882)
    eye = np.mean(o.a.eye,axis=0)
    for label in ('cap','locks','beard','moust','brows'):
        for j in o.pieces[label]:
            m,v,w,t,f,c,n = o.buffers[j]
            x,y,z = ((v-eye)/o.k).T
            side = ease((abs(x)-.038)/.037)*ease((.04-z)/.066)
            if label in ('beard','moust'):
                side = .43+.41*np.cos(x*86.)**2+.21*np.sin(x*170.+z*40.)
            density = o.rng.uniform(.032,.177)
            if label!='cap' and o.rng.random()<.13:
                density += o.rng.uniform(.15,.56)
            c = between(c,grey,side*density)
            o.buffers[j] = m,v,w,t,f,c,n
    # Alter both shape and pigment at the middle knuckle. Normals are
    # recomputed after the displacement, before ambient occlusion.
    i = o.pieces['visible'][0]
    m,v,w,t,f,c,n = o.buffers[i]
    x,y,z = ((v-eye)/o.k).T
    brow = np.exp(-((z-.018)/.022)**2)*ease((y+.015)/.019)
    knuckle = (v-o.a.joint('ring_02_l'))/o.k
    knot = np.exp(-np.sum(knuckle**2,axis=1)/.0138**2)
    tint = c*(1.-brow[:,None]*[.081,.127,.161])*(1.-knot[:,None]*[.09,.33,.38])
    p = v+o.k*.0036*knot[:,None]*n
    o.buffers[i] = m,p,w,t,f,tint,tailor.normals(p,f)


def mantle(o,shade):
    """A short, unlined brown wrap with an off-centre tie and a worn hem."""
    k = o.k
    neck = o.a.joint('neck_01')[2]/k
    b = o.rig.weight
    brown = colour(shade)
    # The upper rows circle the neck. The fronts part to clear his elbows.
    lon = np.linspace(-1.,1.,113)[None,:]
    v = np.r_[0.,.004,.009,.016,np.linspace(.021,.967,50),.976,.983,.994,1.][:,None]
    grow = ease(v/.239)
    fall = ease((v-.096)/.904)
    part = ease((v-.148)/.234)
    theta = pi + pi*lon*(1.-.666*part) + .711*(1.-part)
    fold = .0094*np.sin(17*theta+4.*v) + .0046*np.sin(29*theta-6*v) + .0033*np.cos(9*theta+11*v)
    fold *= .4+.6*grow
    radius = .072 + .204*grow + .031*fall + .0091*np.sin(5.*v)
    depth = .081 + .093*grow + .044*fall
    x = -(radius+fold)*np.sin(theta)+.019*grow
    y = .024 + (depth+fold)*np.cos(theta)-.063*ease((v-.23)/.421)
    z = neck+.023-.074*grow-.628*fall-.041*np.abs(np.sin(theta))**2*grow
    z += -.025*np.cos(theta)*(1.-part)-.047*grow*ease((v-.18)/.13)
    z += (.028*np.sin(theta*3.+.14)-.055*lon*part)*grow+.49*fold
    points = k*np.stack([x,y,z],-1)
    # Draft the cap against a neutral arm. It moves with the sleeve during
    # a reach, while the lower edge is free to settle back under gravity.
    for side,g in LR:
        local = points/k-o.a.joint('upperarm'+side)/k
        local[...,2] = np.maximum(local[...,2],.0)
        span = np.linalg.norm(local,axis=-1)
        target = .096+.0027*np.sin(17.*theta+4.*v)
        points += k*unit(local)*np.maximum(target-span,0.)[...,None]
    for _ in range(2):
        points[1:-1] = .6*points[1:-1]+.2*(points[:-2]+points[2:])
    wt = between(b('spine_03'),b('pelvis'),ease((v-.337)/.501))
    wt = np.broadcast_to(wt,(*points.shape[:2],wt.shape[-1])).copy()
    # A soft shoulder follows the arm a little at either side.
    for side,g in LR:
        wt = between(wt,b('clavicle'+side),.55*ease((g*x/k-.116)/.119)*(1.-fall)**3)
    wear = .944 + 9.*fold + .063*np.sin(theta*9.+4*v)
    tint = brown*wear[...,None]
    tint[[-2,-4]] *= .62
    tint[-3] *= [1.17,1.32,1.4]
    o.sheet('MadderWool',points,wt,tint,cyclic=False,flip=True,tag='mantle',scale=.34)
    for j in (0,-1):
        o.tube('Homespun',points[:,j],wt[:,j],.00361*k,brown*1.24,n=6,tag='mantle')
    for j in (0,-1):
        o.tube('Homespun',points[j],wt[j],.00273*k,brown*.94,n=6,tag='mantle')
    # Two leather strips joined by a bone toggle, with one frayed end.
    start = .5*(points[11,0]+points[11,-1])
    pin = start + k*np.array([-.006,.009,-.014])
    w = wt[11,0]
    for sign in (-1.,1.):
        t = np.linspace(0.,1.,22)
        path = start + k*np.stack([.025*sign*np.sin(t*pi)-.004*t,.009+.008*np.sin(t*pi),
                                   -.071*t+.004*np.sin(6.*t)],-1)
        o.tube('Cobbler',path,w,.00268*k,0x473326,n=7,tag='mantle')
    line = np.linspace(-1.,1.,21)
    toggle = pin + k*np.stack([.033*line,.011+.004*np.cos(line*3.),-.011*line],-1)
    o.tube('Homespun',toggle,w,k*(.0061-.0047*line**4),0xc7ad81,n=8,tag='mantle')


class Cloaked(Drape):
    """Separate sleeve rise from twist so the wool rests on each shoulder."""
    def __init__(self,o):
        super().__init__(o)
        rest = np.array([o.a.joint('upperarm'+s) for s,g in LR])
        self.cap = reserve(o,['mantle'+s for s,g in LR],rest,'spine_03')
        self.spine = o.rig.b['spine_03']
        for idx in o.pieces['mantle']:
            m,v,w,t,f,c,n = o.buffers[idx]
            for node,pivot,(side,g) in zip(self.cap,rest,LR):
                x,y,z = ((v-pivot)/o.k).T
                free = .864*ease((g*x+.147)/.167)*ease((y+.202)/.163)
                free *= ease((z+.286)/.216)*ease((.089-z)/.123)
                w *= 1.-free[:,None]
                w[:,node] = free

    def fit(self,p):
        super().fit(p)
        body = p.R[self.spine]
        for i,(s,g) in zip(self.cap,LR):
            start = p.pos('upperarm'+s)
            axis = unit(p.pos('lowerarm'+s)-start)
            p.J[i] = start
            p.R[i] = motion.vector_rotation(-body[:,2],axis) @ body
            p.hold[i] = True
        return p
