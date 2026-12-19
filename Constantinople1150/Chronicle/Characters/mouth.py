"""Articulate the existing CC0 lip loops and fit a small dental arcade.

Space in the generator is X across the face, Y forward, Z up. Measurements
in millimetres use the 1.731 m pattern. The glTF export swaps Y and Z.
No extra texture or pose library is required.
"""
from __future__ import annotations

from collections import defaultdict
from math import pi

import numpy as np
from scipy.interpolate import CubicSpline

from kit import bakers, between, colour, ease, stonework, surface, unit


# Centre vertices of concentric loops on the hashed MPFB body, travelling
# from the philtrum inwards, past the lip seam to the inside of the mouth.
# A loop has 38 vertices. The 19th step reaches the opposite lower lip.
RINGS = (5342,362,455,466,467,509,468,474,520,537,554,571,588,605)
UPPER = np.array([.021,.28,.59,.81,.956,1.,1.,1.,.94,.67,.20,.03,0.,0.])
LOWER = np.array([.017,.28,.59,.83,.963,1.,1.,1.,.92,.66,.25,.07,0.,0.])
JAW = np.array([.04,.38,.71,.93,1.,1.,1.,1.,1.,.98,.91,.78,.54,.21])
# The CC0 guides only define planes and a bite line. Loft a crown against
# each interval along the two curves. The widths and wear are art direction.
ARCHES = (
    ('upper', (15069,15086,15071,15070,15085,15078,15077,15076,15080),
     (8.43,6.64,7.18,6.7,6.9), (10.4,8.79,9.87,8.23,7.74)),
    ('lower', (15010,15001,15002,15003,15004,15005,15006,15007,15008),
     (5.54,6.07,6.89,7.11,7.3), (8.89,9.13,9.64,8.13,7.8)),
)


def lip_rings(o, tex):
    """Recover a ring by walking across opposite edges of each quad.

    Match its UV corners to the dressed skin, including seam duplicates.
    A nearest-position search here could cross from one closed lip to the
    other after an individual portrait adjustment.
    """
    a = o.a
    faces = a.quads()
    x,y,z = ((a.V-np.mean(a.eye,axis=0))*1000./o.k).T
    near = (abs(x)<51.) & (abs(z+71.)<41.) & (y>-12.)
    adjacent,side = defaultdict(set),defaultdict(set)
    for quad in faces[near[faces].any(1)]:
        for i,p in enumerate(quad):
            q,r = quad[i-1],quad[(i+1)%4]
            adjacent[p].update((q,r))
            side[p,q].add(r)
            side[p,r].add(q)
    ring = np.empty((len(RINGS),38),dtype=int)
    for row,first in zip(ring,RINGS):
        row[0] = first
        row[1] = max(adjacent[first],key=lambda j: x[j])
        for i in range(2,39):
            p,q = row[i-2:i]
            candidates = adjacent[q]-side[q,p]-{p}
            if len(candidates)!=1:
                raise ValueError('Missing MPFB lip loop at vertex '+str(q))
            nxt = next(iter(candidates))
            if i<38:
                row[i] = nxt
            elif nxt!=first:
                raise ValueError('Open MPFB lip loop at vertex '+str(q))
    if ring[7,19]!=493 or len(np.unique(ring))!=ring.size:
        raise ValueError('Unexpected MPFB mouth topology')

    uv = a.uv.copy()
    uv[:,1] = 1.-uv[:,1]
    chart = np.rint(uv.astype('f8')*1.e7).astype('i')
    wanted = np.isin(faces,ring)
    label = np.full(len(a.V),-1,dtype=int)
    label[ring.ravel()] = np.arange(ring.size)
    corners = chart[a.uvw[:,::-1][wanted]]
    mapped = dict(zip(map(tuple,corners),label[faces[wanted]]))
    coded = np.rint(tex.astype('f8')*1.e7).astype('i')
    chart_id = np.array([mapped.get(tuple(t),-1) for t in coded])
    chosen = np.flatnonzero(chart_id>=0)
    if len(np.unique(chart_id[chosen]))!=ring.size:
        raise ValueError('Incomplete lip UV chart on '+o.name)
    return chosen,np.unravel_index(chart_id[chosen],ring.shape)


