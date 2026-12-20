"""Original seamless polished stones for Mangana, measured in metres.

The four named cuts are colour studies. Their mineral beds, fractures and
crystal inclusions are synthetic, with no attempt at a quarry attribution.
"""
import sys

import cv2
import numpy as np
import stonework as sw


CELADON='GeorgeCeladon'
BRECCIA='GeorgeBreccia'
STRATA='GeorgeStrata'
WINE='GeorgeWine'
# A repeat slightly wider than the largest veneer pair keeps projected
# slabs and radial shafts on the same scale as the inlaid borders.
STONES={CELADON:(2048,3.19,7201),BRECCIA:(2048,2.59,29153),
        STRATA:(2048,3.74,65011),WINE:(1024,1.40,3029)}


def register(world):
    from district_surfaces import material
    module=sys.modules[__name__]
    for key,(pixels,_,_) in STONES.items():
        material(module,key,key,pixels)
        world['materials'][key]=sw.surfaces[key]
    return list(STONES)


def saturate(a):
    return np.clip(a,0.,1.)


def fade(a):
    t=saturate(a)
    return t*t*(3.-2.*t)


def thread(value,width):
    return fade(1.-np.abs(value)/width)


def mix(a,b,t):
    a=np.asarray(a,dtype='f')
    b=np.asarray(b,dtype='f')
    return a+(b-a)*saturate(t)[:,:,None]


def edge(x):
    return np.abs(x-np.rint(x))


class Cut:
    def __init__(self,seed,store,n,start,end):
        self.seed=seed
        self.store=store
        self.index=0
        # Extend strips by one texel for a continuous surface derivative.
        v,u=np.mgrid[start-1:end+1,0:n].astype('f')+.5
        u/=n
        v/=n
        self.u,self.v=u,v
        components=(self.swell(),self.swell())
        self.a,self.b=components
        self.x=u+self.a
        self.y=v+self.b
        self.cloud=self.noise(4,7)
        self.grain=(self.noise(149)*.57+self.noise(298)*.46+
                    self.noise(690)*.32+self.noise(1257)*.23)
        self.dust=self.noise(938,1181)
        self.spar=self.noise(241,367)*.71+.34*self.dust+.18*self.noise(644,490)

    def noise(self,w,h=0,uv=None):
        """Smooth independent fields. Drift and cuts match across every join."""
        h=h or w
        key=self.index
        self.index+=1
        if key not in self.store:
            rng=np.random.default_rng(self.seed+key*4967)
            z=rng.standard_normal((h,w),dtype='f')
            if max(w,h)<64:
                # Supersample large undulations before warping them. This
                # avoids quantized bands in the broadest mineral fields.
                pad=np.pad(z,2,mode='wrap')
                z=cv2.resize(pad,((w+4)*16,(h+4)*16),interpolation=cv2.INTER_CUBIC)
                z=z[32:-32,32:-32].copy()
            self.store[key]=z
        table=self.store[key]
        x,y=uv if uv is not None else (self.x,self.y)
        return cv2.remap(table,x*table.shape[1]-.5,y*table.shape[0]-.5,
                         cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)

    def swell(self):
        uv=self.u,self.v
        return (.039*self.noise(3,4,uv)+.011*self.noise(7,8,uv)+.004*self.noise(14,15,uv)
                +.0018*self.noise(31,25,uv)+.0008*self.noise(75,66,uv)
                +.00035*self.noise(172,159,uv)+.00019*self.noise(465,454,uv))

    def crystal(self,n,t):
        """Warped chips with a second-nearest boundary and a stable mineral."""
        u=(self.u+.602*self.a+.0031*self.grain)*n
        v=(self.v+.501*self.b+.0024*self.spar)*t
        x,y=np.floor(u).astype('i'),np.floor(v).astype('i')
        p=u-x.astype('f')
        q=v-y.astype('f')
        first=np.full_like(u,10.)
        second=first.copy()
        mineral=first.copy()
        points=np.random.default_rng(self.seed+n*271+t).random((t,n,3),dtype='f')
        for i in (-1,0,1):
            for j in (-1,0,1):
                a,b,c=np.moveaxis(points[(y+j)%t,(x+i)%n],2,0)
                d=(p-i-.074-.852*a)**2+(q-j-.074-.852*b)**2
                second=np.minimum(second,np.maximum(first,d))
                mineral=np.where(d<first,c,mineral)
                first=np.minimum(first,d)
        return np.sqrt(second)-np.sqrt(first),mineral


