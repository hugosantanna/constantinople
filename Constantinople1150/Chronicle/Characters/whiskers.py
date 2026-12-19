"""Grow the two beards from the measured jaw and the moustache from the upper lip.

The broad surfaces carry volume at a distance. A coarse curl, smaller strands
and stray tips share the skin at each root. All distances below are in mm on
the standard pattern, scaled with the actor.
"""
from __future__ import annotations

from math import pi

import numpy as np
from scipy.interpolate import PchipInterpolator

from kit import LR, between, colour, ease, stonework, unit
from groom import Shell, replace, shade, strands


class Field:
    """A continuous surface sampled from skin with its original bone influences."""
    def __init__(self,p,w,n):
        self.fields = p,w,n

    def sample(self,u,v):
        h,k = self.fields[0].shape[:2]
        x = np.clip(u,0.,1.)*(k-1)
        y = np.clip(v,0.,1.)*(h-1)
        i = np.minimum(y.astype(int),h-2)
        j = np.minimum(x.astype(int),k-2)
        def at(source):
            a = between(source[i,j],source[i,j+1],x-j)
            b = between(source[i+1,j],source[i+1,j+1],x-j)
            return between(a,b,y-i)
        p,w,n = [at(s) for s in self.fields]
        return p,w,unit(n)


def curl(o,field,rng,u,v,radius,lift,tint,tag,drop=0.):
    p,w,n = field.sample(u,v)
    p += .001*o.k*lift[...,None]*n
    p[...,2] -= .001*o.k*drop
    for _ in range(2):
        p[:,1:-1] = .54*p[:,1:-1]+.23*(p[:,:-2]+p[:,2:])
    dye = tint[:,None,:]*rng.uniform(.79,1.13,(*v.shape,1))
    strands(o,tag,p,w,n,radius,dye)


def colour_set(o,rng,size,grey):
    warm = rng.uniform(1.22,2.61,(size,1))
    pigment = o.hair*warm
    if o.name=='stranger':
        silver = rng.random(size)<grey
        pigment = between(pigment,colour(0xa29683),silver*rng.uniform(.16,.69,size))
    return pigment


def moustache(o,face,rng):
    """Keep a shallow philtrum and cover the lip without covering the mouth."""
    centre = np.mean(o.a.eye,axis=0)
    mm = o.k*.001
    weathered = o.name=='stranger'
    for side,g in LR:
        u,v = np.meshgrid(np.linspace(0.,1.,57),np.linspace(0.,1.,19))
        # One centre nearly meets across the philtrum. The shorter cut is
        # parted there but leaves a softer edge than two mirror wedges.
        centre_width = .035+.19*v if weathered else .51+.83*v
        x = centre_width+24.9*u + 5.4*u*v
        x += .47*np.sin(9.*v+3.*u)*u
        near = -54.83+4.89*np.exp(-((x-10.9)/5.4)**2)-9.8*(x/27.)**3
        far = -63.57-3.6*(x/21.)**2-7.1*ease((x-16.)/12.)+.42*g
        if weathered:
            far -= 2.52-.71*np.cos(5.73*u+g)
            near -= .59*ease((x-9.)/10.)
        else:
            far += 1.83*ease((x-13.)/8.)+.73*np.sin(7.14*u+.31*g)
        z = (1.-v)*near+v*far + .37*np.sin(24.*u+1.4*g)
        origin = centre+mm*np.stack([x*g,np.full_like(x,125.),z],-1)
        p,w,n,uv = face.sample(origin)
        # Keep the lower jaw out of the roots above the mouth.
        chin = o.rig.b['chin']
        w[...,o.rig.b['head']] += w[...,chin]
        w[...,chin] = 0.
        shade(o,uv,.58,1.72)
        flow = np.sin(52.*u+6.*v)
        limit = ease((u+(.066 if weathered else .013))/.103)*ease((1.-u)/.101)
        bulge = np.maximum(0.,np.sin(pi*v))**.64
        rise = -.16 + limit*bulge*(4.62+.521*flow+(1.23 if weathered else 0.))
        p[:,:,1] += mm*rise
        p[:,:,2] -= mm*.73*limit*bulge
        for _ in range(2):
            p[:,1:-1] = .48*p[:,1:-1]+.26*(p[:,:-2]+p[:,2:])
        outward = unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))*g
        base = o.hair*(1.17+.18*flow+.27*np.cos(39.*u-4.*v))[...,None]
        o.sheet('Lock',p,w,base,cyclic=False,flip=g<0,tag='moust',scale=.107)
        field = Field(p,w,outward)
        for fine in (False,True):
            count = 152 if fine else 63
            def draw(a,b):
                return rng.uniform(a,b,(count,1))
            t = np.linspace(0.,1.,8)[None,:]
            start = draw(.002,.86)**1.18
            drift = draw(.041,.204)
            x = start+drift*t + .014*np.sin(8.*t+draw(0.,pi))
            if weathered:
                x -= .083*ease((.28-start)/.21)*t
            slide = draw(-.053,.097)
            y = slide*(1.-t)+draw(.81,1.024)*t
            rho = np.maximum(.04,np.sin(pi*t))**.61
            radius = rho*draw(.095,.267) if fine else rho*draw(.28,.57)
            length = .18+draw(.27,1.42)*rho
            drop = t**2*draw(.27,2.38) if fine else 0.
            curl(o,field,rng,x,y,radius,length,colour_set(o,rng,count,.094),'moust',drop)


