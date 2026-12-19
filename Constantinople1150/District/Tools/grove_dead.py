"""Four original Grove night walkers (fiction, evidence E), in metres.

Only the CC0 adult joint positions and the city's textile and hide grains
come from the existing clothing kit. Heads, hands, costumes and movement
are constructed here. No skin from the living cast goes into these meshes.
The face sculpt and headgear use millimetres about the line of the eyes.
"""
from collections import defaultdict
from copy import copy
import json
from math import cos, pi, radians, sin, tau
import struct
from types import SimpleNamespace
from typing import NamedTuple

import numpy as np
from scipy.interpolate import PchipInterpolator

from bakers import axis, reach, track
from figure import Human, angle, unitrow
from motion import LR, Pose, Rig, ease
from stonework import digest, finish, seedfor, writebytes
from tailor import Outfit, between, color

DESIGNS = ('GraveWalker', 'VaultWarden', 'TombBearer', 'AshShroud')
BONE, RAG, IRON = 'GroveMarrow', 'GroveSackcloth', 'GroveScale'
GLEAM = ('GroveCold', 'GroveEmber')
V = np.asarray


class Shape(NamedTuple):
    height: float
    stride: float
    seconds: float
    bow: float
    tilt: float
    bone: int
    cloth: int
    edge: int


SHAPES = (
    Shape(1.751, .88, 1.47, 22.,   9., 0xc5bc97, 0x437067, 0xa98553),
    Shape(1.894, .96, 1.38, 12.,  -5., 0xa69b85, 0x803d3a, 0xc09b62),
    Shape(1.692, .76, 1.59, 30., -13., 0x88785b, 0x997746, 0xc1b18a),
    Shape(1.792, .91, 1.34, 16.,  15., 0xd4c9b3, 0xb4bbb5, 0x405364),
)


def materials():
    # Age and oxidation use per-vertex colours on top of the micrograin.
    finish(BONE, rough=.91, person=True, colorMap='SkinHide_C', normalMap='SkinHide_N')
    finish(RAG, rough=1., both=True, person=True, nap=True, colorMap='Kirtle_C',
           normalMap='Kirtle_N', armMap='Kirtle_M')
    finish(IRON, rough=.61, metal=.65, person=True, both=True, normalMap='SkinHide_N')
    finish(GLEAM[0], 0x74ffe7, .34, person=True, glow=[.157, 1.27, 1.11])
    finish(GLEAM[1], 0xffb063, .34, person=True, glow=[1.73, .44, .065])


class Walker(Outfit):
    """Work on a canonical 1.731 m frame, then scale every emitted section."""
    def __init__(self, name):
        self.name = name
        self.i = DESIGNS.index(name)
        self.shape = shape = SHAPES[self.i]
        self.bone, self.cloth, self.edge = map(color, shape[5:])
        self.a = Human('male', 59, shape.height, -.60, .04)
        self.rig = h = Rig(self.a)
        self.k, h.stride = h.k, shape.stride
        self.cut = SimpleNamespace(street=False)
        self.skin = None
        self.buffers = []
        self.grids = []
        self.pieces = defaultdict(list)
        self.rng = np.random.default_rng(seedfor(name))
        self.eyes = np.mean(self.a.eye, axis=0) / self.k
        # These empty sockets have no eyelids. Turn one of those two
        # leaf joints into a proper hinge without moving any fold index.
        j = h.b.pop('lid_r')
        h.b['mandible'] = j
        h.names[j] = 'mandible'
        h.H[j] = self.k * self.face((0, -74, -23))
        h.offsets[j] = h.H[j] - h.H[h.P[j]]

    def emit(self, mat, v, *args, **kwargs):
        super().emit(mat, self.k * v, *args, **kwargs)

    def sheet(self, mat, v, w, c, flip=False, cyclic=True, uv=None,
              scale=.427, tag='', seam=None):
        # Retain the authored panel grid so lower-detail figures can
        # sample the same folds and weights directly on unruly hems.
        rows, cols = np.shape(v)[:2]
        self.grids.append((tag, rows, cols+int(cyclic), flip))
        super().sheet(mat, v, w, c, flip, cyclic, uv, scale, tag, seam)

    def joint(self, name, end=False):
        return self.a.joint(name, end) / self.k

    def face(self, xyz):
        return self.eyes + V(xyz) * .001

    def weights(self, a, b, t):
        return between(self.rig.weight(a), self.rig.weight(b), ease(t))

    def flesh(self, pts, rad, shade, key='head', n=7, **kw):
        self.tube(BONE, self.face(pts), key, V(rad)*.001, shade, n=n, **kw)

    def fleck(self, xyz, r, shade, key='head', mat=BONE, n=9, m=6, **kw):
        self.bead(mat, self.face(xyz), key, V(r)*.001, shade, n=n, m=m, **kw)


# Width, front, occiput. Recesses and suture lines are fitted to the
# sculpted surface so the bridge, sockets and temples hold up in profile.
DOME = PchipInterpolator(
    [-67, -61, -52, -39, -29, -21, -8, 6, 19, 30, 51, 72, 88, 102, 108, 110],
    [[26, 7, -47], [34, 12, -74], [39, 10, -120], [49, 6, -142],
     [62, 6, -157], [68, 10, -166], [67, 8, -173], [65, 10, -177],
     [68, 14, -179], [71, 10, -178], [75, 1, -175], [70, -12, -165],
     [58, -26, -151], [39, -47, -132], [23, -63, -114], [1, -86, -88]])


def skull_field(o, z, a=None, x=None):
    # Facial coordinates are measured along an elliptical section.
    w, front, back = np.moveaxis(DOME(z), -1, 0)
    w = w * (1., 1.063, .986, .935)[o.i]
    if x is None:
        x = -np.sin(a) * w
        f = np.cos(a)
    else:
        f = np.sqrt(np.clip(1. - (x / w)**2, 0., 1.))
    q = abs(x)
    forward = ease(f * 2.4)
    y = .5 * (front + back + (front-back)*np.sign(f)*abs(f)**.71)
    # A depressed, slightly slanted orbit, the supra-orbital ridge and
    # the zygomatic arch. The two halves have different erosion.
    u = (q - 32.) / (21. + .012*x)
    t = z - .27*(q-31.) - (o.i-1)*1.5 + 3.*np.sin(.105*q+1.) + .015*x
    d = (abs(u)**2.25 + abs(t / np.where(t>0., 15., 18.))**2.25)**(1./2.25)
    socket = 1. - ease((d-.69) / .4)
    rim = np.exp(-((d-1.115)*4.1)**2)
    nasal = (abs(x) / (9.5-4.*np.tanh((z+32.)/8.)))**2 + ((z+32.)/15.)**2
    hole = 1.-ease((nasal-.49)/.63)
    bridge = np.exp(-.5 * ((x/6.7)**2 + ((z+9.)/14.8)**2))
    brow = np.exp(-.5 * (((q-25.)/18.)**2 + ((t-15.)/7.8)**2))
    cheek = np.exp(-.5 * (((q-46.)/13.)**2 + ((z+24.)/5.7)**2))
    hollow = np.exp(-.5 * (((q-36.)/9.)**2 + ((z+43.)/8.3)**2))
    gum = np.exp(-((z+60.)/7.5)**2)
    noise = np.cos(.39*x + .3*z) * np.cos(.13*z-.57*x) + .6*np.sin(.31*x+.2*z)
    y += forward*(8.3*brow + 4.9*cheek + 3.6*rim + 12.7*bridge - 10.*hollow
                  - 22.*hole - (30.-6.*o.i)*socket - 4.*u*socket + .81*noise
                  + 1.05*gum*np.cos(.84*x))
    sepia = np.exp(-((z+27.)/43.)**2) * (.61 + .2*np.sin(.28*x+.97*z))
    fossa = np.maximum(socket, hole)
    patina = forward*(.18*rim + .14*brow + .13*cheek - .39*hollow - .28*gum
                       - .19*sepia + .101*noise + .06*np.sin(x*.21+z*.061))
    c = (1.+patina)[..., None] * o.bone
    c *= 1. - np.array([.28, .22, .15]) * ease((-z-26.)/44.)[..., None]
    c = between(c, color(0x0e0d15), ease(np.clip(1.28*forward*fossa, 0., 1.)))
    return np.stack(np.broadcast_arrays(x, y, z), axis=-1), c


