"""Original tileable palace materials, in metres. See Docs/PalaceShore.md.

Heher records marble quay slabs about 60 by 70 cm, limestone, brick and
rubble. Course rhythms, grain, relief and the extent of salt damage are
artistic. U runs along the wall. V falls from the top. Tide level is at
V=.625 on the plinth. The other plates can be offset in both directions.
"""
from math import pi
from pathlib import Path
import sys

import cv2
import numpy as np

import palace_finishes as family
import house_craft as craft
from house_craft import fade, finish, fract, mix, rgb, shade
import stonework as sw

REPEAT = {
    'PalatineBlock': (2.2, 2.2),       # individual dressed faces
    'PalatineBond': (5.76, 3.2),       # beds of stone and thin brick
    'PalatineVein': (2.6, 2.6),        # turned marble jambs and window sills
    'PalatineVine': (1.44, .36),       # a continuous relief band
    'BoukoleonPlinth': (4.8, 2.),      # align top to sea +1.25
    'BoukoleonQuay': (2.4, 2.8),       # four by four slabs
}
SIZE = {k: 1024 if k == 'PalatineVine' else 2048 for k in REPEAT}


class Tile(family._Field):
    def __init__(self, key, n):
        self.n = n
        self.width, self.height = REPEAT[key]
        self.rng = np.random.default_rng(sw.seedfor('Marmara / ' + key))
        self.book = self.rng.standard_normal(16381, dtype='f')
        self.knots = {}

    def stone(self):
        """Coarse erosion, inclusions, rakes of the pick and surface pores."""
        g = self.noise
        self.cloud = .65*g(4, 5) + .47*g(10, 11) + .36*g(22, 18) + .23*g(47, 52)
        self.fleck = .59*g(86, 67) + .44*g(163, 152) + .32*g(344, 293)
        self.dust = .66*g(611, 503) + .45*g(1003, 922)
        self.void = fade(.68*self.fleck + .45*self.dust - .73)**1.7
        chips = .69*g(31, 37) + .48*self.fleck + .26*self.dust
        self.spall = fade(1.41*(chips - .78) + .22*self.cloud)
        self.salt = fade(.78*self.cloud + .36*self.fleck + .29*self.dust - .26)
        # Long pale seams and dark discontinuous hairlines share the bedding.
        r = self.v*7. + self.u*2. + .36*g(4, 7) + .115*g(15, 13) + .039*self.fleck
        self.fossil = fade(1. - abs(fract(r)-.5)*18.) * fade(.75 - .65*self.cloud)
        tooth = np.sin(2.*pi*(163.*self.u - 131.*self.v + .35*g(14, 16) + .08*self.dust))
        self.cut = tooth * fade(.53*g(33, 30) - .13)
        self.rock = (.0031*self.cloud + .00094*self.fleck + .00018*self.dust
                     - .00083*self.void - .0036*self.spall + .00026*self.cut)
        self.value = (9.1*self.cloud + 8.5*self.fleck + 5.7*self.dust - 32.*self.void
                      - 10.*self.spall + 13.*self.salt + 8.*self.fossil + 2.5*self.cut)


def block(f):
    f.stone()
    g = f.noise
    ferric = fade(.38*g(8, 6) + .24*g(67, 49) - .035)
    chalk = shade(mix(rgb((181, 168, 151)), rgb((177, 142, 106)), ferric), f.value)
    # A branching vein narrows to a dry fissure and fades into solid stone.
    scar = abs(fract(f.u - 2.*f.v + .143*g(5, 6) + .024*g(23, 25) + .004*f.fleck)-.5)
    fissure = fade(1. - 129.*scar)*fade(.33 + .57*g(7, 9))
    chip = f.spall * fade(.85*g(12, 16) + .38)
    return finish(shade(chalk, -61.*fissure - 11.*chip),
                  f.rock - .0038*fissure - .0033*chip,
                  .77 + .058*f.fleck + .04*f.dust + .12*f.void - .039*f.salt,
                  13.*chip + 31.*f.void + 48.*fissure, f.span)


