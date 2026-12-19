"""Finish the shared work tunic, adapting the District patterns in place."""
from __future__ import annotations

from math import tau
import numpy as np
from scipy.spatial import cKDTree

from kit import colour, ease, tailor, unit


def refit(o, number, new_grid, attached):
    """Move an existing patterned panel and keep its bindings on the new edge."""
    material,old,w,uv,f,shade,n = o.buffers[number]
    updated = new_grid.reshape(-1,3)
    normal = tailor.normals(updated,f).reshape(new_grid.shape)
    seam = unit(normal[:,0]+normal[:,-1])
    normal[:,0] = seam
    normal[:,-1] = seam
    o.buffers[number] = (material,updated,w,uv,f,shade,normal.reshape(-1,3))
    if attached:
        nearby = cKDTree(old)
        shift = updated - old
        for slot in attached:
            m,v,b,t,i,c,n = o.buffers[slot]
            dist, closest = nearby.query(v)
            moved = v + shift[closest]*ease((.02 - dist)/.009)[:,None]
            o.buffers[slot] = (m,moved,b,t,i,c,tailor.normals(moved,i))


def reshape(o):
    k = o.k
    neck = o.a.joint('neck_01')[2]/k
    arm = o.a.joint('upperarm_l')[2]/k
    upper = o.pieces['tunic'][0]
    material,v,w,uv,f,c,N = o.buffers[upper]
    p = v.reshape(-1,int(f[0,2]),3).copy()/k
    nb = p.shape[1]
    theta = np.linspace(0.,tau,nb)
    y = np.cos(theta)
    # A single shaped yoke instead of overlapping cone-shaped collar shells.
    # Lower at the front, with a rolled linen inner turn facing the neck.
    for j,(zfront,zback,zside) in enumerate((
        (arm-.002,arm+.002,arm-.013),
        (neck-.069,neck-.056,arm+.023),
        (neck-.054,neck-.036,arm+.046),
        (neck-.043,neck-.022,neck-.028),
        (neck-.037,neck-.014,neck-.017),
        (neck-.033,neck-.008,neck-.011),
        (neck-.022,neck+.001,neck-.002),
        (neck-.031,neck-.013,neck-.016)
    )):
        edge = np.where(y>0,zfront,zback)
        p[-8+j,:,2] = zside + (edge - zside)*y*y + .0023*np.sin(6*theta-.35*j)
    p[-1,:,:2] = (p[-2,:,:2]-[0.,.025])*.74 + [0.,.025]
    # A short shoulder sweep gives a continuous silhouette at the sleeve head.
    p[-7,:,0] *= .94
    p[-6,:,0] *= 1.055
    p[-4:,:,1] -= .0058*np.maximum(0.,y)[None,:]
    p[-3:,:,0] *= .956
    p[-1,:,2] -= .006
    # One panel of the ankle-length version can land almost exactly on the
    # next graded row. Preserve its seam but remove the reversed strip.
    d = np.diff(np.mean(p[:,:,2],axis=1))
    for j in np.flatnonzero(d < .004):
        if .12 < p[j,0,2] < .88 and j>10:
            p[j] = .5*(p[j-1]+p[j+1])
    refit(o,upper,p*k,o.pieces['braid'] + o.pieces['clavi'])
    # A slightly darker binding at the neck. Use the same weights as the yoke.
    W = w.reshape(len(p),nb,-1)
    for j,r,tint in ((-5,.00175,.54),(-2,.00238,1.15)):
        o.tube('Brocade',p[j]*k,W[j],k*r,o.band*tint,n=6,tag='braid')
    # The District sleeve has a deliberately strong concertina effect. Retain
    # gathering at the elbows and rolled cuff while easing the shoulder caps.
    for number in o.pieces['sleeves']:
        m,v,w,t,i,c,n = o.buffers[number]
        p = v.reshape(-1,int(i[0,2]),3).copy()
        axis = p[:,:-1].mean(1,keepdims=True)
        rib = p-axis
        for _ in range(3):
            rib[9:-3] = .23*rib[8:-4]+.54*rib[9:-3]+.23*rib[10:-2]
        gather = np.interp(np.arange(len(p)),[0,2,8,16,25,32,36,len(p)-1],
                           [.97,.91,.89,.89,.94,.88,.96,1.])
        p = axis + rib*gather[:,None,None]
        p[-2:,:,2] -= .004*k
        refit(o,number,p,o.pieces['cuff'])


