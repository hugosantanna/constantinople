"""Rosette longsword. Local millimetres, +Z toward point, +Y to edge.

Each section is closed and independently editable. UVs below use the
bottom-left pixel origin of the 4096 atlas. No Blender dependency.
"""
from math import cos, sin, pi, hypot, exp, sqrt

TAU = 2 * pi
TIP = 1052.
GUARD = 74.
REAR = -255.
SIZE = 4096
GRIP = (1056, 32, 2280, 2400)
QUILLONS = (1056, 2544, 4064, 3376)
WHEEL = (1056, 3460, 2500, 4056)
MEDALLIONS = ((2930, 610), (2930, 1830))
ROSE_SCALE = 28.
# A small extent on the visible side of the joint is included in both parts.
HEEL = {'Regia': -350., 'Reference': -187.5}


def mix(a, b, t):
    return a + (b - a) * t


def smooth(t):
    t = max(0., min(1., t))
    return t*t*(3.-2.*t)


def rect(bounds, s, t):
    u, v, r, b = bounds
    return mix(u, r, s), mix(v, b, t)


class Part:
    def __init__(self, name):
        self.name = name
        self.vertices, self.faces, self.uv = [], [], []
        self.sharp = set()

    def vertex(self, xyz):
        self.vertices.append(tuple(v*.001 for v in xyz))
        return len(self.vertices)-1

    def face(self, ids, uv, reverse=False):
        step = -1 if reverse else 1
        self.faces.append(tuple(ids[::step]))
        self.uv.append([(u/SIZE, v/SIZE) for u, v in uv[::step]])

    def crease(self, a, b):
        self.sharp.add(tuple(sorted((a, b))))

    def crease_ring(self, ring):
        for i, v in enumerate(ring):
            self.crease(v, ring[i-1])

    def strip(self, a, b, uv, hard=(), reverse=False):
        for i in range(len(a)):
            j = (i+1) % len(a)
            self.face([a[i], a[j], b[j], b[i]], uv(i), reverse)
            if i in hard:
                self.crease(a[i], b[i])

    def cap(self, ring, centre, xy, coords, reverse=False):
        self.crease_ring(ring)
        c = self.vertex(centre)
        for i, v in enumerate(ring):
            self.face([c, ring[i-1], v], [xy, coords[i-1], coords[i]], reverse)


def ring_uv(bounds, i, n, t0, t1):
    return [rect(bounds, s/n, t) for s, t in
            [(i, t0), (i+1, t0), (i+1, t1), (i, t1)]]


# From Front.png, guard at row 470, tip at 1951. Width is a half span.
# Each section stores local z, edge distance and thickness at the arris.
BLADE = [(71, 29.25, 4.35), (86, 29.25, 4.35), (112, 29.02, 4.30),
         (171, 28.64, 4.16), (252, 27.74, 3.97), (345, 26.15, 3.75),
         (427, 24.63, 3.57), (471, 23.61, 3.44), (506, 22.83, 3.32),
         (528, 22.39, 3.22), (541, 22.03, 3.16), (548, 21.88, 3.14),
         (596, 21.02, 2.99), (686, 19.76, 2.77), (765, 17.64, 2.57),
         (842, 15.83, 2.36), (909, 13.5, 2.16), (961, 10.83, 1.92),
         (1000, 7.96, 1.59), (1028, 4.82, 1.15), (1044, 2.1, .57),
         (1050, .63, .20)]


