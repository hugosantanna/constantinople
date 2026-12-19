"""Original brass chapter ornaments and plates for the Bronze Yard armory."""
from functools import lru_cache
from math import sin, cos, pi

import numpy as np
from PIL import Image, ImageDraw

from yard_cards import face, PAPER, BRASS, PINE, SAND, gradient
from yard_strikes import WEAPONS, FPS

W, H = 1920, 1080
TEAL = (125, 225, 208, 255)
PALE = (202, 234, 227, 255)
EDGE = (146, 119, 74, 255)
RIM = (25, 56, 60, 255)
DARK = (5, 21, 25, 255)
STEEL = (139, 195, 199, 255)
COPPER = (190, 117, 67, 255)
DUSK = (9, 29, 32, 255)


def put(draw, x, y, s, size, color=PAPER, weight=600, serif=False, align='l', limit=1900, tracking=0):
    font = face(size, weight, serif)
    length = draw.textlength(s, font=font)+tracking*max(0, len(s)-1)
    if length > limit:
        raise ValueError(f'{s!r} takes {length:.1f} of {limit}px')
    x -= {'l': 0, 'm': .5, 'r': 1}[align]*length
    if x < 0 or x+length > W+1:
        raise ValueError(f'{s} goes offscreen at {x}')
    if tracking:
        for c in s:
            draw.text((round(x), y), c, font=font, fill=color, anchor='ls')
            x += draw.textlength(c, font=font)+tracking
    else:
        draw.text((round(x), y), s, font=font, fill=color, anchor='ls')


def rhomb(d, x, y, r, ink):
    d.polygon([(x-r, y), (x, y-r), (x+r, y), (x, y+r)], ink)