def seal(o,v,w,idx,row,column):
    """Join both rims along the measured contact line, deep inside the lips.

    The upper path has three extra vertices on each side. Match them to
    midpoints of the opposite segments. Equal translations then preserve
    contact while the existing cheek controls turn the corners up or down.
    """
    upper = np.array([0,2,4,6,7,8,9,10,11])
    lower = np.arange(19,10,-1)
    power = np.array([1.,.978,.791,.472,.217,.096,.038,.011,0.])
    strength = np.zeros(38)
    ring = np.empty((38,3))
    ring[column[row==8]] = v[idx[row==8]]
    target = ring.copy()
    for direction in (-1,1):
        a,b = direction*upper,direction*lower
        target[a] = target[b] = .5*(ring[a]+ring[b])
        strength[a] = strength[b] = power
        mid = direction*np.array([1,3,5])
        target[mid] = .5*(target[mid-1]+target[mid+1])
        strength[mid] = .5*(strength[mid-1]+strength[mid+1])
    falloff = np.array([0.,0.,0.,0.,.042,.135,.29,.55,1.,.41,.09,0.,0.,0.])
    v[idx] += (target-ring)[column]*falloff[row,None]
    seam = row==8
    slots = column[seam]
    cheeks = between(o.rig.weight('crease_r'),o.rig.weight('crease_l'),
                     (slots<=19).astype(float))
    at_lower = (np.minimum(slots,38-slots)>11).astype(float)
    rim = between(o.rig.weight('lip_upper'),o.rig.weight('lip_lower'),at_lower)
    w[idx[seam]] = between(cheeks,rim,strength[slots])


def lips(o):
    """Separate lid-like lip loops even when they nearly share a height."""
    key = o.pieces['visible'][0]
    material,v,w,tex,f,c,n = o.buffers[key]
    idx,(row,column) = lip_rings(o,tex)
    col = np.minimum(column,38-column)
    lower = col>11
    # The upper and lower arcs have different vertex spacing.
    core = np.array([1.,.994,.978,.89,.791,.63,.472,.217,.096,.038,
                     .011,0.,.011,.038,.096,.217,.472,.791,.978,1.])[col]

    rig = o.rig
    before = w[idx].copy()
    # Retain the crease and cheek controls at both corners. Removing the
    # old lower-jaw influence on the upper lip also keeps the moustache up.
    old = rig.b['chin']
    remove = before[:,old]*core*(~lower)
    before[:,old] -= remove
    before[:,rig.b['head']] += remove
    aligned = between(rig.weight('head'),rig.weight('chin'),lower.astype(float))
    strength = core*JAW[row]
    result = between(before,aligned,strength)
    control = between(rig.weight('lip_upper'),rig.weight('lip_lower'),lower.astype(float))
    amount = core*np.where(lower,LOWER[row],UPPER[row])
    result = between(result,control,amount)
    w = w.copy()
    w[idx] = result
    v = v.copy()
    seal(o,v,w,idx,row,column)
    # Keep normals continuous across the duplicates of a UV seam without
    # smoothing between the contacting upper and lower mucosal surfaces.
    a,b,d = v[f].transpose(1,0,2)
    areas = np.cross(b-a,d-a)
    accum = np.zeros_like(n)
    for vertex in f.T:
        np.add.at(accum,vertex,areas)
    joined = np.zeros((len(RINGS),38,3))
    np.add.at(joined,(row,column),accum[idx])
    n = n.copy()
    n[idx] = unit(joined[row,column])
    # Keep the cavity dark past the vermilion seam. This also attenuates
    # the neutral portrait atlas in engines with no local sky visibility.
    tint = between(np.ones(3),np.array([.071,.022,.025]),ease((row-6.05)/2.74))
    c = c.copy()
    c[idx] *= tint
    o.buffers[key] = material,v,w,tex,f,c,n


def signed_power(x,p):
    return np.sign(x)*np.abs(x)**p


