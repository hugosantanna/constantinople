"""Civic tetrapylon on the bend between the Mese and the Augustaion.

Model dimensions in metres. See Docs/Milion1150.md for the evidence and
uncertainties. In a face frame +Y points out, in the site frame +X points
toward the Augustaion. Nothing in this module changes the Mese survey.
"""
from itertools import product
from math import asin, atan, cos, hypot, pi, sin, sqrt, tan, tau

from mason import Frame, Piece, lamp


CENTRE = (-128., 116., -.381)
YAW = -6.
R = 3.75                    # radius at the masonry of all four arches
WALL = 6.015                # half-width of the square before the orders
SPRING = 5.895
CROWN = SPRING + R
CORNICE = 10.62
ROOF = 11.91
SECTORS = 48                # same samples on barrel and pendentive seams
SIDES = (-1, 1)


def pavement(p, q):
    # Hold the former platform limits and standing surface. The narrow
    # inlays use the slight bedding depth of the surrounding flags.
    q.slab('Collision', 0, 0, 0, 16.2, 16.2, .388)
    p.slab('Limestone', 0, 0, -.024, 16.21, 16.21, .181, .017, c=.74)
    for i, j in product(range(10), repeat=2):
        x, y = (i - 4.5) * 1.52, (j - 4.5) * 1.52
        p.slab('Proconnesian', x, y, -.013, 1.514, 1.514, .066, .007,
               c=p.rng.uniform(.795, .94), offset=True, chip=.76)
    for side in range(4):
        a = p.sub(a=side * 90)
        for y, d, stone in ((7.65, .094, 'Black'), (7.81, .213, 'Giallo'),
                            (7.96, .074, 'Verde'), (8.046, .089, 'MarbleCut')):
            # Butt the corners in a pinwheel without overlapping top faces.
            a.slab(stone, d / 2, y, -.011, 2 * y - .003, d, .052, .004, c=.84, offset=True)
        for dx in (-1.93, 1.93):
            a.slab('Verde', dx, 4.838, -.008, .138, 5.523, .033, .003, c=.89)
            a.slab('Giallo', dx * .935, 4.838, -.007, .083, 5.523, .033, .003, c=.85)
    # Flat setting-out mark at the heart of the crossing. Keep the centre
    # clear for pedestrians, pack animals and the modern interpretation stand.
    for r, inner, mat in ((2.089, 1.992, 'Black'), (1.992, 1.868, 'Giallo'),
                          (1.868, 1.521, 'Verde'), (1.521, 1.402, 'MarbleCut')):
        p.lathe(mat, 0, 0, -.006, [(-.011, r), (0, r), (0, inner)], 80, .897, caps=False)
    p.drum('Porphyry', 0, 0, -.036, 1.402, .03, n=80, c=.887)
    for i in range(16):
        a = p.sub(a=22.5 * i)
        tip = 1.36 if not i % 4 else 1.18 if not i % 2 else .985
        a.floorpoly('Giallo' if not i % 2 else 'Chalk',
                    [(.25, 0), (.703, -.118), (tip, 0), (.703, .118)], -.001, .037, .83)
        a.floorpoly('Proconnesian', [(1.576, 0), (1.7, -.126),
                    (1.822, 0), (1.7, .126)], -.003, .037, .88)
    p.drum('UmberBronze', 0, 0, -.034, .338, .034, 36)
    p.drum('FadedFireGold', 0, 0, -.031, .261, .033, 36)


def pier(p, q):
    mid, width = (R + WALL) / 2, WALL - R
    # One corner core, clad on its outside and both pedestrian returns.
    # Do not build the same block twice from adjacent elevations.
    p.box('Limestone', mid, mid, -.06, width, width, SPRING + .067, .013, c=.795)
    p.box('Chalk', mid, mid, SPRING, width, width, CORNICE - SPRING,
          .009, c=.885, offset=True)
    for z, projection, height, mat in (
            (-.064, .139, .278, 'Limestone'), (.207, .113, .133, 'MarbleCut'),
            (.331, .076, .183, 'Verde'), (.505, .11, .09, 'Giallo'),
            (5.18, .081, .37, 'Proconnesian'), (5.532, .129, .09, 'Verde'),
            (5.613, .173, .098, 'MarbleCut'), (5.697, .217, .198, 'Chalk')):
        p.box(mat, mid, mid, z, width + 2 * projection, width + 2 * projection,
              height, min(.022, .12 * height), c=.893, offset=True, chip=.68)
    q.box('Collision', mid, mid, -.18, width + .251, width + .251, CORNICE + .18)


