"""Original cloth, leather, metalwork and grooming for dressed street actors.

No actor data or scanned assets. The mannequin, named materials and skinning
conventions are shared by the entire native district cast.
"""
from math import pi, tau

import numpy as np
from stonework import linear, seedfor, surfaces


def dye(value):
    return np.asarray(linear(value))


class Cut:
    """A consistent set of proportions per wearer, independent of pose."""
    def __init__(self, o):
        self.seed = seedfor('loom/' + o.name)
        rng = np.random.default_rng(self.seed)
        a = o.a
        # The source mesh is used as a dress form, never included below
        # the neckline. Measure across the lower ribs rather than the hips.
        v = a.V[a.real] / o.k
        zone = abs(v[:, 2] - a.joint('pelvis')[2] / o.k - .165) < .031
        ribs = v[zone & (abs(v[:, 0]) < .2)]
        width = abs(ribs[:, 0]).max(initial=.123)
        self.build = np.clip((width - .144) * 4.9, -.081, .109)
        self.loose = rng.uniform(-.041, .038) + self.build
        self.waist = rng.uniform(-.016, .012)
        self.phase = rng.uniform(0., tau)
        self.slant = rng.choice([-1., 1.])
        self.long = rng.uniform(.95, 1.064)
        self.child = a.height < 1.46
        self.street = not self.child and o.name not in {
            'BreadSeller', 'OvenHand', 'BreadBuyer', 'Kneader', 'Wayfarer'}
        self.bound = self.seed % 3 == 1
        self.cream = dye(int(rng.choice([0xe3cea4, 0xcdb993, 0xe4d8be, 0xe8d8ad])))
        self.work = o.name in ('Latomos', 'Kneader', 'OvenHand', 'Gardener', 'Potter', 'Tavern')
        self.sash = o.name in ('Dyer', 'Spice', 'Spinner', 'Seller', 'Cloth', 'Ceramist', 'Cook',
                               'Pilgrim', 'Widow', 'Reader', 'Baker') or (
                               o.name.startswith('Lane_') and self.seed % 3 != 0)
        if self.child:
            self.loose = self.build = self.waist = 0.
        self.metal = dye(int(rng.choice([0xb88c58, 0xc29251, 0xa47950, 0xc9b391])))
        accent = [0xb8874e, 0x76372a, 0x996741, 0x524740, 0x554352, 0x4b6260]
        self.accent = dye(int(rng.choice(accent)))
        self.smile = rng.uniform(-.36, .93)
        self.arch = rng.uniform(-.0019, .0017)
        self.blanket = rng.uniform(.86, 1.)


def features(o, skin):
    """Subtle asymmetry in the rest face. Keep all measured rig landmarks.

    The bakery has its own expression rig and the children's charts follow
    their own scale. Use the existing close shader on ordinary adult faces
    with a separate material name so the local head substitution still works.
    """
    if not o.cut.street:
        return
    key = o.skin + '_Street_Near'
    surfaces[key] = dict(surfaces[o.skin], relief=True, rough=.892)
    o.skin = key
    cut = o.cut
    a, k = o.a, o.k
    x, y, z = ((a.V - np.mean(a.eye, axis=0)) * (1000. / k)).T
    f = np.clip((y + 8.) / 19., 0., 1.)
    side = np.tanh(x / 14.) * cut.slant

    def patch(x0, z0, w, h):
        return np.exp(-((abs(x) - x0) / w) ** 2 - ((z - z0) / h) ** 2) * f

    # A slightly compressed cheek on the raised side, tension at the lip
    # corner and a small difference between eyelid heights soften the mask.
    pull = patch(22., -65., 14., 12.)
    smile = cut.smile + side * .24
    cheek = patch(36., -33., 19., 26.)
    brow = patch(33., 15., 20., 9.)
    lid = patch(30., 2., 10., 3.8)
    chin = patch(8., -89., 22., 16.)
    delta = np.column_stack([.83 * np.tanh(x / 12.) * pull * smile,
                             1.71 * cheek * smile - 1.39 * pull * smile + .94 * chin * cut.slant,
                             2.6 * pull * smile + 1.02 * cheek * smile + .93 * lid +
                             brow * (side * 1.07 + cut.arch * 518.)])
    a.V = a.V + delta * (k * .001)


