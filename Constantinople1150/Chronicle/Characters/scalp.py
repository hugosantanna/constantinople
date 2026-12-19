"""Sweep shaped clumps and fine flyaways over each measured skull."""
from __future__ import annotations

from math import pi, tau

import numpy as np
from scipy.interpolate import PchipInterpolator

from kit import between, colour, ease, stonework
from groom import Shell, replace, shade, strands


# Elevation seen from inside the skull at the bridge, temples, sideburn,
# back of ear and nape. The two halves get separate recession and parting.
AZIMUTH = (0,9,18,28,39,47,57,65,69,74,78,83,93,101,108,125,150,180)
LINES = {
    'leon':     (26.1,26.6,28.7,31.2,27,21,17,9,3,-16,-7,5,2,-6,-21,-35,-43,-44),
    'stranger': (32,35,40.4,42.9,42,30,19,11,4,-19,-9,5,3,-4,-20,-32,-39,-41),
    'changer':  (54,58,61,62,52,39,26,13,3,-18,-8,6,5,-3,-19,-28,-36,-39),
    'watch_gate': (39,41,46,49,45,34,22,11,6,-13,-6,5,4,-2,-21,-31,-42,-42),
    'watch_port': (24,26,26,29,27,22,17,9,1,-9,-3,6,3,-4,-25,-34,-45,-46),
    'player':   (26,26,27,31,27,20,14,8,2,-14,-9,4,2,-6,-23,-33,-39,-40),
    'covered':  (32,32,33,32,29,23,19,13,7,-8,-4,6,4,-3,-18,-31,-38,-40),
}


