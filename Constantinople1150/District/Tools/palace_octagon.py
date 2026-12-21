"""Open Octagon at the western end of the Daphne study.

The position and seven-metre circumradius follow GreatPalace/atlas.py,
not a surveyed foundation. The Book of Ceremonies describes changes of
dress in the Octagon and passage into the Augusteus. The open architecture,
roof, furniture and continued use around 1150 are interpretive (grade D).
The precinct owns the level walking platform. All offsets here are metres.
"""
from math import cos, pi, sin, tan, tau

import stonework as sw
from mason import Frame

CENTRE = (-50., 357., .20)
ANGLE = pi/8
C, T = cos(ANGLE), tan(ANGLE)
RIM = 7.*C                      # distance from centre to each atlas edge
LINE = RIM - .423               # shaft axes
HALF = LINE*T
SPRING, RISE, SPAN = 3.33, 1.444, 2.116
DOORS = (0, 4, 6)               # north, south, west
VIEWS = (1, 2)                  # Augusteus and return court
SCREENS = (3, 5, 7)
IVORY = 'Proconnesian'
HONEY = 'Giallo'
VEIN = 'Cipollino'
DARK = 'Verde'
GOLD = 'FadedFireGold'
COPPER = 'ImperialCopper'
WOOD = 'PalaceOak'
BRASS = 'UmberBronze'
BLOCK = 'Collision'


def _piece(name, **kw):
    return sw.Piece('FH_Octagon'+name, **kw)


def _edge(p, i):
    """Local positive Y always points into the octagon."""
    return p.sub(a=45*i).sub(y=-LINE)


def _mould(p, m, inner, outer, low, high, c=1.):
    """Continuous mitres through all eight corners, dimensions to flats."""
    sec = [(low, inner), (low, outer), (high, outer),
           (high, inner), (low, inner)]
    p.lathe(m, 0, 0, 0, [(z, r/C) for z, r in sec],
            n=8, c=c, smooth=False, caps=False, a=22.5)


def _shaft(p):
    p.drum(DARK, 0, 0, -.014, .442, .219, n=8, smooth=False, b=.022, a=22.5)
    p.lathe(IVORY, 0, 0, .186, [(0, .366), (.061, .376), (.077, .322),
                                (.157, .28), (.207, .31), (.244, .245)], n=14)
    p.lathe(VEIN, 0, 0, .426, [(0, .257), (.074, .263), (.109, .237),
                               (1.255, .229), (2.218, .196), (2.268, .246)], n=16)
    p.drum(GOLD, 0, 0, 2.679, .254, .078, n=14)
    p.drum(IVORY, 0, 0, 2.742, .232, .407, top=.39, n=8, smooth=False, a=22.5)
    # Each leaf folds outward from the flaring face of the capital.
    for j in range(8):
        q = p.sub(a=j*45)
        leaf = [(0, -.229, 2.752), (.119, -.317, 2.984),
                (0, -.409, 3.141), (-.119, -.317, 2.984)]
        for a, b in zip(leaf, leaf[1:]+leaf[:1]):
            q.face(HONEY, [a, b, (0, -.39, 2.992)])
    p.drum(GOLD, 0, 0, 3.131, .398, .055, n=8, smooth=False, a=22.5)
    p.drum(IVORY, 0, 0, 3.177, .467, .154, n=8, b=.02, smooth=False, a=22.5)