def mouth(o):
    # The ramus rises behind the molars. The front of the jaw turns
    # away from the lower crowns to leave the lip of the teeth exposed.
    a = np.linspace(-1.60, 1.60, 39)
    x, s = np.sin(a), np.cos(a)
    arc = np.column_stack((48.*x, -71.+75.*s, -95.+11.*x*x+10.*x**8))
    rad = np.array([.9, 5., 7., 7., 5., 2.])
    d = np.array([-11., -9., -4., 2., 10., 13.])
    side = np.array([0., .35, .83, 1., .64, .1])
    face = arc[None, :, :] + np.stack((rad[:, None]*x, rad[:, None]*s,
                                        d[:, None]+.6*np.cos(1.9*a)[None,:]), -1)
    c = o.bone * (.47 + .47*side[:,None,None] + .061*np.cos(22.*a)[None,:,None])
    o.sheet(BONE, o.face(face), 'mandible', c, flip=True, cyclic=False, tag='jaw')
    for g in (-1, 1):
        o.flesh([(48*g,-65,-78), (49*g,-68,-65), (50*g,-68,-46),
                 (51*g,-74,-23), (50*g,-74,-17)], [6, 11, 9, 8, 1],
                o.bone*.71, 'mandible', n=9, flatten=1.26, tag='ramus')
        o.flesh([(48*g,-61,-73), (48*g,-55,-56), (46*g,-49,-41),
                 (46*g,-47,-35)], [6, 9, 6, .5], o.bone*.6, 'mandible')
    # A dark curtain between tooth rows stretches as the lower jaw opens.
    u = np.linspace(-1.61, 1.61, 32)
    rows = [np.column_stack((w*np.sin(u), -40.+f*np.cos(u), z+4.*np.sin(u)**2))
            for w, f, z in ((34, 37, -96), (33, 38, -77), (30, 37, -53))]
    o.sheet(BONE, o.face(rows), o.weights('mandible', 'head', np.array([0., .48, 1.]))[:,None,:],
            0x130f12, flip=True, cyclic=False, tag='mouth')
    # Sparse broken incisors and canines, moving with their own arcade.
    for lower, key in enumerate(('head', 'mandible')):
        for j in range(-6, 6):
            if (o.i, j, lower) in ((0,3,0), (1,-2,0), (1,-3,0), (2,-4,1), (3,2,1)):
                continue
            b = (j+.5)*.235
            side = np.sin(b)
            h = o.rng.uniform(6.9, 8.8) + 3.8*(abs(j+.5)==3.5)
            w = 3.85 - lower*.31
            pos = np.array([(34.-lower)*side, -26.+(37.-lower*2.3)*cos(b),
                            (-63. if not lower else -84.) + 1.7*side**4])
            levels = V([-1.1, 0., .8, .98, 1.])[:,None] * h * (1. if lower else -1.)
            width = V([.56, 1., .90, .64, .07])
            t = np.linspace(0., tau, 8, endpoint=False)
            tooth = np.column_stack((w*np.cos(t), 3.5*np.sin(t), np.zeros_like(t)))
            r = width[:,None,None] * tooth + levels[:,:,None] * V([0.,0.,1.])
            r = r @ (angle(-np.degrees(b)) @ angle(o.rng.uniform(-8, 8),'Y')).T
            shade = color(0xf7e3bd)*o.rng.uniform(.71,1.)
            shade = shade * V([.22, .50, 1., .93, .76])[:,None,None]
            o.sheet(BONE, o.face(r + pos), key, shade, flip=not lower, tag='teeth')


def skull(o):
    z = np.r_[np.arange(-67., -43., 3.), np.arange(-43., 30., 1.85),
              np.arange(31., 108., 5.), 109., 110.][:,None]
    a = np.linspace(0., tau, 80, endpoint=False)[None,:]
    v, c = skull_field(o, z, a)
    o.sheet(BONE, o.face(v), 'head', c, scale=.153, tag='calvarium')
    # Slender septum, hairline cracks, an asymmetric arch into each temple.
    o.flesh([(0, 2, -46), (-.5, 4, -44), (1.2, 4, -36), (0., 1., -31.)],
            [1.8, 2.1, 1.3, .3], o.bone*.68)
    for g in (-1, 1):
        o.flesh([(38*g,-7,-25), (51*g,-15,-25), (60*g,-24,-24),
                 (64*g,-41,-23), (64*g,-66,-23), (59*g,-83,-17)],
                [.5,6.,5.,4.,6.,1.], o.bone*.83, n=9, flatten=1.15)
        # A dark bed holds a small self-lit pupil deep inside the orbit.
        if o.i==1 and g<0:
            continue
        x, y, h = 31.*g, -15.+6.*o.i, (o.i-1)*1.5 + 1.6 + .75*g
        o.fleck((x,y-3.,h), (8.1,6.2,7.7), 0x191e1c, n=14)
        o.fleck((x,y+2.6,h), (5.8,2.9,5.7), 0x40776b if o.i!=1 else 0x944619, n=12)
        o.fleck((x,y+5.,h), (4.18-.29*g,2.4,2.75+.16*g), 0xffffff,
                mat=GLEAM[int(o.i==1)], n=12, m=7, axis=angle(-g*18.,'Y'))
    cracks = [[(-49, 70), (-34, 56), (-32, 43), (-25, 37),
               (-27, 32), (-20, 28), (-19, 19)],
              [(-33, 46), (-22, 47), (-11, 43), (-4, 43)],
              [(45,-19), (39,-27), (41,-30), (36,-34), (37,-40)],
              [(48,46), (40,37), (42,33), (40,27), (34,21)]]
    for mark in cracks:
        pts = V(mark)
        x, z = pts.T
        if o.i%2:
            x = -x
        d = np.arange(len(z))
        steps = np.linspace(0., len(z)-1, 3*len(z))
        p, _ = skull_field(o, np.interp(steps,d,z), x=np.interp(steps,d,x))
        o.flesh(p, np.linspace(.73,.11,len(p)), o.bone*.31, n=4)
    mouth(o)


def hand(o, suffix, g):
    at = o.joint('hand'+suffix)
    w = o.rig.weight('hand'+suffix)
    m = o.joint('middle_01'+suffix)
    across = g * (o.joint('pinky_01'+suffix)-o.joint('index_01'+suffix))
    back = unitrow(np.cross(across, m-at))
    # A narrow, sunken palm behind five separately moving sets of bones.
    o.tube(BONE, [at, at+.24*(m-at), m-.012*back, m+.009*unitrow(m-at)],
           w, [.021,.029,.037,.022], o.bone*.42, n=10, flatten=.44,
           axis=across, tag='palm')
    for index, finger in enumerate(('thumb', 'index', 'middle', 'ring', 'pinky')):
        names = [finger+'_0'+str(n)+suffix for n in (1,2,3)]
        j1, j2, j3 = map(o.joint, names)
        tip = o.joint(names[-1], True)
        t = unitrow(tip-j3)
        p = at + .21*(j1-at)
        path = [p, between(p,j1,.72), j1, between(j1,j2,.44),
                between(j1,j2,.87), j2, between(j2,j3,.51), j3, tip, tip+t*.007]
        r = V([.009,.005,.011,.007,.008,.009,.005,.007,.005,.0025])
        r *= (1.24, .89, 1., .92, .78)[index]
        a, b, c = [o.rig.weight(k) for k in names]
        weights = [w, w, (w+a)*.5, a, a, (a+b)*.5, b, (b+c)*.5, c, c]
        tint = V([.56, .45, 1., .56, .76, .93, .68, .86, .61, .38])[:,None]
        o.tube(BONE, path, weights, r, tint*o.bone, n=6, tag='finger')
        nail = [between(j3,tip,.38)+back*.004, tip+back*.0041,
                tip+.009*t+.002*back, tip+.016*t-.004*back]
        o.tube(BONE, nail, c, [.003,.005,.0029,.00027], o.bone*.34,
               n=5, flatten=.54, tag='nail')


def wrappings(o, mat, a, b, key, radius, cloth, turns, slope=.05, n=13):
    line = b-a
    z = unitrow(line)
    x = unitrow(np.cross(z, np.eye(3)[abs(z).argmin()]))
    y = np.cross(z,x)
    for j in range(turns):
        q = j / turns
        r = (1.-q)*radius[0] + q*radius[1]
        t = np.linspace(0., tau, n, endpoint=False)[None,:]
        v = np.array([-.036,.011,.26,.74,1.])[:,None]
        edge = (.14*np.sin(3.*t+j) + .037*np.cos(7.*t)) * v
        u = q + (v+edge)/turns + slope*np.sin(t+2.6*j)
        p = a + u[:,:,None]*line
        h = (r+.00091*np.sin(5.*t+j) + np.array([-.003,.001, .0005, .002, -.00051])[:,None])
        p += h[:,:,None]*(np.cos(t)[:,:,None]*x + np.sin(t)[:,:,None]*y)
        f = V([.21,.78, .87, 1.,.53])[:,None,None]
        o.sheet(mat, p, key, f*cloth*o.rng.uniform(.62,1.), tag='bindings')


