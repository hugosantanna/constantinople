"""Nineteen Couches, the dining hall in the First Hill cut.

The banquet room and its use in earlier centuries inform this design. The
18 lateral recesses and axial apse follow a scholarly proposal, compare
J. M. Featherstone, Luxury in the Palace, p. 36. The Atlas gives the
nominal footprint and nine-metre rhythm. Survival to 1150, the timber roof,
the open doors, service hatch, drapery and furnishings are interpretations.
See Docs/EastBanquet.md for the competing plans and dated evidence.
The public approach and the routes around the hall belong to the precinct.
"""
from math import cos, pi, sin, sqrt, tau

import stonework as sw
from mason import Frame

X, Y, LEVEL = -73., 265., .20
BAYS = tuple(range(6, 79, 9))
VIEWS = tuple(y + 4.5 for y in BAYS[:-1])
SERVING = 64.5
WEST_DOOR = SERVING - 9.
STONE = 'Proconnesian'
WALL = 'PalaceDiaper'
TRIM = 'Porphyry'
TIMBER = 'PalaceOak'
GOLD = 'Gilt'
DRAPE = 'PalaceCarmine'
RED = 'RedBrick'
METAL = 'UmberBronze'


def _model(suffix, **kwargs):
    return sw.Piece('FH_Banquet' + suffix, **kwargs)


def _hall(piece):
    return Frame(piece, X, Y, LEVEL)


def _ribbon(p, x, y, z, r, half, m, n=16):
    """Draw a thin flat annulus on a vertical face looking towards -Y."""
    for j in range(n):
        a, b = tau*j/n, tau*(j+1)/n
        p.face(m, [(x+u*cos(v), y, z+u*sin(v))
                   for u, v in ((r-half, a), (r+half, a), (r+half, b), (r-half, b))])


def _rosette(p, x, y, z, r, leaf, ridge):
    # Eight folded stone leaves. The centre is slightly proud of the rim
    # so small plaques catch a glint at the same time as the door handles.
    def at(a, d, depth=0.):
        return (x+r*d*cos(a), y-r*depth, z+r*d*sin(a))
    _ribbon(p, x, y, z, .903*r, .058*r, ridge, 24)
    for i in range(8):
        a = i*tau/8+pi/8
        loop = [at(a,.013), at(a-.286,.553), at(a,.807), at(a+.286,.553)]
        for v, w in zip(loop, loop[1:]+loop[:1]):
            p.face(leaf, [v, w, at(a, .516, .086)])
        p.face(ridge, [at(a-.095,.511,.07), at(a,.802,.004),
                       at(a+.095,.511,.07), at(a,.141,.035)])


def _seal(p, z):
    # A bird roundel centred in the gable. Keep a margin inside its UV disk.
    for j in range(40):
        uv = [(0., 0.)] + [(cos(i*tau/40), sin(i*tau/40)) for i in (j, j+1)]
        p.face('PalaceEagle', [(x, -.018, z+u) for x, u in uv],
               uv=[(.5+.498*x, .5-.498*u) for x, u in uv])
    _ribbon(p, 0., -.025, z, 1.029, .039, GOLD, 40)
    p.arch(TRIM, 0, -.032, z, 1.064, .101, .104, n=40, span=360)


def _frame(p, x, y, low, spring, radius, rise, width=.23, ornate=False):
    """Outer face at y, room beyond it. Preserve daylight through the head."""
    p.arch(TRIM, x, y-.041, spring, radius, .16, width, n=16, rise=rise)
    p.voussoirs(STONE, x, y-.111, spring, radius+.018, .093, width-.03,
                n=15 if ornate else 9, accent='Giallo', every=3,
                rise=rise+.018, gap=.014)
    if ornate:
        p.arch(GOLD, x, y-.152, spring, radius+.018, .044, .044, n=24, rise=rise+.018)
    for sign in (-1, 1):
        u = x+sign*(radius+.5*width)
        p.box(STONE, u, y-.062, low, width, .209, spring-low, .022, chip=.75)
        p.box('Giallo', u, y-.087, spring-.131, width+.092, .26, .148, .015)