def _order(p):
    """One arch and its clockwise shaft. Both springers bear on the capital."""
    _shaft(p.sub(x=HALF))
    p.drum(VEIN, HALF, 0, SPRING-.01, .393, 5.106-SPRING,
           n=8, a=22.5, smooth=False)
    p.spandrel(IVORY, 0, 0, SPRING, SPAN+.206, .414, 5.128, n=24, rise=RISE+.206)
    p.arch(DARK, 0, 0, SPRING, SPAN, .518, .23, n=24, rise=RISE)
    # Alternating ivory and warm yellow stones exposed on both sides.
    def point(a, d, y):
        return (cos(a)*(SPAN+d), y, SPRING+sin(a)*(RISE+d))
    for j in range(24):
        a, b = pi*j/24+.003, pi*(j+1)/24-.003
        for y in (-.265, .265):
            pts = [point(a, .033, y), point(a, .19, y),
                   point(b, .19, y), point(b, .033, y)]
            p.face(HONEY if j%3 == 1 else IVORY, pts if y<0 else pts[::-1])
    p.arch(GOLD, 0, 0, SPRING-.006, SPAN-.012, .535, .033, n=24, rise=RISE-.012)
    # A split keystone picks up the diagonal of the pierced screens.
    crown = SPRING+RISE
    for s in (-1, 1):
        p.profile(HONEY, [(-.082, crown+.024), (.082, crown+.024),
                          (.164, 5.096), (-.164, 5.096)], s*.251, .062)
        p.profile(DARK, [(0, crown+.051), (.077, crown+.146),
                         (0, crown+.26), (-.077, crown+.146)], s*.28, .037)
    p.mesh.save(False)


def _seat(p):
    """A low pluteum and a stone seat. Exposed side looks onto the gardens."""
    p.box(DARK, 0, 0, 0, 4.57, .347, .131, .014)
    p.box(IVORY, 0, 0, .119, 4.604, .253, .686)
    for x in (-1.489, 0, 1.489):
        p.box(VEIN, x, -.119, .183, 1.368, .073, .557, .016)
        p.profile(DARK, [(x-.545, .467), (x, .229),
                         (x+.545, .467), (x, .707)], -.154, .035)
        p.profile(HONEY, [(x-.372, .467), (x, .308),
                          (x+.372, .467), (x, .626)], -.171, .028)
    p.box(HONEY, 0, 0, .781, 4.622, .379, .124, .02, chip=.8)
    for x in (-1.657, 0, 1.657):
        p.box(VEIN, x, .446, 0, .231, .551, .403, .017, chip=.6)
    p.box(IVORY, 0, .433, .372, 4.073, .624, .121, .018, chip=.67)
    p.mesh.save(False)


def _lattice(p):
    """Pierced octagons and small diamond lights. The gaps are real."""
    pitch, low = .554, 1.002
    for z in (.946, 3.272):
        p.box(WOOD, 0, 0, z-.058, 4.61, .16, .12, .01, grain=1)
    for x in (-2.241, 0, 2.241):
        p.box(WOOD, x, 0, .996, .094, .157, 2.247, .009, grain=3)
    # Adjacent cells share a mitre. Only the diagonal edges of the outside
    # octagon need a return, the four axis-aligned edges abut the next cell.
    for i in range(8):
        for j in range(4):
            x, z = pitch*(i-3.5), low+pitch*(j+.5)
            for t in range(8):
                a, b = ANGLE*(2*t-1), ANGLE*(2*t+1)
                def vertex(angle, radius, depth):
                    return (x+radius*cos(angle)/C, depth, z+radius*sin(angle)/C)
                quad = [(a, .241), (a, pitch*.5), (b, pitch*.5), (b, .241)]
                l = [vertex(u, r, -.042) for u, r in quad]
                h = [vertex(u, r, .042) for u, r in quad]
                p.face(WOOD, l)
                p.face(WOOD, h[::-1])
                p.face(BRASS, [l[3], h[3], h[0], l[0]])
                if t%2 or (t==0 and i==7) or (t==4 and i==0):
                    p.face(WOOD, [l[1], h[1], h[2], l[2]])
    for i in range(-3, 4):
        for j in (1, 2, 3):
            if (i+j)%2:
                x, z = i*pitch, low+j*pitch
                p.profile(GOLD, [(x-.183, z), (x, z-.183),
                                 (x+.183, z), (x, z+.183)], 0, .117)
    # The fan rises from a small pierced crown rather than a solid panel.
    p.arch(WOOD, 0, 0, SPRING, .556, .122, .097, n=16, rise=.445)
    for j in range(1, 16):
        a = j*pi/16
        p.beam(GOLD if j%2 else WOOD,
               (.621*cos(a), 0, SPRING+.511*sin(a)),
               (SPAN*cos(a), 0, SPRING+RISE*sin(a)), .041, .068)
    p.mesh.save(False)