def arm(o, s, g):
    a,b,c = [o.joint(name+s) for name in ('upperarm','lowerarm','hand')]
    wa,wb,wc = [o.rig.weight(name+s) for name in ('upperarm','lowerarm','hand')]
    t = np.array([-.16,0.,.17,.32,.60,.89,1.,1.064,1.084])
    radius = np.array([.016,.037,.032,.022,.015,.021,.025,.024,.012])
    o.tube(BONE, between(a,b,t), wa, radius, o.bone*.71, n=11, tag='humerus')
    o.bead(BONE,a,wa,[.039,.036,.034],o.bone*.83,n=11,m=6,tag='shoulder')
    o.bead(BONE,b,wb,[.028,.027,.025],o.bone*.74,n=9,m=6,tag='elbow')
    # A dark uninterrupted core holds the silhouette at crowd LOD.
    o.tube(BONE,[a,between(a,b,.26),between(a,b,.86),b,
                 between(b,c,.18),between(b,c,.73),c,between(c,o.joint('middle_01'+s),.52)],
           [wa,wa,wa,(wa+wb)*.5,wb,wb,(wb+wc)*.5,wc],
           [.026,.024,.015,.022,.02,.015,.017,.021],o.bone*.24,
           n=9,tag='arm core')
    # Radius and ulna start together, then splay and cross at the wrist.
    lat = unitrow(np.cross(b-a,c-b))
    for j in (-1,1):
        t = np.array([-.03, .08, .25, .68, .93, 1.02, 1.05])
        path = between(b,c,t) + j*lat*V([.005,.011,.018,.012,.009,.007,.006])[:,None]
        radius = V([.012, .016, .012, .008, .013, .011,.005])
        o.tube(BONE, path, wb, radius, o.bone*(.65 if j<0 else .86),
               n=8, tag='ulna')
    o.tube(BONE, [b, between(b,c,.22), between(b,c,.81), c],
           [(wa+wb)*.5,wb,wb,(wb+wc)*.5], [.025, .028, .018, .020],
           o.bone*.30, n=10, flatten=.71, axis=lat, tag='tendon')
    if o.i==0 and g<0:
        wrappings(o, RAG, between(a,b,.043), between(a,b,.53), wa,
                  (.046,.024),o.cloth,3,.053)
    if o.i:
        # A compressed sleeve, with a split strip of fabric at the elbow.
        length = (.51, .95, .83, .78)[o.i] - (.17 if g<0 else 0.)
        t = V([-.20,-.115,.01,.18,.29,.34,.52,.72,.82,.93,1.])*length
        radius = V([.024,.052,.061,.065,.061,.058,.056,.052,.055,.051,.052])
        radius *= (.98,1.21,1.12,1.)[o.i]
        o.tube(RAG, between(a,b,t), wa, radius, o.cloth*(.57 if g<0 else .86), n=20, tag='sleeves')
        wrappings(o, RAG, between(a,b,length-.143), between(a,b,length+.019), wa,
                  (radius[-1]+.005,radius[-1]+.002),o.edge,1, .019)
    if o.i==1:
        wrappings(o, IRON, between(b,c,.17), between(b,c,.88), wb,
                  (.05,.03), color(0x8d806a), 4, .023)
        wrappings(o, IRON, between(b,c,.86), between(b,c,.943), wb,
                  (.035,.031), o.edge, 1, .008)
        # Dented shoulder lames overlap from top to bottom.
        for j in range(3 if g>0 else 2):
            p = .12*j
            q = V([-.23,-.107,.018,.194,.279,.308]) + p
            r = (1.-.09*j)*V([.046,.081,.095,.095,.093,.096])
            metal = V([.16,.37,.68,.61,.46,.82])[:,None]*color(0xafa28d)
            metal[-1] = o.edge
            o.tube(IRON, between(a,b,q),wa,r,metal,n=17,tag='plates')
    elif o.i in (2,3) or g>0:
        r = (.038,.026) if g==1 else (.033,.025)
        wrappings(o, RAG, between(b,c,.19 if g>0 else .32), between(b,c,.87), wb,
                  r, o.edge if o.i==2 else o.cloth, 4 if g>0 else 2)
    hand(o,s,g)


# Sole measured in the ankle frame. The gait solves its contact point
# analytically, with no skating correction hidden in the root transform.
HEEL, TOE, SOLE = -.058, .184, .069


def leg(o, s, g):
    a,b,c = [o.joint(name+s) for name in ('thigh','calf','foot')]
    wa,wb,wc = [o.rig.weight(name+s) for name in ('thigh','calf','foot')]
    t = V([-.023,.11,.33,.57,.69,.81,.89,.96,1.016,1.071])
    r = V([.057,.075,.068,.058,.052,.057,.049,.047,.046,.035])
    cloth = o.cloth*.37 + color(0x493f36)*.21
    o.tube(RAG, between(a,b,t), wa, r, cloth, n=17, tag='breeches')
    # The calf is bound independently below the kneecap.
    o.bead(BONE, b+.021*V([0.,1.,0.]), (wa+wb)*.5, [.035,.027,.038],
           o.bone*.73, n=10, m=6, tag='patella')
    t = V([-.054,0.,.12,.24,.40,.71,.87,1.,1.023])
    r = V([.032,.044,.042,.039,.031,.021,.019,.026,.015])
    o.tube(BONE, between(b,c,t), wb, r, o.bone*.54, n=12, tag='shin')
    o.tube(BONE, between(b,c,t)+np.c_[r*.57*g,r*.6,np.zeros_like(t)], wb,
           r*.39, o.bone*.79, n=8, tag='fibula')
    if o.i==1:
        wrappings(o,IRON,between(b,c,.16),between(b,c,.87),wb,
                  (.058,.033),color(0x9b8f75), 6, .021)
    else:
        u = .47 if (o.i==0 and g<0) else .164
        wrappings(o,RAG,between(b,c,u),between(b,c,.993),wb,
                  (.041 if u>.3 else .051,.031),o.cloth*(1. if g>0 else .73),
                  5 if o.i==2 else 3)
    if (o.i==0 and g>0) or o.i==2:
        bare_foot(o,g,c,wc)
        return
    # Worn hide soles, tied with linen.
    ya, yb = (HEEL+TOE)*.5, (TOE-HEEL)*.5
    sections = [(-SOLE, .042, ya, yb), (-.059, .048, ya, yb+.001),
                (-.052, .047, ya, yb), (-.031, .049, .062, .118),
                (-.019, .047, .062, .113), (-.006, .043, .027, .076),
                (.017, .037, .007, .048), (.038, .034, .003, .037),
                (.041, .031, .002, .033)]
    f = np.linspace(0.,tau,20,endpoint=False)
    rows = [np.column_stack((-np.sin(f)*w*(1.+.12*np.cos(f)), y+r*np.cos(f), f*0+z))
            for z,w,y,r in sections]
    dyes = V([.37,.82,.4,.76,1.,.89,.63,.69,.23])[:,None,None]
    o.sheet(BONE, c+V(rows), wc, dyes*color(0x73523e), tag='shoe')
    for j in range(3):
        angle = np.linspace(-1.50,1.50,11)
        w, z = .051-.002*j, .055-.014*j
        p = np.column_stack((w*np.sin(angle),.053+.031*j+.019*np.sin(angle)*(-1)**j,
                             z*np.cos(angle)-.043))
        o.tube(RAG, c+p, wc, .0063, o.edge*.62, n=6, flatten=.44, tag='ties')


def body_weights(o, z):
    # The lower ribs travel with the lumbar vertebrae instead of hanging
    # from the shoulders during the forward lurch.
    z = V(z)
    w = o.weights('pelvis', 'spine_01', (z-.956)/.109)
    w = between(w, o.rig.weight('spine_02'), ease((z-1.065)/.063))
    return between(w, o.rig.weight('spine_03'), ease((z-1.128)/.084))


def oval(x, y, z, depth, theta):
    return np.stack(np.broadcast_arrays(-x*np.sin(theta),depth+y*np.cos(theta),z),axis=-1)


def belt(o, mat, z, h, x, y, dye, slant=0., center=0.):
    t = np.linspace(0.,tau,36,endpoint=False)[None,:]
    s = V([0., .04, .09, .84, .93, 1.])[:,None]
    a = V([-.028, .002,.002, .003, .003,-.036])[:,None]
    v = oval(x+a,y+a,z+s*h+slant*np.sin(t)+.004*np.cos(2*t),
             center,t)
    c = V([.26,.63,1.,.83,.64,.44])[:,None,None]*dye
    o.sheet(mat,v,body_weights(o,v[:,:,2]),c,tag='belt')