@lru_cache(35)
def medal(tag, n):
    """Cut silhouettes in the same material language as the kit and yard inventory."""
    z = 4
    s = Image.new('RGBA', (n*z, n*z))
    d = ImageDraw.Draw(s)
    a = n*z/144
    m = n*z/2

    def p(x, y):
        return (round(m+a*x), round(m+a*y))

    def line(points, ink, width=1):
        d.line([p(*xy) for xy in points], ink, max(1, round(width*a)), joint='curve')

    def poly(points, ink):
        d.polygon([p(*xy) for xy in points], ink)

    def ring(x, y, r, fill=None, edge=None, width=1):
        d.ellipse([p(x-r, y-r), p(x+r, y+r)], fill=fill, outline=edge, width=max(1, round(width*a)))

    ring(0, 0, 71, DARK, EDGE, 1.5)
    ring(0, 0, 68, DUSK, BRASS, 1.1)
    ring(0, 0, 60, RIM, EDGE, .7)
    ring(0, 0, 57, (12, 40, 44, 255))
    for i in range(32):
        t = i*2*pi/32
        ring(64*cos(t), 64*sin(t), 1.8 if i%4 == 0 else .65, BRASS if i%4 == 0 else EDGE)

    def shine(x, y, r, ink):
        poly([(x-r, y), (x-1, y-1), (x, y-r*1.6), (x+1, y-1), (x+r, y), (x+1, y+1), (x, y+r*1.6), (x-1, y+1)], ink)

    def stem(lo, hi, w=6):
        line([(0, lo), (0, hi)], COPPER, w)
        line([(-w/4, lo), (-w/4, hi)], BRASS, 1.5)
        for y in (lo+3, lo+7, hi-7, hi-3):
            line([(-w*.78, y), (w*.78, y)], BRASS, 2)

    def limb(side, short=False):
        pts = [(1, -2), (5, -12), (16, -25), (16, -36), (11, -43), (13, -49)] if short else [(0, -1), (2, -11), (8, -26), (18, -38), (29, -43)]
        pts = [(x-7, y*side) for x, y in pts]
        line(pts, COPPER, 5)
        line([(x-1, y) for x, y in pts], BRASS, 2)
        return pts[-1]

    if tag in ('sword', 'longsword', 'emberblade'):
        long = tag == 'longsword'
        fire = tag == 'emberblade'
        y = 12 if long else 20
        w = 5 if long else 6
        stem(y, 48, 7)
        ring(0, 46, 4.5, BRASS)
        poly([(-w, y), (w, y), (w-1, -30), (0, -52), (-w+1, -30)], PAPER)
        poly([(0, y), (w, y), (w-1, -30), (0, -52)], (255, 136, 61, 255) if fire else STEEL)
        line([(0, y-1), (0, -33)], EDGE, 1.5)
        g = 21 if long else 16
        line([(-g, y+4), (-g+2, y), (0, y-1), (g-2, y), (g, y+4)], BRASS, 4)
        ring(0, y, 5, BRASS)
        ring(0, y, 2.5, (236, 96, 43, 255) if fire else RIM)
        if fire:
            for u in (-1, 1):
                poly([(u*10, 9), (u*16, -8), (u*14, -17), (u*20, -28), (u*18, -12), (u*21, -7), (u*17, 4)], (243, 118, 62, 255))
                shine(22*u, 3, 3, BRASS)
    elif tag in ('staff', 'froststaff', 'mace', 'axe', 'spear'):
        stem(-48 if tag == 'staff' else -32, 49, 8)
        if tag == 'spear':
            poly([(-4, -13), (-10, -23), (0, -53), (10, -23), (4, -13)], PAPER)
            poly([(0, -53), (10, -23), (4, -13), (0, -13)], STEEL)
            line([(0, -46), (0, -13)], EDGE, 1.5)
            line([(-6, -12), (6, -12)], BRASS, 3.5)
        elif tag == 'mace':
            for side in (1, -1):
                poly([(side*3, -41), (side*10, -43), (side*17, -33), (side*15, -20), (side*4, -8)], STEEL)
                line([(side*10, -42), (side*17, -33), (side*15, -20), (side*4, -8)], PAPER, 2)
            poly([(0, -51), (-5, -36), (0, -9), (5, -36)], PAPER)
            line([(-7, -9), (7, -9)], BRASS, 3)
        elif tag == 'axe':
            poly([(-31, -41), (-8, -34), (12, -34), (12, -21), (-6, -21), (-19, -14), (-29, 0), (-36, -18)], STEEL)
            poly([(-31, -41), (-28, -39), (-30, -18), (-26, -5), (-29, 0), (-36, -18)], PAPER)
            line([(-30, -36), (-9, -30), (10, -30)], PAPER, 2)
            ring(0, -27, 7, BRASS)
            ring(0, -27, 4, COPPER)
        elif tag == 'froststaff':
            poly([(0, -52), (-10, -31), (0, -15), (10, -31)], TEAL)
            poly([(0, -52), (-10, -31), (0, -15)], PAPER)
            line([(-16, -35), (-12, -21), (0, -14), (12, -21), (16, -35)], BRASS, 3)
            shine(-22, -16, 6, TEAL)
            shine(20, -35, 4, TEAL)
        else:
            for y in (-33, -29, 22, 26):
                line([(-5, y), (5, y)], PAPER, 2)
            for y in range(-13, 10, 5):
                line([(-4, y), (4, y-4)], EDGE, 2)
    elif tag in ('bow', 'longbow'):
        short = tag == 'bow'
        a1, a2 = (limb(s, short) for s in (1, -1))
        line([a1, (29, 0), a2], SAND, 1.5)
        line([(-35, 0), (35, 0)], BRASS, 2)
        poly([(-43, 0), (-31, -5), (-33, 0), (-31, 5)], PAPER)
        for y in (-5, 5):
            line([(23, 0), (34, y)], STEEL, 2)
    elif tag == 'crossbow':
        stem(-41, 47, 10)
        line([(-45, -7), (-30, -20), (-13, -25), (13, -25), (30, -20), (45, -7)], PAPER, 5)
        line([(-45, -7), (0, 16), (45, -7)], STEEL, 1.8)
        line([(0, 15), (0, -43)], DARK, 3)
        poly([(0, -51), (-6, -39), (6, -39)], BRASS)
        ring(0, 17, 5, BRASS)
        ring(0, 17, 2, EDGE)
    else:
        raise ValueError(f"Missing armory icon for {tag}")
    # The inlaid weapons follow the slight cant of the game's inventory marks.
    return s.rotate(-28 if tag not in ('bow', 'longbow', 'crossbow') else -16, resample=Image.Resampling.BICUBIC).resize((n, n), Image.Resampling.LANCZOS)

