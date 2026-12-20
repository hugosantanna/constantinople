"""Rest shapes and fitted eye anatomy on the district's CC0 adult rig.

Coordinates below are design controls in local millimetres relative to
the eyes. Vertices in the neck and hands, rig pivots, fitted actor slots,
and all body and pose measurements stay independent of the rest face.
"""
from math import pi, tau
import numpy as np
from scipy.interpolate import PchipInterpolator

from stonework import linear, seedfor, surfaces
from motion import LR, ease, unitrow


def tint(hexcode):
    return np.asarray(linear(hexcode))


# One complete, closed loop around each palpebral fissure on the pinned
# MPFB body (see PublicDomain/Body/source.json). Both arrays start at the
# medial corner and run to the temporal corner of the wearer's left eye.
# The other side has matching topology exactly 6,596 indices earlier.
UPPER = np.array([13360,13365,13363,13364,13369,13371,13359,13352,13353,
                  13358,13357,13356,13355,13354,13377])
LOWER = np.array([13360,13361,13362,13378,13367,13368,13370,13372,13373,
                  13374,13366,13379,13375,13376,13377])


# Jaw breadth, cheek plane, bridge projection, alar width, brow ridge,
# eyelid openness, facial height and lip volume. Neighbours between the
# main faces get their own permanent combinations from the household key.
SHAPES = {
    'SilkBuyer':   (.91, .48, .96, -.31, .81,  .05, .18, -.23),
    'Latomos':     (.76,-.27, .31,  .79, .68, -.55,-.38,  .12),
    'Pilgrim':    (-.73, .92, .94, -.28, .98, -.67, .86, -.53),
    'Dyer':       (-.84, .91, .77, -.83, .37, -.41, .34,  .26),
    'Ceramist':   (.51,-.48,-.98, -.11,-.59,  .54,-.85,  .83),
    'Seller':      (.61, .54,-.37,  .54, .31, -.29,-.22,  .68),
    'Widow':      (-.68, .86, .72, -.09, .73, -.73, .54, -.51),
    'Cloth':      (-.47, .13, .38,  .22, .37,  .16, .55,  .21),
    'Spinner':     (.31,-.39, .11,  .44, .42, -.52,-.21, -.16),
    'Cook':        (.57, .07, .47,  .21, .39, -.08,-.31, -.34),
    'Spice':       (.71, .88, .24,  .37, .84, -.49, .47,  .26),
    'Clerk':      (-.32, .77, .49, -.61, .72, -.18, .39, -.02),
}

# Cheek fullness, mouth width, brow thickness, arch rise, outer tilt
# and chin taper. A broad jaw does not imply hollow or high cheeks.
EXPRESSION = {
    'SilkBuyer': (.36, .11, .81, .56, .21, -.48),
    'Latomos':   (.29,-.11, 1.1, .87,-.36, -.71),
    'Pilgrim':   (-.84,-.11, 1.2, .52,-.78, .39),
    'Dyer':      (.11, .27, .88, 1.18, .27, .74),
    'Ceramist':  (.91, -.74, .93, .61, -.28, .29),
    'Seller':    (.63, .75, 1.16, .71, .44, -.39),
    'Widow':     (-.77,-.31, .74, .83,-.84, .62),
    'Spinner':   (.92, .52, .87, 1.14,-.16,-.61),
    'Cook':      (.84, .61, 1.12, .62,-.47,-.79),
    'Spice':     (.19, .69, .97, .63, .53, .09),
}


def heights(o):
    """Landmarks on the pinned base, from the chin to the bridge.

    The lip seam, the underside of the nose and the tip can differ by
    over a centimetre between heads of the same height. Register them
    independently of stature before placing colour, age and beard roots.
    """
    v = (o.a.V[:, 2] - np.mean(o.a.eye, axis=0)[2]) * (1000. / o.k)
    chin, upper, lower, root, tip = v[[5162, 474, 523, 317, 294]]
    anchors = [-120., chin, (upper + lower) * .5, root, tip, -12., 0., 72.]
    metric = [-120., -97., -65.8, -45., -34., -12., 0., 72.]
    assert min(np.diff(anchors)) > 1., (o.name, anchors)
    return anchors, metric


def landmarks(o):
    guide = (heights(o), int(o.cut.male), o.cut.phase) if o.cut.street else None
    return np.mean(o.a.eye, axis=0), o.k, guide


def chart(x, z, guide):
    """Keep control lines registered, vary smaller marks by wearer."""
    anchors, tile, phase = guide
    X = x * 1000.
    Z = np.interp(z * 1000., *anchors)
    eye = np.exp(-((abs(X) - 31.) / 18.) ** 2 - (Z / 12.) ** 2)
    lip = np.exp(-(X / 24.) ** 2 - ((Z + 65.) / 8.) ** 2)
    strength = 1. - .84 * eye - .83 * lip
    X += 1.41 * np.sin(.092 * Z + phase) * strength
    Z += 1.13 * np.cos(.141 * X + phase) * strength
    u = .5 * (tile + np.clip(.5 + X / 194., .003, .997))
    return np.column_stack([u, np.clip(.358 - Z / 194., .003, .997)])


