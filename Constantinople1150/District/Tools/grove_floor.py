"""A graded terrace, cart lane and footpaths for the imagined Mangana grove.

All artwork is procedural. Three soils share the same silty substrate, pores,
stems and quartz at identical texel positions. Broad changes of ground cover,
wheel wear and the house paths are painted in local metres on the mesh.
The litter and exposed stones have their own silhouettes above that flat
grade. The open stair is a real cut in both the grade and its walk surface.
"""
from math import sin
import sys

import cv2
import numpy as np

from grove_crypt import OPENING
from stonework import Piece, seedfor
from grove_site import LOCAL, X, Y, Z


_TILE = 2.93
_SOIL = 'GroveWoodland'
_GRIT = 'GroveCartGrit'
_EDGE = 'GroveLeafVerge'
_LEAF = 'GroveFallenLeaf'


def centre(y):
    """Centreline of the cart lane in metres, relative to the crypt door."""
    if np.isscalar(y):
        return 3.1 * sin(y*.098) * min(1., max(0., -y/15.))
    y = np.asarray(y)
    return 3.1*np.sin(.098*y)*np.clip(-y/15., 0., 1.)


def _smooth(x):
    a = np.clip(x, 0., 1.)
    return a*a*(3.-2.*a)


def _mix(a, b, amount):
    return a + (b-a)*amount[..., None]


def _pack(colour, height, ao, rough, strength, repeat):
    from finishes import norm
    rgb = np.clip(colour, 16, 234).astype('u1')
    arm = np.dstack((ao, rough, np.zeros_like(ao)))
    return rgb, norm(height, strength), np.clip(arm, 0, 255).astype('u1'), repeat


def _chips(rng, n, count, radius):
    """Individual irregular flints. Wrapped distance to the rim gives relief."""
    shapes = np.zeros((n, n), 'u1')
    angles = np.arange(7) * (2.*np.pi/7)
    for i in range(count):
        a = rng.uniform(0, 2*np.pi)
        s, c = np.sin(a), np.cos(a)
        t = angles + rng.uniform(-.21, .21, 7)
        r = n/_TILE * (.004 + radius*rng.random()**2) * rng.uniform(.64, 1.18, 7)
        u, v = r*np.cos(t), r*np.sin(t)*rng.uniform(.44, .98)
        p = np.rint(rng.random(2)*n + np.column_stack((u*c-v*s, v*c+u*s))).astype('i')
        tone = int(rng.integers(1, 256))
        lx, ly = p.min(axis=0)
        hx, hy = p.max(axis=0)
        for dx in ((0, n) if lx < 0 else (0, -n) if hx >= n else (0,)):
            for dy in ((0, n) if ly < 0 else (0, -n) if hy >= n else (0,)):
                cv2.fillConvexPoly(shapes, p + np.array([dx, dy], 'i'), tone)
    pad = max(4, int(.08*n/_TILE))
    margin = np.pad((shapes > 0).astype('u1'), pad, mode='wrap')
    edge = cv2.distanceTransform(margin, cv2.DIST_L2, 5)[pad:-pad, pad:-pad]
    return edge * (1024./n), shapes.astype('f')/255.


def _leaf_surface(x, y, grain):
    """Curled blade with a sunken rib and arching, irregular side veins."""
    rib = np.abs(y)
    mid = _smooth(1.-rib*22.)
    vein = np.abs(((x*8.8 - rib*1.2 - .51*rib*rib + .05*grain) % 1.) - .5)
    vein = _smooth(1.-vein*11.) * (1.-.78*rib)
    value = 13.*np.sin(x*7.1 + y*1.4) + 7.*grain - 17.*rib
    value += 19.*mid + 16.*vein + 5.*np.sin(21.*x + 2.*y)
    height = .47*mid + .23*vein + .1*grain - .7*rib
    return value, height


