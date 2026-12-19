"""Original small works for the Grove crypt, facing local −Y by default."""
from math import cos, pi, sin, tau

from mason import plus


STONE = 'GrovePaleStone'
BOND = 'GroveVaultAshlar02'
INLAY = 'GroveGraveInlay01'
COPPER = 'GroveVerdigris'
BLACK = 'GroveSoot'
BARK = 'GroveWrack'
IRON = 'GroveTarnish'
BRASS = 'Bronze'
SIGNS = (-1, 1)


def band(p, x, y, z, length, h=.224, tint=.84):
    """Single row of tesserae over the front of a projecting stone band."""
    ends = (-length*.5, length*.5)
    u = length/.896
    p.face(INLAY, [(x+i, y, k) for i, k in (
        (ends[0], z), (ends[1], z), (ends[1], z+h), (ends[0], z+h))],
        tint, [(0, .25), (u, .25), (u, 0), (0, 0)])


def rondel(p, x, y, z, r, n=8, mat=STONE, raised=BRASS, recess=BLACK):
    """Carved fluted petals with a cabochon boss. y is the support face."""
    f = p.sub(x, y, z, k=r)
    f.arch(mat, 0, -.04, 0, .84, .175, .16, .87, n=n*4, span=360.)
    f.arch(recess, 0, -.031, 0, .014, .104, .86, .62, n=n*4, span=360.)
    for j in range(n):
        a = tau*j/n
        u, v = (cos(a), sin(a)), (-sin(a), cos(a))

        def point(b, c, depth=-.105):
            return b*u[0]+c*v[0], depth, b*u[1]+c*v[1]

        peak = point(.54, 0, -.26)
        edge = [point(.18, 0), point(.49, -1.54/n), point(.81, 0),
                point(.49, 1.54/n)]
        for i, b in enumerate(edge):
            f.face(mat, [edge[i-1], b, peak], (.67, .91, .81, .73)[i])
    f.arch(raised, 0, -.122, 0, .005, .242, .186, .98, n=12, span=360.)


def _chain(p, start, end, radius=.019):
    """Separated alternating vertical links, with catenary-free tension."""
    x, y, z = start
    ex, ey, ez = end
    n = max(2, round((ez-z)/(.088*radius/.019)))
    pitch = (ez-z)/n
    for j in range(n):
        t = (j+.5)/n
        q = p.sub(x+(ex-x)*t, y+(ey-y)*t, z+(ez-z)*t, 90*(j % 2))
        # The two broad vertical faces and both narrow returns remain open.
        # Four concentric ellipses form the smooth hole and a square wire.
        def rim(k, u, v):
            a = tau*k/8.
            return (radius+u)*cos(a), v, (pitch*.646+u)*sin(a)

        w = radius*.218
        corners = ((-w, -w), (w, -w), (w, w), (-w, w))
        for side, b in enumerate(corners):
            a = corners[side-1]
            for i in range(8):
                q.face(IRON, [rim(i, *a), rim(i, *b),
                              rim(i+1, *b), rim(i+1, *a)], .83)


def pendant(p, top, base, size=1.):
    """Three stays and a linked suspension. Return local flame centre."""
    # Mounting staple is sunk into masonry at 'top'.
    f = p.sub(z=base, k=size)
    crown = (top-base)/size
    f.drum(IRON, 0, 0, crown-.041, .092, .115, n=12, top=.074)
    _chain(f, (0, 0, .571), (0, 0, crown-.01))
    f.drum(BRASS, 0, 0, .546, .038, .063, n=10, top=.019)
    f.lathe(COPPER, 0, 0, 0,
            [(0, .026), (.04, .056), (.069, .12), (.121, .174),
             (.125, .195), (.147, .195), (.152, .164), (.077, .06),
             (.07, .016)], n=24, c=.85)
    f.ring(BRASS, 0, 0, .14, .185, .011, n=18, sides=4)
    f.lathe('GroveOilGlass', 0, 0, .091,
            [(0, .091), (.097, .113), (.152, .091), (.171, .094),
             (.173, .081), (.094, .098), (.035, .069)], n=14)
    f.ring(BRASS, 0, 0, .256, .09, .006, n=15, sides=4)
    for j in range(3):
        a = j*tau/3+.34
        x, y = .18*cos(a), .18*sin(a)
        f.rod(BRASS, (x, y, .146), (0, 0, .575), .0075, n=5)
        f.round(BRASS, x, y, .115, .026, height=.077, n=7)
    f.lathe('GroveHoneyWick', 0, 0, .214,
            [(0, .018), (.053, .036), (.111, .017), (.143, 0.)], n=10,
            warp=.12)
    return 0, 0, base+.299*size


