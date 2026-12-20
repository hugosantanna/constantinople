"""Original working surfaces for the cells and trapeza of St George.

Metres, U right, V down. No historic pattern is attributed to this site.
See Docs/StGeorge.md for evidence and material choices.
"""
from math import tau
import sys

import cv2
import numpy as np

from house_craft import fade, finish, fract, line, mix, rgb, shade
import stonework as sw

REPEAT = {'FG_Serge': (.58, .58), 'FG_Rush': (1.08, 1.08),
          'FG_Braid': (1.44, .24), 'FG_Quarry': (2.4, 2.4)}


def make(key, n):
    """Seamless sRGB, DirectX normal and linear occlusion/roughness/metal."""
    rng = np.random.default_rng(sw.seedfor('Quarter of the brothers / '+key))
    t = (np.arange(n, dtype='f')+.5)/n
    u, v = np.meshgrid(t, t)
    extent = REPEAT[key]

    def noise(a, b=None):
        b = b or a
        grid = rng.standard_normal((b, a), dtype='f')
        return cv2.remap(grid, a*u-.367, b*v+.17, cv2.INTER_CUBIC,
                         borderMode=cv2.BORDER_WRAP)

    age, grain = noise(7, 6), noise(257)
    if key == 'FG_Serge':
        # Paired warp and weft pass over two and under two. Unbleached
        # ground tinted by the loom, with a narrow, uneven stripe at intervals.
        x = u*128+.053*noise(31, 11)+.033*age
        y = v*120+.068*noise(8, 32)-.024*grain
        a, b = np.cos(tau*x), np.cos(tau*y)
        twill = np.cos(tau*(np.rint(x)-np.rint(y)+.5)*.25)
        rib = (a+b)*.32+.59*twill*(a-b)
        speck = noise(511)
        pad = noise(65, 6)+noise(8, 56)
        stripe = line(fract(y/60)-.5, .033, .018)
        colour = shade(rgb((204, 185, 149)),
                       4*age+5*pad+6*grain+9*speck+18*rib-46*stripe)
        height = .00022*rib+.000068*pad+.000043*grain+.000025*speck
        return finish(colour, height, .84+.034*age, 13*(1-rib), extent)

    if key == 'FG_Rush':
        # A bundle of sedge rises over one transverse cord at a time.
        x = u*68+.066*noise(24, 8)+.019*age
        y = v*20+.037*noise(4, 16)
        rib = (.5+.5*np.cos(tau*x))**.59
        cord = line(fract(y)-.5, .087, .056)
        over = .5+.5*np.sin(np.pi*(np.rint(x)+np.floor(y)+.5))
        twist = np.sin(tau*(u*193+v*100))
        reed = noise(68, 3)
        body = shade(rgb((175, 140, 88)), 13*reed+6*age+9*grain+9*noise(337, 5)+28*rib)
        stitch = cord*(.19+.81*over)
        colour = mix(body, shade(rgb((103, 76, 47)), 9*grain+18*twist), stitch)
        height = .0022*rib+.0017*stitch+.00018*reed+.000068*grain+.00016*twist*stitch
        return finish(colour, height, .78+.058*grain, 35*(1-rib)+13*stitch, extent)

    if key == 'FG_Braid':
        # Two painted strands, alternating which one crosses above, on a
        # shallow wash of lime. Only surface loss and plaster have real depth.
        s = u*6+.008*age+.004*noise(43)
        y = v-.5+.012*noise(11, 4)+.003*grain
        band = .186*np.sin(tau*s)
        x = np.cos(tau*s)
        abrasion = noise(135, 19)
        wear = fade((.97+.31*age+.17*grain-.33*abrasion)*1.34)
        colour = shade(rgb((205, 191, 156)), 7*age+6*grain)
        for sign, dye in ((-1, (61, 105, 103)), (1, (152, 66, 40))):
            d, back = y-sign*band, y+sign*band
            mask = 1.-line(back, .083, .016)*fade(.5-8*sign*x)
            paint = line(d, .05, .009)*mask
            colour = mix(colour, rgb(dye), paint*wear)
            trace = line(abs(d)-.069, .007, .005)*mask
            colour = mix(colour, rgb((89, 61, 44)), trace*wear)
        border = line(abs(y)-.35, .016, .011)+line(abs(y)-.41, .009, .009)
        colour = mix(colour, rgb((128, 71, 42)), border*wear)
        diamond = abs(fract(s*2)-.5)+abs(y)*5.5
        colour = mix(colour, rgb((175, 128, 51)), fade((.23-diamond)*27)*wear)
        height = .00045*age+.00015*grain-.00091*(1.-wear)
        return finish(shade(colour, 6*grain+4*abrasion), height, .83+.03*grain,
                      18*(1.-wear), extent)

    if key != 'FG_Quarry':
        raise KeyError(key)
    # Swept, uneven square pavers. Fire clouding and drag marks vary per tile.
    a = fract(u+.0011*noise(17)+.00043*grain)*8
    b = fract(v+.0013*noise(12)+.00051*noise(142))*8
    tile = b.astype('i')*8+a.astype('i')
    tint = rng.standard_normal(64, dtype='f')[tile]
    q = np.minimum(.5-abs(fract(a)-.5), .5-abs(fract(b)-.5))
    q += .004*grain+.003*noise(80)
    clay = fade((q-.012)*52.)
    polish = fade((q-.02)*10.)
    body = shade(rgb((161, 110, 82)), 13*tint+6*age+6*noise(42)+7*grain)
    colour = mix(shade(rgb((122, 111, 95)), 15*grain), body, clay)
    height = (.0049*clay+.00057*polish+.00022*grain+.00026*age+
              .00073*clay*tint+.00013*noise(187, 33))
    return finish(colour, height, .82-.15*polish+.061*grain, 43*(1.-clay), extent)


def register(world):
    from district_surfaces import material
    for name in REPEAT:
        material(sys.modules[__name__], name, name, 1024)
        world['materials'][name] = sw.surfaces[name]
