"""Metric, repeatable surfaces exclusive to the Mangana grove crypt.

All generated in memory until the parent city requests the normal texture
cache. The preview validator uses the same RGB, normal and ARM channels.
"""
import numpy as np

from finishes import clone, finish, maps, noise, norm
from stonework import TEXTURES, seedfor
from transfer import writeimage


def _noise(n, rng, *bands):
    return sum(g*noise(n, f, rng) for f, g in bands)


def _mask(a):
    a = np.clip(a, 0, 1)
    return a*a*(3.-2.*a)


def _mix(a, b, t):
    return a + (b-a)*t[:, :, None]


def _pack(rgb, height, rough, ao, strength):
    arm = np.dstack([ao, rough, np.zeros_like(ao)])*255.
    return tuple(np.clip(a, 0, 255).astype('u1')
                 for a in (rgb, norm(height, strength), arm))


def _stone(rng, n):
    """Uneven cut courses with flat Roman bricks between them, salt and moss."""
    v, u = np.mgrid[:n, :n].astype('f')/n
    sand = rng.standard_normal((n, n), dtype='f')
    grit = _noise(n, rng, (64, .6), (128, .41), (256, .38))+.23*sand
    damp = _noise(n, rng, (2, .77), (4, .49), (8, .46), (16, .26))
    clay = _noise(n, rng, (8, .8), (16, .45), (32, .37), (64, .2))
    bed = v+.0018*clay+.00097*grit+.00042*sand
    edge = u+.0022*clay+.0012*grit
    # Variable courses close after precisely 2.88 m. Offsets are periodic
    # in each row, so long vault surfaces have no open mortar seams.
    ends = np.array([0, 36, 75, 111, 121, 131, 141, 184, 216, 258, 268, 278, 288], 'f')/288
    counts = (5, 4, 5, 7, 7, 7, 4, 5, 4, 7, 7, 7)
    color = np.empty((n, n, 3), 'f')
    shade = np.zeros_like(u)
    border = np.zeros_like(u)
    bed %= 1.
    for j, count in enumerate(counts):
        lo, hi = ends[j:j+2]
        r = (lo <= bed) & (bed < hi)
        starts = (np.arange(count+1, dtype='f')+rng.uniform(-.19, .19, count+1))/count
        starts[[0, -1]] = (0., 1.)
        p = (edge[r]+rng.random()) % 1.
        ids = np.searchsorted(starts, p, side='right')-1
        border[r] = np.minimum(np.minimum(bed[r]-lo, hi-bed[r]),
                               np.minimum(p-starts[ids], starts[ids+1]-p))
        brick = count == 7
        tone = np.array((129, 83, 65) if brick else (134, 138, 131), 'f')
        tones = tone + rng.normal(0, (3.4, 2.9, 2.3), (count, 3))
        color[r] = tones[ids]
        shade[r] = rng.uniform(-1., 1., count)[ids]
    pores = _mask((-grit-1.27)*1.73)
    wear = _mask((border-.0011-.00075*grit-.0013*pores)*125.)
    relief = .59*grit + .21*sand + .67*clay - 1.26*pores
    depth = relief + (5.1+.8*shade)*wear
    lichen = _mask((damp+.43*grit+.17*clay-.61)*1.09)
    salts = _mask((-damp+.43*grit+.2*sand-1.2)*1.31)
    color += (shade*10.+relief*8.+sand*5.)[:, :, None]
    mortar = np.array((136, 132, 117), 'f') + (13.1*grit+clay*7.4)[:, :, None]
    color = _mix(mortar, color, _mask((border-.0011)*257.))
    color = _mix(color, np.array((56., 68., 50.), 'f'), .69*lichen)
    color = _mix(color, np.array((195., 192., 177.), 'f'), .39*salts)
    color *= (.83+.17*wear+.053*clay-.145*pores)[:, :, None]
    rough = .83 + .065*grit - .19*lichen + .032*shade
    ao = .74 + .24*wear - .19*pores + .023*grit
    return _pack(color, depth, rough, ao, .304)


