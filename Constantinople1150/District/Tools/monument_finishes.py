"""Original, tileable PBR for the standing civic landmarks and forum studies.

TARGETS names complete mesh / material pairs *before* remapping. Every key
has the existing UV pitch. In particular, the hippodrome has four meshes, the
four new squares are additional to the old column platforms, and Galata Tower
is the switchable later comparison. No geometry, reservations or shared
materials change here. Keep Tide* growth and Linen's two-sided flag on import.

Evidence follows Docs/Landmarks.md, ForumSquares.md and Galata.md. A/B means
extant fabric or documented type. Strata, wear, colours, technique on lost
parts and all proposed market cloth and paving are D (artist's studies).
There are no generated inscriptions, figurative reliefs or copied image data.

* Constantinople's fabric. Mixed stone/brick and repair at Eirene (C for
  course layout), wide stone spacing and thick beds at Sergios (B/C).
  https://www.thebyzantinelegacy.com/hagia-eirene
  https://www.sciencedirect.com/science/article/pii/S1350630709002738
  For Pantokrator see R. Ousterhout, Piroska and the Pantokrator (2019),
  on recycled brick, wide incised mortar and a shared workshop (B).
  https://doi.org/10.1515/9789633862971-013
  Rose skim and the proportions of the scored fields are interpretive.
  Holy Apostles is lost. All its exterior finishes here are D. The roof
  colours and workshop treatments for all four churches are conjectural.
  https://www.thebyzantinelegacy.com/holy-apostles
* The aqueduct's limestone and Byzantine brick repairs (B).
  https://www.thebyzantinelegacy.com/valens-aqueduct
  The porphyry drums, grey-streaked marble and Syene granite (A/B).
  https://www.thebyzantinelegacy.com/constantine-column
  https://www.thebyzantinelegacy.com/goths-column
  https://www.thebyzantinelegacy.com/marcian-column
  The two spiral columns retain the existing D-level silhouette studies.
  https://www.thebyzantinelegacy.com/arcadius-column
  https://turkisharchaeonews.net/object/theodosius-forum
* Hippodrome. The Sphendone's stone facing with brick bonding (B) keeps
  a low base of smaller irregular blocks.
  https://online.ucpress.edu/SLA/article/8/3/380/202989/Beyond-Urban-PlanningChallenges-of-Resource
  The Aswan monolith and four blocks (A), pre-1204 sheathing
  and bronze serpents (B) share slots with other small parts. The bronze
  remains continuous to suit both coils and plates. The tribune is D.
  https://www.thebyzantinelegacy.com/theodosius-obelisk
  https://www.thebyzantinelegacy.com/masonry-obelisk
  https://www.thebyzantinelegacy.com/serpent-column
* Kastellion. H. S. Saglam, MASROP 18.2 (2024) pp. 15-16. Single yellow
  stone courses between 10-12 brick beds on one wall (A). The geometry
  already supplies the cut blocks. The model extends the treatment (C).
  The lithology differs in translation, hence a warm granular face.
  https://dergipark.org.tr/tr/pub/masrop/article/1510167
  Upper fort, mechanism and weathering are conjectural. Galata Tower has
  its own later fabric including the restored cap. It is never dated 1150.
  https://islamansiklopedisi.org.tr/galata-kulesi
"""
from hashlib import blake2b
from math import tau

import cv2
import numpy as np


# Slots are intentionally narrow. Do not infer substitutions by material
# alone. E.g. the old shafts and their new collars live on different meshes.
TARGETS = {
    'sphendone': [('Landmark_Sphendone', 'OldBrick')],
    'track': [('Landmark_Sphendone', 'Dust')],
    'galleries': [('Landmark_Hippodrome', 'OldBrick')],
    'seats': [('Landmark_Hippodrome', 'Limestone')],
    'carceres': [('Landmark_Carceres', 'OldBrick')],
    'gates': [('Landmark_Carceres', 'Wood'), ('Landmark_Carceres', 'Cedar')],
    'kathisma': [('Landmark_Carceres', 'OakRed')],
    'obelisk': [('Landmark_Spina', 'RedMarble')],
    'serpents': [('Landmark_Spina', 'Bronze')],
    'eirene_base': [('Landmark_Eirene', 'RedBrick')],
    'eirene_vault': [('Landmark_Eirene', 'OldBrick')],
    'eirene_lead': [('Landmark_Eirene', 'Lead')],
    'sergios': [('Landmark_Sergios', 'RedBrick')],
    'sergios_apse': [('Landmark_Sergios', 'OldBrick')],
    'sergios_lead': [('Landmark_Sergios', 'Lead')],
    'pantokrator': [('Landmark_Pantokrator', 'RedLime')],
    'pantokrator_apse': [('Landmark_Pantokrator', 'OldBrick')],
    'pantokrator_drum': [('Landmark_Pantokrator', 'RedBrick')],
    'pantokrator_chapel': [('Landmark_Pantokrator', 'PaleBrick')],
    'pantokrator_lead': [('Landmark_Pantokrator', 'Lead')],
    'apostles': [('Landmark_Apostles', 'PaleBrick')],
    'apostles_vault': [('Landmark_Apostles', 'OldBrick')],
    'apostles_lead': [('Landmark_Apostles', 'Lead')],
    'constantine': [('Landmark_Constantine', 'Porphyry')],
    'constantine_base': [('Landmark_Constantine', 'MarbleCut')],
    'valens': [('Landmark_Valens', 'Limestone')],
    'valens_repairs': [('Landmark_Valens', 'OldBrick')],
    'goths': [('Landmark_Goths', 'MarbleCut')],
    'marcian': [('Landmark_Marcian', 'RedMarble')],
    'arcadius': [('Landmark_Arcadius', 'MarbleCut')],
    'arcadius_ribbon': [('Landmark_Arcadius', 'PaleBrick')],
    'taurus': [('Landmark_Taurus', 'MarbleCut')],
    'taurus_ribbon': [('Landmark_Taurus', 'PaleBrick')],
    'kastellion_beds': [('KastellionFoot', 'TideOldBrick')],
    'kastellion_blocks': [('KastellionFoot', 'TideLimestone')],
    'kastellion': [('Kastellion', 'Rubble')],
    'chain': [('Kastellion' + part, 'Iron') for part in
              ('Chain', 'Drum', 'Pair', 'Bay', 'Raft', 'Head')],
    'windlass': [('Kastellion' + part, 'TideWood') for part in
                 ('Chain', 'Drum', 'Raft', 'Head')],
    'galata': [('GalataTower', 'Limestone')],
    'galata_cap': [('GalataTower', 'Lead')],
    'bous_margin': [('SquareStudy_BousBed', 'Setts')],
}
for _forum, _paving in [('Constantine', 'Verde'), ('Theodosius', 'Setts'),
                         ('Bous', 'Causeway'), ('Arcadius', 'Setts')]:
    _mesh = 'SquareStudy_' + _forum
    _prefix = _forum.lower() + '_'
    TARGETS[_prefix + 'court'] = [(_mesh + 'Bed', _paving)]
    TARGETS[_prefix + 'stalls'] = [(_mesh + 'Trade', 'Linen')]
    TARGETS[_prefix + 'portico'] = [(_mesh + part, 'MarbleCut') for part in ('Stone', 'Bed')]
    if _forum == 'Constantine':
        TARGETS[_prefix + 'court'].append((_mesh + 'Stone', 'Verde'))
    else:
        # The same reused stone dresses the planter edges.
        TARGETS[_prefix + 'portico'].append((_mesh + 'Trade', 'MarbleCut'))

