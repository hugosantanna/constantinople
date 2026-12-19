"""Fourteen fictional people of the square, Komnenian Constantinople.

The regular rows of the guards' cuirasses follow a pictorial convention
discussed in M. Tsurtsumia (2011), especially the St Nestor at Kastoria,
https://doi.org/10.12681/byzsym.976 . For a comparison of military dress
see the earlier Byzantine ivory at www.metmuseum.org/art/collection/search/465946.
For the banded helmet and the quilted skirt see also R. D'Amato,
https://amm.sanok.pl/wp-content/uploads/2017/06/XI.2_DAmato.pdf#page=8
and How to Forge an Empire, Arms Production in the Middle Byzantine Period,
https://digitalcollections.trentu.ca/_flysystem/fedora/2022-04/How_to_Forge_an_Empire_Arms_Production_in_the_Middle_Byzantine_Period.pdf#page=87
The Sinai Ladder (12th c., labtem.org/en/museu/escada-da-divina-ascensao/)
informs the elder's dark habit. These are analogies. All portraits, exact
cuts, crests, colours and distinctions between roles are conjectural.

Everything is fitted in the original rest pose. Carries, weapons and gesture
tracks belong to the scene. Only existing figure materials and joints are used.
"""
from dataclasses import replace
from math import pi, tau

import numpy as np

import costume
import street_faces
from court_people import OFFICE
from tailor import between, color, ease, unitrow
from wardrobe import Person


ROLES = {
    **OFFICE,
    'DebateElder': Person('DebateElder', 69, 1.677, 4, 0x413633, .104, 0xaba195, 0x60442b,
                          mass=.183, muscle=.075, cut='capped', beard=1.27, boot=.146,
                          trim=0xad7949, hose=0x594336, shoe=0x48352a),
    'DebateTutor': Person('DebateTutor', 34, 1.748, 2, 0x29546a, .159, 0x332016, 0x5c4928,
                          form=(.699, .208, .093), mass=-.034, muscle=.163, cut='curly',
                          beard=.358, border=True, trim=0xccaa6c, hose=0x493f34, shoe=0x522f22),
    'DrillEast': Person('DrillEast', 23, 1.766, 0, 0x69372b, .519, 0x55301a, 0x665533,
                        mass=.041, muscle=.441, cut='curly', boot=.322,
                        trim=0xc19054, hose=0x58483b, shoe=0x462a1c),
    'DrillWest': Person('DrillWest', 39, 1.809, 6, 0x303e53, .479, 0x251a16, 0x49311f,
                        form=(.278, .614, .108), mass=.219, muscle=.471, cut='receding',
                        beard=.513, boot=.356, trim=0xab8157, hose=0x594534, shoe=0x38291f),
}

# Use the street portrait controls before the shell, lids, hair roots and
# expression map are fitted. Only these names participate. The two debaters
# have opposite cheek volume, brow line, nose, eye aperture and chin taper.
_FACES = {
    'DebateElder': ((.44, -.09, .68, .33, .52, -.37, -.29, -.13), (.72, .54, 1.12, .69, -.36, -.31)),
    'DebateTutor': ((-.63, .73, .95, -.58, .64, .44, .63, .38), (-.57, .28, 1.15, 1.07, .31, .55)),
    'DrillEast': ((.15, .27, -.56, -.36, .42, .18, -.61, .42), (.29, -.13, .96, .77, .51, .32)),
    'DrillWest': ((.91, .52, -.25, .83, .87, -.51, .34, .71), (-.19, .51, 1.07, .68, .22, -.61)),
    'PalaceGuard': ((.83, .11, .54, .39, .88, -.39, .11, .21), (.21, .34, 1.14, .59, .15, -.53)),
    'GardenGuard': ((-.56, .61, .42, -.48, .41, .16, .76, -.31), (-.39, -.14, .89, 1.04, -.26, .44)),
    'WatchCaptain': ((.56, .81, .93, .04, .74, -.64, .41, -.49), (-.62, .62, 1.19, .72, -.49, -.25)),
}

# Patinated iron, contrasting binding metal, leather. The captain gets
# lighter fittings and close-laid plates, the younger sentry a darker finish.
_WATCH = {
    'PalaceGuard': (0x85827a, 0xcf9c57, 0x65361f),
    'GardenGuard': (0x6c7982, 0xb48c5d, 0x533329),
    'WatchCaptain': (0x9b8670, 0xe1b967, 0x553021),
}
_PRACTICE = {'DrillEast': 0xad7750, 'DrillWest': 0x517077}