def blade(lod):
    mesh = Part('01 · Fullered blade')
    near = [0., .046, .086, .123, .153, .18, .212, .30, .68, .918, .977, 1.]
    medium = [0., .09, .154, .20, .69, .93, 1.]
    sparse = [0., .17, .9, 1.]
    values = (near, medium, sparse)[lod]
    ts = [-u for u in values[:0:-1]] + values
    n = len(ts)-1
    hard = {0, n}
    for i, t in enumerate(ts):
        if abs(t) in (.918, .93, .9):
            hard.update((i, (i+n) % (2*n)))
    rows = [r for i, r in enumerate(BLADE)
            if lod == 0 or i in ((0, 1, 4, 6, 8, 10, 11, 13, 15, 17, 19, 20)
                                 if lod == 1 else (0, 2, 5, 9, 13, 16, 18, 20))]
    def section(z, width, depth, u):
        # At the toe of the channel the two lips converge into one ridge.
        f = 1.-smooth((z-457.)/90.)
        a = abs(u)
        # Keep stations in order even after the two sides of the fuller
        # converge. A negative scale here folds the ridge back on itself.
        q = a * mix(.36 + .64*smooth((a-.21)/.61), 1., f)
        if a == 1.:
            return 0., width
        flat = 1.-.70*max(0., (a-.18)/.82)
        trough = .55 + .45*smooth((a-.025)/.155)
        full = min(flat, trough)
        # Keep the apex subtly rounded at the scale of a polished edge.
        ridge = 1. - .82*q
        shape = mix(ridge, full, f)
        edge = 1. if a < .918 else (1.-a)/.082
        return depth*shape*edge, q*width
    def tile(row, i, side):
        z, w, _ = row
        # Two separate flats. The UV islands taper towards the point.
        return 254.+side*472.+ts[i]*(91.+4.3*w), 32.+4032.*(z-71.)/(TIP-71.)
    last = None
    for row in rows:
        z, width, depth = row
        ring = []
        for s in (1., -1.):
            for t in ts[:-1]:
                h, y = section(z, width, depth, t)
                ring.append(mesh.vertex((s*h, s*(y if t>=0 else -y), z)))
        if last is None:
            coords = [(3780+mesh.vertices[v][0]*20000, 1940+mesh.vertices[v][1]*5400)
                      for v in ring]
            mesh.cap(ring, (0., 0., z), (3780, 1940), coords, True)
        else:
            def uv(i):
                side, j = divmod(i, n)
                return [tile(r, k, side) for r, k in
                        [(prev,j),(prev,j+1),(row,j+1),(row,j)]]
            mesh.strip(last, ring, uv, hard)
        last, prev = ring, row
    tip = mesh.vertex((0., 0., TIP))
    for i, v in enumerate(last):
        side, j = divmod(i, n)
        mesh.face([v, last[(i+1) % len(last)], tip],
                  [tile(prev,j,side), tile(prev,j+1,side), (254.+472.*side,4064.)])
        if i in hard:
            mesh.crease(v, tip)
    return mesh


def grip(variant, lod):
    m = Part('03 · Corded leather')
    n = (32, 20, 12)[lod]
    # Centre band lies between the two hands. Ridges between the leather
    # collars are in the normal map, retaining a smooth silhouette at distance.
    dims = [
        (0.,12.8),(.015,14.1),(.022,15.05),(.028,15.35),(.039,15.35),
        (.045,14.68),(.061,14.92),(.135,14.4),(.24,14.32),(.36,15.2),
        (.445,16.05),(.466,16.2),(.471,15.78),(.478,16.43),(.482,18.35),
        (.489,19.11),(.501,19.42),(.513,19.11),(.520,18.25),(.524,16.33),
        (.531,16.0),(.539,16.75),(.578,16.73),(.70,16.5),(.819,16.21),
        (.888,16.45),(.923,16.8),(.942,16.94),(.953,17.),(.958,17.05),
        (.965,17.1),(.976,17.05),(.988,16.3),(1.,13.45)]
    indices = (range(len(dims)), (0,2,4,6,8,10,12,14,16,18,20,22,24,26,29,31,33),
               (0,3,8,12,16,20,24,29,33))[lod]
    first, end = HEEL[variant]+25., 67.
    for j, k in enumerate(indices):
        t, radius = dims[k]
        if variant == 'Regia':
            radius += 2.57*exp(-((t-.211)/.215)**4) + .72*exp(-((t-.796)/.172)**4)
        z = mix(first, end, t)
        ax = (.984 if variant == 'Regia' else .91) - .20*smooth((t-.959)/.041)
        points = [(radius*ax*cos(TAU*i/n-pi/2), radius*sin(TAU*i/n-pi/2)) for i in range(n)]
        ring = [m.vertex((x,y,z)) for x,y in points]
        if j:
            m.strip(last,ring,lambda i:ring_uv(GRIP,i,n,prev,t))
        if not j or k == len(dims)-1:
            v = 575 if not j else 1220
            m.cap(ring, (0.,0.,z), (3800,v),
                  [(3800+x*11,v+y*11) for x,y in points], not j)
        last, prev = ring, t
    return m


