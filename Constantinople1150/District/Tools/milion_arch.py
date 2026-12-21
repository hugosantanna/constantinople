"""Civic tetrapylon on the bend between the Mese and the Augustaion.

Model dimensions in metres. See Docs/Milion1150.md for the evidence and
uncertainties. In a face frame +Y points out, in the site frame +X points
toward the Augustaion. Nothing in this module changes the Mese survey.
"""
from itertools import product
from math import asin, atan, cos, hypot, pi, sin, sqrt, tan, tau

from mason import Frame, Piece, lamp, triangulate, unit
from milion_finishes import register


CENTRE = (-128., 116., -.381)
YAW = -6.
R = 3.75                    # radius at the masonry of all four arches
WALL = 6.015                # half-width of the square before the orders
OUTER_AXIS = 5.298          # shaft centre and break in each entablature
SETBACK = .28               # recess between the projecting orders
SPRING = 5.895
CROWN = SPRING + R
CORNICE = 10.62
ROOF = 11.91
SECTORS = 48                # same samples on barrel and pendentive seams
SIDES = (-1, 1)


def pavement(p, q):
    # Stagger the joints and lighten the used route. The irregular inset
    # edge and mortar bed meet the old public lane at the same grade.
    q.slab('Collision', 0, 0, 0, 16.2, 16.2, .388)
    p.slab('MilionRoad', 0, 0, -.034, 16.21, 16.21, .172, .017, c=.55)
    edge = 7.84
    for j in range(12):
        y = (j - 5.5) * (edge / 6)
        x = -edge
        while x < edge - .001:
            width = p.rng.uniform(1.176, 1.99)
            if x == -edge and j % 2:
                width *= .59
            if x + width > edge - .54:
                width = edge - x
            mid = x + width / 2
            wear = max(0., 1 - min(abs(y + .119 * mid), abs(mid)) / 3.09)
            tone = p.rng.uniform(.73, .872) + .115 * wear
            p.slab('MilionRoad', mid, y, -.011 - p.rng.random() * .006, width - .014,
                   edge / 6 - .014, .098, p.rng.uniform(.011, .02),
                   c=tone, offset=True, chip=1.32)
            x += width
    for side in range(4):
        a = p.sub(a=side * 90)
        for i in range(10):
            a.slab('MilionMarble', .129 + (i - 4.5) * 1.594, 7.973, -.012,
                   1.586, .253, .116, .011, c=.774, chip=1.183, offset=True)
    # A shallow bronze datum and a single broad stone border pick out the
    # route origin. Its rim is flush with the standing surface.
    for outer, inner, mat in ((1.267, 1.186, 'MilionBronze'),
                              (1.186, .772, 'MilionMarble'), (.772, .694, 'MilionBronze')):
        p.lathe(mat, 0, 0, -.003, [(-.032, outer), (0, outer), (0, inner)], 80, .86, caps=False)
    p.drum('MilionRoad', 0, 0, -.044, .694, .041, n=72, c=.793)
    for a in range(4):
        b = p.sub(a=90 * a)
        b.slab('MilionBronze', 0, .91, .001, .078, .541, .036, .006, c=.911)
    p.drum('MilionBronze', 0, 0, -.039, .28, .04, 40, b=.011)
    p.drum('MilionGilding', 0, 0, -.021, .111, .024, 36, b=.009)


def pier(p, q):
    mid, width = (R + WALL) / 2, WALL - R
    # One corner core, clad on its outside and both pedestrian returns.
    # Do not build the same block twice from adjacent elevations.
    p.box('MilionMarble', mid, mid, -.06, width, width, SPRING + .067, .013, c=.795)
    p.box('MilionMarble', mid, mid, SPRING, width, width, CORNICE - SPRING,
          .009, c=.885, offset=True)
    for z, projection, height, mat in (
            (-.064, .139, .278, 'MilionRoad'), (.207, .113, .133, 'MilionMarble'),
            (.331, .076, .183, 'MilionBronze'), (.505, .11, .09, 'MilionFlutes'),
            (5.18, .081, .37, 'MilionMarble'), (5.532, .129, .09, 'MilionBronze'),
            (5.613, .173, .098, 'MilionMarble'), (5.697, .217, .198, 'MilionMarble')):
        p.box(mat, mid, mid, z, width + 2 * projection, width + 2 * projection,
              height, min(.022, .12 * height), c=.893, offset=True, chip=.68)
    q.box('Collision', mid, mid, -.18, width + .251, width + .251, CORNICE + .18)