def _litter(rng, rgb, height, rough, ao, grain, cover):
    # Wind throws leaves into little piles and
    # draws broken twigs across them. The stamp coordinates wrap in both axes.
    n = len(grain)
    count = 278 if cover else 39
    centres = rng.uniform(0., n, (46, 2))
    for i in range(count):
        twig = i % 4 == 1
        width = rng.uniform(.003, .007) if twig else rng.uniform(.016, .047)
        length = rng.uniform(.062, .231) if twig else rng.uniform(.047, .133)
        length *= n/_TILE
        width *= n/_TILE
        span = int(np.ceil(.68*length + .5*width))
        a, b = centres[i % len(centres)] + rng.normal(0, n*.051, 2)
        angle = rng.uniform(0., 2*np.pi)
        s, c = np.sin(angle), np.cos(angle)
        j, k = np.mgrid[-span:span+1, -span:span+1]
        x = .5 + (k*c + j*s)/length
        y = (k*s - j*c) * (2./width) + .33*np.sin(x*5.)
        if twig:
            contour = .64 + .41*x
        else:
            contour = np.maximum(0., 4.*x*(1.-x))**.64
            contour *= 1.08-.21*x+.077*np.sin(43.*x+.1*y)
        mask = (x > 0.) & (x < 1.) & (np.abs(y) < contour)
        idx = ((int(b)+j[mask]) % n, (int(a)+k[mask]) % n)
        if not len(idx[0]):
            continue
        blade = rng.choice(((151,123,71), (158,132,89), (120,107,68),
                            (119,96,66), (183,146,91), (109,107,62)))
        g = grain[idx]
        if twig:
            blade = np.array((96, 77, 58))
            value, relief = 9.*g + 12.*np.abs(y[mask]), .33*g
        else:
            value, relief = _leaf_surface(x[mask], y[mask], g)
        coverage = np.clip(.86+.16*g, .1, 1.)
        if i >= 39:
            coverage *= cover
        stain = blade + rng.uniform(-16., 13.) + value[:, None]
        rgb[idx] = _mix(rgb[idx], stain, coverage)
        height[idx] += (1.02 + relief) * coverage
        rough[idx] = 182. + 11.*g
        ao[idx] += 6.*coverage


def make(key, n):
    """Produce wrapped sRGB, +Y tangent normal, ARM, and repeat in metres."""
    rng = np.random.default_rng(seedfor('Grove loam v1'))
    y, x = (np.indices((n, n), dtype='f')+.5)/n

    def noise(rate):
        grid = rng.standard_normal((rate, rate), dtype='f')
        return cv2.remap(grid, rate*x, rate*y, cv2.INTER_CUBIC,
                         borderMode=cv2.BORDER_WRAP)

    if key == 'leaf':
        grain = .7*noise(14)+.55*noise(39)+.55*noise(83)+.41*noise(178)
        value, height = _leaf_surface(x, 2.*y-1., grain)
        stain = _smooth(-.11-.6*noise(12)-.28*grain)
        # Bleed the four cut edges back into a shared colour for mipmaps.
        edge = _smooth(24.*np.minimum(.5-np.abs(x-.5), .5-np.abs(y-.5)))
        rgb = np.array((207, 185, 138), 'f') + (edge*(value - 46.*stain))[..., None]
        return _pack(rgb, edge*(height-.2*stain), 246+3.*grain-19.*stain, 183+9.*grain,
                     .82, (.12, .05))

    cover = {'gravel': 0., 'verge': .49, 'forest': 1.}[key]
    clod = .71*noise(9) + .54*noise(17) + .32*noise(42)
    wet = _smooth(.21 + .4*noise(5) + .33*clod)
    sand = .57*noise(87) + .72*noise(176) + .4*noise(291)
    grain = .72*noise(469) + .57*noise(863) + .39*noise(1302)
    pore = _smooth((-grain-.58*sand-1.25)*1.83)
    fleck = _smooth((grain+.35*sand-1.34)*1.43)
    tone = 5.7*clod + 8.8*sand + 10.*grain - 22.*pore + 13.*fleck - 16.*wet
    rgb = np.array((152, 137, 110), 'f') + tone[..., None]
    height = .49*clod + .46*sand + .32*grain - .55*pore + .39*fleck
    ao = 241. + 6.*grain + 7.*sand - 38.*pore
    rough = 221. - 33.*wet + 8.*grain - 6.*sand

    # Sharing the soil underneath the aggregate means the footpath can
    # fray into woodland across many small triangles without a painted seam.
    edge, hue = _chips(rng, n, 1580, .017)
    stone = _smooth((edge+.18*grain)/1.76)
    rim = _smooth(edge/.68) * (1.-_smooth(edge/3.1))
    if cover < 1.:
        chips = np.random.default_rng(seedfor('Grove grit'))
        extra, tint = _chips(chips, n, 2630, .026)
        hue = np.where(extra > edge, tint, hue)
        full = np.maximum(edge, extra)
        stone = cover*stone + (1.-cover)*_smooth((full+.18*grain)/1.76)
        rim = cover*rim + (1.-cover)*_smooth(full/.68)*(1.-_smooth(full/3.1))
        edge = cover*edge + (1.-cover)*full
    rock = _mix(np.array((104, 101, 92), 'f'), np.array((199, 188, 155), 'f'), hue)
    rock += (7.*sand + 6.*grain - 20.*rim - 14.*wet)[..., None]
    rgb = _mix(rgb, rock, stone)
    height += stone*(.8+.98*hue) + np.minimum(edge*.28, 1.49) - .41*rim
    rough += -21.*stone + 6.*rim
    ao += -36.*rim + 7.*stone

    # Hummocks break up into individual moss cushions and tiny green shoots.
    plush = .63*noise(25) + .41*noise(51) + .44*sand
    tufts = _smooth(.55 + .59*grain + .26*plush)
    moss = _smooth(.73*wet + .54*clod + .61*plush + .21*grain - .32)
    moss *= (.055+.875*cover) * (1.-.78*stone)
    green = _mix(np.array((73, 83, 52), 'f'), np.array((133, 149, 77), 'f'),
                 _smooth(.42 + .24*plush + .47*tufts))
    rgb = _mix(rgb, green + (10.*grain - 9.*wet)[..., None], moss)
    height += (1.37+1.3*tufts)*moss
    rough += (6.+11.*tufts)*moss
    ao += 16.*moss*(tufts-1.)
    _litter(rng, rgb, height, rough, ao, grain, cover)
    return _pack(rgb, height, ao, rough, n*(.433/1024), (_TILE, _TILE))