class Scalp:
    def __init__(self,o):
        self.o = o
        self.cut = o.name if o.name in LINES else 'covered'
        self.covered = self.cut=='covered'
        self.curly = self.cut=='player'
        self.sailor = self.cut=='stranger'
        self.k = o.k
        self.origin = np.mean(o.a.eye,axis=0)+o.k*np.array([0.,-.077,.011])
        self.rng = np.random.default_rng(stonework.seedfor(o.name+' crown'))
        self.curve = PchipInterpolator(AZIMUTH,np.deg2rad(LINES[self.cut]))
        self.face = Shell(o.buffers[o.pieces['visible'][0]])
        self.phase = self.rng.uniform(0.,tau)

    def direction(self,a,v):
        front = np.cos(a)
        theta = self.curve(np.degrees(np.arccos(np.clip(front,-1.,1.))))
        theta += .017*np.sin(a*4.+self.phase)+.009*np.sin(13.*a+.45)
        theta += .0052*np.cos(22.*a+1.3)+.003*np.sin(43.*a)
        if self.cut=='leon':
            theta -= .024*np.exp(-((a-.19)/.224)**2)
            theta += (.019*np.sin(8.5*a-1.2)+.011*np.sin(34.*a+1.4))*ease(front/.7)
        if self.sailor:
            theta += .047*np.sin(2.7*a)*ease(front/.45)
        if self.cut=='changer':
            theta += (.063*np.sin(3.4*a+.37)+.024*np.sin(12.*a+.4))*ease(front/.57)
        if self.cut=='watch_gate':
            theta += .031*np.sin(5.3*a-.38)*ease(front/.51)
        if self.covered:
            theta -= (.064 if self.o.name=='irene' else .018)*ease(front/.64)
            if self.o.name=='irene':
                theta += (.041*np.sin(6.8*a+.31)+.023*np.sin(11.*a-2.71))*ease(front/.64)
        e = between(theta[...,None],np.array([pi*.5-.0009]),v)[...,0]
        return np.stack([-np.sin(a)*np.cos(e),front*np.cos(e),np.sin(e)],-1)

    def surface(self,a,v):
        outward = self.direction(a,v)
        depth = self.o.cast(self.origin,outward)
        root = self.origin+outward*np.clip(depth,.05*self.k,.15*self.k)[...,None]
        undulation = .67*np.sin(17.*a+6.*v)+.51*np.cos(29.*a-3.*v)
        if self.covered:
            lift = .29+2.4*ease(v/.063)-5.2*ease((v-.093)/.112)+.37*undulation
        else:
            mass = 8.48 if self.curly else 5.8 if self.sailor else 7.1
            lift = -.37+(mass+undulation*.79)*ease((v+.009)/.131)
            lift += 2.18*np.sin(pi*np.minimum(v/.76,1.))**2
            if self.curly:
                lift += .95*np.sin(34*a+23*v)*ease(v/.09)
            if self.sailor:
                lift *= .78+.25*ease((.72-np.cos(a))/.28)
            if self.cut=='changer':
                lift *= .58+.29*ease((.67-np.cos(a))/.28)
            if self.cut=='watch_gate':
                lift *= .73+.12*ease((.86-np.cos(a))/.26)
        return root+self.k*.001*lift[...,None]*outward,outward

    def crown(self):
        count = 124 if self.covered else 176
        u = np.linspace(-pi,pi,count,endpoint=False)
        v = np.r_[0.,.011,.025,.049,.082,np.linspace(.115,1.,13 if self.covered else 21)]
        a,v = np.meshgrid(u,v)
        points,n = self.surface(a,v)
        base = .72+.19*np.cos(23.*a+6.*v)+.091*np.sin(41.*a+13.*v)
        base += .46*ease((.04-v)/.04)
        colour_map = self.o.hair*base[...,None]
        if self.sailor:
            grey = .082*ease((np.abs(a)-.62)/.66)*ease((.43-v)/.34)
            colour_map = between(colour_map,colour(0x938370),grey)
        if self.cut=='changer':
            grey = .094+.19*ease((np.abs(a)-.65)/.69)*ease((.52-v)/.38)
            colour_map = between(colour_map,colour(0xa59e91),grey)
        if self.cut=='watch_gate':
            grey = .12+.47*ease((np.abs(a)-.73)/.68)*ease((.62-v)/.47)
            colour_map = between(colour_map,colour(0xbbac95),grey)
        self.o.sheet('Lock',points,'head',colour_map,tag='cap',scale=.157)

        # Fade the root shadow across the visible scalp margin. The UV
        # lookup comes from the actual fitted skin, including the temples.
        a = self.rng.uniform(-1.52,1.52,4200)
        v = self.rng.normal(.002,.019,len(a))
        hit = self.face.cast(self.origin,self.direction(a,v))
        valid = (hit['geomID']>=0)&(hit['tfar']>.053*self.k)&(hit['tfar']<.149*self.k)
        u,v = hit['u'][valid],hit['v'][valid]
        idx = self.face.f[hit['primID'][valid]]
        uv = np.einsum('ij,ijk->ik',np.stack([1.-u-v,u,v],-1),self.face.uv[idx])
        shade(self.o,uv,.327 if self.covered else .76,2.64)

    def sweep(self,count,steps,kind):
        rng = self.rng
        t = np.linspace(0.,1.,steps)[None,:]
        def sample(low,high):
            return rng.uniform(low,high,(count,1))
        a0 = sample(-1.44,1.44) if kind in ('fringe','forelock') else sample(-pi,pi)
        phase = sample(0.,tau)
        front = ease(np.cos(a0)/.68)
        if kind=='forelock':
            start = sample(-.034,.041)
            span = sample(.154,.382)
            width = sample(.37,1.16)
            rise = sample(1.23,3.13) if not self.covered else sample(.67,1.48)
        elif kind=='fringe':
            start = sample(-.044,.009)
            span = sample(.084,.192)
            width = sample(.116,.31)
            rise = sample(.48,1.72)
        elif kind=='primary':
            start,span = sample(-.009,.057),sample(.52,.99)
            width,rise = sample(1.1,2.4),sample(.57,2.77)
        elif kind=='curl':
            start,span = sample(-.023,.36),sample(.13,.44)
            width,rise = sample(.53,1.44),sample(.68,3.92)
        else:
            start,span = sample(.021,.481),sample(.26,.63)
            width,rise = sample(.15,.42),sample(.92,3.57)
        v = np.minimum(.995,start+span*t)
        curl = .078 if self.curly else .045 if self.sailor else .029
        lean = -.61 if self.sailor else .59
        bend = (lean+.21*np.sin(4.1*a0)+.14*np.cos(phase))*span
        a = a0+bend*t + curl*np.sin(2.16*pi*t+phase)*np.sin(t*pi)
        if kind in ('fringe','forelock'):
            # The tips return over the forehead, curling toward the part.
            # Let a few stems cross, without a row of vertical guide hairs.
            turn = -.091 if self.sailor else .114
            a -= (turn+.053*np.cos(phase))*(1.-t)**1.44*front
            a += .053*np.sin(1.34*t*pi+phase)*(1.-t)*front
        if self.curly:
            a += .038*np.sin(3.*t*pi+phase)*np.sin(t*pi)
        p,n = self.surface(a,v)
        lift = rise*np.sin(t*pi)**.82
        if kind in ('fringe','forelock'):
            lift += sample(.38,.64)*np.cos(t*pi)
        p += n*self.k*.001*lift[:,:,None]
        for _ in range(2):
            p[:,1:-1] = .62*p[:,1:-1]+.19*(p[:,:-2]+p[:,2:])
        if kind=='forelock':
            # Averaging a long curl can put the middle back under the cap.
            # Preserve the slight air gap at its crest.
            p += n*self.k*.00089*np.sin(pi*t)[...,None]
        taper = np.maximum(.037,np.sin(pi*t))**.61
        if kind=='fringe':
            taper *= .32+.94*t
        radius = width*taper
        tone = self.o.hair*sample(.92,1.93)
        if self.o.name=='irene':
            silver = sample(0.,1.) < .214
            tone = between(tone,colour(0x968576),silver[:,0]*sample(.19,.56)[:,0])
        if self.sailor:
            silver = sample(0.,1.) < (.053+.132*(1.-front))
            tone = between(tone,colour(0x8f806e),silver[:,0]*sample(.18,.54)[:,0])
        if self.cut=='changer':
            silver = sample(0.,1.) < (.54+.34*(1.-front))
            tone = between(tone,colour(0xc1bcaf),silver[:,0]*sample(.16,.68)[:,0])
        dye = tone[:,None,:]*(.72+.38*np.sin(pi*t))[...,None]
        head = self.o.rig.weight('head')
        weights = np.broadcast_to(head,(count,1,len(head)))
        strands(self.o,'stray' if kind=='fringe' else 'locks',p,weights,n,radius,dye)


def dress(o):
    replace(o,'cap','locks','stray')
    scalp = Scalp(o)
    scalp.crown()
    if not scalp.covered:
        scalp.sweep(166,16,'primary')
        scalp.sweep(209 if scalp.curly else 127,10,'curl')
        scalp.sweep(212,10,'flyaway')
    if not scalp.covered or o.name=='irene':
        scalp.sweep(121 if o.name in ('leon','irene') else 76,9,'forelock')
    scalp.sweep(232 if scalp.covered else 506,6,'fringe')
