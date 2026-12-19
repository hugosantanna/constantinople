"""Fit the facial planes to a dressed adult head, in millimetres.

Coordinates are glTF X left, Y up, Z forward. The neutral origin is the
midpoint of the globe bones, scaled to the 1.731 m pattern. Resolve the map
after skinning inputs have been authored and before packing the bind pose.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np


STOCK = Path(__file__).with_name('faces.json')
SOURCE = json.loads(STOCK.read_text('utf8'))
LIMIT = {q['id']:q['range'] for q in SOURCE['controls']}
ZERO = dict.fromkeys(LIMIT,0.)
FIELD = 2


def read(path=STOCK):
    doc = json.loads(path.read_text('utf8'))
    if doc.get('version')!=1 or doc.get('controls')!=SOURCE['controls']:
        raise ValueError('Expected the version 1 face controls')
    faces = doc.get('faces')
    if not isinstance(faces,dict) or not faces or not set(faces)<=SOURCE['faces'].keys():
        raise ValueError('Expected one or more named adult profiles')
    for key,values in faces.items():
        if not isinstance(values,dict) or values.keys()!=LIMIT.keys():
            raise ValueError(f'Expected all face controls on {key}')
        for k,value in values.items():
            if type(value) not in (float,int) or not -1.<=value<=1.:
                raise ValueError(f'{key}.{k} needs a finite number in −1 to 1')
    return faces


def profile(o,values):
    # Shared source topology. The bridge ends at two adjacent tip vertices,
    # the wings turn in at the nostril, and the lips meet at the centre.
    eye = np.mean(o.a.eye,axis=0)
    mm = .001*o.k
    v = (o.a.V-eye)/mm
    anchors = dict(tip=float(v[[297,5054],2].mean()),wing=float(v[[7098,7330],2].mean()),
                   lip=float(v[493,2]),spacing=float(np.ptp(o.a.eye,axis=0)[0]/(2.*mm)))
    return dict(version=1,field=FIELD,origin=eye[[0,2,1]].tolist(),mm=mm,
                anchors={k:round(m,6) for k,m in anchors.items()},values=values)


def smooth(t):
    u = np.clip(t,0.,1.)
    return u*u*(3.-2.*u)


def brush(t):
    return np.exp(-(t*t))


def field(xyz,anchors,values):
    """Return a displacement vector per neutral sample, in pattern mm."""
    x,h,z = np.moveaxis(np.asarray(xyz,dtype=float),-1,0)
    a = np.abs(x)
    front = smooth((z+25.)/32.)*smooth((81.-a)/19.)
    front *= smooth((h+127.)/23.)*smooth((49.-h)/21.)
    model = {k:values[k]*amp for k,amp in LIMIT.items()}

    def patch(u,v,w,b):
        return brush((a-u)/w)*brush((h-v)/b)

    tip,wing,lip = anchors['tip'],anchors['wing'],anchors['lip']
    socket = anchors['spacing']
    depth = smooth((z-5.)/17.)
    # Keep the tear line, lid margin and ocular surface intact.
    corners = smooth((a-socket+22.)/7.)*smooth((socket+22.-a)/7.)
    # Cover the lower edge of the globe through a full blink. Even a
    # small inward movement of the cheek here can expose the white.
    margin = corners*smooth((h+16.)/4.)*smooth((8.-h)/4.)
    skin = front*(1.-margin)

    ridge = patch(0.,.43*tip,9.8,19.)*depth
    dome = patch(0.,tip,11.,10.)*smooth((z-17.)/17.)
    wings = patch(14.,wing,9.7,9.)*depth
    dx = model['drift']*(.73*dome+.46*ridge)+.01*model['wings']*x*wings
    dy = model['tilt']*(dome+.22*wings)
    dz = model['bridge']*ridge + model['tip']*dome
    dz += model['wings']*.031*(wings-patch(19.,wing-2.,3.2,7.))*depth

    # A shallow fold above the upper lid and a second contour where the
    # lower rim turns into the cheek. The latter dips toward the nose.
    q = (a-socket)/16.
    orbit = patch(socket,15.,26.,12.)
    crease = brush(q)*brush((h-6.8+q*q*3.3)/2.9)
    cheek_edge = h+14.4-4.7*q
    bank = brush(q/.98)*(brush((cheek_edge-3.1)/3.7)-.8*brush((cheek_edge+2.1)/4.5))
    dy -= model['hood']*.89*orbit
    dz += model['orbit']*orbit+model['hood']*(.76*orbit-.74*crease+.76*bank)

    # Keep the upper cheek forward of the hollow, with a narrow crease
    # on the nose side of the cheek pad extending toward the mouth.
    malar = patch(42.,-26.,20.,19.)
    pad = patch(37.,-48.,22.,22.)
    fold = a-(18.6+.349*(wing-h))
    reach = smooth((wing+7.-h)/11.)*smooth((h-lip+16.)/19.)
    dx += model['cheek']*.013*x*malar
    dy += .54*model['cheek']*pad-.86*model['fold']*pad
    dz += model['cheek']*(malar+.48*pad)
    dz += model['fold']*reach*(.54*brush((fold-7.)/6.7)-brush(fold/4.1))

    seam = h-lip
    mouth = patch(0.,lip,38.,17.)*smooth((z+1.)/17.)
    dx += .01*model['width']*x*mouth
    dy += model['slope']*x/22.*mouth
    dy += model['lips']*seam/7.*patch(0.,lip,23.,11.)
    dz += model['lips']*patch(0.,lip,21.,8.)*smooth((z-7.)/14.)
    dx += model['jaw']*x/55.*patch(54.,-72.,17.,26.)
    dz += model['chin']*patch(0.,lip-29.,26.,14.)

    # The inner seam shares vertices and segment midpoints across the two
    # lips. An affine map within this small band preserves both exactly.
    strip = smooth((24.-a)/7.)*smooth((7.5-np.abs(seam))/5.)*smooth((z-12.)/5.)
    ax = .0091*model['width']*x
    ay = .91*model['slope']*x/22. + .84*model['lips']*seam/7.
    az = np.full_like(x,.87*model['lips'])
    outside = (skin*(1.-strip))[...,None]*np.stack((dx,dy,dz),axis=-1)
    return outside + strip[...,None]*np.stack((ax,ay,az),axis=-1)


def affected(finish):
    # The dental arc, tongue and facial hair must move with the skin.
    # Preserve the centres and roundness of the eyeballs.
    return finish.startswith('Portrait') or finish in ('Lock','Mouth')


def apply(profile,positions,normals):
    """Move points and transform authored normals by the inverse transpose."""
    if not any(profile['values'].values()):
        return positions,normals
    origin = np.asarray(profile['origin'])
    mm = profile['mm']
    # District arrays have Z up and Y forward.
    xyz = (positions[:,[0,2,1]]-origin)/mm
    active = ((np.abs(xyz[:,0])<81.) & (xyz[:,1]<49.) & (xyz[:,1]>-127.) &
              (xyz[:,2]>-25.))
    if not active.any():
        return positions,normals
    xyz = xyz[active]
    args = profile['anchors'],profile['values']
    start = field(xyz,*args)
    step = .2
    basis = np.eye(3)
    jacobian = basis+np.stack([(field(xyz+d*step,*args)-field(xyz-d*step,*args))/(2.*step)
                               for d in basis],axis=1)
    delta = np.linalg.det(jacobian)
    if delta.min()<.34:
        raise ValueError('Face controls compress a local feature too far')
    normal = normals[active][:,[0,2,1]]
    fixed = np.linalg.solve(jacobian,normal[...,None]).squeeze(-1)
    fixed /= np.maximum(1.e-12,np.linalg.norm(fixed,axis=1,keepdims=True))
    positions,normals = positions.copy(),normals.copy()
    positions[active] += mm*start[:,[0,2,1]]
    normals[active] = fixed[:,[0,2,1]]
    return positions,normals
