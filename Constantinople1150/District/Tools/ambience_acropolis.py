"""The Acropolis headland and the school of St Paul, c. 1150.

[B] Mergiali-Falangas [1, p. 237 and n. 1] treats the orphanage school
    and discusses its position by the Acropolis using Anna Komnene's
    Alexiad. The neighbourhood placement is intentionally approximate.
[B] Miljković [2, pp. 279–283] discusses large hanging semantra and
    wooden signals in Constantinople. The board calls people to worship.
    There is no evidence here for a school bell at St Paul.
[C] An elementary writing exercise on wax draws on [3]. For the child's
    pull toy, Pitarakis [4, pp. 250–251] describes brightly painted wooden
    horses from Egypt. This is an earlier eastern Mediterranean analogy.
[D] The street furniture, supports, cutwork, pegs, rigging, letter
    exercise, clothing, toy design, scale and locations are inventions.
    Neither object marks the site of the school or the orphanage.
"""
from math import cos, sin, tau


TITLE = 'Acropolis'
STORY = 'By the school of St Paul, a red toy horse waits beside the last lesson in wax.'
SOURCES = (
    'https://www.persee.fr/doc/rebyz_0766-5598_1991_num_49_1_1842',
    'https://doi.org/10.2298/ZRVI1855271M',
    'https://www.macedonian-heritage.gr/HellenicMacedonia/en/D2.6.html',
    'https://doi.org/10.1007/978-981-15-7435-1_12',
)
MOTIFS = ('Hanging wooden semantron and mallet', 'Wax exercise and wheeled horse')

_PLUM = (105, 50, 85, 255)
_WINE = (146, 61, 86, 255)
_PEARL = (234, 219, 181, 255)
_MADDER = (251, 91, 82, 255)
_INK = (51, 58, 80, 255)


def _soundboard(p):
    """Pierce a flared plank. The ropes pass through the two inner holes."""
    from mason import earcut, np
    end = [(.733, -.129), (.975, -.169), (1.023, -.128), (1.012, -.061),
           (.974, 0.), (1.012, .061), (1.023, .128), (.975, .169), (.733, .129)]
    contours = [end + [(-x, z) for x, z in reversed(end)]]
    for side in (-1, 1):
        for x, h, r in ((.589, .057, .032), (.862, 0., .049)):
            contours.append([(side*x + r*cos(i*tau/10.), h - r*sin(i*tau/10.))
                             for i in range(10)])
    verts = [v for contour in contours for v in contour]
    ends = np.cumsum([len(c) for c in contours], dtype='u4')
    faces = earcut.triangulate_float64(np.asarray(verts, 'f8'), ends).reshape(-1, 3)
    for side in (-1, 1):
        xyz = [(x, .036*side, z) for x, z in verts]
        for face in faces:
            order = face[::-1] if side > 0 else face
            p.face('Cedar', [xyz[i] for i in order], .995,
                   [(verts[i][1]/.48, verts[i][0]/1.81) for i in order])
    for contour in contours:
        for (x, h), (u, v) in zip(contour, contour[1:]+contour[:1]):
            p.face('Cedar', [(x, -.036, h), (x, .036, h), (u, .036, v), (u, -.036, v)], .74)
    for s in (-1, 1):
        # A dark painted circle outlined with a fine trace of pale pigment.
        # The profile uses the same chord angle as the open end bore.
        for side in (-1, 1):
            def ring(i, r):
                angle = i*tau/10.
                return (s*.862+r*cos(angle), side*.0372, r*sin(angle))
            for i in range(10):
                for r0, r1, colour in ((.053, .077, _PLUM), (.077, .082, _PEARL)):
                    loop = [ring(i, r0), ring(i+1, r0), ring(i+1, r1), ring(i, r1)]
                    p.face('Linen', loop if side == 1 else loop[::-1], colour)
        # Rope folded double over the lintel, whipped together above the board.
        x = s*.589
        p.rod('Rope', (x, -.06, .0755), (x, .06, .0755), .015, n=6)
        for j in (-1, 1):
            path = ((x, .049*j, .066), (x, .057*j, .132),
                    (x, .015*j, .256), (x, .021*j, .764), (x, .113*j, .947),
                    (x, .108*j, 1.129), (x, 0., 1.161))
            for a, b in zip(path, path[1:]):
                p.rod('Rope', a, b, .015, n=5, c=.96)
        for z in (.256, .719):
            p.drum('Rope', x, 0., z, .037, .046, n=7, c=.669)