def bones(o):
    # Reduced thorax under the exposed ribs.
    right = np.array([.138,.145,.105,.084,.079,.113,.119,.096,.073,.029])
    front = np.array([.087,.084,.067,.066,.075,.071,.078,.073,.052,.026])
    z = V([.856,.93,1.03,1.111,1.16,1.243,1.325,1.39,1.424,1.442])
    t = np.linspace(0.,tau,30,endpoint=False)[None,:]
    shell = oval(right[:,None],front[:,None],z[:,None],-.015,t)
    o.sheet(BONE, shell, body_weights(o,z)[:,None,:], o.bone*.25, tag='thorax')
    for side in (-1.,1.):
        # Each rib encloses the hollow chest in a descending arc.
        for j in range(9):
            turn = 3.06
            if j>=6:
                turn -= (j-5)*.27
            if j==5 and side>0:
                turn -= .63
            q = np.linspace(.056,turn,15)
            height = 1.39 - j*.026 - .034*np.sin(q)
            x = (.12 + .031*np.sin(pi*(j+.2)/8.) + .006*np.cos(2*q))*np.sin(q)
            y = -.011 - (.096 + .009*np.sin(q+j/3.))*np.cos(q)
            zz = height + .021*np.cos(q)
            if j>5:
                zz += .049*np.maximum(0.,-np.cos(q))**2
            path = np.column_stack((side*x,y,zz))
            r = (.008+ .002*np.sin(q*1.47)**2)*V([.64]+[1.]*13+[.57])
            o.tube(BONE,path,body_weights(o,zz),r,o.bone*o.rng.uniform(.76,1.),
                   n=7,flatten=.7,tag='ribs')
        arc = V([[.009,.056,1.384],[.046,.057,1.397],[.077,.025,1.405],
                 [.133,.022,1.413],[.164,.013,1.414],[.191,.002,1.39]])
        arc[:,0] *= side
        o.tube(BONE,arc,'spine_03',[.013,.012,.009,.014,.023,.012],
               o.bone*.94,n=10,tag='clavicle')
    o.tube(BONE, [[0.,.086,1.177],[0.,.085,1.219],[0.,.088,1.334],
                  [0.,.082,1.373],[0.,.052,1.399]], 'spine_03',
           [.003,.014,.016,.024,.008], o.bone*.84,n=9,flatten=.62,axis=[1.,0.,0.],tag='sternum')
    for j in range(11):
        z = 1.117 + j*.029
        o.bead(BONE,[0.,-.109+.024*abs(j-6)/6.,z],body_weights(o,z),
               [.027,.017,.017],o.bone*.73,n=7,m=5,tag='spine')


def tunic(o):
    profile = V([(.844,.145,.096,-.008),(.903,.168,.104,.003),
                 (.97,.15,.099,.001),(1.024,.138,.092,.001),
                 (1.055,.157,.108,-.001),(1.121,.145,.105,-.008),
                 (1.19,.164,.113,-.011),(1.275,.175,.113,-.008),
                 (1.32,.176,.115,-.006),(1.38,.195,.103,-.002),
                 (1.42,.174,.083,.004),(1.446,.069,.055,.005),
                 (1.452,.049,.047,.011)])
    z, x, y, d = profile.T[:,:,None]
    t = np.linspace(0.,tau,40,endpoint=False)[None,:]
    pleat = np.sin(12*t+z*3.7) + .53*np.cos(9*t-z*7.) + .23*np.cos(5*t+3.*z)
    v = oval(x+.006*pleat, y+.007*pleat, z+.016*np.cos(3*t+z*5.),d,t)
    c = (.79+.12*pleat+.04*np.cos(4*t))[:,:,None]*o.cloth
    if o.i==1:
        c[4:10] = color(0x45372e)
    o.sheet(RAG,v,body_weights(o,v[:,:,2]),c,tag='tunic')
    if o.i==1:
        # A connected sheet of scales. Grooves and hammered lips run
        # through the same rings, so distant LODs retain a cuirass and
        # the small islands cannot consume the helmet's triangle budget.
        base = PchipInterpolator(profile[:,0],profile[:,1:],axis=0)
        n = 19
        t = np.linspace(0.,tau,4*n,endpoint=False)[None,:]
        v, dye = [], []
        for row in range(8):
            q = (1.045+.041*row)+V([0.,.003,.008,.017,.033])[:,None]
            u = ((n*t/tau+.5*(row%2)+.5)%1.)-.5
            q = q+.012*u*u
            px,py,depth = np.moveaxis(base(q),-1,0)
            edge = ease((abs(u)-.28)/.21)
            ext = V([.012,.023,.025,.019,.015])[:,None]-.009*edge
            v.append(oval(px+ext,py+ext,q,depth,t))
            metal = color(0xc39a66 if row in (0,7) else 0x94836c)
            tone = V([.25,.89,.95,.54,.45])[:,None]*(1.-.53*edge)
            wear = np.repeat(o.rng.uniform(.75,1.25,n),4)[None,:]
            dye.append((tone*wear)[:,:,None]*metal)
        scales = np.concatenate(v)
        o.sheet(IRON,scales,body_weights(o,scales[:,:,2]),np.concatenate(dye),tag='scale')
    elif o.i==2:
        for j in range(5):
            z = 1.036 + .059*j
            belt(o, RAG,z,.080,.159+.006*j,.123+.002*j,o.edge*(.61+.07*j),
                 (.041 if j%2 else -.064),-.006)


def skirt(o):
    # Continuous pleats give way to separate hanging strips at the hem.
    hem = (.58,.515,.402,.206)[o.i]
    n = 64
    t = np.linspace(0., tau, n, endpoint=False)[None,:]
    u = V([0.,.033,.075,.127,.21,.31,.46,.63,.75,.83,.91,.97,1.])[:,None]
    r = o.rng.uniform(-.043,.047,n)[None,:]
    tear = (.074*np.sin(5*t+o.i) + .039*np.cos(13*t+.43) + r)
    tear[:,2::11] -= .048
    tear[:,8::13] += .109
    lower = np.maximum(.102,hem + tear*(.78,.44,1.,.62)[o.i])
    z = lower + u*(1.056-lower)
    flare = ease((1.055-z)/.61)
    k = .5*np.sin(13.*t+3.2*u) + .42*np.cos(18.*t+4.3*u) + .24*np.sin(7.*t+u)
    x = .158 + .078*flare + .014*np.sin(u*3.6) + .018*k
    y = .109 + .101*flare + .014*np.sin(u*4.2) + .019*k
    v = oval(x,y,z,-.002,t)
    dye = (.75+.15*k+.15*np.sin(5.*t+.61*u)+.04*np.sin(31*t))
    dye *= .48+.55*ease(u/.42)
    dye *= 1.-.19*ease((u-.84)/.16)
    c = dye[:,:,None]*o.cloth
    c[1] = between(c[1],o.edge*.61,.53)
    c[0] *= .44
    if o.i==3:
        c[2] *= .63
        c[3] = c[3]*.47 + o.edge*.31
    # Front (+Y) points to lever zero, left (+X) to lever two.
    turn = (-t*8./tau)%8.
    k0 = np.floor(turn).astype('i')
    levers = V([o.rig.weight('fold_'+str(i)) for i in range(8)])
    w = between(levers[k0],levers[(k0+1)%8],turn-k0)
    w = between(w,body_weights(o,z),ease((z-.74)/.232))
    o.sheet(RAG,v,w,c,tag='skirt')
    # Small tears reach the light through the lower fabric, but never
    # through the belt or the top where the panels overlap the breeches.
    mat,verts,skin,uv,f,rgba,nm = o.buffers[-1]
    ix = f.min(axis=1)
    row, column = ix//(n+1), ix%(n+1)
    cut = (((column+3*o.i)%13==5)&(row<3)) | (((column+5*o.i)%19==9)&(row==3))
    o.buffers[-1] = mat,verts,skin,uv,f[~cut],rgba,nm
    for j in range(2,n,5):
        # Free fibres at selected corners of the torn hem.
        a = v[0,j]
        b = v[1,j]
        l = min(.081, a[2]*.38)
        path = [b,a,a+[.006,.002,-.53*l],a+[-.011,.004,-l]]
        o.tube(RAG,path,w[0,j],[.0036,.0029,.0022,.0003],o.edge*.57,
               n=4,flatten=.63,tag='fray')


def collar(o):
    # Ropes, sinews and vertebrae follow the two ordinary neck controls.
    path = V([[0.,-.006,1.376],[0.,.004,1.415],[0.,.002,1.476],
              [0.,-.002,1.512],[0.,-.006,1.552],[0.,.001,1.594]])
    w = o.weights('spine_03','neck_01',(path[:,2]-1.443)/.074)
    w = between(w,o.rig.weight('head'),ease((path[:,2]-1.509)/.081))
    o.tube(BONE,path,w,[.051,.051,.036,.028,.032,.041],o.bone*.31,n=18,tag='neck')
    for g in (-1.,1.):
        p = path.copy()
        p[:,0] = g*V([.130,.094,.041,.029,.042,.041])
        p[:,1] += V([.016,-.013,.027,.035,.042,.025])
        o.tube(BONE,p,w,[.011,.022,.018,.006,.011,.014],o.bone*.56,n=8,tag='sinews')
    if o.i==0:
        for j in range(5):
            z = 1.418+.027*j
            o.bead(BONE,[0.,-.024,z],o.weights('spine_03','neck_01',(z-1.471)/.047),
                   [.035,.028,.021],o.bone*.7,n=8,m=6,tag='vertebrae')
    elif o.i in (1,2):
        u = np.linspace(0.,tau,27,endpoint=False)[None,:]
        z = V([1.396,1.426,1.456,1.484,1.51,1.532])[:,None]
        r = V([.102,.085,.075,.061,.055,.052])[:,None]
        p = oval(r,r+.007,z+.006*np.sin(2*u),.003,u)
        c = o.cloth*.42 if o.i==2 else color(0x513d35)
        o.sheet(RAG,p,o.weights('spine_03','neck_01',(z-1.462)/.048),c,tag='gorget')


