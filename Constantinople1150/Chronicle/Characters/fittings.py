"""Optional travel gear. Each piece is a skinned glTF on the original rest rig.

Draft the pieces while the tunic, bag seams and hand topology are available.
Keep the geometry separate from the base character. In a runtime, fit it to
the live skeleton using fittings.mjs or equivalent host-engine code.
"""
from __future__ import annotations

from collections import defaultdict
from copy import copy
from functools import lru_cache
import json
from math import pi, tau
import re

import numpy as np

from gltf import Model, jpeg
from kit import HERE, LR, angle, between, colour, ease, surface, unit
from performance import socket

PIECES = ('quilted', 'sash', 'sash_quilted', 'wraps', 'wraps_view')
WEAVE = 'TravelLinen'
TRIM = 'TravelLeather'
BRASS = 'CopperThin'


def read(path=HERE/'fittings.json'):
    """Dimensions are in metres, relative to the standard cutting pattern."""
    data = json.loads(path.read_text('utf8'))
    options = {'quilted': {'channels': (4,9), 'padding': (.005,.016)},
               'sash': {'width': (.06,.10)}, 'wraps': {'laps': (2,5)}}
    if set(data)!=set(options):
        raise ValueError('Expected the three garment patterns from fittings.json')
    for key,limits in options.items():
        spec = data[key]
        for label in ('cloth','binding','thread'):
            if not re.fullmatch(r'#[0-9a-fA-F]{6}',spec[label]):
                raise ValueError(f'{key}.{label} needs a #rrggbb colour')
        for label,(lo,hi) in limits.items():
            value = spec[label]
            allowed = (int,) if isinstance(lo,int) else (float,int)
            if type(value) not in allowed or not lo<=value<=hi:
                raise ValueError(f'{key}.{label} must be in {lo}..{hi}')
    return data


@lru_cache(maxsize=1)
def textiles():
    """A seamless linen weave with small irregularities along each yarn."""
    n = 512
    u,v = np.mgrid[0:n,0:n].astype('f')/n
    rng = np.random.default_rng(1150413)
    knots = .24*np.cos(tau*(v*3.-u))+.18*np.cos(tau*(2.*v+7.*u))
    grain = .05*rng.normal(size=u.shape)
    a = np.sin(tau*117.*u+knots+.17*np.cos(tau*9.*u))
    b = np.sin(tau*101.*v+knots+.19*np.sin(tau*6.*v))
    above = np.tanh(4.3*a*b)
    ridges = .5*((1.+above)*a+(1.-above)*b)
    depth = .44*ridges+.23*(a+b)+grain
    base = 223.+15.*depth+9.*knots+41.*grain
    normal = unit(np.stack([.19*(np.roll(depth,1,axis=1)-np.roll(depth,-1,axis=1)),
                            .19*(np.roll(depth,1,axis=0)-np.roll(depth,-1,axis=0)),
                            np.ones_like(depth)],-1))
    surface[WEAVE] = dict(color=[1.]*3,metal=0.,rough=.893,colorMap='Linen_C',
                          normalMap='Linen_N',normalScale=.47,both=True)
    surface[TRIM] = dict(color=[1.]*3,metal=0.,rough=.63,both=True)
    return {'Linen_C':jpeg(np.repeat(base[...,None],3,axis=-1),88),
            'Linen_N':jpeg((normal+1.)*127.5,85)}


def dye(spec,key):
    return colour(int(spec[key][1:],16))


class Grid:
    """Sample a district sheet along its measured columns and graded rows."""
    def __init__(self,o,tag,index=0):
        m,v,w,t,f,c,n = o.buffers[o.pieces[tag][index]]
        width = int(f[0].max())
        self.data = [a.reshape(-1,width,a.shape[-1]) for a in (v,w,n)]
        self.height = len(self.data[0])
        self.count = width-1

    def at(self,row,col):
        if self.count<2:
            raise ValueError('The garment pattern is not a sheet')
        row = np.where(row<0,row+self.height,row)
        if np.min(row)<0. or np.max(row)>self.height-1:
            raise ValueError('Garment row out of bounds')
        x = col%self.count
        i = np.minimum(np.floor(row).astype(int),self.height-2)
        j = np.floor(x).astype(int)
        def at(field):
            a = between(field[i,j],field[i,j+1],x-j)
            b = between(field[i+1,j],field[i+1,j+1],x-j)
            return between(a,b,row-i)
        p,w,n = [at(field) for field in self.data]
        return p,w,unit(n)


