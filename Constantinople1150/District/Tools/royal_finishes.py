"""Local finishes for the Chalke, the palace court and the Senate.

Historical limits (grades follow the city's distinction between evidence and design).
B, earlier testimony. Procopius, Buildings I.10.6–15, describes six large white
columns, the porch and the carefully worked masonry of the palace entrance.
https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Procopius/Buildings/1C%2A.html
B, conflicting traditions. L. Brubaker on the gate's name, bronze roof and doors.
https://www.cambridge.org/core/journals/byzantine-and-modern-greek-studies/article/abs/chalke-gate-the-construction-of-the-past-and-the-trier-ivory/8136E4F9DD8D0553F02181C9FB3CA3F8
C, comparisons. The patterned brick, tile and stone of the much later Tekfur
Sarayi inform the audience spandrels only. Silk roundels and lattice layouts
draw on surviving weft-faced twills described by the Metropolitan Museum.
https://mcid.mcah.columbia.edu/istanbul-documentation-project/tekfur-sarayi
https://www.metmuseum.org/exhibitions/listings/2012/byzantium-and-islam/blog/topical-essays/posts/fashion
D, artistic choices. Patterns, surface wear, wood figure and colours are original
interpretations for the game. E, any exact placement in a particular room or on
a specific panel in 1150 is conjectural.

TARGETS operates on (mesh, original material) pairs, never on a shared map.
Keep original 'both', 'weathered' and 'fine' flags where present. The returned
ARM contains final physical values. Colour, rough and metal multipliers are 1.
"""

import hashlib
from math import tau

import cv2
import numpy as np


TARGETS = {
    'ChalkeCourse': (('Chalke', 'PaleBrick'), ('ChalkePiers', 'PaleBrick')),
    'ChalkeCap': (('ChalkePiers', 'GateCopper'),),
    'ChalkeChasing': (('Chalke', 'BronzeDoor'), ('CourtLeafChalke', 'BronzeDoor')),
    'PalaceDiaper': (('CourtOfAudience', 'OldBrick'),),
    'PalaceOak': (('AudienceRoof', 'CourtOak'), ('CourtOfAudience', 'CourtOak')),
    'PalaceSilver': (('CourtOfAudience', 'BronzeDoor'), ('CourtLeafGardenHall', 'BronzeDoor')),
    'PalaceCarmine': (('CourtOfAudience', 'RedSilk'),),
    'PalaceBraid': (('CourtOfAudience', 'GoldBand'),),
    'SenateAshlar': (('GreatSenate', 'OldBrick'),),
    'SenateShaft': (('MarbleOfSenate', 'SenateWhite'),),
    'SenateCedar': (('CourtLeafConsistorium', 'Cedar'), ('CouncilChamber', 'Cedar'),
                    ('CivicBenchSenate', 'Cedar')),
    'SenateLattice': (('CouncilChamber', 'Samite0'), ('GreatSenate', 'Samite0')),
}

# Original slot periods. UVs on the regia meshes already contain this scaling.
_METRES = {
    'OldBrick': (4.52, 4.52), 'PaleBrick': (4.52, 4.52),
    'BronzeDoor': (.73, .73), 'GateCopper': (.73, .73),
    'CourtOak': (.48, 1.81), 'Cedar': (.48, 1.81), 'SenateWhite': (4.861, 8.172),
    'RedSilk': (.728, .728), 'GoldBand': (1., 1.), 'Samite0': (.728, .728),
}


def _step(lo, hi, x):
    t = np.clip((x - lo) / (hi - lo), 0., 1.)
    return t * t * (3. - 2. * t)


def _line(d, half, aa):
    return _step(half + aa, max(0., half - aa), np.abs(d))


def _mix(a, b, t):
    a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
    return a + (b - a) * t[..., None]


def _bytes(a):
    return np.clip(a + .5, 0, 255).astype(np.uint8)


def _fold(x):
    return x - np.floor(x + .5)