def celadon(f):
    """Clouded green marble with broken blue-green and ivory ribbons."""
    x,y=f.x,f.y
    s=f.noise(4,16)
    v=f.noise(9,34)
    mist=f.noise(19,73)
    cut=f.noise(59,178)
    phase=x+2*y+.082*s+.024*v+.009*mist+.004*cut
    much=f.noise(3,4)
    bed=np.cos(np.pi*2*phase)
    shade=.49+.205*f.cloud+.133*s+.118*v+.054*mist+.152*bed+.029*f.grain
    body=mix((98,133,124),(206,213,189),shade)
    fold=edge(phase)
    body=mix(body,(48,89,80),(.41+.27*much)*thread(fold,.132))
    branch=thread(fold-.064,.028)+thread(fold-.106,.009)
    body=mix(body,(55,98,89),(.337-.26*much+.14*v)*branch)
    body=mix(body,(214,221,198),(.58-.34*f.cloud)*thread(fold-.039,.021))
    # Independent drifting laminae and hairlines interrupt broad seams.
    ripple=thread(edge(phase*5+.11*s+.08*mist),.13)
    body=mix(body,(227,224,202),ripple*(.103+.112*v))
    fissure=thread(f.cloud+.208*v+.089*mist+.037*cut+.014*f.grain-.108,.065)
    gilded=thread(edge(y-x+.0136*mist+.072*f.cloud+.002*cut),.005)
    body=mix(body,(204,171,101),.37*gilded)
    quartz=(.59+.31*mist)*fissure
    body=mix(body,(242,238,216),quartz)
    return body,quartz+.27*branch,.383


def strata(f):
    """Pearly ivory cut across folded grey strata and cloudy quartz."""
    a=f.noise(5,9)
    b=f.noise(7,27)
    c=f.noise(11,67)
    z=f.noise(57,130)
    # Carry the layers at an angle to the face of the cut. The slow
    # changing thickness keeps the paired veneers quiet around the icon.
    x=f.u-.636*f.a
    y=f.v+.541*f.b
    phase=y*3-x+.045*a+.017*b+.006*c+.002*z
    d=edge(phase)
    thick=.112+.051*saturate(.49+.43*f.cloud-.37*a)
    layers=thread(d,thick)
    bands=thread(d-.074,.025)+thread(d-.03,.009)+thread(d-.139,.012)
    silver=.5+.177*f.cloud+.119*a+.068*b+.035*c+.053*f.grain
    body=mix((158,169,170),(232,226,202),silver)
    body=mix(body,(100,120,131),(.263+.16*a+.073*b)*layers)
    body=mix(body,(81,93,103),(.23+.15*b)*bands)
    speckle=edge(phase*6.+.084*c+.053*b+.015*z)
    body=mix(body,(143,150,151),(.115+.124*c)*thread(speckle,.115))
    vein=thread(a+.176*b+.074*c+.018*f.grain-.24,.066)
    body=mix(body,(110,121,122),(.448+.162*b)*vein)
    frost=thread(d-.111,.031)+thread(b+.116*a-.46,.18)
    body=mix(body,(251,243,214),(.262-.17*c)*frost)
    return body,.39*vein+.12*bands+.244*frost,.414