def _bars(p, x, y, low, spring, r, rise, n):
    # The gap at the middle of each screen is intentional. Vertical rods
    # terminate in the masonry, including those under a segmental fanlight.
    for i in range(n):
        k = (2*i+1)/n-1.
        u = x+k*r
        h = spring+rise*sqrt(1.-k*k)
        p.box(METAL, u, y, low-.021, .043, .054, h-low+.046)
    for z in (low+.175, spring-.141):
        p.box(METAL, x, y-.024, z, 2*r+.038, .079, .058)
    for j in range(4):
        u = x+(j-1.5)*r*.5
        p.profile(GOLD, [(u-.067, spring-.12), (u, spring-.227),
                         (u+.067, spring-.12), (u, spring-.022)], y-.07, .025)


def _hanging(p, x, y, top, width, length, side):
    """Corded silk pulled toward the jamb, with a separate gold hem."""
    def edge(s, t):
        pull = sin(pi*t)**2
        u = x+side*width*(s*(1.-.57*pull)+.58*pull)
        v = y-.04*t-.124*(1.-.36*pull)*cos(5*pi*s)-.033*sin(pi*t)
        return u, v, top-length*t-.135*t*cos(pi*s)-.045*t*cos(5*pi*s)
    for j in range(7):
        for i in range(15):
            t = [j/7, (j+1)/7]
            coords = [(i/15, t[0]), ((i+1)/15, t[0]),
                      ((i+1)/15, t[1]), (i/15, t[1])]
            p.face('PalaceBraid' if j in (0, 6) else DRAPE,
                   [edge(s, v) for s, v in coords],
                   uv=[(s*1.5, v*3.) for s, v in coords])
    p.box(GOLD, x+side*width*.8, y-.103, top-length*.51, width*.54, .243, .084)
    p.rod(GOLD, (x+side*width*.6, y-.18, top-length*.49),
          (x+side*width*.51, y-.26, top-length*.67), .02, n=6, end=2.5)


def _column(p, x, y, h):
    p.box(STONE, x, y, .005, .647, .625, .285, .027, chip=.84)
    p.lathe('Verde', x, y, .276, [(0, .264), (.15, .246), (.23, .214),
                                 (h-.85, .18), (h-.78, .247)], n=14)
    p.drum(GOLD, x, y, h-.533, .251, .073, n=14)
    p.drum(STONE, x, y, h-.47, .244, .336, n=8, top=.342, smooth=False)
    p.box(STONE, x, y, h-.148, .696, .659, .148, .018)


def _door(wall):
    # The two old silver-faced leaves are swung inward on the jambs.
    for s in (-1, 1):
        p = wall.sub(s*2.205, 1.229, a=-s*95.7).sub(-2.225*s, -.894)
        x = 1.116*s
        p.box(TIMBER, x, .894, .024, 2.233, .206, 2.838, .023, grain=3)
        for u in (x-.96, x+.96):
            p.box('PalaceSilver', u, .77, .05, .146, .114, 2.798, .014)
        for z in (.146, 1.182, 2.596):
            p.box('PalaceSilver', x, .785, z, 2.18, .092, .143, .014)
        for z, h in ((.741, .706), (1.951, 1.06)):
            p.box(TIMBER, x, .737, z-h/2, 1.568, .132, h, .061, c=.79)
            p.box('PalaceSilver', x, .677, z-h/2+.068, 1.421, .034, h-.136)
            p.profile(TRIM, [(x-.41, z), (x, z-.212), (x+.41, z),
                             (x, z+.212)], .654, .036)
            _rosette(p, x, .628, z, .192, STONE, GOLD)
        u = .445*s
        p.rod(GOLD, (u, .786, 1.404), (u, .58, 1.404), .066)
        p.arch(METAL, u, .589, 1.258, .122, .053, .031, n=18, span=360)
        for z in (.25, 1.172, 2.59):
            wall.drum(METAL, 2.205*s, 1.215, z-.099, .104, .241, n=10)
            p.box(METAL, 1.554*s, 1.014, z, 1.345, .055, .104)
            for k in (1., 1.57, 2.137):
                p.rod(GOLD, (k*s, 1.031, z+.05), (k*s, 1.068, z+.05), .026, n=6)
    wall.box('PalaceSilver', 0, .881, 2.884, 4.652, .38, .161, .023)
    _bars(wall, 0, .927, 3.023, 4.16, 2.22, 2.11, 18)