# Retain physical dimensions even where the old slot was a stand-in for
# a different substance. Kinds without square UVs give both dimensions.
_METRES = {
    'OldBrick': 4.52, 'TideOldBrick': 4.52, 'PaleBrick': 4.52, 'RedBrick': 4.184,
    'RedLime': 1.34, 'Limestone': 1.53, 'TideLimestone': 1.53, 'Rubble': 2.18,
    'MarbleCut': 1.2, 'RedMarble': 2.73, 'Porphyry': 2.73, 'Verde': 2.73,
    'Setts': 2.67, 'Causeway': 2.98, 'Dust': 2.54, 'Linen': .42,
    'Bronze': .73, 'Iron': .45, 'Lead': .83,
    'TideWood': (.48, 1.81), 'Wood': (.48, 1.81), 'Cedar': (.48, 1.81),
    'OakRed': (1.8, 2.3),
}


def _fade(lo, hi, a):
    t = np.clip((a - lo) / (hi - lo), 0., 1.)
    return t*t*(3. - 2.*t)


def _mix(a, b, f):
    return a + (b - a)*f


def _rgb(colour, light, *tints):
    """A value field and independent mineral, stain or pigment fields."""
    out = light[:, :, None] + np.array(colour, 'f')
    for rgb, field in tints:
        out += field[:, :, None] * np.array(rgb, 'f')
    return out


def _bytes(x):
    return np.clip(x, 0., 255.).astype('u1')


class _Tile:
    """Periodic sampling in metric UVs. All elevations are in millimetres."""

    def __init__(self, key, n):
        self.key, self.n = key, n
        pitch = _METRES[TARGETS[key][0][1]]
        self.metres = pitch if isinstance(pitch, tuple) else (pitch, pitch)
        self.w, self.h = (1000*a for a in self.metres)
        uv = (np.arange(n, dtype='f') + .5) / n
        self.x, self.y = np.meshgrid(uv, uv)
        seed = blake2b(('Monuments/' + key).encode(), digest_size=8).digest()
        shape, grain = np.random.SeedSequence(int.from_bytes(seed, 'little')).spawn(2)
        self.rng = np.random.default_rng(shape)
        # Changing the output size leaves the masonry and mineral fields intact.
        self.grain = np.random.default_rng(grain).standard_normal((n, n), dtype='f')

    def field(self, cols, rows=None, x=None, y=None, crisp=False):
        """Wrapped value noise. Coordinates may already be warped or rotated."""
        rows = rows or cols
        g = self.rng.standard_normal((rows, cols), dtype='f')
        u = self.x if x is None else x
        v = self.y if y is None else y
        return cv2.remap(g, u*cols, v*rows,
                         cv2.INTER_NEAREST if crisp else cv2.INTER_CUBIC,
                         borderMode=cv2.BORDER_WRAP)

    def pack(self, rgb, height, rough, occlusion, metal=0.):
        # Same signed differences and encoding as finishes.norm. Independent
        # scales keep the relief round on the long timber and hanging UVs.
        def slope(axis, size):
            return (np.roll(height, 1, axis) - np.roll(height, -1, axis))*(.5*self.n/size)
        dx, dy = slope(1, self.w), slope(0, self.h)
        d = 127.5 / np.sqrt(1. + dx*dx + dy*dy)
        normal = _bytes(127.5 + np.dstack((dx*d, dy*d, d)))
        arm = np.empty_like(normal)
        arm[:, :, 0] = _bytes(255. - occlusion)
        arm[:, :, 1] = np.clip(rough, 42., 247.).astype('u1')
        arm[:, :, 2] = _bytes(metal)
        return np.clip(rgb, 20., 239.).astype('u1'), normal, arm, self.metres