def beard(o,face,rng):
    """Trace from the soul patch to the temple with a curved fold under the jaw."""
    origin = np.mean(o.a.eye,axis=0)
    mm = o.k*.001
    long = o.name=='stranger'
    market = o.name in ('petros','changer')
    u,v = np.meshgrid(np.linspace(0.,1.,116),np.linspace(0.,1.,33))
    a = (2.*u-1.)*1.646
    a += .042*np.cos(7.*v+.43*a)*ease((abs(a)-1.42)/.22)
    radial = np.stack([np.sin(a),np.cos(a),np.zeros_like(a)],-1)
    s = np.abs(a).clip(0.,1.646)
    edge = PchipInterpolator([0.,.116,.217,.309,.421,.546,.737,.941,1.23,1.41,1.53,1.59,1.646],
                             [-80.6,-83.,-86.,-79.,-65.,-62.,-55.,-48.,-38.,-28.,-15.,-8.,-29.])
    start = edge(s) + .87*np.sin(19.*a+.46)+1.13*np.sin(5.*a+2.)
    if long:
        start += 2.01*np.sin(18.*a+.21)*ease(s/.32)
    else:
        start -= 4.2*ease((s-.45)/.27)*ease((1.42-s)/.27)
    last = -101.7+35.*(s/1.646)**2+2.6*np.sin(9.3*a+.5)
    z = (1.-v)*start+v*last
    ray = origin+mm*(np.stack([0.*a,0.*a-53.,z],-1)+137.*radial)
    p,w,normal,uv = face.sample(ray,-radial)
    shade(o,uv[:10],.44,2.23)
    front = np.cos(a).clip(0.,1.)
    edge_amount = ease((1.646-s)/.156)
    ridge = .85*np.sin(61*a+4*v)+.74*np.sin(27.*a-8.*v)
    lift = -.31+edge_amount*ease(v/.31)*(2.95+2.1*front+ridge)
    if market:
        # Seat the base below the skin while the roots of individual hairs
        # are still visible. At a distance the uncovered gaps soften the line.
        lift -= .77*ease((.24-v)/.24)*ease((s-.27)/.51)
    tip = ease((v-.43)/.68)**1.66
    p += mm*radial*lift[...,None]
    p[:,:,1] += mm*(front**1.4)*(8.3 if long else 5.2)*tip
    p[:,:,2] -= mm*tip*(9.+(33. if long else 16.)*front**1.34+1.37*np.cos(23.*a))*edge_amount
    for _ in range(3):
        p[:,1:-1] = .50*p[:,1:-1]+.25*(p[:,:-2]+p[:,2:])
        p[1:-1] = .53*p[1:-1]+.235*(p[:-2]+p[2:])
    base = o.hair*(1.13+.163*ridge+.18*np.sin(33.*a+3*v))[...,None]
    if long:
        silver = .08*ease((s-.44)/.62)+.029*np.cos(13.*a)**2
        base = between(base,colour(0x988674),silver)
    o.sheet('Lock',p,w,base,cyclic=False,tag='beard',scale=.111)
    # The last few centimetres turn back under the chin. Carry the same
    # angular weights around the lower edge so the seam follows speech.
    inside = origin+mm*np.stack([42.*np.sin(a[0]),34.*np.cos(a[0])-51.,
                                 -111.+32.*s[0]/1.646],-1)
    t = np.linspace(0.,1.,9)[:,None]
    under = between(p[-1],inside,t)
    under += mm*radial[-1]*np.sin(pi*t)[...,None]*3.7
    under[:,:,2] -= mm*7.1*np.sin(pi*t)*edge_amount[-1]
    under_w = np.broadcast_to(w[-1],(*under.shape[:2],w.shape[-1]))
    o.sheet('Lock',under,under_w,base[-1]*.85,cyclic=False,tag='beard',scale=.116)
    # Keep the curl flowing under the jaw, beyond the last shell loop.
    # A flat turn here makes the profile look chiselled out of a block.
    points = np.vstack([p,under[1:]])
    normal = unit(np.cross(np.gradient(points,axis=1),np.gradient(points,axis=0)))
    field = Field(points,np.vstack([w,under_w[1:]]),normal)
    scale = (len(p)-1)/(len(points)-1)
    for mode,count,steps in (('curl',218,11),('fine',341,7),('edge',294,6),('tip',214,8)):
        def draw(lo,hi):
            return rng.uniform(lo,hi,(count,1))
        t = np.linspace(0.,1.,steps)[None,:]
        pos = draw(.005,.995)
        phase = draw(0.,2*pi)
        angle = 2.*pos-1.
        u = pos-.044*angle*t**2+.0081*np.sin(8.7*t+phase)
        rho = np.maximum(.053,np.sin(pi*t))**.61
        drop = 0.
        if mode=='curl':
            v = draw(.016,.278)*(1.-t)+draw(.77,.994)*t
            width = draw(.58,1.61)
            lift = .28+draw(.67,2.81)*rho
        elif mode=='edge':
            v = draw(-.041,.147)*(1.-t)+draw(.22,.49)*t
            width = draw(.143,.47)
            lift = .25+draw(.33,1.65)*rho
            drop = -draw(.28,3.31)*(1.-t)**1.82
        elif mode=='tip':
            v = draw(.61,.94)*(1.-t)+draw(1.01,1.143)*t
            width = draw(.25,1.08)
            lift = .33+draw(.86,2.4)*rho
            drop = draw(.49,4.92)*t**2
            if market:
                # Return some curls toward the throat and leave others free
                # of the shell. Vary their length at the hem of the beard.
                width *= draw(.51,.96)
                drop += draw(.27,8.6)*t**2.7
                lift += draw(.37,3.2)*t**1.6
                u += draw(-.012,.012)*t**2
        else:
            v = draw(.034,.572)*(1.-t)+draw(.59,1.)*t
            width = draw(.147,.37)
            lift = .34+draw(.52,2.59)*rho
        dye = colour_set(o,rng,count,.065+.13*abs(angle[:,0]))
        curl(o,field,rng,u,v*scale,rho*width,lift,dye,'beard',drop)