def _studs(o, p, w, axes, size, shade, tag):
    """Small convex fasteners, emitted in one batch for a whole seam."""
    p = p.reshape(-1, 3)
    normal = unitrow(axes.reshape(-1, 3))
    side = unitrow(np.cross(normal, [0., 0., 1.]))
    up = np.cross(normal, side)
    theta = np.arange(6)[:, None] * (tau / 6.)
    border = np.cos(theta) * side[:, None] + np.sin(theta) * up[:, None]
    v = p[:, None] + size * o.k * np.concatenate((border, normal[:, None] * .69), axis=1)
    ids = np.arange(len(p) * 7).reshape(-1, 7)
    faces = np.stack((ids[:, :6], np.roll(ids[:, :6], -1, axis=1),
                      np.repeat(ids[:, 6:], 6, axis=1)), axis=-1).reshape(-1, 3)
    uv = np.column_stack([np.cos(theta).ravel(), np.sin(theta).ravel()])
    uv = np.tile(np.vstack((uv, [0., 0.])), (len(p), 1)) * .02
    if not isinstance(w, str):
        w = np.repeat(w.reshape(len(p), -1), 7, axis=0)
    o.emit('CopperThin', v, w, uv, faces, shade, tag=tag)


def _rings(o, name, index=0):
    """Unwrap an existing closed sheet, keeping its original weights."""
    _, v, w, *_ = o.buffers[o.pieces[name][index]]
    count = np.flatnonzero((v[1:] == v[0]).all(axis=1))[0] + 2
    return (v.reshape(-1, count, 3)[:, :-1],
            w.reshape(-1, count, w.shape[1])[:, :-1])


def _fit(o):
    """Fit continuous cloth or plate coordinates between belt and armholes.

    The armpit is cut much lower than the sternum. Rounding off the finer
    gathers keeps the front broad. Preserve clearance over the highest folds.
    """
    v, w = _rings(o, 'tunic')
    waist = o.a.joint('pelvis')[2] + (.148 + o.cut.waist) * o.k
    shoulder = o.a.joint('upperarm_l')[2]
    h = v[:, :, 2].mean(1)
    start = np.argmin(abs(h - waist - .036 * o.k))
    stop = np.argmin(abs(h - shoulder + .008 * o.k))
    n = v.shape[1]
    angle = np.arange(n) * tau / n
    radial = np.column_stack((-np.sin(angle), np.cos(angle), np.zeros(n)))
    shell = v.copy()
    for _ in range(5):
        shell = .5 * shell + .25 * (np.roll(shell, 2, axis=1) + np.roll(shell, -2, axis=1))
    gap = np.maximum(((v - shell) * radial).sum(2), 0.)
    gap = np.maximum.reduce([np.roll(gap, j, axis=1) for j in (-2, -1, 0, 1, 2)])
    shell += (.009 * o.k + gap[..., None]) * radial

    def sample(u, t, depth=0.):
        u, t = np.broadcast_arrays(u, t)
        x = (u % 1.) * n
        y = start + (stop - start) * t * (1. - .38 * np.sin(u * tau) ** 6)
        j, i = x.astype(int), y.astype(int)

        def line(field, r):
            return between(field[r, j % n], field[r, (j + 1) % n], x - j)

        def at(field):
            return between(line(field, i), line(field, i + 1), y - i)

        out = np.stack((-np.sin(u * tau), np.cos(u * tau), np.zeros_like(u)), axis=-1)
        return at(shell) + out * o.k * np.asarray(depth)[..., None], at(w), out

    return sample


def _tailor_sides(o):
    # Take in the two side seams on the loose part of the skirt. The front
    # and back stay full over the knee. Preserve a small amount of ease to
    # let the hands brush past the hips without entering the padded layer.
    pelvis = o.a.joint('pelvis')
    amount = {'WatchCaptain': .057, 'DrillEast': .061,
              'DebateTutor': .036, 'DebateElder': .037,
              'GardenGuard': .056, 'PalaceGuard': .053}.get(o.name, .026)

    def shift(x, y, h):
        drop = ease((.088 - h) / .148) * ease((.354 + h) / .127)
        side = ease((abs(x) - .061) / .16)
        # Reserve the front quarter for the advancing knee on the short tunic.
        knee = 0.
        if o.name == 'DrillEast':
            knee = ease((y + .024) / .086) * ease((-h - .162) / .08) * ease((x - .065) / .094)
        return np.sign(x) * amount * drop * side * ease((.198 - abs(y)) / .079) * (1. - .84 * knee)

    for i in o.pieces['tunic'] + o.pieces['braid']:
        mat, v, w, t, f, c, n = o.buffers[i]
        x, y, h = ((v - pelvis) / o.k).T
        v = v.copy()
        v[:, 0] -= o.k * shift(x, y, h)
        v[:, 1] -= o.k * .004 * ease((y - .128) / .048) * ease((.233 - abs(h + .088)) / .164)
        # Preserve the shading across the UV seam as in _bind_waist.
        dx, dy, dz = [(shift(x + a, y + b, h + d) - shift(x - a, y - b, h - d)) / .0002
                      for a, b, d in .0001 * np.eye(3)]
        normal = n.copy()
        normal[:, 0] /= 1. - dx
        normal[:, 1] += normal[:, 0] * dy
        normal[:, 2] += normal[:, 0] * dz
        o.buffers[i] = (mat, v, w, t, f, c, unitrow(normal))


