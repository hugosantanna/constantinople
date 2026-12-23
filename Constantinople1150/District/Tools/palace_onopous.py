"""The Onopous court and Chrysocheir portico, a First Hill reconstruction.

The horseshoe and the approach to Daphne follow the Great Palace atlas.
The marble, raised openings, roof system, planting and repairs are grade D
design choices. All placement is in game metres, unrotated from the atlas.
"""
from math import asin, atan2, cos, degrees, hypot, pi, sin, tau

from mason import Frame
import stonework as sw
from palace_onopous_court import garden, pavement


CENTRE = (-31., 292., .20)
INNER, OUTER = 17.78, 22.19
SPRING = 3.73
SILL = 3.2
END_ANGLE = asin(SILL / 23.)
# The end opening is wider than the dressed sill. The two rows of shafts
# change spacing to retain an unobstructed 6.40 m through the compound.
BOW = (pi / 2 - asin(4.42 / INNER)) / 6
WING = (-26.8, -22.2, -13.8, -9.2, -4.6)


def node(angle, y=0.):
    return (cos(angle), sin(angle), y)


def station(j, r, z=0.):
    c, s, y = j
    return (c*r, s*r + y, z)


def order():
    return ([node(0., y) for y in WING] +
            [node(i*BOW) for i in range(7)] +
            [node(pi-i*BOW) for i in range(6, -1, -1)] +
            [node(pi, y) for y in reversed(WING)])


def span(a, b, radius):
    x, y, _ = station(a, radius)
    u, v, _ = station(b, radius)
    return ((u+x)/2, (v+y)/2, degrees(atan2(v-y, u-x)), hypot(u-x, v-y))


def band(p, a, b, surface, inner, outer, z, top, c=.94):
    """Ring segment with exact radial joints. Only the exposed faces are needed."""
    def v(r, h):
        return station(a, r, h), station(b, r, h)
    i, j = v(inner, z)
    k, l = v(outer, z)
    m, n = v(inner, top)
    s, t = v(outer, top)
    p.face(surface, [m, s, t, n], c)
    p.face(surface, [i, j, l, k], c)
    p.face(surface, [i, m, n, j], c)
    p.face(surface, [k, l, t, s], c)


def foundation(p, q):
    # Round the perimeter independently of the faceted tile roof. Flatten
    # the last chord at the sill so the path next door can meet a straight edge.
    arc = [node((pi/2-END_ANGLE)*i/24) for i in range(25)]
    arc += [node(pi-(pi/2-END_ANGLE)*i/24) for i in range(24, -1, -1)]
    rim = [station(j, 23.)[:2] for j in arc]
    footprint = [(23., -28.), *rim[:25], (SILL, 23.), (-SILL, 23.),
                 *rim[25:], (-23., -28.)]
    q.floorpoly('Collision', footprint, 0., 3.)
    p.floorpoly('Blocks', footprint, -.048, 2.952, c=.87)
    p.floorpoly('PaleFlags', footprint, -.010, .108, c=.798)

    # Keep the long sides open opposite the Tribunal cross street. Set
    # the outer retaining parapet beyond the shafts, never in the lane.
    ends = ((-28., -21.2), (-14.8, 0.))
    shell = [(node(0., u), node(0., v)) for u, v in ends]
    shell += [(node(pi, v), node(pi, u)) for u, v in ends]
    finish = pi/2-asin((SILL+.056)/23.)
    arc[24:26] = [node(finish), node(pi-finish)]
    shell += [(u, v) for i, (u, v) in enumerate(zip(arc, arc[1:])) if i != 24]
    for u, v in shell:
        band(p, u, v, 'Chalk', 22.615, 22.989, -.072, .158, .8)
        band(p, u, v, 'OldBrick', 22.664, 22.939, .153, .894, .91)
        band(p, u, v, 'Proconnesian', 22.585, 22.998, .879, 1.005)
        band(q, u, v, 'Collision', 22.59, 22.993, -.12, 1.009)
        band(p, u, v, 'Black', 22.631, 22.982, .812, .852)
    for sign in (-1., 1.):
        for y in (-27.79, -21.401, -14.599):
            p.box('Limestone', sign*22.772, y, -.076, .45, .402, 1.124, .022)
            q.box('Collision', sign*22.772, y, -.075, .45, .40, 1.126)
        # Square returns close the ring at the daylight end.
        x = sign*(SILL+.205)
        p.box('Giallo', x, 22.495, -.05, .409, .613, 1.155, .018)
        q.box('Collision', x, 22.495, -.068, .410, .616, 1.159)
    pavement(p)


