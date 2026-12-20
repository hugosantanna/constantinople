"""A playable, invented funerary complex for Mangana grove, facing local −Y.

[B] A vaulted hypogeum with four chambers, skull fragments and bones was
documented at the Theodosian harbour and dated to the twelfth century.
See A. Külzer, The Harbour of Theodosius, n. 112 in
https://books.ub.uni-heidelberg.de/propylaeum/catalog/view/911/1531/96875#page=11
[C] The brick and plastered stone and carved sarcophagus fronts have a
much earlier Constantinopolitan comparison in the Silivrikapi hypogeum.
https://digital.libraries.psu.edu/digital/collection/arthist2/id/36740/
[C] For a local tomb chamber with a pitched stone roof see also
https://www.thebyzantinelegacy.com/silivrikapi-hypogeum
[C] Different-city contemporary comparison for the carved tomb panels
with birds, fruit, vine scrolls and a cross in shallow relief.
https://www.mbp.gr/en/exhibit/anaglyfi-plaka-psevdosarkofagou-me-st/
[D] The site, dimensions, roof, plan, lighting, surface patterns, damage,
decoration and grave arrangements here are original designs. The references
are architectural analogies only. No excavation is placed at this location.

All public dimensions are local metres. build() takes the world position
of the centre of the open doorway. The terrain owner cuts out OPENING and
keeps both the collision and render surfaces out of the stairwell.
"""
from math import cos, floor as _int_down, pi, sin, sqrt, tau

from grove_crypt_details import (BARK, BLACK, BOND, BRASS, COPPER, INLAY, IRON,
                                 STONE, band, cist, ivy, oil_cup, pendant,
                                 fracture, rondel, roots, vine_slab)
from grove_crypt_surface import register
from mason import Frame, plus
from stonework import Piece, inspection, lamp, stop


OPENING = (2.20, 1.20, 9.60)  # half width, near Y, far Y
FLOOR = -6.48
_START, _TREAD, _DROP, _COUNT, _REST = 1.50, .307, .18, 18, 1.38
_LANDING = _START + _TREAD*_COUNT
_LOWER = _LANDING + _REST
_END = _LOWER + _TREAD*_COUNT
_BAYS = (18., 25., 32.)
_SIGNS = (-1, 1)


def floor(y):
    """Walkable height on the entry axis. At a step edge return the lower tread."""
    def count(start):
        return min(_COUNT, max(0, _int_down((y-start)/_TREAD+1.e-8)+1))
    return round(-_DROP*(count(_START)+count(_LOWER)), 6)


LOOPS = tuple(
    tuple((x, y, FLOOR) for x, y in (
        (0., 18.), (7.*s, 18.), (7.*s, 25.), (7.*s, 32.),
        (0., 32.), (0., 25.), (0., 18.)))
    for s in _SIGNS
)
SPAWNS = tuple(
    (s*x, y, FLOOR, yaw if s == 1 else (180-yaw) % 360)
    for s in _SIGNS
    for x, y, yaw in ((4., 18., 180.), (7., 20., 270.), (7., 24., 90.),
                      (7., 29.9, 270.), (3.7, 32., 180.), (1.14, 25., 270.))
)


def _routes(origin):
    for night in (False, True):
        points = []

        def mark(label, x, y, pitch, yaw):
            z = floor(y)
            points.append(stop(label, x+origin[0], y+origin[1], z+origin[2],
                               pitch, yaw, wait=1.32 if not points else .94,
                               warp=not points, night=night))

        mark('Threshold', 0., -.76, -7, 90)
        mark('UpperFlight', 0., .92, -28, 90)
        mark('Landing', 0., 7.68, -20, 90)
        mark('LowerFlight', 0., 14.83, 3, 90)
        mark('Crossing', 0., 18., 13, 90)
        s = -1 if night else 1
        mark('Aisle', 7.*s, 18., -4, 0 if s == 1 else 180)
        mark('Recess', 7.*s, 25., -7, 0 if s == 1 else 180)
        mark('Screen', 7.*s, 32., 8, 90)
        mark('SouthBay', 0., 32., -4, 90)
        mark('Opposite', -7.*s, 32., -7, 180 if s == 1 else 0)
        mark('Return', -7.*s, 25., -5, 180 if s == 1 else 0)
        mark('NorthBay', -7.*s, 18., 7, 270)
        mark('CrossingBack', 0., 18., -4, 90)
        mark('InnerHall', 0., 25., 16, 90)
        mark('Tomb', 0., 32., 2, 90)
        mark('Vaults', 0., 25., 17, 270)
        mark('Foot', 0., 14.72, 18, 270)
        mark('Rest', 0., 7.69, 26, 270)
        mark('Daylight', 0., .81, 1, 270)
        mark('Exit', 0., -.76, 2, 270)
        inspection('CryptNight' if night else 'CryptWalk', points)


def _hanging(p, origin, top, base, lumens, radius, size=1., temp=2300):
    # Oil lamps are always on inside unlit structures. The renderer handles
    # flicker, falloff and time-of-day scaling. Point radii are centimetres.
    pos = p.pt(*pendant(p, top, base, size))
    lamp(plus(origin, pos), 'Oil', lumens, radius, temp)