class _Tile:
    def __init__(self, key, n):
        self.key = key
        self.n = n
        self.size = _METRES[TARGETS[key][0][1]]
        seed = hashlib.blake2b(key.encode('ascii'), digest_size=8).digest()
        self.rng = np.random.default_rng(int.from_bytes(seed, 'little'))
        c = (np.arange(n, dtype=np.float32) + .5) / n
        self.u, self.v = np.meshgrid(c, c)

    def noise(self, nx, ny=None, u=None, v=None):
        """Periodic value noise with a physical frequency independent of resolution."""
        u = self.u if u is None else u
        v = self.v if v is None else v
        ny = ny or nx
        a = self.rng.standard_normal((ny, nx), dtype=np.float32)
        return cv2.remap(a, u * nx, v * ny, cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)

    def finish(self, colour, mm, ao, rough, metal=0.):
        # Differences in metres per texel, game Y convention (as in finishes.norm).
        n = np.empty((self.n, self.n, 3), np.float32)
        for channel, length in enumerate(self.size):
            axis = 1 - channel
            slope = np.roll(mm, 1, axis) - np.roll(mm, -1, axis)
            n[..., channel] = slope * (.0005 * self.n / length)
        n[..., 2] = 1.
        n *= (127.5 / np.sqrt(np.sum(n * n, axis=2)))[..., None]
        arm = np.empty_like(n)
        arm[..., 0], arm[..., 1], arm[..., 2] = ao, rough, metal
        return _bytes(colour), _bytes(n + 127.5), _bytes(arm * 255), self.size