def kerchief_fit(o, p):
    """Seat the loose edge against the real forehead and upper temple."""
    k = o.k
    start = np.mean(o.a.eye,axis=0) + k*np.array([0.,-.062,.018])
    ray = unit(p-start)
    distance = o.cast(start,ray)
    # Keep a little room over the hair and leave the nape loose for the knot.
    crease = .0019*np.sin(np.arange(p.shape[1])*tau*13/(p.shape[1]-1))
    limit = distance + (.009 + crease)*k
    radius = np.linalg.norm(p-start,axis=2)
    phase = np.linspace(0.,1.,len(p))[:,None]
    influence = (1.-ease(phase/.68))*ease((ray[:,:,1]+.65)/.81)
    return p - np.maximum(0.,radius-limit)[:,:,None]*influence[:,:,None]*ray


def scarf(o, shade, trim):
    """A tucked shawl with the two fronts wrapped over a continuous collar."""
    # Retain the District crown, decorated border and nape. Replace the
    # three straight front pieces with a band following the tunic cross-section.
    old = o.pieces['veil']
    if old[5:] != list(range(len(o.buffers)-3,len(o.buffers))):
        raise ValueError('Unexpected District veil construction')
    del o.buffers[-3:]
    del old[5:]
    k = o.k
    slot = o.pieces['tunic'][0]
    mat,verts,weights,t,f,c,normals = o.buffers[slot]
    shell = verts.reshape(-1,int(f[0,2]),3)
    W = weights.reshape(*shell.shape[:2],-1)
    # Sweep from one shoulder to the other, turned toward her dominant side.
    longitude = np.linspace(-1.,1.,71)[None,:]
    t = np.linspace(0.,1.,21)[:,None]
    x = np.broadcast_to(longitude,t.shape[:1]+longitude.shape[1:])
    y = 1. - t
    column = ((-x*(30+5*y)) % (shell.shape[1]-1))
    row = -2.6 - 6.43*t + .87*x - .83*np.cos(3.65*x+1.44*t)
    i,j = np.floor(row).astype(int),np.floor(column).astype(int)
    fy,fx = (row-i)[:,:,None],(column-j)[:,:,None]
    def at(data):
        a = data[i,j]*(1.-fx) + data[i,j+1]*fx
        b = data[i+1,j]*(1.-fx) + data[i+1,j+1]*fx
        return a*(1.-fy) + b*fy
    points = at(shell)
    wt = at(W)
    theta = x * (.5*tau*.592)
    swell = .028 + .0055*np.cos(16*t-4*x) + .0028*np.sin(27*t+7*x)
    swell += .026*(1.-x*x)*np.sin(t*3.)
    points[:,:,1] += k*swell*np.cos(theta)
    points[:,:,0] += k*swell*np.sin(theta)
    points[:,:,2] += k*(.013 + .029*y**2 + .005*np.sin(11*t-4*x))
    tint = colour(shade) * (.91+.072*np.sin(21*t-5*x)+.041*np.sin(28*t+4*x))[:,:,None]
    tint[[1,18]] *= [.72,.75,.78]
    o.sheet('Homespun',points,wt,tint,cyclic=False,tag='veil')
    for i in (0,-1):
        o.tube('Brocade',points[i],wt[i],k*.00176,trim,n=6,tag='veil')
    # A small drop pin holds the top fold against the lower one.
    a,b = 9,47
    pos = points[a,b] + [0.,.006*k,.002*k]
    w = wt[a,b]
    o.bead('CopperThin',pos,w,k*np.array([.014,.005,.015]),0xb8894a,n=19,m=10,tag='pin')
    o.bead('Iris',pos+[0.,.004*k,0.],w,k*np.array([.009,.004,.009]),0x3b625b,n=16,m=9,tag='pin')
