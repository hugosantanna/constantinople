"""Fit hair to the final skin, so every strand inherits a moving root.

Measurements in this module are millimetres on the standard cutting pattern.
The projection uses the actor's mesh after the portrait adjustments. The
export remains in metres on the same skin, gaze and expression skeleton.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import pi

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

from kit import LR, between, colour, ease, stonework, tailor, unit
from sight import TriangleMesh, rtcore_scene


@dataclass(frozen=True)
class Style:
    # Brow heights at the bridge, crest and temple, followed by the outer
    # corner, width, density, left-right difference, silver and lash length.
    inside: float
    arch: float
    tail: float
    end: float
    breadth: float
    count: int
    lift: float
    silver: float
    lash: float


STYLES = {
    'anna':     Style(16.4,19.2,13.6,24.3,5.6,184,-.72,.024,1.03),
    'irene':    Style(15.1,17.7,10.9,22.8,4.8,135, .94,.211,.81),
    'zoe':      Style(15.5,18.6,12.8,23.1,5.5,217,-.46,.009,1.15),
    'leon':     Style(13.8,16.1,11.5,26.1,7.3,237, .78,.001,.95),
    'stranger': Style(11.2,14.7,10.7,25.0,7.7,240,-.96,.167,.76),
    'player':   Style(13.4,16.9,11.8,24.7,6.8,226, .54,.028,.94),
}


def ears(o):
    """Restore the outer ear where the district's coarse head crop ends."""
    ix = o.pieces['visible'][0]
    mat,v,w,uv,f,c,n = o.buffers[ix]
    a = o.a
    polygons = a.quads()
    centres = a.V[polygons].mean(1)
    x,y,z = ((centres-np.mean(a.eye,axis=0))/o.k).T
    # The outer folds may extend a centimetre beyond the old 84 mm cut.
    pinna = (abs(x)>.082)&(abs(x)<.118)&(y>-.129)&(y<-.036)&(z>-.074)&(z<.049)
    live = np.flatnonzero(pinna)
    if not len(live):
        return
    # An updated District may already provide these quads. Detect them
    # by the two constituent triangle centres before adding any geometry.
    tree = cKDTree(v[f].mean(1))
    for selection in ([0,1,2],[0,2,3]):
        probes = a.V[polygons[live][:,selection]].mean(1)
        live = live[tree.query(probes)[0]>1.e-7]
    if not len(live):
        return
    index = polygons[live]
    pairs,faces = np.unique(np.stack([index,a.uvw[:,::-1][live]],-1).reshape(-1,2),
                            axis=0,return_inverse=True)
    rows,tex = pairs.T
    coords = a.uv[tex].copy()
    coords[:,1] = 1.-coords[:,1]
    j = faces.reshape(-1,4)
    added = len(v)+np.vstack([j[:,[0,1,2]],j[:,[0,2,3]]])
    normals = tailor.normals(a.V,np.vstack([polygons[:,[0,1,2]],polygons[:,[0,2,3]]]))
    o.buffers[ix] = (mat,np.vstack([v,a.V[rows]]),np.vstack([w,o.rig.W[rows]]),
                     np.vstack([uv,coords]),np.vstack([f,added]),
                     np.vstack([c,np.ones((len(rows),3))]),np.vstack([n,normals[rows]]))


def replace(o,*tags):
    """Retire the corresponding District guides but keep the original RNG stream."""
    old = {i for tag in tags for i in o.pieces[tag]}
    live = {i:j for j,i in enumerate(i for i in range(len(o.buffers)) if i not in old)}
    o.buffers = [o.buffers[i] for i in live]
    for label,indices in o.pieces.items():
        o.pieces[label] = [live[i] for i in indices if i in live]


