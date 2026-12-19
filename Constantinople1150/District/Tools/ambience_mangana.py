"""Mangana, the last of the May herbs.

B · Ethan Schmidt, The Monastery of Mangana (Database of Religious History),
https://zenodo.org/records/12574168 places St George's on the eastern tip of
the peninsula. Constantine IX's eleventh-century complex included a hospital,
gardens and lodging for poor and infirm people.

A for the named institution, C here · John II's October 1136 Pantokrator
typikon, trans. Robert Jordan, document 28 in Byzantine Monastic Foundation Documents,
https://macedonia.kroraina.com/bbi/dos_byzantine_monastic_foundation_documents_2000.pdf#page=813
budgets sieves and a May herb harvest for the chief pharmacist at Pantokrator.
This is a contemporary parallel from another institution in the same city.

C · The small flat foot, trefoil lip, single handle and contrasting two-eared
cup draw on the Middle Byzantine vessels discussed by Koçyiğit, Gölcük and
Çibuk (2021), figs. 4–5 and accompanying discussion, from the Troy Museum.
https://dergipark.org.tr/en/pub/tubaked/article/877389
These pieces lack stratified provenance. Their forms are analogies only.

D · The wayside bench, traveller, sunshade, foliage, textiles, equipment,
dimensions and street placement are original artistic interpretations.
"""
from math import cos, pi, sin


TITLE = 'Mangana'
STORY = 'A traveller has left a bag beside a cool jug while the May herbs dry in the shade.'
SOURCES = (
    'https://zenodo.org/records/12574168',
    'https://macedonia.kroraina.com/bbi/dos_byzantine_monastic_foundation_documents_2000.pdf#page=813',
    'https://dergipark.org.tr/en/pub/tubaked/article/877389',
)
MOTIFS = ('Herbs under a linen hood', 'A traveller’s bench and water jug')

SEA = (55, 111, 102, 255)
SAGE = (112, 154, 142, 255)
EARTH = (177, 199, 194, 255)
HONEY = (233, 185, 96, 255)
FLAX = (240, 224, 184, 255)
LEAVES = ((143, 233, 248, 255), (225, 240, 212, 255), (255, 184, 124, 255))


def _leaf(p, base, tip, a, w, tint):
    # Crop one serrated leaf of the project's own nettle atlas. Fold the
    # geometry along its midrib. The UV stem meets the core of each bundle.
    x, y, z = base
    u, v, h = tip
    ca, sa = cos(a), sin(a)

    def rail(k):
        roll = abs(k)*.45*w
        return ((x + k*w*sa, y - k*w*ca, z - roll),
                (u + k*w*sa - roll*ca, v - k*w*ca - roll*sa, h))

    for left, right in ((-1, 0), (0, 1)):
        l, t = rail(left)
        r, b = rail(right)
        vl, vr = .151+.097*left, .151+.097*right
        p.face('Garden_nettle_plant', [l, r, b, t], tint,
               [(.201, vl), (.201, vr), (.009, vr), (.009, vl)])


def _blossom(p, a, drop, dye):
    ca, sa = cos(a), sin(a)
    head = (.133*ca, .133*sa, -drop-.108)
    p.rod('Rush', (0, 0, .231-drop), head, .006, n=3, end=.54)
    x, y, z = head
    for i in range(5):
        b = a + i*2*pi/5
        dx, dy = .025*cos(b), .025*sin(b)
        p.face('Linen', [head, (x+dx-.54*dy, y+dy+.54*dx, z-.018),
                          (x+.79*dx, y+.79*dy, z-.026),
                          (x+dx+.54*dy, y+dy-.54*dx, z-.018)], dye)


def _spray(p, index, drop, phase):
    # A short cord supports the stalks just below the drying rod.
    p.rod('Rope', (0, 0, .006), (0, 0, -.155), .012, n=4)
    p.rod('Rush', (0, 0, -.082), (0, 0, -drop), .024, end=.27, n=5)
    p.drum('Basket', 0, 0, -.153, .033, .037, n=6)
    count = (14, 18, 12, 17, 14)[index]
    for j in range(count):
        a = j * 2.39996 + phase
        h = .147 + (drop - .236) * j/count
        r = (.127 + .063*sin(j*pi/count)) * (.88 + .17*cos(j*4.+phase))
        x, y = r*cos(a), r*sin(a)
        tip = (x, y, -h - .162 - .059*sin(j+phase) - .045*(j % 3))
        _leaf(p, (0, 0, -h), tip, a, .055+.015*(j % 3), LEAVES[(index + (j % 4 == 1)) % 3])
    if index != 2:
        _blossom(p, phase+.2, drop, FLAX)
        _blossom(p, phase+2.9, drop-.063, HONEY)