def complexion(o, v):
    """Temperature, soft eye sockets, temple warmth and articulated hands."""
    x, y, z = ((v - np.mean(o.a.eye, axis=0)) * (1000. / o.k)).T
    side = np.clip((y + 32.) / 42., 0., 1.)
    a = abs(x)

    def patch(x0, z0, w, h):
        return np.exp(-((a - x0) / w) ** 2 - ((z - z0) / h) ** 2) * side

    orbit = patch(30., -4., 16., 10.)
    shade = patch(31., 10., 20., 8.) + .67 * patch(9., -41., 12., 4.)
    flush = .23 * patch(43., -28., 18., 16.) + .22 * patch(1., -31., 12., 12.)
    flush += .27 * patch(2., -65., 23., 7.) + .23 * np.clip((a - 62.) / 12., 0., 1.) * (z > -57.)
    # Amber stubble is localized under the jaw. Keep the lips, cheekbones
    # and philtrum distinct even on men without a beard.
    stubble = 0.
    if o.a.gender == 'male':
        stubble = patch(24., -88., 41., 17.) * .142 + patch(10., -53., 17., 8.) * .092
    warmth = np.column_stack([1. - .18 * orbit - stubble,
                              1. - .19 * orbit - flush - stubble * .86,
                              1. - .12 * orbit - .69 * flush - stubble * .74])
    edge = np.clip((-z - 94.) / 73., 0., 1.) * np.clip((125. - a) / 32., 0., 1.)
    warmth *= (1. - .21 * shade - .22 * edge)[:, None]
    warmth[a > 171.] *= [.89, .821, .796]
    return np.clip(warmth * o.cut.blanket, .28, 1.)


def brows(o):
    """Project a brushed brow onto the temple. No ink line at either end."""
    cut, k = o.cut, o.k
    rng = np.random.default_rng(seedfor(o.name + '/brows'))
    female = o.a.gender == 'female'
    for i, g in enumerate([1., -1.]):
        eye = o.a.eye[i]
        u = np.linspace(0., 1., 19)
        x = g * (-.018 + .047 * u)
        z = .0141 + (.006 if female else .0042) * np.sin(pi * (u - .08))
        z -= .0025 * u ** 3
        z += cut.arch * (1. - u * .84) + g * cut.slant * .00121
        half = (.00102 + .00197 * np.sin(pi * (u * .78 + .137)) ** 2) * (1. - .56 * u)
        half *= .81 if female else 1.15

        def fit(x, z, depth):
            v = eye + k * np.stack([x, 0. * x + .092, z], axis=-1)
            v[..., 1] += -o.cast(v, [0., -1., 0.]) + k * depth
            return v

        core = np.stack([fit(x, z + h * half, .00049 - .00064 * h ** 2)
                         for h in (-1., -.38, .38, 1.)])
        tint = o.hair * np.array([1.47, .72, .78, 1.32])[:, None, None]
        # The head updates independently of the blinking upper lashes.
        o.sheet('Lock', core, 'head', tint, flip=g > 0, cyclic=False, tag='brows')
        t = np.linspace(0., 1., 4)
        for j in range(35):
            s = (j + rng.random()) / 35.
            xx = np.interp(s, u, x) + g * (.0021 + .0034 * s) * t
            zz = np.interp(s, u, z) + rng.uniform(-.0009, .0004)
            zz += np.interp(s, u, half) * (-.82 + t * (2.38 - s))
            path = fit(xx, zz, .00073 + .00031 * np.sin(t * pi))
            o.tube('Lock', path, 'head', k * np.array([.00025, .00037, .00026, .00005]),
                   o.hair * rng.uniform(.42, 1.52), n=3, tag='brows')
        # Upper rim and several short lashes are fitted to the opening
        # and blend into the lid bone from corner to corner.
        s = ('_l', '_r')[i]
        head, lid = o.rig.weight('head'), o.rig.weight('lid' + s)
        along = np.linspace(0., 1., 20)
        arch = np.sin(pi * along)
        x = -.0091 + .0224 * along
        z = -.0022 + (.0062 if female else .0048) * arch + .00085 * along
        y = np.sqrt(np.maximum(0., .0163 ** 2 - x ** 2 - (z + .0024) ** 2)) + .0013
        path = eye + k * np.stack([g * x, y, z], axis=-1)
        w = head + (.46 + .53 * arch)[:, None] * (lid - head)
        o.tube('Lock', path, w, k * (.00012 + .00034 * arch), o.hair * .54, n=4, tag='lashes')
        for j in range(4, 19):
            tip = k * np.array([g * .0015, .0025 + .0011 * arch[j], .0013])
            points = np.stack([path[j], path[j] + tip * [.52, .56, -.28], path[j] + tip])
            o.tube('Lock', points, w[j], k * np.array([.00017, .00019, .00002]),
                   o.hair * .49, n=3, tag='lashes')