def shaft(p, x, r, stone, crown):
    """One small acanthus basket with gilt ribs beneath the marble abacus."""
    f = p.sub(x=x)
    u = r / .218
    f.lathe('Proconnesian', 0., 0., .177,
            [(0., .335*u), (.075, .335*u), (.137, .267*u), (.18, .247*u),
             (.19, .281*u), (.25, .281*u), (.285, .243*u)], 16,
            c=.92, smooth=False)
    f.drum('Bronze', 0., 0., .458, .25*u, .048, n=16)
    f.lathe(stone, 0., 0., .505, [(0., r), (.84, .985*r), (2.515, .827*r)],
            n=18, phase=.364)
    f.lathe('CarvedGold', 0., 0., 2.958, [(0., .193*u), (.032, .224*u),
            (.082, .224*u), (.112, .207*u)], n=16, smooth=False)
    f.lathe(crown, 0., 0., 3.065, [(0., .201*u), (.191, .225*u),
            (.372, .313*u), (.419, .325*u)], n=16)
    for i in range(8):
        # Two facets meet on a protruding vein. The deeper edge stands
        # clear of the conical core even in the diagonal views.
        g = f.sub(z=3.083, a=i*45.)
        base, vein, tip = (.208*u, 0., 0.), (.312*u, 0., .238), (.354*u, 0., .384)
        for s in (1., -1.):
            edge = (.249*u, .082*s*u, .215)
            tri = [(base, edge, vein), (vein, edge, tip)]
            for points in tri:
                g.face('Gilt' if i%2 == 0 else 'Giallo', points[::int(s)], .91)
    f.drum('Gilt', 0., 0., 3.464, .337*u, .037, n=16)
    f.box('Proconnesian', 0., 0., 3.495, .70*u, .70*u, .093, .015, .95)


def supports(p, q, posts, names):
    # Reuse the three pieces across both rows. Only the public gates
    # receive doubled supports and a single wide plinth.
    for label, stone, pair in [('Porphyry', 'Porphyry', True),
                               ('Green', 'Verde', False), ('Ripple', 'Cipollino', False)]:
        g = Frame(sw.Piece('FH_Onopous'+label))
        w = 1.43 if pair else .91
        g.box('Black', 0., 0., -.028, w, .891, .128, .008, .87)
        g.box('Proconnesian', 0., 0., .098, w-.058, .836, .089, .013)
        for x in ((-.348, .348) if pair else (0.,)):
            shaft(g, x, .181 if pair else .218, stone, 'Proconnesian')
        g.box('Bronze', 0., 0., 3.581, w+.012, .814, .049)
        g.box('Chalk', 0., 0., 3.616, w+.054, .923, .143, .016, c=.896)
        g.box('CarvedGold', 0., 0., 3.671, w+.065, .929, .036)
        names.append(g.mesh.save(False))
    for i, j in enumerate(posts):
        yaw = degrees(atan2(j[1], j[0])) + 90.
        pair = i in (1, 2, 11, 12, 21, 22)
        for r, stone in [(INNER, 'Green'), (OUTER, 'Ripple')]:
            x, y, _ = station(j, r)
            p.instance('FH_Onopous'+('Porphyry' if pair else stone), x, y, 0., yaw)
            f = q.sub(x, y, a=yaw)
            f.box('Collision', 0., 0., -.053, 1.44 if pair else .92, .90, .26)
            f.box('Collision', 0., 0., .196, 1.201 if pair else .543, .557, 3.47)
            f.box('Collision', 0., 0., 3.443, 1.485 if pair else .927, .88, 1.2)