def shape(o):
    """Sculpt the planes of the bare face before fitting hair and eyes."""
    cut, a = o.cut, o.a
    if not cut.street:
        return
    rng = np.random.default_rng(seedfor('relief/' + o.name))
    cut.age = float(ease((a.years - 24.) / 44.))
    cut.male = a.gender == 'male'
    age = cut.age
    key = o.skin + '_Street_Near'
    surfaces[key] = dict(surfaces[o.skin], relief=True, rough=.887,
                         streetRelief='StreetExpression01')
    o.skin = key
    genes = SHAPES.get(o.name, rng.uniform(-.76, .84, 8))
    jaw, cheek, nose, wing, ridge, lid, height, lips = genes
    expression = EXPRESSION.get(o.name, rng.uniform(
        [-.71, -.64, .72, .54, -.59, -.57], [.74, .74, 1.18, 1.17, .59, .73]))
    fullness, span, cut.thickness, cut.rise, cut.tilt, taper = expression
    cut.ridge = ridge
    cut.lids = lid
    cut.skin_tint = rng.uniform(.912, .99)
    cut.corners = cut.smile * 2.2 - .73 * age
    # Only the surface of the face changes. Keep the measured original
    # openings of the mouth and the eyes continuous through the sculpt.
    V = (a.V - np.mean(a.eye, axis=0)) * (1000. / o.k)
    x, y, z0 = V.T
    z = np.interp(z0, *heights(o))
    ax = abs(x)
    front = ease((y + 65.) / 71.)
    jawline = ease((y + 91.) / 88.)
    asym = np.tanh(x / 17.) * cut.slant
    sign = np.tanh(x / 8.)

    def area(X, Z, width, depth):
        return np.exp(-((ax - X) / width) ** 2 - ((z - Z) / depth) ** 2)

    contour = area(52., -74., 23., 30.) * jawline
    jowl = area(38., -73., 18., 23.) * jawline
    apple = area(39., -38., 22., 25.) * front
    chin = area(9., -96., 23., 17.) * front
    socket = area(32., 0., 19., 13.) * front
    temple = area(62., 12., 11., 21.) * jawline
    ridge_line = area(29., 13., 21., 8.) * front
    bone = area(45., -20., 18., 16.) * front
    hollow = area(44., -49., 15., 19.) * front
    bridge = area(0., -17., 9., 24.) * front
    bulb = area(0., -34., 10., 9.) * front
    nostril = area(11., -36., 6., 7.) * front
    mouth = area(0., -65., 23., 10.) * front
    corners = area(22., -65., 12., 10.) * front
    lipline = area(0., -66., 21., 2.9) * front
    cupid = area(5., -59., 5.6, 3.6) * front
    lower_lip = area(3., -71., 16., 4.3) * front
    # Tension follows an arc from the side of the nose past the mouth.
    p = ease((-z - 28.) / 48.)
    crease = np.exp(-((ax - 15.8 - 12. * p ** .58) / 3.6) ** 2)
    crease *= ease((-z - 29.) / 12.) * ease((z + 80.) / 18.) * front
    eye_x = abs(a.eye[0][0]) * 1000. / o.k
    eye_dx = ax - eye_x
    opening = np.exp(-(eye_dx / 13.) ** 4 - ((z + 2.) / 8.6) ** 4) * front
    lid_center = -2.7 if cut.male else -1.3
    upper = opening * ease((z - lid_center) / 3.5)
    lower = opening * ease((lid_center - z) / 3.7)
    eye_bag = area(32., -10.8, 16., 4.8) * front
    dx = 5.6 * jaw * contour + 2.6 * cheek * bone
    dx += 1.85 * jaw * chin + 2.1 * wing * nostril - (1. + age) * temple
    dx += .92 * corners * (lips + .61 * cut.smile) - .77 * hollow * cheek
    dx += eye_dx * .038 * opening
    dx += fullness * (4.31 * apple + 2.91 * jowl) - taper * (2.98 * chin + 2.67 * jowl)
    dx += 3.78 * span * corners
    dy = (2.5 * ridge + .77) * ridge_line - .45 * ridge * socket
    dy += (1.73 * cheek + .91) * bone - (.73 + 1.87 * cheek + 1.8 * age) * hollow
    dy += 3.41 * nose * bridge + 1.98 * nose * bulb + .96 * wing * nostril
    dy += 1.21 * eye_bag * (.34 + age) + .61 * lower + 1.31 * upper
    dy += (1.36 * lips + .84) * mouth - .92 * lipline
    dy += fullness * (4.9 * apple + 1.91 * jowl) + 1.1 * lips * cupid
    dy += lower_lip * (1.15 * lips + .41) + .91 * taper * chin
    dy += 2.23 * jaw * chin - .74 * corners * cut.smile
    dy -= (.36 + .98 * age + .43 * max(cut.smile, 0.)) * crease
    dz = -5.36 * height * (chin + .53 * contour) - 1.51 * nose * bulb
    dz -= 1.55 * age * (contour + hollow) + .41 * eye_bag
    dz += corners * (cut.corners + .71 * asym) + .113 * lips * (z + 65.) * mouth
    dz += ridge_line * (.79 * asym + cut.arch * 471.)
    dz += upper * (.43 + .82 * lid - .37 * age + .26 * asym)
    dz += lower * (.19 - .29 * lid) + (.21 * cheek + .18) * opening * (eye_dx / 10.)
    dz += (.78 * lips + .41) * cupid - (1.32 * lips + .21) * lower_lip
    dz += eye_bag * (.37 * fullness - .73 * age) - .94 * fullness * apple
    a.V = a.V + np.column_stack([dx * sign + .71 * bridge * cut.slant,
                                  dy, dz]) * (o.k * .001)


def eyelid_weight(o, v, i):
    """Use the same motion field on skin, wet line and eyelash roots."""
    g = LR[i][1]
    x, y, z = ((v - o.a.eye[i]) / o.k).T
    if o.cut.street:
        # Resolve the original 33-degree blink against the shaped eyelids.
        # A fixed falloff lets the lower lid descend with the upper on
        # wide-eyed faces. Interpolate each actual gap along the upper rim.
        up, lo = [(p - o.a.eye[i]) / o.k for p in rims(o, i)]
        us = np.argsort(g * up[:, 0])
        ls = np.argsort(g * lo[:, 0])
        above = np.interp(x * g, g * up[us, 0], up[us, 2])
        below = np.interp(x * g, g * lo[ls, 0], lo[ls, 2])
        depth = np.interp(x * g, g * up[us, 0], up[us, 1])
        gap = np.maximum(0., above - below)
        travel = depth * np.sin(np.radians(33.)) + above * (1. - np.cos(np.radians(33.)))
        closing = np.clip((gap + .00024) / np.maximum(.003, travel), 0., 1.)
        t = closing * ease((z - below) / np.maximum(.00039, gap * .82))
        t *= ease((.0107 + above - z) / .0107) * ease((y - .003) / .006)
        t *= ease((np.min(up[us, 0] * g) * -1. + x * g + .0004) / .0011)
        t *= ease((np.max(up[us, 0] * g) - x * g + .0004) / .0011)
        return t
    t = np.clip(1. - ((x - g * .00136) / .01515) ** 2, 0., 1.)
    t *= np.clip((y - .001) / .009, 0., 1.)
    t *= np.clip((z + .0047) / .004, 0., 1.) * np.clip((.0109 - z) / .009, 0., 1.)
    return t


def rims(o, i):
    return (o.a.V[UPPER - i * 6596], o.a.V[LOWER - i * 6596])