def course(p, x, z, w, h, shift, depth, shade):
    """One dressed stone facing +Y. The grain and runoff span the pier.
    Small missing sections of the arris are real cuts in the silhouette.
    """
    x0, x1 = x - w * .5, x + w * .5
    corners = ((x0, z), (x1, z), (x1, z + h), (x0, z + h))
    back, edge, face = [], [], []
    for i, (u, v) in enumerate(corners):
        dx, dz = (c - b for b, c in zip((u, v), corners[(i + 1) % 4]))
        length = hypot(dx, dz)
        nx, nz = -dz / length, dx / length
        t = p.rng.uniform(.211, .81)
        bite = p.rng.uniform(.013, .064)
        # The recess continues behind the bevel. The stone in the next
        # course retains its own edge even where the mortar is exposed.
        margin = .041 / length
        for a, chip in ((margin, .003), (t - .071, .002), (t, bite),
                        (t + .037, bite * .48), (t + .08, .003), (1 - margin, .002)):
            xx, zz = u + dx * a, v + dz * a
            b = .012 + p.rng.uniform(0, .008)
            back.append((xx + nx * chip, -.018, zz + nz * chip))
            edge.append((xx + nx * chip, depth - b - .59 * chip, zz + nz * chip))
            face.append((xx + nx * (b + chip), depth, zz + nz * (b + chip)))
    def dress(points, tone):
        uv = [(u / 2.29 + shift, (5.181 - v) / 4.59) for u, _, v in points]
        p.face('MilionPier', points, tone, uv=uv)
    for tri in triangulate(tuple((u, v) for u, _, v in face)):
        dress([face[index] for index in tri[::-1]], shade)
    for i in range(len(face)):
        dress([face[i - 1], face[i], edge[i], edge[i - 1]], shade * .966)
        # Use the natural side grain for the perpendicular cut.
        p.face('MilionMarble', [edge[i - 1], edge[i], back[i], back[i - 1]], shade * .72)


def return_wall(p, side, axis):
    # Some later repairs use two smaller pieces in an otherwise unbroken
    # bed. A few plain dovetail cramps replace the repeated jewel panels.
    a = p.sub(side * (R + WALL) / 2, R, 0, 180)
    width = WALL - R - .019
    shift = p.rng.uniform(0, 1)
    levels = (.592, 1.072, 1.977, 3.165, 4.054, 4.721, 5.181)
    for i, (lower, upper) in enumerate(zip(levels, levels[1:])):
        split = (i + axis + side) % 4 == 0
        point = p.rng.uniform(-.312, .313)
        bounds = (-width / 2, point, width / 2) if split else (-width / 2, width / 2)
        for x0, x1 in zip(bounds, bounds[1:]):
            tint = p.rng.uniform(.818, .979) - (.09 if i == 0 else 0.)
            course(a, .5 * (x0 + x1), lower + .006, x1 - x0 - .011, upper - lower - .012,
                   shift, p.rng.uniform(.073, .089), tint)
        if split and i in (1, 3):
            b = a.sub(point, .086, (upper + lower) * .5)
            b.profile('MilionBronze', [(-.202, -.059), (0, -.025), (.202, -.059),
                      (.202, .059), (0, .025), (-.202, .059)], 0, .023, .861)
            for s in SIDES:
                b.rod('MilionBronze', (s * .151, .006, 0), (s * .151, .023, 0), .019, n=9)


def spandrel_leaf(p, side, axis):
    # A small carved spray follows the rising arch rather than mounting
    # a second vertical order of circular plaques. Each leaf has two
    # facets meeting at a projecting vein. The east face has rubbed gilding.
    mat = 'MilionGilding' if axis == 3 else 'MilionMarble'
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


def fluted_shaft(a, phase):
    """Twenty hollow flutes rise and fade into plain collars at both ends.

    Generate the profiles and tangent normals together. The changing curve
    catches light even on a pole whose screen width spans only a few pixels.
    """
    steps, flutes = 6, 20
    prev = None
    for z, r, cut in ((1.213, .41, 0.), (1.384, .41, 0.), (1.46, .411, .69),
                      (1.557, .411, 1.), (2.361, .411, 1.), (4.45, .4, 1.),
                      (6.757, .377, 1.), (9.036, .352, 1.), (9.138, .351, .69),
                      (9.216, .35, 0.), (9.342, .349, 0.)):
        strip = []
        for i in range(steps * flutes + 1):
            t = i / steps
            phi = t * tau / flutes
            s, c = sin(phi), cos(phi)
            radius = r - .027 * cut * sin(pi * t) ** 2
            dr = -.0135 * cut * flutes * sin(tau * t) / radius
            n = unit((c + s * dr, s - c * dr, .008))
            strip.append(((c * radius, s * radius, z), n, (t / flutes + phase, -z / 3.82)))
        if prev:
            for j in range(len(strip) - 1):
                pts, ns, uv = zip(prev[j], prev[j + 1], strip[j + 1], strip[j])
                a.face('MilionFlutes', pts, .937, normal=ns, uv=uv)
        prev = strip


def spring_order():
    # This shorter order belongs only to the Milion. Keep the original
    # height of the arch spring and the collision radius of the shaft.
    a = Frame(Piece('MilionOrder'))
    a.box('MilionMarble', 0, 0, 0, 1.044, 1.044, .171, .026, c=.831, chip=.87)
    a.lathe('MilionMarble', 0, 0, 0, [(.161, .43), (.213, .493), (.295, .47),
            (.343, .39), (.396, .367), (.426, .403), (.469, .407), (.52, .333)], 36, c=.888)
    a.lathe('MilionMarble', 0, 0, 0, [(.504, .329), (1.118, .331),
            (2.061, .322), (3.732, .301), (4.539, .292)], 44, c=.958)
    for z, r in ((.564, .329), (4.476, .292)):
        a.drum('MilionBronze', 0, 0, z - .05, r + .019, .104, 36, b=.011)
        a.ring('MilionFlutes', 0, 0, z, r + .022, .011, 36, sides=6)
    a.lathe('MilionMarble', 0, 0, 0, [(4.525, .327), (4.577, .374), (4.611, .383),
            (4.653, .344), (4.757, .336), (4.842, .366), (4.937, .424),
            (4.969, .453), (5.084, .427)], 32, c=.904)
    # Fine carved rolls reveal the impost at grazing angles.
    for j in range(4):
        b = a.sub(a=90 * j)
        for side in SIDES:
            b.rod('MilionMarble', (side * .313, .178, 5.02), (side * .313, .396, 5.02),
                  .147, n=20, c=.893)
            prev = None
            for t in range(20):
                r, angle = .127 - .0057 * t, t * .466
                point = (side * (.313 + r * sin(angle)), .397, 5.02 + r * cos(angle))
                if prev:
                    b.rod('MilionMarble', prev, point, .015, n=6, c=.886)
                prev = point
    for z, d, w in ((5.049, .113, .932), (5.158, .071, 1.012), (5.221, .124, 1.064)):
        a.box('MilionMarble', 0, 0, z, w, w, d, .013, c=.905, chip=.782)
    a.mesh.save(False)


