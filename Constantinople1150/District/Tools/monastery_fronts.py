"""Six conjectural domestic fronts for the lane outside Mangana.

The 9 x 7 m shell is centred on its terrace. Local +Y faces the street.
Only the hinged leaf has a different origin. See Docs/ManganaFronts.md.
No actor placements, lighting changes or writes to the source city.
"""
from math import cos, dist, pi, sin
from typing import NamedTuple

import stonework as sw
from mason import Frame, cross, dot, minus, unit
from monastery_front_work import curtain, fittings, loop, WOOD


HINGE = (-.62, 3.56, 0.)
FRONT = 3.5
STOREY = 3.26
DETAIL_LIMIT = 80.


class Front(NamedTuple):
    name: str
    eave: float
    rise: float
    ridge: str
    ground: str
    upper: str
    plinth: str
    tiles: str
    paint: tuple


# One coherent district palette with different render, clay and joinery.
FRONTS = (
    Front('Herbs', 3.67, 1.56, 'offset', 'EarthGreen', '', 'Rubble',
          'WeatheredPans', (124, 185, 159)),
    Front('Lodging', 6.88, 1.64, 'hip', 'FG_Wash', 'ShellWash', 'Blocks',
          'MarlPans', (157, 170, 181)),
    Front('Textiles', 6.46, 1.46, 'long', 'WardManganaPlaster', 'AshWash', 'PaleBrick',
          'UmberPans', (114, 161, 200)),
    Front('Hearth', 3.44, 1.39, 'hip', 'FG_Wash', '', 'Battered',
          'RosePans', (183, 162, 119)),
    Front('Cooper', 3.92, 1.77, 'street', 'WardManganaPlaster', '', 'OldBrick',
          'UmberPans', (148, 158, 145)),
    Front('Linen', 6.73, 1.66, 'offset', 'ShellWash', 'PinkWash', 'Rubble',
          'WeatheredPans', (115, 169, 165)),
)

# Ridge and cover tiles use a different source map from the broad pan field.
# Tint the projecting rims towards the same clay batch as the surface below.
RIMS = {
    'WeatheredPans': (119, 174, 213),
    'UmberPans': (93, 141, 216),
    'MarlPans': (185, 206, 209),
    'RosePans': (185, 157, 174),
}


class Bay(NamedTuple):
    x: float
    sill: float
    width: float
    height: float
    kind: str


# Dimensions are cuts in the wall. In round-headed openings, height
# reaches the spring, and the rise is added separately.
LOWER = (
    (Bay(-2.57, .90, 2.38, 1.42, 'shop'), Bay(2.65, 1.28, 1.02, 1.09, 'casement')),
    (Bay(-2.57, 1.32, 1.15, .87, 'arch'), Bay(2.57, 1.32, 1.15, .87, 'arch')),
    (Bay(-2.68, 1.36, 1.13, 1.01, 'screen'), Bay(2.54, .90, 2.31, 1.45, 'shop')),
    (Bay(-2.64, 1.17, 1.01, 1.03, 'casement'), Bay(2.14, 1.59, .52, .69, 'slit'),
     Bay(3.15, 1.59, .52, .69, 'slit')),
    (Bay(-2.38, 1.55, 1.21, .89, 'bars'), Bay(2.56, .82, 2.45, 1.75, 'shop')),
    (Bay(-2.88, 1.35, .87, .99, 'screen'), Bay(2.45, 1.32, 1.07, 1.12, 'casement')),
)
DOORWAY = Bay(0., .03, 1.51, 2.26, 'door')


