"""Western market gardens at the Theodosian land walls.

Odo of Deuil describes vegetable plots and hoe work here in 1147/48.
B. Pitarakis, Istanbul Unbound, ch. 1, reproduces the account [1].
Koder's study of the Constantinople calendar and food storage [2] supports
the choice of cabbages and onions. Neither their colour nor these particular
growers, plots, implements or sorting arrangements are documented.

The Aetios and Aspar reservoirs lie in the wider belt between walls [3].
The small shaft below is independent of them. Their use and water level in
1150 are left open. The lever and bucket borrow the principle of the
shaduf [4], a comparative reconstruction with no local attribution.

[1] https://e-book.fwf.ac.at/api/object/o%3A2136/download#page=37
[2] https://journals.univie.ac.at/index.php/rhy/article/view/5768
[3] https://istanbul-su.rich.ru.nl/instaltype/list/
[4] https://sites.utexas.edu/butzer/wp-content/uploads/sites/6106/2017/07/Butzer-1985-IrrigationEasternSpai.pdf#page=3
"""
from math import cos, sin, tau


TITLE = 'Gardens of the land walls'
STORY = 'A bucket swings over the garden well while red onions dry above the harvest.'
SOURCES = (
    'https://e-book.fwf.ac.at/api/object/o%3A2136/download#page=37',
    'https://journals.univie.ac.at/index.php/rhy/article/view/5768',
    'https://istanbul-su.rich.ru.nl/instaltype/list/',
    'https://sites.utexas.edu/butzer/wp-content/uploads/sites/6106/2017/07/Butzer-1985-IrrigationEasternSpai.pdf#page=3',
)
MOTIFS = ('Counterweighted well sweep', 'Cabbages and onion braids')

MADDER = (161, 41, 55, 255)
FLAX = (237, 216, 159, 255)
MOSS = (64, 121, 81, 255)


def _well(p):
    # The dark, inset bottom keeps ordinary terrain out of sight in the shaft.
    p.lathe('Rubble', 0, 0, 0,
            [(-.43, .53), (.39, .56), (.406, .428), (.198, .422)],
            12, caps=False, smooth=False, c=.79)
    p.drum('Bedrock', 0, 0, .201, .43, .026, n=12, c=(14, 26, 32, 255))
    for i in range(12):
        a = tau * i / 12 + .004
        b = tau * (i+1) / 12 - .004
        r = .596 + .009 * sin(2.4*i)
        h = .521 + .007 * cos(1.9*i)
        rim = [(d*cos(t), d*sin(t)) for d,t in
               ((r,a), (r,b), (.397,b), (.397,a))]
        p.floorpoly('Bedrock', rim, h, .133, c=.895+.079*sin(i*2.))


def _pail(p):
    # Flared staves, rolled lip, inset bottom, hoops and a curved bail.
    p.lathe('Wood', 0, 0, 0,
            [(0., .134), (.322, .176), (.327, .155), (.026, .119)],
            10, c=.94, smooth=False, caps=False)
    p.drum('Wood', 0, 0, .009, .131, .028, 10, c=.42)
    for z in (.049, .263):
        r = .140 + .13*z
        p.lathe('Iron', 0, 0, 0,
                [(z-.005, r-.009), (z, r), (z+.024, r+.003), (z+.029, r-.006)],
                n=10, caps=False, c=.77)
    for s in (-1, 1):
        base = (.17*s, 0, .281)
        bend = (.118*s, 0, .449)
        p.rod('Iron', base, bend, .012, n=5)
        p.rod('Iron', bend, (0, 0, .518), .011, n=5)
        p.rod('Iron', (.151*s, 0, .276), (.193*s, 0, .276), .021, n=6)


def _chard(p):
    # A low bed beside the post. Light runs along the central rib
    # of each blade and the folded edges return towards the ground.
    p.box('Rubble', 0, 0, -.344, .893, .541, .524, b=.014, chip=.23, c=.67)
    p.box('Bedrock', 0, 0, .172, .869, .504, .025, c=(68, 47, 32, 255))
    for x,y,s in ((-.288, .037, .85), (.055, .124, .948), (.225, -.118, .707)):
        for j in range(7):
            q = p.sub(x, y, .181, a=137.*j+72.*s, k=s)
            width = .065+.009*cos(4*j)
            d = .072+.025*j
            h = .433-.036*j
            base = (0, 0, 0)
            spine = (.46*d, 0, .69*h)
            tip = (d, 0, h)
            for side in (-1, 1):
                shoulder = (.54*d, width*side, .56*h)
                lip = (.923*d, .724*width*side, .886*h)
                mid = (255, 226, 147, 255)
                edge = (127+12*j, 214, 178, 255)
                q.face('VineGreen', [base, spine, shoulder],
                       [(142, 120, 68, 255), mid, edge])
                q.face('VineGreen', [shoulder, spine, tip, lip],
                       [edge, mid, edge, edge])