def flyaways(o, scalp, cut):
    """Loose temples and combed tufts across the cap-to-skin boundary."""
    rng = np.random.default_rng(seedfor(o.name + '/fringe'))
    k = o.k
    hairs = 54 if cut == 'veiled' else 78
    t = np.linspace(0., 1., 7)
    for i in range(hairs):
        phi = ((i + .31 * rng.random()) / hairs - .5) * (1.56 if cut == 'veiled' else 2.91)
        sweep = .097 * o.cut.slant + rng.uniform(-.071, .091)
        q = phi + sweep * t + .012 * np.sin(t * 4. + 6. * phi)
        v, n = scalp(q, t * rng.uniform(.084, .264))
        length = rng.uniform(.003, .013) * (.49 if cut == 'veiled' else 1.)
        v[:, 2] -= k * length * (1. - t) ** 1.75
        v += n * (k * (.0005 + (.002 if cut == 'veiled' else .0053) * np.sin(pi * t)))[:, None]
        shade = o.hair * rng.uniform(.58, 1.62)
        size = .00012 + (.00058 if i % 3 else .00114) * np.sin(pi * t)
        o.tube('Lock', v, 'head', k * size, shade, 3, tag='stray')


def turned(o, mat, row, weights, radius, tint, tag):
    """Close a turned edge all the way around a ring of cloth."""
    o.tube(mat, np.vstack((row, row[0])), np.vstack((weights, weights[0])),
           o.k * radius, tint, n=5, tag=tag)


def brooch(o, centre, weight, axis):
    """Put the setting, beading and glass on one tilted fastening."""
    k = o.k
    tangent = np.cross(axis, [0., 0., 1.])
    tangent /= max(1.e-9, np.linalg.norm(tangent))
    vertical = np.cross(tangent, axis)
    frame = np.column_stack((tangent, axis, vertical))
    metal = o.cut.metal
    o.bead('CopperThin', centre, weight, k * np.array([.027, .007, .027]),
           metal, n=16, m=7, axis=frame, tag='pin')
    gem = dye(0x195245 if o.cut.seed % 2 else 0x833e30)
    o.bead('Iris', centre + axis * .007 * k, weight, k * np.array([.013, .007, .013]),
           gem, n=12, m=7, axis=frame, tag='pin')
    t = np.linspace(0., tau, 24)[:, None]
    ring = np.cos(t) * tangent + np.sin(t) * vertical
    for r in (.0145, .024):
        edge = centre + k * (ring * r + .006 * axis)
        o.tube('CopperThin', edge, weight, .0018 * k, metal * 1.36, 5, tag='pin')
    for v in ring[::2]:
        o.bead('CopperThin', centre + k * (v * .0194 + axis * .006),
               weight, np.full(3, k * .0029), metal * 1.42, n=6, m=4, tag='pin')