def corinthian(a):
    """A late Roman reading of the giant order. Two tiers of acanthus
    overlap the bell. The outer lobes turn down beneath the corner scrolls.
    More of the carving is visible from the ground than from roof height.
    """
    m = 'MilionMarble'
    a.lathe(m, 0, 0, 0, [(9.312, .375), (9.405, .418), (9.49, .381),
            (9.783, .409), (10.152, .478), (10.24, .525), (10.31, .516)], 32, c=.846)
    for i in range(16):
        b = a.sub(a=22.5 * i)
        tall = i % 2 == 1
        h = .619 if tall else .362
        reach = .212 if tall else .161
        foot = 9.482 if tall else 9.423
        prev = None
        for u, v, width, rise in ((0., 0., .062, .014), (.16, .143, .09, .048),
                                  (.25, .277, .134, .124), (.378, .387, .085, .069),
                                  (.502, .465, .061, .04), (.604, .593, .117, .129),
                                  (.694, .657, .088, .08), (.858, .747, .057, .04),
                                  (.956, .85, .083, .006), (1., .979, .079, -.008),
                                  (.931, 1.067, .046, -.012), (.867, 1.096, .009, -.007)):
            r, z = .375 + v * reach, foot + u * h
            # Return the pointed side lobes into the bell. The vein turns
            # down under its own tip at the end of the profile.
            turn = max(0., (v - .57) / .54)
            edge = r - .016 + .017 * turn
            deep = .356 + v * .08
            edge_z = z + rise * h * 1.54
            strip = [(-width * .65, deep, edge_z - .047), (-width, edge, edge_z),
                     (0, r + .02, z - .015 * turn), (width, edge, edge_z),
                     (width * .65, deep, edge_z - .047)]
            if prev:
                # Mirror the diagonal at the main vein on both halves.
                for j in range(2):
                    b.face(m, [prev[j+1], prev[j], strip[j], strip[j+1]], .732 + .189 * j)
                    b.face(m, [prev[3-j], strip[3-j], strip[4-j], prev[4-j]], .699 + .18 * j)
            prev = strip
    for i in range(4):
        b = a.sub(a=90 * i)
        for s in SIDES:
            x, z = s * .406, 10.161
            b.rod(m, (x, .219, z), (x, .534, z), .122, n=16, c=.842)
            # Carve a tapered spiral into each outward face. A folded
            # ribbon keeps a continuous outline with just one highlight.
            prev = None
            for k in range(19):
                angle = -.92 + k * .47
                r = .106 - .005 * k
                half = min(.017, .52 * r)
                strip = [(x + s * (r + d) * sin(angle), y, z + (r + d) * cos(angle))
                         for d, y in ((-half, .533), (0., .558), (half, .533))]
                if prev:
                    for j in range(2):
                        loop = [prev[j], strip[j], strip[j+1], prev[j+1]]
                        b.face(m, loop if s < 0 else loop[::-1], .911)
                prev = strip
    for z, width, height in ((10.27, 1.165, .15), (10.414, 1.245, .206)):
        a.box(m, 0, 0, z, width, width, height, .017, c=.915, chip=.47)


def order(p, q, side, axis):
    # A short column carries the projecting spring of the archivolt.
    # A second, giant order carries the cornice, with its own stone seat.
    inner, outer = side * 4.022, side * OUTER_AXIS
    x, y = side * 4.649, 6.635
    # Face blocks run from a worn plinth up to the projecting impost.
    mid = side * (R + WALL) / 2
    for i, h in enumerate((.59, 1.386, 2.182, 2.978, 3.774, 4.57)):
        p.box('MilionMarble', mid, WALL + .006, h, WALL - R - .012, .06,
              .787 if i < 5 else .608, .011, c=p.rng.uniform(.791, .929), chip=.74, offset=True)
    for z, w, d, h, m in ((-.049, 2.634, 1.291, .268, 'MilionRoad'),
                          (.207, 2.565, 1.281, .218, 'MilionMarble'),
                          (.413, 2.594, 1.31, .067, 'MilionBronze'),
                          (.472, 2.639, 1.303, .078, 'MilionMarble')):
        p.box(m, x, y, z, w, d, h, .014, c=.877, chip=.84, offset=True)
    p.instance('MilionOrder', inner, y, .55)
    q.box('Collision', x, y, -.081, 2.64, 1.37, .841)
    q.drum('Collision', inner, y, .54, .351, 5.37, 14)
    q.drum('Collision', outer, y, .54, .422, 10.08, 14)
    a = p.sub(outer, y)
    a.box('MilionMarble', 0, 0, .55, 1.251, 1.251, .217, .021, c=.906, chip=.65)
    a.lathe('MilionMarble', 0, 0, 0, [(.761, .532), (.819, .604), (.904, .597),
            (.98, .462), (1.091, .473), (1.135, .517), (1.178, .516),
            (1.225, .409)], 32, c=.922)
    fluted_shaft(a, .123 * axis + .225 * side)
    for z, radius in ((1.261, .41), (9.26, .352)):
        a.drum('MilionBronze', 0, 0, z - .054, radius + .018, .115, 32, b=.011)
        a.ring('MilionGilding', 0, 0, z, radius + .015, .015, 32, 5)
    corinthian(a)