def stubble(o,rng):
    """Tapered stubble grows on the jaw and above the lip, never through it."""
    key = o.pieces['visible'][0]
    mat,v,w,uv,f,c,n = o.buffers[key]
    centre = np.mean(o.a.eye,axis=0)
    def patch(points):
        x,y,z = ((points-centre)*1000./o.k).T
        edge = -85.9+47.1*ease((abs(x)-12.)/46.)+1.32*np.cos(.18*x+.3)
        edge += 3.4*np.exp(-(x/8.3)**2)
        jaw = ease((edge-z)/9.)*ease((z+124.)/19.)
        upper = ease((z+60.4+.0074*x*x)/3.)*ease((-z-50.)/4.)*ease((25.-abs(x))/7.)
        return (jaw+.73*upper)*ease((y+47.)/46.)*ease((41.-y)/4.)
    amount = patch(v)
    colour_map = c*(1.-amount[:,None]*[.34,.27,.19])
    o.buffers[key] = mat,v,w,uv,f,colour_map,n
    # Choose by area, avoiding the artificial density of short lip loops.
    a,b,d = v[f].transpose(1,0,2)
    weight = patch(v[f].mean(1)) * np.linalg.norm(np.cross(b-a,d-a),axis=1)
    samples = f[rng.choice(len(f),4280,p=weight/weight.sum())]
    coeff = rng.dirichlet([1.]*3,size=len(samples))
    def sample(attr):
        return np.einsum('ij,ijk->ik',coeff,attr[samples])
    keep = patch(sample(v))>.045
    samples,coeff = samples[keep],coeff[keep]
    count = len(samples)
    p,normals,weights = sample(v),unit(sample(n)),sample(w)
    shade(o,sample(uv),.137,.76)
    axis = unit(normals*.61+rng.normal(0.,.21,normals.shape)+[0.,-.13,-.83])
    t = np.array([[0.,.47,1.]])
    mm = .001*o.k
    length = rng.uniform(.39,1.46,(count,1))
    change = t*length
    line = p[:,None]+mm*(.03*normals[:,None]+change[...,None]*axis[:,None])
    rho = rng.uniform(.059,.112,(count,1))*(1.-.91*t*t)
    dye = o.hair*rng.uniform(1.38,2.54,(count,1))
    strands(o,'stubble',line,weights[:,None],normals[:,None],rho,dye[:,None])


def dress(o):
    if o.name=='leon':
        stubble(o,np.random.default_rng(stonework.seedfor(o.name+' stubble')))
    if o.name not in ('player','stranger'):
        return
    replace(o,'beard','moust')
    rng = np.random.default_rng(stonework.seedfor(o.name+' beard'))
    face = Shell(o.buffers[o.pieces['visible'][0]])
    beard(o,face,rng)
    moustache(o,face,rng)