def _masonry(t):
    """Separate bed layouts. All head/bed distances and tooling widths in mm."""
    u, v = t.u, t.v
    fire = t.noise(6, 7)
    cloud = t.noise(25, 21)
    bloom = t.noise(71, 49)
    grit = t.noise(326)
    chip = t.noise(142, 165)
    u = u + .0014 * t.noise(9, 10) + .00058 * chip + .00025 * grit
    v = v + .00125 * t.noise(8, 11) + .0004 * chip + .00017 * grit
    gate = t.key == 'ChalkeCourse'
    court = t.key == 'PalaceDiaper'

    if gate:
        # Forty flat brick courses. Thick crushed-ceramic joints, recessed
        # alternate headers, taut, darker string courses around the gateway.
        heights = np.tile([103, 117, 111, 122, 108, 129, 116, 104, 117, 103], 4)
        widths = np.tile([11, 12, 10, 11, 12, 10, 11, 12, 10, 11], 4)
        joints = np.tile([32, 41, 32, 36, 32, 44, 37, 34, 32, 33], 4)
        turns = np.zeros(len(heights))
    elif court:
        # A double bed of oblique fillets between limestone stretchers.
        heights = np.tile([312, 273, 96, 202, 202, 96, 264, 309, 293, 213], 2)
        widths = np.tile([8, 9, 11, 12, 12, 11, 9, 7, 8, 12], 2)
        joints = np.tile([24, 24, 19, 23, 23, 19, 22, 24, 22, 21], 2)
        turns = np.tile([0, 0, 0, 1, -1, 0, 0, 0, 0, 0], 2)
    else:
        # Course heights, stagger and chisel direction vary together.
        heights = np.array([413, 289, 406, 361, 474, 312, 425, 324, 383, 314, 445, 374])
        widths = np.array([6, 8, 6, 7, 5, 8, 6, 7, 6, 8, 5, 7])
        joints = np.array([15, 16, 15, 16, 16, 14, 15, 14, 15, 14, 16, 15])
        turns = np.zeros(len(heights))

    beds = np.r_[0, heights.cumsum()].astype(np.float32)
    beds *= 4520. / beds[-1]
    y = (v + .031 - np.floor(v + .031)) * 4520.
    i = np.searchsorted(beds[1:-1], y)
    local = y - beds[i]
    h = beds[i + 1] - beds[i]
    dy = np.minimum(local, h - local)
    slope = turns.astype(np.float32)[i]
    count = widths.astype(np.float32)[i]
    joint = joints.astype(np.float32)[i]
    # Cut diagonal courses from common stock so their points meet in pairs.
    phase = t.rng.random(len(heights), dtype=np.float32)
    phase[turns != 0] = .28
    f = u * count + phase[i]
    f += (.11 * np.sin(tau * (2 * u + phase[i])) + .014 * cloud) * (slope == 0)
    j = np.floor(f)
    head = np.abs(f - j - .5)
    dx = (.5 - head) * (4520. / count)
    if court:
        # The halves meet in paired mitres. Through-stones between red
        # fillets read as rhombi on the spandrels of the audience court.
        herring = slope != 0
        inset = np.where(slope > 0, h - local, local) / h
        lozenge = np.abs((2. * head + inset - 1.) * 137.)
        dx = np.where(herring, np.minimum(dx, np.abs(lozenge - 34.)), dx)
    block = j.astype(np.int32) % count.astype(np.int32)
    tone, warmth, depth = t.rng.uniform(-1., 1., (3, len(heights), max(widths))).astype(
        np.float32)[:, i, block]
    # Rounded, nibbled arrises and laid lime squeezed out between the units.
    chips = _step(.72, 1.83, chip + .43 * grit)
    radius = 8. + 8. * chips
    dd = np.minimum(dx, dy)
    dd -= np.maximum(0., radius - np.abs(dx - dy)) ** 2 / (4. * radius)
    d = dd - .5 * joint - 6.5 * chips
    aa = 1850. / t.n
    solid = _step(-3. - aa, 3. + aa, d)
    bevel = _step(-6. - aa, (8. if gate else 13.) + aa, d)
    aggregate = _step(1., 1.85, grit + .41 * chip)
    pores = _step(1.08, 1.95, -grit + .52 * bloom + .36 * chip)
    salt = _step(.85, 1.96, .65 * cloud + .75 * bloom + .38 * chip + .25 * grit)
    mortar = (np.array([196, 179, 156] if gate else [180, 172, 155], np.float32)
              + (4. * fire + 4. * bloom + 9. * grit - 15. * aggregate)[..., None])
    mm = .65 * chip + .5 * grit - .95 * pores
    if gate:
        kiln = .5 + .26 * warmth + .12 * fire + .09 * cloud
        kiln += .18 * ((i % 10 == 4) | (i % 10 == 9))
        face = _mix((185, 121, 96), (118, 75, 71), np.clip(kiln, 0., 1.))
        face += (13. * tone + 4. * bloom + 3. * chip + 5. * grit)[..., None]
        face = _mix(face, (211, 182, 159), .42 * salt + .21 * aggregate)
        # The unfilled centre of the mortar bed catches noticeably less light.
        mm += bevel * (9.8 + depth * 2.8 + .65 * cloud) - 2.4 * _line(dy, 4., 4. + aa)
        rough = .79 + .053 * grit - .042 * solid
    elif court:
        fired = (np.abs(slope) > 0.) | (h < 110.)
        pale = _mix((173, 169, 148), (222, 206, 179), .51 + .23 * warmth + .083 * fire)
        terra = _mix((142, 74, 55), (194, 123, 80), .51 + .29 * warmth + .11 * fire)
        faced = (herring & (lozenge < 34.)) | (h < 110.)
        face = _mix(pale, terra, faced)
        face += (10. * tone + 4. * cloud + 3. * chip + 4. * bloom + 4. * grit)[..., None]
        face = _mix(face, (227, 213, 190), .24 * salt + .17 * aggregate)
        mm += bevel * (11. + 2.5 * depth + .92 * cloud + 1.25 * fired)
        rough = .734 + .043 * grit - .049 * solid + .062 * fired * solid
    else:
        face = _mix((161, 161, 152), (207, 199, 181), .51 + .21 * warmth + .1 * fire)
        # Drafted margins and tooth-chisel furrows, softened by local wear.
        centre = _step(25., 41., d + 4.2 * bloom)
        strokes = np.cos(tau * (171 * u + np.sign(warmth) * 93 * v + .156 * chip))
        cut = centre * _step(.18, 1., strokes) * _step(-1., .7, cloud + bloom)
        face += (10. * tone + 6. * cloud + 4. * grit + 4. * bloom + 2. * chip
                 - 8. * cut + 9. * (1. - centre) - 13. * pores)[..., None]
        face = _mix(face, (231, 225, 211), .26 * salt)
        mm += bevel * (8.2 + depth * 2.1 + centre * (2.7 + 1.12 * cloud) - 1.25 * cut)
        rough = .702 + .043 * grit + .038 * centre - .075 * solid

    colour = _mix(mortar, face, solid)
    colour += (3. * chip - 10. * pores + 1.6 * grit - 5. * chips)[..., None]
    ao = .983 - .214 * (1. - bevel) - .101 * pores - .043 * chips
    return t.finish(colour, mm, ao, rough)


