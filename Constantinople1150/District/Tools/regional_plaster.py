"""Original finishes for selected domestic façades, in arbitrary local UV phase.

Evidence and scope
B   Stone, brick, timber, lime/sand mortars and humbler earthen construction
    are documented for Byzantine houses. See the European Centre for Byzantine
    and Post-Byzantine Monuments, 'Houses':
    https://exploringbyzantium.gr/EKBMM/Page?id=36&lang=en&level=1&name=ypomeleti&sub=530&template=accessible
C   Porous mortars, fired clay aggregate and brick in excavated Istanbul
    masonry, Ulukaya et al. https://doi.org/10.3311/PPci.8868
    An Anatolian comparison for pink plaster with brick inclusions is the
    Anaia study https://doi.org/10.17222/mit.2022.524
    Both studies concern other structures. No sampled house is reproduced.
D   Wall stratigraphy, dimensions, wear, tool marks, mineral colours and their
    allocation by district are interpretations for the 1150 game. No church
    art, photographic textures or map files are required.

The outer coat hides most joints. A thin coat traces the wall beneath.
Chipped areas expose the previous wash first, then the bed and filler.
Positive image y follows the project's downward wall v axis.
"""
from hashlib import blake2b
from typing import NamedTuple

import cv2
import numpy as np


class Finish(NamedTuple):
    metres: float          # one square repeat
    coat: tuple            # sRGB bytes
    older: tuple
    wall: str              # texture beneath the skim coat
    threshold: float      # higher leaves more plaster intact
    grit: float           # roughness of the mix relative to coarse lime
    rake: float           # prevailing direction of the mason's float in degrees
    drag: float           # length of pass, in metres
    touch: str            # last surface treatment


FINISHES = {
    'blachernai': Finish(3.26, (175,196,184), (215,209,181), 'blocks', 1.93, .75,  15, .41, 'rubbed'),
    'western':    Finish(3.14, (190,185,144), (165,151,114), 'field',  1.48, 1.25,-21, .30, 'chaff'),
    'mese':       Finish(3.24, (161,180,194), (203,205,193), 'tiles',  2.66, .53, -38, .51, 'shell'),
    'horn':       Finish(3.43, (140,165,166), (169,171,160), 'course', 1.37, 1.13, 69, .44, 'runoff'),
    'lykos':      Finish(3.49, (156,159,126), (164,143,114), 'earth',  1.38, 1.27, -5, .26, 'daub'),
    'stoudios':   Finish(3.68, (209,199,172), (182,151,129), 'bands',  1.78, .92,   7, .46, 'fired'),
    'marmara':    Finish(3.61, (196,202,204), (185,163,156), 'tiles',  1.85, .87, -12, .35, 'salt'),
    'firsthill':  Finish(3.67, (205,205,192), (174,183,183), 'ashlar', 1.86, .59,  -3, .61, 'pointed'),
    'mangana':    Finish(3.12, (160,178,142), (200,181,143), 'blocks', 2.22, .80, -73, .43, 'skim'),
    'acropolis':  Finish(3.84, (179,151,146), (198,179,151), 'spolia', 1.30, 1.05, 19, .31, 'spalls'),
    'east':       Finish(3.17, (207,166,154), (217,194,174), 'tiles',  2.43, .64,  34, .54, 'rose'),
}


def _fade(x):
    t = np.clip(x, 0., 1.)
    return t*t*(3.-2.*t)


def _mix(a, b, k):
    return a + (b-a)*k[..., None]


def _rgb(tone):
    return np.asarray(tone, dtype='f')


def _field(rng, n):
    y,x = (np.indices((n, n), dtype='f')+.5)/n

    phase = 0

    def grain(cols, rows=None):
        # Stagger lattice knots to keep the joins as sharp as the field.
        nonlocal phase
        phase += 1
        rows = rows or cols
        grid = rng.standard_normal((rows,cols), dtype='f')
        a = cv2.remap(grid, x*cols+(phase*.613)%1, y*rows+(phase*.359)%1,
                      cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)
        return (a-a.mean())/max(a.std(), .01)

    return x, y, grain


