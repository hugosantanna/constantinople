"""Close-up props for The Twelfth Loaf, all dimensions in metres.

The three practice weapons share a grip at the origin. The two pieces of
woven tape share a cut and the same six stitches in local coordinates.
"""
from __future__ import annotations

from collections import defaultdict
from functools import lru_cache
from math import pi, tau
from types import SimpleNamespace

import numpy as np
from scipy.interpolate import PchipInterpolator

from kit import angle, bread, colour, mason, stonework, surface, tailor, unit
from gltf import Model, jpeg

WEAPONS = {'staff': (-.50, 1.10), 'baton': (-.10, .56), 'sword': (-.14, .83)}
PORTABLE = ('tablet','coin','board','figs')
PROPS = (*WEAPONS, 'loaf', 'selvedge', 'selvedge_a', 'selvedge_b', *PORTABLE, 'coin_bowl')


class Stock(tailor.Outfit):
    """Use the same sheets, tubing and surface grouping as the clothes."""

    def __init__(self, key):
        self.name = key
        self.rig = SimpleNamespace(H=np.zeros((1, 3)), weight=lambda name: np.ones(1))
        self.buffers = []
        self.pieces = defaultdict(list)
        self.rng = np.random.default_rng(stonework.seedfor(key))

    def profile(self, rows, material, tone, *, n=36, count=96, blade=False):
        """Sweep a noncircular section along the shaft, with gently planed flats."""
        t, a = np.linspace(0., len(rows)-1, count), np.arange(n)[None, :] * tau / n
        z, rx, ry = PchipInterpolator(np.arange(len(rows)), rows, axis=0)(t).T
        z, rx, ry = z[:, None], rx[:, None], ry[:, None]
        rough_cut = .012 * np.sin(8 * a + .7 * z) + .006 * np.cos(13 * a - z * 4)
        x, y = np.cos(a), np.sin(a)
        if blade:
            # A broad practice blade with blunt arrises and a raised central ridge.
            x = x * (1. - .32 * np.abs(y))
            y = np.sign(y) * np.abs(y) ** .77
            rough_cut *= .56
        bow = .0027 * np.sin(5.2 * z) * z ** 2 if self.name == 'staff' else 0.
        u = x * rx * (1. + rough_cut) + bow
        v = y * ry * (1. + rough_cut)
        shape = np.stack(np.broadcast_arrays(u, v, z), axis=-1)
        tint = 1. + .067 * np.sin(11 * a + 2.2 * z) + .041 * np.cos(27 * z + 3 * a)
        # Contact wear at the grip and the foot of the walking stick.
        wear = .86 + .13 * np.tanh((z - rows[0][0]) / .044)
        uv = np.stack(np.broadcast_arrays(np.linspace(0., 1., n + 1), -z / .68), axis=-1)
        self.sheet(material, shape, 'stock', colour(tone) * (tint * wear)[..., None], uv=uv)

    def band(self, z, radius, h, material, tone):
        profile = [(z + t * h, radius + extra, radius + extra)
                   for t, extra in ((-.5, -.002), (-.44, 0.), (-.31, .0004),
                                    (.31, .0004), (.44, 0.), (.5, -.002))]
        self.profile(profile, material, tone, n=24, count=9)

    def winding(self, radius, lo, hi):
        """Edge-to-edge spiral bands, with darker grain on their turned edges."""
        loops = round((hi - lo) / .017)
        t = np.linspace(0., 1., 22 * loops)[:, None]
        a = t * loops * tau
        half = (hi - lo) / loops * .5
        off = np.array([-1., -.86, -.6, .57, .87, 1.])
        r = radius + np.array([-.001, .00046, .0011, .0014, .0009, -.0004]) + .00026*np.sin(11*a)
        path = np.stack([r * np.cos(a), r * np.sin(a), lo + (hi - lo) * t + half * off], -1)
        tone = (.75 + .17 * np.cos(6 * a) + .08 * np.sin(31 * t)) * [1.3, .83, 1., 1.23, 1.1, .58]
        self.sheet('WrappedHide', path, 'stock', tone[..., None] * colour(0x804728),
                   cyclic=False, flip=True, scale=.12)
        for z in (lo - half, hi + half):
            self.band(z, radius + .0015, .009, 'WrappedHide', 0x57301d)
        for j in (-1, 1):
            # A waxed cord running twice around the ends of the leather.
            v = np.linspace(0., 1., 49)
            z = (hi + .005) if j > 0 else (lo - .008)
            rr = radius + .002
            path = np.column_stack((rr * np.cos(2 * tau * v), rr * np.sin(2 * tau * v), z + .0032 * v))
            self.tube('Flax', path, 'stock', .00091, 0xc29b61, n=5)