def _bind_waist(o):
    """Tuck the loose shirt into the girdle where the fitted vest presses it.

    Apply the same change of scale to the inset front panels. Transform their
    normals by the inverse transpose, keeping the joined shading on the seam.
    """
    waist = o.a.joint('pelvis')[2] + (.148 + o.cut.waist) * o.k
    for name in ('tunic', 'opening', 'clavi'):
        for i in o.pieces.get(name, ()):
            mat, v, w, t, f, c, n = o.buffers[i]
            offset = (v - [0., .022 * o.k, waist]) / o.k
            height = offset[:, 2]

            def scale(h):
                return 1. - .151 * ease(h / .034) * ease((.174 - h) / .131)

            s = scale(height)
            slope = (scale(height + .0001) - scale(height - .0001)) / .0002
            normal = n.copy()
            normal[:, :2] /= s[:, None]
            normal[:, 2] -= slope * (offset[:, :2] * normal[:, :2]).sum(1)
            v = v.copy()
            v[:, :2] += offset[:, :2] * ((s - 1.) * o.k)[:, None]
            o.buffers[i] = (mat, v, w, t, f, c, unitrow(normal))


def _cuirass(o, sample, iron, bronze, hide):
    """Lapped plate courses. Turned rims sit over hide binding strips."""
    captain = o.name == 'WatchCaptain'
    columns, rows = (34, 6) if captain else (30, 5)
    # Darker rim under the next overlap, a shallow crown on each plate,
    # and a break in the specular highlight as the plate turns down.
    frac = np.array([.0, .07, .26, .73, .93])
    f = np.array([.06, .18, .83, .95])[:, None]
    a = (np.arange(columns)[:, None] + frac).ravel()
    edge = np.tile([0., .82, 1., .96, .76], columns)
    gain = np.tile([.33, .74, 1.04, .93, .67], columns)
    for r in range(rows):
        u = (a + (r % 2) * .11) / columns
        h = (r + f + .068 * (1. - edge) * (1. - 2. * f)) / rows
        v, w, normal = sample(u, h, .001 + (.0077 - .003 * f) * edge)
        value = gain * np.array([.67, 1., .93, .58])[:, None]
        value *= 1. + .097 * np.sin(np.floor(a) * 15.3 + r * 3.68)
        alloy = iron
        if captain and r in (0, rows - 1):
            alloy = .71 * iron + .29 * bronze
        o.sheet('CopperThin', v, w, value[..., None] * alloy, tag='lamellar')
        # Pair of small punched fastenings close under the top binding.
        _studs(o, v[2, 2::5], w[2, 2::5], normal[2, 2::5], .0036, bronze * 1.16, 'lamellar')
        _studs(o, v[2, 3::5], w[2, 3::5], normal[2, 3::5], .0036, bronze * 1.16, 'lamellar')
        if r:
            p, wt, _ = sample(np.arange(64) / 64., r / rows, .0033)
            costume.turned(o, 'Cobbler', p, wt, .0035, hide * 1.56, 'lamellar')


def _quilt(o, sample):
    # Cut the grooves into the padded surface on both diagonals. At the
    # armpit the grid contracts with the cutting line of the vest.
    u = np.arange(96) / 96.
    h = np.linspace(0., 1., 33)[:, None]
    relief = abs(np.sin((24. * u + 8. * h) * pi) * np.sin((24. * u - 8. * h) * pi))
    relief = np.sqrt(relief)
    v, w, _ = sample(u, h, .0012 + .0078 * relief)
    light = (.56 + .49 * relief + .044 * np.sin(39. * h + 28. * pi * u))
    o.sheet('Homespun', v, w, light[..., None] * color(_PRACTICE[o.name]), tag='quilt')