def _call(p):
    for side in (-1, 1):
        x = 1.213*side
        p.box('Bedrock', x, 0., -.47, .358, .861, .662, b=.031, c=.87)
        p.box('Wood', x, 0., .171, .242, .712, .132, c=.823, grain=2)
        p.box('Wood', x, 0., .272, .178, .18, 2.395, c=.786, grain=3)
        for j in (-1, 1):
            p.beam('Wood', (x, .312*j, .277), (x, .055*j, .845), .101, .088, c=.892)
            p.beam('Wood', (x, .042*j, 2.198), (x, .356*j, 2.519), .068, .071, c=.76)
        p.box('Iron', x, 0., .899, .19, .194, .062, c=.84)
        p.box('Bronze', x, 0., .968, .184, .186, .019, c=.81)
        p.beam('Wood', (x, 0., 1.948), (.773*side, 0., 2.417), .096, .091, c=.834)
        p.rod('Bronze', (x, -.105, 1.995), (x, .105, 1.995), .033, n=7)
        p.box('Cedar', x, 0., 2.468, .098, .946, .09, c=.85, grain=2)
        p.rod('Bronze', (x, -.103, 2.391), (x, .103, 2.391), .041, n=8)
    p.box('Wood', 0., 0., 2.309, 2.86, .193, .219, c=.825, grain=1)
    p.box('Cedar', 0., 0., 2.58, 2.955, .097, .119, c=.968, grain=1)
    # A narrow plank hood with paired bargeboards. The overhang is open.
    for j in (-1, 1):
        for s in (-1, 1):
            p.beam('Wood', (1.213*s, 0., 2.657), (1.213*s, .461*j, 2.49),
                   .076, .067, c=.76)
        p.sub(a=90).profile('Wood', [(0., 2.696), (.48*j, 2.523), (.48*j, 2.566),
                                    (0., 2.739)], 0., 2.944, c=.902)
        p.box('Wood', 0., j*.463, 2.472, 2.982, .059, .083, c=_WINE, grain=1)
        # Diamond-patterned edging under the hood.
        for i in range(15):
            x = (i-7)*.191
            edge = [(x-.079, j*.493, 2.514), (x, j*.493, 2.545),
                    (x+.079, j*.493, 2.514), (x, j*.493, 2.482)]
            p.face('Linen', edge if j > 0 else edge[::-1], _PEARL if i%2 == 0 else _WINE)
    p.rod('Cedar', (-1.522, 0., 2.732), (1.522, 0., 2.732), .047, n=7)
    _soundboard(p.sub(z=1.379))
    # A wooden hammer rests head-up in a pair of pegs at the right.
    for s in (-1, 1):
        p.rod('Iron', (1.213+s*.052, .06, 1.601), (1.213+s*.052, .239, 1.635), .016, n=6)
    p.rod('Cedar', (1.213, .164, 1.213), (1.213, .164, 1.733), .022, n=7, end=.78)
    p.drum('Cedar', 1.213, .164, 1.194, .031, .053, n=7, c=.873)
    p.rod('Cedar', (1.108, .164, 1.69), (1.318, .164, 1.69), .062, n=10)
    for x in (1.132, 1.28):
        p.rod('Bronze', (x, .164, 1.69), (x+.014, .164, 1.69), .066, n=10)

