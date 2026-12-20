"""Small reed work in the Lykos valley. See SOURCES below, in order.

[B] A. Külzer traces the Lycus into the inlet at the harbour of Theodosius.
The channel changed over time. This is a landscape name, with no ward
boundary or street alignment inferred from the stream.
[C] I. Özsait-Kocabaş reports cherry and peach stones in a reed basket on
the ninth-century Yenikapı 12 wreck (TINA 5, p. 16). This gives us a
material and cargo analogy. The vessel's findspot cannot locate a maker.
[C] B. Pitarakis, Cultivating Paradise, p. 24, cites a garden near the
Lips monastery in 1400. Its date is much later than the game.
[D] Both scenes, the weave, scale, colours and placement in 1150 are
original inventions. A local basket trade or reed bed remains conjectural.
"""

from math import cos, pi, sin, tau


TITLE = 'Lykos valley'
STORY = 'Reeds dry beside a woven mat and the first fruit fills a fresh basket.'
MOTIFS = ('Reed sheaves and hanging mat', 'A basket maker’s bench')
SOURCES = (
    'https://books.ub.uni-heidelberg.de/propylaeum/catalog/view/911/1531/96875#page=3',
    'https://www.tinaturk.org/dergi/TINA_Dergi_Sayi_5/content/'
    'TINA%20Denizcilik%20Arkeolojisi%20Dergisi%20-%20Say%C4%B1%205%20_%202016-07-26%20.pdf#page=18',
    'https://e-book.fwf.ac.at/api/object/o%3A2136/download#page=39',
)

_SAGE = (86, 139, 115, 255)
_PINE = (46, 86, 81, 255)
_FLAX = (226, 207, 143, 255)
_STRAW = (200, 160, 84, 255)


def _sheaf(p, height, lean):
    """Shade the dense core as one bundle, then splay individual cut stems."""
    p.lathe('Basket', 0, 0, 0, [(0, .14), (.29, .115), (1.047, .117)], n=9, c=.95)
    for i in range(15):
        a = i*tau/15
        u, v = cos(a), sin(a)
        tip = height + .199*sin(i*2.85) + .117*cos(i*1.73)
        flare = .169 + .104*sin(i*4.13)
        # Each stave rests on the sill and passes through both bindings.
        mid = (.109*u, .109*v, 1.035)
        c = (_FLAX, _STRAW, (158, 156, 85, 255))[i%3]
        p.rod('Linen', (.137*u, .137*v, .002), mid, .023, n=4, c=c)
        top = (lean + u*flare, .7*v*flare, tip)
        p.rod('Linen', mid, top, .022, n=4, c=c, end=.68)
        if i%3 == 0:
            x, y, z = top
            knee = (x+.074*u, y+.103*v, z-.14)
            p.face('Rush', [(x, y, z-.035), knee, (x+.044*u, y+.021*v, z-.22)], .96)
    for h, r in ((.26, .164), (1.0, .145)):
        p.drum('Rope', 0, 0, h, r, .073, n=8, c=.7)
        p.lathe('Linen', 0, 0, h+.018, [(0, r-.004), (.009, r+.004), (.039, r+.004)],
                n=8, c=_SAGE, caps=False)
        p.rod('Rope', (0, r-.01, h+.043), (.048, r+.043, h-.089), .015, n=4)


def _mat(p):
    """Roll the upper edge around the rail and leave the stakes long below."""
    def pin(i, j):
        t = i/12
        u = j/14
        x = .014 + t*.943 + .013*u
        y = .033 + .044*u + sin(3*pi*t)*(.01+.043*u) + .014*sin(5*u)
        z = 2.037 - 1.295*u - .069*u*sin(pi*t) - .024*u*t
        return x, y, z

    for i in range(12):
        a, b = pin(i, 0), pin(i+1, 0)
        for y, z in ((.012, 2.093), (-.1415, 2.082), (-.159, 1.826)):
            d, e = (a[0], y, z), (b[0], y, z)
            p.face('Linen', [a, d, e, b], _PINE if i%5 == 0 else _SAGE)
            a, b = d, e
        for j in range(14):
            # A lozenge border worked in alternating dyed strips.
            band = abs(2*(i%6)-5)//2
            tint = (214, 185, 119, 255) if j%2 == 0 else _FLAX
            if j in (0, 10, 13) or i in (0, 11):
                tint = _SAGE
            elif j in (1, 11):
                tint = _PINE
            elif abs(j-6) == 2-band:
                tint = _PINE if band == 0 else _SAGE
            elif j == 6 and band == 0:
                tint = _STRAW
            p.face('Linen', [pin(i, j), pin(i+1, j), pin(i+1, j+1), pin(i, j+1)], tint,
                   [(i*.15, j*.19), ((i+1)*.15, j*.19),
                    ((i+1)*.15, (j+1)*.19), (i*.15, (j+1)*.19)])
        for delta in (.13, .57):
            # Sample the final mesh edge linearly so the loose ends stay attached.
            a, b = pin(i, 14), pin(i+1, 14)
            x, y, z = [u+(v-u)*delta for u, v in zip(a, b)]
            dx = .033*sin(2*(i+delta))
            end = z-.168-.069*cos(3*i+delta)
            next_tip = tuple(u+(v-u)*(delta+.26) for u, v in zip(a, b))
            p.face('Linen', [(x, y, z), next_tip, (x+dx+.018, y+.021, end),
                             (x+dx, y+.021, end-.019)],
                   _FLAX if delta < .5 else _STRAW)


