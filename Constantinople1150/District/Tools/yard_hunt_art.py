"""Bronze Yard hunt graphics. Each portrait is a crop of an Unreal take."""
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from yard_cards import BRASS, FRAME, PAPER, SAND
from yard_armory_art import put, rhomb

W, H = FRAME
ARCH = 372, 482
NARROW = 240, 414
MINT = (176, 213, 205, 255)
UMBER = (157, 112, 62, 255)
INK = (5, 19, 23, 255)
GILT = (255, 223, 161, 255)
ENAMEL = {
    'fire': ('#dd6949', '#ffc07d'),
    'shock': ('#ab76cc', '#ebccff'),
    'pierce': ('#23a397', '#95f6cf'),
    'frost': ('#507bd6', '#b7e7ff'),
    'crush': ('#c78222', '#ffdf76'),
    'cut': ('#c44567', '#ffabc1')
}
CREDIT = '@hugosantanna   ×   @maulmota'


@lru_cache(18)
def seal(counter, size):
    """Enamel inlays keyed to the opponent's elemental or physical weakness."""
    scale = 4
    side = size * scale
    c = side/2
    a = side/128
    disk = Image.new('RGBA', (side, side))
    draw = ImageDraw.Draw(disk)
    mid, bright = ENAMEL[counter]

    def pt(x, y):
        return round(c+a*x), round(c+y*a)

    def ring(x, y, r, fill, rim=None, weight=1):
        draw.ellipse([pt(x-r, y-r), pt(x+r, y+r)], fill, rim, max(1, round(weight*a)))

    def line(points, color, weight):
        draw.line([pt(x, y) for x, y in points], color, round(weight*a), 'curve')

    def poly(points, color):
        draw.polygon([pt(x, y) for x, y in points], color)

    ring(0, 0, 63, INK, UMBER, 2.5)
    ring(0, 0, 60, '#15292b', BRASS, 1.5)
    ring(0, 0, 50, '#0c2027', UMBER, 1.3)
    ring(0, 0, 47, '#0c2027', '#36585b', 1)
    for i in range(32):
        t = i*pi/16
        x, y = cos(t), sin(t)
        if i % 8:
            ring(x*55, y*55, 1.35 if i % 2 else 1.7, UMBER if i % 2 else BRASS)
        else:
            rhomb(draw, *pt(x*55, y*55), a*4, GILT)
    if counter == 'fire':
        poly([(-26, 10), (-23, -4), (-13, -14), (-12, -2), (-4, -18), (-4, -38),
              (11, -25), (17, -9), (22, -15), (27, 5), (23, 19), (10, 33),
              (0, 37), (-15, 30), (-23, 22)], mid)
        poly([(-16, 17), (-12, 4), (-7, 7), (5, -19), (8, -1), (18, 9), (14, 24),
              (0, 37), (-11, 28)], bright)
        poly([(-6, 25), (-1, 12), (6, 20), (3, 33), (0, 37)], PAPER)
        rhomb(draw, *pt(-17, -25), a*3.4, GILT)
    elif counter == 'shock':
        poly([(-29, 12), (-4, -35), (24, -35), (4, -8), (30, -8),
              (-19, 39), (-3, 12)], mid)
        poly([(-29, 12), (24, -35), (4, -8), (-13, 6)], bright)
        poly([(-19, 39), (6, 3), (30, -8)], PAPER)
        for t in (-1, 1):
            rhomb(draw, *pt(24*t, 21*t), a*4.2, GILT)
    elif counter == 'pierce':
        line([(-27, 27), (12, -12)], UMBER, 7)
        line([(-29, 24), (10, -15)], GILT, 2.3)
        poly([(29, -29), (13, 11), (1, -1), (-11, -13)], mid)
        poly([(29, -29), (1, -1), (-11, -13)], bright)
        poly([(29, -29), (6, -6), (3, -11)], PAPER)
        line([(-9, -6), (6, 9)], BRASS, 4)
        for t in (15, 23):
            poly([(-t, t-4), (-t, t-14), (-t-8, t-6), (-t-8, t+4)], bright)
            poly([(4-t, t), (14-t, t), (6-t, t+8), (-4-t, t+8)], mid)
    elif counter == 'frost':
        for i in range(6):
            t = i*pi/3
            x, y = sin(t), cos(t)

            def point(r, offset=0):
                return x*r-y*offset, y*r+x*offset

            poly([point(3), point(27, -4), point(41), point(27, 4)], mid)
            poly([point(3), point(27, -4), point(41)], bright)
            for sign in (-1, 1):
                line([point(29, sign*11), point(17)], bright, 2.6)
        rhomb(draw, *pt(0, 0), 8*a, PAPER)
    elif counter == 'crush':
        # Fanned flanges, central spine and a wrapped grip.
        line([(0, 4), (0, 34)], UMBER, 10)
        line([(-3, 5), (-3, 35)], GILT, 2)
        for y in range(11, 33, 6):
            line([(-5, y+3), (5, y)], BRASS, 2.5)
        ring(0, 35, 6.5, mid, bright, 2)
        for s in (-1, 1):
            poly([(s*6, -31), (s*22, -28), (s*28, -11), (s*13, 3), (s*6, 1)], mid)
            poly([(s*6, -31), (s*22, -28), (s*13, -19), (s*13, 3)], bright)
            line([(s*6, -30), (s*10, -11), (s*6, 1)], INK, 2)
            rhomb(draw, *pt(32*s, 11), 3*a, GILT)
        poly([(0, -42), (8, -13), (4, 3), (-4, 3), (-8, -13)], bright)
        poly([(0, -42), (8, -13), (4, 3), (0, 3)], mid)
        line([(-10, 5), (10, 5)], GILT, 5)
    elif counter == 'cut':
        # A broad double edge with a brass crossguard and an arcing cut.
        poly([(-27, -31), (-3, -28), (22, -15), (34, 3), (36, 19),
              (26, 2), (14, -11), (-3, -24)], mid)
        poly([(-29, -30), (-7, -16), (17, 8), (6, 20), (-18, -5)], mid)
        poly([(-29, -30), (-7, -16), (17, 8), (12, 14)], bright)
        line([(-20, -19), (4, 6)], PAPER, 2.5)
        line([(14, 14), (26, 27)], BRASS, 6)
        ring(27, 28, 5, GILT)
        line([(-3, 25), (10, 16), (22, 2)], GILT, 5.5)
        rhomb(draw, *pt(13, 13), 6*a, bright)
        rhomb(draw, *pt(-29, 9), 4*a, GILT)
    return disk.resize((size, size), Image.Resampling.LANCZOS)