def _stairs(shell, trim, blockers, origin):
    width, near, far = OPENING

    def run(y, end, z, index):
        d = end-y
        y0 = (y+end)/2.
        # Smooth collision edges are kept independent from worn bevels.
        blockers.slab('Collision', 0, y0, z, 2*width, d, .27)
        shell.slab(STONE, 0, y0, z-.022, 2*width, d, .245, c=.55)
        # Two broad stone flags with irregular alternating butt joints.
        join = .367*(-1)**index + .173*sin(index*12.43)
        for a, b in ((-2.109, join), (join, 2.109)):
            trim.slab(STONE, (a+b)/2, y0, z, b-a-.004, d-.002,
                      .203, .013, c=trim.rng.uniform(.70, .92),
                      chip=.95, offset=True)
        if index > 0 and d < .35:
            trim.box(BLACK, 0, y+.072, z-.0019, 3.87, .013, .003,
                     c=.43)

    run(near, _START, 0, 0)
    for j, y in enumerate((_START, _LOWER)):
        for i in range(_COUNT):
            t = y+i*_TREAD
            run(t, t+_TREAD, floor(t+.01), i+j*_COUNT+1)
    run(_LANDING, _LOWER, floor(_LANDING), 40)
    run(_END, 14.505, FLOOR, 41)
    for side in _SIGNS:
        # Retaining walls close the open edges of the terrain. The uncovered
        # stair head is bounded by substantial balustrades at surface level.
        shell.box(BOND, side*2.26, (near+far)*.5, FLOOR-.29, .36,
                  far-near, .814-FLOOR+.29, c=.85)
        shell.box(BOND, side*2.26, (far+14.52)*.5, FLOOR-.29, .36,
                  14.52-far, -1.455-FLOOR+.29, c=.77)
        blockers.box('Collision', side*2.26, (near+far)*.5, FLOOR-.32,
                     .36, far-near, .932-FLOOR+.32)
        blockers.box('Collision', side*2.26, (far+14.52)*.5, FLOOR-.32,
                     .36, 14.52-far, -1.455-FLOOR+.32)
        for i in range(9):
            trim.box(STONE, 2.26*side, near+.46+.92*i, .79, .468, .914,
                     .142, .022, trim.rng.uniform(.76, .88), .67,
                     offset=True)
        for y in (1.45, 5.07, 8.91):
            trim.box(STONE, 2.26*side, y, .006, .502, .473, .98, .024, .87,
                     .54)
            trim.box(STONE, 2.26*side, y, .947, .557, .543, .121, .023, .91)
            trim.drum(COPPER, 2.26*side, y, 1.066, .091, .052,
                      n=10, top=.068)
            trim.round(BRASS, 2.26*side, y, 1.102, .052, .083, n=8)
        # Inclined masonry curb and a raised bronze hand rail. At the broad
        # landing the rail follows the level bench exactly.
        edge = ((_START, 0), (_LANDING, -3.24), (_LOWER, -3.24), (_END, FLOOR))
        for i, ((a, lo), (b, hi)) in enumerate(zip(edge, edge[1:])):
            for h, w, mat in ((.117, .203, STONE), (.959, .046, COPPER)):
                u = side*(2.042 if mat == STONE else 1.936)
                trim.beam(mat, (u, a, lo+h), (u, b, hi+h), w, c=.76,
                          square=(mat == STONE))
            for j in range(5 if i != 1 else 1):
                t = j/5.
                y = a+(b-a)*t
                z = lo+(hi-lo)*t+.936
                trim.rod(COPPER, (2.09*side, y, z-.088),
                         (1.936*side, y, z+.01), .022, .82, n=6)
        # Low recesses interrupt both walls. The arched plaque is part of
        # the wall finish and remains entirely outside the 3.5 m clear run.
        for y in ((3.14, 10.98) if side < 0 else (6.09, 13.01)):
            h = floor(y)+1.32
            f = trim.sub(2.078*side, y, h, a=-90*side)
            f.arch(STONE, 0, -.031, 0, .401, .079, .092, .76, n=12, span=360)
            rondel(f, 0, -.004, 0, .328, n=6, raised=COPPER)

    # A shallow barrel begins behind the terrain cut. Its lowest clear
    # point is more than 2.2 m above the first occupied tread beneath it.
    a, b = 9.48, 14.52
    for p, m in ((shell, BOND), (blockers, 'Collision')):
        p.spandrel(m, 0, (a+b)*.5, -1.455, 2.115, b-a, -.511,
                   n=24, c=.78, rise=.761)
    for y in (9.58, 11.97, 14.34):
        trim.voussoirs(STONE, 0, y, -1.455, 2.005, .206, .147, n=23, c=.74,
                        rise=.677)
        for side in _SIGNS:
            start = floor(y)-.17
            trim.box(STONE, 2.051*side, y, start, .123, .213, -1.45-start,
                     .011, .69)
    for x, y, z, lumens in ((1.624, 4.13, .358, 58.),
                             (-1.61, 7.69, -1.15, 101.),
                             (1.56, 12.58, -3.101, 132.)):
        s = 1 if x > 0 else -1
        trim.beam(IRON, (2.099*s, y, z+.75), (x-.04*s, y, z+.75),
                  .052, c=.77)
        trim.rod(IRON, (2.08*s, y, z+.498), (x, y, z+.751), .017, n=6)
        _hanging(trim.sub(x, y), origin, z+.75, z, lumens, 423, size=.734)
    roots(trim.sub(2.08, 8.93, a=-90), (0., 0., .84), 2.38, .83, .025, 5)
    ivy(trim.sub(-2.05, 4.21, a=90), 0, -.041, .93, 1.7, 1.6, 5)