TIPS = {
    'sword': ('Chain three cuts for a stronger finish.', 'O terceiro corte em sequência é mais forte.'),
    'axe': ('Drain extra stamina from a raised guard.', 'Esgote o vigor de quem se defende.'),
    'longsword': ('Use two hands to reach past a short blade.', 'Alcance mais longe com as duas mãos.'),
    'mace': ('Punch through mail at close range.', 'De perto, vença a cota de malha.'),
    'staff': ('Spend less stamina when blocking.', 'Bloqueie com menos vigor.'),
    'spear': ('Keep your distance for a full-force thrust.', 'Mantenha distância para golpear com força.'),
    'bow': ('Reach full draw sooner than a longbow.', 'Arme mais rápido que com o arco longo.'),
    'longbow': ('Trade draw speed for a faster arrow.', 'Puxe por mais tempo. A flecha voa mais rápido.'),
    'crossbow': ('Fire at once. Leave room to reload.', 'Dispare já. Afaste-se para recarregar.'),
    'emberblade': ('Spend 8 mana to set a target alight.', 'Gaste 8 de mana para incendiar o alvo.'),
    'froststaff': ('Spend 9 mana to chill a target.', 'Gaste 9 de mana para gelar o alvo.'),
}


@lru_cache(1)
def veil():
    layer = Image.new('RGBA', (W, H))
    layer.alpha_composite(gradient(188, 249, False), (0, 0))
    # Shade the lower inscription over bright marble without dimming the fighters.
    matte = Image.new('RGBA', (W, 350), PINE)
    falloff = Image.new('L', (1, 350))
    falloff.putdata(np.interp(np.arange(350), [0, 56, 115, 165, 245, 349],
                              [0, 22, 117, 210, 237, 251]).round().astype('uint8').tolist())
    matte.putalpha(falloff.resize(matte.size))
    layer.alpha_composite(matte, (0, 730))
    return layer


def plate(c, index, slow, lang):
    pt = lang == 'pt'
    layer = veil().copy()
    d = ImageDraw.Draw(layer)

    def number(value, decimals):
        out = f'{value:.{decimals}f}'
        return out.replace('.', ',') if pt else out

    put(d, 78, 80, f'{index+1:02}', 44, BRASS, 650)
    put(d, 132, 80, f'/  {len(WEAPONS)}', 31, SAND, 500)
    d.line((226, 50, 226, 84), EDGE, 2)
    put(d, 255, 78, 'PÁTIO DE BRONZE' if pt else 'THE BRONZE YARD', 27, PAPER, 660, tracking=3)
    put(d, 1490, 79, 'DISTÂNCIA INICIAL' if pt else 'STARTING GAP', 26, BRASS, 660, align='r', tracking=2)
    put(d, 1510, 80, number(c['start_cm']/100, 2)+' m', 34, PAPER, 640, limit=124)
    d.line((1640, 50, 1640, 84), EDGE, 2)
    pace = ('0,5×  REPLAY' if slow else '1×  NORMAL') if pt else ('0.5×  REPLAY' if slow else '1×  SPEED')
    put(d, 1845, 80, pace, 29, TEAL if slow else PAPER, 650, align='r', tracking=1, limit=190)
    for k in range(len(WEAPONS)):
        x = 76+161*k
        d.line((x, 854, x+149, 854), BRASS if k == index else EDGE, 4 if k == index else 2)
        if k == index:
            rhomb(d, x+75, 854, 7, BRASS)
    layer.alpha_composite(medal(c['id'], 144), (72, 886))
    put(d, 249, 950, c['name'], 73, PAPER, 600, True, limit=735)
    put(d, 251, 1008, TIPS[c['id']][pt], 35, PALE, 540, limit=740)
    labels = ('DANO FÍSICO', '1º ACERTO', 'ATÉ ACERTAR') if pt else ('BASE PHYSICAL', 'FIRST HIT', 'TIME TO HIT')
    values = (str(c['base']), number(c['first_hp'], 1), number(c['delay']/FPS, 2)+' s')
    units = ('base', 'vida perdida', 'quadros') if pt else ('damage', 'HP lost', 'frames')
    for j, (label, value, unit) in enumerate(zip(labels, values, units)):
        x = 1012+279*j
        d.line((x, 899, x, 1019), EDGE, 2)
        put(d, x+139, 914, label, 26, BRASS, 670, align='m', tracking=1, limit=253)
        put(d, x+139, 978, value, 63, TEAL if j == 1 else PAPER, 620, align='m', limit=253)
        detail = f"{c['delay']} {unit}" if j == 2 else unit
        put(d, x+139, 1016, detail, 29, PALE, 500, align='m', limit=253)
    return layer