@lru_cache(1)
def ground():
    """Produce a restrained patina only under the titles, never over the fight."""
    y, x = np.ogrid[-1:1:H*1j, -1:1:W*1j]
    light = np.maximum(0., 1.-.7*x*x-.57*(y+.24)**2).astype('float32')
    rng = np.random.default_rng(1150)
    light += rng.normal(0, .044, light.shape).astype('float32')
    rgb = np.stack([6+8*light, 15+26*light, 19+26*light], axis=2)
    panel = Image.fromarray(rgb.clip(0, 255).astype('uint8'), 'RGB').convert('RGBA')
    d = ImageDraw.Draw(panel)
    for top in (43, H-43):
        edge = (100, 81, 55, 255)
        d.line((80, top, W-80, top), edge)
        for x in (63, 76, W-76, W-63):
            rhomb(d, x, top, 5 if x in (63, W-63) else 2, BRASS)
    return panel


def portrait(frame, crop, weak, compact=False):
    """Frame a single source image in a round-headed, brass-trimmed arch."""
    x, y, width = crop
    w, h = NARROW if compact else ARCH
    height = round(width*h/w)
    left, top = x-width//2, y-height//2
    if (width < 160 or min(left, top) < 0
            or left+width > frame.width or top+height > frame.height):
        raise ValueError(f'Portrait {x}, {y}, {width} crosses the captured plate')
    plate = frame.crop((left, top, left+width, top+height)).convert('RGBA')
    plate = plate.resize((w, h), Image.Resampling.LANCZOS)
    scale = 4
    r = w//2
    mask = Image.new('L', (scale*w, scale*h))
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, w*scale-1, w*scale-1), 255)
    draw.rectangle((0, r*scale, w*scale, h*scale), 255)
    plate.putalpha(mask.resize((w, h), Image.Resampling.LANCZOS))

    margin = 22
    box = w+2*margin, h+margin+60
    layer = Image.new('RGBA', box)
    layer.alpha_composite(plate, (margin, margin))
    ring = Image.new('RGBA', (box[0]*scale, box[1]*scale))
    d = ImageDraw.Draw(ring)
    x, y = (r+margin)*scale, (r+margin)*scale
    floor = (h+margin)*scale
    for delta, ink, thickness in ((-1, GILT, 2), (6, UMBER, 1.75), (14, UMBER, 1)):
        reach = (r+delta)*scale
        weight = round(thickness*scale)
        d.arc((x-reach, y-reach, x+reach, y+reach), 180, 360, ink, weight)
        for side in (-1, 1):
            u = x+side*reach
            d.line((u, y, u, floor), ink, weight)
            d.line((u-side*5*scale, y, u+side*4*scale, y), GILT, 5*scale)
        d.line((x-reach, floor, x+reach, floor), ink, 2*scale)
    for j in range(1, 28):
        angle = pi*j/28
        dist = scale*(r+10)
        rhomb(d, x+dist*cos(angle), y-dist*sin(angle), (6 if j == 14 else 2.5)*scale, BRASS)
    layer.alpha_composite(ring.resize(box, Image.Resampling.LANCZOS))
    layer.alpha_composite(seal(weak, 106), (margin+r-53, margin+h-52))
    return layer