class Shell:
    def __init__(self,buffer):
        _,v,self.w,self.uv,self.f,_,self.n = buffer
        self.scene = rtcore_scene.EmbreeScene()
        self.mesh = TriangleMesh(self.scene,v.astype('f'),self.f.astype('i'))

    def cast(self,origin,axis=(0.,-1.,0.)):
        origin,axis = np.broadcast_arrays(origin,axis)
        flat = lambda x: np.ascontiguousarray(x.reshape(-1,3),'f')
        return self.scene.run(flat(origin),flat(axis),output=True)

    def sample(self,origin,axis=(0.,-1.,0.)):
        result = self.cast(origin,axis)
        if np.any(result['geomID']<0):
            raise ValueError('A hair guide missed the face')
        u,v = result['u'],result['v']
        coord = np.stack([1.-u-v,u,v],axis=1)
        tri = self.f[result['primID']]
        def read(field):
            values = np.einsum('ij,ijk->ik',coord,field[tri])
            return values.reshape(*origin.shape[:-1],-1)
        point = origin+axis*np.asarray(result['tfar']).reshape(*origin.shape[:-1],1)
        return point,read(self.w),unit(read(self.n)),read(self.uv)


def shade(o,uv,density,sigma):
    """Precompute the soft contact below fine hairs on the existing UV chart."""
    o.roots.append((uv.reshape(-1,2),density,sigma))


def pigment(o,rgb):
    """Resolve tiny root shadows per texel instead of darkening a whole forehead polygon."""
    h,w = rgb.shape[:2]
    for uv,mass,sigma in o.roots:
        pos = uv*[w-1,h-1]
        scale = h/2048.
        margin = int(4*sigma*scale)+2
        base = np.maximum(0,np.floor(pos.min(0)).astype(int)-margin)
        end = np.minimum([w,h],np.ceil(pos.max(0)).astype(int)+margin)
        x,y = (pos-base).T
        coverage = np.zeros((end-base)[::-1],dtype='f')
        i,j = x.astype(int),y.astype(int)
        u,v = x-i,y-j
        for a,b,power in ((0,0,(1.-u)*(1.-v)),(1,0,u*(1.-v)),(0,1,(1.-u)*v),(1,1,u*v)):
            np.add.at(coverage,(j+b,i+a),power)
        strength = cv2.GaussianBlur(coverage,(0,0),sigma*scale)
        tint = np.exp(-mass*strength*scale*scale)[...,None]
        pixels = rgb[base[1]:end[1],base[0]:end[0]]
        pixels[:] = np.rint(pixels*tint).astype('u1')


def strands(o,tag,p,w,n,radius,tint):
    """Tapered, double-sided strands with rounded normals in one draw batch."""
    count,steps,_ = p.shape
    tangent = unit(np.gradient(p,axis=1))
    axis = unit(np.cross(tangent,n))
    outward = unit(np.cross(axis,tangent))
    signs = np.array([-1.,1.])[None,None,:,None]
    sides = signs * axis[:,:,None,:]
    vertices = p[:,:,None,:]+o.k*.001*radius[:,:,None,None]*sides
    normal = unit(outward[:,:,None,:]+.53*sides)
    weights = np.broadcast_to(w[:,:,None,:],(*vertices.shape[:3],w.shape[-1]))
    idx = np.arange(2*count*steps).reshape(count,steps,2)[:,:-1,0]
    tri = idx[...,None,None]+np.array([[0,1,2],[2,1,3]])
    dye = np.broadcast_to(tint[:,:,None,:],vertices.shape)
    # Sample the procedural hair fibre along each shaft with a separate
    # phase per root. Keep UV derivatives finite even on the thinnest tip.
    uv = np.empty((*vertices.shape[:3],2))
    spread = np.maximum(.00056,radius*.009)[:,:,None]
    uv[:,:,:,0] = (np.arange(count)[:,None,None]*.0731)%1.+signs[...,0]*spread
    arc = np.linalg.norm(np.diff(p,axis=1),axis=-1).cumsum(1)
    uv[:,:,:,1] = np.column_stack([np.zeros(count),arc/.274])[:,:,None]
    o.emit('Lock',vertices,weights,uv,tri.reshape(-1,3),dye,N=normal,tag=tag)