def _curtains(p):
    """Green silk pulled to the shafts keeps both eastern sightlines open."""
    p.rod(BRASS, (-2.342, .188, 3.2), (2.342, .188, 3.2), .042, n=8)
    for s in (-1, 1):
        p.box(GOLD, s*2.302, .134, 3.146, .105, .251, .111, .013)
        def fold(u, v):
            t, tail = min(1., v/.571), max(0., (v-.571)/.429)
            pinch = .5-.5*cos(t*pi)
            span = 1.162-.899*pinch + (.385+.055*s)*tail**.49
            twist = sin(6*pi*u+.348*sin(5*v))+.197*sin(12*pi*u)
            x = s*(2.226-span*u+.032*sin(v*8.)*u)
            y = .208+(.086-.042*pinch+.061*tail)*twist+.078*v
            z = 3.204-2.016*v-.031*v*twist+.171*tail*u-.197*u*sin(t*pi)
            return (x, y, z)
        rows = (0., .049, .166, .288, .413, .51, .571, .646, .787, .921, .971, 1.)
        for j, (v, w) in enumerate(zip(rows, rows[1:])):
            for k in range(16):
                a, b = k/16, (k+1)/16
                uv = [(a, v), (b, v), (b, w), (a, w)]
                if s>0:
                    uv.reverse()
                m = 'PalaceBraid' if j in (0, 9) else 'Turquoise'
                p.face(m, [fold(u, t) for u, t in uv],
                       uv=[(1.23*u, 2.*t) for u, t in uv])
        p.box(GOLD, s*2.096, .253, 2.019, .344, .178, .086, .029)
        p.rod(GOLD, (s*2., .312, 2.071), (s*1.966, .36, 1.832), .019, n=6)
        p.drum(GOLD, s*1.966, .36, 1.698, .056, .141, n=8, top=.025)
    p.mesh.save(False)


def _vestment(p):
    """A brass-bound clothing chest at the northwest seat, off the route."""
    p = p.sub(-.31, .435, .493)
    p.box(WOOD, 0, 0, 0, 1.387, .539, .425, .023, grain=1)
    p.box(WOOD, 0, 0, .427, 1.421, .567, .119, .029, grain=1)
    for z in (.024, .387, .456):
        p.box(BRASS, 0, .256, z, 1.364, .058, .044)
    for x in (-.62, -.322, .322, .62):
        p.box(BRASS, x, 0, .001, .065, .583, .556, .009)
        for z in (.078, .344, .498):
            p.rod(GOLD, (x, .286, z), (x, .307, z), .018, n=7)
    p.profile(GOLD, [(-.084, .471), (-.084, .324), (0, .266),
                     (.084, .324), (.084, .471)], .299, .026)
    p.rod(BRASS, (0, .307, .391), (0, .347, .391), .026)
    # A folded mantle overruns the lid, folding down over the seat edge.
    line = [(-.245, .597), (.053, .612), (.289, .581), (.35, .552),
            (.369, .456), (.36, .277), (.387, .102), (.392, -.039),
            (.423, -.143), (.429, -.175)]
    def point(t, v):
        y, z = line[v]
        ripple = .033*cos(4*pi*t)+.011*sin(7*pi*t)
        x = -.415+.477*(t-.5)+.039*sin(.68*v)
        return (x, y+ripple*min(1, v/3), z+.54*ripple*(1.-min(1, v/4))-.03*t*v/9)
    for j in range(len(line)-1):
        for k in range(12):
            a, b = k/12, (k+1)/12
            st = [(a, j), (b, j), (b, j+1), (a, j+1)]
            m = 'PalaceBraid' if j==7 or k in (0, 11) else 'Samite2'
            p.face(m, [point(t, v) for t, v in st],
                   uv=[(.81*t+.095, (v-3)/4.86) for t, v in st])
    for k in range(7):
        x, y, z = point((k+.5)/7, 9)
        p.rod(GOLD, (x, y, z+.001), (x, y+.009, z-.062), .007, n=4, end=1.85)