def over_sleeve(o, v, w):
    """Wider upper sleeve over a fitted lower one, bound at the elbow."""
    cut, k = o.cut, o.k
    # Carry the shoulder and elbow weights through the fold-over.
    start = 21 if cut.work else 17 if cut.ornate else 24
    rows = [start, start, start + 1, start + 2] + list(range(start + 3, 34))
    panel = v[rows].copy()
    joint = w[rows]
    centre = np.mean(panel, axis=1, keepdims=True)
    t = np.linspace(0., 1., len(rows))[:, None]
    scale = 1. + .187 * (1. - t) ** .67
    scale[0] = .995
    panel = centre + (panel - centre) * scale[:, :, None]
    panel[0] += (panel[2] - panel[1]) * .31
    lining = cut.cream * (.69 if cut.work else .85)
    tint = np.broadcast_to(o.dye * .93, panel.shape).copy()
    tint[[0, 1]] = o.dye * .47
    tint[2] = o.band if cut.ornate else lining
    tint[3] = o.dye * .74
    o.sheet('Homespun', panel, joint, tint, tag='sleeves')
    turned(o, 'Brocade', panel[1], joint[1], .0024, o.band * .91, 'cuff')
    if cut.ornate:
        strip = panel[1:4].copy()
        strip += .038 * (strip - centre[1:4])
        tex = np.stack(np.meshgrid(np.linspace(0., 2.25, strip.shape[1] + 1),
                                   [0., .5, 1.]), -1)[:, :, ::-1]
        o.sheet('WovenBands', strip, joint[1:4], 0xffffff, uv=tex, tag='cuff')


def whipstitch(o, edge, weights, cross, col, tag, spacing=1):
    # Small, slanted stitches with both ends entering the material.
    for j in range(0, len(edge) - 1, spacing):
        d = (edge[j + 1] - edge[j]) * .58
        line = np.stack([edge[j] + cross, edge[j] + d - cross])
        wt = np.stack([weights[j], .42 * weights[j] + .58 * weights[j + 1]])
        o.tube('Brocade', line, wt, .00082 * o.k, col, n=3, tag=tag)