def brows(o,face,style,rng):
    for eye,(side,g) in zip(o.a.eye,LR):
        count = round(style.count*1.17)
        u = rng.beta(1.27,1.54,(count,1))
        level = rng.uniform(-1.,1.,(count,1))
        t = np.linspace(0.,1.,6)[None,:]
        offset = style.lift*g
        length = rng.uniform(.71,1.31,u.shape)
        # Roots by the bridge point up. Growth turns outward near the
        # arch, then fans down in shorter strands beyond the crest.
        run = (.85+4.65*ease(u/.42)-1.42*ease((u-.66)/.34))*length
        run += rng.normal(0.,.51,u.shape)
        x = -16.52+(style.end+15.45)*u + t*run
        along = (x+16.52)/(style.end+16.52)
        crest = .585+.027*g+.023*style.lift
        high = style.arch+offset
        slope = np.where(along<crest,(high-style.inside-.24*offset)/crest**2,
                         (high-style.tail)/(1.-crest)**2)
        arc = high-slope*(along-crest)**2
        arch = .77+.26*np.sin(4.4*u)-.41*ease((u-.55)/.46)
        shift = (2.16-1.94*ease(u/.51)-1.14*level*ease(u/.32))*length
        shift += rng.normal(0.,.47,u.shape)
        drift = .17*np.sin(16.*along+.41*g)+.13*np.sin(38.*along)
        z = arc + drift + .49*level*style.breadth*arch + shift*(t-.41)
        z += (.63-.62*u)*np.sin(pi*t)+rng.normal(0.,.24,u.shape)
        origin = eye+o.k*.001*np.stack([g*x,0.*x+132.,z],-1)
        p,w,n,uv = face.sample(origin)
        lift = .024+rng.uniform(.12,.42,u.shape)*np.sin(t*pi)+.092*t
        p += n*o.k*.001*lift[...,None]
        radius = rng.uniform(.073,.148,u.shape)*(.31+.71*np.sin((t+.21)*2.53)**.71)
        radius[:,-1] = .018
        dye = o.hair*rng.uniform(1.34,3.23,u.shape)
        grey = rng.random(u.shape)<style.silver
        dye = between(dye,colour(0xbda894),grey[:,0]*rng.uniform(.27,.85,count))
        tint = dye[:,None,:]*(.7+.53*t)[...,None]
        strands(o,'brows',p,w,n,radius,tint)
        shade(o,uv,.285,2.35)


def rims(o,face,eye,index,g):
    """Find the opening by testing which surface a frontal ray meets first."""
    globe = Shell(o.buffers[o.pieces['eyes'][index*2]])
    x,z = np.meshgrid(np.linspace(-16.,17.,161),np.linspace(-11.,9.,161))
    start = eye+.001*o.k*np.stack([x*g,0.*x+90.,z],axis=-1)
    skin = face.cast(start)['tfar']
    iris = globe.cast(start)['tfar']
    opening = (skin>iris+.00001).reshape(x.shape)
    active = opening.sum(0)>=3
    if active.sum()<60:
        raise ValueError(f'Check the eyelid opening for {o.name}')
    xx = x[0,active]
    low = np.where(opening,z,100.).min(0)[active]
    high = np.where(opening,z,-100.).max(0)[active]
    return xx,gaussian_filter1d(high,2.),gaussian_filter1d(low,2.)


