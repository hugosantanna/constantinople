"""Blachernai, a pause on the way to the sanctuary, c. 1150.

B   The northwest district had a Marian sanctuary downhill from the palace [1].
A   Constantine VII's tenth-century ceremonial describes lights and a sacred
    bath for imperial visitors [2]. Friday crowds are recorded well before
    1150. Parani [3, p. 177] dates the last secure veil episode to 1107.
    Neither the ritual nor the sacred pool itself is depicted here.
A   The tenth-century Book of the Eparch XI.1 [4] limits candle trades to
    approved premises. The travellers have set their own things down.
C   A glazed bowl takes its proportions from Met 12.45.3 [5], a Byzantine
    vessel of the 12th–13th centuries, 14.4 cm across and 8.4 cm high.
D   Both courtyard arrangements, the empty stone basin, the palette, the
    travelling equipment and placement are artistic inventions. No claim
    that the basin was connected to the shrine's water supply.
"""
from math import cos, pi, sin

TITLE = 'Blachernai'
STORY = 'A pilgrim leaves a walking stick and honey-coloured tapers in the shade of sea-green linen.'
SOURCES = (
    'https://www.thebyzantinelegacy.com/blachernai-palace',
    'https://www.cambridge.org/core/books/virgin-mary-in-byzantium-c4001000/narratives-about-the-panagia/3372976B27500410B12C375B733D4015',
    'https://books.openedition.org/psorbonne/pdf/39802#page=8',
    'https://brittlebooks.library.illinois.edu/brittlebooks_closed/Books2009-03/0001romlaw/0001romlaw.pdf#page=58',
    'https://www.metmuseum.org/art/collection/search/463597',
)
MOTIFS = ('Pilgrim bench and unlit tapers', 'Scalloped basin and folded linen')

_LAGOON = (59, 134, 133, 255)
_REED = (81, 149, 131, 255)
_NIGHT = (45, 76, 101, 255)
_FLAX = (226, 213, 179, 255)
_WAX = (244, 190, 100, 255)