def arch(p, q, a, b, r, gate):
    x, y, yaw, width = span(a, b, r)
    f = p.sub(x, y, a=yaw)
    g = q.sub(x, y, a=yaw)
    rad = width*.5 - (.572 if gate else .31)
    rise = 2.001 if gate else min(1.731, rad*.946)
    depth = .622 if gate else .50
    steps = 23 if gate else 13
    # Alternate thin brick and pale dressings, matching the adjoining
    # fittings only at the stone trim and the warm bronze flash.
    f.spandrel('PalaceDiaper', 0., 0., SPRING, rad, depth, 6.132, steps,
               c=.896, rise=rise)
    for sign in (-1., 1.):
        d = width*.5-rad
        f.box('PalaceDiaper', sign*(rad+.5*d), 0., SPRING, d, depth, 6.13-SPRING,
              c=.891)
    f.arch('Black', 0., 0., SPRING, rad-.02, depth+.042, .328, .76,
           n=steps, rise=rise-.02)
    f.voussoirs('Limestone', 0., 0., SPRING, rad-.007, depth+.089, .244,
                n=steps, accent='Giallo' if gate else 'PaleBrick', every=3,
                c=.972, rise=rise-.007, gap=.026)
    f.arch('CarvedGold' if gate else 'Giallo', 0., 0., SPRING, rad+.263,
           depth+.065, .058, n=steps, rise=rise+.263)
    g.box('Collision', 0., 0., 4.421, width, depth+.04, 1.824)

def join(p, a, b, r, base, width, height, m, c):
    band(p, a, b, m, r-width*.5, r+width*.5, base, base+height, c)


def soffit(p, q, a, b):
    band(q, a, b, 'Collision', 17.13, 22.94, 6.1, 6.36)
    band(p, a, b, 'PalaceOak', 17.08, 22.959, 6.123, 6.29, .808)
    for r in (INNER, OUTER):
        join(p, a, b, r, 6.011, .857, .139, 'Proconnesian', .971)
        join(p, a, b, r, 5.933, .729, .08, 'Porphyry', .98)
        join(p, a, b, r, 5.976, .759, .036, 'Gilt', .86)
    for r in (18.43, 19.62, 20.38, 21.56):
        join(p, a, b, r, 5.986, .119, .162, 'Cedar', .79)
    # Pegged rafters run through the spacing change in the bow.
    _, _, _, width = span(a, b, 20.)
    count = round(width/.97)
    for i in range(count):
        k = i/count
        j = tuple((1.-k)*u + k*v for u, v in zip(a, b))
        p.beam('Cedar', station(j, 17.18, 6.058),
               station(j, 22.87, 6.058), .112, .158, c=.827)
        p.beam('Bronze', station(j, 19.44, 5.974),
               station(j, 20.56, 5.974), .118, .047, c=.919)


def roof(p, a, b, caps=()):
    # Each trapezoid meets the same radial seam on the return. The tile
    # covers follow the fall and keep their physical pitch on the outside.
    for r, other in ((17.08, 20.), (20., 22.959)):
        eave, crest = (6.322, 7.374) if r < 20. else (7.374, 6.322)
        steps = (station(a, r, eave), station(a, other, crest),
                 station(b, other, crest), station(b, r, eave))
        _, _, _, width = span(a, b, r)
        _, _, _, far = span(a, b, other)
        s = .747 if r > 19. else -.747
        p.face('WeatheredPans', steps, .932,
               [(0.,0.), ((width-far)/8.4,s), ((width+far)/8.4,s), (width/4.2,0.)])
    p.rod('RussetPans', station(a, 20., 7.386),
          station(b, 20., 7.386), .112, n=8)
    for radius in (17.12, 22.912):
        join(p, a, b, radius, 6.244, .112, .102, 'Giallo', .863)
    # Clay gable ends at every junction, including the open north face.
    for j in caps:
        cap = [station(j, 17.08, 6.279), station(j, 22.959, 6.279),
               station(j, 22.959, 6.322), station(j, 20., 7.374),
               station(j, 17.08, 6.322)]
        if j == b:
            cap.reverse()
        p.face('OldBrick', cap, .868)