def _sweep(p):
    _well(p.sub(.947, 0))
    _chard(p.sub(-1.128, .236, a=-9.))
    # A forked timber carries the transverse pin. The two arms balance
    # about a single axis, with a sling on the shorter end.
    x0, h = -.554, 1.838
    p.rod('Wood', (x0-.042, .019, -.437), (x0, 0, 1.48),
          .144, n=8, end=.745, c=.70)
    for s in (-1, 1):
        p.beam('Wood', (x0, s*.058, 1.201), (x0, s*.145, 1.994),
               .113, .127, c=.887)
        p.rod('Wood', (x0, .421*s, -.32), (x0, .057*s, .81),
              .052, n=6, c=.81)
        p.rod('Iron', (x0, s*.182, h), (x0, s*.223, h), .066, n=8)
    p.rod('Wood', (x0, -.264, h), (x0, .28, h), .047, n=8)
    p.drum('Rope', x0, 0, 1.281, .166, .085, n=10, c=.916)

    def arm(x):
        return x, 0., h + (x-x0)*.548

    p.rod('Wood', arm(-1.45), arm(1.08), .093, n=8, end=.526, c=.864)
    for x, r in ((-1.316, .105), (.947, .069)):
        p.rod('Rope', arm(x-.061), arm(x+.061), r, n=8, c=.868)
    weight = [(-1.505, .973), (-1.449, .856), (-1.152, .847),
              (-1.103, .959), (-1.157, 1.104), (-1.383, 1.13), (-1.49, 1.093)]
    p.profile('Bedrock', weight, 0, .242, c=.668)
    for x in (-1.392, -1.204):
        for s in (-1, 1):
            corner = (x, s*.129, 1.111)
            p.rod('Rope', arm(-1.316), corner, .016, n=4, c=.849)
            p.rod('Rope', corner, (x, s*.126, .843), .016, n=4, c=.846)
        p.rod('Rope', (x, -.132, .843), (x, .132, .843), .016, n=4, c=.832)
    _pail(p.sub(.947, 0, .855, a=-11.))
    p.rod('Rope', arm(.947), (.947, 0, 1.367), .016, n=6, c=.943)
    p.drum('Rope', .947, 0, 1.346, .027, .087, n=6, c=.785)

    # A hoe with the blade in the earth, its shaft resting on the fork.
    p.profile('Iron', [(.017, -.295), (.269, -.287), (.25, .061),
                       (.166, .172), (.111, .173), (.030, .076)],
              .294, .043, c=.849)
    p.rod('Wood', (.141, .277, .109), (-.81, .148, 1.703), .031, n=7)
    p.rod('Iron', (.146, .295, .121), (.053, .282, .276), .046, n=6)

    # The short tail of the striped cloth falls behind the long one.
    cross = [(-.067, -.283), (-.064, .014), (-.033, .048),
             (.026, .049), (.054, .016), (.071, -.156),
             (.029, -.356), (.093, -.544), (.097, -.568), (.094, -.619)]
    for i in range(len(cross)-1):
        def point(j, k):
            x, z = cross[j]
            return (x0+x+.021*sin(k*2.28+j*.413),
                    .19+k*.041+.045*min(1., max(0., -z)*4),
                    h+z+.014*cos(j*.77+k*.438))
        for k in range(3):
            p.face('Linen', [point(i,k), point(i,k+1), point(i+1,k+1), point(i+1,k)],
                   FLAX if i==7 else MOSS if i==8 else MADDER)

def _cabbage(p):
    # Layered cupped leaves grow around a dense pale heart. A light
    # midrib bends each double panel and the outer margins curl back.
    p.lathe('Linen', 0, 0, 0, [(0, .059), (.065, .119), (.18, .134),
                               (.251, .102), (.279, 0)],
            n=7, c=(178, 210, 109, 255), caps=False)
    for j in range(8):
        a = j*2.39996
        q = p.sub(a=a*360/tau)
        outside = j>=5
        t = .974+.073*sin(j*4.)
        root = (.017, 0, .018)
        spine = (.167, 0, .129)
        crown = (.207 if outside else .142, 0, (.192 if outside else .235)*t)
        tip = (.238 if outside else .035, 0, (.183 if outside else .292)*t)
        for s in (-1, 1):
            lobe = (.113, s*.104, .102)
            lip = (.166 if outside else .107, s*.093, (.166 if outside else .224)*t)
            scallop = (.216 if outside else .058, s*.055, (.192 if outside else .273)*t)
            pale = (239, 255, 227, 255)
            green = (131+j*9, 184+j*8, 195, 255)
            shadow = (87, 135, 115, 255)
            q.face('VineGreen', [root, spine, lobe], [shadow, pale, green])
            q.face('VineGreen', [lobe, spine, crown, lip], [green, pale, pale, green])
            q.face('VineGreen', [lip, crown, tip, scallop], [green, pale, pale, green])