def helmet(o):
    # Domed segmented war cap, missing several rivets and one cheek.
    z = V([14.,19.,29.,47.,68.,91.,114.,132.,146.,151.,153.])[:,None]
    rx = V([93.,94.,94.,92.,86.,75.,57.,35.,15.,6.,.9])[:,None]
    ry = V([112.,114.,114.,110.,101.,87.,68.,41.,17.,6.,.9])[:,None]
    t = np.linspace(0.,tau,64,endpoint=False)[None,:]
    dent = .84*np.sin(4*t+.043*z)+1.6*np.cos(7*t+.033*z)
    scale = .43+.073*np.cos(6*t+z*.06)+.07*np.sin(8*t)+.074*np.cos(3*t)
    v = oval(rx+dent,ry+dent,z+1.7*np.sin(6*t),-82.,t)
    o.sheet(IRON,o.face(v),'head',scale[:,:,None]*color(0x69706b),tag='cap')
    brass = color(0xa68553)
    for j in range(8):
        t = np.linspace(-.08,.08,6)[None,:]+tau*j/8
        height = V([1.,2.9,4.,4.,2.9,1.])[None,:]
        v = oval(rx[:-1]+height,ry[:-1]+height,z[:-1],-82.,t)
        c = V([.23,.64,.58,.72,1.,.31])[None,:,None]*brass
        o.sheet(IRON,o.face(v),'head',c,cyclic=False,tag='straps')
        for k in (3,5):
            if (j,k) in ((1,3),(4,5),(6,3)):
                continue
            o.fleck(v[k,3],[3.3]*3,brass,mat=IRON,n=7,m=4)
    # Raised bands follow the brow line. The nasal strip projects
    # forward over the bridge without crossing either orbital cavity.
    t = np.linspace(0.,tau,52,endpoint=False)[None,:]
    bar = V([12.,16.,19.,21.,34.,37.,39.,40.])[:,None]
    r = V([96.,101.,101.,100.,100.,101.,101.,96.])[:,None]
    c = V([.17,.71,1.,.46,.58,.94,.73,.25])[:,None,None]*brass
    v = oval(r,r+21.,bar+2.2*np.cos(2*t),-82.,t)
    o.sheet(IRON,o.face(v),'head',c,tag='brow band')
    for j in range(16):
        if j not in (2,7,13):
            u = (j+.5)*tau/16
            o.fleck((-101.*sin(u),-82.+122.*cos(u),28.+2.*cos(2*u)),[3.9]*3,
                    brass*.91,mat=IRON,n=7,m=5)
    x = V([7.,13.,8.,7.,10.,16.])[:,None]
    h = V([-42.,-35.,-31.,-12.,19.,35.])[:,None]
    t = V([-1.,-.81,-.22,0.,.22,.81,1.])[None,:]
    v = np.stack(np.broadcast_arrays(x*t, V([20.,21.,23.,26.,42.,43.])[:,None]-5.*abs(t),h),-1)
    c = V([.19,.67,.84,1.,.76,.61,.27])[None,:,None]*brass
    o.sheet(IRON,o.face(v),'head',c,flip=True,cyclic=False,tag='nasal')
    # One skirt of overlapping nape plates and a more broken side guard.
    for g in (-1.,1.):
        for j in range(3 if g<0. else 2):
            t = np.linspace(1.02,pi,13)[None,:]*g
            q = V([0.,.11,.23,.88,1.])[:,None]
            r = V([-.9,.9,.4,.25,-.53])[:,None]*3.+95.-5.*j
            v = oval(r,r+22.,-20.-j*32.+q*39.+4.*np.cos(3.*t),-82.,t)
            c = V([.32,.84,.59,.41,.29])[:,None,None]*color(0x837964)
            o.sheet(IRON,o.face(v),'head',c,cyclic=False,flip=g<0.,tag='nape')


def winding(o):
    # Stagger six inclined winding bands around a cloth cap. Two loose
    # folds pass the temples, one sliding over the damaged orbit.
    t = np.linspace(0.,tau,40,endpoint=False)[None,:]
    rows = V([[34.,81.,108.],[54.,83.,100.],[77.,79.,93.],
              [97.,64.,75.],[115.,42.,48.],[121.,22.,29.],[124.,1.,4.]])
    z,x,y = rows.T[:,:,None]
    v = oval(x,y,z,-82.,t)
    o.sheet(RAG,o.face(v),'head',o.edge*.72,tag='linen cap')
    for j in range(6):
        t = np.linspace(0.,tau,49,endpoint=False)[None,:]
        u = V([0.,.045,.11,.26,.66,.89,.95,1.])[:,None]
        d = V([-7.,-.6,1.,.4,2.,1.,.4,-4.])[:,None]
        h = 19.+14.*j+32.*u+(18.-2.2*j)*np.sin(t+1.3*j+.28)+3.*np.cos(3.*t+u)
        r = 88.-.0088*np.maximum(0.,h-44.)**2+d-j*.63+2.*np.cos(5.*t+u)
        v = oval(r,r+23.,h,-82.,t)
        c = V([.23,.71,.84,.67,.83,.73,.45,.35])[:,None,None]
        c = c * (o.edge if j%3 else o.cloth)
        o.sheet(RAG,o.face(v),'head',c,tag='wrap')
    # A badly torn chin sling leaves the broken teeth exposed.
    t = np.linspace(0.,tau,43,endpoint=False)[None,:]
    u = V([0.,.051,.19,.62,.94,1.])[:,None]
    r = 71.+4.*np.sin(3.*t+u)+2.*np.sin(3.*u)
    z = -48. + 19.*u + 21.*np.sin(t-.2) + 7.*np.cos(2.*t)
    v = oval(r,r+17.-8.*np.sin(t)**2,z,-69.,t)
    c = V([.29,.74,.87,.73,.63,.28])[:,None,None]
    o.sheet(RAG,o.face(v),'head',c*o.edge,tag='sling')
    for s in (-1.,1.):
        z = V([-129.,-88.,-47.,-18.,19.,42.])[:,None]
        t = np.linspace(1.01,2.4,10)[None,:] * s
        r = 81.+.0018*(z+32.)**2+3.*np.sin(4.*t)
        v = oval(r,r+25.,z+17.*np.sin(1.41*t),-79.,t)
        weight = o.weights('neck_01','head',(z+135.)/80.)
        o.sheet(RAG,o.face(v),weight,o.cloth*.78,cyclic=False,tag='veil')


def cowl(o):
    # A folded, pitched hood. Each ring starts at the opening by the
    # cheek and travels round the back to the opposite cheek.
    profile = V([[-249.,192.,170.,-100.,.77],
                 [-220.,170.,151.,-101.,.63],
                 [-185.,144.,146.,-96.,.57],
                 [-147.,121.,138.,-91.,.49],
                 [-101.,109.,132.,-84.,.53],
                 [-67.,101.,131.,-78.,.64],
                 [-34.,98.,130.,-76.,.69],
                 [0.,97.,132.,-77.,.68],
                 [32.,96.,134.,-76.,.59],
                 [56.,94.,134.,-76.,.44],
                 [70.,95.,132.,-75.,.21],
                 [82.,88.,124.,-76.,.04],
                 [91.,80.,113.,-83.,.001],
                 [106.,71.,99.,-93.,.001],
                 [116.,54.,75.,-111.,.001],
                 [128.,35.,52.,-133.,.001],
                 [136.,17.,26.,-156.,.001],
                 [139.,.3,1.,-170.,.001]])
    z,x,y,d,opening = profile.T[:,:,None]
    t = np.linspace(0.,1.,47)[None,:]
    a = opening + t*(tau-2.*opening)
    wear = ease((105.-z)/58.)
    ribs = (4.*np.sin(14.*a+.024*z) + 3.*np.sin(7.*a-.039*z)
            + 3.*np.cos(2.*a+.008*z))*wear
    edge = (t<.053)|(t>.947)
    fall = 12.*np.sin(3.*a+.02*z)*wear
    v = oval(x+ribs,y+ribs+5.*edge,z+fall,d,a)
    v[:,:,1] += 14.*np.cos(a)**3
    w = o.weights('spine_03','neck_01',(z+237.)/85.)
    w = between(w,o.rig.weight('head'),ease((z+149.)/84.))
    c = (.89+.016*ribs)[:,:,None]*o.cloth
    c[:,[0,-1]] *= .46
    c[:,[1,-2]] = o.edge
    c[:,[2,-3]] *= .62
    v[12:,-1] = v[12:,0]
    o.sheet(RAG,o.face(v),w,c,cyclic=False,tag='hood')
    for side in (0,-1):
        line = o.face(v[:13,side])
        o.tube(RAG,line,w[:13,0],.0038,o.edge,n=7,tag='hood seam')


def clasp(o, center, k, w, dye):
    # Cast rim and a broken radial inlay. Its high points have less patina.
    x,y,z = center
    t = np.linspace(0.,tau,16,endpoint=False)
    r = V([.04,.43,.71,.82,.93,1.,.91])[:,None]*k
    b = V([.37,.31,.11,.22,.23,.1,-.24])[:,None]*k
    v = np.stack(np.broadcast_arrays(x+r*np.cos(t),y+b,z+r*np.sin(t)),axis=-1)
    col = V([1.,.91,.26,.53,.83,.75,.22])[:,None,None]*dye
    o.sheet(IRON,v,w,col,tag='clasp')
    for j in range(5):
        if j==o.i:
            continue
        a = j*tau/5+.37
        o.bead(IRON, [x+.57*k*cos(a),y+.235*k,z+.57*k*sin(a)],w,
               [.096*k,.097*k,.093*k],dye,n=6,m=4,tag='boss')