def inlaid_return(p, side):
    # Framed cuts of real stone inside the opening. Slight variation in the
    # book leaves and thin string courses remains visible at hand height.
    u = side * (R + WALL) / 2
    for dx in SIDES:
        p.box('Pavonazzetto', u + dx * .531, R - .007, .591, 1.057, .078, 4.595,
              .012, c=.898, offset=(.17 * side + .14 * dx, .27), chip=.49)
        p.box('Verde', u + dx * .941, R - .049, .696, .063, .031, 4.342, .005)
    for z in (.778, 4.956, 1.396, 4.338):
        p.box('Verde', u, R - .048, z, 1.837, .034, .059, .004)
    # A lozenge and a porphyry roundel framed by three contrasting fillets.
    for r, y, mat in ((.877, .045, 'Verde'), (.767, .058, 'Giallo'), (.707, .073, 'Chalk')):
        p.profile(mat, [(u + r, 2.9), (u, 2.9 + r * 1.568), (u - r, 2.9),
                        (u, 2.9 - r * 1.568)], R - y, .038, .895)
    for r, y, mat in ((.496, .098, 'Black'), (.439, .107, 'Giallo'), (.401, .116, 'Porphyry')):
        p.rod(mat, (u, R - .072, 2.90), (u, R - y, 2.90), r, n=36, c=.89)
    for z in (.964, 4.524):
        for v in range(-2, 3):
            x = u + v * .352
            p.profile('RedMarble' if v % 2 else 'Black', [(x, z), (x + .135, z + .133),
                      (x, z + .266), (x - .135, z + .133)], R - .052, .03, .8)


def spandrel_leaf(p, side, axis):
    # A small carved spray follows the rising arch rather than mounting
    # a second vertical order of circular plaques. Each leaf has two
    # facets meeting at a projecting vein. The east face has rubbed gilding.
    mat = 'FadedFireGold' if axis == 3 else 'Pavonazzetto'
    def stem(t):
        return side * (4.417 - 1.58 * t), WALL + .019, 8.426 + 2.37 * t - .492 * t * t
    for i in range(8):
        t = i / 8
        p.rod(mat, stem(t), stem(t + .125), .026, n=6, c=.882)
        for s in SIDES:
            x, y, z = stem(t + (.027 if s < 0 else 0))
            dx = side * (-.191 + .281 * s)
            dz = .186 + .249 * s
            k = 1.05 - .29 * t
            if s < 0:
                dz += .146
            for u in SIDES:
                old = None
                for at, reach in ((0., .012), (.314, .126), (.537, .15),
                                  (.836, .069), (1., .006)):
                    arch = sin(at * pi)
                    xx = x + k * (at * dx + arch * .107 * side * dz)
                    zz = z + k * (at * dz - arch * .107 * side * dx)
                    vein = (xx, y + arch * .062, zz)
                    edge = (xx + u * reach * k * dz, y - .026, zz - u * reach * k * dx)
                    if old:
                        loop = [old[0], vein, edge, old[1]]
                        p.face(mat, loop if u > 0 else loop[::-1], .896 + u * .036)
                    old = vein, edge