def _lantern(p):
    p.rod(METAL, (0, 0, 3.82), (0, 0, 2.90), .026, n=7)
    for z in (2.449, 2.872):
        p.drum(METAL, 0, 0, z, .19, .059, n=8)
    p.drum('OilInAmber', 0, 0, 2.503, .145, .375, n=8, smooth=False)
    for i in range(6):
        a = i*tau/6
        p.box(METAL, .159*cos(a), .159*sin(a), 2.478, .023, .02, .428)
    sw.lamp(p.pt(0, 0, 2.652), 'Oil', 172., 565., 2370.)


def _cross_wall(p, front):
    """Entrance and garden end. Local y is inward from the slab lip."""
    # The upper wall stands over the inner arcade, below a timber tie beam.
    # Allow for the unequal lengths of the hall ends by keeping both
    # windbreaks inside the main envelope.
    for s in (-1, 1):
        p.box(WALL, s*10.866, .865, 0, 7.508, .658, 6.32)
        p.profile(RED, [(s*8.402, 6.303), (s*14.692, 6.303),
                        (s*8.402, 8.24)], .865, .658)
        p.box(STONE, s*10.88, .496, .148, 7.532, .166, .49, .015, chip=.91)
        p.box('Limestone', s*10.88, .477, .63, 7.54, .222, .13)
        for z in (4.291, 4.493, 5.965):
            p.box(STONE, s*10.878, .514, z, 7.54, .119, .111, c=.87)
        # Three blind bays in each wing, a strong dark reveal under the eave.
        for i in range(3):
            u = (9.268 + 2.045*i)*s
            p.box(TRIM, u, .483, 1.164, 1.568, .115, 2.361)
            p.box(STONE, u, .423, 1.293, 1.286, .063, 2.099, .034)
            p.arch(RED, u, .407, 3.458, .771, .322, .19, n=12)
            _rosette(p, u, .377, 2.32, .579, TRIM if i == 1 else 'Verde', 'Giallo')
            for h in (1.535, 3.09):
                p.profile('Verde' if i == 1 else TRIM,
                          [(u-.437, h), (u, h-.126), (u+.437, h), (u, h+.126)],
                          .384, .023)
        p.box(RED, s*3.16, .868, 0, 1.886, .676, 6.802)
        p.box(STONE, s*5.6, .846, -.025, 3.023, .683, .619)
        p.spandrel(RED, s*5.6, .868, 3.48, 1.512, .676, 6.802,
                   n=20, rise=1.72)
        _frame(p, s*5.6, .53, .544, 3.48, 1.512, 1.72, .268, True)
        _bars(p, s*5.6, .79, .579, 3.48, 1.51, 1.72, 10)
        p.slab(STONE, s*5.6, .741, .617, 3.683, .998, .139, .023, chip=.88)
        p.box(WALL, s*8.102, .868, 6.306, 2.019, .676, .496)
        for x in (2.915, 3.588, 7.636):
            _column(p, s*x, .406, 3.802)
        p.box(STONE, s*3.251, .368, 3.802, 1.306, .67, .134, .026)
        p.box(RED, s*7.631, .452, 3.802, .592, .556, 2.27)
        p.box('Giallo', s*7.631, .452, 6.013, .713, .718, .148, .025)
        if front:
            for sign in (-1, 1):
                _hanging(p, s*5.6+sign*.816, 1.61, 3.962, .727, 3.22, sign)
            p.box(TIMBER, s*5.6, 1.536, 3.898, 3.384, .117, .124)
            # The oil cage hangs between the paired capitals and main post.
            p.box(METAL, s*3.264, 1.438, 3.785, .116, 1.17, .106)
            _lantern(p.sub(s*3.264, 1.946))
    if front:
        _door(p)
    else:
        p.box(WALL, 0, .81, 0, 4.442, .561, 4.177)
        p.box(STONE, 0, .449, .115, 4.67, .29, .665, .018)
        p.box(TRIM, 0, .497, 1., 3.49, .09, 2.882)
        for s in (-1, 1):
            _rosette(p, s*.883, .416, 2.43, .754, STONE, 'Giallo')
        for s in (-1, 1):
            _frame(p, s*1.109, .55, .868, 4.055, .921, .773, .204)
    p.spandrel(WALL if front else RED, 0, .869, 4.16, 2.22, .676, 6.802,
               n=24, rise=2.11)
    if not front:
        p.profile(WALL, [(2.226*cos(i*pi/18), 4.16+2.125*sin(i*pi/18))
                         for i in range(19)], .884, .704)
    _frame(p, 0, .522, .061, 4.16, 2.22, 2.11, .361, True)
    p.box(TRIM, 0, .489, 6.713, 18.064, .202, .148)
    p.box(STONE, 0, .535, 6.86, 18.174, .512, .286, .038, chip=.43)
    p.box(WALL, 0, .879, 6.8, 18.194, .712, 1.407)
    # Windows above the lintel are open to the sky on both ends.
    for k in range(-3, 4):
        x, r = 2.5*k, .863
        p.spandrel(WALL, x, .886, 10.125, r, .692, 11.722, n=12)
        _bars(p, x, .818, 8.153, 10.125, r, r, 4)
        p.arch(RED, x, .492, 10.125, r, .261, .222, n=13)
        for s in (-1, 1):
            p.box(STONE, x+s*.97, .489, 8.173, .195, .181, 1.978)
    for i in range(8):
        p.box(WALL, (i-3.5)*2.5, .886, 8.19, .774, .692, 3.532)
    for z, h in ((8.044, .192), (11.32, .129), (11.587, .108)):
        p.box(STONE, 0, .431, z, 18.333, .299, h)
    p.profile(RED, [(-8.983, 11.717), (8.983, 11.717), (0, 15.394)],
              .877, .606)
    _seal(p.sub(y=.57), 13.071)
    p.box(TIMBER, 0, .347, 11.554, 18.573, .349, .294)
    for s in (-1, 1):
        p.beam(STONE, (s*9.331, .5, 11.658), (0, .5, 15.487), .265, .263)