# Course height units, typical width, head and bed joints, eased corner,
# relief, width variation. All dimensions except units and variation are mm.
_COURSE = {
    'b': (1., 382, 27, 42, 11, 6., .18),   # broad thin brick
    'h': (1., 300, 23, 37, 13, 8., .27),   # shorter replacement bricks
    'z': (2., 354, 30, 0, 9, 5., .23),     # exposed part of recessed work
    's': (3., 695, 24, 27, 19, 9., .31),   # dressed stone between brick lifts
    'a': (3., 672, 18, 21, 23, 12., .24),  # bridge ashlar
    'r': (2., 359, 26, 32, 51, 14., .48),  # roughly squared wall core
    'p': (1., 321, 21, 21, 41, 13., .31),  # broad hewn paving
    'q': (.8, 202, 20, 23, 42, 14., .43),  # small patches
    't': (1., 271, 28, 26, 62, 12., .54),  # rounded valley setts
}
# Each string describes the WHOLE vertical repeat. Distinct courses, cuts,
# bedding, broken corners and depth survive loss of colour in the distance.
# The two palettes represent the primary face and the bedding material.
_BONDS = {
    'sphendone': ('rrrrrbbbbbrrrrrhhhhrrrrrbbbbb', (144, 86, 65), (146, 132, 113), 1.1),
    'galleries': (('bbbhbbbbs' + 'b'*8 + 's')*2, (158, 104, 76), (182, 163, 138), .84),
    'carceres': (('h'*5 + 's' + 'b'*6 + 'ss')*2, (155, 89, 63), (186, 154, 123), .73),
    'eirene_base': (('ss' + 'b'*7)*3, (153, 83, 62), (186, 154, 131), 1.),
    'eirene_vault': ('b'*13 + 's' + 'h'*14 + 'b'*12, (153, 92, 78), (180, 150, 134), .96),
    'sergios': (('s' + 'b'*18)*2, (172, 97, 67), (192, 157, 128), .79),
    'sergios_apse': ('b'*22 + 's' + 'b'*19, (161, 94, 66), (185, 150, 123), .91),
    'pantokrator': ('z'*7, (172, 92, 77), (196, 151, 127), .44),
    'pantokrator_apse': (('z'*9 + 's')*2, (155, 79, 62), (195, 161, 131), .61),
    'pantokrator_drum': ('z'*21, (158, 78, 57), (195, 155, 125), .51),
    'pantokrator_chapel': (('szzzz')*4, (161, 91, 78), (197, 171, 146), .54),
    'apostles': (('ss' + 'b'*5)*4, (175, 128, 98), (202, 189, 158), .73),
    'apostles_vault': (('b'*6 + 's' + 'b'*9 + 'ss')*2, (168, 118, 91), (196, 171, 143), .92),
    'valens': ('aaaa', (172, 163, 136), (120, 110, 95), 1.05),
    'valens_repairs': (('b'*5 + 'h'*6)*4, (163, 95, 75), (163, 143, 116), 1.22),
    'kastellion_beds': ('b'*44, (144, 86, 66), (178, 145, 120), 1.06),
    'kastellion': ('rrrsrrrsr', (145, 136, 116), (111, 100, 87), 1.48),
    'theodosius_court': ('ppppqqpppqpppp', (163, 153, 141), (121, 110, 95), 1.14),
    'bous_court': ('tqtttqtttttqqtttt', (145, 127, 98), (107, 87, 63), 1.57),
    'bous_margin': ('qqqpttqqqqqqttqqpt', (149, 138, 108), (113, 99, 77), 1.39),
    'arcadius_court': ('pqqpqqqpqqppqqqpq', (149, 149, 138), (109, 102, 87), 1.24),
}


def _coursing(t, courses, age):
    """Sample a staggered coursing plan with a periodic, worn joint edge."""
    rng, f = t.rng, t.field
    units, width, vertical, bed, corner, lift, jitter = np.array(
        [_COURSE[c] for c in courses], 'f').T
    nr = len(courses)
    # The fort's horizontal stone geometry already encodes the eleven-course
    # pitch. Keep this fabric at exactly 44 rows / 4.52 m.
    if t.key != 'kastellion_beds':
        units *= rng.uniform(.925, 1.075, nr)
    rows = np.r_[np.float32(0.), np.cumsum(units)]
    rows /= rows[-1]
    offsets, edges = [], []
    for i, size in enumerate(width):
        count = max(2, round(t.w/size + rng.uniform(-.72, .72)))
        spans = rng.uniform(1. - jitter[i], 1. + jitter[i], count)
        edges.extend(i + np.r_[0., np.cumsum(spans[:-1])] / spans.sum())
        offsets.append((.5*(i % 2) + rng.uniform(-.25, .25)) / count)
    edges = np.array(edges + [nr], 'f')
    dx = age*(8.*f(13, 10) + 3.8*f(69) + 1.9*f(181))
    dy = age*(5.*f(7, 15) + 2.2*f(48) + 1.5*f(133))
    if t.key.endswith(('_court', '_margin')) or t.key == 'kastellion':
        # A few courses of setts or rubble move as a group, others settle.
        dx += 12.*f(10, 16)
        dy += 15.*f(9, 14) + 4.*f(41)
    # Clip only the possible float32 round-up of a wrapped value.
    v = np.minimum((t.y + .5*rows[1] + dy/t.h) % 1., .9999999)
    j = np.searchsorted(rows, v, side='right').astype('i') - 1
    u = (t.x + dx/t.w + np.asarray(offsets, 'f')[j]) % 1. + j.astype('f')
    k = np.minimum(np.searchsorted(edges, u, side='right'), len(edges)-1).astype('i') - 1
    end = np.minimum(u - edges[k], edges[k+1] - u)*t.w - .5*vertical[j]
    rise = (rows[j+1] - rows[j])*t.h
    centre = (v - .5*(rows[j+1] + rows[j]))*t.h
    scored = 'z' in courses
    line = .5*(rise - bed[j]) - abs(centre)
    if scored:
        # Only the projecting brick, roughly 50 mm tall, shows above the
        # generous mortar bed. Slight tool grooves remain in the wet lime.
        line = np.where(bed[j] == 0., 25. - abs(centre), line)
    radius = corner[j]
    scallop = np.maximum(0., radius - abs(end - line))**2 / (4.*radius)
    loss = np.maximum(0., f(64) + .54*f(145) + .28*t.grain - 1.08)
    dist = np.minimum(end, line) - scallop - age*loss*7.3
    bevel = _fade(-4., 10. + .19*radius, dist)
    face = _fade(-4.4, 4.4, dist)
    slot = _fade(-4., 13., -dist)
    groove = np.zeros_like(line)
    if scored:
        rule = abs(abs(centre) - .29*rise + 1.6*f(58))
        groove = (bed[j] == 0.)*(1. - _fade(1., 5.8, rule))
        groove *= _fade(-1.4, .55, f(11) + .3)
    cuts = rng.standard_normal((3, len(edges)), dtype='f')
    tone = cuts[0][k] + .26*rng.standard_normal(nr, dtype='f')[j]
    shade, lean = cuts[1][k], cuts[2][k]
    relief = bevel*(lift[j] + 1.45*lean + .017*centre*shade)
    stones = 'r' if t.key == 'sphendone' else 's'
    stone = np.array([c == stones for c in courses])[j] if stones in courses else None
    return face, relief - 1.6*groove, tone, shade, loss, slot, groove, stone