def order(p, q, side, axis):
    # A short column carries the projecting spring of the archivolt.
    # A second, giant order carries the cornice, with its own stone seat.
    inner, outer = side * 4.022, side * 5.298
    x, y = side * 4.649, 6.635
    # Weathered ashlar visible through the standing orders. Four recessed
    # joints divide the plinth without interrupting the interior inlay.
    mid = side * (R + WALL) / 2
    for i, h in enumerate((.59, 1.386, 2.182, 2.978, 3.774, 4.57)):
        p.box('Proconnesian', mid, WALL + .006, h, WALL - R - .012, .06,
              .787 if i < 5 else .608, .011, c=p.rng.uniform(.791, .929), chip=.74, offset=True)
    for z, w, d, h, m in ((-.049, 2.634, 1.291, .268, 'Limestone'),
                          (.207, 2.565, 1.281, .218, 'Proconnesian'),
                          (.413, 2.594, 1.31, .067, 'Verde'),
                          (.472, 2.639, 1.303, .078, 'MarbleCut')):
        p.box(m, x, y, z, w, d, h, .014, c=.877, chip=.84, offset=True)
    p.instance('MarkerRose' if not axis % 2 else 'MarkerWhite', inner, y, .55)
    q.box('Collision', x, y, -.081, 2.64, 1.37, .841)
    q.drum('Collision', inner, y, .54, .351, 5.37, 14)
    q.drum('Collision', outer, y, .54, .422, 10.08, 14)
    a = p.sub(outer, y)
    a.box('MarbleCut', 0, 0, .55, 1.251, 1.251, .217, .021, c=.906, chip=.65)
    a.lathe('Proconnesian', 0, 0, 0, [(.761, .532), (.819, .604), (.904, .597),
            (.98, .462), (1.091, .473), (1.135, .517), (1.178, .516),
            (1.225, .409)], 32, c=.922)
    a.lathe('Verde', 0, 0, 0, [(1.213, .41), (2.36, .411), (4.45, .4),
            (6.75, .377), (9.342, .349)], 40, c=.966, phase=.3 * side + .14 * axis)
    for z, radius in ((1.261, .41), (9.26, .352)):
        a.drum('UmberBronze', 0, 0, z - .054, radius + .018, .115, 32, b=.011)
        a.ring('FadedFireGold', 0, 0, z, radius + .015, .015, 32, 5)
    a.lathe('MarbleCut', 0, 0, 0, [(9.312, .375), (9.405, .418), (9.49, .381),
            (9.783, .423), (10.18, .547), (10.24, .566), (10.31, .518)], 32, c=.917)
    # Upright folded leaves on the bell. A single ridge catches side light.
    for i in range(16):
        b = a.sub(a=22.5 * i)
        rows = [(.403, 9.43, .049), (.493, 9.69, .096),
                (.577, 9.951 + .135 * (i % 2), .088), (.598, 10.084 + .122 * (i % 2), .008)]
        for (r, z, w), (r1, z1, w1) in zip(rows, rows[1:]):
            b.face('Chalk', [(-w, r, z), (-w1, r1, z1), (0, r1 + .037, z1),
                             (0, r + .037, z)], .895)
            b.face('Chalk', [(0, r + .037, z), (0, r1 + .037, z1), (w1, r1, z1),
                             (w, r, z)], .923)
    for z, width, height in ((10.27, 1.165, .15), (10.414, 1.245, .206)):
        a.box('MarbleCut', 0, 0, z, width, width, height, .017, c=.915, chip=.47)