def windows(k, face, upper):
    if face == 0:
        if not upper:
            return sorted((*LOWER[k], DOORWAY), key=lambda w: w.x)
        if k == 1:
            return [Bay(x, 3.85, 1.37, 1.35, 'arch') for x in (-2.55, -.85, .85, 2.55)]
        if k == 2:
            return [Bay(x, 4.09, 1., 1.24, kind) for x, kind in zip(
                (-2.91, -.97, .97, 2.91), ('casement', 'screen', 'casement', 'shut'))]
        return [Bay(-2.73, 4.16, 1.14, 1.23, 'shut'),
                Bay(.14, 3.49, 1.35, 2.03, 'casement'),
                Bay(2.67, 4.16, 1.14, 1.23, 'casement')]

    # High vents downstairs and shuttered sleeping rooms above. Both the
    # rear and the flanks have cut reveals, even on a close-set plot.
    if upper:
        xs = (-2.76, 0., 2.76) if face == 2 else (-1.67, 1.67)
        return [Bay(x, 4.23, .93, 1.08, ('shut', 'screen', 'casement')[(face+k+i) % 3])
                for i, x in enumerate(xs)]
    if face == 2:
        return [Bay(-2.64, 1.36, .96, .86, 'bars'),
                Bay(1.91 if k % 2 else 2.67, 1.39, .88, .98, 'shut')]
    x = (-1.62, -.53, .79, 1.36)[(face+k) % 4]
    return [Bay(x, 1.66, .62, .72, 'slit')]


def shutter(p, w, h, sign, angle, paint):
    # In the shut pose each panel spans half the opening. Both its
    # plaster-facing and room-facing sides are visible along this lane.
    leaf = p.sub(sign*(w*.5+.011), .094, .014, -sign*angle)
    width = w*.5+.004
    mid = -sign*width*.5
    for i in range(3):
        colour = tuple(round(c*leaf.rng.uniform(.92, 1.02)) for c in paint)
        leaf.box(WOOD, -sign*width*(i+.5)/3, 0, 0, width/3-.005, .048, h-.028,
                 c=colour, grain=3, offset=True)
    for z in (.15, h-.18):
        leaf.box(WOOD, mid, -.037, z-.035, width-.022, .036, .073, c=.72, grain=1)
        leaf.box('Iron', mid*.69, .027, z-.013, width*.69, .012, .028, c=.61)
        leaf.rod('Iron', (0, 0, z-.049), (0, 0, z+.049), .021, .66, 6)


def lattice(p, w, h):
    # Clip diagonal laths at the four edges of the reveal.
    for s in (-1, 1):
        for j in range(-int(w/.18), int(h/.18)+1):
            lift = j*.18
            left, right = max(0., -lift), min(w, h-lift)
            if right-left > .055:
                p.beam(WOOD, (s*(left-w*.5), -.12+.012*s, left+lift),
                       (s*(right-w*.5), -.12+.012*s, right+lift), .027, .024, c=.88)