def _shade(p):
    for s in (-1, 1):
        x = 1.078*s
        p.box('Cedar', x, -.447, -.51, .118, .129, 3.191, c=.71, grain=3)
        p.beam('Cedar', (x, -.45, 2.537), (x, .54, 2.136), .079, .075, c=.79)
        p.beam('Cedar', (x, -.436, 1.78), (x, .271, 2.217), .071, .062, c=.63)
        p.beam('Cedar', (x, -.447, 2.078), (s*.64, -.447, 2.56), .068, .06, c=.73)
        p.box('Bronze', x, -.447, 2.646, .134, .142, .057, c=.73)
    p.rod('Cedar', (-1.27, -.447, 2.57), (1.27, -.447, 2.57), .049, n=6)
    p.rod('Cedar', (-1.273, .501, 2.166), (1.273, .501, 2.166), .038, n=6)

    # Six rounded falls cut from a continuous sheet, with woven selvedges.
    def fold(i):
        t = i/24.
        x = 2.467*(t-.5)
        pleat = .5-.5*cos(12*pi*t)
        h = 2.079-.089*pleat
        y = .565+.017*pleat
        return ((x, -.473, 2.61), (x, .038, 2.308-.049*sin(pi*t)-.009*pleat),
                (x, .502, 2.199), (x, .551, 2.161), (x, y, h+.034),
                (x, y+.003, h+.017), (x, y+.004, h))
    for i in range(24):
        a, b = fold(i), fold(i+1)
        tint = (_LAGOON, _REED)[i//4 % 2]
        if i in (0, 23):
            tint = _NIGHT
        elif i in (1, 22):
            tint = _FLAX
        for j, colour in enumerate((tint, tint, tint, tint, _FLAX, _NIGHT)):
            p.face('Linen', (a[j], b[j], b[j+1], a[j+1]), colour)


def _bench(p):
    _shade(p)
    for s in (-1, 1):
        p.box('Bedrock', .801*s, .037, -.43, .24, .47, .884, c=.76)
        p.box('Bedrock', .801*s, .037, .394, .334, .529, .1, b=.021, c=.89)
    p.box('Cedar', 0., .038, .481, 2.019, .577, .101, b=.011, c=.83, grain=1)

    # A rolled blanket lies beside a cup of tapers of uneven lengths.
    p.box('Linen', -.565, .076, .579, .694, .455, .062, b=.019, c=_FLAX)
    p.box('Linen', -.472, .099, .635, .597, .437, .055, b=.016, c=_REED)
    p.rod('Linen', (-.835, .069, .837), (-.161, .069, .837), .153, n=12, c=_NIGHT)
    for x in (-.744, -.296):
        p.rod('Rope', (x, .069, .837), (x+.025, .069, .837), .16, n=12)
        p.rod('Rope', (x+.035, .069, .837), (x+.052, .069, .837), .159, n=12, c=.82)
    q = p.sub(.603, .042, .58)
    q.lathe('Bronze', 0, 0, 0, [(0., .125), (.034, .103), (.194, .14),
            (.218, .148), (.214, .125), (.138, .114)], n=10, c=.88)
    for i, h in enumerate((.47, .61, .509, .569, .40, .63, .549)):
        t = i*2.4
        x, y = .076*cos(t), .076*sin(t)
        tip = (1.53*x, 1.53*y, h)
        q.rod('Linen', (x, y, .13), tip, .019, n=6, c=_FLAX if i%3 == 0 else _WAX, end=.78)
        q.rod('Cedar', (tip[0], tip[1], h-.004), (tip[0]+.004, tip[1], h+.018),
              .0037, n=4, c=.31)
    p.rod('Cedar', (1.237, .393, -.396), (1.122, -.369, 1.816), .024, n=7, end=1.17)
    p.round('Cedar', 1.122, -.369, 1.775, .047, height=.099, n=7, c=.88)
    p.rod('Bronze', (1.125, -.346, 1.756), (1.123, -.363, 1.795), .031, n=7)


def _basin(p):
    # A stone bowl on a fluted stem with a small dark drain at the centre.
    q = p.sub(-.465, 0)
    q.box('Bedrock', 0., 0., -.491, .766, .748, .644, b=.043, c=.74)
    q.lathe('Bedrock', 0, 0, 0, [(.144, .35), (.2, .322), (.231, .242),
            (.281, .213), (.541, .169), (.591, .231), (.634, .236)], n=12, c=.899)
    for i in range(10):
        x, y = cos(.2*pi*i), sin(.2*pi*i)
        q.rod('Bedrock', (.21*x, .21*y, .263), (.163*x, .163*y, .563),
              .031, n=5, c=.937)
    q.lathe('Bedrock', 0, 0, 0, [(.624, .199), (.684, .311), (.776, .411),
            (.852, .459), (.893, .448), (.9, .388), (.831, .365),
            (.757, .271), (.726, .127), (.718, 0.)], n=16, c=.961)
    q.drum('Bronze', 0., 0., .716, .055, .008, n=9, c=.274)
    # A shallow scallop frieze below the outer rim.
    for i in range(12):
        edge = q.sub(a=i*30).sub(y=.385)
        for s in (-1, 1):
            edge.beam('Bedrock', (s*.089, .043, .824), (0., .007, .757), .029, .032, c=.816)

    p.box('Rubble', .496, -.036, -.464, .831, .555, .961, c=.846)
    p.box('Bedrock', .496, -.037, .483, .906, .634, .108, b=.018, c=.932)
    # The towel folds over the worn front lip of the return.
    def corner(x):
        t = (x-.144)/.328
        y = .319+.019*cos(6*pi*t)
        bottom = .261-.053*t+.014*sin(2*pi*t)
        return ((x, -.236, .5917), (x, .267, .593), (x, .291, .564),
                (x, y, bottom+.054), (x, y, bottom+.028), (x, y, bottom))
    for i in range(8):
        a, b = corner(.144+.041*i), corner(.185+.041*i)
        tint = _REED if i in (0, 7) else _LAGOON
        for j, colour in enumerate((tint, tint, tint, _FLAX, _NIGHT)):
            p.face('Linen', (a[j], b[j], b[j+1], a[j+1]), colour)
    p.box('Linen', .303, -.033, .589, .286, .357, .059, b=.017, c=_FLAX)
    p.box('Linen', .316, -.049, .641, .271, .314, .046, b=.014, c=_NIGHT)

    vessel = p.sub(.683, -.112, .589, a=22.)
    vessel.lathe('Pottery', 0, 0, 0, [(0., .081), (.041, .089), (.144, .141),
                 (.217, .137), (.312, .059), (.395, .057), (.413, .079), (.419, .061),
                 (.381, .046)], n=10, c=(153, 195, 175, 255))
    ear = ((.05, 0, .37), (.154, 0, .355), (.174, .003, .297), (.124, 0, .222))
    for a, b in zip(ear, ear[1:]):
        vessel.rod('Pottery', a, b, .016, n=5, c=.79)
    p.lathe('Pottery', .71, .129, .589, [(0., .034), (.013, .032), (.038, .055),
            (.077, .072), (.084, .068), (.073, .063), (.031, .027),
            (.028, 0.)], n=9, c=(151, 202, 172, 255))


def make(p, variant):
    (_bench, _basin)[variant](p)