def courses(f, rows, count, run, bed, salt=False):
    """Offset joints and vary the widths. Close the last stone at the tile seam."""
    g = f.noise
    u = (f.u + .0017*g(15, 9) + .00072*f.fleck + .00021*f.dust)
    v = (f.v + .0017*g(14, 9) + .00101*f.fleck + .00035*f.dust)
    row = np.floor(v*rows).astype('i') % rows
    brick = (row % 9 >= 4) if not salt else np.zeros_like(row, dtype=bool)
    # In each 1.6 m band, four 315 mm courses and five 68 mm courses.
    if not salt:
        t = fract(v*2.)*1.6
        brick = t >= 1.26
        scale = np.where(brick, (t-1.26)/.068+4., t/.315)
        row = (np.floor(scale).astype('i') + 9*(np.floor(v*2.).astype('i') % 2)) % 18
        dv = np.minimum(fract(scale), 1.-fract(scale))*np.where(brick, .068, .315)
    else:
        dv = (.5-abs(fract(v*rows)-.5))*bed
    offset = .43*(row % 2) + .115*f.tint(row+3028)
    x = u*np.where(brick, 20, count) + offset
    # Shared perturbed boundaries avoid cracks between adjacent blocks.
    ix = np.floor(x).astype('i')
    n = np.where(brick, 20, count)
    def border(i):
        return i + .176*np.tanh(f.tint(i % n + 149*row + 19))
    k = ix + (x >= border(ix+1)).astype('i') - (x < border(ix)).astype('i')
    dx = np.minimum(x-border(k), border(k+1)-x)*np.where(brick, .288, run)
    index = (k % n + 149*row).astype('i')
    a = f.tint(index+819)
    b = f.tint(index+7019)
    d = np.minimum(dx, dv) - np.where(brick, .0098, .008)
    bite = fade(.64*g(17, 15)+.43*f.fleck+.18*f.dust-.04)
    breakage = (.028+.067*fade(.93*f.tint(index+49)-.31)+.042*bite)
    corner = np.maximum(.0, np.where(brick,.018,breakage) - dx - dv)*.72
    d = d - corner - (.002 + .010*f.spall + .0019*f.fleck + .001*f.dust)
    edge = fade(.50+d/.008)
    face = fade(.72+d/np.where(brick, .015, .032))
    bevel = fade((d+.006)/np.where(brick, .016, .036))
    grout = shade(rgb((158, 142, 124)), 11.*f.cloud + 14.*f.fleck + 10.*f.dust)
    limestone = shade(rgb((178, 166, 149)), 14.*a + f.value) + b[...,None]*rgb((5., .8, -6.7))
    terra = shade(rgb((155, 93, 69)), 17.*b + .91*f.value) + a[...,None]*rgb((11., 6., 3.))
    skin = mix(limestone, terra, brick.astype('f'))
    noise = f.fleck*.0012 + f.dust*.00043
    h = noise*(1.-face) + f.rock*face + bevel*(.009 + .0031*np.tanh(a))
    h += face*np.where(brick,.006,.013) + np.where(brick, .0013, .0057)*np.tanh(b)*bevel
    col = mix(grout, skin, edge)
    rough = .834 - .09*edge + .034*f.fleck + .021*f.dust + .07*f.spall
    ao = 34.*(1.-face) + 17.*(1.-bevel) + 26.*f.void
    # A few split beds, and runoff staining below mortar in recessed joints.
    cut = fract(2.*v + 7.*u + .072*g(9, 6)+.033*g(25, 12)+.009*f.fleck)
    fissure = fade(1.-abs(cut-.5)*113.)*fade(.80*f.tint(index+70)-.17)*edge
    runnel = fade(.55*g(44, 4)+.36*g(183, 9)+.30*f.cloud-.1)
    caked = (1.-bevel)*bite*(1.-.57*brick)
    col = shade(col, -64.*fissure - 21.*runnel - 31.*caked)
    h -= .0041*fissure + .0054*caked
    ao += 43.*fissure + 27.*caked
    if salt:
        # Wetting front measured in metres below the top of the quay.
        # Keep a dry margin at the bottom to allow filtering below water.
        water = v*2. + .063*g(11, 4) + .082*f.cloud + .022*f.fleck
        seam = fade(np.minimum(f.v, 1.-f.v)*12.)
        wet = fade((water-.73)/.44)*seam
        drip = fade(.48*g(42, 4)+.39*g(126, 8)+.22*f.fleck)
        brine = seam*fade(1.5-abs(water-.74+drip*.37)*6.)*fade(.60+.61*f.fleck+.32*f.dust)
        green = fade((water-1.02+.21*drip)/.36)*fade(.73+.49*f.fleck+.21*f.dust)*seam
        col = mix(col, shade(rgb((114, 109, 91)), f.value*.87), wet*.88)
        col = mix(col, shade(rgb((66, 78, 52)), f.fleck*9.+7.*f.dust), green*.75)
        col = mix(col, shade(rgb((214, 206, 180)), f.dust*9.), brine*.84)
        h += .0021*brine + .0014*green
        rough += .088*brine - .30*wet
    else:
        stain = fade(.46*g(37, 4)+.23*g(123, 7)+.24*f.cloud+.20*f.fleck-.20)
        col = shade(col, -27.*stain)
        col = mix(col, shade(rgb((213, 197, 165)), 6.*f.dust), f.salt*.195)
    return finish(col, h, rough, ao, f.span)