def _tool(rng, x, y, spec, fibres=False):
    """Continuous overlapping strokes cropped from a padded repeat."""
    m = spec.metres
    # Rasterize at a common scale so preview and final share stroke locations.
    scale = 1024 / m
    pad = int(.5*spec.drag*scale)+70
    full = 1024 + pad*2
    layer = np.full((full,full), 128, dtype='u1')
    t = np.linspace(-.5,.5,11, dtype='f')
    count = int((180 if fibres else 3.85 / (spec.drag**2*.39)) * m*m)
    for _ in range(count):
        a = rng.normal(spec.rake, 56 if fibres else 21) * np.pi/180.
        w = rng.uniform(.025,.115) if fibres else spec.drag*rng.uniform(.65,1.14)
        h = rng.uniform(.002,.005) if fibres else w*rng.uniform(.234,.54)
        arc = rng.uniform(-.45,.45) * w
        u = np.r_[t,t[::-1]]*w
        v = arc*(u/w)**2 + np.r_[.5-.42*t*t,-.5+.88*t*t]*h
        center = rng.uniform(0.,1024.,2) + pad
        p = np.stack((u*np.cos(a)-v*np.sin(a),u*np.sin(a)+v*np.cos(a)),axis=1)
        p = np.rint(center+p*scale).astype('i')
        value = int(rng.integers(58,240))
        # Strokes are short enough to cross at most one edge per axis.
        dx = 1024 if center[0]<512+pad else -1024
        dy = 1024 if center[1]<512+pad else -1024
        for sx in (0,dx) if abs(center[0]-512-pad)>512-pad else (0,):
            for sy in (0,dy) if abs(center[1]-512-pad)>512-pad else (0,):
                pts = p + np.array([sx,sy],dtype='i')
                cv2.fillPoly(layer,[pts],value,cv2.LINE_AA)
                if not fibres:
                    cv2.polylines(layer,[pts[:11]],False,218,2,cv2.LINE_AA)
    layer = cv2.GaussianBlur(layer,(5,5),.69 if fibres else 1.26)
    tile = (layer[pad:pad+1024,pad:pad+1024].astype('f')-128.)/96.
    return cv2.remap(tile,x*1024-.5,y*1024-.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)


def _masonry(rng, x, y, grain, spec):
    """Periodic bed joints and staggered, independently sized headers."""
    m = spec.metres
    # Each row is a dressed stone, rubble, or thin fired-clay course.
    patterns = {
        'blocks': 'S'*12, 'ashlar': 'S'*9, 'field': 'R'*15,
        'tiles': 'B'*30, 'bands': 'SSSSBBB'*3, 'course': 'RRSBB'*4,
        'spolia': 'RSRBBSSBRRBBRSRBBBRS'
    }
    if spec.wall == 'earth':
        fleck = grain(35,84)
        return _rgb((148,122,94)) + (fleck*8.)[...,None], .0015*fleck, np.zeros_like(x)
    ids = np.array(list(patterns[spec.wall]))
    count = len(ids)
    thick = np.where(ids=='B', .093, np.where(ids=='R', .203,.302))
    thick *= rng.uniform(.84,1.14,count)
    edges = np.r_[0.,np.cumsum(thick)] * (m/thick.sum())
    V = np.remainder(y*m+float(.53*edges[1]), m)
    row = np.clip(np.searchsorted(edges,V,side='right')-1,0,count-1)
    dv = np.minimum(V-edges[row],edges[row+1]-V).astype('f')
    widths = np.where(ids=='B',.355,np.where(ids=='R',.315,.56))
    width_count = np.rint(m/widths*rng.uniform(.84,1.16,count)).astype('i')
    step = (m / width_count).astype('f')
    U = np.remainder(x*m+rng.random(count,dtype='f')[row]*m,m)/step[row]
    col = U.astype('i') % width_count[row]
    du = (.5-np.abs(U-np.floor(U)-.5))*step[row]
    brick = ids[row]=='B'
    rubble = ids[row]=='R'
    corner = np.maximum(0., .048-du-dv)
    joint = np.minimum(du,dv)-corner*(.17+.63*rubble)
    gap = .005 if spec.wall=='ashlar' else .013
    core = _fade((joint-gap-.009*rubble) / (.014+.013*rubble)).astype('f')
    tiles = rng.standard_normal((count,width_count.max(),3),dtype='f')[row,col]
    tint = _rgb((164,157,141)) + tiles*_rgb((4,3,4)) + (tiles[:,:,0]*10.)[...,None]
    tint[brick] = _rgb((156,106,82)) + tiles[brick]*_rgb((8,5,4)) + tiles[brick,0,None]*7.
    stone = _mix(_rgb((174,164,147)),tint,core)
    relief = (core-1.)*.007+core*tiles[...,0]*.0016
    return stone, relief, 1.-core


