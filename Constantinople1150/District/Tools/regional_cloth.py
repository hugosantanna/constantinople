"""Original, dyed-in-the-mesh trade cloth. No external images or engine state.

B. The Museum of Byzantine Culture describes an 11th-century garment with
rows of touching bird roundels. This informs the scale hierarchy of Mese
luxury cloth, without importing a court emblem onto a shop awning.
https://www.mbp.gr/wp-content/uploads/2022/09/Calendar_MBP_2004.pdf#page=30

C. For a contemporary eastern Mediterranean comparison, Cleveland's
1982.104 is a late 11th-century Egyptian linen/silk textile with woven
bands of framed diamonds. Earlier comparisons for paired designs, lattices
and weft-faced twill are surveyed by the Metropolitan Museum.
https://www.clevelandart.org/art/1982.104
https://www.metmuseum.org/exhibitions/listings/2012/byzantium-and-islam/blog/topical-essays/posts/fashion

D. All drawings, wear, weave densities, colours and associations with
neighbourhoods are artistic inventions. A visible yarn here represents
a small bundle. The .42 m repeat preserves hand-authored Linen UVs.
"""

import hashlib

import cv2
import numpy as np


def cloth_mask(key, vertices, faces, variant=None):
    """Select actual cloth among a single ambience prop's Linen triangles.

    Pass all of its Linen triangles in local metres, before instancing.
    Accept Piece V or V['pos'], and F or F[:, :3]. Bounds are tied to the
    two layouts in each ambience_<key> module. Optionally pass 0 or 1 if
    working in chunks. Never apply this selector to a whole district.
    """
    v = np.asarray(vertices)
    f = np.asarray(faces)
    if not len(f):
        return np.zeros(0, bool)
    if key in ('mese', 'horn', 'repair'):
        return np.ones(len(f), bool)
    pos = v['pos'] if v.dtype.names else v
    pts = pos[f[:, :3]]
    x, y, z = pts.mean(axis=1).T
    high = z.max()

    if key == 'firsthill':
        # Scalloped desk shade, plus the two counter fronts. Spare the
        # scribe's reed pens, ink, vellum rolls and the balance fittings.
        return (z > 2.08) | (y > .26)
    if key == 'blachernai':
        return (x < .47) | (z > 1.5)  # tapers in the cup
    if key == 'western':
        return (z < .806) | (z > 1.19)  # sweep cloth and the low bench runner
    if key == 'lykos':
        rack = high > 1.5 if variant is None else variant == 0
        return x > 0 if rack else (z < .85) & (x < 0)  # woven mat or drape
    if key == 'stoudios':
        desk = high < 1.5 if variant is None else variant == 1
        # Runner folds below the closed book. Its two top triangles
        # share one level, and extend far behind the pleated falls.
        top = (np.abs(pts[:, :, 2] - .875) < .0001).all(axis=1)
        return desk & ((y > .35) | top) & (x < -.3)
    if key == 'marmara':
        rack = high > 1.7 if variant is None else variant == 0
        return x < -1.2 if rack else x > -.2  # exclude net cords and salt
    if key == 'mangana':
        hood = high > 2. if variant is None else variant == 0
        return z > 2. if hood else np.ones(len(f), bool)  # no blossoms or sieves
    if key == 'acropolis':
        return (z < 1.15) & (x > 0)  # school bench
    if key == 'east':
        # Each ribbon panel has a transverse edge of fixed width. A
        # height test alone would catch lower rose petals and cart trim.
        dx = np.abs(np.diff(pts[:, [0, 1, 2, 0], 0], axis=1))
        ribbon = (np.abs(dx - .101*.16) < .00001) | (np.abs(dx - .101*.84) < .00001)
        return (z < 1.15) & (np.abs(x) < .3) & ribbon.any(axis=1)
    if key == 'landing':
        awning = high > 3. if variant is None else variant == 0
        if awning:
            return (z > 2.) | ((x > 0) & (y < .3))  # cargo wraps
        # Exclude the tie and seals from the package on the scale pan.
        scale_pan = (y < .25) & (np.linalg.norm(np.ptp(pts, axis=1), axis=1) > .045)
        return ((y < -.1) & (z > 1.3)) | ((x > 0) & ((z < 1.2) | scale_pan))
    if key == 'shortage':
        shelter = x.min() < -1. if variant is None else variant == 0
        return z > .85 if shelter else np.ones(len(f), bool)  # spare toy saddle
    return np.zeros(len(f), bool)