def mantle(o):
    # A variable collar graduating into an open, divided panel across
    # the shoulders. The lower corners follow the distant fold levers.
    widths = (.196,.253,.224,.258)
    hem = (.838,.581,.993,.449)[o.i]
    main = [o.cloth,o.cloth*.68,o.cloth*.91,o.cloth*.87][o.i]
    deep = [o.edge,color(0xb59256),o.edge,o.edge][o.i]
    n = 41
    t = np.linspace(-1.,1.,n)[None,:]
    v = V([0.,.04,.07,.14,.27,.39,.5,.61,.71,.78,.82,.86,.91,.95,.99,1.])[:,None]
    wave = np.sin(21.*t+2.7*v) + .68*np.sin(7.*t-3.2*v)
    tear = o.rng.uniform(-.08,.08,n)[None,:] + .048*np.sin(7.*t)
    bottom = hem + .11*t*t + .089*t + tear
    z = bottom+(1.425-bottom)*v
    fall = ease((z-1.28)/.15)
    drape = ease((1.33-z)/.57)
    x = t*(widths[o.i]+.06*drape-.121*fall)+.014*wave*drape
    y = -.157 -.11*drape+.095*fall+.016*wave + .028*t*t
    p = np.stack((x,y,z),-1)
    w = between(o.rig.weight('fold_4'),body_weights(o,z),ease((z-.81)/.18))
    c = main*((.84+.14*wave)*(.43+.55*ease(v/.36)))[:,:,None]
    c[:,0] = deep*.51
    c[:,-1] = deep*.62
    if o.i in (1,3):
        c[1] = deep*.67
    o.sheet(RAG,p,w,c,cyclic=False,tag='cape')
    # A shaped yoke covers the shoulder attachment of the panel.
    # Downward facing creases round the edge, irregular on either side.
    t = np.linspace(.087,tau-.087,51)[None,:]
    z0 = V([1.288,1.298,1.31,1.337,1.367,1.402,1.427,1.449,
            1.464,1.474,1.486,1.499,1.501,1.477])[:,None]
    x0 = V([1.,1.,.992,.99,.987,.947,.822,.654,.491,.39,.323,.29,.28,.197])[:,None]
    y0 = V([.167,.17,.168,.166,.159,.143,.121,.109,.097,.081,.079,.068,.062,.044])[:,None]
    u = ease((z0-1.326)/.167)
    drape = (1.-u)*(.018*np.sin(t+o.i)+.023*np.sin(3.*t-.89))
    if o.i==0:
        drape += (1.-u)*(.053+.04*np.sin(t))
    d = (.003*np.cos(11.*t+4.*u)+.007*np.sin(9.*t-4.*u))*(1.02-.74*u)
    x = widths[o.i]*x0+d
    y = y0+d+(.014 if o.i==1 else .018 if o.i==2 else 0.)*(1.-u)
    z = z0+drape+.006*np.sin(7.*t+u)
    p = oval(x,y,z,-.005,t)
    c = (.84+.13*np.sin(7.*t+4.*u))[:,:,None]*main
    c[0] = deep*.6
    c[1] = deep*.84
    c[-1] *= .37
    if o.i in (1,3):
        c[-4] = deep*.7
    o.sheet(RAG,p,'spine_03',c,cyclic=False,tag='mantle')
    brooch = (p[3,0]+p[3,-1])*.5 + [0.,.006,.004]
    if o.i==0:
        # Broken diagonal, leaving the other side of the ribs visible.
        centers = V([[.159,.039,1.029],[.151,.071,1.124],[.095,.09,1.194],
                     [.063,.101,1.249],[.015,.104,1.299],[-.061,.105,1.346],
                     [-.139,.074,1.399],[-.152,-.003,1.436],[-.146,-.067,1.428],
                     [-.089,-.112,1.371],[-.032,-.13,1.286],[.013,-.137,1.21],
                     [.083,-.107,1.097],[.149,-.038,.995]])
        width = np.sin(np.linspace(0.,pi,len(centers)))*.015+.018
        o.tube(RAG,centers,body_weights(o,centers[:,2]),width,main,n=12,
               axis=[1.,0.,1.],flatten=.24,tag='stole')
        for j in range(4):
            belt(o,RAG,.975+.043*j,.064,.151-.011*j,.103-.006*j,
                 main*(.7+.073*j),.025*(-1.)**j,-.009)
        clasp(o,(-.065,.107,1.345),.024,'spine_03',deep)
    elif o.i!=2:
        clasp(o,brooch,.032 if o.i==1 else .021,'spine_03',color(0xb5905d))
    if o.i in (1,3):
        return
    clasp(o,(0.,.136,1.008),.027,body_weights(o,1.008),color(0xba9462))
    # Slack tied cords with frayed tails.
    for j in range(2):
        u = np.linspace(0.,1.,14)
        p = np.column_stack((.009+.089*u-.021*j+.008*np.sin(6.*u),
                             .139+.033*np.sin(1.52*u)+.009*u*j,
                             1.016-.037*u-(.173+.081*j)*u**1.46))
        w = between(o.rig.weight('pelvis'),o.rig.weight('fold_1'),ease(u))
        o.tube(RAG,p,w,.0051,deep*.72,n=6,tag='cord')
        o.bead(IRON,p[-1],w[-1],[.008,.008,.014],deep*.79,n=7,m=4,tag='terminus')


def weather(o):
    # Low-frequency iron oxides, ground-in clay and burial stains are
    # evaluated in bind space. This avoids sliding world-space dirt,
    # new per-character texture loads and separate grime draw calls.
    for j,(mat,v,w,t,f,c,n) in enumerate(o.buffers):
        if mat in GLEAM:
            continue
        x,y,z = (v/o.k).T
        a = np.sin(32.*x+19.*y+16.*z+o.i)
        b = np.sin(9.*x-44.*y+51.*z)
        l = a + .71*b + .68*np.sin(71.*x-54.*z+8.*a)
        grit = np.cos(710.*y+1117.*x+203.*z)+np.sin(523.*z+11.*a)
        patina = ease((l+.77+.38*grit)*.48)
        earth = ease((.64-z+.07*l)*1.38)
        if mat==IRON:
            c = c*(.59+.33*np.sin(101.*x+71.*y+29.*z)+.097*grit)[:,None]
            c = between(c,color(0x415447),patina*.66)
            c *= 1.-.19*earth[:,None]
        elif mat==RAG:
            c = c*(.92+.08*grit)[:,None]
            c *= 1.-(patina*.41+earth*.47)[:,None]*V([.81,.93,1.])
            c = between(c,color(0x544239),earth*.31)
        else:
            c = c*(.92+.087*grit)[:,None]
            c *= 1.-(.38*patina+.37*earth)[:,None]*V([.79,.94,1.])
        o.buffers[j] = mat,v,w,t,f,c,n


def apron(o):
    # Independently cut leather lappets share the lower skirt's moving
    # supports. Several have lost their hammered tips or whole lengths.
    n = 18
    u = V([0.,.022,.046,.052,.12,.43,.61,.85,1.])[:,None]
    x = V([-.46,-.39,-.33,.03,.39,.46])[None,:]
    for j in range(n):
        if j in (4,11):
            continue
        t = tau*(x+j)/n
        bottom = o.rng.uniform(.491,.579) + (.219 if j in (2,7,16) else 0.)
        z = bottom+(.982-bottom)*u+.014*abs(x)*(1.-u)
        k = ease((1.055-z)/.61)
        rx = .201+.081*k
        ry = .144+.107*k
        p = oval(rx,ry,z,-.005,t)
        hinge = (-t*8./tau)%8.
        m = np.floor(hinge).astype('i')
        weights = V([o.rig.weight('fold_'+str(i)) for i in range(8)])
        w = between(weights[m],weights[(m+1)%8],hinge-m)
        w = between(w,body_weights(o,z),ease((z-.74)/.232))
        dye = color(0x694136)*o.rng.uniform(.59,1.28)
        c = V([.23,1.6,.87,.5,.76,.96,.83,.7,.43])[:,None,None]*dye
        c = c * V([.4,.78,1.,1.,.8,.41])[None,:,None]
        if j not in (0,2,7,12):
            c[1] = o.edge*.64
        o.sheet(BONE,p,w,c,cyclic=False,tag='leathers')
        if j not in (2,7,12):
            x0 = p[4,3]
            o.bead(IRON,x0,w[4,3],[.008,.008,.008],o.edge,n=6,m=4,tag='stud')
    for j in range(13):
        t = (j+np.linspace(-.405,.405,5)[None,:])*tau/13
        z = V([.982,.989,1.011,1.027,1.035])[:,None]
        q = np.sin(t*6.5)**2
        c = V([.26,1.,.53,.87,.25])[:,None,None]*o.edge
        p = oval(.195-.007*q,.141-.006*q,z,-.001,t)
        o.sheet(IRON,p,body_weights(o,z),c,cyclic=False,tag='plaques')
    clasp(o,(0.,.147,1.011),.045,body_weights(o,1.011),color(0xe3b374))