def _braid(p, count, drop):
    # Red bulbs spiral around the stalk. Short dry roots break the outline.
    p.rod('Rope', (0, 0, 0), (0, 0, -drop-(count-.465)*.088), .023, n=5, c=.882)
    for i in range(count):
        a = i*2.42
        x, y = .049*cos(a), .049*sin(a)
        z = -drop-i*.088
        r = .074+.007*sin(i*2.)
        p.lathe('Apples', x, y, z,
                [(-.061, 0), (-.044, .757*r), (-.015, r), (.032, .894*r), (.071, 0)],
                n=5, caps=False, c=(219-19*(i%3), 135+15*(i%4), 247, 255))
        for s in (-1, 1):
            p.face('Rope', [(x-.011, y, z-.053), (x+.009, y, z-.053),
                            (x+s*.014, y-.012*s, z-.082)], .76)
        p.face('Rope', [(x-.017, y, z+.046), (x+.019, y, z+.046),
                        (.011, 0, z+.101), (-.013, 0, z+.101)], .963)


def _cloth(p):
    # Cloth carried from under the back of the crate over the bench edge.
    path = ((-.327, .803), (.352, .805), (.399, .789), (.408, .544),
            (.426, .392), (.434, .357), (.439, .327), (.448, .274))

    def hem(i, j):
        y,z = path[j]
        f = max(0., (.81-z)*2)
        t = i/10
        return (-.109+1.052*t+.028*f,
                y+.036*sin(19*t+f)*f,
                z+.021*cos(11*t-.8*f)*f)

    for i in range(10):
        for j in range(len(path)-1):
            colour = FLAX if j in (4, 6) else MADDER if j==5 else MOSS
            p.face('Linen', [hem(i,j), hem(i+1,j), hem(i+1,j+1), hem(i,j+1)], colour)


def _bench(p):
    for s in (-1, 1):
        for d in (-1, 1):
            p.beam('Wood', (s*.858, d*.458, -.429),
                   (s*.739, -d*.176, .675), .084, .109, c=.792)
        p.box('Wood', s*.741, 0, .605, .139, .711, .116, c=.762, grain=2)
    p.box('Wood', 0, 0, .249, 1.667, .125, .102, c=.735, grain=1)
    for j in range(3):
        p.box('Wood', 0, (j-1)*.253, .718, 2.116, .248, .076, c=.765+.075*j, grain=1)

    # One overhung pole with a knee brace on the back of the trestle.
    p.rod('Wood', (-.791, -.401, -.409), (-.733, -.36, 1.988), .066,
          n=7, c=.821, end=.717)
    p.rod('Wood', (-1.007, -.292, 1.886), (.249, -.292, 1.804),
          .043, n=7, c=.876)
    p.beam('Wood', (-.743, -.362, 1.432), (-.29, -.297, 1.836),
           .071, .064, c=.789)
    for z in (1.842, 1.904):
        p.rod('Rope', (-.801, -.351, z), (-.681, -.301, z-.011), .062, n=7, c=.761)
    for x, n, d in ((-.541, 6, .226), (-.236, 7, .307), (.071, 5, .212)):
        _braid(p.sub(x, -.292, 1.876-(x+1.)*.065), n, d)

    _cloth(p)
    p.box('Basket', .439, .004, .793, 1.011, .632, .078, c=.702)
    for s in (-1, 1):
        p.box('Basket', .439, .004+s*.307, .856, 1.037, .044, .113, c=.956)
        p.box('Basket', .439+s*.488, .004, .853, .053, .594, .142, c=.793)
        p.box('Wood', .439, .004+s*.307, .961, 1.054, .051, .032, c=.855)
    for j,(x,y,k) in enumerate(((.221,.114,1.055), (.575,.125,1.024),
                                (.361,-.119,.951), (.701,-.107,.877))):
        _cabbage(p.sub(x, y, .863, a=77*j, k=k))

    # The fifth head is being trimmed on the free end of the bench.
    _cabbage(p.sub(-.461, .123, .784, a=-38, k=1.102))
    p.rod('Wood', (-.966, .244, .817), (-.904, .061, .817), .025, n=6)
    knife = p.sub(-.904, .061, .785, a=108.7)
    knife.floorpoly('Iron', [(-.205, -.014), (-.116, .023), (.014, .022),
                             (.011, -.012), (-.086, -.019)], .02, .012, c=.937)


def make(p, variant):
    if variant == 0:
        _sweep(p)
    elif variant == 1:
        _bench(p)
    else:
        raise ValueError(variant)