def window(p, q, bay, k, index, street, upper):
    """At a local sill. Dark backstop, return, frame and a specific infill."""
    w, h, kind = bay.width, bay.height, bay.kind
    shop = kind == 'shop'
    arch = kind == 'arch'
    rise = .41*w if arch else 0.
    back = -.48 if shop else -.309
    # Let some light reach the low return, while the far lintel and the
    # space behind the curtains remain in deep shadow.
    low, high = (48, 43, 39, 255), (13, 15, 18, 255)
    p.face('Char', [(-w*.5, back, 0), (-w*.5, back, h+rise),
                    (w*.5, back, h+rise), (w*.5, back, 0)], [low, high, high, low])
    if street and kind in ('casement', 'arch') and (upper or k in (0, 3)):
        curtain(q, w, h, index+k)
    sill = WOOD if upper or shop else 'Limestone'
    p.box(sill, 0, -.083, -.102, w+.27, .492, .102, .012, c=.79, grain=1)
    for s in (-1, 1):
        p.box(WOOD, s*(w*.5-.034), -.092, 0, .076, .243, h+.017,
              c=.67, grain=3, offset=True)
    if arch:
        # The curve is a real masonry opening with a set-back spring band.
        q.voussoirs('OldBrick', 0, .014, h, w*.5, .111, .112, n=11,
                    accent='Limestone', every=5, rise=rise, c=.84)
        for s in (-1, 1):
            p.box('Limestone', s*(w*.5+.026), .019, h-.103, .213, .177, .103, .009, .81)
    else:
        p.box(WOOD, 0, -.035, h, w+.32, .224, .142, .012, .727, grain=1)
    if shop:
        # A deep serving aperture with lined returns. The apron, stock and
        # work surface belong to the separate detailed model.
        for s in (-1, 1):
            p.box(WOOD, s*(w*.5-.061), -.225, -.02, .103, .551, h+.02, c=.61, grain=3)
        p.box(WOOD, 0, -.245, h-.08, w, .50, .08, c=.52, grain=1)
        p.box(WOOD, 0, -.241, -.07, w, .479, .061, c=.56, grain=1)
        p.box(WOOD, 0, -.297, .382, w, .285, .064, c=.59, grain=1)
    elif kind in ('slit', 'bars', 'arch') and not upper:
        count = 2 if kind == 'slit' else 5
        for i in range(count):
            x = w*((i+1)/(count+1)-.5)
            p.rod('Iron', (x, -.061, 0), (x, -.061, h), .016, c=.72, n=6)
        p.box('Iron', 0, -.052, h*.62, w-.05, .038, .042, c=.69)
    elif arch:
        p.box(WOOD, 0, -.09, 0, .071, .103, h+rise-.004, c=.66, grain=3)
        p.box(WOOD, 0, -.083, h-.064, w-.08, .109, .064, c=.82, grain=1)
        p.box(WOOD, 0, .011, .201, w, .144, .059, c=.77, grain=1)
        for j in range(-3, 4):
            p.box(WOOD, .17*j, .011, 0, .044, .056, .202, c=.84, grain=3)
    elif kind == 'screen':
        p.box(WOOD, 0, -.072, h*.57, w, .11, .064, c=.72, grain=1)
        p.box(WOOD, 0, -.073, 0, .066, .109, h, c=.72, grain=3)
        lattice(q, w-.066, h)
    else:
        if kind != 'shut':
            p.box(WOOD, 0, -.092, 0, .071, .122, h, c=.72, grain=3)
            p.box(WOOD, 0, -.117, h*.69, w, .076, .066, c=.64, grain=1)
        for s in (-1, 1):
            angle = (123., 153., 72., 161.)[(index+s+k) % 4] if street else 154.
            shutter(p, w, h, s, 0. if kind == 'shut' else angle, FRONTS[k].paint)


def elevation(p, q, k, face, upper, material, bottom, top):
    span = 3.18 if face % 2 else 4.5
    bays = windows(k, face, upper)
    left = -span
    tint = .93 if upper else (.84 if k != 3 else (190, 206, 184))

    def wall(x0, x1, z0, z1):
        p.box(material, (x0+x1)*.5, -.16, z0, x1-x0, .32, z1-z0,
              c=tint, omit=(2,))

    for i, bay in enumerate(bays):
        lo, hi = bay.x-bay.width*.5, bay.x+bay.width*.5
        wall(left, lo, bottom, top)
        if bay.kind != 'door':
            wall(lo, hi, bottom, bay.sill)
            window(p.sub(bay.x, 0, bay.sill), q.sub(bay.x, 0, bay.sill),
                   bay, k, i, face == 0, upper)
        spring = bay.sill+bay.height
        if bay.kind == 'arch':
            p.spandrel(material, bay.x, -.16, spring, bay.width*.5, .32, top,
                       n=18, c=tint, rise=bay.width*.41)
        else:
            wall(lo, hi, spring, top)
        left = hi
    wall(left, span, bottom, top)