def oil_cup(p, lit=True):
    p.lathe('GroveClay', 0, 0, 0,
            [(0, .05), (.029, .083), (.071, .091), (.083, .066),
             (.079, .047), (.049, .041)], n=12)
    p.drum(BLACK, 0, 0, .068, .047, .009, n=10)
    p.rod(IRON, (0, 0, .056), (0, 0, .094), .008, n=5)
    if lit:
        p.lathe('GroveHoneyWick', 0, 0, .089,
                [(0, .012), (.026, .017), (.067, .007), (.081, 0.)], n=8)


def _skull(p):
    """Life-size, incomplete cranium with maxilla, orbits, zygoma and teeth."""
    bone = 'GroveFossil'
    p.lathe(bone, 0, .021, 0,
            [(.012, .035), (.035, .061), (.062, .067), (.104, .081),
             (.133, .078), (.161, .063), (.184, .033), (.191, 0.)],
            n=13, c=.76, warp=.035)
    p.box(bone, 0, -.039, .025, .08, .074, .063, .018, .72)
    for s in SIGNS:
        x = s*.034
        p.rod(bone, (x*1.2, -.064, .047), (s*.067, -.029, .085), .015, .84,
              n=6, end=.67)
        p.round(bone, x*1.32, -.053, .054, .023, height=.037, n=7, c=.78)
        p.rod(bone, (.005*s, -.069, .11), (.059*s, -.053, .119), .014, .83,
              n=7, end=.77)
        p.arch(bone, x, -.067, .096, .023, .021, .006, .78, n=11,
               span=360., rise=.02)
        p.profile(BLACK, [(x+.023*cos(tau*j/11), .096+.021*sin(tau*j/11))
                          for j in range(11)], -.064, .018, .18)
        p.rod(bone, (.006*s, -.065, .085), (.014*s, -.079, .053), .007, .87,
              n=5, end=.77)
        for j in range(4):
            if p.rng.random() > .23:
                p.box(bone, (.004+j*.008)*s, -.079+.0011*j*j,
                      .014+.0016*j, .0076, .013, .017, c=.87)
    p.profile(BLACK, [(-.009, .047), (.009, .047), (0, .073)],
              -.076, .007, .27)


def _long_bone(p, length):
    material = 'GroveFossil'
    p.rod(material, (0, 0, .021), (length*.53, -.008, .029), .014, .75, n=6,
          end=.73)
    p.rod(material, (length*.53-.003, -.008, .029), (length, 0, .022),
          .01, .73, n=6, end=1.39)
    for x in (0., length):
        for s in SIGNS:
            p.round(material, x, s*.01, .001, .017, height=.04,
                    n=6, c=.72)


def _lid(p, broken, c):
    """Solid slabs with real broken edges and a displaced end fragment."""
    if not broken:
        p.box(STONE, 0, 0, 0, 2.24, .947, .144, .029, c, .94, offset=True)
        p.box(STONE, 0, 0, .118, 2.14, .813, .073, .019, c*.93, .69,
              offset=True)
        return
    edge = [(.248, -.462), (.185, -.312), (.293, -.213),
            (.146, -.072), (.223, .063), (.107, .216), (.219, .458)]
    p.floorpoly(STONE, [(-1.105, -.462), *edge, (-1.105, .458)], .147, .147, c)
    if broken != 3:
        q = p.sub(.108, .156 if broken == 1 else -.131, .003,
                  a=3.2 if broken == 1 else -4.8)
        q.floorpoly(STONE, [(1.106, -.462), (1.106, .458), *edge[::-1]],
                    .143, .143, c*.91)
        q.floorpoly(BLACK, [(.38, -.461), (.548, -.366), (.633, -.212),
                           (.553, -.37), (.393, -.461)], .144, .001, .67)
    else:
        # Larger end of the broken lid is absent, leaving the hollow exposed.
        for x, y in ((.956, -.353), (1.022, .31), (.92, -.245)):
            p.sub(x, y, 0, a=31).floorpoly(STONE, [(-.07, -.073), (.108, -.009),
                                                  (-.024, .094)], .078, .078, c)