def cheek_surface(o, v, w, uv, f, n):
    """Round long edges along the jaw, temple and cheek.

    Split only the marked edges on both neighbouring triangles. Project
    their new midpoint toward the endpoint tangent planes. The densely
    authored lip and lid loops retain the original rig attachment.
    """
    sides = np.stack([f, np.roll(f, -1, axis=1)], axis=2)
    edges, ids = np.unique(np.sort(sides.reshape(-1, 2)), axis=0, return_inverse=True)
    a, b = edges.T
    mid = (v[a] + v[b]) * .5
    x, y, z = ((mid - np.mean(o.a.eye, axis=0)) / o.k).T
    d = v[b] - v[a]
    mark = (abs(x) < .071) & (y > -.043) & (z > -.109) & (z < .067)
    mark &= np.linalg.norm(d, axis=1) > .00428 * o.k
    mark &= np.sum(n[a] * n[b], axis=1) < .9991
    mark &= (abs(abs(x) - .031) > .016) | (abs(z) > .0085)
    a, b, d = a[mark], b[mark], d[mark]
    offset = (np.sum(d * n[b], axis=1)[:, None] * n[b] -
              np.sum(d * n[a], axis=1)[:, None] * n[a])
    points = mid[mark] + .109 * offset
    mids = np.full(len(edges), -1, dtype=np.int32)
    mids[mark] = len(v) + np.arange(len(points))
    mids = mids[ids.reshape(f.shape)]
    count = (mids >= 0).sum(axis=1)
    faces = [f[count == 0]]
    for i in range(3):
        A, B, C = np.roll(f, -i, axis=1).T
        AB, BC, CA = np.roll(mids, -i, axis=1).T
        one = (count == 1) & (AB >= 0)
        two = (count == 2) & (CA < 0)
        three = count == 3
        faces.append(np.column_stack([A, AB, C])[one | two])
        faces.append(np.column_stack([AB, B, C])[one])
        faces.append(np.column_stack([AB, BC, C])[two])
        faces.append(np.column_stack([AB, B, BC])[two | three])
    faces.append(mids[count == 3])
    return (np.vstack([v, points]), np.vstack([w, .5 * (w[a] + w[b])]),
            np.vstack([uv, .5 * (uv[a] + uv[b])]), np.vstack(faces),
            np.vstack([n, unitrow(n[a] + n[b])]))


def optical_fit(o, i):
    """The eye target in the source model is a pivot behind the globe.

    Fit the cornea to the actual corners and the centre of the opening,
    independently for each rest face. Keep the pupil off the lower lid.
    """
    eye = o.a.eye[i]
    upper, lower = [(r - eye) * (1000. / o.k) for r in rims(o, i)]
    side = LR[i][1]
    cx = (upper[0, 0] + upper[-1, 0]) * .5
    top = np.mean(upper[7:9], axis=0)
    bottom = np.mean(lower[6:8], axis=0)
    cz = .52 * top[2] + .48 * bottom[2]
    depth = .54 * top[1] + .46 * bottom[1] - .93
    return np.array([cx + .13 * side, depth, cz])


def relief_strength(o, v):
    """A separate low-frequency strength field for age and expression.

    The existing colour alpha stores it without additional bone influences
    or texture lookups. Pores and lip ridges remain visible on young faces.
    """
    x, _, z = ((v - np.mean(o.a.eye, axis=0)) * (1000. / o.k)).T
    z = np.interp(z, *heights(o))
    a = abs(x)
    centre = np.exp(-((a - 11.) / 24.) ** 2 - ((z + 38.) / 37.) ** 2)
    lip = np.exp(-(a / 22.) ** 2 - ((z + 65.) / 9.) ** 2)
    orbit = np.exp(-((a - 30.) / 19.) ** 2 - (z / 10.) ** 2)
    mask = .44 + .48 * o.cut.age + .15 * centre + .28 * lip + .19 * orbit
    mask *= 1. - .41 * ease((z - 20.) / 16.) * (1. - o.cut.age)
    return np.rint(255. * np.clip(mask, 0., 1.)).astype('u1')


def expression_chart(path, n=1024):
    """Two original skin tiles, one texture pair and one material family."""
    from finishes import writeimage
    tiles = [expression_tile(n, male) for male in (False, True)]
    for suffix, fields in zip(('_M', '_N'), zip(*tiles)):
        writeimage(path / ('StreetExpression01' + suffix + '.png'), np.hstack(fields))