@lru_cache(1)
def silk():
    # Fine deterministic grain and an understated engraved radial weave.
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    x -= 960
    y -= 500
    g = np.exp(-((x/850)**2+(y/515)**2))
    woven = (np.cos((x+y)*.19)+np.cos((x-y)*.19))*.42
    grain = np.random.default_rng(1150).normal(0, 1.3, (H, W)).astype(np.float32)
    img = np.stack([7+10*g+grain+woven, 21+36*g+grain+2*woven, 25+35*g+grain+2*woven], axis=2)
    return Image.fromarray(img.clip(0, 255).astype('uint8')).convert('RGBA')


def bookend(hp, end, lang):
    pt = lang == 'pt'
    m = silk().copy()
    d = ImageDraw.Draw(m)
    ear = (89, 86, 62, 255)
    for side in (-1, 1):
        x = 960+side*880
        d.line((x, 114, x, 966), ear, 1)
        for t in (-1, 1):
            y = 540+426*t
            d.line((x, y, x-side*832, y), ear, 1)
            rhomb(d, x, y, 6, BRASS)
            d.line((x-side*31, y, x, y-t*31), EDGE, 2)
            d.line((x-side*50, y, x, y-t*50), ear, 1)
    for y in (114, 966):
        rhomb(d, 960, y, 14, BRASS)
        rhomb(d, 960, y, 11, DUSK)
        rhomb(d, 960, y, 6, TEAL)
        for x in (929, 991):
            rhomb(d, x, y, 4, BRASS)

    def center(y, s, size, ink=PAPER, weight=600, serif=False, tracking=0):
        put(d, 960, y, s, size, ink, weight, serif, 'm', 1650, tracking)

    center(235, 'CONSTANTINOPLA 1150' if pt else 'CONSTANTINOPLE 1150', 36, BRASS, 620, False, 6)
    name = ('Pátio de Bronze' if end else 'O Arsenal') if pt else ('The Bronze Yard' if end else 'The Armory')
    center(421, name, 150, PAPER, 560, True)
    for i, key in enumerate(WEAPONS):
        x = 960+142*(i-5)
        m.alpha_composite(medal(key, 114), (x-57, 509))
        if i+1 < len(WEAPONS):
            rhomb(d, x+71, 566, 3, BRASS)
    if end:
        center(771, '@hugosantanna     ×     @maulmota', 56, PAPER, 580)
        label = 'EM DESENVOLVIMENTO' if pt else 'DEVELOPMENT FOOTAGE'
        center(853, 'UNREAL ENGINE    /    '+label, 27, TEAL, 620, False, 4)
    else:
        line = f'O alvo volta a {hp:g} de vida a cada teste.' if pt else f'The practice target resets to {hp:g} HP.'
        timing = 'O tempo inclui a puxada e o voo da flecha.' if pt else 'Time to hit includes draw and flight.'
        center(762, line, 49, PAPER, 540)
        center(836, timing, 37, PALE, 480)
    return m.convert('RGB')