def _routes(points, paths):
    """Offsets to the whole continuous lane and to each capped polyline."""
    x, y = points.T
    dx = x - centre(y)
    main = np.hypot(dx, np.maximum(0., y)) - 2.15 - .65*_smooth(-y/18.)
    branch = np.full(x.shape, 6.)
    for route in paths:
        for (x0, y0), (x1, y1) in zip(route, route[1:]):
            take = ((x > min(x0, x1)-6.) & (x < max(x0, x1)+6.) &
                    (y > min(y0, y1)-6.) & (y < max(y0, y1)+6.))
            u, v = x[take]-x0, y[take]-y0
            a, b = x1-x0, y1-y0
            t = np.clip((u*a+v*b)/max(a*a+b*b, 1.e-10), 0., 1.)
            branch[take] = np.minimum(branch[take], np.hypot(u-t*a, v-t*b)-.85)
    return main, branch, dx


def _ring(left, front, right, rear, step):
    """Ordered axis-aligned boundary with corner vertices shared exactly."""
    xy = np.array([(left, front), (right, front), (right, rear), (left, rear)], float)
    return np.vstack([np.linspace(a, b, int(np.ceil(np.linalg.norm(a-b)/step)),
                                  endpoint=False)
                      for a, b in zip(xy, np.roll(xy, -1, 0))])


def _cut(points, faces):
    """Both triangulations have actual edges on the four stair boundaries."""
    half, near, far = OPENING
    x, y = points[faces].mean(axis=1).T
    faces = faces[(np.abs(x) >= half) | (y <= near) | (y >= far)]
    left, front, right, rear = LOCAL
    a, b, c = points[faces].transpose(1, 0, 2)
    area = ((b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1]) - (b[:, 1]-a[:, 1])*(c[:, 0]-a[:, 0]))*.5
    expected = (right-left)*(rear-front) - 2.*half*(far-near)
    if (area <= 0.).any() or abs(area.sum()-expected) > .00001:
        raise ValueError('Incorrect Mangana grove ground coverage')
    return faces