def wreath(p):
    """A chased gold sunburst above the procession. A design motif only."""
    p.rod('UmberBronze', (0., -.061, 0.), (0., .021, 0.), .539, n=28)
    p.rod('CarvedGold', (0., .019, 0.), (0., .043, 0.), .481, n=28)
    p.rod('Verde', (0., .041, 0.), (0., .06, 0.), .433, n=28)
    for j in range(12):
        t = j*tau/12
        def tip(bearing, r, depth):
            return (r*cos(bearing), depth, r*sin(bearing))
        u, v = tip(t, .047, .065), tip(t, .417, .071)
        mid = tip(t, .221, .126)
        for sign in (-1, 1):
            w = tip(t+.223*sign, .243, .062)
            for face in ((u, w, mid), (mid, w, v)):
                p.face('Gilt', face[::sign], .957)
    p.rod('Giallo', (0., .063, 0.), (0., .143, 0.), .096, n=12)


def gateway(p, a, b, bow):
    """Transverse gables mark the cross street and the path to Daphne."""
    h = 8.872 if bow else 8.448
    seat = 7.422
    band(p, a, b, 'PaleBrick', 17.392, 22.518, 6.264, seat, .979)
    for r in (17.392, 22.518):
        x, y, yaw, width = span(a, b, r)
        sign = 1 if r < 20. else -1
        f = p.sub(x, y, a=yaw if sign == 1 else yaw+180.)
        f.profile('PalaceDiaper', [(-width/2,seat-.041), (0., h-.03),
                                   (width/2,seat-.041)], 0., .371, .931)
        f.box('Proconnesian', 0., .061, seat-.123, width+.031, .384, .153)
        f.box('Giallo', 0., .022, 6.345, width+.021, .452, .112)
        for side in (-1., 1.):
            f.beam('Chalk', (0.,.13,h-.083), (side*width*.5,.13,seat-.103),
                   .236, .201, c=.963)
            f.beam('Bronze', (0.,.171,h-.191), (side*width*.5,.171,seat-.211),
                   .148, .075)
        # The gilt rosette reads from the entrance and echoes the floor.
        wreath(f.sub(y=.265, z=seat-.076, k=1.38 if bow else 1.124))
    for j in (a, b):
        fix = station(j, 17.135, seat)
        end = station(j, 22.887, seat)
        centre = tuple((u+v)/2 for u,v in zip(station(a,17.135,h),station(b,17.135,h)))
        ridge = tuple((u+v)/2 for u,v in zip(station(a,22.887,h),station(b,22.887,h)))
        face = [fix, end, ridge, centre]
        uv = [(0.,0.),(1.35,0.),(1.35,1.277),(0.,1.01)]
        if j == b:
            face.reverse()
            uv.reverse()
        p.face('RosePans', face, .97, uv)
        p.beam('PalaceOak', fix, end, .19, .153)
    p.rod('RainCopper', centre, ridge, .113, n=8)


def lamp(p, a, b, gate):
    x, y, yaw, _ = span(a, b, 20.)
    key, top, h, size = (('PalaceLampHexagon', 1.281, .313, .836)
                         if gate else ('PalaceLampHood', .564, .239, 1.267))
    base = 3.917 if gate else 3.257
    p.instance(key, x, y, base, yaw, k=size, limit=86.)
    p.rod('UmberBronze', (x,y,base+top*size), (x,y,6.026), .023, n=7)
    p.drum('Gilt', x, y, 5.899, .083, .12, top=.158, n=12)
    sw.lamp(p.pt(x, y, base+h*size), 'Oil', 227 if gate else 98,
            743 if gate else 538, 2330)