def _hammer(t, count):
    """Overlapping, imperfect circular planishing marks, including across seams."""
    u, v = count * t.u, count * t.v
    i, j = np.floor(u).astype(np.int32), np.floor(v).astype(np.int32)
    a, b = t.rng.uniform(.06, .94, (2, count, count)).astype(np.float32)
    x, y = _fold(u - .5) + .5, _fold(v - .5) + .5
    d = np.full_like(u, 2.)
    for dy in (-1, 0, 1):
        row = (j + dy) % count
        for dx in (-1, 0, 1):
            col = (i + dx) % count
            r2 = (x - dx - a[row, col]) ** 2 + (y - dy - b[row, col]) ** 2
            np.minimum(d, r2, out=d)
    return _step(.03, .62, d)


def _cap(t):
    # Existing segmented cap already models structural seams. This scale gets
    # the hammering, mineral islands and rain streaking between them.
    haze = t.noise(5, 4)
    rain = t.noise(39, 5)
    grain = t.noise(250)
    strikes = _hammer(t, 19)
    bloom = t.noise(24, 21) + .64 * t.noise(51) + .36 * t.noise(111)
    oxide = _step(-.39, .93, .29 * haze + .35 * rain + .65 * bloom + .19 * grain)
    pits = _step(1.12, 2.15, grain + .37 * bloom)
    outcrop = _step(1.2, 1.91, .94 * bloom + .55 * grain)
    chestnut = _mix((101, 77, 57), (155, 122, 82), .46 + .17 * haze + .23 * strikes)
    verdigris = _mix((62, 84, 76), (104, 132, 113), .48 + .19 * bloom + .11 * rain)
    colour = _mix(chestnut, verdigris, oxide)
    colour += (3.7 * grain + 3. * bloom + 12. * outcrop - 13. * pits)[..., None]
    mm = .52 * strikes + .62 * haze + .17 * bloom + .11 * outcrop + .029 * grain - .17 * pits
    return t.finish(colour, mm, .98 - .15 * pits, .374 + .318 * oxide + .056 * grain,
                    .88 - .81 * oxide - .066 * pits)