def _grade(paths):
    from scipy.spatial import Delaunay

    left, front, right, rear = LOCAL
    half, near, far = OPENING
    hole = _ring(-half, near, half, far, .27)
    rng = np.random.default_rng(seedfor('Grove grade'))
    # The inside exclusion margin exceeds every stair edge's diametral
    # radius. These edges remain in the triangulation independently of
    # where a new house path lands. The whole patch is a single surface.
    groups = [hole, _ring(*LOCAL, .44)]
    for step, lo, hi in ((1.01, 2.4, np.inf), (.41, .65, 2.4), (.184, -np.inf, .65)):
        grid = np.mgrid[left+step*.5:right:step, front+step*.5:rear:step]
        pts = grid.reshape(2, -1).T
        pts += rng.uniform(-.195*step, .195*step, pts.shape)
        x, y = pts.T
        keep = ((np.abs(x) > half+.18) | (y < near-.18) | (y > far+.18))
        pts = pts[keep & (x > left+.16) & (x < right-.16) &
                  (y > front+.16) & (y < rear-.16)]
        main, side, _ = _routes(pts, paths)
        dist = np.minimum(main, side)
        groups.append(pts[(dist > lo) & (dist <= hi)])
    points = np.vstack(groups)
    faces = _cut(points, Delaunay(points).simplices)
    # Every corner and intermediate edge of the aperture has a single
    # adjacent ground triangle. In particular no edge spans an open corner.
    edges = faces[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2)
    edge_ids = edges[(edges < len(hole)).all(axis=1)]
    if (len(edge_ids) != len(hole) or
            np.any((edge_ids[:, 0]-edge_ids[:, 1]) % len(hole) != 1)):
        raise ValueError('Ground crossed the Mangana grove stair')
    return points, faces


def _walk():
    # No clutter or tessellation in the collision proxy. The same Z=0 is
    # maintained under every footpath right up to the first stone tread.
    left, front, right, rear = LOCAL
    half, near, far = OPENING
    u, v = np.meshgrid([left, -half, half, right], [front, near, far, rear])
    points = np.column_stack((u.ravel(), v.ravel()))
    cell = np.arange(16).reshape(4, 4)[:-1, :-1].reshape(-1, 1)
    faces = np.vstack((cell + [0, 1, 4], cell + [4, 1, 5]))
    return points, _cut(points, faces)


