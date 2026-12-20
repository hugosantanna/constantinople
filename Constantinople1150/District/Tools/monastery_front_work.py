"""Street-side belongings for monastery_fronts, drawn in their own local frames.

The working plane is the outside of each facade. A small part can cull with
the details mesh without taking a beam, counter or step away with it.
"""
from math import cos, sin, pi, tau
import stonework as sw

WOOD = 'WardManganaTimber'
CLOTH = 'WardManganaCloth'


def loop(p, material, centre, rx, rz, thickness, count=14, sides=5):
    """An upright, continuous ring, with a smooth outer and inner surface."""
    x, y, z = centre

    def point(i, j):
        u, v = tau*i/count, tau*j/sides
        n = (cos(u)*cos(v), sin(v), sin(u)*cos(v))
        pt = (x+rx*cos(u)+thickness*n[0], y+thickness*n[1], z+rz*sin(u)+thickness*n[2])
        return pt, n

    for i in range(count):
        for j in range(sides):
            pts, normals = zip(point(i, j), point(i, j+1), point(i+1, j+1), point(i+1, j))
            p.face(material, pts, .84, normal=normals)


def sheet(p, mat, points, tone, uv=None):
    """The folds are visible from below as well as the rooftop route."""
    p.face(mat, points, tone, uv)
    if not sw.surfaces.get(mat, {}).get('both'):
        p.face(mat, points[::-1], tone*.84, uv[::-1] if uv else None)


def curtain(p, w, h, index):
    """Linen gathered to the jamb on a single rod inside the reveal."""
    if index % 4 == 3:
        return
    sign = 1 if index % 2 else -1
    mat = (CLOTH, 'Flax', 'MilkCloth')[index % 3]
    p.rod(WOOD, (-w*.5, -.237, h-.046), (w*.5, -.237, h-.046), .018, n=7)

    def at(i, j):
        t, u = j/5., i/12.
        gather = .15+.36*(t-.681)**2+.102*cos(4.57*t)**2
        return (sign*w*(.485-u*gather),
                -.226+.026*sin(17.7*u+.798*t)+.007*cos(4*t),
                h-.031-t*(h*.892+.023*cos(12*u)))

    for i in range(12):
        for j in range(5):
            pts = [at(i, j), at(i, j+1), at(i+1, j+1), at(i+1, j)]
            sheet(p, mat, pts if sign > 0 else pts[::-1], .39)


def bench(p, q, body, x, width, height, depth=.69, at=.374, *, trestle=False):
    """A raised plank work surface with mortised rails and nail heads."""
    a, b = p.sub(x, at), q.sub(x, at)
    for i in range(3):
        a.box('Cedar', 0, (i-1)*depth/3, height-.067, width, depth/3-.004, .067,
              .007, c=.76+.049*i, chip=.61, grain=1, offset=True)
    for s in (-1, 1):
        leg = s*(width*.5-.137)
        for sign in (-1, 1):
            y = sign*(depth*.5-.086)
            a.box(WOOD, leg, y, -.028, .094, .092, height-.039, .006, .69, grain=3)
            b.rod('Iron', (leg, y, height-.012), (leg, y, height+.003), .013, n=7)
        a.box(WOOD, leg, 0, height-.149, .11, depth-.094, .093, c=.73, grain=2)
        if height > .69:
            brace = depth*.5-(.224 if trestle else .086)
            b.beam(WOOD, (leg, brace, .172 if trestle else .261),
                   (leg-s*.408, brace, height-.156), .068, .074, c=.72)
            b.box(WOOD, leg, 0, .141, .089, depth-.044, .068, c=.65, grain=2)
    for s in (-1, 1):
        y = s*(depth*.5-.051)
        a.box(WOOD, 0, y, height-.156, width-.144, .057, .093, .005, .76, grain=1)
        for j in (-1, 1):
            b.rod('Pine', (j*(width*.5-.136), y, height-.112),
                  (j*(width*.5-.136), y+s*.036, height-.112), .014, n=7)
    if trestle:
        # Recess the stretcher to make room for the worker's knees.
        # Match the legs, rails and top separately on a walk-up table.
        body.box('Collision',x,at,height-.156,width,depth,.156)
        for side in (-1,1):
            leg=x+side*(width*.5-.137)
            for end in (-1,1):
                body.box('Collision',leg,at+end*(depth*.5-.086),-.02,.094,.092,height-.049)
            body.box('Collision',leg,at,.141,.089,depth-.044,.068)
            body.beam('Collision',(leg,at+depth*.5-.224,.172),
                      (leg-side*.408,at+depth*.5-.224,height-.156),.068,.074)
    else:
        body.box('Collision', x, at, -.02, width-.041, depth-.018, height+.02)