def _doors(t):
    # Small relief below the real hinge straps, bosses, mouldings and handles.
    haze = t.noise(4)
    brush = t.noise(154, 8)
    tooth = t.noise(330)
    cloud = t.noise(15) + .46 * t.noise(39) + .31 * t.noise(119)
    pits = _step(1.42, 2.17, tooth + .63 * cloud)
    u = t.u + .00092 * t.noise(12) + .00032 * tooth
    v = t.v + .00087 * t.noise(11) + .00029 * brush
    if t.key == 'ChalkeChasing':
        # Staggered chased scales. The outer lip and line of individually
        # punched beads sit on a darkened ground.
        count = 7
        aa = .58 * count / t.n
        x, y = count * u, 10 * v
        cusp = .32 * np.cos(tau * x) * np.cos(np.pi * y)
        d = _fold(y + cusp)
        ridge = _line(d, .039, aa)
        rim = _line(np.abs(d) - .071, .021, aa)
        beads = _line(np.hypot(_fold(12 * x) / 12, d - .155), .024, aa)
        # A small almond follows the direction of each punch.
        dot = np.hypot(_fold(2. * x) * .66, _fold(d - .477) + .04 * np.cos(tau * y))
        eye = _line(dot - .084, .017, aa)
        polish = np.maximum.reduce([ridge * .82, beads, eye * .66])
        cut = np.maximum(rim, .86 * beads)
        forge = _hammer(t, 28)
        brass = _mix((125, 80, 46), (192, 144, 83), .51 + .16 * haze + .19 * forge)
        bright = (210, 169, 94)
        mm = .32 * forge + .39 * ridge - .235 * cut + .154 * eye + .16 * np.cos(tau * d)
    else:
        # Silver wire returns through a double S-scroll enclosing tiny
        # palmettes with a beaded border on a dark incised bed.
        count = 5
        aa = .56 * count / t.n
        x, y = count * u, count * v
        swing = .284 * np.sin(tau * x)
        k = np.sqrt(1. + (1.78 * np.cos(tau * x)) ** 2)
        d = np.minimum(np.abs(_fold(y - swing)), np.abs(_fold(y + swing))) / k
        a, b = _fold(2. * x - .5) * .5, _fold(y)
        inner = np.hypot(a, b)
        outer = np.hypot(_fold(2 * x) * .5, _fold(y - .5))
        wire = _line(d, .0125, aa)
        petals = .085 + .036 * np.cos(6 * np.arctan2(a, b))
        ring = _line(inner - petals, .013, aa)
        bud = _line(inner, .022, aa)
        beads = _line(np.hypot(_fold(x * 18.) / 18., _fold(y - .5)), .0105, aa)
        frond = np.maximum(beads, _line(outer - .111 - .023 * np.cos(4 * tau * x), .011, aa))
        polish = np.maximum.reduce([wire, .85 * ring, .95 * bud, .69 * frond])
        cut = np.maximum(_line(d - .028, .009, aa), _line(inner - .155, .009, aa))
        brass = _mix((84, 86, 85), (151, 136, 108), .52 + .19 * haze + .13 * cloud)
        bright = (201, 197, 178)
        mm = .128 * polish - .213 * cut - .094 * wire + .19 * t.noise(25)
    stain = _step(.74, 1.72, .94 * cloud + .36 * tooth + .29 * haze)
    colour = _mix(brass, (61, 85, 74), stain * .67)
    colour = _mix(colour, (66, 47, 38), cut * .63)
    colour = _mix(colour, bright, polish * (.93 - .24 * stain))
    colour += (4.6 * cloud + 3. * tooth + 2.6 * brush - 16. * pits)[..., None]
    mm += .027 * brush + .018 * tooth + .079 * cloud - .103 * pits
    rough = .358 + .049 * cloud + .044 * tooth + .025 * brush
    rough += .15 * cut - .104 * polish + .124 * stain
    metal = .91 - .55 * stain - .16 * cut + .054 * polish
    return t.finish(colour, mm, .987 - .154 * cut - .12 * pits, np.maximum(.16, rough), metal)


def _shaft(t):
    # Quiet pale shafts. Veins are mineral, with almost no geometric relief.
    v, u = t.v, t.u
    lens = t.noise(5, 11)
    grit = t.noise(273, 411)
    fog = t.noise(8, 17)
    seam = t.noise(18, 32)
    bend = .017 * t.noise(3, 5) + .006 * fog + .0025 * seam
    s = v + bend + .0012 * t.noise(64, 85)
    bed = np.cos(tau * (9 * s + 2 * u + .075 * lens))
    wisp = np.cos(tau * (23 * s + 5 * u + .071 * seam))
    ribbon = _step(.16, .97, .67 * bed + .28 * wisp - .26 * fog)
    cloud = t.noise(13, 84, u, s)
    silver = _line(seam + .51 * fog + .17 * t.noise(67), .121, .093)
    hair = silver * _step(.41, 1.29, lens + .53 * fog)
    ochre = _step(.79, 1.71, .88 * seam + .53 * fog + .29 * lens)
    stone = _mix((224, 218, 205), (174, 179, 175), .53 * ribbon + .24 * hair)
    stone = _mix(stone, (189, 163, 123), .25 * ochre)
    stone += (4. * lens + 2. * fog + 2.9 * cloud + 1.91 * grit - 11. * hair)[..., None]
    mm = .43 * fog + .27 * lens + .18 * cloud + .094 * grit - .43 * hair
    return t.finish(stone, mm, .993 - .062 * hair, .294 + .036 * ribbon + .03 * grit + .041 * hair)