def expression_tile(n, male):
    """Fine skin relief in millimetres, independent of the bakery maps.

    UV1 follows the expression and has no ears or scalp seam. On UV0,
    tangent X points toward the chin and Y toward the viewer's right.
    The gently changing planes and major folds live on the head mesh.
    The chart adds reflected colour, warmth, roughness and two slopes.
    """
    from finishes import noise
    rng = np.random.default_rng(184561 + int(male))
    v, u = np.mgrid[0:n, 0:n].astype('f') / n
    x, z = (u - .5) * 194., (.358 - v) * 194.
    a = abs(x)
    region = ease((72. - a) / 11.) * ease((66. - z) / 8.) * ease((z + 111.) / 17.)
    # Distinct scales for blood supply, sun exposure, pores and fine dry
    # skin. Sparse blemishes share the relief of enlarged pores.
    broad = noise(n, 16, rng)
    mottled = noise(n, 64, rng)
    dust = noise(n, 128, rng)
    grain = noise(n, 256, rng)
    skin = noise(n, 512, rng)
    grit = rng.standard_normal((n, n), dtype='f')
    pores = np.clip(.64 * skin + .27 * grit + .57 * grain - .71, 0., 1.6)
    spots = np.clip(.83 * dust + .38 * mottled + .217 * grain - 1.19, 0., 1.57)
    h = z + .23 * broad + .092 * mottled + .06 * dust
    b = a + .24 * broad + .12 * mottled + .12 * dust

    def area(X, Z, width, depth):
        return np.exp(-((b - X) / width) ** 2 - ((h - Z) / depth) ** 2)

    def ridge(d, w):
        return np.exp(-(d / w) ** 2)

    # An upper orbital fold and a tear trough. Crow's feet diverge from
    # the lateral canthus and the trough grades into the cheek.
    c = (b - 31.2) / 14.6
    side = ease((b - 15.5) / 6.7) * ease((46.8 - b) / 6.4)
    lid = side * ridge(h - 6.7 + 4.87 * c * c - 1.53 * c, .74)
    trough = side * ridge(h + 12.03 - 4.61 * c * c - .47 * c, 1.03)
    bag = side * ridge(h + 9.61 - 3.84 * c * c - .32 * c, .61)
    crow = 0.
    for slope, j in ((-.73, -3.), (-.38, -2.11), (-.071, -1.6), (.41, -.73)):
        crow += area(49., -2., 5.51, 7.3) * ridge(h - j - slope * (b - 44.), .49)
    eye = area(29., -3., 18., 7.4)
    brow = area(31., 13.6, 21., 5.7)
    tear = area(22., -10., 5.7, 5.31)
    rows = 0.
    for height, phase in ((26.3, .14), (33.2, .91), (39.9, 1.36), (45.4, .71)):
        offset = 1.46 * np.cos(.132 * x + phase) + .61 * np.sin(.219 * x)
        rows += area(14., height, 24., 11.) * ridge(h - height - offset, .62)
    furrow = ridge(b - 3.48 - .237 * (h - 13.), .81) * area(5., 16.9, 4.2, 8.)
    # Compression beside the nose extends past the corners of the lips.
    p = ease((-h - 30.) / 53.) ** .54
    fold = ridge(b - 15.1 - 13.1 * p, 1.13) * ease((-h - 32.) / 11.) * ease((h + 78.) / 16.)
    wing = ridge(b - 14.6 + .117 * (h + 34.) ** 2, 1.01) * area(12., -35., 5., 6.7)
    nose = area(1., -31., 14., 15.)
    philtrum = area(0., -51., 2.67, 6.7)
    border = area(21.3, -66.3, 2.8, 2.91)
    lip = area(5., -65.6, 14.8, 6.8)
    split = ridge(z + 65.91 - .9 * np.sin(.19 * a) + .18 * dust, .77) * ease((20.4 - b) / 6.)
    chin = area(2., -77.9, 11.9, 1.77)
    cheek = area(43., -24., 22., 17.)
    lipgrain = lip * np.sin(5.2 * x + .051 * x * (h + 65.) + .54 * grain + .61 * dust)
    grainy = .54 + .16 * cheek + .51 * nose + .24 * area(6., 22., 25., 16.)
    freckles = .17 + .69 * cheek + .72 * area(16., -18., 17., 11.)
    beard = 0.
    if male:
        jaw = ease((-h - 84. + 1.03 * b - 7.6 * np.sin(.067 * b)) / 11.)
        jaw *= 1. - .93 * area(4., -68., 20., 11.)
        upper = area(10., -53., 11., 5.1)
        grainy += .32 * jaw + .23 * upper + .11
        # Fine dark follicles continue under the hand-combed beard. Keep
        # this tone subtle on a shaved jaw and clear of the mouth.
        beard = (jaw + upper) * np.clip(.89 * grain + .32 * skin - .53, 0., 1.43)
    # Broken short lines, directed away from the orbit and down the lip.
    cross = .91 * grain + .14 * grit + .37 * dust
    field = np.cos(.323 * h + .23 * b + mottled) + .46 * dust + .29 * cross
    cracks = np.exp(-23. * field ** 2)
    broken = np.clip(.87 + .21 * mottled + .12 * dust, .14, 1.13)
    relief = .66 * fold + .88 * lid + .623 * trough + .44 * bag + .61 * wing
    relief += .47 * chin + .48 * furrow + .79 * border + .34 * rows + .47 * crow
    relief *= broken
    density = .286 * relief + .226 * tear + .226 * eye + .197 * brow
    density += .264 * split + .122 * philtrum + .199 * area(8., -40.6, 9., 3.8)
    density += .173 * spots * freckles + .154 * pores * grainy + .24 * beard
    density += .046 * broad + .034 * mottled + .048 * dust + .056 * grain + .032 * skin
    flush = .153 * cheek + .191 * nose + .26 * lip + .076 * spots * freckles + .104 * tear
    flush += .039 * mottled + .024 * dust + .037 * grain
    smooth = .231 * nose + .19 * lip + .102 * area(0., 21., 31., 26.) - .172 * relief
    smooth += .071 * mottled - .124 * pores * grainy + .091 * skin - .096 * grain
    smooth -= .101 * beard
    mask = np.dstack((.14 + density * region, .19 + flush * region, .42 + smooth * region))
    sag = -2.13 * relief - .29 * split + .152 * broad + .177 * mottled + .128 * lipgrain
    sag += grainy * (.186 * dust + .196 * grain - .421 * pores + .061 * grit)
    sag -= .19 * cracks * grainy + .47 * beard
    sag *= region
    nx = .837 * (np.roll(sag, 1, 0) - np.roll(sag, -1, 0))
    ny = .837 * (np.roll(sag, -1, 1) - np.roll(sag, 1, 1))
    slopes = np.stack([nx, ny, np.ones_like(v)], axis=-1)
    return mask * 255., 127.5 + unitrow(slopes) * 127.5


def iris_chart(path, n=512):
    """An original radial chart. One disc spans 31 mm of the eye surface.

    The iris has separated fibres, a warm collarette and a narrow limbus.
    Geometry carries each resident's own iris colour. Neutral corners also
    keep the uncharted eye parts, pins and existing fitted actors intact.
    """
    from finishes import writeimage
    rng = np.random.default_rng(761894)
    v, u = np.mgrid[0:n, 0:n].astype('f') / n
    x, y = (u - .5) * 31., (.5 - v) * 31.
    radial = np.hypot(x, y)
    phi = np.arctan2(y, x)
    ripple = .034 * np.sin(13. * phi) + .052 * np.cos(28. * phi)
    r = radial + ripple * ease((radial - 2.) / 1.23)
    d = phi + .011 * np.sin(13. * phi + 1.4 * r) + .006 * np.sin(16. * phi - r)
    strand = sum(np.sin(i * d + rng.uniform(0., tau)) * a for i, a in
                 ((35, .37), (59, .48), (93, .39), (131, .29), (157, .21)))
    pigment = .69 + .23 * strand + .09 * np.cos(7. * d)
    pupil = 1. - ease((r - 1.89) / .28)
    edge = ease((r - 5.14) / .37)
    fleck = np.exp(-((r - 2.93 - .163 * np.sin(19. * d) - .12 * strand) / .24) ** 2)
    brown = np.array([255., 201., 126.], 'f')
    tinting = pigment[:, :, None] * np.array([243., 242., 234.], 'f')
    tinting += .37 * fleck[:, :, None] * brown
    tinting *= (1. - .57 * edge)[:, :, None]
    dark = np.array([51., 49., 52.], 'f')
    tinting = tinting * (1. - pupil[:, :, None]) + pupil[:, :, None] * dark
    transition = ease((r - 5.74) / .39)
    sclera = np.array([239., 228., 220.], 'f')
    rim = np.exp(-((r - 5.97) / .43) ** 2)
    white = sclera[None, None, :] * (1. - .23 * rim)[:, :, None]
    # Peripheral capillaries. The upper lid shadow follows the geometry.
    vein = np.exp(-(np.sin(phi * 25. + 1.7 * np.sin(r * 1.4 + 8. * phi)) / .099) ** 2)
    white *= 1. - (.14 * vein * ease((r - 6.7) / 4.))[:, :, None] * [.17, 1., .71]
    RGB = tinting * (1. - transition[:, :, None]) + white * transition[:, :, None]
    RGB += rng.normal(0., 2., r.shape)[:, :, None]
    RGB[radial > 14.] = 255.
    writeimage(path / 'EyeGlass_C.png', RGB)