def guard(lod):
    m = Part('02 · Faceted crossguard')
    # Distance along the guard, handle side, long front arris, blade side and
    # half depth. The arris dips towards the hand to meet the central peak.
    shape = [(0,57.2,67.9,81.9,18.2),(.7,57.42,67.96,81.85,18.08),
             (5,59.0,68.3,81.45,16.95),(11,61.15,68.95,80.95,15.15),
             (20,64.1,70.2,80.45,12.3),(30,66.5,71.45,80.15,9.35),
             (41,68.35,72.45,79.95,7.82),(60,69.85,73.35,79.75,6.72),
             (79,70.53,73.9,79.47,6.12),(99,70.68,74.4,79.62,5.95),
             (111,70.35,74.65,79.9,6.16),(119,69.64,74.75,80.5,6.5),
             (125,68.69,74.85,81.8,7.28),(130,67.12,74.95,83.4,8.31),
             (135.8,64.1,75.,85.9,9.3),(137.1,63.9,75.,86.1,9.43),
             (137.65,64.4,75.,85.6,8.85)]
    indexes = (range(len(shape)),(0,3,5,7,9,11,13,15,16),(0,5,9,12,16))[lod]
    rows = [shape[i] for i in indexes]
    rows = [(-r[0],)+r[1:] for r in rows[:0:-1]] + rows

    def toward(a, b, distance):
        k = distance/hypot(b[0]-a[0],b[1]-a[1])
        return mix(a[0],b[0],k),mix(a[1],b[1],k)

    # Sections run from blade side over the front to handle side, then back.
    # Atlas stations keep the worn arrises at .25 and .75 in every LOD.
    stations = [0.,.112,.128,.238,.25,.262,.372,.388] if not lod else [0.,.12,.25,.38]
    stations += [v+.5 for v in stations]
    n = len(stations)
    stations.append(1.)
    # Broad facets stay flat across their width. Hidden seats stay smooth.
    hard = (1,2,3,5,6,7,9,10,11,13,14,15) if not lod else (1,2,3,5,6,7)
    for j,(y,low,ridge,high,depth) in enumerate(rows):
        t = (y+137.65)/275.3
        arm = smooth(abs(y)/34.)
        flare = smooth((abs(y)-104.)/26.)
        # Broad seats at the centre narrow to hexagonal arms, then to a near
        # diamond at each terminal. Corners remain outside the diamond.
        inset = mix(mix(.04,.20,arm),.475,flare)
        blade_x = depth*mix(mix(.66,.70,arm),.52,flare)
        hand_x = depth*mix(mix(.90,.70,arm),.52,flare)
        front = depth,ridge
        blade_side = blade_x,mix(high,ridge,inset)
        hand_side = hand_x,mix(low,ridge,inset)
        if lod:
            half = [(0.,high),blade_side,front,hand_side]
        else:
            a, b = toward(front,blade_side,.62),toward(front,hand_side,.62)
            chord = mix(a[0],b[0],(ridge-a[1])/(b[1]-a[1]))
            half = [(0.,high),toward(blade_side,(0.,high),.45),
                    toward(blade_side,front,.45),a,(mix(chord,depth,.5),ridge),b,
                    toward(hand_side,front,.45),toward(hand_side,(0.,low),.45)]
        section = half+[(0.,low)]+[(-x,z) for x,z in half[:0:-1]]
        # The last two planes meet on a diagonal mitre at each terminal.
        bevel = (1. if y>0. else -1.)*10.2*smooth((abs(y)-110.)/27.65)
        ring = [m.vertex((x,y-bevel*abs(x/depth),z)) for x,z in section]
        if j:
            def uv(i):
                return [rect(QUILLONS,v,stations[k]) for k,v in
                        [(i,prev),(i+1,prev),(i+1,t),(i,t)]]
            m.strip(last,ring,uv,hard)
        # A fine worn band across the peak, or one arris at lower detail.
        if abs(y)==(0. if lod else .7):
            m.crease_ring(ring)
        if not j or j==len(rows)-1:
            u, middle = (2820 if not j else 3370),(low+high)*.5
            m.cap(ring,(0.,y,middle),(u,3740),
                  [(u+(z-middle)*19,3740+x*19) for x,z in section],not j)
            # Keep the front and back planes of the mitre separate.
            centre = len(m.vertices)-1
            m.crease(centre,ring[0])
            m.crease(centre,ring[n//2])
        last,prev = ring,t
    return m


def wheel(variant, lod):
    """A solid wheel with two integral sunk fields and eight raised petals per side."""
    m = Part('04 · Wheel and brass rosettes')
    n = (80, 48, 24)[lod]
    centre = HEEL[variant]
    # Axial position and radius, working out from the waist of the wheel.
    profile = [(0.,30.5),(6.3,30.5),(7.65,30.46),(8.1,30.33),(8.5,30.02),
               (13.7,23.4),(14.0,22.93),(14.15,22.3),(14.15,20.1),(14.04,19.7)]
    subset = (range(len(profile)),(0,2,4,6,8,9),(0,2,6,9))[lod]
    worn=[profile[i] for i in ((1,4,5,7),(2,4,6),(2,6))[lod]]
    half=[profile[i] for i in subset]
    rows=[(-x,r) for x,r in half[:0:-1]]+half
    distance=[0.]
    for (x,r),(u,v) in zip(rows,rows[1:]):
        distance.append(distance[-1]+hypot(u-x,v-r))
    ends=[]
    phase=[TAU*i/n for i in range(n)]
    def point(a, r, x):
        return x, r*cos(a), centre+r*sin(a)
    for j,(x,r) in enumerate(rows):
        ring=[m.vertex(point(a,r,x)) for a in phase]
        t=distance[j]/distance[-1]
        if j:
            m.strip(last,ring,lambda i:ring_uv(WHEEL,i,n,prev,t))
        if (abs(x),r) in worn or not j or j==len(rows)-1:
            m.crease_ring(ring)
        if not j or j==len(rows)-1:
            ends.append(ring)
        last, prev = ring,t
    # The first and final circular steps stay recessed in the steel rim.
    # Tapered petals are modelled in relief and continue into the normal map.
    ridges=[(19.38,13.43),(18.62,13.08),(17.96,13.12),(17.68,13.57),
            (17.37,14.06),(16.96,14.12),(16.51,13.76),(16.13,13.22),
            (15.66,13.19),(14.31,13.19),(12.04,13.19),(9.19,13.19),
            (6.41,13.19),(4.55,13.19),(3.34,13.19),(2.9,13.19),
            (2.46,13.88),(2.06,14.1),(.97,14.18)]
    ids=(range(len(ridges)),(0,1,4,6,7,9,11,13,15,16,18),(0,2,5,7,11,15,17))[lod]
    for side,outer in enumerate(ends):
        sign=side*2-1
        xy=MEDALLIONS[side]
        def uv(vertex):
            p=m.vertices[vertex]
            return xy[0]+1000*p[1]*ROSE_SCALE,xy[1]+(1000*p[2]-centre)*ROSE_SCALE
        for ix in ids:
            r,x=ridges[ix]
            ring=[]
            for a in phase:
                t=max(0.,min(1.,(r-3.08)/13.07))
                spread=max(0.,sin(pi*t))**.90 * (2.58+.38*t)
                arc=abs((a+pi/8.)%(pi/4.)-pi/8.)*r
                petal=smooth((spread-arc+.33)/.78)*(.39+.42*sin(t*pi))
                if not 0.<t<1. or lod==2: petal=0.
                ring.append(m.vertex(point(a,r,sign*(x+petal))))
            for i,p in enumerate(ring):
                # Outer ring follows the direction of increasing angle first.
                loop=[outer[i-1],outer[i],p,ring[i-1]]
                m.face(loop,[uv(v) for v in loop],not side)
            outer=ring
        c=m.vertex((sign*14.2,0.,centre))
        for i,p in enumerate(outer):
            m.face([c,outer[i-1],p],[xy,uv(outer[i-1]),uv(p)],not side)
    return m


def build(variant='Regia', lod=0):
    return [blade(lod),guard(lod),grip(variant,lod),wheel(variant,lod)]


def sockets(variant):
    # Locations are local metres. Blender and Unreal both use +Z on the shaft.
    return {'Grip_R': (0.,0.,0.), 'Grip_L': (0.,0.,REAR*.001 if variant=='Regia' else -.104),
            'Tip': (0.,0.,TIP*.001), 'Guard': (0.,0.,GUARD*.001),
            'Pommel': (0.,0.,HEEL[variant]*.001)}