def _vest(o):
    _bind_waist(o)
    sample = _fit(o)
    training = o.name in _PRACTICE
    if training:
        bronze, hide = o.band, o.leather
        _quilt(o, sample)
    else:
        iron, bronze, hide = map(color, _WATCH[o.name])
        u = np.arange(68) / 68.
        back, weights, _ = sample(u, np.linspace(0., 1., 14)[:, None])
        o.sheet('Cobbler', back, weights, hide * .44, tag='lining')
        _cuirass(o, sample, iron, bronze, hide)

    # Turn each opening under to the shirt. The two shoulder straps sit on
    # the same rising shoulder loops as the sleeve seam and turn down behind.
    u = np.arange(72) / 72.
    for edge, sign in [(0., 1.), (1., -1.)]:
        h = edge + sign * np.array([-.009, -.01, .002, .049, .055])[:, None]
        depth = np.array([-.022, .002, .009, .009, .006])[:, None]
        v, w, _ = sample(u, h, depth)
        c = np.array([.42, .72, 1.2, 1.05, .77])[:, None, None] * hide * 1.34
        o.sheet('Cobbler', v, w, c, flip=sign < 0., tag='binding')
        costume.turned(o, 'Brocade' if training else 'CopperThin', v[2], w[2],
                       .0024, bronze, 'binding')

    from sight import TriangleMesh, rtcore_scene
    n = _rings(o, 'tunic')[0].shape[1]
    _, shell, _, _, triangles, *_ = o.buffers[o.pieces['tunic'][0]]
    scene = rtcore_scene.EmbreeScene()
    mesh = TriangleMesh(scene, shell.astype('f'), triangles.astype('i'))
    for sign in (-1, 1):
        # A pair of straps covers the front and the back. Each half runs
        # from a riveted tongue at the top course to the crest of the shoulder.
        for front in (1, -1):
            origin = 0 if front == 1 else n // 2
            side = sign * front
            j = origin + (side * round(n * .091) + np.arange(-2, 3))
            h = np.array([.71, .74, .84, .925, 1.])[:, None]
            foot, weight, axes = sample(j / n, h, .012)
            # Fit the leather to the individual slope of each shoulder.
            # Cast the upper portion onto the cloth. Smoothly leave the
            # thicker overlap over the plates at the bottom of the strap.
            rise = np.linspace(.09, 1., 11)[:, None]
            x = -sign * .124 - front * np.arange(-2, 3) * .0104
            base = np.empty((len(rise), len(j), 3))
            base[..., 0] = (1. - rise) * foot[-1, :, 0] + rise * x * o.k
            base[..., 1] = .011 * o.k
            base[..., 2] = o.a.joint('upperarm_l')[2] - .023 * o.k
            angle = np.arctan2(foot[-1, :, 2] - base[0, :, 2],
                               abs(foot[-1, :, 1] - base[0, :, 1]))
            angle = (1. - rise) * angle + rise * (pi / 2.)
            normal = np.stack([angle * 0., front * np.cos(angle), np.sin(angle)], axis=-1)
            hit = scene.run(base.reshape(-1, 3).astype('f'), normal.reshape(-1, 3).astype('f'), output=True)
            if np.any(hit['geomID'] < 0):
                raise ValueError(('Open shoulder', o.name))
            gap = (.0056 + .021 * (1. - ease(rise / .37))) * o.k
            upper = base + normal * (hit['tfar'].reshape(angle.shape) + gap)[..., None]
            path = np.concatenate((foot, upper))
            wt = np.concatenate((weight, np.broadcast_to(o.rig.weight('spine_03'),
                                                        (*angle.shape, weight.shape[-1]))))
            o.sheet('Cobbler', path, wt, 1.61 * hide, cyclic=False, tag='shoulder')
            for idx in (0, -1):
                o.tube('Cobbler', path[:, idx], wt[:, idx], .0024 * o.k, hide * 2.1, n=4, tag='shoulder')
            _studs(o, foot[1, 1:4:2], weight[1, 1:4:2], axes[1, 1:4:2], .0052, bronze, 'shoulder')
            if front == 1:
                o.tube('CopperThin', foot[3] + axes[3] * .002 * o.k, weight[3],
                       .0034 * o.k, bronze, n=5, tag='shoulder')


def _skirt(o):
    """Channel-quilted hanging protection below the guard's belt.

    Borrow the exact row weights of the walking skirt, including its eight
    independent folds. Both layers must lift with the same departing knee.
    """
    cloth, weights = _rings(o, 'tunic')
    belt = o.a.joint('pelvis')[2] / o.k + .148 + o.cut.waist
    height = cloth[:, :, 2].mean(axis=1) / o.k
    first = np.argmin(abs(height - (.576 if o.name == 'WatchCaptain' else .629)))
    last = np.argmin(abs(height - belt + .017))
    rows = [first, first, first, first] + list(range(first + 1, last + 1))
    v = cloth[rows].copy()
    w = weights[rows]
    a = np.arange(v.shape[1]) * tau / v.shape[1]
    out = np.column_stack((-np.sin(a), np.cos(a), a * 0.))
    # Each quilted channel rises from a pressed seam. The wider binding
    # hides the raw ends of the padding, and tucks behind the metal girdle.
    ridge = abs(np.sin(13. * a))
    relief = np.broadcast_to(.005 + .012 * ridge, v.shape[:2]).copy()
    relief[0] = .002
    relief[1:4] = .017 + .005 * ridge
    relief[-1] = .003
    v += o.k * out * relief[..., None]
    v[:4, :, 2] += o.k * np.array([.003, 0., .008, .018])[:, None]
    v[:, :, 2] += o.k * (.002 + .005 * (1. - ridge)) * np.linspace(1., 0., len(v))[:, None]
    shade = .48 * o.dye + .45 * o.leather
    tint = np.broadcast_to((.44 + .65 * ridge[:, None]) * shade, v.shape).copy()
    tint[:, 1::4] *= 1.17
    tint[0:2] = o.leather * .77
    tint[2] = o.band * .82
    tint[3] = o.leather * 1.27
    o.sheet('Homespun', v, w, tint, tag='padding')
    costume.turned(o, 'Cobbler', v[1], w[1], .0026, o.leather, 'padding')
    if o.name == 'WatchCaptain':
        _studs(o, v[3, 2::4], w[3, 2::4], out[2::4], .0044, o.band, 'padding')