def _recess(p):
    """A conch for a curved couch. +Y points away from the diners."""
    # Reversed profile intentionally shades the inner face of the exedra.
    p.lathe(WALL, 0, 0, 0, [(3.12, 2.579), (-.03, 2.579)], n=12,
            caps=False, span=180)
    for z, h, m in ((.278, .774, TRIM), (1.047, .092, GOLD),
                    (1.139, 1.612, STONE), (2.731, .083, TRIM)):
        p.lathe(m, 0, 0, z, [(h, 2.547), (0, 2.547)], n=12,
                caps=False, span=180, smooth=False)
    for i in range(1, 12):
        t = i*pi/12
        p.sub(2.517*cos(t), 2.517*sin(t), a=15*i-90).box(
            'Giallo' if i%2 else TRIM, 0, 0, 1.126, .055, .056, 1.628)
    p.lathe('Giallo', 0, 0, 0,
            [(3.104+1.89*cos(i*pi/12), 2.59*sin(i*pi/12)) for i in range(7)],
            n=16, caps=False, span=180)
    p.arch(TRIM, 0, -.094, 3.104, 2.57, .47, .224, n=16, rise=1.89)
    for s in (-1, 1):
        p.box(WALL, s*2.67, 1.251, 0, .166, 2.824, 5.472)
        p.box(TRIM, s*2.681, -.109, 0, .237, .448, 3.116)
        p.box(STONE, s*2.681, -.119, 2.87, .404, .54, .226)
    # Curved seat, back roll and round table on turned feet.
    p.lathe(TIMBER, 0, 0, .016, [(0, 2.243), (.358, 2.243),
            (.358, 1.347), (0, 1.347)], n=14, span=180, caps=False)
    p.lathe(DRAPE, 0, 0, .36, [(0, 2.247), (.256, 2.186), (.262, 1.458),
            (.185, 1.321), (.036, 1.324), (-.052, 1.367)],
            n=14, span=180, caps=False)
    p.ring(DRAPE, 0, 0, .744, 2.053, .163, n=14, sides=7, span=180.)
    for s in (-1, 1):
        p.box(TIMBER, s*1.79, -.004, .018, .929, .197, .444, .036)
        p.box('PalaceBraid', s*1.789, -.025, .462, .918, .238, .233, .073)
        p.drum(GOLD, s*2.052, .011, .695, .168, .097, n=9)
    for x, y in ((0, .612), (-.693, -.154), (.693, -.154)):
        p.drum('Verde', x, y, .012, .119, .511, n=8, top=.086)
    p.drum(STONE, 0, .109, .51, .994, .127, n=16, b=.028)
    p.drum(GOLD, 0, .109, .636, .488, .009, n=18)