def _timber(t):
    # V follows the rafter, rail or stile on the grain-oriented furniture.
    u, v = t.u, t.v
    oak = t.key == 'PalaceOak'
    pores = t.noise(239, 53)
    fleck = t.noise(76, 151)
    haze = t.noise(5, 6)
    meander = .016 * t.noise(6, 4) + .0055 * t.noise(13, 11)
    x = u + meander + .001 * t.noise(67, 33)
    streak = t.noise(87, 9, x, v)
    fibres = t.noise(241, 26, x, v)
    if oak:
        # A tangential cut. Nested arches break into parallel summer growth.
        r = np.sqrt(.021 + _fold(x - .41) ** 2 + .037 * (1. - np.cos(tau * v)))
        ring = 42 * r + .12 * streak + .18 * haze
        ray = _step(.96, 1.86, t.noise(36, 163, x, v) + .57 * fleck + .19 * fibres)
        pore = _step(.91, 1.83, -pores - .54 * streak)
        late = _step(.33, .95, np.cos(tau * ring))
        wood = _mix((95, 58, 37), (163, 113, 63), .52 + .127 * haze + .09 * streak)
        wood += (9. * fibres + 5. * pores + 14. * ray - 20. * late - 16. * pore)[..., None]
        mm = .08 * streak + .043 * fibres - .144 * pore + .076 * ray - .136 * late
        rough = .505 + .052 * pores + .033 * streak - .081 * ray + .058 * pore
    else:
        # Figured cedar with slender dark fillets enclosing lighter wood
        # stringing, scaled to the narrowest fields of the chamber joinery.
        phase = x + .034 * np.sin(tau * (3 * x + v + .043 * haze))
        cut = np.cos(tau * (61 * phase + .17 * streak + .29 * haze))
        late = _step(.17, .92, cut)
        burl = .5 + .5 * np.sin(tau * (15 * phase + .83 * haze))
        wood = _mix((81, 40, 32), (137, 77, 50), .27 + .39 * burl + .162 * haze)
        wood += (7.2 * fibres + 4.4 * pores + 5. * streak - 14. * late)[..., None]
        edge = _fold(2 * u + .23 + .002 * t.noise(2, 9)) * 240.
        tress = _line(edge, 5.9, .81)
        string = _line(np.abs(edge) - 2.7, 1.09, .67)
        wood = _mix(wood, (61, 35, 29), tress * .85)
        wood = _mix(wood, (172, 125, 77), string * (.91 + .055 * fibres))
        mm = .052 * streak + .031 * fibres - .089 * late - .077 * tress + .055 * string
        rough = .426 + .04 * pores + .041 * streak - .061 * string + .03 * late
    return t.finish(np.maximum(wood, 12.), mm + .029 * fleck,
                    .981 + .013 * fibres - .044 * late, rough)