def _bracers(o):
    """Leather guards on the forearm. End before the wrist and elbow folds."""
    for index in (0, 2):
        v, w = _rings(o, 'sleeves', index)
        rows = [8, 8, 9, 10, 11, 12, 13, 14, 15, 16, 16]
        section = v[rows]
        wt = w[rows]
        line = section.mean(axis=1, keepdims=True)
        length = np.linalg.norm(section - line, axis=-1, keepdims=True)
        radius = .46 * length + .54 * np.max(length, axis=1, keepdims=True) + .0037 * o.k
        radius[[0, -1]] = length[[0, -1]] * .87
        cuff = line + unitrow(section - line) * radius
        shade = o.leather * np.array([.64, 1., 1.7, .9, 1.17, 1.26, 1.12, .94, 1.7, 1., .64])[:, None, None]
        o.sheet('Cobbler', cuff, wt, shade, tag='bracer')
        for j in (2, -3):
            costume.turned(o, 'Cobbler', cuff[j], wt[j], .0034, o.leather * 2., 'bracer')
        for j in (6, 8):
            o.tube('Brocade', cuff[1:-1, j], wt[1:-1, j], .0014 * o.k, o.band * .75, n=4, tag='bracer')


def _headgear(o, monk=False):
    """Soft folded cowl or a shallow conical helmet with a leather liner."""
    k = o.k
    center = np.mean(o.a.eye, axis=0) - [0., .080 * k, 0.]
    n = 72
    a = np.arange(n) * tau / n
    x, y = -np.sin(a), np.cos(a)
    if monk:
        # Folded edge, then cloth gathering into a low peak at the back.
        outline = [(.017, .087, .099), (.015, .100, .117), (.021, .104, .119),
                   (.029, .106, .121), (.042, .103, .118), (.050, .106, .121),
                   (.068, .109, .122), (.089, .107, .120), (.108, .101, .112),
                   (.127, .090, .098), (.140, .071, .077), (.147, .045, .054),
                   (.151, .021, .028), (.153, .0006, .0006)]
        main, border, hide = map(color, (0x372d2a, 0x544236, 0x282221))
    else:
        outline = [(.014, .083, .094), (.013, .097, .114), (.017, .100, .117),
                   (.023, .102, .120), (.045, .102, .119), (.050, .100, .116),
                   (.056, .101, .116), (.080, .097, .111), (.104, .086, .096),
                   (.124, .069, .077), (.143, .045, .053), (.160, .022, .028),
                   (.168, .009, .011), (.170, .0006, .0006)]
        main, border, hide = map(color, _WATCH[o.name])
    rows = []
    for h, width, depth in outline:
        p = ease((h - .037) / .118)
        gather = min(1., width / .022)
        fold = (.0039 * np.sin(9. * a + 17. * h) + .0022 * np.cos(15. * a - 33. * h)) * gather if monk else 0.
        droop = -.043 * p if monk else 0.
        height = h + (.022 * y + .004 * abs(x)) * (1. - p)
        if monk:
            height += (.007 * x + .004 * np.sin(4. * a + 42. * h)) * gather
        elif o.name == 'WatchCaptain':
            height += .014 * p
        rows.append(np.stack((x * (width + fold), y * (depth + fold) + droop, height), axis=-1))
    cap = center + k * np.stack(rows)
    material, tag = ('Homespun', 'hood') if monk else ('CopperThin', 'helmet')
    tint = np.broadcast_to(main, cap.shape).copy()
    tint[[0, 1]] = hide * .65
    tint[2] = border
    tint[3:5] = border * .77 if monk else main * .62
    tint[5] = border
    tint[6] *= .69
    tint[7:] *= (.93 + .074 * np.cos((9. if monk else 6.) * a)[None, :, None])
    o.sheet(material, cap, 'head', tint, tag=tag)
    for index in (2, 5):
        curve = np.vstack((cap[index], cap[index, 0]))
        o.tube(material, curve, 'head', .0025 * k, border, n=5, tag=tag)
    if not monk:
        for i in range(0, n, 12):
            # Narrow joining straps follow the actual curvature of the dome.
            d = np.array([x[i], y[i], 0.])
            path = cap[5:-1, i] + d * .0016 * k
            axis = np.array([y[i], -x[i], 0.])
            o.tube(material, path, 'head', np.linspace(.006, .003, len(path)) * k,
                   border * .86, n=6, flatten=.51, axis=axis, tag=tag)
        edge = .52 * cap[3, ::4] + .48 * cap[4, ::4]
        normals = np.column_stack((x, y, x * 0.))[::4]
        _studs(o, edge, 'head', normals, .0046, border * 1.32, tag)
        o.bead(material, cap[-1].mean(axis=0), 'head', k * np.array([.012, .012, .009]),
               border, n=10, m=5, tag=tag)
    # Rear flap. The cowl opens into a gathered fall at the nape, the
    # guards' smaller lined neck guards stop at the base of the skull.
    u = np.linspace(-1., 1., 57)
    v = np.linspace(0., 1., 15)[:, None]
    a = pi + u * (2.22 if monk else 2.01)
    x, y = -np.sin(a), np.cos(a)
    pleat = (.007 if monk else .002) * np.sin(13. * a + 3. * v)
    if monk:
        width = .097 + .031 * v ** 2
        depth = .113 + .031 * v
        height = .039 + .022 * y - v * (.171 + .024 * y)
    else:
        width = .097 - .008 * v
        depth = .110 - .014 * v
        height = .027 + .022 * y - v * (.107 + .024 * y) + .012 * u ** 6 * v
    flap = center + k * np.stack(((width + pleat) * x, (depth + pleat) * y - .021 * v, height), -1)
    shade = np.broadcast_to(main if monk else hide, flap.shape).copy()
    shade *= (.89 + pleat * 21.)[..., None]
    shade[[-1, -3]] = border * (.84 if monk else .51)
    shade[:, [0, -1]] = border * .81
    lining = 'Homespun' if monk else 'Cobbler'
    o.sheet(lining, flap, 'head', shade, flip=True, cyclic=False, tag=tag)
    for idx in (0, -1):
        o.tube(lining, flap[:, idx], 'head', .003 * k, border * .87, 5, tag=tag)
    o.tube(lining, flap[-1], 'head', .0028 * k, border, 5, tag=tag)