def girdle(o, panel, belt, skirt, skin, pocket):
    """A soft wrapped girdle or a punched strap with a forged tongue."""
    k, cut = o.k, o.cut
    h = .033 if cut.sash else (.0145 if cut.work else .019)
    rows = [panel(belt + level * h, radius, .126 + (radius - .168), .021, .0012)
            for level, radius in [(-1., .158), (-.97, .166), (-.87, .169), (-.61, .170),
                                  (-.38, .169), (-.15, .170), (.51, .171), (.84, .17),
                                  (.94, .167), (.92, .154)]]
    b, w, col = map(np.stack, zip(*rows))
    n = b.shape[1]
    u = np.arange(n) * tau / n
    radial = np.stack([-np.sin(u), np.cos(u), np.zeros(n)], axis=-1)
    # Smooth the crease where the overhanging tunic meets the leather.
    # Bottom of the sash lies over the first flared panel.
    if cut.sash:
        base = cut.accent * .71 + o.band * .23
        if o.name in ('Pilgrim', 'Reader', 'Widow'):
            base = dye(0x726047)
        for i, t in enumerate(np.linspace(0., 1., len(b))):
            swell = .012 + .009 * np.cos(10. * t + 1.4 * np.sin(u + cut.phase))
            b[i] += k * radial * swell[:, None]
            b[i, :, 2] += k * (.008 * np.sin(u + cut.phase) + .005 * np.cos(2 * u + 4 * t))
        colours = base * col
        colours[[1, 4, 8]] *= .51
        colours[[3, 7]] *= 1.38
        o.sheet('Homespun', b, w, colours, scale=.219, tag='girdle')
        for i in (1, 7):
            turned(o, 'Brocade', b[i], w[i], .0019, cut.cream * .53, 'girdle')
        # Return down one side over the first skirt pleats. Sample each
        # supporting point from the real tunic and use its influence mix.
        side = 7 if pocket or cut.slant > 0 else n - 7
        q = skirt[:, side, 2] / k
        start = np.flatnonzero(q < belt - .025)[-1]
        lo = max(1, int(np.argmin(abs(q - (belt - .246)))))
        length = max(2, start - lo + 1)
        rows = np.arange(start + 1 - length, start + 1)
        cols = (side + np.arange(-3, 4)) % n
        flap = skirt[rows[:, None], cols].copy()
        fw = skin[rows[:, None], cols].copy()
        travels = np.linspace(0., 1., length)
        flap += k * radial[cols][None] * (.009 + .004 * np.sin(travels * 10.))[:, None, None]
        flap[:, :, 2] += .005 * k * np.arange(-3., 4.)
        flap[-1] = b[4, cols] + .007 * k * radial[cols]
        fw[-1] = w[4, cols]
        tint = base * (.81 + .19 * np.cos(np.arange(7) * pi * .75))[:, None]
        tint[[0, -1]] = cut.cream * .44
        o.sheet('Homespun', flap, fw, tint[None], cyclic=False, tag='braid')
        o.tube('Brocade', flap[0], fw[0], k * .0026, cut.cream * .67, 4, tag='braid')
        # Cross a rolled end over the knot, with a narrow shadow between
        # the two passes of the cloth.
        centre = b[4, side] + .011 * k * radial[side]
        turn = np.linspace(-1., 1., 12)
        for j, skew in enumerate([-.009, .012]):
            knot = centre + k * np.stack([skew + .013 * turn, .007 + .011 * (1. - turn ** 2),
                                          .034 * turn], axis=-1)
            o.tube('Homespun', knot, w[4, side], k * (.014 + .004 * np.cos(turn * pi)),
                   base * (.81 + .19 * j), 8, .76, axis=[1., 0., 0.], tag='girdle')
    else:
        leather = o.leather * (1.14 if cut.work else 1.)
        colours = leather * col
        colours[[0, 4, 8]] *= .57
        colours[[2, 7]] *= 1.63
        o.sheet('Cobbler', b, w, colours, scale=.174, tag='girdle')
        for i in (2, 7):
            turned(o, 'Cobbler', b[i], w[i], .00141, leather * 1.45, 'girdle')
        # The free end passes through two separate keepers. An incised
        # buckle plate sits opposite the holes and takes the tongue.
        coords = np.arange(1, 14)
        end = b[2:8, coords].copy()
        end += radial[coords] * (k * .0041)
        end[:, -1, 2] = .58 * end[:, -1, 2] + .42 * end[:, -1, 2].mean()
        o.sheet('Cobbler', end, w[2:8, coords], leather * 1.19, cyclic=False, tag='girdle')
        for j in [4, 10]:
            ring = b[:, j].copy() + radial[j] * k * .0071
            o.tube('Cobbler', ring, w[:, j], .0053 * k, leather * 1.72, 6, tag='girdle')
        for j in (5, 7, 9):
            o.bead('Cobbler', end[3, j - 1], w[5, j], k * np.array([.0024, .001, .0024]),
                   leather * .17, n=6, m=4, tag='girdle')
        centre = (b[2, 0] + b[7, 0]) * .5 + [0., .0064 * k, 0.]
        t = np.linspace(0., tau, 27)
        def curve(s):
            return np.sign(s) * np.abs(s) ** (.55 if cut.work else .81)
        radius = .023 if cut.work else .028
        outline = k * np.stack([radius * curve(np.cos(t)), .001 * np.cos(t),
                                (h + .0025) * curve(np.sin(t))], -1)
        o.tube('CopperThin', centre + outline, w[5, 0], .003 * k, cut.metal, 6, tag='buckle')
        points = [[radius, .0001, .0], [.012, .0041, .0], [-radius, .0053, .0]]
        o.tube('CopperThin', centre + k * np.array(points), w[5, 0],
               k * np.array([.0024, .0023, .00145]), cut.metal * 1.34, 6, tag='buckle')
        for j in ((-4, -6) if cut.work else (-4, -6, -15, 16)):
            o.bead('CopperThin', b[5, j] + .002 * k * radial[j], w[5, j],
                   k * np.array([.0037, .0026, .0037]), cut.metal, n=7, m=5, tag='girdle')
    if pocket:
        belt_bag(o, b[5, -11], w[5, -11], radial[-11])