def passage(p, q, k):
    # The moving leaf swings through the outward side of this jamb.
    # Give the resident somewhere to disappear, even from an oblique view.
    for s in (-1, 1):
        p.box('Blocks', s*.787, -1.19, .02, .073, 2.34, 2.28, c=.37)
        for y in (-.66, -1.71):
            p.box(WOOD, s*.726, y, .014, .117, .124, 2.288, c=.34, grain=3)
        p.box(WOOD, s*.697, -.146, .016, .149, .253, 2.271, .012, .78, grain=3)
        p.box('Bedrock', s*.727, -.118, -.026, .176, .226, .278, .016, .81)
        for z in (.394, 1.819):
            p.box('Iron', s*.698, -.017, z-.044, .16, .033, .088, .004, .71)
        q.box(WOOD, s*.71, -.022, .255, .078, .034, 2.002,
              .006, c=FRONTS[k].paint, grain=3)
        q.box(WOOD, s*.591, -2.348, .03, .269, .029,
              2.018, c=.14, grain=3)
    q.box(WOOD, 0, -2.348, 2.048, 1.451, .029, .241, c=.13, grain=1)
    p.box('Dark', 0, -2.40, 0, 1.52, .071, 2.32, c=.33)
    p.box(WOOD, 0, -1.197, 2.284, 1.51, 2.394, .102, c=.39)
    p.slab('Bedrock', 0, -1.223, .023, 1.52, 2.347, 1.403, c=.55)
    p.slab('Limestone', 0, .127, .03, 1.633, .606, .145, .013, c=.84, chip=.64)
    for j in range(4):
        q.slab('Blocks', 0, -.428-.527*j, .029, 1.39, .518, .04,
               .005, c=.67-.10*j, offset=True)
    lintel = 'Limestone' if k in (1, 5) else WOOD
    p.box(lintel, 0, -.035, 2.277, 1.898, .249, .172, .014, .86, grain=1)
    if k in (0, 1, 5):
        rise = .418 if k != 5 else .369
        p.arch('PaleBrick', 0, .019, 2.458, .767, .093, .155, .71, 15, rise=rise)
        q.voussoirs('OldBrick', 0, .062, 2.46, .768, .08, .146, n=13,
                    accent='Limestone', every=4, rise=rise, gap=.009)
        for s in (-1, 1):
            q.box(lintel, s*.826, .037, 2.388, .263, .172, .086, .01, .83)
    elif k == 3:
        for s in (-1, 1):
            p.beam(WOOD, (s*1.18, .038, 2.33), (s*.754, .095, 2.592), .107, c=.71)
        p.box(WOOD, 0, .146, 2.551, 2.414, .391, .084, .012, .76, grain=1)
    else:
        for s in (-1, 1):
            p.box(WOOD, s*.796, .023, 2.455, .152, .296, .194, .013, .74, grain=2)
        p.box(WOOD, 0, .051, 2.637, 2.184, .243, .092, c=.83, grain=1)
        for i in range(-4, 5):
            x = .155*i
            q.profile(WOOD, [(x-.048, 2.548), (x, 2.601), (x+.048, 2.548),
                             (x, 2.495)], .055, .112, FRONTS[k].paint)