def _masonry(t):
    courses, base, mortar, age = _BONDS[t.key]
    face, height, firing, hue, loss, slot, groove, stone = _coursing(t, courses, age)
    f, grain = t.field, t.grain
    cloud = .79*f(6) + .47*f(13) + .31*f(32)
    chip = .67*f(77) + .49*f(139) + .31*f(237)
    pits = _fade(1.26, 2.52, chip + .49*grain)
    fleck = _fade(.97, 2.03, f(191) + .41*grain)
    ground = t.key.endswith(('_court', '_margin'))
    clay = 'b' in courses or 'z' in courses
    if t.key == 'valens':
        # A short repeat crossing very long arcades. Keep the pale cut
        # stone quiet so the individual bed joints carry the variation.
        firing *= .47
        hue *= .47
    # Fine bedding, crushed inclusions, oxides in individual fired bricks,
    # a little tool drag. Building weathering still acts above these maps.
    tooth = f(31, 162) if clay else f(94, 21)
    damp = _fade(.59, 1.93, cloud + .37*chip)
    light = (5.2*cloud + 6.7*chip + 3.8*grain + 12.*fleck - 21.*pits +
             2.4*tooth - 7.*loss - 5.*slot - 10.*groove)
    rgb = _rgb(base, (12.7 if clay else 10.9)*firing + 1.93*tooth,
               ((6., 1., -4.) if clay else (6., 2., -5.), hue))
    if stone is not None:
        # No skin or shell of brickwork projected onto a dressed block.
        cut = (157, 149, 129) if t.key == 'sphendone' else (190, 177, 150)
        salt = _rgb(cut, 8.7*firing + 3.*tooth,
                    ((4., 3., -5.), hue), ((-7., -3., 3.), damp))
        rgb = np.where(stone[:, :, None], salt, rgb)
    rgb = _mix(np.array(mortar, 'f'), rgb, face[:, :, None])
    rgb += _rgb((0, 0, 0), light, ((-13., -10., -7.), age*damp))
    rough = 193. + 12.*slot + 10.*chip + 4.*grain + 7.*hue*face + 6.*groove
    cavity = 3. + (24.*slot + 9.*(1. - face) + 12.*loss)*age + 17.*pits + 9.*groove
    # Scale aggregate relief with pitch so sub-metre fills stay fine.
    height += min(t.h / 3000., 1.)*(.59*chip + .53*grain - 2.5*pits +
                                    .82*tooth*face + .74*fleck - 1.26*loss)
    if ground:
        # Worn stone crowns and loose fines in the beds. Coarse traffic
        # patterns already live in the vertex colours of the road mesh.
        gleam = face*_fade(-.8, 1.27, cloud + .38*hue + .18*tooth)
        rough += 7. - 49.*gleam - 11.*damp
        height += face*(1.6*cloud + .93*f(29)) - 1.3*slot
        if t.key == 'bous_court':
            silt = np.clip((1. - face)*.54 + .4*damp + .31*f(18), 0., 1.)
            rgb = _mix(rgb, _rgb((123, 98, 71), light), silt[:, :, None])
            height += 4.*silt
            rough -= 22.*damp
        elif t.key == 'bous_margin':
            grit = _fade(.43, 1.72, f(157) + .25*grain)*slot
            grass = _fade(.25, 1.37, f(16, 27) + .51*chip)*slot
            rgb += _rgb((0, 0, 0), 27.*grit, ((-29., -6., -34.), grass))
            height += 3.*grit + 2.7*grass
            rough += 11.*grass
        elif t.key == 'arcadius_court':
            moss = _fade(.62, 1.66, f(15) + .43*chip)*np.maximum(slot, .13*face)
            rgb += _rgb((0, 0, 0), 2.*gleam, ((-28., -10., -35.), moss))
            height += 3.*moss
        else:
            spolia = face*_fade(.91, 1.49, hue)
            rgb += _rgb((0, 0, 0), 16.*spolia, ((-8., -3., 2.), spolia))
            rough -= 21.*spolia
    elif t.key in ('apostles', 'apostles_vault', 'pantokrator'):
        # Rubbed white lime over the lost church. A much thinner, rose-tinted
        # skim on the south/north church bays lets scored mortar read through.
        rose = t.key == 'pantokrator'
        pale = (197, 148, 125) if rose else (202, 194, 174)
        skim = _fade(-2.25, .34, cloud + .27*chip - .35*loss)
        skim *= {'apostles': .89, 'apostles_vault': .59, 'pantokrator': .59}[t.key]
        rgb = _mix(rgb, _rgb(pale, .77*light - 5.*groove), skim[:, :, None])
        height *= 1. - .67*skim
        cavity *= 1. - .53*skim
        rough += 8.*skim
    elif t.key in ('valens', 'kastellion', 'sphendone', 'eirene_vault'):
        streaks = _fade(.52, 1.47, .74*f(37, 5) + .32*f(85, 7) + .34*chip)
        wash = streaks*np.maximum(slot, .37*damp)
        rgb += _rgb((0, 0, 0), -14.*wash, ((-8., -3., -7.), streaks))
        rough += 9.*wash
    return t.pack(rgb, height, rough, cavity)

def _crystals(t, size):
    """Irregular interlocking grains. Return mineral, value and distance
    to the nearest boundary, with cell centres wrapping at both edges.
    """
    f = t.field
    x = t.x*size + .13*f(size) + .065*f(2*size)
    y = t.y*size + .13*f(size) + .065*f(2*size)
    i, j = np.floor(x).astype('i'), np.floor(y).astype('i')
    x, y = x - i.astype('f'), y - j.astype('f')
    a, b = t.rng.uniform(.055, .945, (2, size, size)).astype('f')
    values = t.rng.standard_normal((2, size*size), dtype='f')
    first = np.full_like(x, 8.)
    second = first.copy()
    index = np.zeros_like(i)
    for dx in (-1, 0, 1):
        col = (i + dx) % size
        for dy in (-1, 0, 1):
            row = (j + dy) % size
            distance = (x - dx - a[row, col])**2 + (y - dy - b[row, col])**2
            second = np.minimum(second, np.maximum(first, distance))
            index = np.where(distance < first, row*size + col, index)
            first = np.minimum(first, distance)
    return values[0, index], values[1, index], np.sqrt(second) - np.sqrt(first)