def barrel(p, q):
    # Barrel vault facing +Y. The outside wall, reveal and lined inner edge
    # all follow the same spring line. Deep ribs frame the vault in raking light.
    y, depth = (R + WALL) / 2, WALL - R
    p.spandrel('MilionMarble', 0, y, SPRING, R, depth, CORNICE, SECTORS, c=.905)
    q.spandrel('Collision', 0, y, SPRING, R - .118, depth, CORNICE, 16)
    p.arch('MilionAmber', 0, y, SPRING, R - .043, depth, .08, .84, SECTORS)
    for v, d, r, mat in ((R + .13, .258, .126, 'MilionMarble'),
                         (R + .285, .081, .089, 'MilionBronze'), (R + .351, .057, .069, 'MilionFlutes'),
                         (WALL - .431, .058, .069, 'MilionFlutes'),
                         (WALL - .345, .112, .089, 'MilionBronze')):
        p.arch(mat, 0, v, SPRING, R - r, d, r + .018, .91, SECTORS)
    # A narrow run of framed coffers follows the curvature of the intrados.
    for i in range(19):
        start = i * 180 / 19
        for delta, d, r, mat in ((.241, 1.374, .058, 'MilionBronze'),
                                 (.644, 1.251, .069, 'MilionFlutes'),
                                 (1.034, 1.159, .079, 'MilionAmber')):
            p.arch(mat, 0, y - .029, SPRING, R - r, d, .041, .896, 4,
                   start + delta, 180 / 19 - 2 * delta)
    # Split the deep, projecting outer order out from the wall. The keystone
    # and the springers bear on marble, with a dark line between the orders.
    p.arch('MilionRoad', 0, 6.463, SPRING, R - .085, 1.11, .828, .755, SECTORS)
    p.arch('MilionMarble', 0, 6.473, SPRING, R - .167, 1.193, .129, .921, SECTORS)
    p.arch('MilionBronze', 0, 6.514, SPRING, R - .046, 1.153, .079, .89, SECTORS)
    p.voussoirs('MilionMarble', 0, 6.742, SPRING, R + .031, .735, .51, 29,
                'MilionFlutes', 14, .915, gap=.017)
    p.arch('MilionBronze', 0, 6.549, SPRING, R + .528, 1.181, .129, .88, SECTORS)
    p.arch('MilionGilding', 0, 7.127, SPRING, R + .566, .087, .054, .94, SECTORS)
    p.arch('MilionMarble', 0, 6.517, SPRING, R + .651, 1.275, .165, .91, SECTORS)
    p.arch('MilionMarble', 0, 6.533, SPRING, R + .8, 1.323, .104, .86, SECTORS)
    # Projecting keystone meets the recessed central span of the cornice.
    p.profile('MilionMarble', [(-.197, 9.733), (.197, 9.733), (.322, 10.628),
              (-.322, 10.628)], 7.079, .32, .917)
    p.box('MilionMarble', 0, 7.084, 10.518, .723, .373, .098, .012, c=.931)
    for s in SIDES:
        p.box('MilionMarble', 4.083 * s, 6.556, SPRING - .005, 1.142, 1.262, .173, .019, c=.899)
        p.box('MilionFlutes', 4.091 * s, 6.553, SPRING + .142, 1.121, 1.225, .065, .009, c=.89)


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
                    mat = 'MilionGlass' if j == 1 else 'MilionAmber'
                    p.face(mat, vertices, .874, normal=normals)
            prev = strip


def crossing(p, q):
    # Inward-facing shell. A real hollow crossing replaces the flat lid
    # under the roof. Shade and material follow the geometry up to the crown.
    drum = 10.755
    for z, top, r, mat in ((CROWN, CROWN + .115, R, 'MilionMarble'),
                            (CROWN + .115, CROWN + .216, R - .072, 'MilionFlutes'),
                            (CROWN + .216, drum - .257, R, 'MilionGlass'),
                            (drum - .257, drum - .173, R - .056, 'MilionGilding'),
                            (drum - .173, drum, R - .099, 'MilionAmber')):
        p.lathe(mat, 0, 0, 0, [(top, R + .04), (top, r), (z, r), (z, R + .04)],
                2 * SECTORS, caps=False)
    # Cover the annulus at the spring and keep the band returns visible.
    p.lathe('MilionAmber', 0, 0, 0, [(drum, R), (drum, R - .102)], 2 * SECTORS, caps=False)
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
        p.lathe('MilionAmber', 0, 0, drum, profile, 5, c=.94 if i % 2 else .835,
                caps=False, a=22.5 * i, span=18.75, phase=.087 * i)
        p.lathe('MilionGlass', 0, 0, drum, profile, 1, c=.949,
                caps=False, a=22.5 * i + 18.75, span=3.75)
    for r in (1.046, 2.997):
        z = drum + rise * sqrt(1 - (r / R) ** 2)
        p.ring('MilionFlutes', 0, 0, z - .024, r, .064, n=64, sides=6)
    # Close the narrow vertical annulus on the exterior of the drum.
    p.lathe('MilionRoad', 0, 0, 0, [(CORNICE, 4.005), (ROOF + .13, 4.005)], 2 * SECTORS,
            c=.787, caps=False)