@lru_cache(None)
def grain():
    """Tileable ash grain with two growth knots and longitudinal cutting marks."""
    from finishes import noise, norm
    rnd = np.random.default_rng(1150341)
    n = 512
    v, u = np.mgrid[:n, :n].astype('f') / n
    drift = .0048 * noise(n, 4, rnd) + .00125 * noise(n, 16, rnd)
    scar = np.zeros_like(u)
    for x, y in ((.32, .21), (.79, .718)):
        d = (u - x) / .09
        r2 = d*d + ((v - y) / .055)**2
        drift += .093 * d * np.exp(-.78 * r2)
        scar += (.42 + .37 * np.cos(8 * np.sqrt(r2))) * np.exp(-2.6 * r2)
    wave = tau * (u + drift)
    ring = np.maximum(0., np.cos(wave * 21 + .7 * np.sin(5 * wave)))**3
    rough = .51 * noise(n, 128, rnd) + .39 * rnd.standard_normal((n, n), dtype='f')
    fibre = .42 * np.sin(wave * 74) + .21 * np.sin(wave * 158)
    tint = 219. - 38. * ring - 92. * scar + 23. * fibre + 12. * rough
    rgb = np.stack((tint + 3., tint, tint - 3. - 11 * ring), axis=-1)
    micro = norm(-.87 * ring - .55 * scar + .36 * fibre + .29 * rough, .34)
    micro[:, :, 1] = 255 - micro[:, :, 1]
    return {'Ash_C': jpeg(rgb), 'Ash_N': jpeg(micro)}


def finishes():
    tailor.nap()
    stonework.finish('Ash', 0xffffff, .66, colorMap='Ash_C', normalMap='Ash_N')
    stonework.finish('WrappedHide', 0xffffff, .63, colorMap='SkinHide_C', normalMap='SkinHide_N')
    stonework.finish('Flax', 0xffffff, .88, colorMap='Kirtle_C', normalMap='Kirtle_N', both=True)
    stonework.finish('Thread', 0xffffff, .84, both=True)
    stonework.finish('Ferrule', 0xffe4c7, .49, .69)
    stonework.finish('Brass', 0xffefcb, .4, .76)