def _groin(p, material):
    """Intersection of two cylindrical intradoses over a square of side 7 m.

    Each sector spans from a wall arch back to the two diagonal seams.
    All four sectors share the exact same sampled diagonal. Metric arc UVs
    keep the brick courses continuous around the curving barrel.
    """
    spring, r, rise = 2.34, 3.50, 3.10
    n = 32 if material != 'Collision' else 16
    for orientation in range(0, 360, 90):
        q = p.sub(a=orientation)
        for j in range(n):
            pts, uv, normals = [], [], []
            for k, edge in ((j, False), (j, True), (j+1, True), (j+1, False)):
                a = pi*(k/n-.5)
                x, z = r*sin(a), spring+rise*cos(a)
                y = r if edge else abs(x)
                if not edge and (k == 0 or k == n):
                    continue
                pts.append((x, y, z))
                uv.append((a*3.33/2.88, y/2.88))
                nx, nz = -sin(a)/r, -cos(a)/rise
                l = sqrt(nx*nx+nz*nz)
                normals.append((nx/l, 0, nz/l))
            q.face(material, pts, c=.76, uv=uv, normal=normals)


def _archway(shell, detail, blocker, r, spring, rise, opening=3.5, top=5.57,
             d=.69, carved=False):
    """A diaphragm pierced by a single usable opening, facing local −Y."""
    for p, m in ((shell, BOND), (blocker, 'Collision')):
        p.spandrel(m, 0, 0, spring, r, d, top, n=24, rise=rise, c=.79)
        for s in _SIGNS:
            p.box(m, s*(r+opening)*.5, 0, -.064,
                  opening-r, d, top+.064, c=.78)
    detail.arch(BLACK, 0, 0, spring, r-.035, d+.05, .255, .63,
                n=30, rise=rise-.035)
    detail.voussoirs(STONE, 0, 0, spring, r-.067, d+.108, .226, n=21,
                      accent='GroveQuoin', every=3, c=.775, rise=rise-.051)
    if carved:
        detail.arch(STONE, 0, 0, spring, r+.174, d+.141, .057, .87, n=30,
                    rise=rise+.194)
    for s in _SIGNS:
        x = (r+.046)*s
        detail.box(STONE, x, 0, 0, .221, d+.109, spring, .013, .64)
        detail.box(STONE, x, 0, spring-.125, .32, d+.225, .124, .014, .86)
        detail.box(STONE, x, 0, 0, .341, d+.222, .218, .023, .83)
        if carved:
            for normal in _SIGNS:
                f = detail.sub((r+.6)*s, d*.5*normal, 1.687,
                               180 if normal > 0 else 0)
                rondel(f, 0, -.006, 0, .243, raised=COPPER)


def _pier(trim, proxy):
    # A squat chamfered impost spreads the line of the four groins.
    proxy.box('Collision', 0, 0, 0, 1.17, 1.17, 3.05)
    trim.box(STONE, 0, 0, -.039, 1.277, 1.277, .217, .027, .71, .88)
    trim.box(STONE, 0, 0, .16, 1.165, 1.165, .109, .015, .79)
    trim.box(BOND, 0, 0, .257, 1.009, 1.009, 2.294, .035, .77, .56)
    # Engaged shafts distinguish each support where it merges with the
    # coursed wall. Their collars sit directly beneath the impost.
    for x in (-.477, .477):
        for y in (-.477, .477):
            trim.lathe(STONE, x, y, .256,
                       [(0., .137), (.071, .137), (.116, .112),
                        (.145, .119), (.177, .098), (1.767, .089),
                        (1.803, .108), (1.839, .111), (1.91, .136),
                        (1.958, .136)], n=10, c=.727)
    for a in range(0, 360, 90):
        q = trim.sub(a=a)
        band(q, 0, -.507, 1.82, .955)
        q.box(STONE, 0, -.516, 1.789, .991, .057, .045, .008, .779)
        q.box(STONE, 0, -.517, 2.045, .991, .053, .041, .008, .769)
    for h, r, w in ((2.18, 1.085, .129), (2.303, 1.192, .103),
                    (2.388, 1.297, .116), (2.50, 1.334, .224)):
        trim.box(STONE, 0, 0, h, r, r, w, .016, .77, .62)
    # Haunches at each corner continue into the barrel above the impost.
    trim.box(BOND, 0, 0, 2.696, 1.081, 1.081, 1.31, .022, .61)


def _tomb(p, proxy, variant, hero=False):
    cist(p, variant, hero)
    proxy.box('Collision', 0, 0, 0, 2.47, 1.12, .211)
    if variant % 4 == 3:
        # The opening is narrower than the gameplay capsule in one axis.
        proxy.box('Collision', 0, 0, .185, 2.261, .948, .6)
        proxy.box('Collision', -.435, 0, .785, 1.34, .924, .142)
    else:
        proxy.box('Collision', 0, 0, .185, 2.261, .948, .754)