def fascia(a, side):
    """Fitted metal facing between the ledges. A missing plate on the
    north approach shows the stone underneath and the two older fixings.
    """
    def plate(x, y, width, missing=False):
        if not missing:
            a.box('MilionBronze', x, y, 10.892, width - .019, .038, .216,
                  .006, c=.912, offset=True)
        for s in SIDES:
            pin = x + s * (.5 * width - .079)
            a.rod('MilionBronze', (pin, y, 10.996), (pin, y + .036, 10.996), .032, n=8)

    y = 7.081 - SETBACK
    width = (OUTER_AXIS - .679) * 2 / 5
    for i in range(-2, 3):
        plate(i * width, y, width, side == 2 and i == 1)
    length = y - OUTER_AXIS - .692
    for s in SIDES:
        plate(s * (y - length / 2), y, length)
        plate(s * OUTER_AXIS, 7.081, 1.337)
        for k in SIDES:
            a.box('MilionBronze', s * OUTER_AXIS + k * .674, y + SETBACK * .5,
                  10.892, .036, SETBACK - .02, .216, .004, c=.832)


def entablature(p, q):
    # Use a through square annulus. A solid box would hide the inner dome.
    for z, h, edge, mat in ((CORNICE, .142, 7.263, 'MilionMarble'),
                            (10.762, .086, 7.176, 'MilionFlutes'),
                            (10.848, .323, 7.084, 'MilionMarble'),
                            (11.171, .123, 7.154, 'MilionMarble'),
                            (11.294, .21, 7.041, 'MilionRoad'),
                            (11.504, .155, 7.195, 'MilionMarble'),
                            (11.659, .184, 7.30, 'MilionMarble')):
        inside = 5.461
        width = 1.315 + (edge - 7.041) * 1.133
        edge -= SETBACK
        for side in range(4):
            # Square butt joints rather than coincident blocks at corners.
            a = p.sub(a=90 * side)
            a.box(mat, (edge - inside) / 2, (inside + edge) / 2, z,
                  edge + inside, edge - inside, h, .011, c=.917, offset=True)
            # Each course breaks forward over the same shaft axis. Join
            # the return at the arris of the recessed run, with a fine
            # bevelled seam instead of coincident horizontal surfaces.
            for s in SIDES:
                d = SETBACK + .009
                a.box(mat, s * OUTER_AXIS, edge + SETBACK - d / 2, z, width,
                      d, h, .011, c=.894, offset=True)
    def sector(k):
        angle = k * pi / 48
        edge = 7.278 - SETBACK
        return (4.002 * sin(angle), 4.002 * cos(angle)), (edge * k / 12, edge)

    for side in range(4):
        a = p.sub(a=90 * side)
        # Keep each end tooth on its own stone, including at the corner.
        teeth = [(i * .38, 7.08 - SETBACK) for i in range(-11, 12)]
        for s in SIDES:
            teeth.extend((s * (OUTER_AXIS + i * .363), 7.08) for i in (-1.5, -.5, .5, 1.5))
            teeth.extend((s * x, 7.08 - SETBACK) for x in (6.159, 6.512))
        for x, y in teeth:
            a.box('MilionMarble', x, y, 11.287, .231, .304, .222,
                  .015, c=.882, chip=.72, offset=True)
        a.box('MilionMarble', 6.824, 6.824, 11.287, .251, .251, .222, .013, c=.873)
        fascia(a, side)
        # Retain the marble underside of the four eaves. The upper skin
        # slopes independently of this through annulus.
        for j in range(-12, 12):
            inner0, outer0 = sector(j)
            inner1, outer1 = sector(j + 1)
            loop = [inner0, inner1, outer1, outer0]
            a.face('MilionMarble', [(*v, CORNICE - .007) for v in loop[::-1]], .793)
    for side in range(4):
        a, b = p.sub(a=90 * side), q.sub(a=90 * side)
        for i in range(-8, 8):
            lead_panel(a, b, side, i)
        parapet(a, b, side)


# Both claddings use the same physical axes. +U crosses a sheet and +V
# follows the fall. Breaks in the grain occur at folded joints only.
LEAD = 'MilionRoofLead'
GOLD = 'MilionRoofGold'
SHOULDER = 4.32
EAVES = 6.22
GUTTER = 6.46
CAP = 4.185
CAP_FOOT = 12.902
CAP_RISE = 3.222


def between(a, b, t):
    return tuple(x + t * (y - x) for x, y in zip(a, b))