def eye(o, i):
    """Ellipsoid at the original globe pivot with a shallow corneal bulge."""
    s, g = LR[i]
    k = o.k
    cx, depth, cz = optical_fit(o, i)
    helper = o.a.V[np.unique(o.a.quads('helper' + s.replace('_', '-') + '-eye'))]
    radius = np.ptp(helper, axis=0) * (500. / k)
    # Sample densely through the transparent-to-opaque limbal transition.
    # Keep the lid perimeter smooth but spend few triangles behind the eye.
    ring = np.array([.012, 1.95, 3.2, 4.6, 5.4, 5.77, 6.04, 6.64, 7.92,
                     10., 12., 13.6, 14.7, 15.1, 15.46], dtype='f')[:, None]
    theta = np.arange(40)[None, :] * (tau / 40)
    trace = np.arcsin(np.minimum(1., ring / 15.49))
    trace = np.vstack([trace, np.array([[1.59], [1.97], [2.6], [3.135]])])
    r = 15.49 * np.sin(trace)
    face = 1. - ease((trace - .44) / .89)
    x = r * np.cos(theta) * (radius[0] / 15.42) + cx * face
    z = r * np.sin(theta) * (radius[2] / 14.21) + cz
    corner = ease((trace - .33) / .627)
    center = np.hypot(x - cx, z - cz)
    dome = .633 * np.clip(1. - (center / 6.03) ** 2, 0., 1.) ** 1.64
    # Fit the asymmetric tear duct only beyond the pupil. Carrying that
    # tilt through the cornea can aim two highlights in opposite directions.
    outer = (1. - corner) * ease((center - 3.61) / 7.4)
    y = depth * np.cos(trace) + dome - .049 * cx * (x - cx) * outer
    vertex = o.a.eye[i] + (.001 * k) * np.stack((x, y, z), axis=-1)
    # A little extra iris chroma survives the upper-lid shadow. Avoid
    # bright white sclera in shade, including the outside of the globe.
    iris = o.eyes * 1.73 + tint(0x28201a)
    iris *= np.array([.94, 1., 1.08])
    # The dark limbus is painted on the chart. Vertex colours span its
    # edge so a lower LOD retains the silhouette without the full texture.
    white = tint(0xdad2c6)
    sclera = ease((center - 5.51) / .74)
    color = iris + (white - iris) * sclera[:, :, None]
    upper = ease((z - cz + 1.2) / 5.7)
    sides = ease((abs(x - cx) - 6.) / 6.)
    color *= np.clip(.863 - .424 * upper - .32 * sides, .22, 1.)[:, :, None]
    color *= 1. - ((1. - face) * .37)[:, :, None]
    uv = .5 + np.stack([x - cx, cz - z], axis=-1) / 31.
    uv = np.clip(uv, .004, .996)
    uv = np.concatenate([uv, uv[:, :1]], axis=1)
    o.sheet('Iris', vertex, 'globe' + s, color, uv=uv, tag='cornea')