def belt_bag(o, base, weight, outward):
    """Notched belt tabs, sewn gusset, fold-over flap and a small ring catch."""
    k, cut = o.k, o.cut
    tan = np.array([outward[1], -outward[0], 0.])
    up = np.array([0., 0., 1.])
    width = .078 if cut.work else .063
    height = .087 if cut.work else .105
    anchor = base + (.053 * outward - .049 * up) * k
    leather = o.leather * (1.39 if cut.work else 1.73)

    def project(x, y, z):
        xyz = np.stack(np.broadcast_arrays(x, y, z), axis=-1)
        return anchor + k * (xyz @ np.stack((tan, outward, up)))

    # Cross-section is square at the opening, rounded at the corners.
    theta = np.arange(24) * tau / 24
    xx = -np.sign(np.sin(theta)) * abs(np.sin(theta)) ** .58
    yy = np.sign(np.cos(theta)) * abs(np.cos(theta)) ** .63
    rows = [(1., .04, .03), (.97, .79, .64), (.87, .947, .94), (.64, 1., 1.),
            (.44, 1., 1.), (.14, .98, .82), (.07, .94, .75), (.02, .91, .71)]
    pouch = np.stack([project(xx * width * r, yy * .033 * s + .015 * t,
                              -height * t + .009 * xx ** 2) for t, r, s in rows])
    o.sheet('Cobbler', pouch, weight, leather, scale=.157, tag='purse')
    for j in (5, 19):
        o.tube('Cobbler', pouch[:, j], weight, k * .0019, leather * 1.57, n=5, tag='purse')
    x = np.linspace(1., -1., 25)[None]
    z = np.linspace(0., 1., 10)[:, None]
    depth = .052 - .022 * z - .015 * x ** 6
    flap = project(width * x * (.91 + .061 * z), depth,
                   -.64 * height * (1. - z) + .027 * x ** 2 + .017 * z)
    o.sheet('Cobbler', flap, weight, leather * (1.37 - .44 * x[:, :, None] ** 2),
            scale=.18, cyclic=False, tag='purse')
    o.tube('Cobbler', flap[0], weight, k * .0022, leather * 1.91, 6, tag='purse')
    ww = np.repeat(weight[None], len(flap[0]), axis=0)
    whipstitch(o, flap[1] + outward * k * .001, ww, up * .0008 * k,
               cut.cream * .61, 'purse')
    for side in [-1., 1.]:
        x = width * .51 * side
        strap = project(x, np.array([.0, -.022, -.039, -.055, -.061]),
                        np.array([-.013, .015, .038, .053, .047]))
        o.tube('Cobbler', strap, weight, .0094 * k, leather, 7, .33, axis=tan, tag='purse')
    p = flap[1, 12]
    o.bead('CopperThin', p + .001 * k * outward, weight,
           k * np.array([.0083, .006, .0096]), cut.metal, 10, 6, tag='purse')
    turn = np.linspace(0, tau, 15)[:, None]
    ring = p + k * (.0099 * (np.cos(turn) * tan + np.sin(turn) * up) + .006 * outward - .009 * up)
    o.tube('CopperThin', ring, weight, .00163 * k, cut.metal * 1.25, 5, tag='purse')