def layer(o):
    result = copy(o)
    result.buffers = []
    result.pieces = defaultdict(list)
    return result


def primitives(outfit):
    """Batch by physical finish, leaving skin weights at authoring precision."""
    by = defaultdict(list)
    for material,*fields in outfit.buffers:
        by[material].append(fields)
    for material,group in by.items():
        v,w,t,f,c,n = zip(*group)
        offsets = np.cumsum([0]+[len(p) for p in v[:-1]])
        faces = np.concatenate([row+base for row,base in zip(f,offsets)])
        lift = 1.29 if material==WEAVE else 1.
        yield (material,np.concatenate(v),np.concatenate(w),np.concatenate(t),
               faces,np.concatenate(c)*lift,np.concatenate(n))


def thread(o,points,weights,size,shade,material=WEAVE):
    o.tube(material,points,weights,o.k*size,shade,n=5,tag='bound')


def seams(o,points,weights,shade,every=2):
    """Running stitches set into a crease. The needle follows both endpoints."""
    for i in range(1,len(points)-1,every):
        thread(o,points[i:i+2],weights[i:i+2],.00072,shade)


def panel_normal(p,n,k):
    radial = unit((p-k*np.array([0.,.027,0.]))*[1.,1.,0.])
    return unit(.64*radial+.36*n)


