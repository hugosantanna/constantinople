"""Long-grain joinery for the eleven residential quarters.

B  Stone, brick and timber in Byzantine houses. EKBMM, Houses.
   https://exploringbyzantium.gr/EKBMM/Page?id=36&lang=en&level=1&name=ypomeleti&sub=530&template=accessible
C  The Yenikapı hulls provide regional comparisons for working both
   needle-leaved and broad-leaved woods. See Akkemik and Kocabaş, 2014.
   https://pdfs.semanticscholar.org/fcfb/4f936d46fbbf944b280c586e9339695a3578.pdf
D  Cut, coatings, colours, grain size and allocation to neighbourhoods are
   art choices. The ship timbers tell us little about a particular house.

Keep the existing Wood/Cedar mapping. U crosses the grain, V follows the
length of a post, a Frame.beam or a lintel with grain=1. There are no board
joints, so narrow beams can sample any part of a tile. All colours below
are sRGB. Recipes include the tint, including where they replace Cedar.
"""
from hashlib import blake2b
from typing import NamedTuple

import cv2
import numpy as np


REPEAT = (.48, 1.81)


class Timber(NamedTuple):
    cut: str
    rings: int            # across U on a radial cut
    knots: int
    checks: int
    working: str
    wood: tuple
    coating: tuple
    coverage: float


FINISHES = {
    'blachernai': Timber('quarter', 69, 2,  9, 'wax',    (128,106, 85), ( 69,113,106), .72),
    'western':    Timber('rift',    52, 7, 31, 'adze',   (139,118, 89), ( 98,106, 71), .33),
    'mese':       Timber('flat',    63, 3, 15, 'plane',  (144,117, 88), (142, 72, 55), .57),
    'horn':       Timber('rift',    54, 4, 52, 'pitch',  (112,111,104), ( 53, 60, 63), .64),
    'lykos':      Timber('split',   45, 8, 71, 'adze',   ( 96, 81, 70), ( 72, 74, 56), .38),
    'stoudios':   Timber('rift',    78, 2, 21, 'smoke',  (130, 96, 77), ( 97, 52, 43), .48),
    'marmara':    Timber('flat',    51, 5, 57, 'scour',  (147,138,119), (116,137,145), .55),
    'firsthill':  Timber('quarter', 57, 1,  8, 'plane',  (115, 87, 68), (104, 54, 58), .35),
    'mangana':    Timber('flat',    44, 6, 19, 'wax',    (152,125, 90), (163,123, 64), .25),
    'acropolis':  Timber('split',   65, 3, 44, 'scrape', (125,109, 85), ( 95, 73, 84), .31),
    'east':       Timber('rift',    62, 4, 24, 'scrape', (132,110, 86), ( 79, 99, 73), .61),
}


def _fade(a):
    t = np.clip(a, 0., 1.)
    return t*t*(3.-2.*t)


def _field(rng, n, w, h):
    # The bicubic sampling footprint extends two lattice points each way.
    # Set exact pixel scales even for cell counts that do not divide n.
    knots = rng.standard_normal((h, w), dtype='f')
    a, b = n/w, n/h
    x, y = round(2*a), round(2*b)
    tile = cv2.resize(np.pad(knots, 2, mode='wrap'), None, fx=a, fy=b,
                      interpolation=cv2.INTER_CUBIC)
    return tile[y:y+n, x:x+n].copy()


def _patch(n, x, y, w, h):
    # Make an unwrapped local chart for a feature crossing either edge.
    i = np.arange(np.floor((x-w)*n), np.ceil((x+w)*n), dtype='i')
    j = np.arange(np.floor((y-h)*n), np.ceil((y+h)*n), dtype='i')
    return np.ix_(j % n, i % n), (i.astype('f')+.5)/n-x, (j[:, None].astype('f')+.5)/n-y


def _branches(rng, n, count, fibre):
    flow = np.zeros((n, n), 'f')
    eye, ripple = flow.copy(), flow.copy()
    for _ in range(count):
        x, y, skew = rng.random(), rng.random(), rng.uniform(-.49, .49)
        a = rng.uniform(.009, .034)
        b = a*rng.uniform(1.7, 3.7)*REPEAT[0]/REPEAT[1]
        ix, dx, dy = _patch(n, x, y, 5*a, 5*b)
        v = dy/b
        u = dx/a+skew*v
        r = np.hypot(u, v)
        # Fibres splay around each branch, then resume their original path.
        flow[ix] -= .83*dx*_fade(1.-r*.24)
        r *= np.maximum(.64, 1.+.12*u-.06*v+.058*fibre[ix])
        core = _fade((1.19-r)*4.)
        eye[ix] = np.maximum(eye[ix], core*(.61+.39*_fade((.54-r)*3.)))
        ripple[ix] += np.cos(19.*r)*_fade((2.-r)*.80)
    return flow, eye, ripple


def _splits(rng, n, count):
    torn = np.zeros((n, n), 'f')
    for _ in range(count):
        x, y = rng.random(2)
        half = rng.uniform(.013, .093)
        width = rng.uniform(.0011, .0033)
        ix, dx, dy = _patch(n, x, y, .023, half)
        s = dy/half
        centre = rng.uniform(-.005, .005)*s+.0015*np.sin(s*5.+x*17.)
        taper = np.clip(1.-s*s, 0., 1.)
        # Rounded shoulders in physical units, softened for small maps.
        radius = 1.33*width*taper+.56/n
        scar = _fade(1.-np.abs(dx-centre)/radius)*np.sqrt(taper)
        torn[ix] = np.maximum(torn[ix], scar)
    return torn