def door(p, k):
    """The hinge is the piece origin. Closed extent is [0, 1.24] along X."""
    colour = FRONTS[k].paint
    boards = (7, 6, 8, 5, 6, 7)[k]
    # Vary the cuts with a deterministic final board. Back the gaps with
    # a dark tongue and put the actual edge of each stile on the contract.
    edges = [0.] + [1.24*i/boards+p.rng.uniform(-.021, .021)
                    for i in range(1, boards)] + [1.24]
    p.box('Char', .62, -.011, .038, 1.218, .016, 2.209, c=.64)
    for j, (l, r) in enumerate(zip(edges, edges[1:])):
        l += .002 if j else 0.
        r -= .002 if j < boards-1 else 0.
        tone = p.rng.uniform(.85, 1.035)
        tint = tuple(round(a*tone) for a in colour)
        p.box(WOOD, (l+r)*.5, 0, .03, r-l, .053, 2.23, .005, c=tint,
              grain=3, offset=True, chip=.46)
    # Ledged and braced reverse, visible from the side in the daytime.
    for z in (.394, 1.819):
        p.box(WOOD, .633, -.045, z-.067, 1.093, .044, .134, .009, .73, grain=1)
    p.beam(WOOD, (.139, -.048, .46), (1.096, -.048, 1.748), .047, .108, c=.68)
    for z in (.394, 1.819):
        tip = (.77, .91, .79, .62, .99, .87)[k]
        # Tapered iron strap and flattened finial cut as a single profile.
        p.profile('Iron', [(.009, z-.052), (tip-.125, z-.025), (tip-.071, z-.067),
                           (tip, z), (tip-.071, z+.067), (tip-.125, z+.025),
                           (.009, z+.052)], .033, .021, .73)
        p.rod('Iron', (.024, .027, z-.082), (.024, .027, z+.082), .023, .64, 8)
        p.box('Iron', .014, -.016, z-.034, .028, .086, .068, .003, .71)
        for f in (.119, .401, .686, .912):
            p.rod('UmberBronze', (f*tip, .043, z), (f*tip, .058, z),
                  .016, c=.89, n=7, end=.69)
    if k in (1, 2, 5):
        # The horizontal pairs read as worn ledges, separate from the hinges.
        for z in (.193, 2.093):
            p.box(WOOD, .62, .039, z-.035, 1.193, .036, .07, .005, .77, grain=1)
            for x in (.102, .404, .835, 1.138):
                p.rod('Bronze', (x, .051, z), (x, .065, z), .014, n=6, end=.64)
    # A clapper that passes through the eye and hangs in front of the plate.
    handle = p.sub(1.049, .029, 1.109+.026*(k % 3))
    if k in (0, 1, 5):
        n = (6, 8, 0, 0, 0, 10)[k]
        medallion = [((.119 if i % 2 else .085)*cos(i*pi/n),
                      (.119 if i % 2 else .085)*sin(i*pi/n)) for i in range(2*n)]
        handle.profile('UmberBronze', medallion, .008, .024, .9)
        handle.rod('Bronze', (0, .021, 0), (0, .038, 0), .063, n=12, end=.79)
    else:
        handle.box('Iron', 0, .004, -.104, .134, .027, .222, .008, .65)
    handle.rod('Bronze', (0, -.022, 0), (0, .077, 0), .025, n=9, end=1.13)
    loop(handle, 'Bronze', (0, .058, -.102), .073, .091, .012, 18)
    handle.rod('Iron', (0, -.037, -.183), (0, .053, -.183), .031, n=9, end=.82)
    if k == 4:
        p.box('Iron', .579, .031, 1.079, .877, .018, .059, c=.71)
        for x in (.18, .44, .71):
            p.rod('Iron', (x, .033, 1.109), (x, .051, 1.109), .016, n=7)


def pan_lips(p, a, b, u, v, tint, count):
    """Curved, open-ended cover tiles at the street and side gutters."""
    # Each lip meets the first relief channel and falls flat onto the
    # existing pan map. The upper course is represented by that map.
    n = unit(cross(u, v))
    for i in range(count):
        origin = tuple(x+(y-x)*(i+.5)/count for x, y in zip(a, b))
        length = p.rng.uniform(.238, .317)
        light = p.rng.uniform(.88, 1.04)
        colour = tuple(round(c*light) for c in tint)
        lining = tuple(round(c*.63) for c in colour)

        def edge(t, d):
            radius = .086*(1.-.57*d)
            return tuple(origin[j]+radius*(u[j]*cos(t)+n[j]*sin(t))+
                         v[j]*(d*length-.067)+n[j]*(.012-.046*d)
                         for j in range(3))

        for j in range(5):
            l, r = j*pi/5, (j+1)*pi/5
            points = [edge(l, 0), edge(l, 1), edge(r, 1), edge(r, 0)]
            p.face('RoofClay', points, colour)
            p.face('RoofClay', points[::-1], lining)