def weapon(key):
    item = Stock(key)
    if key == 'staff':
        outline = [(-.499, .0001), (-.491, .014), (-.325, .015), (-.122, .0163),
                   (-.074, .0142), (.078, .0142), (.118, .0166), (.574, .016),
                   (.839, .0171), (1.05, .0186), (1.087, .0196), (1.098, .014), (1.1, .0001)]
        item.profile([(z, r, r*.987) for z, r in outline], 'Ash', 0xb88655, count=138)
        # A modest worn metal ferrule and a hand-cut tally of three notches.
        item.profile([(-.5, .0001, .0001), (-.5, .013, .013), (-.496, .015, .015),
                      (-.453, .016, .016), (-.45, .014, .014)], 'Ferrule', 0x776353, count=11)
        item.band(-.457, .016, .0047, 'Brass', 0xae7745)
        for j in range(3):
            h = .184 + j*.009
            a = np.linspace(-.84, .38, 18)
            path = np.column_stack((.0165*np.sin(a), .0165*np.cos(a), h + .007*a))
            item.tube('Ash', path, 'stock', .00135, 0x553422, n=5)
        item.winding(.0156, -.065, .065)
        item.winding(.0155, -.31, -.20)
    if key == 'baton':
        outline = [(-.1, .0001), (-.098, .016), (-.089, .0201), (-.074, .018), (-.06, .014),
                   (.098, .014), (.158, .017), (.294, .023), (.43, .0298), (.504, .0331),
                   (.542, .032), (.555, .024), (.56, .0001)]
        item.profile([(z, r, r*.94) for z, r in outline], 'Ash', 0x976038)
        for h in (.37, .385):
            item.band(h, .0294, .0066, 'Ash', 0x58351f)
        item.winding(.015, -.053, .079)
    if key == 'sword':
        outline = [(-.14, .0001), (-.134, .017), (-.112, .031), (-.093, .029),
                   (-.077, .017), (-.068, .014), (.078, .014), (.097, .017)]
        item.profile([(z, r, r) for z, r in outline], 'Ash', 0x906439, count=49)
        item.profile([(.079, .012, .017), (.109, .012, .032), (.196, .0115, .031),
                      (.541, .0097, .026), (.778, .0081, .021), (.818, .007, .0177),
                      (.827, .004, .012), (.83, .0001, .0001)], 'Ash', 0xd7ad73, blade=True, count=74)
        item.winding(.0154, -.059, .061)
        for side in (-1., 1.):
            t = np.linspace(0., 1., 23)
            path = np.column_stack((0*t, t*.107*side, .091 - .013*t**2))
            item.tube('Ash', path, 'stock', .0151 - .0045*t, 0xa47542,
                      axis=[1., 0., 0.], flatten=.83, n=14)
            item.bead('Ash', path[-1], 'stock', [.0103, .0128, .0091], 0xaa7947, n=12, m=6)
        item.band(-.084, .024, .005, 'Ash', 0x6b4128)
    return item


def tape(key):
    """Six stitches cross one mend. Joining the two torn edges resolves the mark."""
    item = Stock(key)
    # Generate both halves on every pass so the frays use one random sequence.
    rng = np.random.default_rng(115012)
    width, length = .04, .22

    def point(x, z, depth=0.):
        x, z, depth = np.broadcast_arrays(x, z, depth)
        y = .0026 * np.sin(58*x + 28*z) + .00155*np.cos(109*x + 35*z)
        y += .00036*np.cos(274*x-21*z) + .00015*np.sin(438*x-270*z)
        return np.stack([x, y + depth, z + .00068*np.sin(63*x)], -1)

    def tear(x):
        return .00049*np.sin(342*x) + .00031*np.cos(577*x + .76) + .00018*np.sin(787*x)

    for side in (-1, 1):
        show = key == 'selvedge' or key == ('selvedge_a' if side == 1 else 'selvedge_b')
        x = np.linspace(-length/2, length/2, 193)[None, :]
        row = np.linspace(0., 1., 25)[:, None]
        outer = side*(width/2 + .00019*np.cos(191*x))
        split = tear(x) + side*.00044
        z = outer * row + (1. - row) * split
        if show:
            v = point(x, z, .00019 * np.cos(row * 17*pi))
            colours = np.ones(v.shape) * colour(0xf3dfa9)
            colours[17:21] = colour(0x477695)
            colours[22] = colour(0x618396)
            colours[0] *= .58
            variation = 1. + .058*np.sin(215*x+row) + .043*np.cos(449*x-row)
            item.sheet('Flax', v, 'stock', colours * variation[..., None],
                       flip=side == 1, cyclic=False, scale=.178)
            for i in (0, 16, 21, 24):
                item.tube('Thread', v[i], 'stock', .00029, 0xb9a277 if i in (0,24) else 0x25485b, n=4)
        for _ in range(98):
            bend = rng.uniform(-.002, .002)
            sz = rng.uniform(.00039, .00183)
            a = rng.uniform(-length/2, length/2)
            if show:
                t = np.linspace(0., 1., 5)
                points = point(a + bend*t, tear(a) + side*(.00086 - sz*t), .00062*np.sin(pi*t))
                item.tube('Thread', points, 'stock', np.linspace(.00014, .000045, len(t)), 0xe2cda1, n=3)
        if not show:
            continue
        for side_end in (-1, 1):
            for j in range(19):
                a = side_end * length/2
                z0 = side*(j+.4)*.001
                t = np.linspace(0., 1., 7)
                path = point(a + t*side_end*(.002 + .0012*np.sin(7*j)),
                             z0 + .00038*np.sin(t*7 + j), .00045*np.sin(t*6 + j*.75))
                item.tube('Thread', path, 'stock', .00021, 0x588298 if j in (14,15,16) else 0xe9d29a, n=3)
        for i in (range(3) if side < 0 else range(3, 6)):
            # The running stitch rises above the weave, returns beneath it and
            # comes up again on the same diagonal. Space at the tear is deliberate.
            # Irene's hand is recognisable by the one long final stitch.
            # The split preserves three dashes on each half of the evidence.
            low, high = [(-17, -13), (-11, -7), (-5, -1), (1, 4.3), (5.3, 8.6), (9.6, 17.6)][i]
            t = np.linspace(0., 1., 15)
            z0 = (low + (high - low) * t) * .001
            x0 = -.0374 + .728*z0 + .00021*np.sin(12*t + i)
            needle = point(x0, z0, .0008 + .00033*np.sin(pi*t))
            item.tube('Thread', needle, 'stock', .00109, 0x75431d, n=7)
            for strand in (-1., 1.):
                warp = .00029 * strand * np.cos(6*pi*t)
                pts = point(x0 + warp, z0 - .72*warp, .00142 + .00023*strand*np.sin(6*pi*t))
                item.tube('Thread', pts, 'stock', .00058, 0xf0a62e, n=6)
    return item