def barrel(p, q):
    # Barrel vault facing +Y. The outside wall, reveal and lined inner edge
    # all follow the same spring line. Deep ribs frame the vault in raking light.
    y, depth = (R + WALL) / 2, WALL - R
    p.spandrel('Chalk', 0, y, SPRING, R, depth, CORNICE, SECTORS, c=.905)
    q.spandrel('Collision', 0, y, SPRING, R - .118, depth, CORNICE, 16)
    p.arch('GoldVault', 0, y, SPRING, R - .043, depth, .08, .84, SECTORS)
    for v, d, r, mat in ((R + .13, .258, .126, 'Pavonazzetto'),
                         (R + .285, .081, .089, 'Verde'), (R + .351, .057, .069, 'Giallo'),
                         (WALL - .431, .058, .069, 'Giallo'),
                         (WALL - .345, .112, .089, 'Verde')):
        p.arch(mat, 0, v, SPRING, R - r, d, r + .018, .91, SECTORS)
    # A narrow run of framed coffers follows the curvature of the intrados.
    for i in range(19):
        start = i * 180 / 19
        for delta, d, r, mat in ((.241, 1.374, .058, 'Verde'),
                                 (.644, 1.251, .069, 'Giallo'),
                                 (1.034, 1.159, .079, 'GoldVault')):
            p.arch(mat, 0, y - .029, SPRING, R - r, d, .041, .896, 4,
                   start + delta, 180 / 19 - 2 * delta)
    # Split the deep, projecting outer order out from the wall. The keystone
    # and the springers bear on marble, with a dark line between the orders.
    p.arch('Limestone', 0, 6.463, SPRING, R - .085, 1.11, .828, .755, SECTORS)
    p.arch('Pavonazzetto', 0, 6.473, SPRING, R - .167, 1.193, .129, .921, SECTORS)
    p.arch('Verde', 0, 6.514, SPRING, R - .046, 1.153, .079, .89, SECTORS)
    p.voussoirs('Proconnesian', 0, 6.742, SPRING, R + .031, .735, .51, 29,
                'Giallo', 14, .915, gap=.017)
    p.arch('UmberBronze', 0, 6.549, SPRING, R + .528, 1.181, .129, .88, SECTORS)
    p.arch('FadedFireGold', 0, 7.127, SPRING, R + .566, .087, .054, .94, SECTORS)
    p.arch('MarbleCut', 0, 6.517, SPRING, R + .651, 1.275, .165, .91, SECTORS)
    p.arch('Chalk', 0, 6.533, SPRING, R + .8, 1.323, .104, .86, SECTORS)
    for s in SIDES:
        p.box('MarbleCut', 4.083 * s, 6.556, SPRING - .005, 1.142, 1.262, .173, .019, c=.899)
        p.box('Giallo', 4.091 * s, 6.553, SPRING + .142, 1.121, 1.225, .065, .009, c=.89)