# A 120-unit pattern draft. Every unit covers 3.5 mm. The three channels
# are the dark yarn, a second dyed yarn, and an undyed highlight.
_DARK, _MED, _MIST = (255, 0, 0), (162, 0, 0), (63, 0, 0)
_COLOUR, _LIGHT = (0, 228, 0), (0, 102, 0)
_WHITE, _BASE = (0, 0, 255), (0, 0, 0)


class _Draft:
    """Paint a repeating warp/weft diagram including strokes across joins."""
    scale = 8

    def __init__(self):
        size = 120 * self.scale
        self.ink = np.zeros((size, size, 3), np.uint8)

    def draw(self, yarn, width, *path):
        p = np.rint(np.asarray(path) * self.scale).astype(np.int32)
        size = len(self.ink)
        w = round(width * self.scale)
        x0, y0 = -((p.max(axis=0) + w + 2) // size)
        x1, y1 = (size + 1 + w - p.min(axis=0)) // size
        for i in range(x0, x1 + 1):
            for j in range(y0, y1 + 1):
                pts = p + np.array([i * size, j * size], np.int32)
                if len(pts) == 1:
                    cv2.circle(self.ink, tuple(pts[0]), w, yarn, -1, cv2.LINE_AA)
                elif w:
                    cv2.polylines(self.ink, [pts], False, yarn, w, cv2.LINE_AA)
                else:
                    cv2.fillPoly(self.ink, [pts], yarn, cv2.LINE_AA)

    def leaf(self, yarn, width, x, y, u, v):
        # A tapered spindle, with a slightly fuller outer shoulder.
        dx, dy = u - x, v - y
        w = width / np.hypot(dx, dy)
        self.draw(yarn, 0, (x, y), (x + .31*dx - w*dy, y + .31*dy + w*dx),
                  (x + .64*dx - .84*w*dy, y + .64*dy + .84*w*dx), (u, v),
                  (x + .48*dx + w*dy, y + .48*dy - w*dx))

    def stripe(self, x, width, yarn, across=False):
        path = ((0, x), (120, x)) if across else ((x, 0), (x, 120))
        self.draw(yarn, width, *path)


def _firsthill(d):
    # Two pen-cut braids exchange places over each lozenge. One narrow
    # ruled margin trails each broad one, like the edges of a folded deed.
    for x, y in ((24, 5), (84, 35)):
        for step, w, yarn in ((-26, 1, _DARK), (-21, 4, _COLOUR), (-18, .7, _MED)):
            d.stripe(x + step, w, yarn)
        for r in range(2):
            h = y + 60*r
            for s in (1, -1):
                path = [(x - s*8, h - 30), (x - s*12, h - 25), (x - s*12, h - 17),
                        (x + s*12, h + 17), (x + s*12, h + 25), (x + s*8, h + 30)]
                d.draw(_WHITE, 7, *path)
                d.draw(_DARK if s == 1 else _MED, 5, *path)
                d.draw(_WHITE, .8, *path)
            for side in (-1, 1):
                d.leaf(_COLOUR, 1.9, x + side*17, h - 6, x + side*17, h + 7)
                d.draw(_COLOUR, 2.6, (x + side*8, h - 30))
            d.draw(_DARK, 0, (x, h + 12), (x + 6, h + 21), (x, h + 31),
                   (x - 6, h + 21))
            d.leaf(_WHITE, 2., x, h + 16, x, h + 26)


def _mese(d):
    # Distinct rosettes inside pearled roundels in half-drop repeat.
    for row in range(2):
        for col in range(2):
            x, y = 13 + 30*row + 60*col, 18 + 60*row
            for radius, yarn in ((22, _COLOUR), (20.7, _WHITE), (19.7, _DARK),
                                 (15, _WHITE), (14.3, _LIGHT)):
                d.draw(yarn, radius, (x, y))
            for a in np.arange(20) * (np.pi/10):
                d.draw(_WHITE, 1.1, (x + 17.4*np.cos(a), y + 17.4*np.sin(a)))
            petals = 7 if row == col else 8
            for a in np.arange(petals) * (2*np.pi/petals) + .28*col:
                u, v = np.cos(a), np.sin(a)
                d.leaf(_DARK, 3.4, x, y, x + 13.8*u, y + 13.8*v)
                d.draw(_WHITE, .8, (x + 6*u, y + 6*v), (x + 10*u, y + 10*v))
            d.draw(_WHITE, 4.6, (x, y))
            d.draw(_COLOUR, 3.2, (x, y))
            d.draw(_DARK, 1.4, (x, y))
            for s in (-1, 1):
                d.leaf(_COLOUR, 2.5, x + 30, y + 1, x + 30 + s*8, y - 10)
            d.leaf(_MED, 2.5, x + 30, y + 1, x + 30, y - 14)
            d.draw(_MED, 1.4, (x + 30, y + 5))


def _blachernai(d):
    # Fine, staggered shell scallops, alternating narrow and wide picks.
    for j in range(4):
        for i in range(3):
            x, y = 40*i + 20*(j % 2), 30*j + 4
            arc = [(x + 20*t, y + 13*(1 - t*t)) for t in np.linspace(-1, 1, 21)]
            d.draw(_WHITE, 5, *arc)
            d.draw(_MED, 2.7, *arc)
            d.draw(_COLOUR, 1.2, *((u, v - 4.5) for u, v in arc))
            d.leaf(_LIGHT, 2.3, x, y - 2, x, y + 6)
            d.draw(_MED, 1.3, (x, y + 21))
            d.draw(_WHITE, .7, (x, y + 24))


def _western(d):
    # Running vine and berry clusters. A pair of coarse guard threads
    # follows the lower edge, with much more ground left undecorated.
    for y in (18, 78):
        d.stripe(y + 23, 2.1, _MED, True)
        d.stripe(y + 28, 1.2, _COLOUR, True)
        path = [(i, y + 6*np.sin(i*np.pi/30)) for i in range(0, 121, 2)]
        d.draw(_MED, 2, *path)
        for i in range(4):
            s = (-1)**i
            x = i*30 + 4
            d.leaf(_MED, 4, x, y + 2*s, x + 15, y - 10*s)
            d.draw(_WHITE, .8, (x, y + 2*s), (x + 9, y - 5*s))
            for a, b in ((0, 0), (5, 2), (2, 5)):
                d.draw(_COLOUR, 1.8, (x + a + 8, y + s*(11 + b)))


def _horn(d):
    # Heavy sailmaker's cloth. Asymmetric overlap with two irregularly
    # spaced picks, marled warp, brace stitches and a pale corded turn.
    for x, w, yarn in ((8, 18, _MIST), (16, 1.5, _MED), (1, .8, _COLOUR),
                       (23, .8, _LIGHT), (75, 2, _MIST), (79, .7, _MED)):
        d.stripe(x, w, yarn)
    for i in range(12):
        y = 10*i
        d.draw(_MED, 1.8, (4, y + 2), (6, y + 7))
        d.draw(_WHITE, 1.8, (10, y + 1), (13, y + 6))
        d.draw(_COLOUR, .8, (10, y + 2), (12, y + 6))
    for x in range(24, 69, 5):
        d.draw(_LIGHT, 1., (x, 63), (x + 4, 72))
        d.draw(_WHITE, 1., (x + 2, 64), (x + 6, 72))


def _lykos(d):
    # Stout, flat plaits change course around offset open steps.
    for row in range(3):
        y = row*40
        d.stripe(y + 2, 8, _LIGHT, True)
        d.stripe(y, 2.4, _DARK, True)
        for x in range(5 + 8*(row % 2), 120, 24):
            d.draw(_MED, 5, (x, y + 12), (x, y + 26), (x + 11, y + 26),
                   (x + 11, y + 15), (x + 20, y + 15))
            d.draw(_COLOUR, 3, (x + 7, y + 32), (x + 18, y + 32), (x + 18, y + 24))
            d.draw(_WHITE, 2, (x, y - 3), (x + 4, y + 5))


def _stoudios(d):
    # A narrow red register above uneven black dashes, with ivory spaces
    # and finger-wide alternating pointed inlays. No written characters.
    for y, w, yarn in ((8, 1.3, _DARK), (12, 2, _COLOUR), (24, 14, _DARK),
                       (39, 1, _MED), (91, 2.5, _COLOUR), (97, .9, _DARK)):
        d.stripe(y, w, yarn, True)
    for x in range(5, 120, 15):
        s = 1 if x % 2 else -1
        d.draw(_WHITE, 0, (x - 5, 24 + 4*s), (x, 24 - 5*s), (x + 5, 24 + 4*s))
        d.draw(_COLOUR, 1, (x, 24))
        d.draw(_MED, 1.7, (x, 35), (x + 7 + 2*s, 35))
    for x in range(5, 120, 30):
        d.draw(_LIGHT, .9, (x, 60), (x, 68))
        d.draw(_LIGHT, 1.1, (x + 4, 59), (x + 4, 63))


def _marmara(d):
    # Pale bands punctuated by hooked waves and a short broken wake.
    for y, dy in ((11, 0), (70, 21)):
        d.stripe(y + 4, 26, _MIST, True)
        d.stripe(y + 16, 2, _MED, True)
        d.stripe(y + 21, 1, _COLOUR, True)
        for x in range(dy, 120, 40):
            d.draw(_MED, 0, (x, y + 12), (x + 12, y + 4), (x + 16, y - 5),
                   (x + 23, y - 9), (x + 30, y - 8), (x + 23, y - 3),
                   (x + 22, y + 4), (x + 27, y + 9), (x + 38, y + 12))
            d.draw(_WHITE, 1.3, (x + 9, y + 12), (x + 17, y + 8), (x + 19, y + 3))
            d.draw(_COLOUR, 1.8, (x + 29, y + 1))
            d.draw(_WHITE, 1.2, (x + 31, y - 1), (x + 36, y - 5))
        for x in range(dy + 5, 120 + dy, 60):
            d.leaf(_MED, 3.3, x, y + 35, x + 19, y + 36)
            d.draw(_LIGHT, 0, (x + 17, y + 36), (x + 25, y + 32),
                   (x + 24, y + 36), (x + 25, y + 40))
            d.draw(_WHITE, .9, (x + 5, y + 35))
            d.draw(_LIGHT, .8, (x + 34, y + 34), (x + 45, y + 34))


def _mangana(d):
    # Offset sprays hung from the apothecary's rail, each with a drooping
    # tip. A double thread of honey and sage binds the tops.
    for i in range(2):
        y = 13 + 60*i
        d.stripe(y, 1.8, _LIGHT, True)
        d.stripe(y - 4, .8, _MED, True)
        for j in range(3):
            x = j*40 + 19*i
            s = 1 if j != 1 else -1
            d.draw(_MED, 1.1, (x, y), (x - s*2, y + 16), (x + 4*s, y + 30),
                   (x + 10*s, y + 36))
            d.leaf(_MED, 3, x, y + 7, x + 11*s, y + 20)
            d.leaf(_MED, 3.6, x - 2*s, y + 14, x - 14*s, y + 26)
            d.leaf(_LIGHT, 2.3, x + s, y + 22, x + 10*s, y + 29)
            d.leaf(_MED, 2.6, x + 3*s, y + 28, x - 3*s, y + 40)
            for a, b in ((-4, 4), (2, 4), (0, -1)):
                d.draw(_COLOUR, 2.1, (x + (a + 10)*s, y + 38 + b))


def _acropolis(d):
    # A plum step fret between the wax tablet's unequal rules.
    for x in (10, 70):
        d.stripe(x - 6, 2., _DARK)
        d.stripe(x - 2, 1.1, _COLOUR)
        d.stripe(x + 12, 21, _LIGHT)
        d.stripe(x + 26, 1.3, _MED)
        for i in range(4):
            y = i*30 + x*.5
            d.draw(_DARK, 3.5, (x + 4, y), (x + 4, y + 5), (x + 20, y + 5),
                   (x + 20, y + 24), (x + 5, y + 24), (x + 5, y + 14), (x + 12, y + 14))
            d.draw(_COLOUR, 1.6, (x + 34, y + 5), (x + 46, y + 5))
            d.draw(_COLOUR, 1.6, (x + 34, y + 10), (x + 41, y + 10))


def _east(d):
    # Laurel branches run on the bias between small five-petalled roses.
    for j in range(3):
        for i in range(3):
            x, y = 9 + i*40, 22 + j*40
            d.draw(_LIGHT, 1.6, (x, y), (x + 40, y - 40))
            d.leaf(_MED, 3.3, x + 2, y - 2, x + 22, y - 4)
            d.leaf(_MED, 3.2, x + 6, y - 6, x + 10, y - 25)
            d.draw(_WHITE, .8, (x + 6, y - 6), (x + 8, y - 18))
            x, y = x + 28, y - 28
            for k in range(5):
                a = k*(2*np.pi/5) + i*.25 - j*.37
                d.draw(_COLOUR, 3.8, (x + 4.8*np.cos(a), y + 4.8*np.sin(a)))
            d.draw(_WHITE, 3, (x, y))
            d.draw(_DARK, 1.5, (x, y))

# A yarn/colour plan tied to each original draft. Low-chroma accents sit
# under strong vertex dyes. Thread counts are multiples of the loom cycle.
#            draft, warp, weft, weave, two underdyes (sRGB), wear, roughness
_PLANS = {
    'firsthill':  (_firsthill,112, 96, 'twill', (130, 108, 118), (177, 149, 113), .21, 190),
    'mese':       (_mese,     120,108, 'weft', (107, 126, 148), (167, 120,  94), .14, 170),
    'blachernai': (_blachernai,116,112,'plain', (114, 163, 160), (191, 162, 110), .23, 195),
    'western':    (_western,   88, 84, 'plain', (121, 151, 106), (168, 126, 101), .47, 220),
    'horn':       (_horn,      72, 88, 'rib',   (103, 135, 145), (176, 142,  92), .62, 218),
    'lykos':      (_lykos,     64, 72, 'basket',(119, 128,  96), (159, 117,  79), .49, 230),
    'stoudios':   (_stoudios, 104, 96, 'plain', (149,  99,  90), (123, 113, 108), .22, 206),
    'marmara':    (_marmara,   96, 80, 'twill', (106, 139, 169), (177, 123, 124), .56, 214),
    'mangana':    (_mangana,  100,100, 'rib',   (114, 141, 111), (182, 133,  64), .34, 210),
    'acropolis':  (_acropolis, 96, 92, 'twill', (139,  96, 117), (189, 153, 108), .25, 203),
    'east':       (_east,     112, 96, 'plain', (112, 145, 100), (183, 123, 135), .18, 203),
}


_PLAIN = np.array([[1, 0], [0, 1]], dtype='f')
_LIFTS = {
    'plain': _PLAIN,
    'weft': np.eye(3, dtype='f'),
    'twill': np.array([np.roll([1, 1, 0, 0], i) for i in range(4)], dtype='f'),
    'rib': _PLAIN.repeat(2, axis=1),
    'basket': _PLAIN.repeat(2, axis=1).repeat(2, axis=0),
}


def _sample(src, u, v, method=cv2.INTER_LINEAR):
    return cv2.remap(src, u - .5, v - .5, method, borderMode=cv2.BORDER_WRAP)


def _normal(height, strength):
    # Same central differences and +Y convention as finishes.norm.
    dx = (np.roll(height, 1, 1) - np.roll(height, -1, 1)) * (.5 * strength)
    dy = (np.roll(height, 1, 0) - np.roll(height, -1, 0)) * (.5 * strength)
    xyz = np.dstack((dx, dy, np.ones_like(dx)))
    scale = 127.5 / np.sqrt((xyz * xyz).sum(axis=2))
    return np.clip(127.5 + xyz * scale[:, :, None], 0, 255).astype('u1')


def make(key, n):
    """Return sRGB, tangent normal, AO/roughness/metal and Linen repeat."""
    if n < 1:
        raise ValueError("A fabric swatch needs at least one texel")
    draw, nx, ny, weave, dark, second, age, rough = _PLANS[key]
    seed = hashlib.blake2b(('woven/' + key).encode(), digest_size=4).digest()
    rng = np.random.default_rng(int.from_bytes(seed, 'little'))
    size = max(512, n)
    axis = (np.arange(size, dtype='f') + .5) / size
    x, y = np.meshgrid(axis, axis)

    def noise(w, h):
        grid = rng.standard_normal((h, w), dtype='f')
        return _sample(grid, x*w, y*h, cv2.INTER_CUBIC)

    # Runout over the loom, then slight wandering of individual threads.
    slack = .22 + .4*age
    u = x*nx + slack*(noise(4, 5) + .32*noise(13, 14)) + .052*noise(nx, 9)
    v = y*ny + slack*(noise(5, 3) + .29*noise(14, 12)) + .055*noise(9, ny)
    du = u - np.floor(u) - .5
    dv = v - np.floor(v) - .5
    # Raised warp and weft picks turn continuously into one another. The
    # lift table repeats exactly because nx and ny divide into full cycles.
    lift = _sample(_LIFTS[weave], u, v)
    lift = np.clip(1.75*lift - .375, 0, 1)
    lift = lift * lift * (3 - 2*lift)
    warp = 1 - 4*du*du
    weft = 1 - 4*dv*dv
    ridge = lift*warp + (1 - lift)*weft
    gap = (1 - warp)*(1 - weft)
    fibres = lift*(noise(nx, 6) + .69*noise(nx, 32))
    fibres += (1 - lift)*(noise(5, ny) + .66*noise(34, ny))
    # Slanting wisps around each bundle. Whole turns at the repeat,
    # attenuated at 512 so the secondary strand stays below Nyquist.
    spin = lift * np.cos((2*u + .25*v + .21*fibres)*(2*np.pi))
    spin += (1 - lift) * np.cos((2*v - .25*u + .17*fibres)*(2*np.pi))
    spin *= min(1., (size - 256)/512)
    grain = noise(420, 420)
    slubs = np.maximum(fibres - 1.15, 0)
    mottling = noise(5, 6) + .6*noise(19, 15) + .38*noise(54, 61)

    # Yarn colours follow the loom with slightly stepped pick boundaries.
    draft = _Draft()
    draw(draft)
    ink = _sample(draft.ink, (u - .47*du)*len(draft.ink)/nx,
                  (v - .51*dv)*len(draft.ink)/ny)
    a, b, resist = cv2.split(ink.astype('f') / 255.)
    # Flax and small wear breaks show through the ornament. Limit the
    # pigment load on denser designs to preserve the existing vertex dyes.
    fade = np.clip(age*(.18*mottling + .12*grain + .46*slubs), 0, .76)
    density = a.mean() + b.mean()
    budget = {'firsthill': .167, 'mese': .144}.get(key, .13)
    load = min(.91, budget/max(.1, float(density))) * (1 - fade)
    dye = a + b
    relief = .46*ridge - .10*gap + .074*slubs + .025*grain + .045*fibres
    relief += .084*dye + .075*resist + .043*spin
    if key == 'horn':
        turn = np.abs(((u/nx*120 - 8 + 60) % 120) - 60)
        relief += .3*np.clip((10 - turn)/2, 0, 1)
    tone = (ridge - .74)*16 - 9*gap + (3.8 + age*4)*fibres
    tone += 3.6*grain + 3.5*mottling + 14*resist + 4.8*spin
    colours = np.dstack([base + tone + load*(a*(p - base) + b*(q - base))
                         for base, p, q in zip((234, 232, 229), dark, second)])
    ao = 249 - 35*gap - 10*(1 - ridge)
    r = rough - 10*dye + 6*grain + 7*fibres + 5*mottling + 12*fade + 4*spin
    arm = np.dstack((ao, r, np.zeros_like(ao)))
    if n < size:
        # Average narrow yarns before computing derivatives on small maps.
        colours, relief, arm = (cv2.resize(im, (n, n), interpolation=cv2.INTER_AREA)
                                for im in (colours, relief, arm))
    normal = _normal(relief, n*.0028*(1 + age*.7))
    return (np.clip(colours, 0, 249).astype('u1'), normal,
            np.clip(arm, 0, 255).astype('u1'), (.42, .42))
