"""Original lettering and bronze mounts for two photographs from the native fights."""
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from yard_armory_art import put, rhomb
from yard_hunt_art import BRASS, FRAME, GILT, PAPER, seal

W, H = FRAME
WINDOW = 422, 601
WINE = (31, 15, 17, 255)
RUST = (155, 94, 52, 255)
PALE = (235, 211, 180, 255)


def names(lang):
    return (('A Última Travessia', 'Constantinopla 1150') if lang == 'pt' else
            ('The Last Crossing', 'Constantinople 1150'))


def choose(main):
    """Prefer the raised crown or the open mane during a visible attack."""
    def score(row):
        move = {'heavy': 0, 'cast': .3, 'light': .65, 'move': 1}.get(row[7], 2)
        f = int(row[0])
        return (5*(row[-1] != 'fight' or float(row[9]) == 0) + move + abs(float(row[8])-.32)
                + 2*(f < main.awaken+12) + abs(float(row[10])-195)/144)
    row = min(main.rows, key=score)
    lion = main.shot == 'Lion'
    gap = float(row[10])
    span = max((366 if lion else 346)*16/9, gap+195)
    center = W//2 + round(W*.47*(gap-(59 if lion else 30))/span)
    return int(row[0]), min(1540, center), 542 if lion else 471, 685 if lion else 586


def box(x, y, width):
    height = round(width*WINDOW[1]/WINDOW[0])
    left, top = x-width//2, y-height//2
    if width < 160 or min(left, top) < 0 or left+width > W or top+height > H:
        raise ValueError(f'Portrait crop {x}, {y}, {width} leaves the captured frame')
    return left, top, left+width, top+height


def flourish(d, x, y, size):
    for i in range(8):
        a = pi*i/4
        u, v = cos(a), sin(a)
        r = size*(.74 if i%2 else 1)
        d.polygon([(x+u*r, y+v*r), (x-v*r*.1, y+u*r*.1),
                   (x-u*r*.04, y-v*r*.04), (x+v*r*.1, y-u*r*.1)], RUST if i%2 else BRASS)
    rhomb(d, x, y, .245*size, GILT)


@lru_cache(1)
def ground():
    """Keep the patina on the binding. The fight frames receive no grade."""
    rng = np.random.default_rng(1150)
    y, x = np.ogrid[-1:1:H*1j, -1:1:W*1j]
    glow = np.maximum(0, 1-.69*(x+.67)**2-.91*(y+.48)**2)
    grain = rng.normal(0, 2.2, (H, W)) + rng.normal(0, .67, (1, W))
    rgb = np.stack([21+37*glow+grain, 13+12*glow+grain, 15+10*glow+grain], axis=2)
    board = Image.fromarray(rgb.clip(0, 255).astype('uint8')).convert('RGBA')
    d = ImageDraw.Draw(board)
    for y in (58, H-58):
        d.line((89, y, W-89, y), (121, 73, 42), 1)
        for x in (78, W-78):
            rhomb(d, x, y, 4, BRASS)
        for x in (97, W-97, 108, W-108):
            rhomb(d, x, y, 2, RUST)
    return board


def mount(board, fight, x, y):
    frame, *crop = fight.portrait
    image = fight.main.still(frame).crop(box(*crop)).resize(WINDOW, Image.Resampling.LANCZOS)
    w, h = WINDOW
    # Clipped corners and a double gilt fillet recall a hinged diptych.
    def rim(q):
        a, b, c = w+q, h+q, 38+q*.44
        return [(c, -q), (w-c, -q), (a, c), (a, h-c), (w-c, b), (c, b), (-q, h-c), (-q, c)]
    mask = Image.new('L', WINDOW)
    ImageDraw.Draw(mask).polygon(rim(0), 255)
    image.putalpha(mask)
    board.alpha_composite(image, (x, y))
    d = ImageDraw.Draw(board)
    for q, color, width in ((0, GILT, 2), (7, RUST, 2), (15, RUST, 1)):
        points = [(u+x, v+y) for u, v in rim(q)]
        d.line(points+points[:1], color, width, 'curve')
    for u in (x+6, x+w-6):
        for v in (y+6, y+h-6):
            rhomb(d, u, v, 6, BRASS)
    for u in range(48, w-40, 9):
        d.line((x+u, y-13, x+u, y-10), RUST, 2)