def card(lang, end, counters=('fire', 'shock', 'pierce', 'frost')):
    """Opening inscription and controls on the final page."""
    pt = lang == 'pt'
    base = ground().copy()
    d = ImageDraw.Draw(base)
    center = W//2

    def title(text, y, size):
        put(d, center, y, text, size, PAPER, 570, True, 'm', limit=1640)

    def caps(text, y, size=27, color=BRASS):
        put(d, center, y, text, size, color, 630, align='m', tracking=5, limit=1640)

    def bar(y, span, gap, color=UMBER):
        for side in (-1, 1):
            d.line((center+side*span, y, center+side*gap, y), color, 2)
            rhomb(d, center+side*(gap-12), y, 5, BRASS)

    if not end:
        caps('CONSTANTINOPLA 1150' if pt else 'CONSTANTINOPLE 1150', 716, 32)
        bar(706, 504, 251)
        title('A Caçada' if pt else 'The Hunt', 865, 144)
        caps('PÁTIO DE BRONZE' if pt else 'THE BRONZE YARD', 956, 26, MINT)
        return base

    for i, counter in enumerate(counters):
        x = center+(i-(len(counters)-1)/2)*170
        if i:
            d.line((x-113, 211, x-57, 211), UMBER, 2)
            rhomb(d, x-85, 211, 5, GILT)
        base.alpha_composite(seal(counter, 112), (int(x-56), 155))
    caps('CONSTANTINOPLA 1150' if pt else 'CONSTANTINOPLE 1150', 365, 31)
    title('Pátio de Bronze' if pt else 'The Bronze Yard', 498, 123)
    bar(554, 525, 28)
    rhomb(d, center, 554, 8, BRASS)
    hints = [('B', 'Pátio' if pt else 'Yard'), ('4', 'Treino' if pt else 'Training'),
             ('H', 'Caçada' if pt else 'Hunt'), ('[  ]', 'Alvo' if pt else 'Target'),
             ('F', 'Lutar' if pt else 'Fight')]
    for i, (key, label) in enumerate(hints):
        x = center+(i-2)*239
        if i:
            d.line((x-144, 645, x-95, 645), UMBER, 2)
            d.line(((x-107, 637), (x-95, 645), (x-107, 653)), BRASS, 2)
        d.rounded_rectangle((x-41, 610, x+41, 678), 9, INK, UMBER, 2)
        put(d, x, 656, key, 39, GILT, 650, align='m')
        put(d, x, 729, label, 34, PAPER, 510, align='m')
    put(d, center, 866, CREDIT, 44, PAPER, 560, align='m')
    caps('UNREAL ENGINE   ·   EM DESENVOLVIMENTO' if pt else
         'UNREAL ENGINE   ·   DEVELOPMENT BUILD', 932, 24, MINT)
    return base


def lower(index, entry):
    """A side-weighted fade leaves the upper field and far combatant clear."""
    w, h = 1220, 350
    y, x = np.ogrid[:h, :w]
    across = np.interp(x, (0, 420, 640, 980, w), (1, 1, .96, .38, 0))
    down = np.interp(y, (0, 50, 108, 169, 301, h), (0, 26, 138, 216, 235, 238))
    shade = Image.new('RGBA', (w, h), INK)
    shade.putalpha(Image.fromarray((down*across).astype('uint8'), 'L'))
    lettering = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(lettering)
    left = 218
    put(d, left, 143, ['I', 'II', 'III', 'IV', 'V', 'VI'][index], 30, GILT, 700, True)
    d.line((left+53, 135, left+104, 135), UMBER, 2)
    rhomb(d, left+110, 135, 4, BRASS)
    put(d, left+129, 143, entry['kind'].upper(), 25, BRASS, 650, tracking=4)
    put(d, left-3, 222, entry['name'], 76, PAPER, 620, True, limit=760)
    put(d, left, 281, entry['hint'], 35, SAND, 530, limit=762)
    shadow = Image.new('RGBA', shade.size, (1, 6, 8, 255))
    shadow.putalpha(lettering.getchannel('A').filter(ImageFilter.GaussianBlur(3)))
    shade.alpha_composite(shadow, (0, 3))
    shade.alpha_composite(lettering)
    shade.alpha_composite(seal(entry['weak'], 123), (72, 145))
    return shade