def _bay(p):
    """One of eighteen outward-facing side bays. The street is at +Y."""
    # The clerestory bears on the wall aligned with the long roof.
    p.spandrel(WALL, 0, 8.72, 3.46, 2.874, .692, 8.526, n=18, rise=2.611)
    p.arch(TRIM, 0, 8.334, 3.46, 2.874, .178, .269, n=18, rise=2.611)
    p.arch(STONE, 0, 8.259, 3.46, 3.099, .147, .173, n=18, rise=2.836)
    for s in (-1, 1):
        p.box(WALL, s*3.282, 8.72, 0, .822, .692, 8.526)
        p.box(STONE, s*3.282, 8.63, 0, .877, .892, .465)
        p.box('Verde', s*3.282, 8.626, .459, .83, .804, 2.719)
        p.box('Giallo', s*3.282, 8.61, 3.121, .988, .952, .327)
        p.box(WALL, s*4.096, 8.72, 3.466, .808, .692, 5.06)
    for x in (-2.578, 0., 2.578):
        p.spandrel(RED, x, 8.72, 10.301, .905, .692, 11.834, n=12)
        p.arch(STONE, x, 9.108, 10.301, .904, .193, .161, n=14)
        for s in (-1, 1):
            p.box(STONE, x+s*.991, 9.095, 8.533, .165, .198, 1.774)
        for k in (-1, 1):
            p.box(TIMBER, x+k*.355, 8.745, 8.502, .067, .148, 2.671)
        p.box(TIMBER, x, 8.75, 10.17, 1.831, .164, .074)
    for s in (-1, 1):
        p.box(RED, s*1.289, 8.72, 8.52, .768, .692, 3.314)
        p.box(RED, s*3.9915, 8.72, 8.52, 1.017, .692, 3.314)
    p.box(STONE, 0, 8.635, 8.421, 9, 1.216, .156)
    p.box(TRIM, 0, 8.621, 11.391, 9, 1.043, .132)
    # A solid outer wall protects the curved recess. Narrow flanking
    # passages admit light right through the open-work guard screens.
    p.box(WALL, 0, 14.241, 0, 7.04, .826, 6.329)
    p.box('Limestone', 0, 14.61, .013, 7.067, .353, .614, .021, chip=.9)
    p.box(STONE, 0, 14.612, .594, 7.073, .419, .131, .018)
    p.box(STONE, 0, 14.652, 5.569, 9., .227, .167)
    p.box(RED, 0, 14.649, 5.807, 9., .177, .184)
    # A brick relieving arch at each exedra. The two masonry orders
    # have independent joints, so the bays read even in raking light.
    p.arch(RED, 0, 14.621, 2.827, 2.386, .332, .398, n=18, rise=2.287)
    p.arch('Limestone', 0, 14.702, 2.827, 2.34, .208, .087, n=18, rise=2.241)
    p.voussoirs('Limestone', 0, 14.779, 2.827, 2.469, .09, .294,
                n=17, accent=RED, every=2, rise=2.37)
    for s in (-1, 1):
        p.box(RED, s*2.568, 14.605, .692, .413, .347, 2.181)
        p.box(STONE, s*2.566, 14.642, 2.672, .69, .449, .155, .012)
        p.box('Limestone', s*1.611, 14.68, .863, 1.184, .097, 1.772, .016,
              chip=.71, offset=True)
    p.box(TRIM, 0, 14.656, .789, 1.754, .132, 2.199)
    p.box(STONE, 0, 14.724, .876, 1.573, .07, 2.004)
    p.profile('Verde', [(-.73, 1.845), (0, .968), (.73, 1.845), (0, 2.734)],
              14.762, .059)
    _rosette(p.sub(y=14.802, a=180), 0, 0, 1.845, .492, STONE, 'Giallo')