def bare_foot(o, g, ankle, w):
    # Metatarsals have one rigid plantar surface in the gait solver.
    heel = ankle+[0.,-.022,-.036]
    o.bead(BONE, heel, w, [.035,.036,.033],o.bone*.62,n=9,m=7,tag='heel')
    o.tube(BONE,[ankle+[0.,0.,.018],ankle+[0.,.002,-.019],
                 ankle+[0.,.039,-.03],ankle+[0.,.061,-.035]],w,
           [.029,.036,.03,.018],o.bone*.57,n=10,tag='instep')
    for j in range(5):
        across = g*(j-2)*.018
        length = TOE-.008-.003*j-.002*j*j
        y = V([.025,.052,.107,.122,.136,.151,length,length+.003])
        y[3:6] = np.linspace(.112,length,4)[:-1]
        z = V([-.021,-.031,-.044,-.054,-.058,-.057,-.057,-.058])
        path = np.column_stack((across*V([.41,.60,.86,1.,1.,1.,1.,1.]),y,z))
        r = V([.009,.007,.006,.011,.007,.009,.009,.002])*(1.13-.077*j)
        o.tube(BONE,ankle+path,w,r,o.bone*.89,n=6,tag='toe')
    p = np.linspace(-1.5,1.5,13)
    for j in range(2):
        line = np.column_stack((.048*np.sin(p), .078+.013*j+(-1.)**j*.033*np.sin(p),
                                -.056+.032*np.cos(p)))
        o.tube(RAG,ankle+line,w,.006,o.cloth,n=5,tag='ties')


def shroud(o):
    # Two overlaid long panels divide the silhouette at the shoulder
    # and hang over the back of the sleeves.
    for s,g in LR:
        key = 'upperarm'+s
        a, b = o.joint(key),o.joint('lowerarm'+s)
        z = unitrow(b-a)
        upper = unitrow(np.cross([0.,1.,0.],z))*-g
        back = np.cross(z,upper)
        t = np.linspace(-1.87,1.75,24)[None,:]
        u = V([0.,.04,.28,.52,.71,.86,.94,.984,1.])[:,None]
        r = .056 + .04*u+.008*np.sin(7.*t+3.5*u)
        length = (.193+.029*np.sin(t+.9)+.027*np.sin(5.*t))*u
        shell = (np.cos(t)[:,:,None]*upper+np.sin(t)[:,:,None]*back)*r[:,:,None]
        p = a + shell + length[:,:,None]*z
        c = (.82+.13*np.sin(7.*t+3.5*u))[:,:,None]*o.cloth
        c[-2] = o.edge
        o.sheet(RAG,p,key,c,cyclic=False,tag='veil')
    # Two loops of green bronze strung beneath the front fibula.
    for j in range(2):
        t = np.linspace(-1.,1.,25)
        z = 1.375 - (.124+.04*j)*(1.-t*t)
        p = np.column_stack((.17*t,.172-.086*t*t,z))
        o.tube(IRON,p,'spine_03',.0032,color(0xb09153),n=5,tag='chain')
        if j:
            for k in range(3,len(t)-2,3):
                o.bead(IRON,p[k],'spine_03',[.006,.006,.009],
                       color(0xb59a65),n=6,m=4,tag='beads')


def costume(o):
    skirt(o)
    if o.i==0:
        bones(o)
    else:
        tunic(o)
    collar(o)
    if o.i==1:
        helmet(o)
    elif o.i==2:
        winding(o)
    elif o.i==3:
        cowl(o)
    if o.i==3:
        belt(o, RAG,.981,.061,.17,.119,o.edge*.77,-.033)
        belt(o, RAG,1.006,.037,.173,.121,o.cloth*.72,.027)
    elif o.i==2:
        belt(o, RAG,.954,.056,.183,.133,o.edge*.57,.034)
        belt(o, RAG,.984,.038,.181,.131,o.edge*.71,-.049)
    elif o.i==1:
        belt(o, BONE,.964,.089,.19,.134,color(0x573a28))
    else:
        belt(o, RAG,.967,.073,.175,.127,o.edge*.46,-.031)
        belt(o, BONE,.988,.039,.178,.13,color(0x7c5138),.024)
    for s,g in LR:
        leg(o,s,g)
        arm(o,s,g)
    mantle(o)
    if o.i==1:
        apron(o)
    elif o.i==3:
        shroud(o)
    weather(o)


def step(o, t, i):
    # Unequal supports, one laboured lift and one dragging recovery.
    # During support, dY/dphase = -stride. The crowd manager advances
    # the world root by exactly that amount, keeping the ankle planted.
    f = (t+i*.5)%1.
    dragging = i==o.i%2
    down = .638 if dragging else .581
    swing = np.clip((f-down)/(1.-down),0.,1.)
    bob = sin(pi*swing)**2
    travel = o.shape.stride*(down*.5-f+ease(swing))
    lift = (.024 if dragging else .069)*bob
    heel = -(7. if dragging else 14.)*bob*sin(pi*(swing+.16))
    a = radians(heel)
    contact = SOLE*cos(a) - (TOE if heel<0. else HEEL)*sin(a)
    return travel, lift + contact, heel