def front(o, V, W, ornate):
    """Raised neck facing, side seams and opening on the actual chest."""
    k, cut = o.k, o.cut
    n = V.shape[1]
    phase = np.arange(n) * tau / n
    radial = np.stack([-np.sin(phase), np.cos(phase), phase * 0.], axis=-1)
    # A turned edge rising from the neckline, returning inside the neck.
    # There is no rigid triangular plate cutting across the shoulders.
    facing = V[-4:].copy()
    facing += k * radial * np.array([.002, .004, .005, .004])[:, None, None]
    upper = facing[-1].copy()
    upper[:, 2] += k * (.011 + .003 * np.sin(3 * phase + cut.phase))
    facing = np.concatenate((facing, upper[None], (upper - radial * k * .008)[None]))
    fw = np.concatenate((W[-4:], W[[-1, -1]]))
    colour = o.dye * .66 if cut.work else o.band * .72
    lining = cut.cream * (.67 if cut.work else .93)
    dyes = np.array([o.dye, colour, colour * 1.1, o.dye, lining, lining * .54])
    o.sheet('Homespun', facing, fw, dyes[:, None, :], tag='collar')
    for i, shade in [(1, o.band), (4, lining * 1.13)]:
        turned(o, 'Brocade', facing[i], fw[i], .00175, shade, 'collar')
    # The linen opening is cut into the rib panel rather than suspended
    # above it. All seam details inherit the exact weights at the chest.
    height = .196 if cut.work else (.244 if ornate else .147)
    first = np.argmin(abs(V[:, 0, 2] - (facing[0, 0, 2] - k * height)))
    if len(V) - first < 7:
        return
    part = np.arange(first, len(V) - 1)
    r = np.linspace(0., 1., len(part))
    half = .008 + .013 * r ** 2
    if ornate:
        half *= .89
    X = half[:, None] * np.linspace(1., -1., 7)
    drop = k * np.column_stack([np.zeros_like(r), np.zeros_like(r), -.008 * (1. - r) ** 3])
    pts = V[part, 0, None, :].copy() + np.zeros((1, 7, 1))
    pts += drop[:, None, :]
    pts[:, :, 0] += k * X
    pts[:, :, 1] += k * (.004 - 2. * X ** 2)
    pts[:, :, 2] += k * (X * cut.slant * .094)
    weights = np.repeat(W[part, 0, None, :], 7, axis=1)
    shade = np.array([colour, o.dye * .37, lining, lining * .44, lining,
                      o.dye * .37, colour])
    if not cut.work:
        shade[2:5] = [o.dye * .77, o.dye * .24, o.dye * .87]
    o.sheet('Homespun', pts, weights, shade[None], cyclic=False, tag='opening')
    for i in (0, -1):
        o.tube('Brocade', pts[:, i], weights[:, i], k * .0016,
               cut.cream * .72 if cut.work else o.band, 5, tag='opening')
    # Short paired loops. Positions interpolate over the posed placket.
    for coord in ([.41, .64] if cut.work else [.21, .42, .63, .83]):
        q = coord * (len(pts) - 1)
        j = int(q)
        p = pts[j] + (q - j) * (pts[j + 1] - pts[j])
        w = weights[j] + (q - j) * (weights[j + 1] - weights[j])
        p[:, 1] += k * (.002 + .003 * np.sin(np.linspace(0., pi, len(p))))
        p[:, 2] -= k * .0021 * np.sin(np.linspace(0., pi, len(p)))
        o.tube('Brocade', p, w, .00175 * k, o.leather if cut.work else o.band, 4, tag='opening')
        o.bead('Cobbler' if cut.work else 'CopperThin', p[1], w[1],
               k * np.array([.0045, .0031, .0045]), o.leather if cut.work else cut.metal,
               n=7, m=5, tag='opening')