def arcade(o,name,indices,widths,heights,rng):
    """Follow that speaker's own upper and lower bite guides, front to back."""
    guide = o.a.quads('helper-'+name+'-teeth')
    if not np.all(np.isin(indices,guide)):
        raise ValueError('Unexpected MPFB dental guide')
    mm = .001*o.k
    origin = np.mean(o.a.eye,axis=0)
    arc = (o.a.V[list(indices)]-origin)/mm
    edge = np.r_[0.,np.linalg.norm(np.diff(arc,axis=0),axis=1).cumsum()]
    mirrored = arc[:0:-1]*[-1.,1.,1.]
    curve = CubicSpline(np.r_[-edge[:0:-1],edge],np.vstack([mirrored,arc]))
    direction = curve.derivative()
    axis = np.array([0.,0.,1.])
    upper = name=='upper'
    ridge = 1. if upper else -1.
    parent = 'head' if upper else 'chin'
    # An anterior crown has thin rounded edges and a broad, flatter face.
    # The sections become rounder and deeper past the canine.
    levels = np.array([0.,.014,.052,.257,.603,.87,.98,1.])[:,None]
    breadth = np.array([0.,.887,.981,.998,1.,.96,.72,0.])[:,None]
    depth = np.array([0.,.49,.69,.92,1.,.95,.68,0.])[:,None]
    phi = np.linspace(0.,2.*pi,16,endpoint=False)[None,:]
    for side in (-1.,1.):
        # Fit the five visible crowns on this side. Both sides continue
        # behind the last angle visible through the corners of the mouth.
        scale = edge[-1]/58.5
        q = np.r_[0.,np.cumsum(widths)]*scale
        for i,(a,b,h) in enumerate(zip(q,q[1:],heights)):
            width = b-a
            molar = ease((i-1.)/2.)
            tilt = rng.uniform(-.26,.26)
            height = h*rng.uniform(.948,1.049)
            x = breadth*width*.498*signed_power(np.cos(phi),.396+.27*molar)
            y = depth*(2.13+1.43*molar)*signed_power(np.sin(phi),.527+.32*molar)
            y += (.64 if upper else -1.12)-1.26-.62*molar
            if i<2 and not upper:
                # The lower incisor edge seats just behind the upper one.
                y -= .51*(1.-ease(levels/.28))
            if i>=2 and upper:
                y -= (.78 if i==2 else 1.51)*ease((levels-.13)/.37)
            if i==2 and not upper:
                y -= .9*ease((levels-.19)/.39)
            y += tilt*x/width+.51*np.sin(levels*2.73)
            z = height*levels+rng.uniform(-.119,.119)+tilt*x/width
            z -= (.52 if upper else .14)*(1.-molar)
            if i==1:
                z += .64 if upper else .23
            if i==2:
                z += (abs(x)*.47-.34)*ease((.37-levels)/.37)
            # Bend the whole cross-section along the arcade. Flat segments
            # overlapped on the inside curve where two crowns turned a corner.
            position = .5*(a+b)+side*x
            front = unit(np.cross(axis,direction(position)))
            p = curve(position)+y[...,None]*front+z[...,None]*axis*ridge
            p[:,:,0] *= side
            # The oral surfaces see very little direct light. Give engines
            # without cavity shadows a softer falloff toward the roots.
            enamel = colour(0xbfb2a1)*rng.uniform(.89,1.04)
            tone = enamel*(.661+.064*np.sin(levels*pi))[...,None]*(1.-.46*molar)
            if not upper:
                tone *= .79
            tone = between(tone,colour(0x261318),ease((levels-.57)/.36))
            tone = tone*(.79+.21*ease((np.sin(phi)+.41)/1.2))[...,None]
            # Adjacent crowns shield their facing sides. A shadow map at
            # street scale misses that fraction of a millimetre, so a side
            # key otherwise paints a bright vertical pinstripe on each edge.
            side_wall = ease((np.abs(np.cos(phi))-.55)/.32)
            side_wall *= ease((np.sin(phi)+.73)/.52)
            tone *= (1.-.28*side_wall[...,None])
            o.sheet('Mouth',origin+p*mm,parent,tone,flip=not upper,tag='mouth')
            index = o.pieces['mouth'][-1]
            material,v,w,uv,f,c,n = o.buffers[index]
            smooth = np.c_[side_wall,side_wall[:,0]]*.93
            labial = np.concatenate([front,front[:,:1]],axis=1)*[side,1.,1.]
            n = unit(between(n.reshape(labial.shape),labial,smooth))
            o.buffers[index] = material,v,w,uv,f,c,n.reshape(-1,3)


def tongue(o):
    """Retain the MPFB tongue surface and ease motion in from its root."""
    helper = o.a.quads('helper-tongue')
    keep,ids = np.unique(helper,return_inverse=True)
    quad = ids.reshape(-1,4)
    f = np.vstack([quad[:,[0,1,2]],quad[:,[0,2,3]]])
    p = o.a.V[keep].copy()
    x,y,z = ((p-np.mean(o.a.eye,axis=0))*1000./o.k).T
    strength = ease((y+32.)/39.)
    p[:,2] -= .00075*o.k*np.exp(-(x/4.1)**2)*strength
    w = between(o.rig.weight('chin'),o.rig.weight('tongue'),strength)
    tint = between(colour(0x180e11),colour(0x35151c),strength*.74)
    tint *= (1.-.21*np.exp(-(x/3.4)**2))[:,None]
    o.emit('Mouth',p,w,np.zeros((len(p),2)),f,tint,tag='mouth')


def dress(o):
    surface['Mouth'] = dict(color=[1.,1.,1.],metal=0.,rough=.77,both=True)
    controls = {'lip_upper':'head','lip_lower':'chin','tongue':'chin'}
    bakers.extra(o,list(controls))
    for name,parent in controls.items():
        h = o.rig
        i,j = h.b[name],h.b[parent]
        h.P[i],h.H[i] = j,h.H[j]
        h.offsets[i] = 0.
    lips(o)
    rng = np.random.default_rng(stonework.seedfor(o.name+' bite'))
    for name,ids,widths,heights in ARCHES:
        arcade(o,name,ids,widths,heights,rng)
    tongue(o)


def articulate(p,jaw,rounding=0.,tongue_lift=0.):
    """Relative displacements in millimetres, from a seal to a broad vowel."""
    mm = .001*p.rig.k
    opening = float(np.clip((jaw-.22)/.78,0.,1.))
    p.bone('lip_upper',delta=mm*np.array([0.,2.83*rounding,3.85*opening]))
    p.bone('lip_lower',delta=mm*np.array([0.,1.3*jaw+2.63*rounding,3.9*jaw-4.97*opening]))
    p.bone('tongue',delta=mm*np.array([0.,.41,1.72])*tongue_lift)