def _arcosolium(p, trim, proxy, variant):
    """A full-depth barrel recess in the outer side wall."""
    r, h = 1.57, 1.513
    for q, m in ((p, BOND), (proxy, 'Collision')):
        for s in _SIGNS:
            q.box(m, (3.5+r)*.5*s, .348, -.042, 3.5-r, .709, 5.713,
                  c=.79)
            q.box(m, (r+.209)*s, .884, -.051, .42, 1.71, h+.062, c=.563)
        q.spandrel(m, 0, .346, h, r, .701, 5.67, n=24, c=.787)
        q.arch(m, 0, 1.04, h, r, 1.538, .28, .594, n=24)
        q.box(m, 0, 1.751, -.041, 3.81, .427, 3.451, c=.51)
        q.slab(m, 0, .77, 0., 3.174, 1.573, .246, c=.724)
    trim.arch(BLACK, 0, -.009, h, r-.034, .078, .28, .7, n=24)
    trim.voussoirs(STONE, 0, -.065, h, r-.044, .178, .237, n=19,
                    accent='GroveQuoin', every=4, c=.85)
    trim.arch(STONE, 0, -.07, h, r+.221, .163, .062, .67, n=24)
    for s in _SIGNS:
        trim.box(STONE, s*(r+.067), -.07, 0, .218, .16, h, .019, .81)
        trim.box(STONE, s*(r+.067), -.096, h-.138, .309, .202, .143,
                 .019, .849)
        trim.box(STONE, s*(r+.067), -.028, 0, .335, .31, .27, .025, .81)
    if variant % 3 == 1:
        vine_slab(trim.sub(0., 1.533, 1.901, k=.772), birds=False)
    elif variant % 3 == 0:
        rondel(trim, 0, 1.533, 1.92, .529, 6+variant % 3, raised=COPPER)
    else:
        roots(trim, (.384, 1.53, 2.928), 1.874, .672, .024, 4)
        fracture(trim, -.227, 1.535, 2.794, 1.437, .018)
    _tomb(trim.sub(0, .624), proxy.sub(0, .624), variant)
    for s in _SIGNS:
        trim.box(STONE, s*2.453, -.014, -.048, 1.457, .196, .25,
                 .023, .66)
    if variant % 2:
        roots(trim, (-.79 if variant == 3 else .841, -.062, 3.861),
              2.413, .762, .03)


def _pavement(p, trim, proxy):
    p.slab('GroveWetFlags', 0, 25., 0., 21.085, 21.033, .308, c=.965)
    proxy.slab('Collision', 0, 25., 0., 21.085, 21.033, .308)
    for side in _SIGNS:
        for x, w, mat, z in ((1.73, .053, STONE, .008),
                             (1.873, .224, INLAY, .011),
                             (2.016, .053, STONE, .008)):
            u = .25 if mat == INLAY else w/.896
            a, b = x*side-w*.5, x*side+w*.5
            trim.face(mat, [(a, 14.58, z), (b, 14.58, z), (b, 35.45, z),
                            (a, 35.45, z)], .733,
                      [(0, 0), (0, u), (23.29, u), (23.29, 0)])
    # A fractured compass rose in laid stone, absent triangles expose flags.
    for i, n in enumerate((12, 16, 12)):
        f = trim.sub(0, _BAYS[i], .009, a=15*i, k=1. if i == 1 else .772)
        for r, t, mat in ((.273, .068, STONE), (1.297, .089, STONE),
                          (1.396, .131, INLAY)):
            for j in range(n):
                if (13*j+5*i) % 23 == 0:
                    continue
                a, b = tau*(j+.012)/n, tau*(j+.987)/n
                for k in range(3):
                    u, v = a+(b-a)*k/3., a+(b-a)*(k+1)/3.
                    f.face(mat, [(r*cos(u), r*sin(u), 0),
                                 ((r+t)*cos(u), (r+t)*sin(u), 0),
                                 ((r+t)*cos(v), (r+t)*sin(v), 0),
                                 (r*cos(v), r*sin(v), 0)], .791)
        for j in range(n):
            if (11*j+3*i) % 31 == 0:
                continue
            q = f.sub(a=j*360./n)
            m = STONE if j % 2 else INLAY
            q.face(m, [(.357, 0, 0), (.718, -.129, 0),
                       (1.248, 0., 0), (.718, .129, 0)], .871)
    # The west aisle is damp. Follow the flagstone UVs right to the edge
    # of each thin wet patch so the appearance changes without a fake seam.
    rng = trim.rng
    for x, y, w, h in ((-7.64, 24.46, 1.337, .719),
                       (-8.47, 25.957, .621, .312),
                       (-6.74, 23.021, .492, .234),
                       (-8.831, 26.629, .24, .182),
                       (-5.653, 29.774, .715, .511)):
        n = 29
        boundary = []
        for j in range(n):
            a = tau*j/n
            r = (.921+.185*cos(3*a)+.076*sin(5*a))*rng.uniform(.807, 1.13)
            boundary.append((x+w*r*cos(a), y+h*r*sin(a), .006))
        for i, point in enumerate(boundary):
            trim.face('GroveRainPool', [(x, y, .006), boundary[i-1], point], .942)
    for j in range(245):
        s = rng.choice(_SIGNS)
        if j % 3:
            x, y = rng.uniform(9.24, 10.34)*s, rng.uniform(14.77, 35.08)
        else:
            x, y = rng.uniform(2.08, 9.81)*s, rng.choice((14.93, 35.01))
            y += rng.uniform(-.24, .219)
        r = rng.uniform(.029, .108)
        q = trim.sub(x, y, -.006, a=rng.uniform(-180, 180), k=r)
        q.floorpoly(STONE if j % 4 else 'GroveQuoin',
                    [(-.82, -.63), (.752, -.44), (1., .17), (.11, .682),
                     (-.72, .279)], rng.uniform(.27, .813), .846,
                    rng.uniform(.371, .723))