def _surface(points, faces, paths):
    rng = np.random.default_rng(seedfor('Grove earth pigments'))
    x, y = points.astype('f').T
    l, f, r, b = LOCAL

    def patch(span):
        shape = (int((b-f)/span)+6, int((r-l)/span)+6)
        grid = rng.standard_normal(shape, dtype='f')
        # A long list of points can exceed OpenCV's image width limit.
        u, v = (x-l)/span+2., (y-f)/span+2.
        return np.concatenate([cv2.remap(grid, i, j, cv2.INTER_CUBIC).ravel()
                               for i, j in zip(np.array_split(u, 1+len(u)//24000),
                                               np.array_split(v, 1+len(v)//24000))])

    # Break the texture repeat with continuous changes in direction and
    # spacing, retaining a positive UV Jacobian at street and canopy scale.
    u = .926*x + .378*y + .28*np.sin(.74*x+.34*y) + .17*np.sin(1.37*y-.22*x)
    v = .926*y - .378*x + .52*np.sin(.34*x-.26*y) + .23*np.cos(.66*x+1.16*y)
    uv = np.column_stack((u, v))/_TILE
    lane, side, dx = _routes(points, paths)
    soil = .71*patch(8.9) + .46*patch(3.8) + .31*patch(1.4)
    leaf = .75*patch(1.85) + .38*patch(.58) + .24*patch(.32)
    grit = patch(.23)
    meander = .16*leaf + .082*grit + .072*soil
    road = lane + meander*_smooth(-y/3.5)
    track = side + .52*meander
    shoulder = np.minimum(road, track)
    wear = np.maximum(_smooth(.5-road/.99), _smooth(.5-track/.57))
    wash = _smooth(.61+soil*.54+leaf*.31)
    moss = _smooth(.45-.42*soil+.44*leaf-.1*grit)
    field = _mix(np.array((121, 83, 70)), np.array((189, 163, 130)), wash)
    field = _mix(field, np.array((74, 157, 76)), moss)
    field += (13.*leaf + 7.*grit)[:, None]

    # Faint paired strips where carts have compacted the earth, wandering
    # and dissolving in the grit before the narrower foot approach.
    run = np.abs(dx + .078*np.sin(.47*y) + .037*grit)
    wheel = np.exp(-((run-.84)/.196)**2)*_smooth(-y/9.)*_smooth(.74+.58*leaf)
    centre_weed = np.exp(-(run/.37)**2)*_smooth(.19-.55*soil+.37*leaf)*_smooth(-y/8.)
    road_tint = _mix(np.array((169, 157, 134)), np.array((236, 234, 215)), wash)
    road_tint += (13.*leaf + 8.*grit - 17.*wheel)[:, None]
    road_tint += centre_weed[:, None]*[-64., -31., -51.]
    road_tint -= ((road > track)*.07*wash)[:, None]*[170., 150., 140.]
    tone = _mix(field, road_tint, wear)
    # Recover the lighter upland greens as the forest meets the peninsula.
    edge = np.minimum.reduce([x-l, r-x, y-f, b-y])
    fade = (1.-_smooth(edge/6.7))*(1.-wear)
    tone = _mix(tone, np.array((184, 228, 117)) + 22.*soil[:, None], fade)
    rgba = np.column_stack((np.clip(tone, 38., 255.), np.full(len(x), 255))).astype('u1')
    # Sparse woodland intrusions along the ragged edge. Vertex tints and
    # the common mineral layer remain continuous across the two sections.
    depth = shoulder[faces].mean(axis=1) + rng.uniform(-.107, .107, len(faces))
    zones = (depth < .37).astype('u1') + (depth < -.33)
    return uv, rgba, zones


def _scatter(rng, paths, leaves):
    """Small drifts biased toward the lee of each winding verge."""
    left, front, right, rear = LOCAL
    n = 481 if leaves else 302
    broad = rng.uniform((left, front), (right, rear), size=(n, 2))
    y = rng.uniform(front, -.8, n//2)
    x = centre(y) + rng.choice([-1, 1], len(y))*rng.normal(3.05, .93, len(y))
    pockets = np.vstack((broad, np.column_stack((x, y))))
    amounts = rng.integers(2, 10, len(pockets)) if leaves else rng.integers(1, 5, len(pockets))
    pts = np.repeat(pockets, amounts, axis=0)
    pts += rng.normal(0., (.39, .21) if leaves else (.24, .18), pts.shape)
    x, y = pts.T
    keep = (x > left+.25) & (x < right-.25) & (y > front+.25) & (y < rear-.25)
    keep &= (np.abs(x) > 4.75) | (y < -1.) | (y > 11.2)
    for path in paths:
        for u, v in path[::max(1, len(path)-1)]:
            keep &= (x-u)**2 + (y-v)**2 > 1.
    main, side, _ = _routes(pts, paths)
    # Keep the travelled centre largely clean, particularly around doors.
    keep &= (np.minimum(main, side) > -.44) | (rng.random(len(pts)) < .09)
    return pts[keep]


def _debris(mesh, mat, centres, u, v, z, faces, tint, rng, uv=None):
    n, width = u.shape
    theta = rng.uniform(-np.pi, np.pi, (n, 1))
    s, c = np.sin(theta), np.cos(theta)
    x = centres[:, :1] + u*c - v*s
    y = centres[:, 1:2] + u*s + v*c
    pos = np.stack((x, y, z), axis=2)
    if uv is None:
        # Keep one grain across each sunken stone, including the crown.
        uv = pos[:, :, :2]/2.61
    a, b, d = (pos[:, i] for i in np.asarray(faces).T)
    raw = np.cross(b-a, d-a)
    normal = np.zeros_like(pos)
    for face, weight in zip(faces, raw.transpose(1, 0, 2)):
        normal[:, face] += weight[:, None]
    normal /= np.maximum(1.e-10, np.linalg.norm(normal, axis=2, keepdims=True))
    rgba = np.full((n, width, 4), 255, 'u1')
    rgba[:, :, :3] = np.clip(tint, 0, 255)
    tris = np.arange(n)[:, None, None]*width + np.asarray(faces)
    mesh.raw(mat, pos.reshape(-1, 3), normal.reshape(-1, 3), uv.reshape(-1, 2),
             tris.reshape(-1, 3), rgba.reshape(-1, 4))


def _stones(mesh, paths):
    rng = np.random.default_rng(seedfor('Grove flints'))
    pts = _scatter(rng, paths, False)
    n = len(pts)
    radius = .024 + .12*rng.random((n, 1))**2
    angle = (np.arange(7) + rng.uniform(-.18, .18, (n, 7)))*(2.*np.pi/7.)
    edge = radius*rng.uniform(.76, 1.12, angle.shape)
    a = edge*np.cos(angle)
    b = edge*np.sin(angle)*rng.uniform(.51, 1., (n, 1))
    u = np.column_stack((a, .71*a, .085*radius))
    v = np.column_stack((b, .71*b, -.11*radius))
    h = .006 + .16*radius
    z = np.column_stack((np.full_like(a, -.008), h*rng.uniform(.33, .82, a.shape), h))
    faces = []
    for i in range(7):
        j = (i+1) % 7
        faces.extend(((i, j, i+7), (j, j+7, i+7), (i+7, j+7, 14)))
    shade = rng.uniform(119., 251., (n, 1, 1))
    tint = shade * rng.uniform(.88, 1.08, (n, 15, 3))
    tint[:, :7] *= (.54, .62, .42)
    tint[:, 7:14] *= (.88, .91, .77)
    _debris(mesh, 'WardManganaPaving', pts, u, v, z, faces, tint, rng)


def _leaves(mesh, paths):
    rng = np.random.default_rng(seedfor('Grove litter'))
    pts = _scatter(rng, paths, True)
    n = len(pts)
    # Three pairs of shoulders fold up from a curved midrib. Both ends
    # taper to one point and at least one rib vertex meets the substrate.
    x = np.array([0., .22, .22, .22, .51, .51, .51, .79, .79, .79, 1.])
    y = np.array([0., -.71, 0., .71, -1., 0., 1., -.56, 0., .56, 0.])
    length = rng.uniform(.063, .165, (n, 1))
    u = length*(x-.5)
    v = length*rng.uniform(.136, .263, (n, 1))*y*rng.uniform(.86, 1.11, (n, len(y)))
    v += rng.uniform(-.082, .082, (n, 1))*length*np.cos(5.8*x)
    z = length*(rng.uniform(.09, .43, (n, 1))*(x-.51)**2 +
                rng.uniform(.008, .083, (n, 1))*np.abs(y))
    z += rng.uniform(.0006, .0026, (n, 1))
    z[:, 5] = 0.
    faces = [(0, 1, 2), (0, 2, 3), (7, 10, 8), (8, 10, 9)]
    for i in (1, 2, 4, 5):
        faces.extend(((i, i+3, i+1), (i+3, i+4, i+1)))
    tint = rng.choice(((173, 118, 76), (111, 119, 55), (181, 156, 78),
                       (112, 78, 48), (154, 83, 53), (95, 92, 50)), n)
    tone = tint[:, None, :]*rng.uniform(.75, 1.16, (n, len(y), 1))
    uv = np.broadcast_to(np.column_stack((.043+.914*x, .5+.46*y)), (n, len(y), 2))
    _debris(mesh, _LEAF, pts, u, v, z, faces, tone, rng, uv)


def _flat(mesh, mat, xy, faces, uv, rgba=None):
    ids, indices = np.unique(faces.ravel(), return_inverse=True)
    p = np.column_stack((xy[ids], np.zeros(len(ids))))
    normal = np.broadcast_to([0., 0., 1.], p.shape)
    mesh.raw(mat, p, normal, uv[ids], indices.reshape(-1, 3),
             None if rgba is None else rgba[ids])


def build(paths=()):
    """Place the visible floor, scattered detail and matching stair-cut proxy."""
    from district_surfaces import material

    paths = tuple(tuple(route) for route in paths)
    for key, name, size in (('forest', _SOIL, 1024), ('verge', _EDGE, 1024),
                            ('gravel', _GRIT, 1024), ('leaf', _LEAF, 256)):
        material(sys.modules[__name__], key, name, size)

    xy, triangles = _grade(paths)
    uv, rgba, zones = _surface(xy, triangles, paths)
    grade = Piece('GroveForestFloor', df=False)
    for tag, mat in enumerate((_SOIL, _EDGE, _GRIT)):
        _flat(grade, mat, xy, triangles[zones == tag], uv, rgba)
    grade.save(at=(X, Y, Z))

    body = Piece('GroveForestFloorBody', mode='Proxy', cast=False, df=False, nanite=False)
    xy, triangles = _walk()
    _flat(body, 'Collision', xy, triangles, xy)
    body.save(at=(X, Y, Z))

    scatter = Piece('GroveForestLitter', cast=False, df=False)
    _stones(scatter, paths)
    _leaves(scatter, paths)
    scatter.save(at=(X, Y, Z))