def _cloak(o, monk):
    """An open mantle swept back from the elbows and hands.

    Its two facings are cut wider at the upper chest. The elder's heavier
    lower folds join the existing rear skirt guide below the belt.
    """
    k = o.k
    neck = o.a.joint('neck_01')[2] / k
    b = o.rig.weight
    u = np.linspace(-1., 1., 81)
    # Drop, half width/depth, centre, wrapped angle to either side of back.
    cut = np.array([[-.011, .075, .075, .024, 2.92],
                    [ .012, .174, .104, .021, 2.88],
                    [ .032, .252, .128, .020, 2.76],
                    [ .060, .292, .153, .018, 2.68],
                    [ .099, .325, .175, .015, 2.54],
                    [ .155, .361, .183, .011, 2.39],
                    [ .197, .387, .183, .011, 2.13],
                    [ .224, .407, .180, .008, 1.76],
                    [ .259, .390, .178, .000, 1.13],
                    [ .302, .335, .159, -.057, .96],
                    [ .389, .264, .151, -.096, .96],
                    [ .535, .253, .136, -.127, .947],
                    [ .667, .260, .128, -.142, .932],
                    [ .812, .264, .127, -.145, 1.009],
                    [1.090, .282, .123, -.163, 1.46]])
    length = 1.081 if monk else .782
    drops = np.r_[np.linspace(-.011, .25, 17), np.linspace(.274, length - .04, 22),
                  length - .026, length - .022, length - .012, length - .005, length]
    h = drops[:, None]
    width, depth, shift, wrap = [np.interp(h, cut[:, 0], col) for col in cut.T[1:]]
    angle = pi + u * wrap + (0. if monk else .17 * ease((.31 - h) / .22))
    x, y = -np.sin(angle), np.cos(angle)
    wear = (.009 * np.cos(u * 31. + 2. * h) + .006 * np.sin(u * 55. - 4. * h)
            + .003 * np.cos(u * 71. + 6. * h)) * (.34 + .66 * ease(h / .22))
    sag = .009 * abs(x) ** 4 * ease((.23 - h) / .17) + .053 * np.maximum(y, 0.) ** 2
    sag += .011 * np.sin(2. * angle - h) + .018 * np.sin(6. * angle + h) * h
    v = k * np.stack(((width + wear) * x, shift + (depth + wear) * y, neck - h - sag), axis=-1)
    weight = between(b('spine_03'), b('pelvis'), ease((h - .226) / .262))
    weight = between(weight, b('fold_4'), .78 * ease((h - .428) / .399))
    weight = np.broadcast_to(weight, (*v.shape[:2], weight.shape[-1]))
    # Keep the cutback over the moving deltoid, with progressively more
    # freedom under the arm and behind the elbow. The front edge must lift
    # with an orator's arm, while the lower back falls independently.
    for sign, suffix in [(1., '_l'), (-1., '_r')]:
        side = sign * v[..., 0] / k
        lift = ease((side - .121) / .146) * ease((.325 - h) / .128)
        turn = between(b('clavicle' + suffix), b('upperarm' + suffix),
                       ease((side + h - .192) / .176))
        weight = between(weight, turn, lift)
    cloth = color(0x7c5638 if monk else 0x66603a)
    thread = color(0xb67f4c if monk else 0xd5b275)
    shade = cloth * ((.83 + 10. * wear) * (1. - .23 * ease(h / length)))[..., None]
    shade[:, [0, 1, -2, -1]] = thread * .79
    shade[[-5, -4, -2]] = thread * .74
    shade[0:2] *= .66
    o.sheet('Homespun', v, weight, shade, cyclic=False, flip=True, tag='mantle')
    # Fold the back neckline under to the shirt. Along the open front the
    # lining dies away before reaching the cord or the brooch.
    rim = v[0].copy()
    inside = rim.copy()
    fold = ease((1. - abs(u)) / .19)
    inside[:, :2] *= (1. - .49 * fold)[:, None]
    inside[:, 2] -= k * (.004 + .042 * fold)
    o.sheet('Homespun', np.stack([inside, rim]),
            np.stack([weight[0], weight[0]]), cloth * .78,
            cyclic=False, flip=True, tag='mantle')
    o.tube('Brocade', rim, weight[0], .0025 * k, thread * .81, 5, tag='mantle')
    for j in (0, -1):
        o.tube('Brocade', v[:, j], weight[:, j], .0035 * k, thread, n=6, tag='mantle')
        o.tube('Homespun', v[:, j + (2 if j == 0 else -2)], weight[:, j], .0021 * k,
               cloth * .56, n=4, tag='mantle')
    if monk:
        # A plain warm-brown cord rather than a jewelled clasp.
        row = 3
        path = between(v[row, 0], v[row, -1], np.linspace(0., 1., 22))
        path[:, 1] += k * .021 * np.sin(np.linspace(0., pi, len(path)))
        path[:, 2] -= k * .015 * np.sin(np.linspace(0., pi, len(path)))
        o.tube('Homespun', path, weight[row, 0], .0034 * k, color(0x59402b), 6, tag='cord')
        o.bead('Cobbler', path[4], weight[row, 0], np.array([.012, .008, .009]) * k,
               color(0x5b422b), n=8, m=5, tag='cord')
    else:
        axis = unitrow(np.array([-.23, 1., .34]))
        costume.brooch(o, v[4, 0] + .007 * k * axis, weight[4, 0], axis)