def _screen(p, trim, proxy):
    """High transenna cut through the wall, above a raised bench."""
    for q, mat in ((p, BOND), (proxy, 'Collision')):
        q.box(mat, 0, 0, -.045, 7., .69, 1.266, c=.791)
        for s in _SIGNS:
            q.box(mat, 2.49*s, 0, 1.221, 2.02, .69, 4.442, c=.785)
        q.spandrel(mat, 0, 0, 2.247, 1.48, .69, 5.663, rise=1.38, c=.77)
    proxy.box('Collision', 0, 0, 1.18, 3.052, .123, 2.49)
    for a in (0, 180):
        q, block = trim.sub(a=a), proxy.sub(a=a)
        q.voussoirs(STONE, 0, -.381, 2.247, 1.459, .154, .225,
                     n=17, c=.806, rise=1.353)
        q.box(STONE, 0, -.421, .973, 3.718, .344, .225, .027, .828)
        band(q, 0, -.597, .993, 3.586, .178)
        q.box(STONE, 0, -.643, -.027, 3.689, .602, .523, .043, .756)
        block.box('Collision', 0, -.643, -.027, 3.689, .602, .523)
        for s in _SIGNS:
            q.box(STONE, s*1.578, -.378, 1.179, .23, .201, 1.071,
                  .016, .87)
    for j in range(-7, 8):
        x = j*.197
        top = 2.247+1.38*sqrt(1.-(x/1.48)**2)
        trim.rod(IRON, (x, 0, 1.151), (x, 0, top+.071), .023, .771, n=7)
        if j in (-6, -3, 0, 3, 6):
            trim.drum(BRASS, x, 0, 2.16, .047, .107, n=8)
    for h in (1.417, 2.219, 2.835):
        u = 1.52 if h < 2.247 else 1.378
        trim.box(IRON, 0, -.021, h, 2*u, .058, .051, c=.79)