def cist(p, variant, hero=False):
    """Burial chest on a two-step plinth. Local origin is floor centre."""
    c = .91-.046*(variant % 4)
    p.box(STONE, 0, 0, -.023, 2.48, 1.11, .149, .028, c*.71, .64,
          offset=True)
    p.box(STONE, 0, 0, .114, 2.32, 1., .124, .023, c*.88, .64, offset=True)
    if variant % 4 == 3:
        # Construct the four sides and a recessed bed instead of covering
        # the exposed end with a flat black surface.
        for side in SIGNS:
            p.box(STONE, 0, .36*side, .218, 2.13, .12, .505, .012,
                  c, .721, offset=True)
            p.box(STONE, .992*side, 0, .218, .137, .619, .505, .011,
                  c*.849, .754, offset=True)
            p.box(STONE, 0, .398*side, .689, 2.237, .15, .096,
                  .014, c*.92, .751, offset=True)
            p.box(STONE, 1.028*side, 0, .689, .181, .652, .096,
                  .011, c*.789, .863, offset=True)
        p.box(BLACK, 0, 0, .23, 1.862, .641, .267, c=.594)
        _skull(p.sub(.719, .018, .497, a=-22.))
        _long_bone(p.sub(.184, -.179, .497, a=3), .421)
        _long_bone(p.sub(.347, .162, .497, a=16), .272)
        for i in range(6):
            q = p.sub(.497-.037*i, .027, .502, a=90.)
            q.arch('GroveFossil', 0, 0, 0, .112+.004*i, .014,
                   .009, .739, n=9, rise=.114, start=0.,
                   span=146. if i == 4 else 180.)
    else:
        p.box(STONE, 0, 0, .218, 2.13, .84, .505, .022, c, .76, offset=True)
        p.box(STONE, 0, 0, .689, 2.237, .946, .086, .017, c*.92, .91,
              offset=True)
        p.box(BLACK, 0, 0, .766, 2.183, .909, .023, c=.53)
    _lid(p.sub(z=.78), variant % 4, c)
    for s in SIGNS:
        q = p.sub(.641*s)
        q.box(BLACK, 0, -.421, .282, .689, .025, .351, c=.67)
        if variant % 2:
            band(q, 0, -.436, .31, .625, h=.295, tint=.87)
        else:
            vine_slab(q.sub(0, -.434, .462, k=.218), birds=False)
        for z in (.264, .626):
            q.box(STONE, 0, -.449, z, .746, .06, .035, .008, c*.91)
        for x in (-.353, .353):
            q.box(STONE, x, -.449, .292, .038, .06, .346, .009, c*.92)
    rondel(p, 0, -.426, .45, .21, n=8 if variant % 2 else 6,
           raised=COPPER if variant % 3 else BRASS)
    if variant % 2:
        fracture(p, -.751, -.476, .764, .072, .007)
        fracture(p, .816, -.476, .737, .028, .005)
    if variant % 3 == 1 or hero:
        _skull(p.sub(-.646, -.117, .929, a=18))
        _long_bone(p.sub(-.453, -.262, .93, a=12), .36)
        _long_bone(p.sub(-.405, .318, .93, a=-22), .413)
    if hero:
        oil_cup(p.sub(.736, -.116, .93))
        oil_cup(p.sub(.843, .115, .93), False)
    if variant % 3 == 2:
        _skull(p.sub(-.936, -.727, -.003, a=-29))
        _long_bone(p.sub(-.809, -.821, .003, a=4), .387)
        _long_bone(p.sub(-.751, -.718, .004, a=13), .283)


def roots(p, base, length, spread, radius=.026, count=5):
    """Split roots against a −Y wall. Taper sub-branches into cracks."""
    rng = p.rng
    for j in range(count):
        x, y, z = base
        h = length*rng.uniform(.43, 1.)
        lateral = spread*(j/(count-1)-.5)*2.
        current = (x, y, z)
        r = radius*rng.uniform(.66, 1.23)
        for i in range(1, 10):
            t = i/9.
            nextpt = (x+lateral*t + .073*sin(t*11+j)*t,
                      y-.077*sin(t*pi)-rng.uniform(0., .047),
                      z-h*t+.047*sin(t*tau*1.7+j))
            w = r*(1.-.084*(i-1))
            p.rod(BARK, current, nextpt, w, c=.79, n=6, end=.92)
            if i in (3, 6):
                q = plus(nextpt, (rng.uniform(-.151, .151), -.048, -.15*h))
                q2 = plus(q, (rng.uniform(-.167, .167), .044, -.128*h))
                p.rod(BARK, nextpt, q, w*.57, c=.73, n=5, end=.72)
                p.rod(BARK, q, q2, w*.41, c=.68, n=4, end=.19)
            current = nextpt


def ivy(p, x, y, z, height, sweep, stalks=4):
    """Ivy trails on projecting stone with folded blades, not flat cutouts."""
    rng = p.rng
    for j in range(stalks):
        h = height*rng.uniform(.63, 1.)
        cur = (x, y, z)
        offset = sweep*(j/(stalks-1)-.5)
        count = max(5, int(h/.092))
        for i in range(count):
            t = (i+1)/count
            a = (x + .107*sin(t*8.+j)+offset*t, y-.07*t,
                 z-h*t+.094*sin(t*6.+j)*t)
            p.rod(BARK, cur, a, .012*(1.-.66*t), c=.68, n=4)
            cur = a
            s = -1 if (i+j) % 2 else 1
            f = p.sub(*a, a=rng.uniform(-49., 49.),
                      k=rng.uniform(.076, .143)*(1.-.4*t))
            # Two bent wings join along a pale midrib.
            spine = [(0., .0, .0), (.48*s, -.54, -.36), (.81*s, -.76, -1.42)]
            c = rng.choice(((182, 215, 179, 255), (206, 237, 154, 255),
                            (189, 226, 209, 255), (119, 144, 108, 255)))
            for side in SIGNS:
                tab = (.32*s+.46*side, -.36, -.21+.21*side*s)
                tip = (.68*s+.59*side, -.54, -.68+.17*side*s)
                f.face('Ivy', [spine[0], tab, spine[1]], c)
                f.face('Ivy', [spine[1], tab, tip, spine[2]], c)