def relief(f):
    """Carved meander of vines and split leaves. Raised bead at each node."""
    f.stone()
    x, y = f.u*4., (f.v-.5)*2.
    s = np.sin(2.*pi*x)
    c = np.cos(2.*pi*x)
    def round_cut(d):
        return np.sqrt(fade(1.-d*d))
    string = round_cut((y-.31*s)/(.066+.021*np.abs(c)))
    mould = np.maximum(round_cut((abs(y)-.869)/.079),
                       .6*round_cut((abs(y)-.694)/.036))
    # Mirror each half of the scrolling vine. Leaves join it just outside
    # the centre of the rosette, then fan out to either side of the stem.
    x1 = (fract(x*2.)-.5)
    y1 = y*np.where(s>=0., 1., -1.)
    leaf = np.zeros_like(y)
    cuts = np.zeros_like(y)
    for sign in (-1., 1.):
        for offset, stretch, tip, spread in ((.295,.19,.623,.126),(.265,.205,-.36,.205),(.148,.17,-.55,.16)):
            along = (.5 + (sign*x1-offset)/(-stretch)*.5)
            v = np.clip(along, 0., 1.)
            axis = .104*(1.-v) + tip*v + .078*np.sin(v*pi)
            radius = spread*(.79+.21*np.cos(6.*pi*v))*np.sin(v*pi).clip(0.)**.67
            span = abs(y1-axis)/np.maximum(radius, .0001)
            clover = round_cut(span)*fade(16.*v)*fade(16.*(1.-v))
            leaf = np.maximum(leaf, clover)
            cuts = np.maximum(cuts, fade(1.-span*11.)*clover)
    stem = round_cut(np.hypot(x1/.098, (y1+.135)/.465))
    leaf = np.maximum(leaf, stem*.93)
    cuts = np.maximum(cuts, fade(1.-abs(x1)*73.)*stem)
    # A rosette at the crossing binds both sprigs. A drilled centre catches shadow.
    xx = (fract(2.*x+.5)-.5)
    r = np.hypot(xx, y)
    angle = np.arctan2(y, xx)
    petals = round_cut(r/(.167+.042*np.cos(8.*angle)))
    bead = round_cut(r/.079)
    bore = fade(1.-r/.04)
    body = np.maximum.reduce([mould, .83*string, .85*leaf, petals])
    body = np.maximum(0., body - .12*cuts + .41*bead - .81*bore)
    edge = fade(5.*body)
    tarnish = fade(.44*f.fleck+.23*f.dust+.41*f.cloud-.23)
    lost = fade(.63*f.fleck+.44*f.cloud-.72)*edge
    col = mix(rgb((144, 119, 87)), rgb((217, 200, 167)), edge)
    col = shade(col, .45*f.value - 22.*tarnish - 32.*bore)
    h = .0106*body + .088*f.rock - .0022*lost
    return finish(col, h, .642-.15*edge+.055*f.fleck+.167*lost, 47.*(1.-edge)+46.*bore, f.span)