def silk(p):
    """The south pair is dressed for daily use, pulled clear of the route."""
    sections = (
        # height, distance from centre, width, pleat depth
        (.411,4.162,1.426,.089), (.479,4.161,1.389,.092),
        (.631,4.155,1.303,.108), (1.171,4.087,.876,.083),
        (1.499,4.072,.387,.054), (1.692,4.079,.558,.064),
        (2.059,4.064,.81,.074), (2.638,3.933,1.036,.105),
        (3.464,3.597,1.426,.126), (4.086,3.214,1.855,.131),
        (4.76,2.894,2.257,.125), (5.46,2.769,2.526,.12),
        (5.839,2.756,2.62,.113), (5.949,2.753,2.634,.099))
    for side in (-1,1):
        pole = 16.669
        r = lambda x: (side*x, pole, 5.943)
        p.rod('RainCopper', r(1.289), r(4.365), .044, n=9)
        for x in (1.344,4.212):
            p.rod('Bronze', r(x), (x*side,16.98,5.934), .045, n=9)
        p.round('Gilt', side*1.26, pole, 5.857, .087,n=8)

        def point(i, k):
            t = i/28.
            z, centre, w, depth = sections[k]
            phase = tau*(4.446*t + .069*k + .062*sin(2*tau*t))
            y = pole + depth*sin(phase) - .059*sin(pi*t)
            z -= max(0.,1.-k*.33)*.125*sin(7.18*t+side*.37)
            return (side*(centre+w*(t-.5)), y, z)

        for j in range(len(sections)-1):
            for k in range(28):
                pts = [point(k,j),point(k+1,j),point(k+1,j+1),point(k,j+1)]
                mat = 'PalaceBraid' if k in (0,27) or j in (1,12) else 'PalaceCarmine'
                uv = [(x/.748, -z/.728) for x,y,z in pts]
                p.face(mat,pts[::side],.853,uv[::side])
        # A pair of cords and one tassel below a small metal catch.
        g = p.sub(side*4.071,pole-.03,1.501)
        for z in (-.024,.024):
            g.ring('CarvedGold', 0.,0.,z,.216,.022,16,sides=5)
        g.rod('Gilt', (0.,-.22,0.),(.068,-.241,-.284),.021,n=6)
        g.lathe('Giallo',.068,-.241,-.414,[(0.,.049),(.092,.023),(.117,.031),
                (.147,.012)],n=8,smooth=False)
        g.rod('Bronze',(side*.143,.125,0.),(side*.051,.456,.027),.023,n=7)


def gallery(p, q, names):
    posts = order()
    supports(p, q, posts, names)
    silk(p)
    for i, j in enumerate(posts):
        yaw = degrees(atan2(j[1], j[0])) + 90.
        for r in (INNER,OUTER):
            x, y, _ = station(j,r)
            f = p.sub(x, y, a=yaw)
            w = .746 if i in (1,2,11,12,21,22) else .476
            f.box('PaleBrick', 0., 0., SPRING, w, .768, 2.293)
            f.box('Giallo', 0., 0., 5.77, w+.067, .792, .112)
    for i, (a, b) in enumerate(zip(posts, posts[1:])):
        gate = i in (1, 11, 21)
        for r in (INNER, OUTER):
            arch(p, q, a, b, r, gate)
        soffit(p, q, a, b)
        if gate:
            gateway(p, a, b, i == 11)
        else:
            caps = (b,) if i in (0,10,20) else (a,) if i in (2,12,22) else ()
            roof(p, a, b, caps)
        if gate or i in (3, 6, 9, 13, 16, 19):
            lamp(p, a, b, gate)
    # A shortened return of timber at the ends faces the northern portico.
    for j, other in ((node(0., -27.889), posts[0]), (posts[-1], node(pi, -27.889))):
        soffit(p, q, j, other)
        roof(p, j, other, (j if j[2] < other[2] else other,))
    for sign in (1, -1):
        g = p.sub(sign*20., -26.8)
        g.box('Cedar', 0., 0., 5.703, 4.791, .418, .36)
        for u in (-2.207,2.207):
            g.beam('Cedar', (u,0.,5.72), (u,-1.012,6.091), .186)


def build(world):
    """Append the playable portico, two lanes and garden to First Hill."""
    names = []
    def scene(part, **flags):
        return Frame(sw.Piece('FH_Onopous'+part, **flags), *CENTRE)

    shell = scene('Body', mode='Proxy')
    floor = scene('Paving')
    foundation(floor, shell)
    names.append(floor.mesh.save())
    roofline = scene('Portico')
    gallery(roofline, shell, names)
    names.append(roofline.mesh.save())
    furnishing = scene('Planting')
    jets = scene('Jets', nanite=False, cast=False, df=False)
    garden(furnishing, shell, jets)
    names.extend((furnishing.mesh.save(), jets.mesh.save(), shell.mesh.save()))
    return dict(centre=CENTRE, outerRadius=23., walkRadius=20., exits=[
                [-54.,274.,.20], [-8.,274.,.20], [-31.,315.,.20]],
                posts=2*len(order()), bays=len(order())-1, gates=3,
                fountain=[-39.7,283.65,.20], meshes=names)