def _relief_bird(p, s):
    """Inward-facing bird in a shallow carved field. All profiles are original."""
    def cut(points, depth, c, mat=STONE):
        p.profile(mat, [(s*x, z) for x, z in points], -.4*depth, depth, c)

    cut([(.416, .139), (.524, .269), (.586, .29), (.656, .283),
         (.702, .246), (.737, .144), (.868, .169), (.982, .116),
         (1.163, .196), (1.051, .047), (1.12, .081), (1.013, -.021),
         (.845, -.098), (.698, -.091), (.602, -.02), (.557, .104),
         (.542, .172)], .089, .746)
    cut([(.665, .129), (.844, .144), (1.034, .061), (.893, .036),
         (.962, .018), (.846, -.027), (.661, .025)], .126, .933)
    cut([(.583, .23), (.612, .252), (.64, .229), (.613, .207)],
        .11, .52, BLACK)
    for x in (.713, .843):
        cut([(x-.014, -.052), (x+.014, -.052), (x+.01, -.176),
             (x-.084, -.193), (x-.077, -.165), (x-.015, -.145)], .068, .759)
    for j in range(3):
        for i in range(3-j):
            p.round(STONE, s*(.389+i*.061+j*.031), -.052, .059-j*.067, .036,
                    n=6, c=.723+.095*((i+j) % 2))
    cut([(.344, .267), (.491, .37), (.632, .363), (.458, .295),
         (.438, .107), (.404, .11), (.401, .249)], .07, .81)


def vine_slab(p, birds=True):
    """Shoots rise from the base of a stepped, flared funerary cross."""
    for i in range(3):
        p.box(STONE, 0, -.037, -.819+.087*i, .793-.19*i, .108,
              .091, .014, .792+.041*i)
    p.profile(STONE, [(-.144, -.561), (-.081, .106), (-.456, .055),
                      (-.456, .301), (-.081, .267), (-.126, .712),
                      (.126, .712), (.081, .267), (.456, .301),
                      (.456, .055), (.081, .106), (.144, -.561)],
              -.052, .127, .827)
    p.profile(COPPER, [(0., .061), (.129, .181), (0., .306), (-.128, .181)],
              -.117, .042, .902)
    for s in SIGNS:
        # Fluted leaves are cut into the marble, above a field of darker lime.
        path = [(.156, -.51), (.321, -.346), (.481, -.279), (.671, -.211),
                (.865, -.211), (1.016, -.309), (1.055, -.452), (.966, -.551),
                (.816, -.537), (.747, -.451)]
        left, right = [], []
        for i, (x, z) in enumerate(path):
            u, v = path[min(i+1, len(path)-1)]
            a, b = path[max(i-1, 0)]
            dx, dz = (u-a)*.106, (v-b)*.106
            left.append(((x+dz)*s, z-dx))
            right.append(((x-dz)*s, z+dx))
        p.profile(STONE, left+right[::-1], -.026, .079, .756)
        for x, z, a, b in ((.31, -.363, -.026, .318), (.54, -.269, .14, -.284),
                           (.826, -.43, .104, .123), (.899, -.542, .272, -.08)):
            p.profile(STONE, [(x*s, z), ((x+a*.54+b*.27)*s, z+b*.54-a*.27),
                              ((x+a)*s, z+b), ((x+a*.54-b*.27)*s, z+b*.54+a*.27)],
                      -.04, .093, .875)
        if birds:
            _relief_bird(p, s)


def fracture(p, x, y, z, height, width=.011):
    """Narrow tapered stone fissure. Project onto the actual front face."""
    rng = p.rng
    direction = rng.choice((-1., 1.))
    for j in range(7):
        dx = rng.uniform(-.066, .081)*height + .061*height*direction
        dz = -height/7.
        x1, z1 = x+dx, z+dz
        p.face(BLACK, [(x-width, y, z), (x1-width*.83, y, z1),
                       (x1+width*.83, y, z1), (x+width, y, z)],
               rng.uniform(.29, .614))
        if j in (1, 4):
            p.face(BLACK, [(x-width, y, z), (x-.151*height*direction, y, z+dz*1.27),
                           (x+width, y, z)], .481)
        x, z, width = x1, z1, width*.815