def lead_panel(a, q, side, i):
    # The outer edge of each tapered bay ends at a square gutter. Behind
    # the imperial pair the gutter detours around their stone foundation.
    def edge(j):
        angle = j * pi / 32
        notch = .613 if side == 3 and abs(j) <= 3 else 0.
        top = (SHOULDER * sin(angle), SHOULDER * cos(angle), 12.358)
        toe = (j * EAVES / 8, EAVES - notch, ROOF + .009)
        return top, toe

    left, right = edge(i), edge(i + 1)
    hi, lo = left
    hi1, lo1 = right
    q.face('Collision', [hi, hi1, lo1, lo])
    q.face('Collision', [lo, lo1, (lo1[0] * GUTTER / EAVES, GUTTER, 11.883),
                         (lo[0] * GUTTER / EAVES, GUTTER, 11.883)])
    length = .5 * sum(hypot(*(v - u for u, v in zip(*line))) for line in (left, right))
    # Stagger transverse laps so the corners of four sheets never meet.
    count = max(2, int(length / 1.45 + .8))
    cuts = [0.] + [(k + (.119 if i % 2 else -.119)) / count for k in range(1, count)] + [1.]
    for low, high in zip(cuts, cuts[1:]):
        t0, t1 = (between(*line, low) for line in (left, right))
        b0, b1 = (between(*line, high) for line in (left, right))
        u, v = a.rng.random(), a.rng.random()
        w0 = hypot(t1[0] - t0[0], t1[1] - t0[1]) / 2.4
        w1 = hypot(b1[0] - b0[0], b1[1] - b0[1]) / 2.4
        end = v + (high - low) * length / 3.
        a.face(LEAD, [t0, t1, b1, b0], a.rng.uniform(.785, .941),
               uv=[(u, v), (u + w0, v), (u + w1, end), (u, end)])
        if high < 1.:
            a.rod(LEAD, b0, b1, .012, n=6, c=.719)
    # A batten roll running down the fall, wider at the four hips.
    a.rod(LEAD, hi, lo, .043 if i == -8 else .027, n=8, c=.751)
    # Turn the outer edge down over the lined channel. Its floor falls
    # a little towards the two outlets on each elevation.
    def invert(x):
        return 11.868 + .004 * abs(abs(x) - 3.65)

    sill0, sill1 = [(x * GUTTER / EAVES, GUTTER, invert(x)) for x in (lo[0], lo1[0])]
    drip0, drip1 = [(x, y, invert(x) + .005) for x, y, _ in (lo, lo1)]
    a.face(LEAD, [lo, lo1, drip1, drip0], .774)
    a.face(LEAD, [drip0, drip1, sill1, sill0], .647)


def outlet(a, x):
    # A short open lead-lined chute through the stone curb, thrown clear of
    # the cornice. The dark mouth is a real recess underneath a marble cap.
    b = a.sub(x, 6.394)
    b.box('MilionMarble', 0., .665, 11.716, .284, .382, .13, .013, c=.832)
    b.box('MilionRoad', 0., .651, 11.654, .225, .251, .069, .014, c=.884)
    for s in SIDES:
        b.box('MilionMarble', s * .103, .423, 11.813, .044, .853, .131, .009, c=.875)
    b.face(LEAD, [(-.087, 0., 11.866), (.087, 0., 11.866),
                  (.087, .861, 11.852), (-.087, .861, 11.852)], .595)
    b.face('MilionBronze', [(-.087, .861, 11.852), (.087, .861, 11.852),
                            (.087, .861, 11.798), (-.087, .861, 11.798)], .763)


def parapet(a, q, side):
    # The pale sill, coursed ashlar and water-shedding coping are separate
    # members. A short return advances above each of the eight capitals.
    def block(x, w, advance, spans_drain):
        def stone(mat, z, inner, outer, h, lip, shade):
            deep = outer + advance - inner
            a.box(mat, x, inner + deep / 2, z, w - .008, deep, h, lip,
                  c=shade, chip=.48, offset=True)

        if not spans_drain:
            stone('MilionRoad', 11.831, 6.392, 6.966, .117, .012, .845)
            stone('MilionMarble', 11.935, 6.441, 6.876, .218, .011,
                  a.rng.uniform(.794, .913))
        else:
            outlet(a, x)
        stone('MilionMarble', 12.141, 6.402, 6.947, .111, .017, .903)
        a.box('MilionRoad', x, 6.673 + advance / 2, 12.16, w, .537 + advance, .067, c=.668)
        q.box('Collision', x, (6.402 + 6.947 + advance) / 2, 11.834, w, .545 + advance, .418)

    for sign in SIDES:
        if side != 3:
            block(.946 * sign, 1.892, 0., False)
        for x0, x1 in ((1.892, 3.531), (3.531, 3.774), (3.774, 4.561),
                       (4.561, 6.035), (6.035, 6.392)):
            block(sign * (x0 + x1) / 2, x1 - x0, .263 if x0 == 4.561 else 0., x0 == 3.531)
    # A single corner stone belongs to the face on its right.
    a.box('MilionMarble', 6.678, 6.678, 11.83, .569, .569, .323, .016, c=.836, chip=.67)
    a.box('MilionMarble', 6.678, 6.678, 12.142, .568, .568, .11, .014, c=.899)
    q.box('Collision', 6.678, 6.678, 11.83, .568, .568, .422)
    a.box('MilionRoad', 6.666, 6.666, 12.16, .577, .577, .063, c=.68)
    if side == 3:
        # The statue group and its datum are retained. Extend its foundation
        # under the old pedestal, all the way back to the diverted gutter.
        a.box('MilionMarble', 0, 6.397, 11.807, 3.781, 1.482, .107, .012, c=.854)
        q.box('Collision', 0, 6.397, 11.809, 3.78, 1.482, .101)


