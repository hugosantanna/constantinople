"""Generate a single PBR texture set for both versions of the rosette sword.

Surface fields are deterministic and contain no lighting, photos or external
assets. The packing matches shape.py. Palette values below are sRGB bytes.
"""
import argparse
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from shape import GRIP, QUILLONS, WHEEL, MEDALLIONS, ROSE_SCALE, SIZE, BLADE, TIP


def sat(x):
    return np.clip(x, 0., 1.)


def gauss(x):
    return np.exp(-np.square(x))


class Atlas:
    def __init__(self):
        self.colour = np.full((SIZE,SIZE,3),149,'u1')
        self.orm = np.full_like(self.colour,255)
        self.orm[:,:,1] = 108
        self.normal = np.full_like(self.colour,128)
        self.normal[:,:,2] = 255

    def tile(self, bounds, seed, pad=24):
        x,y,r,t = bounds
        self.area = np.s_[y-pad:t+pad,x-pad:r+pad,:]
        self.rng = np.random.default_rng(seed)
        self.sz = (t-y+2*pad,r-x+2*pad)
        self.p,self.q = (np.arange(-pad,r-x+pad,dtype='f')[None,:]+.5,
                         np.arange(-pad,t-y+pad,dtype='f')[:,None]+.5)
        self.s,self.t = self.p/(r-x),self.q/(t-y)

    def noise(self, w=1., h=None):
        h = h or w
        ny,nx = self.sz
        data = self.rng.standard_normal((max(2,round(ny/h)),max(2,round(nx/w))),dtype='f')
        return cv2.resize(data,(nx,ny),interpolation=cv2.INTER_CUBIC) if data.shape!=self.sz else data

    def marks(self,count, length, slope, width=1):
        canvas = np.zeros(self.sz,'f')
        h,w = self.sz
        for x,y,delta,angle,level in self.rng.random((count,5)):
            a = (angle-.5)*slope
            d = length*(.12+delta**2)
            u,v = int(x*w),int(y*h)
            cv2.line(canvas,(u,v),(u+int(d*np.sin(a)),v+int(d*np.cos(a))),float(.35+level*.65),width)
        return cv2.GaussianBlur(canvas,(5,5),.67)

    def store(self,base,shade,roughness,height,ao=1.,metal=1.):
        for i,k in enumerate(base):
            self.colour[self.area][:,:,i] = np.clip(k*shade,2.,252.).astype('u1')
        for i,k in enumerate((ao,roughness,metal)):
            self.orm[self.area][:,:,i] = np.clip(np.rint(k*255.),0.,255.).astype('u1')
        dy,dx = np.gradient(height)
        d = 127.5/np.sqrt(1.+dx**2+dy**2)
        for i,k in enumerate((-dx,-dy,1.)):
            self.normal[self.area][:,:,i] = np.clip(np.rint(127.5+k*d),0.,255.).astype('u1')

    def blade(self, side):
        off = side*472
        self.tile((32+off,32,476+off,4064),78+side,12)
        z = self.t*(TIP-71.)+71.
        half = np.interp(z, [v[0] for v in BLADE], [v[1] for v in BLADE]).astype('f')
        a = abs(self.p-222.)/(91.+4.3*half)
        sharp = sat((a-.897)*48.)
        groove = sat((.18-a)*20.)*sat((545.-z)/40.)
        seat = gauss((z-76.)/13.)
        streak = self.noise(1.1,119.)*.58+self.noise(.8,27.)*.29+self.noise(2.7,480.)*.35
        speck, patina = self.noise(),self.noise(71.)
        scuff = self.marks(870,61.,.33)+self.marks(200,23.,4.6)
        stain = sat(self.noise(4.,14.)-1.87)*sat(.4+self.noise(35.)*.38)
        tone = (1.+.017*streak+.008*speck+.014*patina+.004*self.noise(5.)
                -.057*groove+.046*sharp-.14*stain-.08*seat+.058*scuff)
        rough = .295+.034*streak+.021*speck+.012*patina-.055*sharp+.064*groove+.11*scuff+.13*stain
        height = speck*.009+streak*.036-.112*scuff-.12*stain
        self.store((199.,201.,203.),tone,np.clip(rough,.155,.565),height,
                   1.-.26*seat-.09*groove-.12*stain,.97-.28*stain)

    def steel(self,bounds,seed,style):
        self.tile(bounds,seed)
        noise,grain,wide = self.noise(),self.noise(2.4),self.noise(63.)
        brush = self.noise(55.,1.4)
        mottles = self.noise(14.,24.)
        patina = sat(.43+.25*wide+.28*mottles)
        dents = sat((grain+.23*noise-1.57)*1.65)*patina
        scores = self.marks(self.sz[0]*self.sz[1]//1800,39.,5.)
        wear = sat(.37+self.noise(14.)*.1+noise*.12)
        dark = 0.
        if style == 'guard':
            wear *= (.12+.88*gauss(np.sin(self.t*4.*np.pi)*7.))
            wear += .3*gauss((abs(self.s-.5)-.496)*97.)
            dark = gauss((self.s-.5)*16.)*gauss((self.t-.5)*14.)
        if style == 'wheel':
            wear *= 1.-.84*gauss((self.t-.5)*3.6)
            brush *= .45
            brush += self.noise(31.,1.2)*.62
        shade = (1.+noise*.014+.021*brush+.014*grain+.033*wide+.017*mottles
                 -.41*dents-.082*patina+.086*wear-.21*dark-.09*scores)
        rough = .363+.043*brush+.019*noise+.027*wide+.13*scores+.21*dents+.05*patina-.21*wear
        height = (.023*noise+.016*grain+.053*brush+.044*mottles-.71*dents-.164*scores+.066*wide)
        self.store((185.,183.,180.),shade,np.clip(rough,.18,.68),height,
                   1.-.5*dents-.14*scores-.29*dark,.96-.34*dents-.087*patina)

    def leather(self,bounds=GRIP,cap=False):
        self.tile(bounds,187 if not cap else 229)
        s,t = self.s,self.t
        fleck,grain,spice = self.noise(),self.noise(2.1),self.noise(4.,3.)
        hide,clouds = self.noise(19.,14.),self.noise(140.,207.)
        # Thin hand-wound cord visible below the stained skin. Introduce one
        # full turn around the seam and a slow variation in the pitch.
        phase = (t*104.-s+.108*np.sin(12.*t)+.048*np.sin(33.*s+27.*t)
                 +.036*self.noise(27.,38.)+.011*spice)
        distance = abs((phase+.5)%1.-.5)
        valley = gauss(distance/.122)
        catch = gauss((distance-.215)/.089)
        relief = .5-.5*np.cos(phase*(2*np.pi))
        # Burnished rolled edges and a small impressed line either side of the band.
        a = abs(t-.5)
        band = sat((.038-a)*220.)
        cords = sat((a-.033)*280.)*sat((t-.047)*230.)*sat((.953-t)*220.)
        band += .96*(1.-sat((.464-a)*215.))
        seam = gauss((a-.032)/.0036)+gauss((a-.459)/.003)
        if cap:
            cords,band,seam = 0.,0.,0.
        pores = sat((grain+.32*fleck-1.31)*.81)
        wear = sat((hide*.49+clouds*.34+spice*.14+band*.32-.32))*sat(.77+.12*grain)
        cracks = self.marks(self.sz[0]*self.sz[1]//590,22.,5.9)
        patches = .046*clouds+.069*hide+.107*spice+.085*grain+.046*fleck
        rub = .23*wear+.098*band+.105*cords*catch
        cut = cords*valley
        tone = np.clip((.87+patches+.18*relief*cords+rub-.47*cut-.36*seam-.29*pores
                        +.134*cracks),.23,1.94)
        rough = (.439+.03*hide+.036*grain+.04*fleck+.071*pores-.081*wear+
                 .125*cut-.076*relief*cords-.055*band+.068*seam)
        height = (cords*(relief*.99-valley*1.02+catch*.09)-seam*1.18+.071*spice+
                  .057*grain+.026*fleck+.135*hide-.36*pores-.19*cracks)
        self.store((72.+32.*rub,30.+17.*rub,23.+11.*rub),tone,np.clip(rough,.24,.71),height,
                   1.-.37*cut-.33*seam-.21*pores,0.)

    def flower(self,side):
        x,y = MEDALLIONS[side]
        self.tile((x-554,y-554,x+554,y+554),1889+side)
        u,v = (self.p-554.)/ROSE_SCALE,(self.q-554.)/ROSE_SCALE
        r = np.hypot(u,v)
        theta = np.arctan2(v,u)
        arc = abs((theta+np.pi/8)%(np.pi/4)-np.pi/8)*r
        t = sat((r-3.08)/13.07)
        dist = np.maximum(0.,np.sin(t*np.pi))**.8*3.58-arc
        petals = sat((dist+.074)/.16)*sat(t*100.)*sat((1.-t)*100.)
        bright = sat((r-16.37)*8.)*sat((17.96-r)*10.)+sat((2.69-r)*6.)
        brass = sat((18.2-r)*9.)
        outline = gauss((dist+.19)/.15)*sat((r-3.)*4.)*sat((16.2-r)*11.)
        outline = np.maximum(outline,gauss((r-2.94)/.168)+gauss((r-16.14)/.19)+gauss((r-18.45)/.25))
        noise,peen,tarnish=self.noise(),self.noise(2.7),self.noise(32.)
        dings=sat((peen+.21*noise-1.56)*.91)
        scores=self.marks(462,41.,5.4)
        highlights=gauss((dist-.20)/.17)*petals
        shade=(.81+.175*petals+.19*bright-.56*outline+.017*noise+.045*peen+
               .028*tarnish-.21*dings-.086*scores+.09*highlights)
        rough=.448+.031*noise+.042*peen-.055*petals+.023*tarnish-.118*bright+.18*outline
        height=1.41*sat((dist+.06)/.29)*petals-.78*outline+.23*highlights+.056*peen+.027*noise-.34*dings-.156*scores
        base=[a*brass+(1.-brass)*b for a,b in zip((220.,181.,122.),(170.,169.,164.))]
        self.store(base,shade,np.clip(rough,.193,.73),height,1.-.54*outline-.16*dings,
                   .94-.30*outline-.12*dings)

    def write(self,folder):
        folder.mkdir(parents=True,exist_ok=True)
        for name,data in [('BaseColor',self.colour),('ORM',self.orm),('NormalGL',self.normal),
                          ('NormalDX',self.normal)]:
            if name == 'NormalDX':
                data[:,:,1] = 255-data[:,:,1]
            Image.fromarray(data[::-1]).save(folder/('T_Rosette_'+name+'.png'),compress_level=4)
            print('Wrote',name,flush=True)


def generate(folder):
    cv2.setNumThreads(1)
    a=Atlas()
    for side in (0,1):
        a.blade(side)
        a.flower(side)
    a.steel(QUILLONS,572,'guard')
    a.steel(WHEEL,1732,'wheel')
    a.steel((2560,3480,4050,4030),196,'cap')
    a.steel((3600,1630,4020,2320),471,'cap')
    a.leather()
    a.leather((3572,330,4032,1470),True)
    a.write(folder)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path,help='Output texture directory')
    generate(parser.parse_args().output)