def _mosaic(rng, n):
    """An interlaced split-palmette border in worn coloured tesserae."""
    v, u = np.mgrid[:n, :n].astype('f')/n
    salt = rng.standard_normal((n, n), dtype='f')
    smoke = _noise(n, rng, (4, .62), (8, .45), (16, .44), (32, .3), (64, .21))
    u = (u+.0011*smoke+.00024*salt) % 1.
    v = (v+.0015*smoke+.00033*salt) % 1.
    tiles = 56
    x, y = u*tiles, v*tiles
    ix, iy = x.astype('i'), y.astype('i')
    shade = rng.standard_normal((tiles, tiles), dtype='f')[iy, ix]
    wasted = rng.random((tiles, tiles), dtype='f')[iy, ix]+.013*smoke
    border = np.minimum(abs(x-ix-.5), abs(y-iy-.5))
    grout = _mask((.505-np.maximum(abs(x-ix-.5), abs(y-iy-.5)))*10.-.31)
    # A custom repeat of scrolling leaves, crossed stems, dark blue ground,
    # pearl band and panels of chipped, unglazed tile. Each row repeats.
    cx = ((ix+.5) % 28-14.)/14.
    cy = ((iy+.5) % 14-7.)/7.
    y_abs = abs(cy)
    band = np.zeros_like(ix)
    band[y_abs > .79] = 1
    middle = abs(y_abs-.37*np.cos(cx*np.pi))
    band[middle < .108] = 2
    leaf = ((abs(cx)-.46)/.33)**2 + ((y_abs-.30)/.235)**2
    band[leaf < 1.] = 3
    band[leaf < .33] = 4
    jewel = abs(cx)*2.42 + y_abs*.84
    band[jewel < .56] = 1
    band[jewel < .43] = 5
    band[jewel < .26] = 2
    band[y_abs > .89] = 2
    palette = np.array(((30, 58, 73), (113, 53, 32), (210, 177, 107),
                        (151, 166, 126), (65, 108, 84), (174, 204, 179)), 'f')
    face = palette[band] + (shade*13.+smoke*8.+salt*4.)[:, :, None]
    setting = np.array((80, 73, 66), 'f')+(15.*smoke+salt*7.)[:, :, None]
    valid = grout * _mask((wasted-.026)*34.)
    rgb = _mix(setting, face, valid)
    h = (2.65+.32*shade+.07*salt)*valid+.07*salt+.44*smoke+.067*border
    return _pack(rgb, h, .84-valid*.42+shade*.058+smoke*.042, .7+.27*valid, .416)


def register(collect=None):
    """During dry runs collect receives texture maps in standard RGB order."""
    for name, n, repeat, generate in (
        ('GroveVaultAshlar02', 1024, 2.88, _stone),
        ('GroveGraveInlay01', 512, .896, _mosaic),
    ):
        files = [TEXTURES/(name+'_'+kind+'.png') for kind in 'CNM']
        if collect is not None or not all(file.exists() for file in files):
            data = generate(np.random.default_rng(seedfor(name)), n)
            for path, image in zip(files, data):
                if collect is None:
                    writeimage(path, image)
                else:
                    collect[path.stem] = image
        maps(name, 1., 1., (repeat, repeat))
    # Surface variants use raw stock only, never a church assembly or panel.
    clone('GroveWetFlags', 'Flags', (1.04, 1.11, 1.085), rough=.625)
    clone('GrovePaleStone', 'Limestone', (1.04, 1., .91), rough=.87)
    clone('GroveQuoin', 'Limestone', (.543, .224, .137), rough=1.08)
    clone('GroveVerdigris', 'Bronze', (.41, .94, .93), rough=1.14, metal=.71)
    clone('GroveSoot', 'Lime', (.082, .094, .087), rough=.89)
    clone('GroveWrack', 'Wood', (.41, .353, .316), rough=.95)
    clone('GroveTarnish', 'Iron', (.28, .31, .286), rough=1.24)
    clone('GroveFossil', 'MarbleCut', (.909, .823, .587), rough=.993)
    clone('GroveClay', 'Pottery', (.773, .719, .598), rough=.672)
    clone('GroveRainPool', 'Flags', (.265, .362, .331), rough=.141)
    finish('GroveHoneyWick', 0xffdf9c, .23, glow=(8.9, 3.66, .773), both=True)
    finish('GroveOilGlass', 0xbd6428, .244, glow=(1.65, .48, .071))