def _light(p, hatch=False):
    # Between two exedrae. An unbroken line of sight across the hall.
    p.box(STONE, 0, 14.221, 0, 1.975, .834, .357)
    p.slab(STONE, 0, 14.219, .396, 2.421, 1.155, .179, .018, chip=.86)
    p.spandrel(RED, 0, 14.24, 3.287, .98, .824, 6.329, n=12)
    w = p.sub(y=14.652, a=180)
    _frame(w, 0, 0, .382, 3.287, .98, .98)
    _bars(w, 0, .347, 2.204 if hatch else .393, 3.287, .98, .98, 6)


def _hatch(p):
    # West service hatch. Bread board, nested dishes, linen and a narrow jug
    # suggest a working side of the palace without adding a new shop trigger.
    p.slab(TIMBER, 0, 14.031, .644, 1.936, 1.367, .131, .023, grain=1)
    for x in (-.765, .765):
        p.box(TIMBER, x, 13.56, .008, .133, .124, .549)
    p.box(TIMBER, 0, 14.636, .358, 1.957, .136, .183)
    p.box('PalaceSilver', 0, 14.719, .399, 1.96, .057, .065)
    p.box(TIMBER, 0, 14.39, 2.20, 1.951, .084, 1.111)
    p.box(METAL, 0, 14.481, 2.247, 1.939, .185, .093)
    p.box('MilkCloth', .431, 14.23, .646, .783, .733, .035, .01, c=.925)
    p.box('MilkCloth', .431, 14.724, .284, .778, .028, .391, .009, c=.862)
    p.box(DRAPE, .431, 14.743, .316, .775, .019, .054)
    for i in range(4):
        p.lathe('Giallo', .474, 14.221, .679+i*.048,
                [(0, .113), (.061, .233), (.077, .232), (.076, .21),
                 (.02, .109)], n=17)
    p.lathe(METAL, -.453, 14.208, .644, [(0, .147), (.035, .172),
            (.13, .145), (.287, .244), (.412, .234), (.527, .09),
            (.66, .073), (.72, .117), (.732, .101), (.664, .061)], n=19)
    p.ring(GOLD, -.453, 14.208, 1.346, .108, .016, n=16)
    loop = [(-.393,1.253),(-.277,1.289),(-.192,1.224),(-.166,1.114),(-.23,1.021)]
    for (a,z),(b,h) in zip(loop,loop[1:]):
        p.rod(METAL, (a,14.21,z), (b,14.21,h), .023, n=8)
    p.drum(GOLD, -.453, 14.208, .982, .249, .019, n=19)
    sw.lamp(p.pt(0, 14.1, 1.709), 'Oil', 108., 405., 2260.)