def pendentive(p):
    # On y=R the sphere has the exact barrel profile. At CROWN its
    # horizontal section is the dome spring. Sample both curves' vertices
    # around the same azimuth, retaining each chord at the two seams.
    step = pi / SECTORS
    half_step = step / 2
    angles = sorted({i * half_step for i in range(SECTORS // 2 + 1)}
                    | {atan(sin(i * step)) for i in range(1, SECTORS // 2)})
    for sign in SIDES:
        prev = []
        for i, phi in enumerate(angles):
            x = min(1., tan(phi))
            mid = (min(int(asin(x) / step), SECTORS // 2 - 1) + .5) * step
            z = max(0., (cos(half_step) - x * sin(mid)) / cos(mid))
            foot = (sign * x, 1., z)
            r = cos(half_step / 2) / cos(phi % half_step - half_step / 2)
            head = (sign * r * sin(phi), r * cos(phi), 1.)
            strip = []
            for j in range(9):
                u = j / 8
                length = (1 - u) * hypot(*foot) + u * hypot(*head)
                raw = [(1 - u) * f + u * h for f, h in zip(foot, head)]
                s = hypot(*raw)
                nx, ny, nz = [v / s for v in raw]
                d = R * length
                strip.append(((d * nx, d * ny, SPRING + d * nz), (-nx, -ny, -nz)))
            if i:
                for j in range(8):
                    quad = [prev[j], strip[j], strip[j + 1], prev[j + 1]]
                    if i == 1:
                        quad.pop()
                    if sign < 0:
                        quad.reverse()
                    vertices, normals = zip(*quad)
                    mat = 'BlueSmalt' if j == 1 else 'GoldVault'
                    p.face(mat, vertices, .874, normal=normals)
            prev = strip


def crossing(p, q):
    # Inward-facing shell. A real hollow crossing replaces the flat lid
    # under the roof. Shade and material follow the geometry up to the crown.
    drum = 10.755
    for z, top, r, mat in ((CROWN, CROWN + .115, R, 'Pavonazzetto'),
                            (CROWN + .115, CROWN + .216, R - .072, 'Giallo'),
                            (CROWN + .216, drum - .257, R, 'BlueSmalt'),
                            (drum - .257, drum - .173, R - .056, 'FadedFireGold'),
                            (drum - .173, drum, R - .099, 'GoldVault')):
        p.lathe(mat, 0, 0, 0, [(top, R + .04), (top, r), (z, r), (z, R + .04)],
                2 * SECTORS, caps=False)
    # Cover the annulus at the spring and keep the band returns visible.
    p.lathe('GoldVault', 0, 0, 0, [(drum, R), (drum, R - .102)], 2 * SECTORS, caps=False)
    rise = 2.856
    profile = [(rise * cos(t * pi / 40), R * sin(t * pi / 40)) for t in range(21)]
    # For the ground and camera survey, a ray looking up from inside must
    # meet the intrados before the upper surface of the roof.
    q.lathe('Collision', 0, 0, drum, [*profile[::2], (CROWN - drum, R),
            (CROWN - drum, R + .045)], 32, caps=False)
    # Carry the round underside out to the square as well. Without these
    # four corner patches the street survey can mistake the outward-facing
    # roof for the first surface above a walker and mark the corner blocked.
    def seam(k):
        t = pi * k / 16
        x = R * tan(t)
        vault = SPRING + sqrt(max(0., (R - .118) ** 2 - x * x))
        return ((R - .042) * sin(t), (R - .042) * cos(t), CROWN), (x, R, vault)

    for i in range(4):
        a = q.sub(a=i * 90)
        for j in range(-4, 4):
            start, left = seam(j)
            end, right = seam(j + 1)
            a.face('Collision', [start, left, right, end])
    for i in range(16):
        p.lathe('GoldVault', 0, 0, drum, profile, 5, c=.94 if i % 2 else .835,
                caps=False, a=22.5 * i, span=18.75, phase=.087 * i)
        p.lathe('BlueSmalt', 0, 0, drum, profile, 1, c=.949,
                caps=False, a=22.5 * i + 18.75, span=3.75)
    for r in (1.046, 2.997):
        z = drum + rise * sqrt(1 - (r / R) ** 2)
        p.ring('Giallo', 0, 0, z - .024, r, .064, n=64, sides=6)
    # Close the narrow vertical annulus on the exterior of the drum.
    p.lathe('Limestone', 0, 0, 0, [(CORNICE, 4.005), (ROOF + .13, 4.005)], 2 * SECTORS,
            c=.787, caps=False)


def entablature(p, q):
    # Use a through square annulus. A solid box would hide the inner dome.
    for z, h, edge, mat in ((CORNICE, .142, 7.263, 'MarbleCut'),
                            (10.762, .086, 7.176, 'Giallo'),
                            (10.848, .323, 7.084, 'Verde'),
                            (11.171, .123, 7.154, 'Proconnesian'),
                            (11.294, .21, 7.041, 'Limestone'),
                            (11.504, .155, 7.195, 'Pavonazzetto'),
                            (11.659, .184, 7.30, 'MarbleCut')):
        inside = 5.461
        for side in range(4):
            # Square butt joints rather than coincident blocks at corners.
            a = p.sub(a=90 * side)
            a.box(mat, (edge - inside) / 2, (inside + edge) / 2, z,
                  edge + inside, edge - inside, h, .011, c=.917, offset=True)
    def sector(k):
        angle = k * pi / 48
        return (4.002 * sin(angle), 4.002 * cos(angle)), (7.278 * k / 12, 7.278)

    for side in range(4):
        a = p.sub(a=90 * side)
        q.sub(a=90 * side).box('Collision', 0, 5.121, ROOF - .13, 14.48, 4.24, .13)
        for i in range(-18, 19):
            a.box('Chalk', i * .38, 7.08, 11.287, .231, .304, .222,
                  .015, c=.882, chip=.72, offset=True)
        # Moulded leaf and lozenge string on the recessed frieze.
        for i in range(-13, 14):
            x = i * .514
            a.profile('FadedFireGold', [(x - .21, 11.009), (x, 10.886),
                      (x + .21, 11.009), (x, 11.132)], 7.081, .038, .855)
            a.profile('Porphyry', [(x - .121, 11.009), (x, 10.938),
                      (x + .121, 11.009), (x, 11.08)], 7.101, .031, .898)
        # Close the square corners around the round drum, including the
        # soffit behind the cornice. Both rings cover a quarter per side.
        for j in range(-12, 12):
            inner0, outer0 = sector(j)
            inner1, outer1 = sector(j + 1)
            loop = [inner0, inner1, outer1, outer0]
            a.face('Lead', [(*v, ROOF) for v in loop], .818)
            a.face('MarbleCut', [(*v, CORNICE - .007) for v in loop[::-1]], .793)
        a.box('Lead', 0, 7.252, 11.831, 14.542, .082, .079, .009, c=.848)


def gilded_cap(p, q):
    # The weathering in the chased metal maps is strongest on the ribs.
    # A low dome and a small bud leave the imperial group as the only cross.
    for mat, r, z, h in (('ImperialCopper', 4.443, ROOF, .114),
                          ('FadedFireGold', 4.511, 12.024, .076),
                          ('UmberBronze', 4.382, 12.1, .163)):
        p.lathe(mat, 0, 0, 0, [(z, 3.994), (z, r), (z + h, r), (z + h, 3.994)],
                96, caps=False)
    ring, rise, z = 4.327, 3.487, 12.253
    profile = [(z + rise * sin(t * pi / 40), ring * cos(t * pi / 40)) for t in range(21)]
    for i in range(24):
        p.lathe('FadedFireGold', 0, 0, 0, profile, 4, c=p.rng.uniform(.818, .946),
                caps=False, a=15 * i, span=15., phase=i * .177)
        # Standing seams with continuous quarter-round sections.
        a = p.sub(a=15 * i)
        last = None
        for j, (v, r) in enumerate(profile[:-1]):
            t = j * pi / 40
            strip = [(r + .052 * cos(t) * sin(u), .054 * cos(u), v + .052 * sin(t) * sin(u))
                     for u in (0, pi / 4, pi / 2, 3 * pi / 4, pi)]
            if last:
                for k in range(4):
                    a.face('ImperialCopper', [last[k], strip[k], strip[k + 1], last[k + 1]], .919)
            last = strip
    # A lightweight collision surface for roof access.
    q.lathe('Collision', 0, 0, 0, [(ROOF, ring), *profile[::2]], 32, caps=False)
    for i in (5, 11, 16):
        v, r = profile[i]
        p.ring('ImperialCopper', 0, 0, v, r, .021, 96, sides=5)
    p.lathe('FadedFireGold', 0, 0, z + rise, [(-.044, .435), (.038, .42),
            (.11, .193), (.286, .208), (.5, .107), (.658, 0.)], 24)


def drapery(p, mat, sections, folds=0, count=40):
    # Closed loops of varying section. Bias each fold near the floor so
    # the two cast mantles fall differently around a weight-bearing foot.
    prev = []
    for z, x, y, w, d, ripple in sections:
        ring = []
        for i in range(count):
            t = tau * i / count
            k = 1 + ripple * (sin(t * folds + .9 * z) + .42 * sin(t * (folds - 2) - z * .7))
            ring.append((x + w * k * cos(t), y + d * k * sin(t), z))
        if prev:
            for i in range(count):
                p.face(mat, [prev[i - 1], prev[i], ring[i], ring[i - 1]], .94)
        else:
            for i in range(count):
                p.face(mat, [(x, y, z), ring[i], ring[i - 1]], .776)
        prev = ring
    for i in range(count):
        p.face(mat, [(x, y, z), prev[i - 1], prev[i]], .917)


def effigy(p, side):
    # An original raised bronze group in profile against the sky. Helena
    # wears a hanging veil. Constantine's shorter mantle shows both boots.
    veil = side < 0
    bronze, gold = 'ImperialCopper', 'FadedFireGold'
    x = .864 * side
    a = p.sub(x)
    hem = .079 if veil else .283
    for s in SIDES:
        dx = s * .145
        a.rod('UmberBronze', (dx, .096, .078), (dx, .01, .607), .091, n=12, end=1.23)
        drapery(a, bronze, [(-.011, dx + .011 * s, .122, .098, .202, 0),
                (.043, dx + .012 * s, .134, .106, .207, 0),
                (.103, dx + .01 * s, .129, .099, .193, 0),
                (.182, dx, .062, .09, .093, 0)], count=14)
    # A mantle hanging behind the right shoulder links the high-relief
    # figure to its plinth. The other arm stays free to hold the cross.
    drapery(a, 'UmberBronze', [(.022, side * .087, -.198, .364, .145, .061),
            (.184, side * .06, -.224, .376, .147, .096),
            (.736, side * .052, -.188, .351, .14, .081),
            (1.389, side * .029, -.155, .334, .131, .064),
            (1.799, side * .064, -.067, .365, .174, .046),
            (1.949, side * .088, -.017, .237, .155, .05)], 13)
    drapery(a, bronze, [(hem, .029, 0, .39, .303, .083),
            (hem + .084, .018, .004, .38, .307, .091), (.752, -.022, 0, .314, .274, .098),
            (1.133, -.014, 0, .285, .248, .076), (1.325, 0, -.017, .247, .231, .056),
            (1.565, 0, .009, .296, .222, .054), (1.82, 0, .021, .354, .235, .035),
            (1.953, 0, .027, .282, .179, .043), (2.021, 0, .024, .117, .113, .025)], 13)
    drapery(a, gold, [(1.29, 0, -.016, .27, .261, .014), (1.364, 0, -.006, .274, .263, .014)], 10, 24)
    # A folded mantle returns onto the left shoulder. Narrow fillets
    # cross the outer robe and clasp at the base of the throat.
    for k in range(3):
        start = (side * .189, .183, 1.926 - k * .059)
        for i in range(1, 9):
            u = i / 8
            end = (side * (.189 - u * .402), .197 + .096 * sin(pi * u),
                   1.926 - .059 * k - .348 * u - .091 * sin(pi * u))
            a.rod(gold, start, end, .02, n=7)
            start = end
    a.round(gold, side * .195, .205, 1.793, .064, .129, n=12)
    a.drum(bronze, 0, .038, 1.963, .106, .296, 16)
    # The raised outer sleeves meet the shoulders and bend towards the
    # shaft. Model the contact instead of suspending the hands in air.
    z = 1.712 if veil else 1.539
    for shoulder, elbow, hand in (
        ((-.282 * side, .029, 1.811), (-.491 * side, .122, 1.536),
         (-.805 * side, .102, z)),
        ((.279 * side, .02, 1.813), (.386 * side, .074, 1.398),
         (.11 * side, .268, 1.477))):
        a.rod(bronze, shoulder, elbow, .155, n=16, end=.92)
        a.round(bronze, shoulder[0], shoulder[1], shoulder[2] - .148, .155, .296, n=16)
        a.round(bronze, elbow[0], elbow[1], elbow[2] - .132, .143, .276, n=14)
        for i, u in enumerate((.31, .465, .564, .718)):
            cuff = tuple((1 - u) * v + u * w for v, w in zip(shoulder, elbow))
            tail = tuple(v + .131 * (b - a0) for a0, b, v in zip(shoulder, elbow, cuff))
            a.rod(bronze, cuff, tail, .149 + i * .002, n=15, end=1.057)
        wrist = tuple(.165 * v + .835 * w for v, w in zip(elbow, hand))
        a.rod(bronze, elbow, wrist, .127, n=16, end=.696)
        a.rod(gold, wrist, hand, .085, n=12, end=.824)
        for i in range(4):
            a.rod(bronze, (hand[0] - .054, hand[1] + .047, hand[2] + (1.5 - i) * .031),
                  (hand[0] + .058, hand[1] + .049, hand[2] + (1.5 - i) * .031), .019, n=7)
        a.round(bronze, hand[0], hand[1], hand[2] - .066, .064, .129, n=12)
        a.rod(bronze, (hand[0] - .047 * side, hand[1] + .036, hand[2] + .063),
              (hand[0] + .025 * side, hand[1] + .065, hand[2] + .036), .026, n=8)
    # Faceted portrait, diadem and veil. Restrain the face at street scale.
    h = a.sub(0, .058, 2.042, a=side * 11.)
    drapery(h, bronze, [(0, 0, .048, .058, .074, 0), (.042, 0, .023, .099, .106, 0),
            (.13, 0, .015, .133, .131, 0), (.227, 0, .018, .141, .12, 0),
            (.292, 0, .004, .137, .139, 0), (.357, 0, .003, .073, .087, 0)], count=20)
    for s in SIDES:
        h.rod('UmberBronze', (s * .014, .139, .198), (s * .098, .105, .19), .012, n=7)
        h.rod(gold, (s * .141, .027, .307), (s * .147, .045, .128), .012, n=7)
        h.round(gold, s * .146, .044, .103, .022, .045, 8)
    h.rod(bronze, (0, .13, .205), (0, .161, .124), .015, n=7, end=1.437)
    h.rod('UmberBronze', (-.047, .141, .078), (.047, .141, .078), .008, n=6)
    if veil:
        drapery(h, 'UmberBronze', [(-.31, 0, -.167, .309, .123, .067),
                (-.056, 0, -.107, .172, .14, .061), (.229, 0, -.065, .152, .129, .021),
                (.324, 0, -.021, .091, .081, 0)], 11, 28)
    h.lathe(gold, 0, 0, 0, [(.238, .157), (.262, .176), (.294, .169),
            (.336 if veil else .309, .181), (.364, .112), (.389, 0.)], 22, c=.881)
    for t in range(10):
        h.round(gold, .169 * sin(t * tau / 10), .169 * cos(t * tau / 10),
                .294, .024, .058 if veil else .04, n=8)


def founders(p, q):
    # The east-facing order is seen from the gate of the Augustaion.
    p.box('MarbleCut', 0, 6.457, ROOF - .024, 3.73, 1.316, .174, .029, c=.883, chip=.672)
    p.box('Porphyry', 0, 6.457, ROOF + .132, 3.475, 1.198, .179, .023, c=.862)
    p.box('FadedFireGold', 0, 6.453, ROOF + .302, 3.59, 1.234, .067, .013, c=.822)
    a = p.sub(0, 6.463, ROOF + .362)
    q.box('Collision', 0, 6.457, ROOF, 3.647, 1.278, .364)
    q.box('Collision', 0, 6.541, ROOF + .354, .181, .113, 2.91)
    for s in SIDES:
        effigy(a, s)
        q.drum('Collision', s * .864, 6.463, ROOF + .356, .387, 2.356, 12)
    a.drum('UmberBronze', 0, .08, 0, .252, .164, 20, top=.184)
    a.profile('FadedFireGold', [(-.144, .143), (.144, .143), (.065, 1.458),
              (.071, 2.067), (.642, 1.984), (.642, 2.286), (.072, 2.202),
              (.142, 2.865), (-.142, 2.865), (-.072, 2.202), (-.642, 2.286),
              (-.642, 1.984), (-.071, 2.067), (-.065, 1.458)], .078, .104)
    for x, z, r in ((0, 2.137, .128), (.642, 2.137, .068), (-.642, 2.137, .068),
                    (0, 2.851, .076)):
        a.rod('Gilt', (x, .005, z), (x, .155, z), r, n=16)
        a.rod('Porphyry', (x, .148, z), (x, .175, z), .66 * r, n=16)


def build():
    site = Frame(None, *CENTRE, YAW)
    p = site.sub(mesh=Piece('Milion'))
    q = site.sub(mesh=Piece('Milion_Body', 'Proxy'))
    pavement(p, q)
    for i in range(4):
        a, b = p.sub(a=90 * i), q.sub(a=90 * i)
        pier(a, b)
        for side in SIDES:
            order(a, b, side, i)
            inlaid_return(a, side)
            spandrel_leaf(a, side, i)
        barrel(a, b)
        pendentive(a)
    crossing(p, q)
    entablature(p, q)
    gilded_cap(p, q)
    founders(p.sub(a=270), q.sub(a=270))
    # Keep the lamp, light and route clearances at the established locus.
    p.instance('SpindleLamp', 0, 0, 4.681, 0., 3.2, limit=76.)
    p.rod('Iron', (0, 0, 5.809), (0, 0, 13.627), .021, n=9)
    p.lathe('FadedFireGold', 0, 0, 13.596, [(-.206, .076), (-.144, .059),
            (-.08, .181), (-.031, .284), (.016, .313)], n=24)
    lamp(p.pt(0, 0, 5.63), 'Oil', 123., 731, 2440)
    p.mesh.save()
    q.mesh.save()