def lid(o,face,eye,side,g,xx,high,low):
    """Close to the measured lower rim. The temporal corner differs on every skull."""
    ix = o.pieces['visible'][0]
    mat,v,w,uv,f,c,n = o.buffers[ix]
    x,y,z = ((v-eye)*1000./o.k).T
    x = g*x
    hi,lo = np.interp(x,xx,high),np.interp(x,xx,low)
    joint = o.rig.b['lid'+side]
    current = w[:,joint]
    influence = ease((x-xx[0]+2.3)/1.55)*ease((xx[-1]-x+2.3)/1.55)*ease((y-3.)/5.)
    influence *= ease((z-lo+4.)/3.)*ease((hi+9.8-z)/2.)
    rim = ease(.5+(z-.5*(hi+lo))/np.maximum(1.72,(hi-lo)*.795))
    rim *= ease((hi+8.8-z)/8.32)
    # Vertical travel of a point rotated through the 34 degree blink arc.
    angle = np.deg2rad(34.)
    travel = y*np.sin(angle)+z*(1.-np.cos(angle))
    strength = np.minimum(.985,(hi-lo+.88)/np.maximum(travel,5.))
    target = current+(rim*strength-current)*influence
    original = w.copy()
    original[:,joint] = 0.
    peeled = original.sum(axis=1)
    original[peeled<1.e-7] = o.rig.weight('head')
    original *= ((1.-target)/original.sum(axis=1))[:,None]
    original[:,joint] = target
    original[influence<=0.] = w[influence<=0.]
    face.w = original
    o.buffers[ix] = mat,v,original,uv,f,c,n


def lashes(o,face,style,rng):
    for index,(side,g) in enumerate(LR):
        eye = o.a.eye[index]
        xx,high,low = rims(o,face,eye,index,g)
        lid(o,face,eye,side,g,xx,high,low)
        def line(u,upper):
            x = xx[0]+(xx[-1]-xx[0])*u
            z = np.interp(x,xx,high if upper else low)+(.41 if upper else -.29)
            origin = eye+o.k*.001*np.stack([x*g,0.*x+95.,z],-1)
            return face.sample(origin)

        for upper in (True,False):
            # The lower rim catches a narrow, warm reflection. Its fibres
            # are finer, shorter and more sparsely spaced than the upper fan.
            curve = np.linspace(.026,.987,57)
            p,w,n,uv = line(curve,upper)
            thickness = (.047+(.19 if upper else .114)*np.sin(pi*curve)**.62)
            tint = o.hair*1.84 if upper else colour(0xc9987c)
            o.tube('Lock',p+.000063*o.k*n,w,o.k*.001*thickness,tint,n=4,tag='lashes')
            shade(o,uv,.37 if upper else .159,.94)
            count = 63 if upper else 24
            u = np.linspace(.138,.977,count)+rng.uniform(-.014,.014,count)
            root,w,n,uv = line(u,upper)
            t = np.linspace(0.,1.,5)[None,:]
            length = rng.uniform(3.1,5.18,count)*style.lash*(.77+.26*np.sin(pi*u))
            if not upper:
                length *= rng.uniform(.35,.58,count)
            fan = -.32+.92*u+rng.normal(0.,.076,count)
            a = (g*fan*length)[:,None]*t
            b = length[:,None]*t*(.81-.24*t)
            curl = rng.uniform(.39,.68,count)[:,None]
            c = length[:,None]*(curl*t*t-.19*t if upper else -.64*t)
            pos = root[:,None,:]+.001*o.k*np.stack([a,b,c],axis=-1)
            radius = rng.uniform(.077,.136,(count,1))*(1.-.91*t**1.6)
            if not upper:
                radius *= .57
            colour_var = rng.uniform(1.23,2.41,(count,1))
            tint = (o.hair*colour_var)[:,None,:]*(.81+.56*t)[...,None]
            normal = unit(n+[0.,.24,.79 if upper else -.16])
            joints = np.broadcast_to(w[:,None,:],(*pos.shape[:2],w.shape[1]))
            strands(o,'lashes',pos,joints,normal[:,None,:],radius,tint)


def dress(o,style=None):
    replace(o,'brows','lashes')
    o.roots = []
    style = style or STYLES[o.name]
    face = Shell(o.buffers[o.pieces['visible'][0]])
    rng = np.random.default_rng(stonework.seedfor(o.name+' roots'))
    brows(o,face,style,rng)
    lashes(o,face,style,rng)