def _burial_halls(shell, trim, blockers, origin):
    p, f, b = [q.sub(z=FLOOR) for q in (shell, trim, blockers)]
    _pavement(p, f, b)
    for x in (-7., 0., 7.):
        for y in _BAYS:
            _groin(p.sub(x, y), BOND)
            _groin(b.sub(x, y), 'Collision')
    # Top cover makes the vaults entirely light-tight even on the surface
    # side of a thin terrain shell.
    p.slab(BOND, 0, 25., 5.763, 21.66, 21.686, .197, c=.74)
    for q, material in ((p, BOND), (b, 'Collision')):
        q.box(material, 0, 35.791, -.077, 21.648, .649, 5.803, c=.781)
        for s in _SIGNS:
            q.box(material, 7.0*s, 14.174, -.067, 7.18, .709, 5.816,
                  c=.81)
    _archway(p.sub(y=14.264), f.sub(y=14.264), b.sub(y=14.264), 2.06,
             2.243, 1.948, d=.607)
    for s in _SIGNS:
        for i, y in enumerate(_BAYS):
            args = (s*10.5, y, 0, -90*s)
            _arcosolium(p.sub(*args), f.sub(*args), b.sub(*args),
                         i+1+(3 if s == 1 else 0))
        args = (s*3.5, 25., 0, -90*s)
        _screen(p.sub(*args), f.sub(*args), b.sub(*args))
        q = f.sub(s*3.5, 25., 0, 90*s)
        if s < 0:
            roots(q, (-1.65, -.401, 3.949), 2.759, .872, .041, 6)
            roots(q, (-1.26, -.473, 2.811), 1.346, .47, .027, 4)
        else:
            for i, x in enumerate((-1.213, -.908, .635, 1.245)):
                oil_cup(q.sub(x, -.475, 1.197), lit=i in (1, 3))
            lamp(plus(origin, q.pt(.737, -.89, 1.445)), 'Oil', 27., 247, 2070)
        for y in (21.5, 28.5):
            _pier(f.sub(s*3.5, y), b.sub(s*3.5, y))
            q = (s*7., y)
            _archway(p.sub(*q), f.sub(*q), b.sub(*q), 1.889, 2.063, 1.464)
        for y in (18., 32.):
            q = f.sub(s*3.5, y, a=90)
            q.arch(STONE, 0, 0, 2.34, 3.385, .341, .174, .686, n=32,
                   rise=2.979)
            q.arch('GroveQuoin', 0, 0, 2.34, 3.353, .078, .051, .65, n=32,
                   rise=2.947)
        for y in (14.66, 35.32):
            _pier(f.sub(3.5*s, y), b.sub(3.5*s, y))
        # Staggered wall tombs leave both seven-metre transverse aisles free.
        for y, a, v in ((15.464, 180., 6), (34.619, 0., 3)):
            point = (7.22*s, y, 0., a+4.82*s)
            _tomb(f.sub(*point), b.sub(*point), v+(s+1)//2)
        for y, a in ((14.533, 180), (35.46, 0)):
            q = f.sub(7.*s, y, 0, a)
            q.voussoirs(STONE, 0, -.038, 1.808, 1.891, .169, .271, n=21,
                         accent='GroveQuoin', every=3, c=.675)
            if s == 1 and y < 16.:
                rondel(q, 0, -.02, 2.354, .715, n=8, raised=COPPER)
            elif s == -1 and y > 33.:
                vine_slab(q.sub(z=2.19, k=.878), birds=False)
            else:
                roots(q, (.819*s, -.02, 3.867), 2.177, .98, .034, 6)
                fracture(q, .038, -.022, 3.672, 2.231, .016)
            for side in _SIGNS:
                q.box(STONE, 1.981*side, -.076, 0, .22, .201, 1.822,
                      .023, .741)
    _archway(p.sub(y=21.5), f.sub(y=21.5), b.sub(y=21.5),
             2.182, 2.13, 1.839, carved=True)
    f.voussoirs(STONE, 0, 28.5, 2.34, 3.359, .409, .191,
                 n=25, accent='GroveQuoin', every=5, c=.793, rise=2.963)
    # A distinct focal surface facing the stair axis at the far chamber.
    q = f.sub(0, 35.462)
    q.box(BLACK, 0, -.061, .105, 4.719, .145, 1.69, .016, .719)
    q.arch(INLAY, 0, -.062, 1.794, .021, .069, 2.297, .737, n=42)
    q.arch(BLACK, 0, -.095, 1.794, .024, .065, 1.826, .89, n=40)
    q.arch(STONE, 0, -.112, 1.794, 1.797, .088, .079, .768, n=40)
    q.voussoirs(STONE, 0, -.124, 1.794, 2.318, .276, .258,
                 n=27, c=.857, accent='GroveQuoin', every=4)
    for side in _SIGNS:
        q.box(STONE, side*2.441, -.117, 0., .258, .288, 1.797,
              .031, .78, .73)
        q.box(STONE, side*2.441, -.101, 1.626, .401, .399, .172,
              .021, .85)
        q.box(STONE, side*2.441, -.104, 0, .417, .387, .275, .029, .742)
        fracture(q, 2.41*side, -.264, 1.42, .654, .013)
    band(q, 0, -.136, 1.302, 4.591)
    vine_slab(q.sub(0., -.127, 2.463, k=1.115))
    _tomb(f.sub(0, 34.348), b.sub(0, 34.348), 1, hero=True)
    for x, y, a, size in ((-8.07, 35.37, 0, 2.91), (8.48, 14.628, 180, 2.26),
                           (-3.114, 25.88, 90, 2.32), (2.51, 35.363, 0, 2.78),
                           (-1.857, 21.149, 0, 1.19)):
        roots(f.sub(x, y, a=a), (0, -.043, 4.20), size, .802, .037, 6)
    # Keep combustion points close to their local bay. Large unshadowed
    # lights would otherwise leak into the graveyard through the soil.
    for x, y, base, power, reach in (
        (-1.63, 17.08, 2.601, 155., 514), (1.35, 24.84, 2.541, 138., 501),
        (-1.71, 32.38, 2.498, 133., 503), (-7.96, 18.81, 2.48, 136., 512),
        (8.104, 17.58, 2.36, 122., 498), (8.08, 31.84, 2.42, 133., 505),
        (-7.56, 32.24, 2.38, 131., 488),
    ):
        dx = abs(x-round(x/7.)*7.)
        dy = min(abs(y-y0) for y0 in _BAYS)
        ceiling = 2.34+3.10*sqrt(1.-(min(dx, dy)/3.5)**2)
        _hanging(f.sub(x, y), origin, ceiling+.028, base, power, reach)
    for s in _SIGNS:
        # Reflected light from the high screened openings and small lamps
        # provides restrained cool separation between the warmer aisles.
        lamp(plus(origin, f.pt(s*6.983, 25., 2.87)), 'Oil', 129., 504, 10300)
        lamp(plus(origin, f.pt(s*1.317, 33.418, 1.519)), 'Oil', 25., 336,
             2180 if s == 1 else 9070)


def _door(f, s):
    """Heavy doors folded outward against the facade, with forged strapwork."""
    q = f.sub(2.039*s, -.504, a=-6*s)
    w = 1.977
    for j in range(8):
        x = (j+.5)*w/8.
        q.box(BARK, s*x, 0, .024, w/8.-.005, .105, 2.122, .009,
              q.rng.uniform(.69, .93), .68, grain=3, offset=True)
    for x in (.074, w-.074):
        q.box(BARK, x*s, -.052, .036, .148, .078, 2.098, .012,
              .884, grain=3)
    for z in (.145, .813, 1.697, 2.008):
        q.box(IRON, w*.5*s, -.093, z, w+.018, .022, .104, .005, .875)
        q.drum(BRASS, 0., -.015, z-.027, .042, .164, n=9)
        for i in range(7):
            q.round(BRASS, (.089+(w-.179)*i/6)*s, -.105, z+.033,
                    .017, n=7, c=.833)
    q.box(COPPER, (w-.247)*s, -.091, .933, .262, .05, .339, .012, .79)
    rondel(q, (w-.247)*s, -.127, 1.132, .123, n=8)
    q.arch(BRASS, (w-.247)*s, -.201, 1.027, .111, .029, .02, .93, n=18,
           span=360.)
    q.rod(BRASS, ((w-.247)*s, -.088, 1.141), ((w-.247)*s, -.212, 1.141),
          .024, .86, n=7)
    for x in (.345, 1.469):
        q.profile(COPPER, [((x-.119)*s, 1.471), (x*s, 1.373),
                           ((x+.119)*s, 1.471), (x*s, 1.568)], -.067, .044, .896)
    rondel(q, .908*s, -.057, 1.47, .17, n=8, mat=COPPER, raised=BRASS)


def _window(shell, trim, blocker):
    """A real open aperture and a pierced diagonal grille in a thick wall."""
    # Width 3.04 m. Each of three units meets the next on a solid pier.
    for p, m in ((shell, BOND), (blocker, 'Collision')):
        p.box(m, 0, 0, -.165, 3.04, .614, 1.851, c=.868)
        for s in _SIGNS:
            p.box(m, s*1.005, 0, 1.686, 1.03, .614, 2.221, c=.867)
        p.spandrel(m, 0, 0, 2.751, .49, .614, 3.907, n=15, c=.863)
    blocker.box('Collision', 0, 0, 1.676, 1.062, .077, 1.634)
    trim.box(STONE, 0, 0, 1.573, 1.426, .813, .146, .026, .849, .58)
    for a in (0, 180):
        q = trim.sub(a=a)
        q.voussoirs(STONE, 0, -.301, 2.751, .466, .127, .148, n=13,
                     accent='GroveQuoin', every=3, c=.857)
        for s in _SIGNS:
            q.box(STONE, .532*s, -.312, 1.674, .138, .108, 1.073,
                  .013, .807)
            q.box(STONE, .532*s, -.31, 2.653, .195, .184, .112, .012, .91)
    for y, s in ((-.014, -1), (.014, 1)):
        for j in range(-2, 5):
            intercept = 2.25+j*.321
            a = max(-.517, 1.665-intercept)
            b = min(.517, 2.762-intercept)
            if a < b:
                trim.beam(COPPER, (s*a, y, a+intercept), (s*b, y, b+intercept),
                          .031, c=.791)
    trim.box(IRON, 0, 0, 2.728, 1.141, .103, .054, c=.88)
    for i in range(1, 8):
        trim.rod(COPPER, (0, 0, 2.741),
                 (.51*cos(i*pi/8), 0, 2.741+.51*sin(i*pi/8)), .016,
                 c=.848, n=6)


def _stone_roof(p, f, b):
    ridge, pitch = 5.645, .422
    for side in _SIGNS:
        def slope(xa, xb, lift, thick):
            return [(s*side, ridge+lift+t-s*pitch)
                    for s, t in ((xa, 0.), (xb, 0.), (xb, thick), (xa, thick))]

        p.profile(BARK, slope(0., 4.54, -.14, .176), 4.88, 11.34, .893)
        b.profile('Collision', slope(0., 4.63, -.14, .276), 4.88, 11.346)
        for i in range(8):
            # Vary both the widths and the heights of individual flags.
            y = -.797
            while y < 10.61:
                d = min(f.rng.uniform(.486, .856), 10.637-y)
                if d <= .021:
                    break
                xa, xb = i*.579, i*.579+.576
                f.profile(STONE, slope(xa, xb, .017, f.rng.uniform(.105, .137)),
                          y+d*.5, d-.004, f.rng.uniform(.514, .768))
                y += d
        f.box(BARK, side*4.378, 4.886, 3.592, .16, 11.279, .161,
              .014, .86, grain=2)
        for j in range(16):
            y = -.426+j*.706
            f.beam(BARK, (side*3.62, y, 3.819), (side*4.484, y, 3.555),
                   .133, .169, c=.71)
        for y in (-.717, 10.548):
            f.beam(STONE, (0, y, 5.554), (side*4.578, y, 3.628), .179,
                   .143, c=.826)
    for j in range(17):
        f.profile(STONE, [(-.236, 5.649), (.236, 5.649), (.219, 5.781),
                          (0, 5.89), (-.219, 5.781)], -.444+j*.668, .662,
                  f.rng.uniform(.67, .84))


def _entry(shell, trim, blockers, origin):
    # Surround the terrain interruption with flagging. The uncovered approach
    # remains owned by the terrain mesh and never receives a second floor.
    for p, mat in ((shell, STONE), (blockers, 'Collision')):
        p.slab(mat, 0, .259, .021, 7.73, 1.882, .219, c=.822)
        for s in _SIGNS:
            p.slab(mat, s*3.102, 5.393, .021, 1.804, 8.386, .219, c=.713)
        p.box('Collision' if mat == 'Collision' else BOND,
              0, 9.682, -.579, 8.08, .659, 4.478, c=.833)
        for y in (0., 9.682):
            p.profile('Collision' if mat == 'Collision' else BOND,
                      [(-4.065, 3.772), (4.065, 3.772), (0, 5.556)],
                      y, .653, .846)
    _archway(shell, trim, blockers, 2.079, 2.283, 1.364,
             opening=4.04, top=3.894, d=.678)
    for s in _SIGNS:
        for y in (1.819, 4.859, 7.899):
            args = (3.73*s, y, 0., 90*s)
            _window(shell.sub(*args), trim.sub(*args), blockers.sub(*args))
        _door(trim, s)
        # Isolated collision for open doors keeps the threshold unobstructed.
        blockers.sub(2.039*s, -.504, a=-6*s).box('Collision', .986*s, -.034,
                                                  .018, 1.975, .185, 2.147)
        for y in (-.014, 9.671):
            trim.box(STONE, 3.91*s, y, -.056, .493, .817, .462, .039, .723)
            for j in range(9):
                trim.box(STONE, 3.988*s, y, .393+j*.347,
                         .275 if j % 2 else .331, .724 if j % 2 else .831,
                         .339, .019, trim.rng.uniform(.632, .831), .74,
                         offset=True)
            trim.box(STONE, 3.916*s, y, 3.499, .487, .908, .155, .02, .785)
        for z, depth, thick in ((.083, .832, .268), (3.431, .759, .119),
                                 (3.557, .814, .18)):
            trim.box(STONE, 3.729*s, 4.847, z, depth, 9.736, thick, .018,
                     .78)
        for y in (2.714, 6.941):
            ivy(trim.sub(s*4.073, y, 0, 90*s), 0., -.044, 3.641,
                1.846 if y > 3. else 2.71, 2.387, 7)

    # A rectangular timber lintel and radial transenna fit below the arch.
    trim.box(BARK, 0, -.062, 2.161, 4.317, .487, .148, .014, .881, grain=1)
    blockers.box('Collision', 0, -.064, 2.161, 4.31, .47, 1.606)
    for i in range(1, 14):
        a = pi*i/14
        trim.rod(COPPER, (0, -.066, 2.293),
                 (2.105*cos(a), -.066, 2.283+1.387*sin(a)), .021,
                 .87, n=7)
    for r in (.631, 1.397):
        trim.arch(COPPER, 0, -.063, 2.283, r, .079, .03, .88,
                  n=18, rise=.661*r)
    trim.arch(BRASS, 0, -.11, 2.283, .01, .057, .321, .83, n=18,
              rise=.012)
    for y, a in ((-.341, 0.), (10.012, 180.)):
        q = trim.sub(0, y, 0, a)
        # A stone-slab gable and pinwheel device identify the entrance in
        # silhouette. The centre is intentionally free of rooftop figures.
        q.box(STONE, 0, -.007, 3.937, 7.168, .193, .103, .013, .782)
        for s in _SIGNS:
            q.beam(STONE, (0., -.016, 5.336), (3.126*s, -.016, 4.018),
                   .17, .108, c=.827)
            q.box(STONE, 2.996*s, -.014, 3.631, 1.859, .119, .289,
                  .019, .834)
            band(q, 2.996*s, -.082, 3.658, 1.814)
            if a == 0.:
                rondel(q, s*3.009, -.017, 2.934, .399, 6, raised=COPPER)
            else:
                fracture(q, s*2.721, -.007, 3.558, 2.739, .026)
        rondel(q, 0, -.018, 4.573, .463, 8, mat=STONE, raised=COPPER)
    _stone_roof(shell, trim, blockers)
    for y in (.867, 4.861, 8.843):
        trim.box(BARK, 0, y, 3.615, 7.219, .202, .231, .011, .899, grain=1)
        for s in _SIGNS:
            trim.beam(BARK, (0, y, 5.428), (3.636*s, y, 3.793), .18, .176,
                      c=.815)
            trim.beam(BARK, (3.493*s, y, 2.811), (2.407*s, y, 3.676),
                      .132, .171, c=.775)
        trim.box(BARK, 0, y, 3.798, .216, .21, 1.698, .009, .81, grain=3)
    _hanging(trim.sub(-1.361, .867), origin, 3.632, 2.536, 87., 481,
             size=.92)
    _hanging(trim.sub(.941, 8.843), origin, 3.629, 1.427, 63., 436,
             size=1.08)
    ivy(trim, -3.133, -.433, 4.06, 1.718, 2.092, 7)
    ivy(trim, 3.558, -.444, 3.71, 2.576, 1.337, 5)
    ivy(trim.sub(0, 10.022, a=180), 1.399, -.106, 4.302, 2.277, 2.48, 7)
    # Dark open ceramic vessels tucked away from the flight.
    for x, y, h in ((2.927, 1.491, .601), (3.062, 2.04, .312),
                    (-2.977, 7.809, .419)):
        q = trim.sub(x, y, .022, k=h)
        q.lathe('GroveClay', 0, 0, 0, [(0, .183), (.227, .343), (.619, .38),
                                        (.779, .22), (.973, .191), (.979, .219),
                                        (1., .214), (1., .163), (.607, .168)],
                n=16, c=.681, warp=.032)
        q.drum(BLACK, 0, 0, .623, .161, .021, n=14, c=.31)
    for x in (-2.86, 2.89):
        oil_cup(trim.sub(x, 8.658, .025), lit=False)


def _assemble(origin, texture_cache=None):
    register(texture_cache)
    # Use local pivots to preserve millimetre relief at the western extent of
    # the map. Render and collision receive exactly the same transform.
    for label, compose in (('Entry', _entry), ('Flight', _stairs),
                           ('Vaults', _burial_halls)):
        base = 'GroveCrypt'+label
        shell = Piece(base)
        carved = Piece(base+'Carving', df=False)
        solid = Piece(base+'Body', mode='Proxy', df=False, nanite=False)
        compose(Frame(shell), Frame(carved), Frame(solid), origin)
        shell.save(at=origin)
        carved.save(at=origin)
        solid.save(at=origin)
    _routes(origin)


def build(x, y, z):
    """Export the upper entrance, two flights, hypogeum and inspection paths."""
    _assemble((x, y, z))