def _curls(o):
    """Vary the silhouette at the temples, brow and nape.

    Follow the fitted scalp sheet rather than an ellipsoid. Each clump has
    a broad curved lock, a separated secondary lock and fine escaping ends.
    """
    rng = o.rng
    cap, _ = _rings(o, 'cap')
    rows, n = cap.shape[:2]
    origin = np.mean(o.a.eye, axis=0) + o.k * np.array([0., -.077, .011])
    teacher = o.name == 'DebateTutor'
    length = {'DebateTutor': 1., 'DrillEast': .73, 'DrillWest': .52}[o.name]
    for layer, count in enumerate([74, 56, 26]):
        # Last group is a broken fringe with a longer sweep over one brow.
        u = (np.arange(count) + rng.uniform(.12, .87, count)) / count
        if layer == 2:
            u = .32 * (u - .5)
        wave = rng.uniform(.0, tau, (count, 1))
        rate = rng.uniform(.82, 1.16, (count, 1))
        height = rng.uniform(.74, 1.22, (count, 1))
        t = np.linspace(0., 1., 12)[None, :]
        f = np.sin(pi * t)
        lift = .5 + .5 * np.cos(t * 10. * rate + wave)
        curve = np.sin(t * 8.4 * rate + wave) * (.5 + .5 * f)
        front = np.maximum(np.cos(u[:, None] * tau), 0.)
        along = .013 * curve + .006 * np.sin(15. * t + wave)
        along += .038 * (1. - t) * front * (1. if teacher else -.7)
        # Distinct narrow strands split away as the tip turns back.
        detail = np.tile([0., .0047, -.0074], count)[:, None]
        x = n * (np.repeat(u[:, None] + length * along, 3, axis=0) + detail * (.45 + f))
        start = [.025, .43, 0.][layer]
        span = [.51, .488, .35][layer]
        y = start + span * t + length * .048 * curve
        y = np.clip((rows - 1) * np.repeat(y, 3, axis=0), 0., rows - 1.001)
        i = np.floor(y).astype(int)
        j = np.floor(x).astype(int)

        def ring(r):
            return between(cap[r, j % n], cap[r, (j + 1) % n], x - j)

        p = between(ring(i), ring(i + 1), y - i)
        axis = unitrow(p - origin)
        fall = (1. - t) ** 3
        tip = (.005 + .009 * front + .005 * np.sin(wave)) * fall * height
        if layer == 2:
            tip += .009 * np.exp(-((u[:, None] - .047) / .043) ** 2) * fall
        rise = .001 + (.005 + .006 * lift) * f + .004 * fall
        p += axis * (o.k * length * np.repeat(rise * height, 3, axis=0))[..., None]
        p[..., 2] -= o.k * length * np.repeat(tip, 3, axis=0)
        side = unitrow(np.cross(axis, [0., 0., 1.]))
        up = np.cross(side, axis)
        twist = np.repeat(12.7 * t * rate + wave, 3, axis=0)[..., None]
        curl = np.sin(twist) * side + np.cos(twist) * up
        p += o.k * length * .009 * curl * np.sqrt(f)[..., None]
        p[:, 1:-1] = .68 * p[:, 1:-1] + .16 * (p[:, :-2] + p[:, 2:])
        widths = np.tile([.0022, .0012, .00051], count)[:, None]
        radius = widths * o.k * (.045 + f ** .68) * np.repeat(height, 3, axis=0)
        light = rng.uniform(.66, 1.44, (3 * count, 1)) * (.71 + .58 * f)
        street_faces.strands(o, p, axis, radius, o.hair * light[..., None], 'curls')
    # Bring the undercoat up under the new locks at the crown. Leave the
    # actual roots alone at the temples and immediately above each ear.
    for tag in ('cap', 'locks', 'stray'):
        for i in o.pieces.get(tag, ()):
            mat, v, w, uv, tri, tint, normal = o.buffers[i]
            axis = unitrow(v - origin)
            thickness = ease((axis[:, 2] - .115) / .547) * (.0037 * length * o.k)
            v = v + axis * thickness[:, None]
            o.buffers[i] = (mat, v, w, uv, tri, tint, normal)