def _foundation(p):
    p.slab('Limestone', 0, 42.5, -.099, 29.812, 84.916, 3.064)
    p.slab('MarbleCut', 0, 42.5, 0, 30., 85., .129, .023, chip=.61, c=.58)
    # The approach is built separately. Joint capping stops above ground.
    for s in (-1, 1):
        for j in range(2):
            p.box(RED, 14.927*s, 42.5, -.279-j*.748, .137, 84.894, .104)
        # Staggered darker blocks under the pier bases mark local repairs.
        for i in range(42):
            width = 1.991 - p.rng.uniform(.014,.035)
            p.box('Limestone', 14.912*s, 1.462+2*i, -.849, .141, width, .578,
                  b=.024, c=p.rng.uniform(.63,.88), chip=.98, offset=True)
        for x in (2.998, 7.327):
            p.slab(TRIM, x*s, 41.681, .011, .324, 80.448, .039)
            p.slab('Giallo', (x+.205)*s, 41.681, .013, .091, 80.448, .039)
    for y in BAYS:
        p.floorpoly('Verde', [(-2.5, y), (0, y-3.4), (2.5, y), (0, y+3.4)],
                    .008, depth=.027)
        p.drum(TRIM, 0, y, .006, 1.481, .006, n=24)
        p.drum(STONE, 0, y, .011, 1.24, .005, n=24)
        p.drum('Giallo', 0, y, .015, .795, .005, n=24)
    # End returns behind the final recesses, and short flanking walls.
    for s in (-1, 1):
        for a, b in ((.527, 2.494), (81.506, 84.48)):
            p.box(WALL, 14.24*s, (a+b)*.5, 0, .823, b-a, 6.328)
        for y in (.488, 84.512):
            p.box('Limestone', 14.5*s, y, 0, .636, .764, 6.255)
            for j in range(10):
                p.box(RED if j%3 == 1 else STONE, 14.49*s, y, j*.592+.033,
                      .741, .83, .442, .017, c=.928, chip=.723, offset=True)
            p.box(STONE, 14.465*s, y, 5.823, .887, .894, .243, .021)
        for a, b in ((.55, 1.5), (82.5, 84.46)):
            p.box(RED, 8.72*s, (a+b)*.5, 0, .68, b-a, 11.834)
        for a, b in ((1.15, 3.21), (80.79, 83.84)):
            p.box(WALL, 11.28*s, (a+b)*.5, 0, .612, b-a, 5.811)
        # The axial exedra sits on a two-step dais.
        p.box(WALL, s*6.04, 79.86, 0, 4.962, .651, 6.457)
    p.spandrel(WALL, 0, 79.86, 4.48, 3.564, .651, 8.461, n=18, rise=2.72)
    p.slab(TRIM, 0, 80.367, .106, 11.984, 7.474, .143)
    p.slab(STONE, 0, 80.621, .231, 11.682, 6.879, .161)


def _tiles(p, side, x0, x1, h0, h1, m):
    # PanCovers runs downslope in V. Retain physical tile scale across the
    # two slopes and fit the timber substructure beneath the pans.
    x0, x1 = side*x0, side*x1
    points = [(x0, -.512, h0), (x1, -.512, h1), (x1, 85.512, h1),
              (x0, 85.512, h0)]
    if side < 0:
        points.reverse()
    length = sqrt((x1-x0)**2+(h1-h0)**2)
    p.face(m, points, uv=[(y/4.2, 0. if x == x0 else length/4.2) for x, y, z in points])
    p.profile(TIMBER, [(x0, h0-.018), (x0, h0-.195),
                       (x1, h1-.195), (x1, h1-.018)], 42.5, 86.012)
    p.box(TIMBER, x1-.103*side, 42.5, h1-.366, .205, 86.012, .333, grain=2)
    p.box('GreenCopper', x1, 42.5, h1-.193, .066, 86.071, .226)
    for y in (-.44, 85.44):
        p.beam(m, (x0, y, h0), (x1, y, h1), .237, .162)
    for y in (19.5, 37.5, 55.5, 73.5):
        p.beam('Lead', (x0, y, h0+.012), (x1, y, h1+.012), .173, .066)