def _igneous(t):
    f, grain = t.field, t.grain
    cloud = .76*f(6) + .44*f(16) + .32*f(38)
    grit = .64*f(213) + .55*grain
    kind, value, distance = _crystals(t, {'constantine': 272, 'marcian': 136,
                                          'obelisk': 91}[t.key])
    pits = _fade(1.37, 2.1, -grit + .19*value)
    if t.key == 'constantine':
        # Tiny pale phenocrysts sit inside the wine-dark groundmass. Low
        # clusters and worn mineral flour stop the seven drums reading flat.
        speck = _fade(.72, 1.59, kind + .17*grit)*_fade(0., .34, distance)
        dusty = _fade(.53, 1.38, .56*f(45, 8) + .43*cloud + .21*grit)
        light = 6.2*cloud + 5.9*grit + 4.6*value - 17.*pits
        rgb = _rgb((108, 53, 64), light, ((73., 85., 76.), speck),
                   ((19., 22., 20.), dusty), ((5., -2., -1.), f(31)))
        height = .21*grit + .24*grain - 1.6*pits + .34*speck + .28*dusty
        rough = 113. + 13.*cloud - 24.*speck + 14.*grit + 36.*dusty
        return t.pack(rgb, height, rough, 3. + 16.*pits + 2.*abs(grit))
    # Different cuts of Aswan granite. Grey mineral-rich fabric with pink
    # laths for Marcian, larger rose feldspars for the Egyptian obelisk.
    grey = t.key == 'marcian'
    field = kind + .18*cloud + .21*grit
    feldspar = _fade(.09 if grey else -.34, .49 if grey else .04, field)
    quartz = _fade(.83, 1.32, .8*value + .36*f(89) - .34*feldspar)
    mica = _fade(.77, 1.43, -field + .25*f(173))
    edge = 1. - _fade(.01, .24, distance)
    base = (144, 141, 137) if grey else (149, 130, 117)
    colour = (34., -11., -24.) if grey else (42., -16., -29.)
    light = 7.*cloud + 7.3*grit + 7.*value - 5.*edge - 17.*pits
    rgb = _rgb(base, light, (colour, feldspar), ((38., 33., 31.), quartz),
               ((-76., -71., -66.), mica))
    height = .31*grain + .25*value + .25*quartz - .68*edge - 1.4*pits
    if grey:
        # Broad, discontinuous mineral trails in the grey cut.
        streak = _fade(.42, 1.36, f(54, 11) + .25*cloud)
        height += .37*streak
        rgb += _rgb((0, 0, 0), -13.*streak, ((-7., -2., 3.), streak))
    rough = 136. + 8.*cloud + 9.*grit - 24.*quartz - 22.*mica + 17.*edge
    return t.pack(rgb, height, rough, 4. + 12.*pits + 5.*edge)


# Tones, bedding-plane orientation (whole turns), folding, greyness, finish.
# Over the valanced seats, troughs and broken arches it must still read as
# one piece of stone. Neither joint lines nor mock carved text are projected.
_MARBLE = {
    'constantine_base': ((198, 188, 169), (1, 3), .068, 22., 131.),
    'goths': ((201, 200, 191), (3, 1), .032, 39., 113.),
    'arcadius': ((185, 174, 161), (1, -2), .193, 13., 147.),
    'arcadius_ribbon': ((192, 179, 164), (3, 5), .153, 17., 158.),
    'taurus': ((202, 198, 188), (-1, 3), .041, 24., 133.),
    'taurus_ribbon': ((198, 195, 184), (2, 7), .077, 22., 148.),
    'constantine_portico': ((206, 195, 171), (3, -2), .084, 24., 112.),
    'theodosius_portico': ((194, 194, 187), (1, 2), .058, 35., 149.),
    'bous_portico': ((178, 168, 144), (-2, 1), .141, 27., 168.),
    'arcadius_portico': ((186, 182, 169), (1, -3), .075, 30., 159.),
}


def _marble(t):
    f, grain = t.field, t.grain
    base, (a, b), fold, strength, finish = _MARBLE[t.key]
    cloud = .57*f(3) + .38*f(9) + .25*f(26) + .13*f(67)
    cut = a*t.x + b*t.y + fold*(cloud + .31*f(7))
    cross = a*t.y - b*t.x + .058*f(6)
    veins = .74*f(6, 1, cut, cross) + .47*f(18, 2, cut, cross)
    if t.key == 'arcadius':
        # Diffuse cloudy inclusions break the bedding across the very broad
        # shaft. Its helical outline should remain the dominant diagonal.
        veins = .58*veins + .35*f(27, 21) + .31*f(17, 38)
    grey = _fade(-.22, 1.16, veins + .23*cloud)
    # Fine cleavage within broad grey strata. A second generation of
    # thin calcite seams cuts these at an oblique angle.
    seam = 1. - _fade(.0, .105, abs(cut + .034*f(29) - np.rint(cut)))
    seam *= _fade(-.77, .92, .64*f(12) + .21*f(91))
    calcite = 1. - _fade(.014, .11, abs(f(3, 7) + .28*cloud + .09*f(38)))
    calcite *= _fade(-.74, .71, .49*f(23) + .12*grain)
    grit = .61*f(157) + .42*grain
    pits = _fade(1.17, 1.87, -grit + .24*cloud + .14*grey)
    wear = _fade(.48, 1.4, .76*f(9) + .29*f(36) + .17*grain)
    light = (6.4*cloud + 5.3*grit - strength*grey - 17.*seam +
             19.*calcite - 21.*pits - 6.*wear)
    rgb = _rgb(base, light, ((-7., -2., 5.), grey), ((3., -2., -9.), wear))
    height = .121*grain + .105*grit - .34*seam + .24*calcite - .74*pits
    rough = finish + 7.*grit + 12.*grey + 22.*wear - 19.*calcite + 17.*pits
    cavity = 2. + 4.*seam + 17.*pits + 3.*abs(grit)
    if t.key.endswith('_ribbon'):
        # The narrow spiral strips and broad plinth slabs share one slot.
        # Let the mesh carry the helix, give the stone signs of cutting.
        arc = t.key.startswith('arcadius')
        phase = (226.*t.x + 97.*t.y if arc else 127.*t.x - 181.*t.y)
        chisel = np.cos(tau*(phase + .11*f(12) + .024*f(69)))
        chisel *= _fade(-.83, .69, f(29) + .4*cloud)
        height = height*2.4 + 1.2*chisel
        rgb += 4.*chisel[:, :, None]
        rough += 12.*chisel
    elif t.key in ('arcadius', 'bous_portico', 'arcadius_portico', 'theodosius_portico'):
        # Weathered block faces retain little pits and clusters of pecking.
        rough_cut = _fade(.38, 1.1, f(16, 11) + .16*grain)
        grit = f(127, 72)
        chips = _fade(.53, 1.27, grit + .23*grain)*rough_cut
        height -= .82*chips + .12*grit
        cavity += 19.*chips
        rough += 12.*chips
        rgb -= 14.*chips[:, :, None]
        if t.key == 'arcadius_portico':
            # Olive freckles on the ledges around the tree planters.
            stain = _fade(.48, 1.28, f(18) + .33*f(77) + .3*grain)*rough_cut
            rgb += _rgb((0, 0, 0), -12.*stain, ((-18., -4., -23.), stain))
            height += .48*stain
            rough += 19.*stain
    else:
        # Honed surfaces have a directional glint only in the roughness.
        rub = f(154, 13) if t.key == 'goths' else f(9, 131)
        rough -= 11.*rub
        height += .098*rub
    return t.pack(rgb, height, rough, cavity)