def _expression(o, elder):
    """A warm lift to both mouth corners or a single quizzical half smile.

    Move the attached beard and moustache roots along with the lips. The
    narrow field leaves the eyes, eyelids and speaking jaw rig untouched.
    """
    centre = np.mean(o.a.eye, axis=0)
    seam = np.mean(o.a.V[[474, 523], 2])
    for tag in ('visible', 'moust', 'beard'):
        for i in o.pieces.get(tag, ()):
            mat, v, w, t, f, c, n = o.buffers[i]
            x, y, z = ((v - centre) / o.k).T
            lip = (v[:, 2] - seam) / o.k
            corner = np.exp(-((abs(x) - .024) / .013) ** 2 - (lip / .012) ** 2)
            smile = corner * ease((y + .004) / .021) * ease((.041 - abs(lip)) / .022)
            v = v.copy()
            strength = .0028 if elder else .0017 * np.tanh(x / .014)
            v[:, 2] += o.k * strength * smile
            if elder and tag == 'beard':
                # Curl the tips without changing any of the beard roots.
                taper = ease((-z - .099) / .038)
                v[:, 0] += o.k * taper * (.0021 * np.sin(179. * z + 193. * x) - x * .13)
                v[:, 1] += o.k * taper * .0019 * np.sin(126. * x + 203. * z)
            o.buffers[i] = (mat, v, w, t, f, c, n)
    # Split the broad locks along the chin into a finer layer. Root the
    # new fibres on the actual main groom. The darkest threads under the
    # lower lip are visible even against the elder's paler outer beard.
    _, v, _, _, faces, c, n = o.buffers[o.pieces['beard'][0]]
    starts = faces[:len(faces) // 2, 0]
    steps = np.flatnonzero(np.diff(starts) > 2)[0] + 2
    line = v.reshape(-1, steps, 2, 3).mean(2)
    normal = unitrow(n.reshape(line.shape[0], steps, 2, 3).mean(2))
    pigment = c.reshape(line.shape[0], steps, 2, 3).mean(2)
    root = (line[:, 0] - centre) / o.k
    candidates = np.flatnonzero((abs(root[:, 0]) < .047) & (root[:, 2] < -.068))
    index = o.rng.choice(candidates, size=517 if elder else 321)
    t = np.linspace(0., 1., steps)[None, :]
    bend = o.rng.uniform(-1., 1., (len(index), 1))
    s = np.sin(9.3 * t + 3.1 * bend)
    paths = line[index].copy()
    paths[..., 0] += o.k * (.0029 * bend + .0018 * s) * np.sqrt(t)
    paths[..., 2] += o.k * (.0029 * s - .005 * bend) * t
    paths += normal[index] * (o.k * (.0025 + .002 * bend) * np.sin(pi * t))[..., None]
    radius = o.k * (.0004 + .00017 * bend) * (.08 + np.sin(pi * t) ** .67)
    shades = pigment[index] * (.82 + .52 * bend)[..., None]
    street_faces.strands(o, paths, normal[index], radius, shades, 'beard')


def dress(name):
    """Return this person's finished Outfit, ready for the shared action rig."""
    spec = ROLES[name]
    if name in _FACES:
        genes, expression = _FACES[name]
        street_faces.SHAPES.setdefault(name, genes)
        street_faces.EXPRESSION.setdefault(name, expression)
    if name in _WATCH:
        # The helmet replaces the soft cap, retaining the close-cut hair.
        beard = {'GardenGuard': 0., 'WatchCaptain': .81}.get(name, spec.beard)
        spec = replace(spec, hat=0, cut='capped', beard=beard)
    o = spec()
    if name in _FACES:
        _tailor_sides(o)
    if name in _PRACTICE or name == 'DebateTutor':
        _curls(o)
    if name in _WATCH or name in _PRACTICE:
        _vest(o)
        _bracers(o)
        if name in _WATCH:
            _skirt(o)
            _headgear(o)
    elif name in ('DebateElder', 'DebateTutor'):
        _expression(o, name == 'DebateElder')
        if name == 'DebateElder':
            _headgear(o, monk=True)
        _cloak(o, name == 'DebateElder')
    return o