def quilting(o,source,spec):
    """Four padded panels, a rolled armhole and an opening over the breast."""
    base = Grid(source,'tunic')
    channels = spec['channels']
    k = o.k
    cloth,edge,yarn = [dye(spec,name) for name in ('cloth','binding','thread')]
    fronts = {}
    for back in (False,True):
        for sign in (-1,1):
            u,v = np.meshgrid(np.linspace(0.,1.,channels*10+1),np.linspace(0.,1.,46))
            top = 1.-(.049 if not back else .013)*ease((.42-u)/.42)
            row = np.interp(v*top,[0.,.044,.159,.313,.493,.681,.84,.944,1.],
                            [-14.1,-13.,-12.,-11.,-10.,-9.,-8.,-7.,-5.71])
            arm = ease((v-.196)/.363)
            span = base.count*.25 - 9.4*arm+3.28*ease((v-.837)/.163)
            start = 0. if back else .224
            col = start+u*(span-start)
            col = base.count*.5+sign*col if back else -sign*col
            p,w,n = base.at(row,col)
            outward = panel_normal(p,n,k)
            # A channel with a soft rounded belly between stitched valleys.
            rise = np.abs(np.sin(pi*channels*u))**.82
            pinch = ease(v/.037)*ease((1.-v)/.043)
            relief = (.0078+spec['padding']*rise)*(.69+.31*pinch)
            warp = np.sin(21*v+13*u+.67*sign)+.51*np.cos(33*v-8*u)
            relief += .00098*warp*pinch
            p += outward*k*relief[...,None]
            p[:,:,2] += k*.0027*np.sin(7.*u+5.*v)*pinch
            tint = cloth*(.69+.34*rise+.021*warp)[...,None]
            tint[:,0:3] = edge
            tint[[0,1,-1,-2]] = edge
            tint[:,-2:] = between(tint[:,-2:],edge,arm[:,-2:])
            o.sheet(WEAVE,p,w,tint,cyclic=False,flip=(sign>0)!=back,tag='pad',scale=.153)
            if not back:
                fronts[sign] = p,w
                thread(o,p[:,0],w[:,0],.0034,edge,TRIM)
                seams(o,p[:,2]+k*.0014*outward[:,2],w[:,2],yarn)
            else:
                # Join the two panels along the clavicle, retaining the
                # original tunic seam weights on both sides of the bridge.
                start = (channels//2)*10
                a,wa = fronts[sign]
                x,y = np.meshgrid(u[0,start:],np.linspace(0.,1.,18))
                cap = between(a[-1,start:],p[-1,start:],y)
                cap[:,:,2] += k*np.sin(pi*y)*(.026+.004*np.abs(np.sin(pi*channels*x)))
                wc = between(wa[-1,start:],w[-1,start:],y)
                dye_cap = cloth*(.71+.29*np.abs(np.sin(pi*channels*x)))[...,None]
                dye_cap[:,[0,-1]] = edge
                o.sheet(WEAVE,cap,wc,dye_cap,cyclic=False,flip=sign>0,tag='pad',scale=.152)
                for j in (0,-1):
                    thread(o,cap[:,j],wc[:,j],.00345,edge,TRIM)
            for j in range(10,channels*10,10):
                seams(o,p[:,j]+k*.00083*outward[:,j],w[:,j],yarn*.73)
            for i in (0,-1):
                thread(o,p[i],w[i],.0033,edge,TRIM)
            thread(o,p[12:,-1],w[12:,-1],.0039,edge,TRIM)
    # The closure is low enough to clear the traveller's original brooch.
    t = np.linspace(0.,1.,11)
    for row in (5,14,23,32,40):
        a,wa = fronts[-1]
        b,wb = fronts[1]
        point = between(a[row,5],b[row,5],t)+k*np.sin(pi*t)[:,None]*[0.,.009,-.0019]
        wt = between(wa[row,5],wb[row,5],t)
        thread(o,point,wt,.00325,edge,TRIM)
        for i in (0,-1):
            o.bead(BRASS,point[i],wt[i],k*np.array([.0043,.0029,.0043]),0xb99357,n=8,m=5,tag='stud')


def bundle(o,pivot,wt,down,cloth,edge,yarn):
    """A short rolled cloth against the existing satchel strap, bound tightly."""
    k = o.k
    along = unit(np.cross(down,[0.,1.,0.]))
    outward = np.array([0.,-1.,0.])
    height = np.cross(along,outward)
    centre = pivot+k*.052*outward
    angle = np.linspace(0.,tau,64,endpoint=False)
    length = np.linspace(-1.,1.,39)
    a,t = np.meshgrid(angle,length)
    dent = np.exp(-(t/.297)**4)
    radius = .042 - .009*dent + .002*np.sin(7*a+3*t) + .001* np.cos(13*a-5*t)
    radius *= 1.-.116*ease((abs(t)-.83)/.17)
    line = .129*t + .003*np.sin(4*a+t)
    radial = np.cos(a)[...,None]*outward+np.sin(a)[...,None]*height
    p = centre+k*(line[...,None]*along+radius[...,None]*radial)
    dye = colour(0x9e7755)*(.916+.088*np.cos(7*a+3*t)-.063*dent)[...,None]
    dye[[1,-2]] *= .59
    o.sheet(WEAVE,p,wt,dye,tag='roll',scale=.133)
    for sign,j in ((-1,0),(1,-1)):
        anchor = centre+k*sign*.128*along
        # Close each end and expose the concentric layers of rolled linen.
        cap = between(anchor,p[j],np.linspace(.005,1.,8)[:,None])
        o.sheet(WEAVE,cap,wt,0x705540,tag='turn',flip=sign>0,scale=.122)
        u = np.linspace(0.,tau*4.89,169)
        r = np.linspace(.001,.035,len(u))
        end = anchor+k*sign*.003*along
        path = end+k*r[:,None]*(np.cos(u)[:,None]*outward+np.sin(u)[:,None]*height)
        thread(o,path,wt,.00347,0xb99a73)
    belt = p[15:24]+k*.0038*radial[15:24]
    dye = np.broadcast_to(cloth,belt.shape).copy()
    dye[[1,7]] = edge
    o.sheet(WEAVE,belt,wt,dye,tag='tie',scale=.113)
    for j in (0,-1):
        loop = np.vstack([belt[j],belt[j,:1]])
        thread(o,loop,wt,.00175,yarn)


def carrying_sash(o,source,spec,over,padding):
    """From hip to shoulder with a second cutting allowance for the padded vest."""
    k = o.k
    cloth,edge,yarn = [dye(spec,name) for name in ('cloth','binding','thread')]
    base = Grid(source,'tunic')
    u,v = np.meshgrid(np.linspace(-1.,1.,25),np.linspace(0.,1.,66))
    width = spec['width']/.08
    # The keeper sits inside the staff's return arc, near the buckle.
    throat = 1.-.26*ease((.243-v)/.211)-.18*ease((v-.89)/.1)
    row = -13.61+7.59*v+.42*u*width*throat
    col = 11.85-25.27*v + 2.93*u*width*throat + .31*np.sin(v*pi*2.)
    p,w,n = base.at(row,col)
    radial = panel_normal(p,n,k)
    gather = .0027*np.cos(5.6*u+1.7*np.sin(4*v))+.0019*np.sin(11*u+3.*v)
    gather += .0016*np.sin(13.*v-4.*u)
    thickness = .011+(.008+padding)*over+.003*ease((.31-abs(v-.597))/.089)
    thickness += .0054*over*ease((5.-abs(col))/3.)
    p += k*radial*(thickness+gather-.022*ease((.048-v)/.048))[...,None]
    tint = cloth*(.93+18.*gather)[...,None]
    tint[:,[1,2,-2,-3]] = edge
    tint[:,[4,-5]] *= .47
    o.sheet(WEAVE,p,w,tint,cyclic=False,tag='band',scale=.137)
    for side in (0,-1):
        thread(o,p[:,side],w[:,side],.00192,cloth*.79)
    for side in (3,-4):
        seams(o,p[:,side]+radial[:,side]*k*.00091,w[:,side],yarn)
    for j in (4,7):
        arc = p[j]+radial[j]*.002*k
        thread(o,arc,w[j],.004,edge)
    # Turn the cloth over the keeper and let it settle against the hip.
    # The upper edge inherits the exact vertices and weights of the keeper.
    a,b = np.meshgrid(u[0],np.linspace(0.,1.,23))
    turn = .0049*np.cos(4.77*a-3.1*b)+.0029*np.sin(12.*a+3.*b)
    end,lower,_ = base.at(-18.9,9.02+width*3.54*a)
    end += k*np.stack([-.005*a,.021+turn,-.046+.007*a+.0031*np.sin(3*a)],-1)
    tail = between(p[6],end,b)
    tail += k*np.sin(pi*b)[...,None]*np.stack([-.004*a,.004+turn,-.0041*a],-1)
    wt = between(w[6],lower,b)
    colour_map = cloth*(.97+7.*turn)[...,None]
    colour_map[-3] = edge
    colour_map[:,[1,-2]] = edge
    o.sheet(WEAVE,tail,wt,colour_map,cyclic=False,tag='tail',scale=.12)
    thread(o,tail[-1],wt[-1],.00193,yarn)
    front,upper = p[-1],w[-1]
    # Keep the leather slide and the satchel visible under the new bundle.
    m,p,w,t,f,c,n = source.buffers[source.pieces['sling'][0]]
    p = p.reshape(-1,int(f[0].max()),3)
    w = w.reshape(*p.shape[:2],-1)
    if p.shape[:2]!=(125,9):
        raise ValueError('Update bundle placement to match the revised cloak strap')
    roll = p[61,4]
    down = unit(p[74,4]-p[48,4])
    bundle(o,roll,w[61,4],down,cloth,edge,yarn)
    band = p[:86].copy()
    band[:,:,1] -= k*.0038
    tint = np.broadcast_to(cloth,band.shape).copy()
    tint[:,[1,-2]] = edge
    o.sheet(WEAVE,band,w[:86],tint,cyclic=False,flip=True,tag='tie',scale=.127)
    for j in (0,-1):
        thread(o,band[:,j],w[:86,j],.00191,edge)
    # The strap curves over the same shoulder as the satchel. Both ends
    # meet their respective strips exactly, even when the cloak flares.
    a,b = np.meshgrid(u[0],np.linspace(0.,1.,32))
    s = (1.-u[0])*4.
    i = np.minimum(np.floor(s).astype(int),7)
    rear = between(band[0,i],band[0,i+1],s-i)
    lower = between(w[0,i],w[0,i+1],s-i)
    h = np.sin(pi*b)**.71
    cap = between(front,rear,b)
    cap[:,:,0] += k*.0049*h
    cap[:,:,2] += k*h*(.079-.003*a+.0019*np.cos(11.*a+4.*b)+.012*ease((.53-b)/.12))
    # Neck to clavicle to mantle, in stages. Blending the far ends
    # directly can leave seven active joints on a four-weight vertex.
    shoulder = np.zeros_like(upper)
    shoulder[:,o.rig.b['clavicle_l']] = 1.
    cloak = np.zeros_like(lower)
    np.put_along_axis(cloak,np.argmax(lower,axis=-1)[:,None],1.,axis=-1)
    wt = between(upper,shoulder,ease(b/.389))
    wt = between(wt,cloak,ease((b-.389)/.229))
    wt = between(wt,lower,ease((b-.618)/.382))
    tint = np.broadcast_to(cloth,cap.shape).copy()
    tint[:,[1,2,-2,-3]] = edge
    o.sheet(WEAVE,cap,wt,tint,cyclic=False,tag='turn',scale=.122)
    for j in (0,-1):
        thread(o,cap[:,j],wt[:,j],.00188,cloth*.79)


def clipped(faces,planes):
    """Clip skin triangles in barycentric coordinates, retaining the bind weights.

    Each plane supplies a signed distance at each source vertex. Positive is
    inside. No projection onto an idealised palm is needed at the thumb.
    """
    live = np.all((planes[faces]>=0.).any(axis=1),axis=1)
    points,ids,tri,edges = [],[],[],[]
    basis = np.eye(3)
    for face in faces[live]:
        values = planes[face]
        polygon = basis
        for distance in values.T:
            d = polygon @ distance
            if d.min()>=0.:
                continue
            cut = []
            for i,end in enumerate(polygon):
                last = polygon[i-1]
                inside = d[i]>=0.
                if inside!=(d[i-1]>=0.):
                    q = d[i-1]/(d[i-1]-d[i])
                    cut.append(last+q*(end-last))
                if inside:
                    cut.append(end)
            polygon = np.asarray(cut)
            if len(polygon)<3:
                break
        if len(polygon)<3:
            continue
        base = len(points)
        points.extend(polygon)
        ids.extend([face]*len(polygon))
        tri.extend((base,base+i-1,base+i) for i in range(2,len(polygon)))
        # The intersections with a cutting plane form a continuous binding.
        border = np.abs(polygon @ values)<1.e-8
        for i in range(len(polygon)):
            prev = (i-1)%len(polygon)
            if (border[i]&border[prev]).any():
                edges.append((base+prev,base+i))
    coeff,indices = np.asarray(points),np.asarray(ids)
    def interpolate(field):
        return np.einsum('ij,ijk->ik',coeff,field[indices])
    return interpolate,np.array(tri,dtype=int),np.array(edges,dtype=int)


def winding(o,source,side,g,spec):
    """Bias-cut strips on the hand carry the actual skin weights at both seams."""
    k = o.k
    cloth,edge,yarn = [dye(spec,name) for name in ('cloth','binding','thread')]
    m,v,w,uv,f,c,n = source.buffers[source.pieces['visible'][0]]
    hand,_,rest = socket(o.rig,side)
    frame = rest @ angle(18.,'X')
    x,y,z = (((v-o.a.joint(hand)) @ frame)/k).T
    # Free the thumb and leave the middle and distal knuckles exposed.
    # Leave at least one fold over its neighbour along the little-finger
    # edge. Otherwise a tight grip exposes a diagonal slit in the palm.
    for j,(low,high,tilt) in enumerate(((-.011,.034,.061),(.021,.061,.144),(.040,.079,-.154))):
        planes = np.column_stack([y-low-tilt*z,high-y+tilt*z,.0417+.199*y-z,.046+z,
                                  .056-np.abs(x),g*v[:,0]-.21])
        sample,faces,seams = clipped(f,planes)
        normals = unit(sample(n))
        pulp = ease(-g*sample(x[:,None])[:,0]/.016)
        depth = (.0019+.00071*j)*(1.-.31*pulp)
        p = sample(v)+k*depth[:,None]*normals
        weights = sample(w)
        tint = cloth*(.86+.047*j)
        o.emit(WEAVE,p,weights,sample(uv)*18.,faces,tint,N=normals,tag='wrap')
        # A small turned edge accounts for the thickness of the linen.
        segments = np.linalg.norm(p[seams[:,0]]-p[seams[:,1]],axis=1)
        hidden = sample(planes[:,1,None])[:,0]<1.e-8
        for first,last in seams[segments>.00027]:
            if j<2 and hidden[first] and hidden[last]:
                continue
            index = [first,last]
            thread(o,p[index],weights[index],.00069,yarn if j==2 else edge)


def wrappings(o,source,spec):
    cloth,edge,yarn = [dye(spec,name) for name in ('cloth','binding','thread')]
    laps = spec['laps']
    for index,(side,g) in enumerate(LR):
        winding(o,source,side,g,spec)
        sleeve = Grid(source,'sleeves',index)
        u,v = np.meshgrid(np.linspace(0.,1.,96,endpoint=False),np.linspace(0.,1.,8))
        for j in range(laps):
            slope = .56*np.sin(tau*u+1.3*j+g*.65)
            row = .85+(j+1.15*v)*8.26/laps+slope
            p,w,n = sleeve.at(row,u*sleeve.count)
            depth = .0034+.0018*np.sin(v*pi)+.00068*np.sin(u*tau*4.+v*pi)
            p += o.k*depth[...,None]*n
            tint = cloth*(.78+.22*np.sin(pi*v)+.041*np.cos(tau*7*u+3*j))[...,None]
            if j==laps-1:
                tint[5] = edge
            o.sheet(WEAVE,p,w,tint,tag='wrist',scale=.124)
            thread(o,np.vstack([p[0],p[0,:1]]),np.vstack([w[0],w[0,:1]]),.00124,yarn)
        centre = p[3,16]
        mount = w[3,16]
        o.bead(WEAVE,centre,mount,o.k*np.array([.009,.012,.011]),cloth,n=12,m=7,tag='knot')


def garments(source,hands,recipe,appearance):
    resources = textiles()
    for key in ('quilted','sash','sash_quilted','wraps'):
        addon = layer(source)
        gear = 'sash' if key=='sash_quilted' else key
        if gear=='quilted':
            quilting(addon,source,recipe['quilted'])
        elif gear=='sash':
            carrying_sash(addon,source,recipe['sash'],key=='sash_quilted',recipe['quilted']['padding'])
        else:
            wrappings(addon,source,recipe['wraps'])
        garment = Model(key,hands.model.folder)
        garment.skin(source.rig,{})
        garment.resource.update(resources)
        view = None
        if gear=='wraps':
            view = Model('wraps_view',hands.model.folder)
            view.skin(hands.model.rig,{})
            view.resource.update(resources)
        for mat,*fields in primitives(addon):
            garment.primitive(key+'_'+mat,mat,*fields,view='arms' if view else 'body')
            if view:
                hands.mesh(mat,*fields,target=view)
        slot = 'armor' if gear=='quilted' else 'accessory'
        meta = dict(kind='fitting',slot=slot,gear=gear,appearance=appearance,
                    recipe=recipe[gear],unit='metre',up='+Y',forward='+Z')
        if gear=='sash':
            meta['over'] = 'quilted' if key=='sash_quilted' else 'linen'
        yield key,garment.save(actor='player',**meta)
        if view:
            yield view.key,view.save(actor='player_view',**meta)