def _roof(p):
    for s in (-1, 1):
        _tiles(p, s, 0., 9.58, 15.642, 11.763, 'BurntTiles')
        _tiles(p, s, 8.821, 15.724, 8.318, 6.124, 'PanCovers')
    p.rod('BurntTiles', (0, -.537, 15.634), (0, 85.537, 15.634), .212, n=10)
    for i in range(77):
        y = .47 + 1.11*i
        p.rod('PanCovers', (0, y-.061, 15.634), (0, y+.061, 15.634),
              .237, n=8, c=p.rng.uniform(.73,.95))
    # Tie beams rest on the solid clerestory piers between windows.
    for i, y in enumerate([1.5 + 9*j for j in range(10)]):
        p.box(TIMBER, 0, y, 11.167, 17.62, .329, .534, grain=1)
        p.box(TIMBER, 0, y, 11.46, .28, .356, 3.96, grain=3)
        for s in (-1, 1):
            p.beam(TIMBER, (8.871*s, y, 11.56), (0, y, 15.284), .334, .349)
            p.beam(TIMBER, (.051*s, y, 11.616), (4.35*s, y, 13.451), .263)
            p.beam(TIMBER, (8.433*s, y, 9.222), (6.362*s, y, 11.33), .201)
            p.box(GOLD, 5.546*s, y, 11.144, .153, .372, .567)
            p.beam(TIMBER, (s*14.521, y, 5.141), (s*15.461, y, 6.031), .178, .176)
            p.box(TIMBER, s*15.025, y, 5.862, 1.192, .237, .222)
        if i in (1, 3, 5, 7):
            # A suspended bronze rail with five oil cups, fixed under a tie.
            p.rod(METAL, (0, y, 11.234), (0, y, 5.156), .022, n=6)
            p.box(METAL, 0, y, 4.31, 2.243, .108, .139)
            for s in (-1, 1):
                p.rod(METAL, (0, y, 5.162), (.894*s, y, 4.369), .023, n=6)
            for k in range(-2, 3):
                p.drum('OilInAmber', k*.481, y, 4.063, .094,
                       .279, n=8, top=.159, smooth=False)
                p.drum(GOLD, k*.481, y, 4.266, .156, .041, n=8)
            sw.lamp(p.pt(0, y, 4.177), 'Oil', 347., 925., 2460.)


def build(world):
    """Append the walkable hall to the campaign assembly only."""
    import east_banquet_order as order
    import east_banquet_table as table
    import east_banquet_paving as paving
    parts = [('Bay', _bay), ('Screen', _light), ('Couch', _recess)]
    before = len(sw.chunks)
    lamps = len(sw.lights)
    for name, sculpt in parts:
        piece = _model(name)
        sculpt(Frame(piece))
        piece.save(False)
    shell = _hall(_model('Enclosure'))
    _foundation(shell)
    paving.lay(shell)
    for sign in (-1, 1):
        angle = -90*sign
        for y in BAYS:
            shell.instance('FH_BanquetBay', 0, y, 0, angle)
            shell.instance('FH_BanquetCouch', 11.177*sign, y, 0, angle, limit=118.)
        for y in VIEWS:
            if sign == -1 and y == WEST_DOOR:
                order.service_door(shell.sub(0, y, a=angle))
            elif sign == -1 and y == SERVING:
                _light(shell.sub(0, y, a=angle), hatch=True)
            else:
                shell.instance('FH_BanquetScreen', 0, y, 0, angle)
    shell.instance('FH_BanquetCouch', 0, 80., .231, k=1.378, limit=118.)
    shell.mesh.save()
    ends = _hall(_model('Ends'))
    _cross_wall(ends, True)
    _cross_wall(ends.sub(y=85., a=180.), False)
    ends.mesh.save()
    p = _hall(_model('Tray', df=False))
    _hatch(p.sub(y=SERVING, a=90.))
    p.mesh.save(limit=76.)
    p = _hall(_model('Roof'))
    _roof(p)
    p.mesh.save()
    body = _hall(_model('Body', mode='Proxy'))
    order.build(body)
    table.build(body)
    body.mesh.save()
    referenced = {m for row in sw.chunks[before:]
                  for m in sw.mesh_records[row[0]]['materials']}
    missing = referenced.difference(world['materials'])
    if missing:
        raise ValueError('Banquet hall materials missing '+str(sorted(missing)))
    return dict(door=(X, Y, LEVEL), recesses=2*len(BAYS)+1,
                axial=(X, Y+80., round(LEVEL+.231,3)),
                service=(X-15., Y+SERVING, LEVEL+.644),
                serviceDoor=(X-14.24, Y+WEST_DOOR, LEVEL),
                lights=len(sw.lights)-lamps, actors=len(sw.chunks)-before)