def vessel(p, clay='Ware_Clay', handles=1):
    """A turned jug with a flared neck, returned lip and ridged foot."""
    profile = [(0, .066), (.015, .073), (.032, .073), (.093, .113), (.164, .124),
               (.214, .111), (.253, .069), (.282, .048), (.319, .049),
               (.339, .061), (.35, .061), (.35, .045), (.326, .042),
               (.283, .039), (.21, .073), (.193, .021)]
    p.lathe(clay, 0, 0, 0, profile, n=13, c=.9, warp=.013)
    p.ring('CreamSlip', 0, 0, .223, .102, .006, 13, 5, .71)
    for s in (-1, 1)[:handles]:
        path = [(s*x, 0, z) for x, z in
                ((.046, .296), (.103, .315), (.143, .286), (.151, .231), (.112, .171))]
        for start, end in zip(path, path[1:]):
            p.rod(clay, start, end, .016, n=7, c=.84)


def bowl(p, material='CreamSlip'):
    p.lathe(material, 0, 0, 0, [(0., .042), (.016, .041), (.041, .081),
            (.085, .119), (.103, .128), (.111, .124), (.108, .115),
            (.095, .113), (.052, .075), (.025, .031)], n=14, c=.83, warp=.009)


def shade(p, q, x, reed):
    """A short braced hood. Both versions leave the door swing clear."""
    a, b = p.sub(x), q.sub(x)
    a.box(WOOD, 0, .052, 2.859, 2.929, .199, .132, .011, .77, grain=1)
    a.box(WOOD, 0, .742, 2.563, 2.902, .137, .096, .01, .72, grain=1)
    for s in (-1, 1):
        u = s*1.314
        a.box(WOOD, u, .065, 1.884, .122, .164, .954, .01, .71, grain=3)
        a.beam(WOOD, (u, .099, 2.063), (u, .712, 2.587), .086, .112, c=.714)
        a.box('Cedar', u, .4, 2.493, .129, .848, .117, .01, .76, grain=2)
        for y, z in ((.134, 2.108), (.144, 2.55), (.653, 2.542)):
            b.rod('Pine', (u-.079, y, z), (u+.079, y, z), .018, c=.82, n=7)
        b.box('Iron', u, .772, 2.489, .145, .071, .134, .004, .62)
    for i in range(-2, 3):
        a.beam(WOOD, (.663*i, -.05, 2.969), (.663*i, .824, 2.616), .083, .079, c=.77)

    def sail(i, t):
        u = (i-19)*.077
        return u, .852*t, (3.003-.334*t-.027*sin(4.72*u)**2*sin(pi*t)+.004*sin(34*u))

    def hem(i, t):
        u, y, z = sail(i, 1.)
        return u, y+.011*t+.014*t*sin(17*u), z-t*(.135+.043*cos(9.44*u))

    for i in range(38):
        mat = 'Ware_Straw' if reed else ('Flax' if i % 8 in (1, 2) else 'Indigo')
        for j in range(4):
            sheet(a, mat, [sail(i, j/4), sail(i+1, j/4), sail(i+1, (j+1)/4),
                           sail(i, (j+1)/4)], .78 if reed else .93)
        if not reed:
            for start, end, fabric in ((0., .66, mat), (.66, .78, 'MilkCloth'), (.78, 1., mat)):
                sheet(b, fabric, [hem(i, start), hem(i+1, start),
                                  hem(i+1, end), hem(i, end)], .87)
    if reed:
        for i in range(22):
            y = i*.039
            z = 3.008-.393*y
            b.rod('Ware_Straw', (-1.477, y, z), (1.474, y, z), .019,
                  c=b.rng.uniform(.65, .95), n=5, end=.86)
        for i in range(-2, 3):
            b.rod('Rope', (.649*i, .011, 3.029), (.649*i, .848, 2.706), .011, n=6)
    else:
        b.rod('Cedar', (-1.477, .795, 2.627), (1.477, .795, 2.627), .038, n=9)