def slope(p, q, body, material, points):
    # Keep the campaign's twelve channels across each 4.2 m texture field.
    # U follows the actual gutter. V runs up the plane, including hip ends.
    a, b, c = points[:3]
    u = unit(minus(b, a))
    v = unit(cross(cross(u, minus(c, a)), u))
    count = round(dist(a, b)/.35)
    step = dist(a, b)/count
    uv = [(dot(minus(t, a), u)/(12.*step), -.005-dot(minus(t, a), v)/4.2)
          for t in points]
    p.face(material, points, .91, uv)
    body.face('Collision', points)
    p.face('Panel', [(x, y, z-.064) for x, y, z in points[::-1]], .49)
    p.beam(WOOD, (*a[:2], a[2]-.093), (*b[:2], b[2]-.093), .083, .178, c=.68)
    pan_lips(q, a, b, u, v, RIMS[material], count)
    for i in range(1, count, 2):
        centre = tuple(x+(y-x)*i/count for x, y in zip(a, b))
        def joist(t):
            return (centre[0]-u[1]*t, centre[1]+u[0]*t, centre[2]-.206)
        q.beam(WOOD, joist(.037), joist(.56), .115, .148, c=.75)


def roof(p, q, body, k, wall):
    spec = FRONTS[k]
    rim = RIMS[spec.tiles]
    h = spec.eave
    a, b, c, d = corners = ((-4.87, -3.89, h), (4.87, -3.89, h),
                            (4.87, 3.89, h), (-4.87, 3.89, h))
    z = h+spec.rise
    hip, street = spec.ridge == 'hip', spec.ridge == 'street'
    offset = (-.51 if k == 0 else .64) if spec.ridge == 'offset' else 0.
    end = (1.47 if k == 1 else 2.17) if hip else 4.87
    l, r = (-end, offset, z), (end, offset, z)
    planes = [(a, b, r, l), (c, d, l, r)]
    if hip:
        planes.extend(((b, c, r), (d, a, l)))
        for i, corner in enumerate(corners):
            p.rod('RoofClay', corner, l if i in (0, 3) else r, .083, c=rim, n=8)
    elif street:
        l, r = (0, -3.89, z), (0, 3.89, z)
        planes = [(b, c, r, l), (d, a, l, r)]
        g = q.sub(y=FRONT)
        for i in range(-2, 3):
            x = .191*i
            g.box('Char', x, .003, h+.34, .134, .014, .45-.061*abs(i), c=.49)
            for j in range(3):
                g.box(WOOD, x, .021, h+.39+j*.103, .148, .045, .031, c=.73)
        for s in (-1, 1):
            g.beam(WOOD, (s*.67, .028, h+.24), (s*.174, .028, h+.969), .094, c=.75)
    if not hip:
        for s in (-1, 1):
            # Gable apex follows the actual ridge, including the offset.
            w, depth = (4.5, 3.5) if street else (3.5, 4.5)
            run = 4.87 if street else 3.89
            direction = ((0. if s > 0 else 180.) if street else -90.*s)
            peak = -s*offset
            gable = p.sub(a=direction)
            outline = [(-w, h-.171), (w, h-.171),
                       (w, h+spec.rise*(run-w)/(run-peak)-.026),
                       (peak, z-.026), (-w, h+spec.rise*(run-w)/(run+peak)-.026)]
            gable.profile(wall, outline, depth-.131, .262, .84)
            for x in (-run, run):
                gable.beam(WOOD, (x, depth+.337, h-.084), (peak, depth+.337, z-.084),
                           .086, .134, c=.78)
    for points in planes:
        slope(p, q, body, spec.tiles, points)
    p.box(WOOD, 0, 0, h-.192, 9.62, 7.62, .135, c=.57)
    p.rod('RoofClay', l, r, .093, n=9, c=rim)
    count = max(3, round(dist(l, r)/.422))
    for i in range(1, count):
        def at(t):
            return tuple(x+(y-x)*t/count for x, y in zip(l, r))
        q.rod('RoofClay', at(i-.084), at(i+.073), .115, n=9, c=rim, end=.91)