def _breccia(t):
    # Green breccia under the pre-existing ring and rosette patterns.
    # Angular white fragments and dark serpentine carry short calcite veins.
    f, grain = t.field, t.grain
    species, value, edge = _crystals(t, 48)
    fine = .57*f(87) + .31*f(172) + .22*grain
    coarse = .78*f(8) + .39*f(19) + .17*f(53)
    inclusion = _fade(.91, 1.71, species + .26*fine)*_fade(.01, .31, edge)
    matrix = _fade(.64, 1.52, -species + .44*coarse)
    crossing = abs(f(11) + .31*f(34) + .13*f(96) + .054*grain)
    vein = (1. - _fade(0., .11, crossing))*_fade(-.34, .77, coarse + .25*value)
    light = 7.2*value + 9.8*coarse + 9.2*fine + 38.*vein
    rgb = _rgb((82, 114, 101), light, ((101., 69., 63.), inclusion),
               ((-26., -35., -29.), matrix))
    damage = _fade(1.41, 2.04, -fine + .39*value)
    height = .25*grain + .46*value + .32*vein - 1.7*damage
    rough = 119. + 15.*coarse - 18.*inclusion + 17.*fine + 22.*damage
    return t.pack(rgb, height, rough, 3. + 5.*abs(fine) + 31.*damage)


def _limestone(t):
    # The gallery risers, fort ashlar and tower courses are already modelled.
    # Only the fabric of each individual block belongs on these slots.
    f, grain = t.field, t.grain
    bands = f(7, 28, y=t.y + .014*f(8) + .003*f(31))
    coarse = .6*f(7) + .33*f(17) + .27*f(46)
    grit = .61*f(102) + .47*f(175) + .43*grain
    pits = _fade(1.04, 2.15, grit + .39*coarse)
    seeds = .92*f(39, 58) + .27*f(108)
    fossils = (1. - _fade(.0, .37, abs(seeds - 1.3)))*_fade(-.5, .76, coarse)
    light = 7.*coarse + 4.*bands + 6.*grit + 16.*fossils - 22.*pits
    height = .36*grain + .32*grit + .41*fossils - 1.34*pits
    cavity = 4. + 23.*pits + 3.*abs(grit)
    rough = 174. + 11.*coarse + 10.*grit + 17.*pits
    if t.key == 'seats':
        rub = _fade(-.57, .92, f(4, 11) + .25*grit)
        drag = (1. - rub)*f(26, 151)
        rgb = _rgb((185, 173, 149), light + 7.*rub + 4.*drag,
                   ((-8., -5., -1.), bands))
        height += .29*drag
        height *= 1. - .54*rub
        rough -= 43.*rub
    elif t.key == 'kastellion_blocks':
        grains = f(16, 108, y=t.y + .007*coarse)*.87
        salt = _fade(.41, 1.2, f(15, 9) + .41*f(47) + .28*grain)
        rgb = _rgb((193, 163, 109), light + 5.6*grains,
                   ((18., 24., 40.), salt), ((4., 0., -6.), bands))
        height += .41*grains + .39*salt
        rough += 10.*salt
    else:
        silicate = _fade(.34, 1.84, f(9, 16) + .42*f(26, 9))
        spalls = _fade(.31, 1.26, f(19) + .25*grit)*_fade(-.25, 1.04, coarse)
        rgb = _rgb((179, 172, 153), light - 17.*spalls, ((-15., -8., 2.), silicate))
        height += .33*f(41, 22) - 2.5*spalls
        cavity += 11.*spalls
        rough += 17.*spalls
    return t.pack(rgb, height, rough, cavity)

def _track(t):
    # Whole flat straight and turning end share a planar projection. Do not
    # paint racing lines, wheel ruts or footprints across the curved return.
    f, grain = t.field, t.grain
    drift = .74*f(6) + .49*f(16) + .38*f(43)
    sand = .6*f(136) + .5*f(211) + .41*grain
    hard = _fade(-.42, 1.26, drift + .24*sand)
    cluster = _fade(-.51, .95, .69*f(14) - .47*drift)
    kind, value, edge = _crystals(t, 175)
    stones = _fade(.83, 1.42, kind)*_fade(.02, .39, edge)*cluster
    sweep = f(41, 113, t.x+t.y, t.y-t.x)*hard
    base = _rgb((167, 142, 109), 6.1*drift + 8.3*sand + 4.*sweep,
                ((-12., -9., -4.), hard), ((5., 2., -3.), f(38)))
    pebbles = _rgb((151, 141, 122), value*31. + 3.*grain)
    rgb = _mix(base, pebbles, stones[:, :, None])
    height = (.61*grain + .56*sand + .37*sweep)*(1. - .59*hard) + 5.2*stones
    rough = 217. + 8.*sand - 48.*stones - 32.*hard
    return t.pack(rgb, height, rough, 7. + 6.*abs(sand) + 7.*cluster)