def make(key, n):
    """Return sRGB, positive-down tangent normal, AO/roughness/metal, metres."""
    spec = FINISHES[key]
    token = blake2b(('domestic/render/'+key).encode(), digest_size=8).digest()
    seed = int.from_bytes(token, 'little')
    rng = np.random.default_rng(seed)
    x, y, grain = _field(rng,n)
    m = spec.metres
    grit = spec.grit
    # Float strokes roll over the hand-laid masonry. Edges are not levelled
    # to a mechanical line, and seams join across both axes of the repeat.
    shift = (.0018*grain(16) + .00091*grain(63) + .00058*grain(149))
    wx = x + shift*grit
    wy = y + (.0022*grain(10)+.00067*grain(74)+.00039*grain(163))*grit
    masonry, relief, joints = _masonry(rng, wx, wy, grain, spec)
    tool = _tool(rng, wx, wy, spec)
    cloud = .72*grain(4)+.48*grain(9)+.41*grain(18)+.24*grain(42)
    granules = .78*grain(94)+.59*grain(187)
    powder = grain(411)
    draw = .78*grain(63,5)+.52*grain(148,11)
    friable = .52*grain(11)+.58*grain(19)+.42*grain(32)+.31*grain(57)+.21*granules
    wear = friable + .28*cloud + .105*powder + .17*joints
    salt = np.zeros_like(x)
    chips = np.zeros_like(x)
    marks = np.zeros_like(x)
    float_pressure = np.clip(.21*cloud+.53*tool+.29*granules, -.84, .84)
    if spec.touch in ('daub','chaff'):
        marks = _tool(rng,wx,wy,spec,True)
        wear += .4*grain(8,29)
    elif spec.touch in ('salt','runoff'):
        drain = .54*draw+.42*grain(22,3)
        wear += drain*(.28 if spec.touch=='salt' else .54)
        salt = _fade((.44*drain-.43*cloud+.38*grain(37)+.13*powder-.49)*2.)
    elif spec.touch in ('shell','rose','fired'):
        # Shell lime and finely broken ceramic have different cross sections.
        chips = _fade((.62*grain(192)+.75*powder-1.41)*1.63)
        wear += .18*tool
        if spec.touch == 'shell':
            # Strokes of a hard float leave long, smoother bands.
            tool = .84*tool+.55*grain(12,74)
        elif spec.touch == 'rose':
            # A softer paste, with more diffuse inclusions.
            chips *= .47 + .38*float_pressure
    elif spec.touch=='pointed':
        wear += .66*joints
    elif spec.touch=='spalls':
        wear += .41*grain(9,42) + .33*joints
    elif spec.touch=='skim':
        veil = grain(35,7)
        wear += .38*veil
        tool = .65*tool + .63*veil
    else:
        tool = .64*tool + .48*grain(13,26)
        wear += .38*tool

    # Earlier coat follows the recess of the undercoat before flaking away.
    earlier = _fade((wear-spec.threshold+.93)*2.1)
    bare = _fade((wear-spec.threshold+.18)*2.9)
    pores = _fade((-powder-.46*granules-1.42)*1.29)
    # Interrupted shrinkage splits, kept below the scale of a building.
    seam = grain(12)+.41*grain(24)+shift*65.
    split = _fade(1.-abs(seam)/.128)*_fade((.64*cloud+.42*friable-.38)*2.9)
    split *= 1.-bare
    ghost = .21 if spec.touch=='pointed' else .074
    mineral = _mix(_rgb(spec.coat), _rgb(spec.older),earlier*.82)
    mineral = _mix(mineral,masonry,bare*.79)
    mineral = _mix(mineral,_rgb((222,222,208)),salt*.69)
    chip_tone = (238,228,204) if spec.touch=='shell' else (147,86,61)
    mineral = _mix(mineral,_rgb(chip_tone),chips*.82)
    # Vary grit after colouring so transitions and substrate share some dust.
    shade = (cloud*7.4 + granules*(3.+grit*2.) + powder*(4.+grit*2.3)
             + (1.7+1.55*grit)*draw + (7.1+2.*float_pressure)*tool - (pores*19.+split*31.)*grit
             + 46.*marks - 28.*ghost*joints - 9.*earlier*(1.-earlier))
    colour = np.clip(mineral+shade[...,None],26.,240.).astype('u1')

    # Height is in metres. Differentiating it in texel units preserves the
    # apparent relief across texture resolutions. Match finishes.norm.
    height = (.00125*cloud + .00147*tool + .00050*granules + .00035*powder
              + .0017*marks - .0013*pores - .0019*split)*grit
    height += (ghost+(1.-ghost)*bare)*relief - .003*earlier - .0047*bare
    height += .00089*salt + .00075*chips
    dx = np.roll(height,1,1)-np.roll(height,-1,1)
    dy = np.roll(height,1,0)-np.roll(height,-1,0)
    normal = np.stack((dx,dy,np.full_like(height,2.*m/n)),axis=2)
    normal *= (127.5/np.sqrt((normal*normal).sum(axis=2)))[...,None]
    normal = np.clip(normal+127.5,0,255).astype('u1')
    # Four-neighbour concavity darkens pockets only. No sun direction baked in.
    concave = sum(np.roll(height,i,j)-height for i in (-1,1) for j in (0,1))
    ao = 251.-np.clip(concave*3050.,0.,49.)-20.*pores-12.*joints*bare
    rough = 171.+38.*grit+7.*powder+5.*cloud-18.*tool+14.*bare+9.*salt-19.*chips
    if spec.touch in ('rubbed','shell'):
        rough -= 22.*np.maximum(float_pressure, 0.)*(1.-earlier)
    arm = np.stack((ao,np.clip(rough,128.,249.),np.zeros_like(x)),axis=2).astype('u1')
    return colour,normal,arm,(m,m)