def _lights(p):
    """One eight-cup bronze lamp and one small lamp over the robe chest."""
    p.ring(BRASS, 0, 0, 3.871, .817, .047, n=32, sides=6)
    p.ring(GOLD, 0, 0, 3.899, .578, .026, n=24, sides=5)
    for i in range(8):
        q = p.sub(a=45*i)
        q.box(BRASS, 0, -.468, 3.84, .052, .738, .079)
        q.drum(GOLD, 0, -.815, 3.816, .142, .096, n=10, top=.166)
        q.drum('OilInAmber', 0, -.815, 3.904, .102, .176, n=10, top=.146)
        if i%2:
            q.sub(a=22.5).rod(BRASS, (0, -.813, 3.87), (0, -1.834/C, 7.291),
                              .017, n=6)
    p.lathe(GOLD, 0, 0, 3.586, [(0, 0), (.117, .108), (.192, .067),
                                 (.25, .148), (.343, .128), (.451, 0)], n=10)
    sw.lamp(p.pt(0, 0, 3.887), 'Oil', 464., 837., 2380.)
    q = _edge(p, 7).sub(1.263, .404)
    q.box(BRASS, 0, -.149, 3.228, .066, .538, .073)
    q.rod(BRASS, (0, 0, 3.264), (0, 0, 2.205), .016, n=6)
    for z in (1.98, 2.312):
        q.drum(BRASS, 0, 0, z, .152, .055, n=8)
    q.drum('OilInJade', 0, 0, 2.022, .113, .299, n=8, smooth=False)
    for i in range(4):
        q.sub(a=i*90).box(GOLD, 0, .121, 2.01, .022, .021, .325)
    sw.lamp(q.pt(0, .03, 2.183), 'Oil', 106., 371., 2260.)