def eyelids(o, i):
    """A wet lower rim, lid shadow and curved lashes rooted on the mesh."""
    s, g = LR[i]
    k = o.k
    top, lower = rims(o, i)
    rng = np.random.default_rng(seedfor(o.name + '/lash' + s))
    head, lid = o.rig.weight('head'), o.rig.weight('lid' + s)

    def path(points, steps):
        # A smooth arc through the real corners includes the tear duct.
        d = np.r_[0., np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
        line = PchipInterpolator(d / d[-1], points, axis=0)(np.linspace(0., 1., steps))
        w = head + eyelid_weight(o, line, i)[:, None] * (lid - head)
        return line, w

    line, w = path(lower, 24)
    u = np.linspace(0., 1., len(line))
    arc = np.sin(pi * u)
    line[:, 1] += .00043 * k
    o.tube('Iris', line, w, k * (.000054 + .000183 * arc), 0xb17869, 4, tag='tear')
    top, w = path(top, 27)
    u = np.linspace(0., 1., len(top))
    arc = np.sin(pi * u)
    top[:, 1] += k * (.00089 + .00061 * arc)
    top[:, 2] += k * .00047
    o.tube('Lock', top, w, k * (.000094 + .000411 * arc), o.hair * .48, 4, tag='lashes')
    t = np.linspace(0., 1., 4)
    for j in range(5, len(top) - 1):
        length = (.0029 if o.cut.male else .0038) * rng.uniform(.71, 1.21)
        points = top[j] + k * length * np.stack([t * g * (.21 + .58 * u[j]), t,
                                                  .72 * t ** 2 - .34 * t], axis=-1)
        o.tube('Lock', points, w[j], k * np.array([.000145, .000162, .000095, .000019]),
               o.hair * .53, n=3, tag='lashes')


def strands(o, paths, outward, radii, pigment, tag, scale=.047):
    """Tapered hair strips following surface flow, grouped by groom.

    Retain each strip's own edge and tip in the near view. The normal
    varies across the fibre to break up flat highlights. Normal direction
    follows the skin, including curls at the jaw and ends of fine wisps.
    """
    count, steps, _ = paths.shape
    tangent = unitrow(np.gradient(paths, axis=1))
    wide = unitrow(np.cross(tangent, outward))
    front = unitrow(np.cross(wide, tangent))
    sides = np.array([-1., 1.])[None, None, :, None]
    position = paths[:, :, None] + sides * (wide * radii[:, :, None])[:, :, None]
    normal = unitrow(front[:, :, None] + .29 * sides * wide[:, :, None])
    idx = np.arange(count * steps * 2).reshape(count, steps, 2)[:, :-1, 0].ravel()
    faces = np.vstack([np.column_stack((idx, idx + 1, idx + 2)),
                       np.column_stack((idx + 1, idx + 3, idx + 2))])
    uv = np.empty((count, steps, 2, 2))
    uv[:, :, :, 0] = (np.arange(count)[:, None, None] * .1731 % 1. +
                      radii[:, :, None] * np.array([-1., 1.]) / scale)
    uv[:, :, :, 1] = np.linspace(0., .38, steps)[None, :, None]
    shade = np.broadcast_to(pigment[:, :, None, :], position.shape)
    o.emit('Lock', position, 'head', uv, faces, shade, normal, tag=tag)


def brows(o):
    """Fine brushed brow hairs projected onto the orbital ridge."""
    cut, k = o.cut, o.k
    rng = np.random.default_rng(seedfor(o.name + '/brows'))
    for i, (_, side) in enumerate(LR):
        eyelids(o, i)
        eye = o.a.eye[i]
        n = 159 if cut.male else 119
        # The inner brow is more upright. From the peak outward hairs
        # follow the bony arc and thin to a scattered, soft tip.
        u = (np.arange(n)[:, None] + rng.random((n, 1))) / n
        t = np.linspace(0., 1., 4)[None, :]
        reach = (.041 if cut.male else .0387) + rng.uniform(-.0022, .0017)
        advance = (.00157 + .0048 * u) * rng.uniform(.69, 1.37, (n, 1))
        s = u + t * advance / reach
        x = side * (-.0189 + s * reach)
        z = (.0124 if cut.male else .0134) + (.0031 if cut.male else .0042) * cut.rise * np.sin(pi * (s - .09))
        z += cut.arch * (1. - s * .86) + side * cut.slant * .00086 - .0032 * s ** 3
        z += .0041 * cut.tilt * (s - .28) - .00118 * cut.age
        half = (.00227 + .00077 * np.sin(pi * u)) * (1. - .39 * u)
        half *= cut.thickness * (1.11 if cut.male else .89)
        scatter = rng.normal(-.11, .49, (n, 1))
        z += half * (scatter + (t - .47) * (1.74 - 1.61 * u) + .34 * np.sin(pi * t))
        roots = eye + k * np.stack((x, 0. * x + .092, z), axis=-1)
        roots[:, :, 1] -= o.cast(roots, [0., -1., 0.])
        roots[:, :, 1] += k * (.00021 + .00041 * np.sin(pi * t) + .00038 * t)
        outward = np.stack([side * np.maximum(0., s - .28), np.ones_like(x), .12 + 0. * x], axis=-1)
        radius = .00021 * k * rng.uniform(.64, 1.31, (n, 1)) * (1. - .43 * u ** 2)
        radius *= cut.thickness * (.51 + .49 * ease(u / .19))
        radius = radius * np.array([.7, 1.03, .73, .048])
        colour = o.hair * rng.uniform(.67, 1.93, (n, 1, 1)) * (1.31 - .48 * cut.age)
        strands(o, roots, outward, radius, colour, 'brows')


def beard_field(o, vertices):
    """A continuous density field across the cheek, jaw and sideburn.

    Return the chin and moustache densities separately. The border clears
    the cartilage of the ear, the lower lip and the base of the nose.
    """
    x, y, z = ((vertices - np.mean(o.a.eye, axis=0)) * (1000. / o.k)).T
    z = np.interp(z, *heights(o))
    a = abs(x)
    turn = a + np.clip(-y - 21., 0., 29.) * .28
    edge = np.interp(turn, [0., 8., 16., 21., 26., 34., 43., 53., 60., 65., 68., 74.],
                     [-73., -77., -79., -70., -63., -55., -51., -41., -27., -8., 3., 11.])
    edge += 1.91 * np.sin(.19 * x + o.cut.phase) + 1.18 * np.cos(.31 * x + z * .047)
    hairline = ease((edge - z + 4.) / 13.)
    side = ease((y + 49. + 9. * ease((-z - 44.) / 37.)) / 11.)
    jaw = ease((z + 119. + .26 * y) / 17.) * side
    beard = hairline * jaw * ease((74. - a) / 6.)
    # Angle the upper lip down from each nostril. Leave a gap at
    # the philtrum and skin visible between lip and moustache.
    brow = -45.6 - .018 * (a - 3.7) ** 2
    base = -58.2 - .016 * (a - 2.1) ** 2
    moustache = ease((brow - z) / 3.9) * ease((z - base) / 2.8)
    moustache *= ease((a + .6) / 4.) * ease((26. - a) / 4.6) * ease((y - 9.) / 8.)
    return beard, moustache


def whiskers(o, size=0.):
    """Root the groom on the actual skin triangles of each dressed model.

    Build the full beard as overlapping locks and lift finer curled ends
    clear of them. No closed shell between the ear, mouth and chin.
    """
    if not o.cut.male:
        return
    rng = np.random.default_rng(seedfor(o.name + '/jaw'))
    ix = o.pieces['visible'][0]
    mat, v, w, tex, f, color, normal = o.buffers[ix]
    density, upper = beard_field(o, v)
    shade = np.maximum(density, upper)
    if size:
        base = .73 - .29 * o.cut.age
    else:
        base = rng.uniform(.08, .19)
    pigment = color * (1. - shade[:, None] ** .61 * base * [1., .84, .78])
    o.buffers[ix] = (mat, v, w, tex, f, pigment, normal)
    candidates = f[shade[f].max(axis=1) > .014]
    triangle = v[candidates]
    area = np.linalg.norm(np.cross(triangle[:, 1] - triangle[:, 0],
                                   triangle[:, 2] - triangle[:, 0]), axis=1)

    def sample(field, count):
        mass = area * field[candidates].mean(axis=1)
        choice = rng.choice(len(mass), count, p=mass / mass.sum())
        face = candidates[choice]
        bary = rng.dirichlet([1., 1., 1.], count)
        pt = (v[face] * bary[:, :, None]).sum(axis=1)
        axis = unitrow((normal[face] * bary[:, :, None]).sum(axis=1))
        q = (bary * field[face]).sum(axis=1)
        return pt, axis, q

    k = o.k * .001
    centre = np.mean(o.a.eye, axis=0)

    def hair(count, steps, moustache=False, fine=False):
        roots, n, q = sample(upper if moustache else density, count)
        xyz = (roots - centre) / k
        x, y, z = xyz.T
        side = np.tanh(x / 7.)
        across = abs(x)
        t = np.linspace(0., 1., steps)[None, :]
        u = np.sin(pi * t)
        length = rng.uniform(.72, 1.22, count) * (.48 + .52 * q)
        phase = .266 * x + .179 * z + .21 * y + rng.uniform(-1., 1., count)
        twist = .58 * np.sin(phase[:, None] + 4.1 * t) * u
        wave = .61 * np.sin(.24 * x[:, None] + 6.7 * t - .52) * u
        spread = rng.normal(0., 1., count)
        if not size:
            reach = length * rng.uniform(.48, 1.39, count)
            dx = .29 * spread[:, None] * t
            dy = .29 * wave
            dz = -reach[:, None] * t
            lift = .14 + .58 * t + .12 * wave
            width = .117
        elif moustache:
            # Short vertical hairs inside, the outer third flows down and
            # around the corner of the mouth, merging with the cheek.
            reach = length * (7.9 + .37 * across) * (.86 + size * .39)
            dx = side[:, None] * reach[:, None] * (.76 * t + .131 * u) + .34 * twist
            dy = -.22 * across[:, None] * t * t
            dz = -reach[:, None] * (.46 * t + .451 * t * t) + .53 * wave
            lift = .17 + 2.3 * u + 3.7 * t + .51 * twist
            width = .71
        else:
            chin = ease((-z - 68.) / 38.) * ease((62. - across) / 45.)
            reach = length * (11.3 + (14.1 + 27.1 * chin) * size)
            dx = (-.14 * side + .066 * spread)[:, None] * reach[:, None] * t
            dx += (1.3 + size) * twist + size * wave * 1.42
            dy = (-.17 + .32 * chin)[:, None] * reach[:, None] * t + .81 * wave
            dz = -reach[:, None] * t + .67 * twist
            lift = .23 + size * (2.1 * u + 4.2 * t) + 2.23 * u + 1.05 * wave
            width = .957 + .243 * size
        outward = n.copy()
        outward[:, 2] *= .49
        outward[:, 1] += .25
        outward = unitrow(outward)
        if size and fine:
            lift = lift * 1.33 + .56 * t + .83 * u
            width *= .31
        curve = np.stack([dx, dy, dz], axis=-1)
        paths = roots[:, None] + k * (curve + outward[:, None] * lift[:, :, None])
        widths = width * k * (.41 + .59 * q) * rng.uniform(.67, 1.41, count)
        radius = widths[:, None] * np.interp(t, [0., .23, .54, 1.], [.24, 1., .77, .029])
        value = rng.uniform(.62, 1.62, (count, 1, 1))
        grey = rng.random(count) < (.017 + .211 * o.cut.age)
        color = np.broadcast_to(o.hair, (count, 3)).copy()
        color[grey] = .69 * color[grey] + .31 * tint(0x857c70)
        if o.cut.age > .51:
            color = color * (1. - .48 * o.cut.age) + np.mean(color, axis=1)[:, None] * .48 * o.cut.age
        if not size:
            value *= 1.6
        shade = color[:, None] * value * (.72 + .61 * t[:, :, None])
        strands(o, paths, outward[:, None], radius, shade, 'moust' if moustache else 'beard')

    if size:
        hair(1410, 6)
        hair(490, 5, fine=True)
        hair(347, 5, moustache=True)
        hair(107, 4, moustache=True, fine=True)
    else:
        hair(310, 3)
        hair(71, 3, moustache=True)


def hairline(o, cut):
    """Combed clumps, tapered ends and fine broken forehead hairs.

    Every layer is projected along the same normal field on the scalp.
    Direction and fullness change continuously across the temples.
    A covering reduces the volume, retaining a few small temple curls.
    """
    rng = np.random.default_rng(seedfor(o.name + '/comb'))
    origin = np.mean(o.a.eye, axis=0) + o.k * np.array([0., -.077, .011])
    k = o.k * .001
    age, phase, side = o.cut.age, o.cut.phase, o.cut.slant
    covered = cut in ('capped', 'veiled')
    veiled = cut == 'veiled'
    curly = cut == 'curly'
    receding = cut == 'receding'
    volume = 4.1 if veiled else 4.1 if covered else 11.4 if curly else 7.9
    part = {'Dyer': -.44, 'Seller': .04, 'Widow': .33, 'Ceramist': .31,
            'Latomos': -.66, 'Pilgrim': .41}.get(o.name, rng.uniform(-.61, .61))
    sweep = 1. if part < 0. else -1.
    # Forehead and temple shape are not determined by length alone.
    fringe = {'Dyer': -4.1, 'Seller': -1.8, 'Ceramist': -8.7, 'Widow': 5.1,
              'SilkBuyer': -6., 'Latomos': 2.3, 'Pilgrim': 9.9}.get(o.name, rng.uniform(-3.8, 3.8))

    def scalp(phi, t, root=None):
        # Follow a constant starting elevation through a swept lock.
        # Re-evaluating the hairline while curling would pull a strand
        # back into the temple as it crosses the sideburn.
        line_phi = phi if root is None else root
        s, c = np.sin(line_phi), np.cos(line_phi)
        forehead = ease((c - .36) / .49)
        line = np.interp(c, [-1., -.52, -.31, -.11, .19, .31, .43, .51, .61, .74, .87, 1.],
                         [-75., -66., -41., 2., 7., -4., -31., -13., 16., 41., 49., 44.])
        line += 2.31 * np.sin(7. * line_phi + phase) + 1.43 * np.cos(17. * line_phi + .51 * phase)
        line += forehead * (fringe + 4.1 * np.cos(3. * line_phi - part) + .47 * np.sin(29. * line_phi))
        # A soft arc above the upper helix, descending in front of it.
        arc = ease((.437 - abs(c + .024)) / .157)
        line = line * (1. - arc) + arc * (-2.1 - 78.1 * (c + .059) ** 2)
        if receding:
            line += ease((c - .39) / .36) * (9.6 + 12.1 * age + 11.1 * np.sin(2.1 * line_phi) ** 2)
        if covered:
            line += 6.8 * np.exp(-((s - part) / .097) ** 2) * forehead
        elevation = (1. - t) * line / 103. + t * 1.567
        s, c = np.sin(phi), np.cos(phi)
        n = np.stack([-s * np.cos(elevation), c * np.cos(elevation), np.sin(elevation)], axis=-1)
        d = np.clip(o.cast(origin, n), .054 * o.k, .145 * o.k)
        flow = 19. * phi - 7.2 * t + .77 * np.sin(7. * phi + 11. * t)
        comb = .092 * np.sin(flow) + .077 * np.sin(2.41 * flow + 7. * phi)
        depth = volume * (.72 + comb + .077 * np.sin(6. * phi + 3. * t))
        depth = -.34 + depth * ease(t / .184)
        if covered:
            depth *= 1. - .41 * ease((t - .22) / .31)
        p = origin + n * (d + k * depth)[:, :, None]
        return p, n

    # A matte low layer preserves head coverage through the cheaper LODs.
    rows = 12 if covered else 17
    phi = np.arange(116)[None, :] * (tau / 116)
    t = np.linspace(0., 1., rows)[:, None]
    p, n = scalp(phi, t)
    low = .72 + .061 * np.sin(31. * phi - 12. * t) + .11 * np.cos(17. * phi + 2. * t)
    low *= .81 + .49 * ease(t / .23)
    p[0] -= n[0] * .39 * k
    o.sheet('Lock', p, 'head', o.hair * low[:, :, None], tag='cap')

    def comb(count, steps, layer):
        t = np.linspace(0., 1., steps)[None, :]
        f = np.sin(pi * t)
        front = layer == 'edge'
        fine = layer in ('edge', 'flyaway')
        if front:
            phi = rng.uniform(-1.31, 1.31, (count, 1))
        else:
            phi = (np.arange(count)[:, None] + rng.random((count, 1))) * tau / count
        c = np.cos(phi)
        root = phi.copy()
        ear = ease((.43 - abs(c - .014)) / .17)
        brow = ease((c - .38) / .43)
        wave = np.sin(4.3 * phi + 2.8 * phase + 6.1 * t)
        parting = np.tanh(6.8 * (np.sin(phi) - part)) * brow
        direction = (.37 * side + .24 * np.sin(phi + phase)) * (1. - brow)
        direction += brow * (.47 * parting + .27 * sweep)
        if veiled:
            direction += .61 * parting
        if front:
            start = rng.uniform(-.067, .084, (count, 1))
            distance = rng.uniform(.101, .284, (count, 1))
        elif layer == 'crown':
            start = rng.uniform(.16, .51, (count, 1))
            distance = rng.uniform(.39, .66, (count, 1))
        else:
            start = rng.uniform(-.031, .061, (count, 1))
            distance = rng.uniform(.36, .74, (count, 1)) if not covered else rng.uniform(.21, .43, (count, 1))
        height = np.minimum(.99, start + distance * t)
        height += ear * np.maximum(0., .012 - height)
        plume = rng.uniform(.61, 1.21, (count, 1))
        width = .31 if front else .48 if fine else 1.91 if covered else 2.26
        phi = phi + direction * distance * t + .031 * wave * f
        phi += t * rng.normal(0., .079 if fine else .038, (count, 1))
        if curly:
            phi += .049 * np.sin(11.1 * t - 2.7 * phi) * f * plume
        p, n = scalp(phi, height, root)
        # The points at t=0 are the loose tips. Thicker clumps split
        # and thin out before they reach the forehead or the ear.
        lift = (.63 if front else .82) + plume * f * volume * (.45 + .19 * wave)
        if fine:
            lift += plume * (1.04 + 1.83 * f) + .88 * wave
        if not covered:
            ends = np.maximum(0., 1. - 4.3 * t) ** 2
            p[:, :, 2] -= k * (2.9 + 8.1 * (1. - brow)) * plume * ends * (1. - .94 * ear)
            lift += plume * 1.7 * wave * f
        p += n * (k * lift[:, :, None])
        # Smooth over individual triangle transitions without flattening
        # the curling end of the hair or the separation at the part.
        for _ in range(2):
            p[:, 1:-1] = .48 * p[:, 1:-1] + .26 * (p[:, :-2] + p[:, 2:])
        radius = width * k * plume * (.024 + f ** .79)
        pigment = np.broadcast_to(o.hair, (count, 3)).copy()
        grey = rng.random(count) < age * np.maximum(0., .217 + .37 * np.sin(phi[:, 0]) ** 2)
        if fine:
            pigment[grey] = .72 * pigment[grey] + .28 * tint(0x857e72)
        if age > .51:
            pigment = pigment * (1. - .48 * age) + np.mean(pigment, axis=1)[:, None] * .48 * age
        shade = pigment[:, None] * rng.uniform(.69, 1.46, (count, 1, 1))
        shade = shade * (.86 + .58 * f + .18 * wave)[:, :, None]
        strands(o, p, n, radius, shade, 'stray' if fine else 'locks')

    if not covered:
        comb(164, 9, 'crown')
    comb(171 if covered else 276, 9 if covered else 12, 'flow')
    comb(113 if covered else 229, 8, 'flyaway')
    if cut != 'capped':
        comb(219 if veiled else 296, 6, 'edge')
    if veiled and o.name not in ('Widow', 'Cook'):
        # Loose hair in front of the ears stays under the outer veil.
        # A small difference in curl and length distinguishes each side.
        for g in (-1., 1.):
            count = 25
            t = np.linspace(0., 1., 10)[None, :]
            start = g * rng.uniform(.77, 1.1, (count, 1))
            phi = start + g * (.49 * t + .088 * np.sin(8.7 * t + phase))
            height = rng.uniform(.061, .217, (count, 1)) * (1. - t)
            p, n = scalp(phi, height)
            curl = np.sin(11.7 * t + phase + side * g)
            p += n * k * (3.8 + 2.4 * curl[:, :, None])
            p[:, :, 2] -= k * rng.uniform(13., 33., (count, 1)) * t ** 1.69
            shade = o.hair * rng.uniform(.76, 1.56, (count, 1, 1))
            radius = k * rng.uniform(.61, 1.47, (count, 1)) * (1. - .971 * t)
            strands(o, p, n, radius, shade, 'stray')
