"""Measured, tileable metal stock for First Hill. Distances are in metres,
relief in mm. Roughness, tarnish and metal coverage share the same die.
No painted light, environment reflection or specular highlight in albedo.
"""
from math import tau
import numpy as np
import cv2

from court_paving import ramp, noise, mix


# Clean metal, oxide, characteristic roughness, tarnish threshold, patch size.
ALLOYS={
    'Plate': ((125,96,73),(55,81,72),115,1.36,2.21),
    'Fillet': ((182,138,91),(62,82,66),94,1.67,.73),
    'Gunmetal': ((107,91,78),(52,56,54),145,.83,.45),
    'Gilded': ((231,172,79),(130,80,34),89,1.44,.70),
    'Mane': ((203,129,53),(109,62,33),109,1.22,.42),
    'Burnished': ((114,71,46),(52,47,46),118,1.30,.42),
    'Niello': ((202,197,181),(94,100,98),102,1.18,.73),
    'Salt': ((151,115,76),(50,99,89),139,.56,.73),
    'Vermeil': ((218,160,70),(89,78,45),104,1.07,.73),
}


def outputs(rgb,h,occlusion,rough,metal,span):
    """The green channel uses the game's DirectX, V down convention."""
    ny,nx=h.shape
    dx=(np.roll(h,1,1)-np.roll(h,-1,1))*(nx/(2000*span[0]))
    dy=(np.roll(h,1,0)-np.roll(h,-1,0))*(ny/(2000*span[1]))
    normal=np.dstack((dx,dy,np.ones_like(dx)))
    normal*=127.5/np.sqrt(1+dx*dx+dy*dy)[...,None]
    arm=np.dstack((occlusion,rough,metal))
    return (np.uint8(np.clip(rgb+.5,3,250)),np.uint8(np.clip(128+normal,0,255)),
            np.uint8(np.clip(arm+.5,0,255)),span)


def smooth(a,sigma):
    if sigma<.26:return a
    pad=int(sigma*3)+2
    return cv2.GaussianBlur(np.pad(a,pad,mode='wrap'),(0,0),sigma)[pad:-pad,pad:-pad]


class Plate:
    """Alloy prepared by hammering, with local relief, gouges and inlay."""
    def __init__(self,n,span,seed):
        self.n=n
        self.span=(span,span) if isinstance(span,(float,int)) else span
        self.rng=np.random.default_rng(seed)
        u=(np.arange(n,dtype='f')+.5)/n
        self.u,self.v=np.meshgrid(u,u)
        self.h=np.zeros((n,n),'f')
        self.inlay=None
        self.bright=None

    def add(self,profile,mm,bright=False):
        self.h+=profile*mm
        if bright:
            self.bright=profile if self.bright is None else np.maximum(self.bright,profile)

    def silver(self,coverage,mm=-.54):
        self.add(coverage,mm)
        self.inlay=coverage if self.inlay is None else np.maximum(self.inlay,coverage)

    def finish(self,metal):
        n,rng=self.n,self.rng
        clean,oxide,rough,exposure,_=ALLOYS[metal]
        clean,oxide=np.array(clean,'f'),np.array(oxide,'f')
        cloud=noise(n,5,rng)
        stain=.66*cloud+.47*noise(n,13,rng)+.35*noise(n,39,rng)+.21*noise(n,113,rng)
        # Some dark tin oxide spreads beyond the localised green bloom.
        warm=noise(n,8,rng)+.34*noise(n,38,rng)
        fine=noise(n,n//4,rng)
        grain=rng.standard_normal((n,n),dtype='f')
        # Local curvature exposes polished ridges and pools oxide at the foot
        # of the relief. Both observations are independent of the sun.
        delta=self.h-smooth(self.h,max(1.7,n*.0045))
        raised=ramp(delta*1.85)
        shadow=ramp(-delta*1.98)
        if self.bright is not None:
            raised=np.maximum(raised,np.clip(self.bright,0,1)*.82)
        scale=ramp((stain+.22*fine+shadow*.47-exposure-raised*1.42)*1.14+.45)
        if metal in ('Plate','Fillet','Salt'):
            scale=.71*scale+.22*ramp((stain-.18)*.78)
        pits=ramp((fine+.32*grain-1.71)*1.65)
        tarnish=ramp((stain+.32)*.62)
        # Broad, shallow irregular hammer blows. Work the metal before
        # applying fine tool marks and the intermittent green corrosion.
        blows=np.abs(noise(n,23,rng)+.22*noise(n,53,rng))
        hit=smooth(blows,1.22)
        h=self.h+.124*cloud+.126*hit+.034*fine+.019*grain-.229*pits-.092*scale
        if metal=='Plate' and self.inlay is None:
            # Broad sheets are 2.21 m per repeat. The hammer planishing
            # and depressions have to survive texture filtering at that pitch.
            h+=.244*noise(n,87,rng)+.088*fine-.259*pits
        rgb=mix(clean,oxide,scale)
        wear=.92+.193*raised-.149*tarnish-.218*shadow-.135*pits
        if metal in ('Plate','Fillet','Salt'):
            wear+=.051*warm-.09*ramp(1.3*warm-.59)
        rgb=rgb*wear[...,None]+(2.9*fine+1.89*grain+5.81*cloud)[...,None]
        polish=rough+13*stain+63*scale+18*shadow-33*raised+6*grain+11*pits
        density=229+14*raised-159*scale-24*shadow-53*pits
        if self.inlay is not None:
            k=self.inlay
            rgb=mix(rgb,np.array([198.,206.,200.],'f')+
                    (5.8*fine+3.19*grain-18*tarnish)[...,None],k)
            polish+=(86+6*fine+23*tarnish-polish)*k
            density+=(242-density)*k
        ao=251-73*shadow-32*pits-9*scale
        return outputs(rgb,h,ao,np.clip(polish,46,235),density,self.span)


def make(key,size):
    index=list(ALLOYS).index(key)
    p=Plate(size,ALLOYS[key][-1],45332+index*7)
    if key in ('Mane','Gilded','Burnished','Fillet'):
        # Fine parallel scored tufts on the mane. On the face and the
        # framing bands only individual short, interrupted chisel strokes.
        u=p.u
        v=p.v
        trace=32 if key=='Mane' else 48
        drift=u*trace+np.sin(tau*v)*.6+np.sin(tau*(2*v+3*u))*.33
        drift+=.054*noise(size,19,p.rng)
        cut=ramp((np.cos(tau*drift)-.51)*2.16)
        keep=ramp(.51+.52*noise(size,14,p.rng))
        p.add(cut*(.38+.62*keep) if key=='Mane' else cut*keep,
              -.425 if key=='Mane' else -.175)
        if key=='Mane':p.add(.5-.5*np.cos(tau*drift),.223)
    return p.finish(key)