def weave(folder, n=1024):
    """One wool, one worked hide and one trim chart shared by all roles.

    The middle of the trim carries linked, eight-petal silk roundels.
    Deliberately keep the darkest and lightest threads off black and white.
    Loom pattern, patina and packed surface maps share the same yarn field.
    """
    from finishes import noise, norm, writeimage
    rng = np.random.default_rng(1150017)
    v, u = np.mgrid[0:n, 0:n].astype('f') / n
    ground = noise(n, 8, rng) * .57 + noise(n, 16, rng) * .34
    tuft = noise(n, 64, rng) * .43 + noise(n, 128, rng) * .26
    glint = rng.standard_normal((n, n), dtype='f')

    def ridge(x, width, feather=.003):
        return np.clip((width - np.abs(x)) / feather + .5, 0., 1.)

    def channels(name, colour, height, strength, rough, metal=0., contact=1.):
        writeimage(folder / (name + '_C.png'), colour)
        writeimage(folder / (name + '_N.png'), norm(height, strength))
        arm = np.stack(np.broadcast_arrays(contact, rough, metal), axis=-1)
        writeimage(folder / (name + '_M.png'), np.clip(arm, 0., 1.) * 255.)

    # A fine broken twill. Displace the warp and weft independently so
    # glimpses of neighbouring sleeves don't read as the same plaid tile.
    x = 182 * u + .22 * ground + .11 * tuft
    y = 143 * v + .14 * ground - .06 * tuft
    over = .5 + .5 * np.tanh(4.2 * np.sin(tau * (x - y) / 3.))
    weave = over * np.cos(tau * x) + (1. - over) * np.cos(tau * y)
    nap = .47 * weave + .41 * tuft + .24 * glint
    slub = np.sin(tau * 39 * u + .92 * ground) * (.62 + .37 * tuft)
    f = 218. + 8.3 * ground + 18.2 * nap + 3.7 * slub
    wool = np.stack([f + 1., f, f - 2.5 + 4. * ground], axis=-1)
    channels('Kirtle', wool, nap, .42, .87 - .075 * ground + .068 * nap,
             contact=.974 + .071 * nap)

    # The welt, upper and belt all use this grain. Shallow polished ridges
    # alternate with dusty recesses below the dyed surface of the leather.
    creases = np.abs(noise(n, 32, rng) + .30 * noise(n, 64, rng) + .08 * tuft)
    fold = np.exp(-21. * creases ** 2)
    pebble = .53 * noise(n, 256, rng) + .17 * glint
    pore = np.minimum(pebble + .32, 0.)
    h = pebble + .33 * tuft - .57 * fold + .74 * pore
    f = 204. + 14. * ground + 18. * h - 9. * fold
    hide = np.stack([f + 2., f, f - 4.], axis=-1)
    channels('SkinHide', hide, h, .33, .54 - .11 * ground - .073 * h + .08 * fold,
             contact=.984 - .09 * fold + .08 * pore)

    # Strands follow the long axis of each sculpted lock. Constant tonal
    # noise across the head tends to give dark hair a dusty grey lid.
    path = tau * (u + .0031 * np.sin(tau * (2 * v + 3 * u)) + .0013 * ground)
    comb = .66 * np.sin(47 * path) + .52 * np.sin(126 * path + .82 * tuft)
    comb += .49 * np.sin(207 * path + .49 * ground) + .127 * glint
    f = 204. + 45. * comb + 9. * tuft
    hair = np.stack([f + 3., f, f - 4.], axis=-1)
    channels('Tresses', hair, comb, .34, .668 + .104 * tuft - .097 * comb,
             contact=.938 + .097 * comb)

    # Straight selvages, tiny running stitches, beaded medallions and
    # alternating leaves. Long charts use four repeats per length of UV.
    a = u - .5
    b = (v * 4.) % 1. - .5
    r = np.hypot(a, b)
    angle = np.arctan2(b, a)
    lobe = .149 + .073 * np.cos(8 * angle)
    ring = np.maximum(ridge(r - .274, .015), ridge(r - .310, .008))
    pearls = ridge(r - .250, .011) * ridge(np.sin(12 * angle), .391)
    petals = ridge(r - .106, .106) * ridge(r - lobe * .55, lobe * .445)
    heart = np.maximum(ridge(r - .066, .011), ridge(r, .041))
    band = np.maximum(ridge(abs(a) - .348, .012), ridge(abs(a) - .464, .009))
    stitch = ridge(abs(a) - .412, .016) * ridge(((v * 78. + 1.3 * a) % 1.) - .5, .346)
    # Each link meets the next roundel across the tile boundary.
    leaf = .5 - abs(b)
    stem = ridge(abs(a) - .17 * np.sin(leaf * pi / .354), .017) * ridge(leaf, .261)
    bud = ridge(abs(a) - .238 + leaf * .52, .062 - .31 * leaf)
    gold = np.maximum.reduce([ring, pearls, band, stem, heart, petals * .82, bud * .69])
    silk = np.maximum(stitch, ridge(abs(a) - .383, .007))
    ground_rgb = np.array([72., 48., 40.], 'f')
    thread = np.array([217., 174., 102.], 'f')
    colour = ground_rgb + gold[:, :, None] * (thread - ground_rgb)
    colour += silk[:, :, None] * [153., 136., 101.]
    colour *= (1. + .079 * nap + .033 * ground)[:, :, None]
    channels('Threadband', colour, .54 * nap + 1.6 * gold + .91 * silk, .47,
             .678 - .236 * gold + .053 * nap, .041 + .223 * gold,
             contact=.937 + .059 * gold)