def _carpet(p):
    """Opus sectile. The eight petals and mitred bands share all seams."""
    z = .016
    count = 96   # twelve cuts per face
    def rays(i):
        a = i*tau/count
        # Fold the angle onto a face normal to find the exterior polygon.
        edge = 1./cos((a+ANGLE)%(2*ANGLE)-ANGLE)
        end = .601+1.433*(.5+.5*cos(8*a))**.66
        radii = (.263, .411, end, end+.094, 2.26, 2.403, 2.503,
                 2.79, 2.875, 4.805*edge)
        return [(r*cos(a), r*sin(a), z) for r in radii]
    rows = [rays(j) for j in range(count)]
    for j in range(count):
        l, r = rows[j], rows[(j+1)%count]
        p.face(HONEY, [(0,0,z), l[0], r[0]])
        blade = 'RedMarble' if (j+6)//12%2 else DARK
        materials = (DARK, blade, HONEY, IVORY, DARK, HONEY, VEIN, DARK, IVORY)
        for i, m in enumerate(materials):
            p.face(m, [l[i], l[i+1], r[i+1], r[i]], c=.955 if (j//6)%2 else 1.)
    for i in range(8):
        q = p.sub(a=i*45)
        # Join all twelve points of the radial paving to a single straight
        # exterior band. Exact shared endpoints survive the float32 export.
        angle = i*pi/4-pi/2
        centre = (4.847*cos(angle), 4.847*sin(angle), z)
        rim = [(4.892*cos(t)/C, 4.892*sin(t)/C, z)
               for t in (angle-ANGLE, angle+ANGLE)]
        rim += [rows[(i*12+78-j)%count][-1] for j in range(13)]
        for a, b in zip(rim, rim[1:]+rim[:1]):
            p.face(DARK, [centre, a, b])
        for m, a, b in ((VEIN,4.892,5.123),
                        (HONEY,5.123,5.214), (IVORY,5.214,6.212),
                        (DARK,6.212,6.318), (VEIN,6.318,RIM)):
            q.face(m, [(-T*b,-b,z), (T*b,-b,z), (T*a,-a,z), (-T*a,-a,z)])
        q.face(DARK, [(-T*RIM, -RIM, -.012), (T*RIM, -RIM, -.012),
                      (T*RIM, -RIM, z), (-T*RIM, -RIM, z)])

def _cover(p, band):
    """A shallow folded copper and lead roof open below the small lantern."""
    _mould(p, WOOD, 5.752, 6.355, 5.056, 5.582)
    _mould(p, GOLD, 5.697, 6.421, 5.089, 5.142)
    _mould(p, HONEY, 5.628, 6.503, 5.461, 5.548)
    _mould(p, COPPER, 6.54, 6.856, 5.445, 5.67)
    _mould(p, GOLD, 6.702, 6.899, 5.456, 5.493)
    _mould(p, WOOD, 1.628, 1.945, 7.169, 7.569)
    _mould(p, GOLD, 1.576, 1.968, 7.193, 7.244)
    _mould(p, COPPER, 1.599, 1.87, 7.536, 7.637)
    _mould(p, WOOD, 1.588, 2.023, 8.314, 8.427)
    _mould(p, GOLD, 1.543, 2.051, 8.325, 8.369)
    for i in range(8):
        q = p.sub(a=i*45)
        # The laurel strip follows the D–01 finish set when present.
        for y in (-6.362, -5.745):
            h = -y*T
            pts = [(-h,y,5.135), (h,y,5.135), (h,y,5.482), (-h,y,5.482)]
            uv = [(0,1),(4,1),(4,0),(0,0)]
            q.face(band, pts if y<-6 else pts[::-1], uv=uv if y<-6 else uv[::-1])
        for r0, z0, r1, z1 in ((6.872,5.652,1.783,7.514),(2.059,8.446,.097,9.062)):
            def panel(drop):
                return [(-T*r0,-r0,z0-drop), (T*r0,-r0,z0-drop),
                        (T*r1,-r1,z1-drop), (-T*r1,-r1,z1-drop)]
            # Raised standing seams turn the broad metallic planes at the hips.
            q.face('Lead', panel(0.), c=(162,225,239))
            q.face(WOOD, panel(.115)[::-1], c=.87)
            q.face(COPPER, panel(.115)[:2]+panel(0.)[1::-1])
            q.beam(COPPER, (T*r0,-r0,z0+.014), (T*r1,-r1,z1+.014), .094, .106)
            a = r0-.108
            mid = z0+.108*(z1-z0)/(r0-r1)
            q.beam(WOOD, (T*a,-a,mid-.142), (T*r1,-r1,z1-.142), .166, .191)
            if r0>6:
                for k in range(-3, 4):
                    f = k*T/4
                    q.beam(COPPER, (f*r0,-r0,z0+.009), (f*r1,-r1,z1+.009),
                           .031, .039, c=.73)
                for f in (-.5*T, 0., .5*T):
                    q.beam(WOOD, (f*r0,-r0,z0-.116), (f*r1,-r1,z1-.116), .1, .135)
                    q.beam(GOLD, (f*r0,-r0,z0-.188), (f*r1,-r1,z1-.188), .037, .026)
                for fraction in (.256, .518, .799):
                    a, z = r0+(r1-r0)*fraction, z0+(z1-z0)*fraction-.143
                    q.box(WOOD, 0, -a, z-.063, 2*T*a, .139, .147, grain=1)
        # The upper lights are empty between the timber uprights. Thin bronze
        # lozenges throw separate bars of daylight down through the opening.
        u = 1.715*T
        q.box(WOOD, u, -1.715, 7.62, .119, .12, .706)
        for j in (-1, 1):
            x = j*u/2
            # Mitre the four copper legs so no two faces occupy the same plane.
            loop = [(-u*.489,0), (0,-.394), (u*.489,0), (0,.394)]
            for a, b in zip(loop, loop[1:]+loop[:1]):
                shape = [(a,.811),(a,1.),(b,1.),(b,.811)]
                front = [(x+v*f,-1.742,7.974+w*f) for (v,w),f in shape]
                back = [(v,-1.689,w) for v,_,w in front]
                q.face(COPPER, front)
                q.face(COPPER, back[::-1])
                q.face(COPPER, [front[1],back[1],back[2],front[2]])
                q.face(COPPER, [front[3],back[3],back[0],front[0]])
    p.lathe(COPPER, 0, 0, 8.903, [(0,.176), (.185,.17), (.229,.076),
                                     (.306,.085), (.399,0)], n=8)
    p.lathe(GOLD, 0, 0, 9.167, [(0,.068), (.057,.139), (.154,.127),
                                (.231,.043), (.291,0)], n=12)


def _proxy(p):
    """Preserve the walk plane supplied by the precinct and all three doors."""
    for i in range(8):
        q = _edge(p, i)
        shaft = q.sub(x=HALF, a=22.5)
        shaft.box(BLOCK, 0, 0, -.018, .657, .657, .421, omit=(4,))
        shaft.box(BLOCK, 0, 0, .331, .398, .398, 2.684, omit=(4,5))
        shaft.box(BLOCK, 0, 0, 2.891, .647, .647, 2.704, omit=(5,))
        q.spandrel(BLOCK, 0, 0, SPRING, SPAN, .485, 5.512, n=10, rise=RISE)
        if i in DOORS:
            continue
        q.box(BLOCK, 0, .438, .001, 4.074, .628, .49)
        if i in SCREENS:
            q.box(BLOCK, 0, 0, -.004, 4.567, .29, SPRING+.011)
            q.profile(BLOCK, [(SPAN*cos(j*pi/10), SPRING+RISE*sin(j*pi/10))
                              for j in range(11)], 0, .131)
        else:
            q.box(BLOCK, 0, 0, -.006, 4.578, .341, .915)
        if i==7:
            q.box(BLOCK, -.31, .434, .479, 1.427, .573, .582)
    p.lathe(BLOCK, 0, 0, 0, [(5.452,6.853/C), (5.683,6.853/C),
                              (7.506,1.757/C), (7.26,1.669/C), (5.452,6.853/C)],
            n=8, a=22.5, caps=False, smooth=False)
    p.lathe(BLOCK, 0, 0, 0, [(7.213,1.713/C), (8.409,1.713/C),
                              (8.442,2.045/C), (9.093,.171),
                              (8.907,.163), (8.298,1.598/C), (7.213,1.598/C)],
            n=8, a=22.5, caps=False, smooth=False)


def build(world):
    """Register after the precinct's surfaces and before collecting chunks."""
    start, lamps = len(sw.chunks), len(sw.lights)
    for key, sculpt in (('Order',_order), ('Seat',_seat),
                        ('Lattice',_lattice), ('Silk',_curtains)):
        sculpt(Frame(_piece(key, df=key not in ('Silk','Lattice'))))
    room = Frame(_piece('Cover'), *CENTRE)
    for i in range(8):
        q = _edge(room, i)
        q.instance('FH_OctagonOrder')
        if i not in DOORS:
            q.instance('FH_OctagonSeat')
        if i in SCREENS:
            q.instance('FH_OctagonLattice')
        if i in VIEWS:
            q.instance('FH_OctagonSilk', limit=141.)
    band = 'DaphneLaurel' if 'DaphneLaurel' in world['materials'] else 'PalaceBraid'
    _cover(room, band)
    room.mesh.save()
    floor = Frame(_piece('Inlay', cast=False, df=False), *CENTRE)
    _carpet(floor)
    floor.mesh.save()
    furnishings = Frame(_piece('Robes', df=False), *CENTRE)
    _vestment(_edge(furnishings, 7))
    _lights(furnishings)
    furnishings.mesh.save(limit=114.)
    block = Frame(_piece('Body', mode='Proxy'), *CENTRE)
    _proxy(block)
    block.mesh.save()
    required = {m for row in sw.chunks[start:]
                for m in sw.mesh_records[row[0]]['materials']}
    if required.difference(world['materials']):
        raise ValueError('Missing Octagon materials '+str(sorted(required-set(world['materials']))))
    return dict(centre=CENTRE, doors=[_edge(room, i).pt(0,0,0) for i in DOORS],
                views=[_edge(room,i).pt(0,0,1.6) for i in VIEWS],
                screens=len(SCREENS), band=band, actors=len(sw.chunks)-start,
                lights=len(sw.lights)-lamps)