def _cloth(t):
    # A weft-faced twill. Frequencies are bundles of thread at game scale.
    grain = t.noise(229)
    wash = t.noise(6, 5)
    slub = t.noise(18, 156)
    u = t.u + .0011 * t.noise(11, 9) + .00036 * grain
    v = t.v + .0016 * t.noise(8, 7) + .00039 * slub
    weft = np.cos(tau * (156 * v + .086 * slub))
    twill = np.cos(tau * (69 * u - 52 * v))
    thread = .54 * weft + .29 * twill + .22 * grain + .16 * slub

    if t.key == 'PalaceCarmine':
        # Staggered six-lobed palmettes enclosed by two pearl roundels.
        x, y = 4 * u, 4 * v
        # The second set lies in the gaps of the first.
        off = (np.abs(_fold(x)) + np.abs(_fold(y)) > .5) * np.float32(.5)
        dx, dy = _fold(x - off), _fold(y - off)
        r = np.hypot(dx, dy)
        a = np.arctan2(dy, dx)
        aa = 2.5 / t.n
        gold = _line(r - .302, .009, aa) + _line(r - .237, .01, aa)
        bead = np.hypot(r - .27, .27 * np.sin(12. * a) / 12.)
        gold = np.maximum(gold, _line(bead, .012, aa))
        lobe = .148 + .054 * np.cos(6. * a)
        gold = np.maximum(gold, _line(r - lobe, .011, aa))
        centre = _line(r, .049, aa)
        silk = _mix((123, 30, 47), (82, 24, 43), _step(.31, .255, r))
        silk = _mix(silk, (187, 69, 54), _step(lobe + aa, lobe - aa, r))
        silk = _mix(silk, (194, 134, 66), gold * .86)
        silk = _mix(silk, (218, 178, 106), centre * .96)
        accent = np.maximum(gold, centre)
        rough, metal = .368 - .029 * accent, .046 + .143 * accent
    elif t.key == 'PalaceBraid':
        # Interlocked red and pale gold ribbons on a saffron ground. The
        # underside and back of the throne have unrelated UV origins.
        x, y = 8 * u, 6 * v
        aa = 3.9 / t.n
        wave = .244 * np.sin(tau * x)
        q = np.sqrt(1. + (1.15 * np.cos(tau * x)) ** 2)
        d = np.abs(_fold(y - wave)) / q
        e = np.abs(_fold(y + wave)) / q
        top = _step(-.05, .05, np.cos(tau * x))
        w1 = _line(d, .057, aa) * (1. - (1. - top) * _line(e, .083, aa))
        w2 = _line(e, .057, aa) * (1. - top * _line(d, .083, aa))
        beading = _line(np.hypot(_fold(8 * x) / 8., _fold(y - .5)), .025, aa)
        ring = _line(np.hypot(_fold(2 * x - .5) * .5, _fold(y)) - .095, .015, aa)
        silk = _mix((165, 107, 40), (95, 40, 36), w1 * .99)
        silk = _mix(silk, (226, 183, 96), w2)
        silk = _mix(silk, (235, 203, 135), np.maximum(ring, beading))
        accent = np.maximum.reduce([w2, ring, beading])
        rough, metal = .635 - .162 * accent, .024 + .24 * accent
    else:
        # Evenly distributed lattice for drapes with explicit 2x3 and 4x7 UVs.
        # A narrow paired braid frames stylised leaf-and-seed lozenges.
        x, y = 3 * u, 2 * v
        d = np.abs(_fold(x + y))
        e = np.abs(_fold(x - y))
        aa = 2.3 / t.n
        band = np.maximum(_line(d, .067, aa), _line(e, .067, aa))
        cable = _line(np.minimum(d, e) - .043, .011, aa)
        bud = _line(np.hypot(d, e), .047, aa)
        # Rotate the woven diagonal coordinates into a small upright spray.
        a, b = _fold(x + y - .5), _fold(x - y - .5)
        dx, dy = np.abs((a + b) * .5), (a - b) * .5
        leaf = _line(np.hypot(dx * 1.45, dy) - .209 + .38 * dx, .013, aa)
        stem = _line(dx, .009, aa) * _line(dy, .218, aa)
        vein = _line(_fold(11. * (dy + .85 * dx)), .091, aa * 8)
        vein *= _step(.208, .182, np.hypot(dx * 1.45, dy) + .38 * dx)
        leaf = np.maximum.reduce([leaf, stem, vein])
        seed = _line(np.hypot(dx, np.abs(dy) - .226), .031, aa)
        silk = _mix((41, 74, 81), (30, 44, 55), band)
        silk = _mix(silk, (140, 123, 82), cable * .92)
        silk = _mix(silk, (94, 137, 130), leaf)
        silk = _mix(silk, (190, 165, 109), np.maximum(bud, seed * .89))
        accent = np.maximum.reduce([cable, bud, seed])
        rough, metal = .398 - .052 * accent, .052 + .11 * accent
    silk += (4.4 * wash + 10. * thread + 2. * grain)[..., None]
    mm = .163 * thread + .082 * accent + .095 * wash + .047 * slub
    return t.finish(silk, mm, .977 + .035 * thread, rough + .04 * grain + .03 * thread, metal)


def make(key, n):
    """Return sRGB, tangent normal, packed AO/rough/metal and physical repeat."""
    t = _Tile(key, n)
    slot = TARGETS[key][0][1]
    if slot in ('PaleBrick', 'OldBrick'):
        return _masonry(t)
    if slot in ('CourtOak', 'Cedar'):
        return _timber(t)
    if slot == 'GateCopper':
        return _cap(t)
    if slot == 'BronzeDoor':
        return _doors(t)
    if slot == 'SenateWhite':
        return _shaft(t)
    return _cloth(t)