def _normals(height):
    # The wrapped centred difference in finishes.norm, with relief in mm
    # and separate metres per pixel across and along the timber.
    a = .0005*len(height)
    dx = (np.roll(height, 1, 1)-np.roll(height, -1, 1))*(a/REPEAT[0])
    dy = (np.roll(height, 1, 0)-np.roll(height, -1, 0))*(a/REPEAT[1])
    scale = 127.5/np.sqrt(1.+dx*dx+dy*dy)
    return (127.5+np.dstack((dx*scale, dy*scale, scale))).astype('u1')


def make(key, n):
    """Return RGB colour, tangent normal, packed AO/roughness/metal and metres."""
    t = FINISHES[key]
    seed = blake2b(('joinery/'+key).encode('ascii'), digest_size=8).digest()
    rng = np.random.default_rng(int.from_bytes(seed, 'little'))

    def field(w, h):
        return _field(rng, n, w, h)

    y, x = np.indices((n, n), dtype='f')
    curl = field(6, 6)
    dust = field(417, 405)
    flow, knot, curl_rings = _branches(rng, n, t.knots, dust)
    bend = {'quarter': .38, 'rift': .62, 'flat': 1., 'split': 1.25}[t.cut]
    flow += bend*(.0087*curl+.0025*field(9, 17)+.00083*field(22, 68))
    u = (x+.5)/n+flow

    def follow(texture):
        return cv2.remap(texture, u*n-.5, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)

    # Flat cutting a tapering log reveals nested arches. Other cuts cross
    # the rings more directly. Whole cycles at U+1 keep the phase periodic.
    if t.cut == 'flat':
        depth = .104+.027*field(3, 4)
        years = t.rings*np.hypot(np.sin(np.pi*u)/np.pi, depth)
    else:
        years = t.rings*u
    years += .34*follow(field(14, 3))+.066*field(26, 14)
    fibres = follow(field(284, 64))
    phase = .5+.5*np.cos((2.*np.pi)*years+.34*fibres)
    band = phase**3
    pores = _fade(fibres+.34*dust-.58)*(.26+.74*band)
    scar = follow(_splits(rng, n, t.checks))
    streak = follow(field(58, 10))
    ridge = follow(field(105, 18))
    stain = field(7, 13)
    raised = .27*band+.105*fibres+.093*ridge-.25*pores
    figure = 5.*streak+5.*fibres+3.4*ridge-11.*(band-.32)-17.*pores
    rough = .61+.033*dust+.042*fibres+.036*stain
    if t.cut == 'quarter':
        # Light short rays exposed across straight grain.
        rays = _fade(field(28, 376)+.32*stain-1.06)
        figure += 21.*rays
        rough -= .13*rays
    elif t.cut == 'split':
        splinter = _fade(streak+.42*fibres-.36)
        raised += .54*splinter
        figure -= 19.*splinter

    # Shallow tool tracks and the relief that remains after weathering.
    wear = field(14, 47)+.52*field(66, 185)+.31*dust
    if t.working == 'adze':
        # A broad pass fading into a short, curved cutting edge.
        cut = field(7, 34)+.26*curl
        stops = _fade(4.*cut)*_fade(1.-.71*cut)
        raised -= .89*stops
        figure += 9.*stops
        rough += .083
    elif t.working in ('wax', 'plane'):
        raised *= .56
        facet = _fade(follow(field(12, 5))*2.7)
        raised += .19*facet
        rough -= (.16 if t.working == 'wax' else .095)+.033*facet
    elif t.working == 'scour':
        raised += .41*band+.21*ridge-.41*pores
        figure += 12.*band+10.*_fade(wear-.28)
        rough += .142
    elif t.working == 'smoke':
        soot = _fade(.78*curl+.53*stain+.23*ridge)
        figure -= 24.*soot
        rough += .145*soot
    elif t.working == 'scrape':
        wear += 1.06*follow(field(77, 6))
        raised -= .13*_fade(wear)

    # Pigment rubs off high spots. Dark resin gathers in recesses.
    dye = .49*stain-.23*curl+.35*streak-.36*wear-.31*raised+.19*pores
    if t.working == 'pitch':
        coat = _fade(t.coverage+.58*dye+.63*scar-.57*raised)
        rough += .121-.295*coat
        raised = raised*(1.-.65*coat)+.37*coat
    elif t.working in ('scrape', 'smoke'):
        coat = _fade(2.*t.coverage-.5+.84*dye)
        raised += .15*coat
    else:
        # Thin stain soaks into open fibres. Waxed or dressed members take
        # a denser coating, with more of the exposed ridges rubbed clear.
        strength = .39 if t.working == 'wax' else .23
        coat = _fade(t.coverage+strength*dye+.18*ridge-.13*band+.09*pores)
        rough -= .055*coat
        raised *= 1.-.22*coat
    fibre_colour = np.asarray(t.wood, dtype='f')
    pigment = np.asarray(t.coating, dtype='f')
    rgb = fibre_colour+(pigment-fibre_colour)*coat[..., None]
    figure += 5.7*curl+3.*stain+3.9*dust+12.*curl_rings-31.*knot
    rgb += (figure*(1.-.31*coat)-37.*scar)[..., None]
    surface = raised+.065*dust-.73*scar-.37*knot+.18*curl_rings
    ao = 228.-32.*pores-62.*scar-16.*knot+9.*raised+4.*dust
    arm = np.dstack((ao, 255.*np.clip(rough, .27, .94), np.zeros_like(ao)))
    return (np.clip(rgb, 12., 245.).astype('u1'), _normals(surface),
            np.clip(arm, 0., 255.).astype('u1'), REPEAT)