def _rack(p):
    for side in (-1, 1):
        x = 1.108*side
        for y in (-.512, .526):
            p.beam('Wood', (x, y, -.427), (x, -.07, 2.17), .103, .107, c=.59)
        p.box('Wood', x, .0, .219, .098, .847, .077, c=.69, grain=2)
        p.rod('Rope', (x-.081, -.106, 2.008), (x+.082, .003, 2.061), .032, n=6)
    p.box('Wood', 0, -.069, 1.952, 2.652, .145, .13, c=.669, grain=1)
    p.beam('Wood', (-1.08, -.414, .26), (1.12, -.114, 1.842), .06, .074, c=.589)
    p.beam('Wood', (-.122, .485, -.34), (-.122, -.057, 2.008), .089, .095, c=.62)
    p.box('Wood', -.122, .01, -.395, .088, .092, .716, c=.626)
    p.box('Wood', -.607, .19, .29, 1.245, .515, .078, c=.784, grain=1)
    _sheaf(p.sub(-.835, .166, .364, -19), 2.368, -.134)
    _sheaf(p.sub(-.399, .173, .364, 14), 1.917, .052)
    p.box('Wood', -.614, .302, .92, 1.158, .081, .094, c=.731, grain=1)
    _mat(p)


def _harvest(p):
    """The handle is bent over a plump basket, with darker lashings on the rim."""
    p.lathe('Basket', 0, 0, 0, [(0, .142), (.026, .174), (.183, .243),
                                (.239, .248), (.258, .246), (.258, .223),
                                (.105, .19), (.036, .158)], n=12)
    p.lathe('Rope', 0, 0, .222, [(0, .239), (.013, .261), (.045, .257),
                                 (.047, .227), (.022, .22)], n=12, caps=False, c=.87)
    p.lathe('Linen', 0, 0, 0, [(.116, .205), (.128, .224), (.151, .234)], n=12, caps=False, c=_SAGE)
    p.lathe('Rope', 0, 0, 0, [(.055, .185), (.065, .205), (.074, .204)],
            n=12, caps=False, c=.94)
    for j in range(12):
        u, v = cos(j*tau/12), sin(j*tau/12)
        p.rod('Basket', (.168*u, .168*v, .025), (.24*u, .24*v, .226), .009, n=4, c=.69)

    def point(i):
        return .239*cos(i*pi/10), .018*sin(i*pi/10), .236+.337*sin(i*pi/10)

    for j in range(10):
        p.rod('Rope' if 3 <= j <= 6 else 'Basket', point(j), point(j+1), .018, n=5)
    p.lathe('Grape', 0, 0, 0, [(.159, .213), (.213, .213), (.252, .095)], n=12)
    for ring, count, z in ((.15, 8, .192), (.074, 4, .229), (0, 1, .257)):
        for j in range(count):
            x, y = ring*cos(j*tau/count+.4), ring*sin(j*tau/count+.4)
            p.lathe('Apples', x, y, z, [(0, 0), (.046, .053), (.079, .041),
                                        (.094, 0)], n=5, caps=False,
                    c=(1., .76, .91)[j%3])


def _unfinished(p):
    # Open work flares above the last finished row. The active strand
    # undulates around alternate stakes before slipping free on the street side.
    p.lathe('Basket', 0, 0, 0, [(0, .148), (.024, .166), (.119, .203),
                                (.12, .184), (.027, .147)], n=12, c=.846)
    for j in range(12):
        u, v = cos(j*tau/12), sin(j*tau/12)
        p.rod('Basket', (.154*u, .154*v, .012),
              (.301*u, .301*v, .435+.067*sin(2.29*j)), .011, n=4, c=.953)

    def strand(j):
        a = j*tau/12
        r = .209 + .017*(-1)**j
        return r*cos(a), r*sin(a), .128+.002*j

    for j in range(13):
        p.rod('Linen', strand(j), strand(j+1), .013, n=4, c=_SAGE)
    p.rod('Linen', strand(13), (-.12, .265, .048), .012, n=4, c=_SAGE)
    p.rod('Linen', (-.12, .265, .048), (-.29, .235, .011), .012, n=4, c=_SAGE)


def _drape(p):
    """A short striped cloth hangs just clear of the trestle."""
    path = ((-.338, .782), (-.321, .805), (.338, .805), (.354, .789), (.369, .48))

    def point(j, k):
        y, z = path[k]
        t = .5 + .5*sin(1.913*j)
        return -.818+.079*j, y+.048*t*(k==4), z+.064*t*(k==4)

    for i in range(9):
        c = _PINE if i in (0, 8) else _FLAX if i in (2, 6) else _SAGE
        for k in range(4):
            p.face('Linen', [point(i, k), point(i+1, k),
                             point(i+1, k+1), point(i, k+1)], c)


def _bench(p):
    for s in (-1, 1):
        x = .696*s
        for y in (-.231, .231):
            p.beam('Wood', (x*1.162, y*1.25, -.32), (x, y, .666), .106, .113, c=.584)
        p.box('Wood', x, 0, .624, .151, .709, .098, c=.745, grain=2)
    p.box('Wood', 0, -.244, .209, 1.502, .077, .096, c=.67, grain=1)
    for i, y in enumerate((-.228, 0., .228)):
        p.box('Wood', 0, y, .712, 1.858-.013*i, .224, .089, b=.008,
              c=.701+.062*i, grain=1)
    _drape(p)
    _harvest(p.sub(-.467, .011, .803, a=-16))
    _unfinished(p.sub(.435, -.029, .8, a=4))
    for j in range(4):
        p.rod('Basket', (-.053+.019*j, .238, .807), (.093+.034*j, -.254, .804),
              .007, n=4, end=.55, c=.794+.055*j)


def make(p, variant):
    (_rack, _bench)[variant](p)