def hanging(p, width, length, main, border, phase=0., overfold=.117, pattern='lozenge'):
    """A folded, woven panel with a striped border, lozenges and fringe."""
    # The same UV coordinates continue across the stripes. The overfold at
    # the rail and the weighted fringe keep a sense of thickness at eye level.
    count = 24

    def point(i, t):
        u = i/count
        return ((u-.5)*width+.019*sin(4*u+phase)*t,
                .034*sin(26*u+phase+.56*t)*(.66+.33*t)+.011*cos(42*u)+.017*sin(t*pi),
                -t*length+.022*t*cos(13*u+phase))

    rows = (0., .136, .37, .64, .714, .749, .784, .824, .864, .898, .924, .949, 1.)
    for i in range(count):
        for j, (l, r) in enumerate(zip(rows, rows[1:])):
            if pattern == 'linen':
                mark = j in (9, 11)
            elif pattern == 'check':
                mark = j in (4, 9) or (j in (6, 7, 8) and (j+i//2) % 2)
            else:
                mark = (j in (4, 9) or i in (1, 22) or
                        (j == 7 and i % 6 in (1, 2, 3, 4)) or
                        (j in (6, 8) and i % 6 in (2, 3)))
            mat = border if mark else main
            vertices = [(i, l), (i+1, l), (i+1, r), (i, r)]
            sheet(p, mat, [point(u, t) for u, t in vertices], .925,
                  [(width*u/(count*.42), length*t/.42) for u, t in vertices])
        a, b = point(i, 0.), point(i+1, 0.)
        sheet(p, main, [a, b, (b[0], -overfold, .001), (a[0], -overfold, .001)], .86)
    for i in range(1, count, 2):
        x, y, z = point(i, 1.)
        p.rod(main, (x, y, z+.008), (x+.007*sin(i), y+.01, z-.047+.013*sin(i)),
              .006, n=5, end=.59)


def herb(p, hanging=False):
    """Cut stems with folded lanceolate leaves, bound at the narrow end."""
    s = -1. if hanging else 1.
    for j in range(5):
        stem = p.sub(a=j*137.6)
        rise = p.rng.uniform(.249, .374)
        reach = p.rng.uniform(.046, .115)
        stem.rod('GreenRush', (0, 0, 0), (reach, 0, rise*s), .006, n=5, end=.48)
        for i in range(4):
            t = .26+.141*i
            leaf = stem.sub(reach*t, 0, t*rise*s, 64. if i % 2 else -64.)
            m = ('VineGreen', 'MossTip', 'GreenRush')[(i+j) % 3]
            l = p.rng.uniform(.075, .124)
            a, b = (0, 0, 0), (l*.51, 0, .075*s)
            tip = (l, .011, .057*s)
            for sign in (-1, 1):
                edge = (l*.46, sign*.023, .053*s)
                sheet(leaf, m, [a, edge, b], .76+.03*i)
                sheet(leaf, m, [edge, tip, b], .84+.03*i)
        if j % 2 == 0:
            stem.round('DryRose' if hanging else 'Wheat', reach, 0, rise*s-.021,
                       .018, height=.047, n=6, c=.88)
    if hanging:
        p.ring('Rope', 0, 0, -.052, .029, .009, 9, 4)


def scales(p):
    p.rod('Bronze', (0, 0, 0), (0, 0, -.142), .014, n=8)
    p.rod('UmberBronze', (-.354, 0, -.143), (.354, 0, -.128), .013, n=8)
    p.rod('Bronze', (0, -.032, -.138), (0, .032, -.138), .026, n=9)
    for s in (-1, 1):
        x = .312*s
        tray = p.sub(x, 0, -.52+.007*s)
        tray.lathe('Bronze', 0, 0, 0, [(0, .029), (.013, .083), (.04, .125),
                   (.048, .126), (.048, .119), (.017, .081), (.005, .031)], n=14, c=.81)
        for j in range(3):
            ang = tau*j/3
            tray.rod('Rope', (0, 0, .389), (.122*cos(ang), .122*sin(ang), .038),
                     .0045, n=5)
        if s < 0:
            tray.drum('UmberBronze', 0, 0, .004, .041, .059, n=8, top=.029, b=.004)


def lamp(p):
    """Unlit hanging oil dish and a forged wall bracket, without a light actor."""
    p.box('Iron', 0, .016, -.282, .089, .049, .327, .006, .68)
    p.box('Iron', 0, .235, -.028, .052, .517, .043, .006, .72, grain=2)
    p.rod('Iron', (0, .031, -.226), (0, .368, -.017), .013, n=7)
    for z in (-.235, -.061):
        p.rod('Bronze', (0, .026, z), (0, .057, z), .016, n=7, end=.73)
    p.rod('Iron', (0, .439, .011), (0, .439, -.101), .012, n=7)
    loop(p, 'Bronze', (0, .439, -.136), .042, .046, .009, 13)
    cup = p.sub(0, .439, -.568)
    cup.lathe('Bronze', 0, 0, 0, [(0, .029), (.022, .045), (.04, .107),
              (.09, .147), (.11, .151), (.116, .143), (.099, .132),
              (.053, .096), (.04, .039)], n=16, c=.87)
    cup.ring('Iron', 0, 0, .101, .149, .009, 16, 5, c=.72)
    for j in range(3):
        ang = j*tau/3+pi*.5
        a, b = .142*cos(ang), .142*sin(ang)
        cup.rod('UmberBronze', (a, b, .101), (0, 0, .389), .005, n=6)
        cup.round('Bronze', a, b, .087, .018, n=7)


def herbalist(p, q, body):
    x = -2.57
    shade(p, q, x, True)
    bench(p, q, body, x, 2.558, .918)
    counter = q.sub(x=x, z=.918)
    # Mortar with stone pestle, lidded jars and scales hung from the beam.
    counter.lathe('Limestone', -.763, .413, 0, [(0, .111), (.057, .105),
                  (.155, .16), (.209, .166), (.222, .151), (.222, .127),
                  (.153, .124), (.063, .066)], n=14, c=.88)
    counter.rod('Bedrock', (-.734, .417, .083), (-.974, .462, .496),
                .032, c=.87, n=9, end=1.28)
    for i, sign in enumerate((-1, 1)):
        for j in range(2):
            a = counter.sub(.107+sign*.146+j*.031, .217+.264*j, a=i*37+j*72,
                            k=.74+j*.085+i*.12)
            vessel(a, 'Ware_ClayPale' if i == j else 'Ware_Clay', 0)
            a.drum('Pine', 0, 0, .334, .044, .037, n=9, top=.052)
            a.drum(WOOD, 0, 0, .369, .024, .021, n=9, top=.029)
    scales(q.sub(x+.677, .738, 2.574))
    spice = counter.sub(.775, .342, 0, k=1.36)
    bowl(spice, 'Ware_ClayPale')
    spice.round('Wheat', 0, 0, .064, .114, height=.084, n=12, c=.87)
    spice.rod('Pine', (-.009, .017, .114), (.247, .071, .187), .012, n=7)
    for i in range(11):
        t = i*2.41
        spice.round('DryRose', .064*cos(t), .063*sin(t), .131, .009, n=6)
    for i in range(5):
        a = q.sub(x-.862+i*.417, -.302, 1.346, a=i*51., k=.81+.22*sin(i))
        vessel(a, 'Ware_Clay' if i % 2 else 'Ware_ClayPale', 0)
    # The cords descend from the inside rail. The bright cut ends and
    # silhouettes are visible against the unlit workroom.
    q.rod(WOOD, (x-1.16, .181, 2.204), (x+1.16, .181, 2.204), .033, n=8)
    for sign in (-1, 1):
        q.rod('Iron', (x+sign*1.136, -.052, 2.204), (x+sign*1.136, .188, 2.204),
              .021, n=7)
    for i in range(4):
        at = x-1.003+i*.435
        drop = .163+.082*cos(i*3.6)
        q.rod('Rope', (at, .181, 2.21), (at, .181, 2.206-drop), .008, n=5)
        herb(q.sub(at, .181, 2.206-drop, i*43., k=.91+.117*sin(i)), hanging=True)

    bench(p, q, body, 2.546, 2.056, .43, depth=.548, at=.318)
    for i in range(4):
        pot = q.sub((1.818, 2.342, 2.846, 3.251)[i], .313+.061*sin(i*1.78), .43, i*32.,
                    k=(.981, 1.107, .786, .853)[i])
        pot.lathe('Ware_Clay' if i % 2 else 'Ware_ClayPale', 0, 0, 0, [
            (0, .091), (.034, .101), (.136, .146), (.211, .151), (.226, .167),
            (.251, .166), (.251, .139), (.215, .133), (.192, .133)], n=12, c=.85)
        pot.drum('Char', 0, 0, .191, .135, .018, n=12)
        herb(pot.sub(z=.2, k=(.78, 1.29, .91, .87)[i]))

    # A small carved sprig, without an invented trade name or inscription.
    plate = q.sub(z=2.612)
    plate.box(WOOD, 0, .027, -.127, .804, .079, .254, .016, .71, grain=1)
    for s in (-1, 1):
        plate.rod('Bronze', (0, .071, -.072), (s*.302, .071, .036), .008, n=6)
        for i in range(3):
            x, z = .072+.074*i, -.047+.027*i
            plate.profile('Pine', [(s*x, z), (s*(x-.042), z+.048),
                          (s*(x-.04), z+.086), (s*(x+.016), z+.048)],
                          .069, .016, (162, 211, 139))
        plate.rod('Iron', (s*.356, .056, 0), (s*.356, .079, 0), .012, n=7)


def lodging(p, q, body):
    # Bond alternating long and short quoins around both lower corners.
    for s in (-1, 1):
        side = q.sub(s*4.5, 0, a=-90*s)
        for j in range(8):
            w, d = (.463, .246) if j % 2 else (.267, .442)
            z = .689+j*.302
            shade = .78+.094*cos(7*j+s)
            q.box('Limestone', s*(4.541-w*.5), .007, z, w, .073, .294, .009,
                  shade, chip=.59, offset=True)
            side.box('Limestone', s*d*.5, .004, z, d, .077, .294, .008,
                     shade, chip=.56, offset=True)
    # Space to sit between a bedroll, a staff and the water stand.
    bench(p, q, body, -2.618, 2.437, .474, depth=.622, at=.369)
    p.box(WOOD, -2.618, .059, .801, 2.342, .164, .135, .012, .76, grain=1)
    for x in (-3.628, -1.608):
        p.box(WOOD, x, .052, .471, .086, .119, .479, c=.69, grain=3)
    for i in range(2):
        bed = q.sub(-3.366, .358, .618+.257*i, a=-9.+i*24)
        bed.rod('Ware_Sackcloth' if i == 0 else 'Flax', (-.319, 0, 0), (.319, 0, 0),
                .142, c=.87, n=14, end=.946)
        for x in (-.21, .21):
            loop(bed.sub(x=x, a=90), 'Rope', (0, 0, 0), .14, .14, .012, 14)
        for s in (-1, 1):
            bed.rod('MilkCloth', (.307*s, 0, 0), (.329*s, 0, 0), .108, c=.73, n=12)
            bed.rod('Flax', (.327*s, 0, 0), (.342*s, 0, 0), .064, c=.8, n=11)
    q.rod('Pine', (-4.11, .49, 0), (-3.852, .032, 1.768), .022, n=9, end=1.21)
    q.round(WOOD, -3.852, .032, 1.747, .045, n=9)
    loop(q, 'Rope', (-3.843, .075, 1.61), .047, .108, .008)

    x = 2.34
    bench(p, q, body, x, 1.783, .763)
    a = q.sub(x, .355, .763)
    bowl(a.sub(x=-.339, k=1.95), 'Bronze')
    vessel(a.sub(x=.276, a=23., k=1.26), 'Ware_ClayPale')
    bowl(a.sub(x=.617, k=.72))
    vessel(q.sub(3.731, .397, 0, a=-18., k=2.31), 'Ware_Clay', 2)
    body.box('Collision', 3.731, .397, 0, .52, .49, .702)
    # A toothed brick band finishes the top of the lodging gallery.
    for i in range(-19, 20):
        a = q.sub(i*.223, .029, 6.11, a=45.)
        a.box('OldBrick' if i % 5 else 'Limestone', 0, 0, 0, .147, .147, .103,
              .005, c=.77+.09*sin(i), offset=True)
    p.box('PaleBrick', 0, .026, 6.211, 8.793, .234, .074, c=.87)
    # A bias-cut cloth over one sill, attached to its gallery rail.
    hanging(q.sub(.85, .224, 4.113), .88, .743, CLOTH, 'Mulberry', 1.73, .217, 'check')
    lamp(q.sub(1.321, 0, 2.542))


def textiles(p, q, body):
    x = 2.54
    shade(p, q, x, False)
    bench(p, q, body, x, 2.555, .918)
    # Rolled fabric is wrapped around short surviving ends of the beam.
    # Each finished bolt has a different pair of contrasting bands.
    for i, colour in enumerate(('Indigo', 'Saffron', 'Mulberry')):
        t = q.sub(x-.641, .239+.227*(i % 2), 1.035+.194*(i//2),
                  a=1.3-i*1.6)
        t.rod('Cedar', (-.479, 0, 0), (.479, 0, 0), .049, n=9)
        t.rod(colour, (-.394, 0, 0), (.394, 0, 0), .114, n=16)
        for sign in (-1, 1):
            for j in range(2):
                edge = (.292+.038*j)*sign
                t.rod('MilkCloth' if j == 0 else 'Flax', (edge, 0, 0),
                      (edge+.017*sign, 0, 0), .117, n=16, c=.93)
    for i in range(5):
        stack = q.sub(x+.558, .329, .918+.051*i, a=4.71*sin(4*i))
        m = ('Flax', CLOTH, 'Indigo', 'MilkCloth', 'Mulberry')[i]
        stack.box(m, 0, 0, 0, .846-.025*i, .452, .057, .022, c=.89, chip=.42)
        stack.rod(m, (-.38+.011*i, .215, .027), (.38-.011*i, .215, .027),
                  .026, c=.91, n=8)
    for i in range(7):
        shelf = q.sub(x-.937+i*.309, -.31, 1.346)
        shelf.drum('Pine', 0, 0, 0, .087, .248, n=10)
        shelf.drum(('Mulberry', 'MilkCloth', 'Flax', 'Ivy')[i % 4],
                   0, 0, .026, .115, .196, n=13, b=.012)
    # A sample hanging over the front end of the counter.
    hanging(q.sub(x+.519, .769, .931), .934, .727, 'Mulberry', 'Flax', .31)
    for j, dx in enumerate((-.74, -.29, .16, .61)):
        a = q.sub(-2.653+dx, .18, 1.235)
        a.rod(WOOD, (0, -.23, 0), (0, .079, .032), .021, n=7, end=1.14)
        a.rod('Iron', (0, .051, 0), (0, .059, .081), .009, n=6)
        for i in range(3):
            rz = .301+.035*sin(j)+.011*i
            loop(a, ('Saffron', 'Indigo', 'Mulberry', 'Ivy')[j],
                 (.009*i, -.069+.039*i, .023-rz), .116-.009*i, rz, .022, 13)
        for z in (-.146, -.44):
            a.ring('Rope', .011, -.029, z, .127, .008, 14, 5, c=.77)
    p.box(WOOD, -2.723, .023, 1.213, 2.017, .126, .089, c=.78, grain=1)
    # High enough to pass the open leaf, visible well before the display.
    for x in (-1.612, -.332):
        q.box(WOOD, x, .106, 4.116, .064, .321, .067, c=.77, grain=2)
    q.rod('Pine', (-1.671, .216, 4.186), (-.271, .216, 4.186), .033, n=9)
    hanging(q.sub(-.972, .276, 4.219), 1.117, 1.37, 'Indigo', 'Saffron', 1.31)


def hearth(p, q, body):
    # A short log store below two high lights. The dark backing is retained
    # with the shell and the individual sticks are only needed up close.
    x = 2.671
    rack = p.sub(x)
    rack.box('Char', 0, .169, .091, 1.953, .346, .775, c=.65)
    rack.box(WOOD, 0, .378, .035, 2.356, .688, .081, c=.81, grain=1)
    for s in (-1, 1):
        for y in (.057, .673):
            rack.box(WOOD, 1.084*s, y, 0, .099, .107, 1.084, .011, .67, grain=3)
    for i in range(-5, 6):
        rack.beam('Cedar', (.223*i, -.031, 1.286), (.223*i, .797, 1.087), .22,
                  .061, c=.81+.07*sin(i), uvseed=.43*i)
    body.box('Collision', x, .357, 0, 2.249, .698, 1.106)
    for row in range(5):
        for j in range(10 if row % 2 else 11):
            if row >= 3 and j < row-1:
                continue
            dx = (j-5+.5*(row % 2))*.183
            a = q.sub(x+dx, .294, .207+row*.158)
            end = a.rng.uniform(.323, .441)
            r = a.rng.uniform(.079, .095)
            a.rod(WOOD, (0, -.218, 0), (0, end, 0), r,
                  c=a.rng.uniform(.58, .91), n=7, end=.94)
            a.rod('Pine', (0, end-.008, 0), (0, end+.004, 0), r*.816,
                  c=a.rng.uniform(.68, .92), n=7)
            if (row+j) % 3 == 0:
                a.beam('Char', (-.049, end+.006, -.036),
                       (.013, end+.006, .008), .006, .007, c=.83)
    # Drying braids at the window and two baskets on a low seat.
    x = -2.553
    bench(p, q, body, x, 1.986, .374, depth=.543, at=.343)
    for i in range(2):
        a = q.sub(x-.414+.801*i, .321, .374, a=13.-i*28., k=.84+i*.26)
        a.lathe('Ware_Wicker', 0, 0, 0, [(0, .142), (.014, .156), (.17, .215),
                (.271, .223), (.279, .207), (.137, .183), (.03, .141)], 15, c=.79, warp=.037)
        a.ring('Ware_Straw', 0, 0, .268, .222, .017, 15, 5, c=.82)
        loop(a, 'Ware_Straw', (0, 0, .197), .224, .222, .016, 14)
    q.box(WOOD, -1.564, .013, 2.035, .563, .176, .081, c=.81, grain=1)
    for j in range(2):
        a = q.sub(-1.713+j*.238, .163, 2.105)
        a.rod('Pine', (0, -.149, -.042), (0, .049, .007), .016, n=7)
        a.rod('Rope', (0, 0, 0), (0, 0, -.646+.131*j), .014, n=6)
        for i in range(10-j*2):
            bulb = a.sub(.046*cos(i*2.4), .046*sin(i*2.4), -.601+.141*j+.049*i)
            bulb.lathe('MilkCloth' if j else 'DryRose', 0, 0, 0, [
                       (-.044, .013), (-.031, .041), (.003, .047),
                       (.032, .034), (.069, .009)], n=8, c=.87, warp=.07)
            bulb.rod('Ware_Straw', (0, 0, .033), (.009, 0, .096), .006, n=5)


def cask(p, q, body, x, y, scale, open_top):
    a, b = p.sub(x, y, k=scale), q.sub(x, y, k=scale)
    profile = ((0, .256), (.189, .296), (.454, .322), (.724, .296), (.917, .256))
    a.lathe('Char', 0, 0, 0, [(h, r-.012) for h, r in profile]+[
            (.917, .219), (.781, .243), (.367, .259), (.045, .225)], n=16, c=.63)
    # Each stave bulges with the barrel and has its own grain direction.
    for i in range(16):
        l, r = tau*(i+.019)/16, tau*(i+.981)/16
        tint = b.rng.uniform(.68, .94)

        def point(t, j, inset=0.):
            z, radius = profile[j]
            return ((radius-inset)*cos(t), (radius-inset)*sin(t), z)

        for j in range(len(profile)-1):
            b.face('Pine' if i % 4 == 0 else 'Cedar',
                   [point(l, j), point(r, j), point(r, j+1), point(l, j+1)], tint,
                   [(.31*i+u*.198, profile[v][0]/1.81+.31*i)
                    for u, v in ((0, j), (1, j), (1, j+1), (0, j+1))])
        b.face(WOOD, [point(l, -1), point(r, -1), point(r, -1, .034),
                      point(l, -1, .034)], .79)
    if not open_top:
        a.drum('Cedar', 0, 0, .819, .236, .056, n=16, c=.71)
        for i in range(-2, 3):
            half = (.217**2-(i*.081)**2)**.5
            b.box('Char', i*.081, 0, .873, .005, 2*half, .004, c=.64)
        b.drum('Pine', .122, .059, .874, .036, .026, n=9, c=.75, top=.032)
    for z, radius, taper in ((.049, .278, .007), (.251, .315, .003),
                             (.619, .321, -.003), (.816, .288, -.008)):
        a.lathe('Iron', 0, 0, 0, [(z, radius-.014), (z, radius), (z+.044, radius+taper),
                (z+.044, radius+taper-.016)], 16, c=.71, smooth=False, caps=False)
        b.rod('Iron', (0, radius-.008, z+.02), (0, radius+.011, z+.02), .012, n=7)
    body.box('Collision', x, y, 0, .546*scale, .546*scale, .889*scale)


def cooper(p, q, body):
    p.box(WOOD, 0, .021, 3.037, 9.068, .157, .162, c=.76, grain=1)
    for s in (-1, 1):
        p.box(WOOD, s*4.338, .022, .567, .181, .146, 2.47, .009, .73, grain=3)
        p.beam(WOOD, (s*4.338, .044, 2.289), (s*3.624, .044, 3.055), .108, .115, c=.76)
        for x, z in ((4.338, 2.339), (4.338, 3.118), (3.698, 3.093)):
            q.rod('Pine', (s*x, .088, z), (s*x, .123, z), .022, n=8, end=.91)
    cask(p, q, body, -2.169, .37, 1.04, True)
    cask(p, q, body, -3.019, .449, .824, False)
    for i in range(6):
        left = -4.087+.098*i
        q.beam('Pine' if i % 3 else 'Cedar',
               (left, .38+.041*sin(i), 0), (left+.117, .047, 1.242+.132*cos(i)),
               .093, .031, c=.77+.1*cos(i))
    body.box('Collision', -3.801, .222, 0, .54, .371, 1.144)
    # Spare trussing hoops share a peg beneath a high, protected opening.
    p.box(WOOD, -2.44, .067, 1.394, 1.298, .154, .104, c=.76, grain=1)
    for i in range(3):
        q.rod('Iron', (-2.822+i*.404, .084, 1.453),
              (-2.822+i*.404, .297, 1.477), .015, n=7)
        loop(q, 'Iron' if i % 2 else WOOD, (-2.822+i*.404, .159+i*.044, 1.188),
             .292, .305, .017, 18, 6)

    x = 2.56
    bench(p, q, body, x, 2.746, .84, depth=.766, at=.412)
    work = q.sub(x, .406, .84)
    # Assembly jig, stave and drawknife on the bench.
    for sign in (-1, 1):
        work.box(WOOD, .436*sign, 0, 0, .137, .397, .094, .012, .76, grain=2)
        work.rod('Pine', (.436*sign, .111, .043), (.436*sign, .111, .199), .021, n=7)
    outline = [(-.739, .037), (-.442, .098), (.013, .149), (.434, .098), (.766, .037),
               (.766, .064), (.437, .133), (.013, .187), (-.437, .133), (-.739, .064)]
    work.profile('Pine', outline, 0, .164, .89)
    tool = work.sub(-.079, -.098, .186, 67.)
    tool.beam('Iron', (-.185, 0, 0), (.185, 0, 0), .054, .019, c=.85)
    for sign in (-1, 1):
        tool.rod('Iron', (.184*sign, 0, 0), (.194*sign, .172, .018), .008, n=6)
        tool.rod('Cedar', (.189*sign, .075, .011), (.195*sign, .211, .024), .025, n=8)
    work.rod(WOOD, (.871, -.231, .029), (1.036, .249, .029), .028, c=.77, n=8)
    work.rod('Pine', (.801, -.103, .081), (1.033, -.181, .081), .078, n=10)
    for i in range(9):
        shaving = work.sub(-1.134+.131*i, .18+.061*sin(i*17), .022, a=i*31.)
        for j in range(8):
            def curl(t, y):
                return (.041*cos(t*pi*.303), y+.003*t, .024*sin(t*pi*.303))
            sheet(shaving, 'Pine', [curl(j, 0), curl(j+1, 0), curl(j+1, .013),
                                    curl(j, .013)], .86)
    # Squared mallet, irons and a shallow plane behind the work.
    rack = q.sub(x, -.173, 1.823)
    rack.box(WOOD, 0, .024, -.094, 2.342, .169, .119, c=.73, grain=1)
    for j in range(6):
        a = rack.sub(-.867+j*.347, .129, -.041)
        a.rod('Pine', (0, -.117, 0), (0, .052, .017), .02, n=7)
        a.rod(WOOD, (0, 0, -.352), (0, 0, .041), .027, n=8)
        if j % 3 == 0:
            a.box('Cedar', 0, .011, -.027, .237, .116, .116, .009, .81, grain=1)
        else:
            a.profile('Iron', [(-.051, .018), (.051, .018), (.073, .179),
                               (-.073, .179)], 0, .029, .84)
    for i in range(3):
        rack.box('Pine', .189+.09*i, -.132, -.557+.049*i, 1.326, .213,
                 .052, .005, c=.73+.05*i, grain=1)


def linen(p, q, body):
    # Recessed upper door framed by a short projecting wooden gallery.
    p.box(WOOD, 0, .372, 3.344, 3.907, .829, .116, c=.66, grain=1)
    body.box('Collision', 0, .384, 3.336, 3.914, .793, .149)
    for i in range(-8, 9):
        q.box('Cedar', .226*i, .394, 3.456, .222, .803, .034, .005,
              c=.76+.026*cos(i*2), grain=2, offset=True)
    for i in range(-2, 3):
        x = .818*i
        p.box(WOOD, x, .364, 3.223, .121, .824, .126, c=.71, grain=2)
        p.beam(WOOD, (x, .022, 2.838), (x, .628, 3.245), .103, .11, c=.69)
        q.box('Cedar', x, .721, 3.214, .14, .167, .148, .009, .81, grain=2)
    for s in (-1, 1):
        p.box(WOOD, s*1.823, .697, 3.459, .126, .137, .876, .011, .68, grain=3)
        p.box(WOOD, s*1.823, .318, 4.152, .129, .746, .088, c=.77, grain=2)
        q.drum('Cedar', s*1.823, .697, 4.333, .085, .059, n=8, top=.045)
        for j in range(3):
            p.box(WOOD, s*1.823, .121+j*.192, 3.454, .064, .066, .708, c=.76, grain=3)
    p.box(WOOD, 0, .699, 4.152, 3.891, .131, .088, .009, .8, grain=1)
    p.box(WOOD, 0, .699, 3.506, 3.681, .095, .084, c=.79, grain=1)
    for i in range(-9, 10):
        p.box(WOOD, .179*i, .699, 3.588, .054, .067, .568, c=.72, grain=3)
        q.box(WOOD, .179*i, .699, 4.052, .079, .087, .092, .008,
              c=(129, 174, 152), grain=3)
    for i, (x, w, l) in enumerate(((-1.083, .813, 1.005), (.028, 1.106, .718), (1.217, .717, .951))):
        hanging(q.sub(x, .821, 4.247), w, l, ('MilkCloth', CLOTH, 'Flax')[i],
                ('Ivy', 'Indigo', 'Mulberry')[i], i*.703, pattern='linen' if i != 1 else 'check')

    # Rainwater trough, pitcher and a bound broom at street level.
    x = -2.51
    for s in (-1, 1):
        p.box('Blocks', x+s*.671, .385, -.046, .283, .529, .492, .019, .85)
    p.box('Battered', x, .387, .395, 2.06, .696, .153, .027, .8)
    for s in (-1, 1):
        p.box('Limestone', x+s*.966, .387, .533, .13, .703, .241, .019, .75)
        p.box('Limestone', x, .387+s*.29, .531, 1.818, .128, .244, .017, .77)
    p.box('Bedrock', x, .388, .542, 1.797, .456, .069, c=.55)
    body.box('Collision', x, .387, 0, 2.058, .699, .753)
    hanging(q.sub(x-.477, .799, .781), .484, .429, 'Flax', 'Ivy', .755, pattern='linen')
    vessel(q.sub(x+.53, .36, .611, a=-18., k=1.393), 'Ware_Clay', 2)
    vessel(q.sub(2.012, .315, 0., a=23., k=1.917), 'Ware_ClayPale', 2)
    vessel(q.sub(2.596, .387, 0., a=17., k=1.349))
    body.box('Collision', 2.273, .35, 0, .945, .339, .486)
    q.rod('Pine', (3.644, .378, .179), (3.381, .041, 1.779), .021, n=8)
    for j in range(16):
        a = tau*j/16
        q.rod('Ware_Straw', (3.608+.036*cos(a), .339+.036*sin(a), .348),
              (3.663+.145*cos(a), .447+.083*sin(a), .01+.01*sin(5*a)), .018,
              c=.79+.13*cos(3*a), n=5, end=1.193)
    q.ring('Rope', 3.626, .361, .271, .062, .014, n=12, sides=5)


def fittings(shell, details, body, k):
    (herbalist, lodging, textiles, hearth, cooper, linen)[k](shell, details, body)