def opening(fights, lang):
    board, text = ground().copy(), Image.new('RGBA', FRAME)
    d = ImageDraw.Draw(text)
    title, project = names(lang)
    first, second = title.rsplit(' ', 1)
    x = 124
    put(d, x+5, 248, project.upper(), 34, BRASS, 600, tracking=6, limit=686)
    d.line((x+5, 287, x+618, 287), RUST, 2)
    flourish(d, x+642, 287, 17)
    put(d, x-6, 506, first, 178, PAPER, 530, True, limit=692)
    put(d, x-6, 673, second, 178, PAPER, 530, True, limit=692)
    d.line((x+5, 765, x+618, 765), RUST, 2)
    flourish(d, x+642, 765, 17)
    line = 'PÁTIO DE BRONZE' if lang == 'pt' else 'THE BRONZE YARD'
    put(d, x+5, 831, line, 29, BRASS, 620, tracking=6)
    for i, fight in enumerate(fights):
        left = 879+493*i
        mount(board, fight, left, 187)
        mid = left+WINDOW[0]//2
        put(d, mid, 139, ('I', 'II')[i], 41, GILT, 650, True, 'm')
        for side in (-1, 1):
            d.line((mid+side*32, 127, mid+side*88, 127), RUST, 2)
            rhomb(d, mid+side*94, 127, 4, BRASS)
        put(d, mid, 894, fight.label['name'], 48, PALE, 580, True, 'm', limit=445)
    return board, text


def closing(fights, lang):
    # Two uncropped action stills from the instant each boss awakened.
    board, text = ground().copy(), Image.new('RGBA', FRAME)
    d = ImageDraw.Draw(board)
    w, h = 736, 414
    for i, fight in enumerate(fights):
        x, y = 184+816*i, 126
        frame = fight.main.still(fight.main.awaken)
        board.alpha_composite(frame.resize((w, h), Image.Resampling.LANCZOS), (x, y))
        d.rectangle((x-3, y-3, x+w+2, y+h+2), outline=RUST, width=2)
        for u, dx in ((x-11, 1), (x+w+11, -1)):
            for v, dy in ((y-11, 1), (y+h+11, -1)):
                d.line(((u+dx*44, v), (u, v), (u, v+dy*44)), BRASS, 3)
    center = W//2
    for side in (-1, 1):
        d.line((center, 333+side*37, center, 333+side*180), RUST)
    flourish(d, center, 333, 23)
    d = ImageDraw.Draw(text)
    put(d, center, 721, names(lang)[1], 122, PAPER, 550, True, 'm')
    put(d, center, 823, '@hugosantanna   ×   @maulmota', 49, GILT, 520, align='m')
    for side in (-1, 1):
        d.line((center+side*412, 808, center+side*642, 808), RUST, 2)
        rhomb(d, center+side*397, 808, 6, BRASS)
    label = ('UNREAL ENGINE   ·   EM DESENVOLVIMENTO' if lang == 'pt' else
             'UNREAL ENGINE   ·   DEVELOPMENT BUILD')
    put(d, center, 935, label, 29, PALE, 590, align='m', tracking=5)
    return board, text


def layers(fights, lang, end):
    return closing(fights, lang) if end else opening(fights, lang)


def card(fights, lang, end):
    return Image.alpha_composite(*layers(fights, lang, end))


def lower(i, label, hints):
    """A small chapter index with an optional enamel counter in the lower left."""
    w, h = 888, 241 if hints else 190
    y, x = np.ogrid[:h, :w]
    across = np.interp(x, (0, 406, 632, w), (1, 1, .77, 0))
    down = np.interp(y, (0, 49, 92, h), (0, 96, 190, 211))
    shade = Image.new('RGBA', (w, h), WINE)
    shade.putalpha(Image.fromarray((across*down).astype('uint8')))
    type_layer = Image.new('RGBA', shade.size)
    d = ImageDraw.Draw(type_layer)
    if hints:
        type_layer.alpha_composite(seal(label['weak'], 84), (72, 88))
    else:
        put(d, 111, 126, ('I', 'II')[i], 46, GILT, 680, True, 'm')
    d.line((172, 79, 172, h-55), BRASS, 2)
    rhomb(d, 172, 72, 4, BRASS)
    put(d, 198, 127, label['name'], 61, PAPER, 640, True, limit=568)
    if hints:
        put(d, 200, 179, label['hint'], 32, PAPER, 500, limit=608)
    shadow = Image.new('RGBA', shade.size, (12, 5, 3))
    shadow.putalpha(type_layer.getchannel('A').filter(ImageFilter.GaussianBlur(3)))
    shade.alpha_composite(shadow, (0, 2))
    shade.alpha_composite(type_layer)
    return shade