def _horse(p):
    """Wooden pull toy cut in profile, with a pair of disks on each axle."""
    p.profile('Cedar', [(-.174, .056), (-.155, .179), (-.181, .209), (-.216, .126),
                       (-.244, .117), (-.218, .225), (-.161, .248), (-.088, .248),
                       (.038, .229), (.097, .313), (.124, .365), (.147, .324),
                       (.164, .362), (.173, .311), (.232, .262), (.221, .222),
                       (.178, .227), (.143, .242), (.166, .169), (.157, .056),
                       (.119, .056), (.081, .143), (-.035, .134), (-.092, .154),
                       (-.131, .056)], 0., .072, c=_MADDER)
    p.rod('Bronze', (.158, -.04, .282), (.158, .04, .282), .009, n=7, c=.42)
    p.box('Linen', -.019, 0., .203, .133, .085, .048, b=.012, c=_INK)
    for s in (-1, 1):
        p.profile('Linen', [(-.087, .229), (.046, .222), (.038, .177), (-.02, .151),
                            (-.079, .18)], .042*s, .008, c=_INK)
        p.rod('Bronze', (-.019, .043*s, .193), (-.019, .05*s, .193), .017, n=5)
        x = s*.142
        p.rod('Wood', (x, -.102, .068), (x, .102, .068), .016, n=6, c=.861)
        for side in (-1, 1):
            p.rod('Cedar', (x, .053*side, .068), (x, .081*side, .068), .07, n=12, c=_MADDER)
            p.rod('Wood', (x, .078*side, .068), (x, .088*side, .068), .051, n=10, c=.889)
            p.rod('Bronze', (x, .086*side, .068), (x, .096*side, .068), .027, n=8)
    thread = [(.205, .028, .244), (.232, .073, .113), (.248, .091, .032),
              (.274, .113, .005), (.297, .171, .005), (.279, .203, .005),
              (.222, .206, .005), (.184, .19, .005)]
    for a, b in zip(thread, thread[1:]):
        p.rod('Rope', a, b, .0055, n=4)


def _tablet(p):
    # One lesson repeated with slight differences in angle and spacing.
    p.box('Cedar', 0., 0., -.002, .327, .225, .018, b=.004, c=.884)
    p.box('Wood', 0., 0., .015, .294, .196, .006, c=(116, 92, 77, 255))
    for s in (-1, 1):
        p.box('Cedar', .154*s, 0., .014, .015, .195, .010, c=.82)
        p.box('Cedar', 0., s*.104, .014, .323, .013, .010, c=.82)
    for i in range(4):
        q = p.sub(-.095+i*.059, -.048+.003*cos(i), .0216, a=5*sin(i*2.1))
        for points in (((-.018, .024, 0.), (0., -.018, 0.)),
                       ((.018, .024, 0.), (0., -.018, 0.)),
                       ((-.011, .007, 0.), (.011, .007, 0.))):
            q.beam('Cedar', *points, .0029, .0019)
    p.rod('Bronze', (-.098, .033, .026), (.087, .068, .026), .0055, n=6, end=.33)
    p.beam('Bronze', (-.115, .03, .026), (-.089, .035, .026), .014, .004)


def _cloth(p):
    def fall(i):
        u = i/12.
        ripple = sin(3*tau*u+.39)
        x = .175+.545*u
        hem = .206+.107*u+.019*ripple
        y = .329+.029*ripple-.008*cos(5*tau*u)
        return ((x-.076, -.334, .604+.048*ripple), (x-.037, -.294, .998),
                (x-.024, -.259, 1.029), (x-.019, -.169, 1.029),
                (x-.018, -.144, .994), (x, -.121+.023*ripple, .59),
                (x+.018, -.083, .518), (x+.025, .236, .503+.002*ripple),
                (x+.027, .258, .484), (x+.04, y, hem+.06),
                (x+.042, y+.002, hem+.041), (x+.044, y+.003, hem))
    for i in range(12):
        a, b = fall(i), fall(i+1)
        edge = _INK if i in (0, 11) else _PEARL if i in (1, 10) else _WINE
        for j in range(len(a)-1):
            colour = _PEARL if j == 9 else _PLUM if j == 10 else edge
            p.face('Linen', [a[j], b[j], b[j+1], a[j+1]], colour)


def _lesson(p):
    for s in (-1, 1):
        x = .784*s
        p.box('Bedrock', x, 0., -.397, .189, .572, .557, b=.023, c=.78)
        for j in (-1, 1):
            p.box('Wood', x, j*.208, .143, .102, .1, .956 if j < 0 else .296,
                  grain=3, c=.799)
        p.box('Cedar', x, 0., .367, .143, .488, .075, grain=2, c=.92)
        p.rod('Bronze', (x, -.273, .959), (x, -.148, .959), .018, n=8)
    p.box('Wood', 0., -.208, .884, 1.827, .105, .143, b=.012, c=.869, grain=1)
    p.box('Wood', 0., .181, .266, 1.577, .081, .079, grain=1, c=.638)
    p.box('Cedar', 0., .043, .422, 1.916, .416, .076, b=.012, c=.887, grain=1)
    _cloth(p)
    _tablet(p.sub(-.023, .046, .498, a=-13))
    _horse(p.sub(-.579, -.012, .498, a=6))


def make(p, variant):
    (_call, _lesson)[variant](p)