def carcase(p, q, body, k):
    spec = FRONTS[k]
    base = (.46, .68, .53, .47, .57, .51)[k]
    # Source-only checks can be run before the monastery material pack is
    # installed. A full campaign build supplies FG_Wash before registration.
    ground = spec.ground
    if ground == 'FG_Wash' and ground not in sw.surfaces:
        ground = 'WardManganaPlaster'
    top = spec.eave-.171
    head = STOREY if spec.upper else top
    # Keep the roof and the rear of the existing shaded passage solid. Its
    # opening, floor and lintel follow the masonry when the leaf swings away.
    body.box('Collision', 0, -1.175, -1.38, 9., 4.65, spec.eave+1.38)
    for side in (-1, 1):
        body.box('Collision', side*2.56, 2.325, -1.38, 3.88, 2.35, spec.eave+1.38)
    body.box('Collision', 0, 2.325, 2.277, 1.24, 2.35, spec.eave-2.277)
    body.slab('Collision', 0, 2.325, .03, 1.24, 2.35, 1.41)
    body.slab('Collision', 0, 3.715, .03, 1.633, .43, .145)
    p.box(spec.plinth, 0, -1.205, -1.38, 9., 4.59, base+1.38, c=.72)
    for sign in (-1, 1):
        p.box(spec.plinth, sign*2.6275, 2.295, -1.38, 3.745, 2.41,
              base+1.38, c=.75)
        # Flanking courses proud of the street render. The doorway remains open.
        q.box('Bedrock', sign*2.755, 3.511, base-.075, 3.486, .093,
              .074, .007, c=.76, offset=True)
    for face in range(4):
        side = face % 2
        depth = 4.5 if side else FRONT
        a = p.sub(a=90*face).sub(y=depth)
        b = q.sub(a=90*face).sub(y=depth)
        elevation(a, b, k, face, False, ground, base, head)
        if spec.upper:
            elevation(a, b, k, face, True, spec.upper, STOREY, top)
        if face:
            a.box('Bedrock', 0, .019, base-.09, 6.978 if side else 9.066,
                  .087, .09, c=.76)
    if spec.upper:
        p.box('PaleBrick' if k == 1 else WOOD, 0, 0, STOREY-.157,
              9.14, 7.133, .203, c=.8)
        if k == 1:
            for z in (3.36, 5.996):
                p.box('OldBrick', 0, 0, z, 9.061, 7.069, .114, c=.86)
        else:
            for x in (-4.4, 4.4):
                p.box(WOOD, x, 3.495, STOREY+.042, .132, .148,
                      top-STOREY-.046, c=.71, grain=3)
    passage(p.sub(y=FRONT), q.sub(y=FRONT), k)
    roof(p, q, body, k, spec.upper or ground)


def register():
    """Return six dicts of mesh names in the same order as FRONTS."""
    result = []
    for k, spec in enumerate(FRONTS):
        name = 'FH_Abbey'+spec.name
        shell = Frame(sw.Piece(name))
        details = Frame(sw.Piece(name+'Details', df=False))
        body = Frame(sw.Piece(name+'Body', 'Proxy'))
        leaf = Frame(sw.Piece(name+'Door', df=False, nanite=False))
        carcase(shell, details, body, k)
        fittings(shell.sub(y=FRONT), details.sub(y=FRONT), body.sub(y=FRONT), k)
        door(leaf, k)
        result.append(dict(shell=shell.mesh.save(auto=False),
                           details=details.mesh.save(auto=False),
                           body=body.mesh.save(auto=False),
                           door=leaf.mesh.save(auto=False)))
    return result