def _hood(p):
    # The two freestanding posts carry transverse cantilevers and a raised
    # central ridge. The stitched selvage sags slightly between the ribs.
    for s in (-1, 1):
        x = s * 1.215
        p.box('Wood', x, -.303, -.42, .107, .103, 2.724, grain=3, c=.72)
        p.beam('Wood', (x, -.412, 2.288), (x, .451, 2.288), .073, .094, c=.762)
        p.beam('Wood', (x, -.305, 1.946), (x, .326, 2.28), .066, .08, c=.683)
        for y in (-.349, .395):
            p.beam('Wood', (s*1.37, y, 2.283), (s*.024, y, 2.676), .068, .076, c=.805)
    p.rod('Wood', (0, -.431, 2.665), (0, .446, 2.665), .062, n=8, c=.734)
    p.rod('Wood', (-1.293, -.038, 2.086), (1.293, -.038, 2.086), .036, n=7)
    # Each half of the hood ends in three scallops. The hem and stripe are
    # adjacent textile panels, keeping a single surface throughout.
    def seam(i):
        x = (i-9) * (1.428/9)
        z = 2.727 - .292 * abs(x)
        belly = .029 * sin(pi*x/1.428)**2
        tuck = .041 * sin(i*pi/3.)**2
        return ((x, -.459, z-.18*belly), (x, -.349, z), (x, .012, z-belly),
                (x, .395, z), (x, .484, z-.18*belly),
                (x, .51+tuck, z-.09-tuck), (x, .515+tuck, z-.117-tuck),
                (x, .523+tuck, z-.141-tuck))
    for i in range(18):
        l, r = seam(i), seam(i+1)
        dye = FLAX if i in (1, 16) else SEA if i in (0, 8, 9, 17) else SAGE
        for j, colour in enumerate((dye, dye, dye, dye, SEA, HONEY, SEA)):
            p.face('Linen', [l[j], r[j], r[j+1], l[j+1]], colour)


def _sieve(p, full):
    p.lathe('Basket', 0, 0, 0, [(0, .193), (.084, .219), (.096, .208), (.025, .181)],
            n=10, c=.92, caps=False)
    p.drum('Linen', 0, 0, .013, .201, .016, n=10, c=FLAX)
    if full:
        for i in range(12):
            a = i*2.39996
            _leaf(p, (0, 0, .028), (.168*cos(a), .168*sin(a), .146 + .042*sin(4*a)),
                  a, .047, LEAVES[i % 3])


def _rack(p):
    _hood(p)
    for s in (-1, 1):
        p.box('Wood', 1.214*s, .379, -.352, .095, .103, 1.11, c=.681, grain=3)
        p.box('Wood', 1.213*s, .039, .706, .102, .786, .103, c=.714, grain=2)
    p.box('Wood', 0, .366, .688, 2.41, .063, .122, c=.692, grain=1)
    for y in (-.136, .253):
        p.box('Wood', 0, y, .802, 2.605, .385, .066, c=.851, grain=1)
    for i, drop in enumerate((.616, .452, .525, .721, .507)):
        x = (-.942, -.539, -.211, .287, .689)[i]
        _spray(p.sub(x, -.038, 2.086), i, drop, .93*i)
    _sieve(p.sub(-.882, .146, .866), False)
    _sieve(p.sub(-.874, .141, .939), True)
    _sieve(p.sub(-.299, .193, .866, k=1.121), True)
    # Stone mortar and its resting pestle.
    p.lathe('Bedrock', .704, .128, .866,
            [(0, .111), (.043, .11), (.173, .17), (.209, .167), (.207, .132), (.06, .072)],
            n=9, c=.964)
    p.rod('Wood', (.692, .126, .917), (.948, .116, 1.315), .033, n=7, c=.96, end=.76)


def _rim(p):
    """Trefoil lip formed by pinching three hollows in the cylindrical neck."""
    def point(i, z, radius, pinch):
        a = 2*pi*i/15.
        r = radius * (1. + pinch*cos(3*a))
        return (r*cos(a), r*sin(a), z+.012*pinch*cos(a))

    neck = ((.198, .038, 0.), (.232, .047, .144), (.238, .046, .157),
            (.235, .039, .155), (.197, .031, .0))
    for i in range(15):
        for j, (lo, hi) in enumerate(zip(neck, neck[1:])):
            p.face('Pottery', [point(i, *lo), point(i+1, *lo), point(i+1, *hi),
                               point(i, *hi)], HONEY if j in (1, 2) else EARTH)


def _jug(p):
    p.lathe('Pottery', 0, 0, 0, [(0., .054), (.017, .059), (.089, .101),
            (.135, .089), (.171, .039), (.185, .043), (.198, .038)], n=15, caps=False, c=EARTH)
    _rim(p)
    p.drum('Pottery', 0, 0, .179, .032, .019, n=10, c=.24)
    handle = [(-.032, .198), (-.078, .218), (-.119, .202), (-.137, .164),
              (-.129, .13), (-.09, .088), (-.087, .112), (-.113, .142),
              (-.117, .163), (-.105, .191), (-.077, .202), (-.031, .18)]
    p.profile('Pottery', handle, 0., .023, c=EARTH)