def district_loaf(folder=None):
    bread.grain_finish()
    model = Model('loaf',folder)
    batch = stonework.Piece('ChronicleLoaf', df=False)
    bread.loaf(mason.Frame(batch), kind=1)
    batch.flush()
    vertices = np.concatenate([q for q, _ in batch.batches])
    faces = np.concatenate([f for _, f in batch.batches])
    for i, mat in enumerate(batch.surfaces):
        # Piece stores clockwise indices for the Unreal renderer.
        triangles = faces[faces[:, 3] == i, :3][:, ::-1]
        model.primitive('loaf_' + mat, mat, vertices['pos'], None, vertices['uv'], triangles,
                        vertices['rgba'][:, :3].astype('f') / 255., vertices['normal'])
    return model.save(kind='food',origin='base',unit='metre',displayNormal='+Y',forward='+Z',up='+Y',
                      inspect=dict(size=.34,pitch=35,yaw=56))


def build_prop(key,folder=None):
    import packet
    from purses import PURSES, make
    finishes()
    if key == 'loaf':
        return district_loaf(folder)
    model = Model(key,folder)
    if key in WEAPONS:
        stock = weapon(key)
        model.resource.update(grain())
        low, high = WEAPONS[key]
        meta = dict(kind='weapon',origin='grip',tail=low,tip=high,unit='metre',
                    displayNormal='+Z',forward='+Z',up='+Y',
                    inspect=dict(size=(high-low)*1.13,pitch=7,yaw=15))
        model.node('tip', translation=[0., high, 0.])
        model.node('butt', translation=[0., low, 0.])
    elif key in PORTABLE:
        from objects import portable
        stock,meta = portable(key,model)
    elif key in PURSES:
        stock,meta = make(key)
    elif key in packet.PACKETS:
        stock,meta = packet.make(key,model)
    elif key=='coin_bowl':
        import bowl
        stock,meta = bowl.make(model)
    elif key in PROPS:
        stock = tape(key)
        meta = dict(kind='evidence',origin='matched_seam',unit='metre',
                    displayNormal='+Z',forward='+Z',up='+Y',
                    inspect=dict(size=.070,pitch=8,yaw=0))
    else:
        raise ValueError(f'Unknown prop {key}')
    for mat, v, _, uv, faces, c, n in stock.data():
        model.primitive(key + '_' + mat, mat, v, None, uv, faces, c[:, :3].astype('f') / 255., n)
    return model.save(**meta)