def drum_base(p):
    # Sloping flashing under the first fillet, then a low ring of individually
    # jointed stone rather than a glazed drum. All profiles are open in the
    # middle so that the original intrados remains visible from the street.
    def course(mat, profile, shade):
        p.lathe(mat, 0, 0, 0, profile, 96, caps=False, c=shade)

    course(LEAD, [(11.945, 3.981), (12.299, 4.391), (12.335, 4.548),
                  (12.406, 4.508), (12.441, 4.332)], .727)
    course('MilionMarble', [(12.372, 4.342), (12.411, 4.505), (12.455, 4.542),
                            (12.508, 4.509), (12.535, 4.398), (12.568, 4.345)], .901)
    course('MilionRoad', [(12.522, 4.294), (12.781, 4.294)], .684)
    for k in range(32):
        p.lathe('MilionMarble', 0, 0, 0, [(12.532, 4.277), (12.566, 4.343),
                (12.758, 4.343), (12.791, 4.282)], 3, c=p.rng.uniform(.792, .925),
                caps=False, a=k * 11.25 + .074, span=11.102, phase=p.rng.random())
    course('MilionMarble', [(12.741, 4.274), (12.774, 4.371), (12.804, 4.435),
                            (12.875, 4.435), (12.912, 4.35), (12.912, 4.109)], .92)
    course('MilionBronze', [(12.878, 4.212), (12.903, 4.348),
                            (12.963, 4.348), (12.980, 4.14)], .787)
    course(GOLD, [(12.967, 4.174), (12.984, 4.261), (13.028, 4.261),
                  (13.040, 4.15)], .813)