def breccia(f):
    """Deep green broken rock with angular pieces and milk-white seams."""
    a=f.noise(8,11)
    b=f.noise(24,35)
    c=f.noise(68,89)
    stone,kind=f.crystal(14,18)
    splinter,k2=f.crystal(39,56)
    mosaic=fade(5.1*stone)*fade(.711+.62*a+.22*b)
    partial=fade(8.4*splinter)*fade(.519+.443*b+.31*c)
    body=mix((15,38,37),(72,103,75),.48+.183*a+.157*b+.116*f.cloud+.099*c+.093*f.grain)
    body=mix(body,mix((17,40,37),(105,133,103),kind),mosaic*.721)
    body=mix(body,mix((9,35,32),(108,127,96),k2),partial*.399)
    rock=fade((kind-.794)*11.)*mosaic*fade(.3+.753*f.cloud+.26*b)
    body=mix(body,(180,192,158),rock*.847)
    lode=thread(a+.41*b+.129*c+.071*f.grain,.199)
    body=mix(body,(139,158,124),lode*(.281+.299*c+.272*f.cloud))
    carbonate=fade((k2-.881)*11.)*partial*fade(.45+.72*c)
    body=mix(body,(211,208,172),carbonate*.914)
    seams=thread(stone,.044)*fade(.423+.46*a+.19*b)
    fractures=thread(splinter,.074)*fade(.116-.62*b)
    body=mix(body,(205,212,183),seams*.42+fractures*.341)
    hair=thread(f.cloud+.31*a+.099*b+.056*c+.022*f.grain-.17,.062)
    body=mix(body,(214,219,193),(.689+.231*c)*hair)
    return body,hair+.44*lode+.691*seams+.38*fractures,.409


def wine(f):
    """Muted purple accent with pale and dark feldspar-like grains."""
    a=f.noise(18,16)
    b=f.noise(55,57)
    c=f.noise(167,143)
    shade=.51+.16*f.cloud+.061*a+.101*b+.061*c+.119*f.grain
    body=mix((60,34,52),(134,74,84),shade)
    body=mix(body,(44,23,37),.491*fade((b+.868*c-.735)*1.79))
    salt=fade((f.spar+.186*c-.774)*3.3)
    knot=fade((c+.31*b+.28*f.spar-1.278)*3.131)
    sparse=fade((f.dust-.98)*1.79)
    body=mix(body,(214,176,144),(.26+.21*a)*knot+.47*salt+.34*sparse)
    quartz=thread(a+.16*b+.083*c+.066*f.grain-.26,.108)
    body=mix(body,(208,144,128),quartz*fade(.196-.337*b))
    return body,.286*knot+.38*salt+.23*quartz,.395


def make(key,n=None,strip=112):
    """Generate albedo, DirectX normal and linear occlusion/roughness/metal."""
    px,side,seed=STONES[key]
    n=n or px
    store={}
    painter={CELADON:celadon,STRATA:strata,BRECCIA:breccia,WINE:wine}[key]
    albedo,normal,arm=(np.empty((n,n,3),dtype='u1') for _ in range(3))
    for i in range(0,n,strip):
        stop=min(n,i+strip)
        f=Cut(seed,store,n,i,stop)
        body,fault,polish=painter(f)
        pores=fade((f.dust+.64*f.grain-1.704)*2.1)
        light=3.96*f.grain+1.94*f.dust-18.*pores+2.71*f.spar
        albedo[i:stop]=np.clip(body[1:-1]+light[1:-1,:,None]+.5,0.,255.)
        # Heights are in millimetres. Polishing takes the arrises off the
        # veins. Only the pores cut more than a tenth of a millimetre deep.
        cut=.044*f.grain+.038*f.spar-.114*fault-.163*pores+.037*f.cloud
        k=n/(2000.*side)
        dx=(np.roll(cut[1:-1],1,1)-np.roll(cut[1:-1],-1,1))*k
        dy=(cut[:-2]-cut[2:])*k
        nz=127.5/np.sqrt(1.+dx*dx+dy*dy)
        normal[i:stop]=np.clip(np.dstack((128.+nz*dx,128.+nz*dy,128.+nz)),0.,255.)
        gloss=polish+.031*f.grain+.043*f.cloud+.117*fault+.135*pores
        arm[i:stop, :,0]=np.clip((253.-32.*pores-9.*fault)[1:-1],0.,255.)
        arm[i:stop, :,1]=np.clip(255.*gloss[1:-1]+.5,0.,255.)
        arm[i:stop, :,2]=0
    return albedo,normal,arm,(side,side)