def bond(f):
    f.stone()
    return courses(f, 18, 8, .72, .315)


def plinth(f):
    f.stone()
    return courses(f, 4, 5, .96, .50, True)


def marble(f, slabs=False):
    f.stone()
    g = f.noise
    warp = .25*g(4, 6) + .083*g(14, 17) + .025*f.fleck + .007*f.dust
    t = f.u*3.-f.v*5.+warp
    dark = fade(.58+.32*np.sin(2.*pi*t)+.28*g(16, 17))
    trace = np.abs(fract(t + .14*g(2, 6) + .09*f.fossil)-.5)
    ink = (fade(1.-trace*40.)*.71 + .29*fade(1.-trace*13.))*fade(.53+.43*f.cloud)
    vein = .47*dark + .41*ink + .079*f.fleck
    slate = mix(rgb((215, 210, 195)), rgb((138, 149, 154)), vein)
    honey = fade(.35*g(9, 5)+.19*f.fleck-.075)
    col = mix(slate, rgb((181, 150, 101)), honey*.49)
    col = shade(col, .43*f.value - 26.*ink)
    h = .195*f.rock - .00076*ink
    rough = .409 + .062*f.fleck + .061*dark + .162*f.spall
    ao = 8.*f.void + 16.*ink
    if slabs:
        u = 4.*f.u + .0023*f.fleck + .0008*f.dust
        v = 4.*f.v + .0026*f.fleck + .0009*f.dust
        i = np.floor(u).astype('i')%4 + 4*(np.floor(v).astype('i')%4)
        du,dv = .6*(.5-abs(fract(u)-.5)), .7*(.5-abs(fract(v)-.5))
        gap = np.minimum(du, dv)-.0051 - .68*np.maximum(.0, .021-du-dv)
        gap -= .013*f.spall + .0014*f.fleck
        arris = fade((gap+.004)/.016)
        joint = fade(.44+gap/.005)
        wear = fade(.55*f.cloud+.31*g(17, 14)+.28*f.fleck+.27)
        alt = .5 + .45*np.tanh(f.tint(i+125))
        col = mix(col, shade(rgb((156, 151, 138)), f.value*.73), .73*wear)
        # Remnants of bedding across the worn marble, a darker repair and a few drifts of sand.
        col = shade(col, 11.*f.tint(i+587) - 9.*(1.-arris))
        col = mix(shade(rgb((98, 85, 68)), f.dust*17.), col, joint)
        h += (.00072*f.fleck-.0028*f.spall)*wear + .011*arris + .0034*joint
        h += .0023*np.tanh(f.tint(i+937))*arris
        rough += .13 + .079*alt + .089*wear + .06*(1.-joint)
        ao += (1.-arris)*36. + (1.-joint)*39.
    return finish(col, h, rough, ao, f.span)


PAINT = dict(PalatineBlock=block, PalatineBond=bond, PalatineVein=marble, PalatineVine=relief,
             BoukoleonQuay=lambda f: marble(f, True), BoukoleonPlinth=plinth)


def make(key, n=None, strip=64):
    if isinstance(key, tuple):
        key = key[0]
    n = SIZE[key] if n is None else n
    f = Tile(key, n)
    result = [np.empty((n, n, 3), dtype='u1') for _ in 'CNM']
    threads = cv2.getNumThreads()
    try:
        cv2.setNumThreads(1)
        for j in range(0, n, strip):
            end = min(j+strip, n)
            f.strip(j, end)
            images = PAINT[key](f)
            for im, row in zip(result, images):
                im[j:end] = row[1:-1]
    finally:
        cv2.setNumThreads(threads)
    return *result, REPEAT[key]


def register(world):
    from district_surfaces import material
    common = sw.digest(b''.join(Path(m.__file__).read_bytes() for m in (family, craft)))
    for name, metres in REPEAT.items():
        material(sys.modules[__name__], (name, common), name, SIZE[name])
        if sw.matfactors(name) != metres:
            raise ValueError('Palace material scale mismatch '+name)
        world['materials'][name] = sw.surfaces[name]
    return dict(textures=3*len(REPEAT), materials=list(REPEAT))