def _metal(t):
    """Hammer facets and local oxides. No plate seams on the bronze coils,
    no doubled seam lines over the later tower's modelled roof ribs.
    """
    f, grain = t.field, t.grain
    fine = .56*f(147) + .35*f(247) + .28*grain
    patches = .63*f(7) + .41*f(21) + .35*f(48) + .19*fine
    pore = _fade(1.01, 1.66, fine + .21*patches)
    if t.key == 'chain':
        flow = f(84, 11, x=t.x + .008*f(6, 9))
        scale = _fade(.56, 1.39, .6*f(41) + .49*fine + .41*flow)
        oxide = _fade(.44, 1.13, patches + .29*flow + .21*grain)
        polished = _fade(.19, .97, -patches - .37*flow)
        base = (106, 110, 114)
        coat = (114, 68, 40)
        light = 7.*fine + 7.*flow - 22.*scale + 38.*polished
        height = .077*grain + .13*flow + .15*f(14) - .25*scale - .39*pore
        rough = 131. + 47.*oxide - 42.*polished + 21.*scale
    elif t.key == 'serpents':
        hammer = f(34, 47) + .33*f(75)
        verdigris = _fade(.24, 1.37, .76*f(9, 27) + .39*patches)
        oxide = _fade(.16, 1.09, patches + .56*verdigris + .26*fine)
        base = (182, 130, 71)
        coat = (60, 104, 95)
        light = 5.*hammer + 7.*fine + 18.*verdigris - 9.*patches
        height = .33*hammer + .16*fine + .093*grain + .32*oxide - .44*pore
        rough = 92. + 82.*oxide - 11.*hammer
    elif t.key == 'galata_cap':
        roll = f(24, 6) + .39*f(11)
        runnel = f(87, 5, x=t.x + .002*f(12))
        oxide = .3 + .65*_fade(-.76, 1.21, patches + .21*runnel)
        base = (103, 118, 133)
        coat = (133, 147, 158)
        light = 5.4*roll + 4.9*runnel + 4.*fine
        height = .54*roll + .19*runnel + .07*grain + .12*oxide - .28*pore
        rough = 106. + 61.*oxide + 14.*runnel
    elif t.key == 'eirene_lead':
        # Old, dark grey runs across the two vaults. Broad beaten patches
        # interrupt narrow, vertically drawn ridges and drain paths.
        crease = f(34, 7, x=t.x + .007*f(6))
        bruised = f(21, 16) + .23*f(47)
        oxide = .34 + .62*_fade(-.82, .99, patches + .36*crease)
        base = (87, 92, 99)
        coat = (114, 116, 120)
        light = 4.*crease - 4.*bruised + 3.*fine
        height = .66*bruised - .61*crease + .09*grain - .47*pore
        rough = 107. + 74.*oxide - 14.*crease
    elif t.key == 'sergios_lead':
        # Pale, salt-bloomed grey. Isotropic hammering tolerates the
        # changing plan and elevation projections across alternating gores.
        hammer = f(18) + .48*f(39)
        salt = _fade(.46, 1.33, f(14) + .44*f(69) + .25*grain)
        oxide = .55 + .42*_fade(-.43, .92, patches + salt)
        base = (107, 119, 121)
        coat = (142, 149, 145)
        light = 3.7*hammer + 8.*salt + 4.*fine
        height = .73*hammer + .13*fine + .29*salt - .41*pore
        rough = 121. + 47.*oxide + 17.*salt
    elif t.key == 'pantokrator_lead':
        # The Komnenian construction is recent in this setting. Smoother,
        # blue-grey sheets with little blooming and soft dressing tracks.
        beaten = f(12, 9) + .34*f(36, 16)
        swipe = f(94, 11, x=t.x + .003*f(12))
        oxide = .17 + .45*_fade(-.84, .79, patches + .15*swipe)
        base = (110, 127, 148)
        coat = (132, 147, 157)
        light = 2.7*beaten + 1.9*swipe + 2.5*fine
        height = .45*beaten + .13*swipe + .047*grain - .17*pore
        rough = 93. + 40.*oxide + 11.*swipe
    else:
        # A muted silver finish unifies the five shells. Shallow waves
        # under diffuse pale scale suit the long intersecting roofs.
        wave = f(7, 24, y=t.y + .012*f(4)) + .42*f(18, 46)
        haze = _fade(-.21, 1.48, .73*f(8) + .43*f(33) + .37*fine)
        oxide = .41 + .53*_fade(-.57, 1.24, patches + .42*haze)
        base = (128, 132, 133)
        coat = (157, 158, 157)
        light = 4.*wave + 6.*haze + 2.3*fine
        height = .64*wave + .39*haze + .081*grain - .29*pore
        rough = 106. + 53.*oxide + 14.*haze
    rgb = _rgb(base, light - 15.*pore, ((np.array(coat) - base), oxide))
    return t.pack(rgb, height, rough + 9.*fine + 14.*pore,
                  2. + 3.*abs(fine) + 22.*pore, 238. - 226.*oxide)