def _cup(p):
    p.lathe('Pottery', 0, 0, 0., [(0, .034), (.014, .039), (.066, .072),
            (.084, .075), (.088, .067), (.025, .031)], n=10, c=(144, 208, 180, 255))
    ear = [(.063, .08), (.09, .093), (.103, .087), (.11, .064), (.094, .037),
           (.05, .029), (.046, .041), (.086, .049), (.098, .066), (.091, .082), (.064, .065)]
    for angle in (0, 180):
        p.sub(a=angle).profile('Pottery', ear, 0., .013, c=.893)


def _cover(p):
    # A worn weave falls over the back rail, buckles at the seat and curls
    # over the front. Each row gives y, z, gathering depth and stripe colour.
    rows = ((-.337, .646, .021, SEA), (-.31, .927, .006, SEA), (-.282, .947, .003, SEA),
            (-.192, .947, .004, SAGE), (-.16, .888, .006, SAGE), (-.12, .612, .026, SAGE),
            (-.081, .496, .011, SAGE), (-.043, .4645, .0, SAGE), (.263, .4645, .0, SAGE),
            (.314, .469, .003, SAGE), (.333, .446, .005, SAGE),
            (.34, .39, .011, SEA), (.333, .281, .021, FLAX),
            (.332, .25, .023, HONEY), (.33, .23, .025, SEA), (.325, .18, .029, SEA))

    def knot(i, j):
        t = i/12.
        y, z, d, _ = rows[j]
        wave = sin(5*pi*t+.27*j)
        return ((t-.5)*.703 + d*.7*cos(3*pi*t), y+d*wave,
                z+d*.64*cos(4*pi*t) + .007*(j in (7, 8))*sin(3*pi*t)**2)

    for i in range(12):
        for j, (_, _, _, dye) in enumerate(rows[:-1]):
            p.face('Linen', [knot(i, j), knot(i+1, j), knot(i+1, j+1), knot(i, j+1)],
                   FLAX if i in (0, 11) and 4 <= j <= 10 else dye)
        x, y, z = knot(i, len(rows)-1)
        p.face('Linen', [(x-.006, y, z+.006), (x+.006, y, z+.006),
                          (x+.015, y+.005, z-.04), (x, y+.011, z-.054)], FLAX)


def _bundle(p):
    # Cloth bag gathered at the mouth. The two straps take the weight on
    # the projecting peg, leaving the seat clear for a waiting visitor.
    p.lathe('Sackcloth', 0, 0, 0, [(0., .053), (.047, .148), (.169, .182),
            (.25, .166), (.339, .062), (.399, .083), (.386, .046)], n=10, warp=.132)
    p.drum('Rope', 0, 0, .325, .077, .037, n=8)
    # A single folded strap wraps the peg without overlapping mitres.
    strap = [(-.143, .18), (-.169, .447), (-.043, .779), (-.022, .81), (0., .82),
             (.022, .81), (.043, .779), (.169, .447), (.143, .18),
             (.12, .18), (.143, .447), (.021, .779), (.013, .796), (0., .799),
             (-.013, .796), (-.021, .779), (-.143, .447), (-.12, .18)]
    p.profile('Linen', strap, 0., .033, c=SEA)
    p.rod('Rope', (.063, .028, .337), (.086, .178, .146), .011, n=5)


def _bench(p):
    # Back stiles rise above a low, unoccupied seat. A single taller one
    # serves as a peg stand for the bag. A waiting staff leans against it.
    for s in (-1, 1):
        x = -.218 + s*.615
        p.box('Wood', x, -.239, -.37, .097, .095, 2.001 if s < 0 else 1.397,
              c=.758, grain=3)
        p.box('Wood', x, .213, -.367, .089, .102, .776, c=.696, grain=3)
        p.box('Wood', x, -.02, .325, .116, .542, .073, c=.807, grain=2)
    p.box('Wood', -.218, -.239, .76, 1.29, .079, .183, c=.838, grain=1)
    p.box('Wood', -.218, .209, .274, 1.227, .06, .103, c=.795, grain=1)
    for y in (-.071, .187):
        p.box('Wood', -.218, y, .391, 1.444, .252, .073, c=.852, grain=1)
    _cover(p.sub(-.009, 0.))
    p.rod('Wood', (-.833, -.267, 1.463), (-.833, .188, 1.463), .028, n=7)
    p.round('Wood', -.833, .177, 1.417, .045, n=7)
    _bundle(p.sub(-.833, .046, .689))
    foot, grip = (-1.143, .048, -.347), (-.882, -.229, 1.843)
    p.rod('Wood', foot, grip, .024, n=8, c=.972, end=1.172)
    p.round('Wood', grip[0], grip[1], grip[2]-.009, .049, .073, n=8)
    p.rod('Rope', (-.903, -.207, 1.67), (-.884, -.227, 1.829), .031, n=8)

    # Limestone side table with a slightly oversailing, worn cap.
    p.box('Rubble', .803, .021, -.358, .518, .51, 1.038, c=.788)
    p.box('Bedrock', .803, .021, .658, .583, .603, .093, b=.015, c=.94)
    _jug(p.sub(.914, -.069, .75, -163))
    _cup(p.sub(.668, .127, .75, -18))


def make(p, variant):
    """Draw one local composition using the quarter's existing materials."""
    (_rack, _bench)[variant](p)