def pose(o, t, clip='Idle'):
    shape = o.shape
    h, k = o.rig, o.k
    p = Pose(h)
    walking, threaten = clip=='Walk', clip=='Talk'
    u = tau*t
    phase = u + .87*o.i
    # The head breaks its stillness before the shoulder moves forward.
    twitch = np.tanh(5.4*sin(2*phase+.31))
    lunge = (ease((t-.17)/.17)*(1.-ease((t-.49)/.36))) if threaten else 0.
    recoil = (ease((t-.02)/.14)*(1.-ease((t-.17)/.15))) if threaten else 0.
    weight = sin(u-.36) if walking else .23*cos(phase)
    bend = (2.4*cos(2*u-.54)+1.6*sin(u)) if walking else 2.4*cos(phase)
    lean = shape.bow + bend + 10.*lunge - 7.*recoil
    shift = .034*weight + .002*shape.tilt
    sag = (.046,.034,.081,.039)[o.i] + .017*lunge
    sag += (.017*cos(2*u-.31)+.011*sin(u)) if walking else .005*cos(phase)
    hip = 5.1*cos(u-.22) if walking else 3.*cos(phase)
    turn = 4.4 if walking else 10.1
    ankles, heels, runs = [], [], []
    for i,(s,g) in enumerate(LR):
        y,z,a = step(o,t,i) if walking else (.073*g*k,SOLE,0.)
        x = (.087 if walking else .133)*g
        ankles.append(V([x*k,.005*k+y,k*z]))
        heels.append(a)
        runs.append(y/k)
    rotation = angle(hip) @ angle(3.*weight,'Y')
    offset = k*V([shift,-.044-.014*lunge,-sag])
    if walking:
        # Reserve a few millimetres of knee flex on the longest steps.
        # A smooth maximum over both legs lowers the root before the
        # leading heel arrives, instead of clipping the ankle trajectory.
        drop = 0.
        for i,(s,g) in enumerate(LR):
            reach_length = sum(np.linalg.norm(h.offsets[h.b[key+s]]) for key in ('calf','foot'))
            base = h.a.joint('pelvis') + offset + rotation @ h.offsets[h.b['thigh'+s]]
            d = base-ankles[i]
            dz = d[2]-np.sqrt((reach_length-.009*k)**2 - d[:2].dot(d[:2]))
            drop = .005*np.logaddexp(drop/.005,dz/.005)
        offset[2] -= drop
    p.bone('pelvis',rotation,offset)
    twist = -9.4*cos(u-.36) if walking else 5.7*sin(phase+.6)
    twist += (6.-o.i*3.)*(1.-lunge)
    roll = shape.tilt*.36 - 4.*weight
    for j,q in enumerate((.21,.35,.44)):
        r = angle(q*twist) @ angle(-q*lean,'X') @ angle(q*roll,'Y')
        p.bone('spine_0'+str(j+1),r)
    yaw = -hip-twist + (4.*sin(phase) if walking else 13.*sin(phase)+5.*twitch)
    pitch = lean + (1.,-4.,-7.,3.)[o.i] + 5.*sin(2*u+.8) + 7.*lunge
    for joint, gain in (('neck_01',.39), ('head',.61)):
        p.bone(joint,angle(yaw*gain*(1.-lunge)) @ angle(pitch*gain,'X')
               @ angle((shape.tilt+2.4*twitch)*gain,'Y'))
    gap = (4.2,2.1,7.1,6.7)[o.i] + 1.63*cos(phase*2.) + 1.4*sin(phase)
    p.bone('mandible',angle(-gap-12.*lunge,'X'))
    p.legs(ankles,turn,heels)
    p.errors, p.targets = [], {}
    for i,(s,g) in enumerate(LR):
        lead = i==(o.i//2)
        drag = weight*g
        pendulum = (-9.*g*cos(u-.4) if walking else 2.9*sin(phase+.44*i))
        carry = ((37.,-6.), (10.,27.), (-4.,29.), (54.,38.))[o.i][i]
        aim = (86. if lead else 62.) - carry
        lift = radians(carry + pendulum + aim*lunge - 6.*recoil)
        spread = (.257,.244,.285,.193)[o.i] + .031*drag + .014*cos(phase+g*.71)
        # Low hands sweep past the outer skirt silhouette. Spread the
        # trailing wrist during the drag, then close in for the reach.
        loose = (1.-lunge) if carry<17. else 0.
        spread += (.166,.164,.215,0.)[o.i]*loose
        grip = 21. + 8.*sin(phase+1.4*i) + (31. if o.i==1 and i==0 else 0.)
        grip += (19.*sin(phase*2.)-9.)*lunge
        p.bone('clavicle'+s,angle(g*(7.+3.*lunge))@angle(g*(4.6+2.1*drag),'Y'))
        shoulder = p.pos('upperarm'+s)
        extension = .413 + .014*cos(phase+g*.65) + .032*lunge
        direction = unitrow(V([g*spread, sin(lift), -cos(lift)]))
        wrist = shoulder + k*extension*direction
        drop = lift - radians(14.+9.*sin(phase-g*.5)+3.4*twitch)
        fingers = [(-.24+.18*loose)*g, sin(drop), -cos(drop)]
        back = [.86*g, -.46*cos(drop), .57+.61*sin(drop)]
        palm = wrist + k*(axis(fingers, back) @ V([0.,.063,-.019]))
        reach(p,s,g,palm,fingers,back,curl=grip,thumb=.73*grip,elbow=.09)
    # Knee positions in the local frame of the eight skirt levers.
    origin = p.pos('fold_0')
    inv = p.R[h.b['pelvis']].T
    knees = [inv @ ((p.pos('calf'+s)-origin)/k) for s,g in LR]
    for j in range(8):
        # Raise the leading pleats over the bent knee, and send the
        # back of the cloth after the trailing leg with a slight lag.
        x, y = sin(j*pi/4), cos(j*pi/4)
        q = max(0.,x)*runs[0]+max(0.,-x)*runs[1]
        q += max(0.,y)*max(runs) - max(0.,-y)*max(0.,-min(runs))
        q += .019*sin(2.*u-j*.23) if walking else .008*sin(phase-.3*j)
        move = 4.6*y+26.*q+2.6*weight*x
        if y>.49:
            knee = max(knees,key=lambda p:p[1]) if j==0 else knees[0 if x>0 else 1]
            need = knee[1]+.112-.181*y
            move = max(move,min(27.,np.degrees(np.arctan2(need,-knee[2]))))
        p.bone('fold_'+str(j),angle(move,'X') @ angle(1.3*sin(phase+j)-5.2*x,'Y'))
    return p.solve()


def worker(name):
    """Return the skin and the native three-track Idle/Talk/Walk payload."""
    materials()
    o = Walker(name)
    skull(o)
    costume(o)
    raw = struct.pack('<if', len(o.rig.H), 100.*o.rig.stride)
    for clip, count, seconds in (('Idle',96,4.93+.23*o.i),
                                 ('Talk',72,2.63+.18*o.i),
                                 ('Walk',48,o.shape.seconds)):
        raw += track(name+' '+clip, count, seconds, lambda t:pose(o,t,clip))
    return o, raw


# Numbers of rings and meridians (including seam vertices) beyond 13 m
# and beyond 30 m. Decimating all parts at once favours the eye sockets
# over forearms and can spend the whole helmet budget on loose mail.
# Preserve connected shoulder-to-palm paths and the split hems instead.
_RINGS = {
    'calvarium':(21,23, 12,13), 'ramus':(3,5, 2,4), 'jaw':(4,13, 3,7),
    'mouth':(3,9, 2,5), 'pupil':(4,7, 3,5), 'arm core':(6,7, 4,5),
    'shoulder':(4,6, 3,5), 'palm':(3,6, 2,5), 'finger':(4,4, 3,4),
    'thorax':(7,11, 4,8), 'ribs':(8,4, 6,4), 'clavicle':(4,5, 2,4),
    'sternum':(3,4, 2,4), 'neck':(4,7, 3,5), 'gorget':(4,9, 3,6),
    'tunic':(7,12, 5,9), 'sleeves':(5,7, 4,5), 'bindings':(2,6, 2,4),
    'skirt':(7,27, 5,18), 'belt':(3,13, 2,9), 'breeches':(4,7, 3,5),
    'patella':(4,6, 3,5), 'shin':(6,7, 3,5), 'shoe':(6,9, 4,6),
    'heel':(3,6, 3,5), 'instep':(3,6, 2,5), 'toe':(3,4, 2,4),
    'mantle':(7,17, 5,11), 'cape':(8,17, 5,11), 'clasp':(3,8, 2,6),
    'stole':(8,5, 5,4), 'cord':(4,4, 0,0), 'cap':(7,13, 5,9),
    'brow band':(4,13, 2,9), 'nasal':(4,4, 2,3), 'nape':(2,6, 2,4),
    'scale':(9,17, 5,11), 'plates':(4,8, 3,5), 'leathers':(4,4, 3,3),
    'linen cap':(5,11, 4,8), 'sling':(2,10, 2,7), 'wrap':(3,11, 2,9),
    'veil':(4,8, 3,6), 'hood':(10,15, 7,11), 'chain':(7,4, 0,0),
}


def distance_mesh(o, level):
    """Sample original panel vertices for the two distant crowd levels."""
    assert level in (2,3)
    assert len(o.buffers)==len(o.grids)
    low = copy(o)
    low.buffers = []
    slot = 2*(level-2)
    for j,(tag,rows,cols,flip) in enumerate(o.grids):
        mat,v,w,t,f,c,n = o.buffers[j]
        if mat in GLEAM:
            tag = 'pupil'
        if tag not in _RINGS:
            continue
        h,b = _RINGS[tag][slot:slot+2]
        if not h:
            continue
        if tag in ('ribs','finger','toe') and level==3 and o.pieces[tag].index(j)%2:
            continue
        ir = np.rint(np.linspace(0,rows-1,min(h,rows))).astype('i')
        ic = np.rint(np.linspace(0,cols-1,min(b,cols))).astype('i')
        if tag=='calvarium':
            # Keep the eye line and both brow crests even at a distance.
            ir = V([0,2,5,8,13,17,22,26,29,31,34,36,39,42,47,51,55,59,62,64,65]
                   if level==2 else [0,5,11,19,24,31,35,40,49,57,63,65])
        elif tag=='scale':
            ir = np.r_[np.arange(3,rows,5 if level==2 else 10),rows-1]
        elif tag=='arm core':
            ir = V([0,1,3,4,6,7] if level==2 else [0,3,6,7])
        elif tag=='bindings':
            ir = V([1,4])
        elif tag=='belt':
            ir = V([1,3,4] if level==2 else [1,4])
        elif tag in ('finger','toe'):
            ic = V([0,2,4,6])
        elif tag=='shoe':
            ir = V([0,1,4,5,6,8] if level==2 else [0,4,5,8])
        ix = (ir[:,None]*cols+ic[None,:]).ravel()
        grid = np.arange(len(ix),dtype='i').reshape(len(ir),len(ic))
        a,b = grid[:-1,:-1],grid[:-1,1:]
        q,r = grid[1:,:-1],grid[1:,1:]
        faces = np.concatenate([np.stack([a,b,q],axis=-1),np.stack([b,r,q],axis=-1)]).reshape(-1,3)
        if flip:
            faces = faces[:,::-1]
        vertices = v[ix]
        tint = c[ix]
        if tag=='arm core':
            tint = tint*2.1
        if tag=='pupil':
            center = vertices.mean(axis=0)
            vertices = center+(vertices-center)*(1.25 if level==2 else 1.51)
        low.buffers.append((mat,vertices,w[ix],t[ix],faces,tint,n[ix]))
    return list(low.data())


def rig_mesh(o):
    """Write the ordinary four-level .person file in the active cast folder."""
    import ensemble
    h = o.rig
    src = list(ensemble.sections(o))
    names = [p[0] for p in src]
    records = bytearray(struct.pack('<4i',115071,len(h.names),len(src),4))
    for i,name in enumerate(h.names):
        records += struct.pack('<32si3f',name.encode('ascii'),int(h.P[i]),*(h.offsets[i]*100.))
    counts = []
    for level in range(4):
        mats,v,f = (ensemble.packed(src,level) if level<2
                    else ensemble.packed(distance_mesh(o,level)))
        assert mats==names, (o.name,level,mats)
        records += struct.pack('<2i',len(v),len(f))+v.tobytes()+f.tobytes()
        counts.append([len(v),len(f)])
    writebytes(ensemble.DATA/(o.name+'.person'),bytes(records))
    return dict(key=o.name,hash=digest(bytes(records)+json.dumps(names).encode()),
                materials=names,lods=counts,bones=len(h.names))