def gilded_cap(p, q):
    drum_base(p)
    # Panels are measured along the meridian. All courses share their ring
    # vertices, even where two strips marry into one nearer the crown.
    profile = []
    distance = 0.
    for j in range(24):
        t = j * pi / 48
        z, r = CAP_FOOT + CAP_RISE * sin(t), CAP * cos(t)
        if j:
            distance += hypot(z - profile[-1][0], r - profile[-1][1])
        profile.append((z, r, distance, unit((CAP_RISE * cos(t), CAP * sin(t)))))

    for start, stop, strips in ((0, 5, 32), (5, 10, 32), (10, 15, 32),
                                (15, 19, 16), (19, 23, 16)):
        width = 96 // strips
        for i in range(strips):
            tone = p.rng.uniform(.834, .945)
            u, v = p.rng.random(), p.rng.random()
            panel = p.sub(a=i * 360 / strips)
            last, roll = None, None
            for z, r, length, (nx, nz) in profile[start:stop+1]:
                row = []
                for k in range(width + 1):
                    phi = k * tau / 96
                    c, s = cos(phi), sin(phi)
                    row.append(((c * r, s * r, z), (c * nx, s * nx, nz),
                                (u + (phi - pi / strips) * r / 2.,
                                 v + (profile[stop][2] - length) / 2.4)))
                if last:
                    for k in range(width):
                        points, ns, uv = zip(last[k], last[k+1], row[k+1], row[k])
                        panel.face(GOLD, points, tone, normal=ns, uv=uv)
                last = row
                # Narrow folds in the same alloy catch alternating light
                # and shadow without striping the cap with dark bronze.
                fold = [(r + nx * d, y, z + nz * d) for y, d in
                        ((-.027, -.002), (-.013, .03), (.012, .03), (.027, -.002))]
                if roll:
                    for k in range(3):
                        panel.face(GOLD, [roll[k], roll[k+1], fold[k+1], fold[k]],
                                   (.711, .987, .774)[k])
                roll = fold
        if stop < 23:
            z, r, _, (nx, nz) = profile[stop]
            seam = [(z + nz * d + nx * h, r + nx * d - nz * h)
                    for h, d in ((-.017, -.002), (-.013, .017), (.017, -.001))]
            p.lathe(GOLD, 0, 0, 0, seam, 96, .798, caps=False, smooth=False)
    # A shallow spun cap seals the last collar. Keep the original overall
    # height and the cross between the figures as the only skyline emblem.
    p.lathe('MilionBronze', 0, 0, 0, [(16.068, .443), (16.107, .502), (16.148, .502),
            (16.175, .421), (16.175, .374)], 40, c=.807, caps=False)
    p.lathe(GOLD, 0, 0, 0, [(16.136, .418), (16.183, .428), (16.226, .397),
            (16.299, .327), (16.351, .237), (16.387, .124), (16.398, 0.)], 40, caps=False)
    # Join each two bays of the shoulder to three chords of the projecting
    # stonework. A full square lid would pass through the hollow crossing.
    def rim(k, n, r, z):
        return r * cos(k * tau / n), r * sin(k * tau / n), z

    for i in range(32):
        a, b, c = [rim(i * 2 + j, 64, SHOULDER, 12.358) for j in range(3)]
        d, e, f, g = [rim(i * 3 + j, 96, 4.542, 12.455) for j in range(4)]
        q.face('Collision', [a, b, e, d])
        q.face('Collision', [b, f, e])
        q.face('Collision', [b, c, g, f])
    q.lathe('Collision', 0, 0, 0, [(12.455, 4.542), (12.522, 4.435),
            (12.875, 4.435), (12.912, 4.348), (12.963, 4.348),
            (13.028, 4.261), (13.04, 4.182),
            *[(profile[j][0], profile[j][1]) for j in (1, 2, 3, 4, 5, 6, 8, 10,
                12, 14, 16, 18, 20, 22)], (16.141, .498), (16.229, .401),
            (16.363, .21), (16.398, 0.)], 96, caps=False)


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
    bronze, gold = 'MilionCasting', 'MilionGilding'
    x = .864 * side
    a = p.sub(x)
    hem = .079 if veil else .283
    for s in SIDES:
        dx = s * .145
        a.rod('MilionBronze', (dx, .096, .078), (dx, .01, .607), .091, n=12, end=1.23)
        drapery(a, bronze, [(-.011, dx + .011 * s, .122, .098, .202, 0),
                (.043, dx + .012 * s, .134, .106, .207, 0),
                (.103, dx + .01 * s, .129, .099, .193, 0),
                (.182, dx, .062, .09, .093, 0)], count=14)
    # A mantle hanging behind the right shoulder links the high-relief
    # figure to its plinth. The other arm stays free to hold the cross.
    drapery(a, 'MilionBronze', [(.022, side * .087, -.198, .364, .145, .061),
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
        h.rod('MilionBronze', (s * .014, .139, .198), (s * .098, .105, .19), .012, n=7)
        h.rod(gold, (s * .141, .027, .307), (s * .147, .045, .128), .012, n=7)
        h.round(gold, s * .146, .044, .103, .022, .045, 8)
    h.rod(bronze, (0, .13, .205), (0, .161, .124), .015, n=7, end=1.437)
    h.rod('MilionBronze', (-.047, .141, .078), (.047, .141, .078), .008, n=6)
    if veil:
        drapery(h, 'MilionBronze', [(-.31, 0, -.167, .309, .123, .067),
                (-.056, 0, -.107, .172, .14, .061), (.229, 0, -.065, .152, .129, .021),
                (.324, 0, -.021, .091, .081, 0)], 11, 28)
    h.lathe(gold, 0, 0, 0, [(.238, .157), (.262, .176), (.294, .169),
            (.336 if veil else .309, .181), (.364, .112), (.389, 0.)], 22, c=.881)
    for t in range(10):
        h.round(gold, .169 * sin(t * tau / 10), .169 * cos(t * tau / 10),
                .294, .024, .058 if veil else .04, n=8)


def founders(p, q):
    # The east-facing order is seen from the gate of the Augustaion.
    p.box('MilionMarble', 0, 6.457, ROOF - .024, 3.73, 1.316, .174, .029, c=.883, chip=.672)
    p.box('MilionBronze', 0, 6.457, ROOF + .132, 3.475, 1.198, .179, .023, c=.862)
    p.box('MilionGilding', 0, 6.453, ROOF + .302, 3.59, 1.234, .067, .013, c=.822)
    a = p.sub(0, 6.463, ROOF + .362)
    q.box('Collision', 0, 6.457, ROOF, 3.647, 1.278, .364)
    q.box('Collision', 0, 6.541, ROOF + .354, .181, .113, 2.91)
    for s in SIDES:
        effigy(a, s)
        q.drum('Collision', s * .864, 6.463, ROOF + .356, .387, 2.356, 12)
    a.drum('MilionBronze', 0, .08, 0, .252, .164, 20, top=.184)
    a.profile('MilionGilding', [(-.144, .143), (.144, .143), (.065, 1.458),
              (.071, 2.067), (.642, 1.984), (.642, 2.286), (.072, 2.202),
              (.142, 2.865), (-.142, 2.865), (-.072, 2.202), (-.642, 2.286),
              (-.642, 1.984), (-.071, 2.067), (-.065, 1.458)], .078, .104)
    for x, z, r in ((0, 2.137, .128), (.642, 2.137, .068), (-.642, 2.137, .068),
                    (0, 2.851, .076)):
        a.rod('MilionGilding', (x, .005, z), (x, .155, z), r, n=16)
        a.rod('MilionBronze', (x, .148, z), (x, .175, z), .66 * r, n=16)


def build():
    register()
    spring_order()
    site = Frame(None, *CENTRE, YAW)
    p = site.sub(mesh=Piece('Milion'))
    q = site.sub(mesh=Piece('Milion_Body', 'Proxy'))
    pavement(p, q)
    for i in range(4):
        a, b = p.sub(a=90 * i), q.sub(a=90 * i)
        pier(a, b)
        for side in SIDES:
            order(a, b, side, i)
            return_wall(a, side, i)
            spandrel_leaf(a, side, i)
        barrel(a, b)
        pendentive(a)
    crossing(p, q)
    entablature(p, q)
    gilded_cap(p, q)
    founders(p.sub(a=270), q.sub(a=270))
    # Keep the lamp, light and route clearances at the established locus.
    p.instance('SpindleLamp', 0, 0, 4.681, 0., 3.2, limit=76.)
    p.rod('MilionBronze', (0, 0, 5.809), (0, 0, 13.627), .021, n=9)
    p.lathe('MilionGilding', 0, 0, 13.596, [(-.206, .076), (-.144, .059),
            (-.08, .181), (-.031, .284), (.016, .313)], n=24)
    lamp(p.pt(0, 0, 5.63), 'Oil', 123., 731, 2440)
    p.mesh.save()
    q.mesh.save()