def _timber(t):
    # Running grain follows V, including the long axis of oriented beams.
    # Periodic knot whorls bend growth lines before the finish is applied.
    f, grain = t.field, t.grain
    wet = t.key == 'windlass'
    drift = .016*f(5, 3) + .004*f(13, 5) + .0013*f(44, 9)
    x = t.x + drift
    knot = np.zeros_like(x)
    for ux, uy, w in t.rng.uniform((0., 0., .022), (1., 1., .053), (4 if wet else 6, 3)):
        a = np.sin(tau*(t.x-ux))/tau
        b = np.sin(tau*(t.y-uy))/tau
        radius = np.hypot(np.sin(np.pi*(t.x-ux)), 2.28*np.sin(np.pi*(t.y-uy))) / (np.pi*w)
        core = np.exp(-radius*radius)
        x += core*(.65*a + .39*b)
        knot += core*(.57 + .36*np.cos(11.*radius))
    rings = .47*f(21, 4, x=x) + .41*f(37, 7, x=x)
    lines = np.cos(tau*((41. if wet else 29.)*x + .12*rings))
    ridge = _fade(.21, .97, lines)
    fibre = f(126, 11, x=x) + .41*f(203, 31, x=x)
    open_grain = _fade(1.31, 1.99, fibre - .17*rings + .25*grain)
    checks = _fade(1.14, 1.89, f(93, 7, x=x) + .23*fibre)
    cloud = f(9, 7, x=x) + .42*f(41, 7, x=x)
    light = (7.*cloud + 6.*rings + 6.4*fibre + 2.9*grain - 12.*ridge -
             28.*open_grain - 33.*knot - 22.*checks)
    height = (.09*grain + .24*fibre - .24*ridge - .59*open_grain -
              .82*checks + .38*knot + .48*rings)
    cavity = 4. + 29.*checks + 17.*open_grain + 12.*knot
    if wet:
        salt = _fade(.29, 1.42, .71*f(17, 5) + .38*fibre)
        tar = _fade(.13, 1.36, -.63*cloud + .32*f(9, 11))
        rgb = _rgb((112, 87, 63), light, ((21., 26., 31.), salt),
                   ((-28., -23., -16.), tar))
        rough = 147. + 29.*salt - 34.*tar
        height += .29*salt
    else:
        wear = _fade(-.06, 1.22, f(7, 5) + .32*fibre)
        paint = _fade(.08, .81, f(13, 4) + .24*grain - .47*wear)
        rgb = _rgb((145, 99, 62), light, ((12., 17., 21.), wear),
                   ((-21., -42., -25.), paint))
        height += .18*paint
        rough = 161. + 23.*wear - 21.*paint
    return t.pack(rgb, height, rough + 8.*grain + 14.*open_grain, cavity)


def _loom(t):
    """Fine warp/weft relief under distinct, low-contrast market weaves.
    Linen stays light enough to accept the existing six vertex dyes.
    The larger OakRed slot combines tribune panels and gate lintels.
    """
    f, grain = t.field, t.grain
    u = t.x + .0022*f(4, 5) + .00057*f(17, 8)
    v = t.y + .0028*f(6, 5) + .00043*f(12, 17)
    fade = .71*f(6) + .33*f(17) + .26*grain
    # A periodic triangle wave gives a woven diamond without UV cuts.
    def zig(a):
        return 2.*abs(a - np.floor(a + .5))
    def yarn(a, width):
        return 1. - _fade(width, width + .053, zig(a))

    if t.key == 'kathisma':
        x, y = 4.*u, 5.*v
        frame = np.maximum(yarn(x + y, .049), yarn(x - y, .049))
        inset = np.maximum(yarn(x + y + .087, .02), yarn(x - y + .087, .02))
        # Staggered quatrefoils within a lattice. The design is illustrative.
        local_x = np.sin(tau*x)
        local_y = np.sin(tau*y)
        r = np.hypot(local_x, local_y)
        petals = .41 + .16*np.cos(4.*np.arctan2(local_x, local_y))
        flower = (1. - _fade(.015, .083, abs(r - petals)))*_fade(-.1, .24, np.cos(tau*x)*-np.cos(tau*y))
        mark = np.maximum(.35*inset, np.maximum(.71*frame, flower))
        mark *= .31 + .69*_fade(-1.37, .24, fade + .38*f(76))
        base, trim, warp, weft = (139, 46, 52), (68., 80., 22.), 178, 186
    elif t.key == 'constantine_stalls':
        x, y = 3.*u, 3.*v
        lattice = np.maximum(yarn(x - y, .066), yarn(x + y, .066))
        dots = yarn(x + y + .5, .18)*yarn(x - y + .5, .18)
        mark = np.maximum(.71*lattice, dots)
        base, trim, warp, weft = (221, 211, 192), (19., 18., 21.), 134, 126
    elif t.key == 'theodosius_stalls':
        # A pair of woven stripes flanking a fine stepped border.
        band = np.maximum(yarn(3.*u + .13, .052), yarn(3.*u - .13, .052))
        steps = yarn(3.*u + .047*np.tanh(7.*np.sin(8.*v*tau)), .038)
        mark = np.maximum(.64*band, steps)
        base, trim, warp, weft = (212, 210, 202), (-31., -26., -12.), 128, 118
    elif t.key == 'bous_stalls':
        # Heavy checked awning, coarse, paired unbleached yarns.
        mark = .53*yarn(4.*u, .19) + .47*yarn(3.*v, .18)
        base, trim, warp, weft = (208, 194, 164), (-29., -34., -37.), 78, 72
    else:
        point = zig(3.*u)
        mark = np.maximum(yarn(7.*v + point, .16), .4*yarn(7.*v + point + .24, .07))
        base, trim, warp, weft = (202, 207, 187), (-24., -19., -25.), 108, 112
    x, y = u*warp, v*weft
    over = .5 + .5*np.cos(np.pi*x)*np.cos(np.pi*y)
    weave = _mix(np.cos(tau*x), np.cos(tau*y), over)
    slub = f(119, 5, x=u) + f(6, 109, y=v)
    light = 5.3*weave + 4.*slub + 5.7*fade + 2.3*grain
    rgb = _rgb(base, light, (trim, mark))
    spec = 157. if t.key == 'kathisma' else 197.
    height = (.19*weave + .04*slub + .047*grain + .16*mark)*t.w/420.
    rough = spec + 9.*fade + 10.*weave - 24.*mark + 5.*grain
    return t.pack(rgb, height, rough, 6. - 4.*weave + 2.*abs(slub))


def make(key, n):
    """Return RGB albedo, tangent-space normal, ARM, and UV repeat in metres."""
    t = _Tile(key, n)
    if key in _BONDS:
        return _masonry(t)
    if key in _MARBLE:
        return _marble(t)
    if key in ('constantine', 'marcian', 'obelisk'):
        return _igneous(t)
    if key == 'constantine_court':
        return _breccia(t)
    if key in ('seats', 'kastellion_blocks', 'galata'):
        return _limestone(t)
    if key in ('chain', 'serpents', 'galata_cap') or key.endswith('_lead'):
        return _metal(t)
    if key in ('windlass', 'gates'):
        return _timber(t)
    if key == 'track':
        return _track(t)
    if key.endswith('_stalls') or key == 'kathisma':
        return _loom(t)
    raise KeyError(key)
