"""The clothed adult cast shares the district skeleton and material language."""
from __future__ import annotations

from collections import defaultdict
import json
from math import pi, tau
import re

import cv2
import numpy as np
from PIL import Image

from kit import (HERE, TEXTURES, WEAVE, LR, atelier, bakers, between, colour,
                 ease, motion, portrait, stonework, surface, tailor, unit, visitor)
from gltf import jpeg
from drape import Drape
import tailoring
import occupations

SWATCHES = ('dye', 'trim', 'hose', 'leather', 'hair', 'eyes', 'accent')


def read_cast(path=HERE / 'cast.json'):
    cast = json.loads(path.read_text('utf8'))
    original = {'anna', 'irene', 'leon', 'player'}
    # Early workshop exports predate the gallery and Milion scenes. Keep all
    # four edits and infer only the two actors that did not yet exist.
    stock = HERE / 'cast.json'
    if set(cast) == original and path.resolve() != stock.resolve():
        cast = {**json.loads(stock.read_text('utf8')), **cast}
    if set(cast) != original | {'zoe', 'stranger'}:
        raise ValueError('Expected all six roles in cast.json')
    for key, spec in cast.items():
        limits = {'age': (20, 77), 'height': (1.46, 1.94), 'mass': (-.44, .55),
                  'muscle': (.02, .55), 'gait': (.7, 1.2), 'gesture': (.35, 1.2),
                  'boot': (.12, .38), 'hem': (.10, .64)}
        for field, (a, b) in limits.items():
            if type(spec[field]) not in (int, float) or not a <= spec[field] <= b:
                raise ValueError(f'{key}.{field} must be in {a}..{b}')
        if spec['portrait'] not in range(8) or type(spec['portrait']) != int:
            raise ValueError(f'{key} needs a valid portrait index')
        for item in SWATCHES:
            if not re.fullmatch(r'#[0-9a-fA-F]{6}', spec[item]):
                raise ValueError(f'{key}.{item} needs a #rrggbb colour')
        if (len(spec['form']) != 3 or abs(sum(spec['form']) - 1.) > .00001
                or not all(0. <= value <= 1. for value in spec['form'])):
            raise ValueError(f'{key} needs three body shape weights summing to 1')
        for feature, amount in spec['features'].items():
            if not re.fullmatch(r'(?:chin|head|mouth|nose)-[a-z-]+', feature) or not 0 <= amount <= 1.:
                raise ValueError(f'Unexpected head morph for {key}')
    return cast


def panel(o, tag, which=0):
    """Return grid indices, including the duplicated edge that carries the UV seam."""
    _, v, w, uv, f, c, n = o.buffers[o.pieces[tag][which]]
    width = int(f[0, 2])
    grid = np.arange(len(v)).reshape(-1, width)
    return grid, v, w, n


def front(o, low, high, left, right):
    grid, v, w, n = panel(o, 'tunic')
    centre = v[grid[:, 0], 2] / o.k
    lo = int(np.argmin(abs(centre - low)))
    hi = int(np.argmin(abs(centre - high)))
    indices = grid[lo:hi + 1, np.arange(left, right + 1) % (grid.shape[1] - 1)]
    return v[indices], w[indices], n[indices]


def thread(o, p, w, shade, radius, tag):
    o.tube('Homespun', p, w, radius * o.k, shade, n=5, tag=tag)


def stitches(o, p, w, shade, tag, length=.009):
    # Keep line segments skinned to both endpoints of the underlying seam.
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    for t in np.arange(.001, arc[-1] - length, length*1.5):
        def at(distance):
            i = max(0, min(len(arc)-2, np.searchsorted(arc, distance) - 1))
            fraction = (distance - arc[i]) / max(1.e-9, arc[i+1] - arc[i])
            return [between(a[i], a[i+1], fraction) for a in (p, w)]
        points, weights = zip(at(t), at(t+length))
        thread(o, np.stack(points), np.stack(weights), shade, .00092, tag)


def apron(o, accent):
    # The baker sweeps flour off her hands at hip height. Dust sits in folds.
    k = o.k
    p, w, n = front(o, .323, o.a.joint('pelvis')[2]/k + .14, -16, 16)
    h, width = p.shape[:2]
    u, v = np.meshgrid(np.linspace(-1, 1, width), np.linspace(0, 1, h))
    outside = .0086 + .008 * (1.-u*u) * np.sin(v*pi) - .022*ease((v-.895)/.105)
    p = p + (k*outside)[..., None] * n
    p[:, :, 2] += k * (.014*u + .0046*np.sin(7*u+1.3)) * (1. - v) ** 2
    p[:, :, 1] += k * .0027 * np.cos(15*u + 3*v)
    dust = np.exp(-((u + .28*v - .57)/.44)**2 - ((v-.62-.12*u)/.27)**2)
    dust += .72*np.exp(-((u+.53)/.21)**2 - ((v-.49+.13*u)/.26)**2)
    dust *= .61 + .14*np.sin(26.*u - 4.*v) + .20*np.cos(34.*v + 11*u)
    # Rubbed finger trails fade into the linen. Raised threads here caught
    # the workshop key light and read as long white slits in the apron.
    for j,x in enumerate((-.76,-.61,-.49,-.36)):
        d = u-x+.091*np.sin(5.1*v+.11*j)
        wipe = np.exp(-np.square(d/.063)-np.square((v-.56+.035*j)/.147))
        dust += (.27+.021*j)*wipe
    shade = colour(accent) * (.89 + .075*np.sin(27*u) + .091*np.cos(37*v+12*u))[..., None]
    shade = between(shade, colour(0xfff3d2), np.minimum(1., dust)*.82)
    shade[[1, 3]] *= [.58, .42, .27]
    shade[:, [1, -2]] *= .62
    o.sheet('Homespun', p, w, shade, cyclic=False, tag='apron', scale=.314)
    for edge in ((0, slice(None)), (slice(None), 0), (slice(None), -1)):
        thread(o, p[edge], w[edge], 0x8c552f, .0031, 'apron')
        stitches(o, p[edge] + [0., .0032, 0.], w[edge], 0xf4dcaa, 'apron')


def kerchief(o):
    """An undyed linen wrap with the ends crossed and gathered at the nape."""
    k = o.k
    eye = np.mean(o.a.eye, axis=0)
    u = np.linspace(-pi, pi, 105)[None, :]
    v = np.linspace(0., 1., 28)[:, None]
    wave = .0018*np.cos(19*u + v*4.) + .0023*np.sin(8*u - 13*v)
    lower = -.092 + .143*(.5 + .5*np.cos(u))**.76 + .005*np.sin(3*u)
    sweep = (v**1.09) * pi*.498
    y = (.128 + wave)*np.cos(u)*np.cos(sweep) - .076 - .006*v
    x = -(.106 + wave)*np.sin(u)*np.cos(sweep)
    z = lower * (1. - np.sin(sweep)) + .134*np.sin(sweep) + wave*.62
    p = tailoring.kerchief_fit(o, eye + k*np.stack((x, y, z), -1))
    tint = colour(0xf0debc) * (.92 + 18*wave)[..., None]
    tint[[1, 3]] *= [.74, .65, .55]
    o.sheet('Homespun', p, 'head', tint, cyclic=False, tag='kerchief', scale=.24)
    for i in (0, 2):
        thread(o, p[i], 'head', 0xdec799, .0022, 'kerchief')
    point = eye + k*np.array([.015, -.192, -.06])
    o.bead('Homespun', point, 'head', k*np.array([.044, .038, .027]), 0xe6d4b4, n=19, m=12, tag='kerchief')
    for side in (-1., 1.):
        t = np.linspace(0., 1., 16)[:, None]
        s = np.linspace(-1., 1., 12)[None, :]
        x = side*(.069*t + .032*s*(.51 + t)) + .007*np.sin(7.*t)
        y = -.022 - .03*t + .011*np.sin(5*s + t) + .04*t**2
        z = -.142*t + s*.012 + .017*np.sin(t*4. + s)
        tail = point + k*np.stack((x, y, z), -1)
        wt = between(o.rig.weight('head'), o.rig.weight('neck_01'), .62*t**2)
        o.sheet('Homespun', tail, wt, 0xe8d4af, cyclic=False, flip=side < 0, tag='kerchief')


def shuttle(o):
    """Tool and blue-edged sample tucked through Irene's belt."""
    k = o.k
    p, w, n = front(o, .724, o.a.joint('pelvis')[2]/k + .145, -11, -7)
    p = p + n*.011*k
    p[:, :, 1] += k * np.linspace(.009, .001, len(p))[:, None]
    dye = np.broadcast_to(colour(0xf5e7bf), p.shape).copy()
    dye[:, 1] = colour(0x426988)
    dye[:, -2] = colour(0x426988)
    o.sheet('Homespun', p, w, dye, cyclic=False, tag='sample', scale=.124)
    for j in (0, -1):
        thread(o, p[:, j], w[:, j], 0x365269, .00145, 'sample')
    home = p[-2, 2] + k*np.array([-.043, .012, -.079])
    mount = w[-2, 2]
    t = np.linspace(-.08, .08, 17)
    path = home + k*np.stack([.41*t, .19*t, t], -1)
    o.tube('Cobbler', path, mount, k*(.0054+.0036*np.cos(14*t)), 0xc59553, n=9, tag='shuttle')
    for j in (0, -1):
        o.bead('Cobbler', path[j], mount, k*np.array([.013, .012, .009]), 0xb37a44, n=13, tag='shuttle')
    v = np.linspace(0., 1., 104)
    strand = home + k*np.stack([
        .011*np.cos(tau*8*v)+.041*(v-.5),
        .011*np.sin(tau*8*v)+.019*(v-.5),
        .1*(v-.5)], -1)
    o.tube('Homespun', strand, mount, .0062*k, 0x456c86, n=6, tag='shuttle')


def sash(o, accent):
    """A labourer's tied belt, with the spare ends tucked off the working side."""
    k = o.k
    grid, v, w, n = panel(o, 'girdle')
    centre = v[grid[2]]
    weight = w[grid[2]]
    radial = unit((centre - np.array([0, .02, 0])) * [1., 1., 0.])
    a = np.linspace(0., tau, len(centre))[None, :]
    t = np.linspace(-1., 1., 14)[:, None]
    bunch = .018 + .0042*np.cos(6*t + np.cos(4*a)) + .0015*np.sin(7*t + 15*a)
    # The upper turn disappears into the bloused tunic, while the lower
    # edge must clear the wider skirt even when the porter bends forward.
    bunch += .015*ease(-t/.89) - .026*ease((t-.56)/.41)
    z = .0005 + .033*t + .006*np.sin(a+.24) + .003*np.cos(6*a+1.4*t)
    vertices = centre + bunch[..., None] * radial[None, :, :]*k + z[..., None]*[0., 0., k]
    tint = colour(accent) * (1.07 + .16*np.sin(7*t + np.cos(3*a)))[..., None]
    tint[[1, -2]] = colour(0x879c9a)
    o.sheet('Homespun', vertices, weight[None], tint, cyclic=False, tag='sash')
    knot = vertices[7, -13] + [.013, .012, 0.]
    o.bead('Homespun', knot, weight[-13], k*np.array([.032, .027, .024]), accent, n=16, m=10, tag='sash')
    u,vv = np.meshgrid(np.linspace(-1.,1.,15), np.linspace(-.14,1.14,23))
    curve = vv*np.pi
    tied = knot + k*np.stack((.023*u+.005*np.sin(3*curve),.03*np.sin(curve)+.004*np.cos(7*u),
                             .028*np.cos(curve)+.006*u),-1)
    colour_knot = colour(accent)*(.89+.15*np.cos(8*u-3*vv))[:,:,None]
    colour_knot[:,[0,-1]] *= 1.38
    o.sheet('Homespun',tied,weight[-13],colour_knot,cyclic=False,tag='sash')
    p, w, n = front(o, .734, centre[0, 2]/k+.018, -15, -9)
    p = p + .022 * k * n
    u = np.linspace(-1., 1., p.shape[1])[None, :]
    t = np.linspace(0., 1., len(p))[:, None]
    p[:, :, 2] += k*(.012*u - .016*(1. - t) * (1.-u**2))
    p[:, :, 1] += .007*np.sin(6*u + t)
    p[-1] = knot + k*np.column_stack((.015*u[0], -.017*u[0], .012*np.sin(3*u[0])))
    tint = colour(accent) * (.938 + .19 * np.cos(9*u + 3*t))[..., None]
    tint[[1, 3]] = colour(0x789091)
    o.sheet('Homespun', p, w, tint, cyclic=False, tag='sash')


def knee_patch(o):
    grid, v, w, n = panel(o, 'hose', 1)
    knee = o.a.joint('calf_r')[2]
    row = int(np.argmin(abs(v[grid[:, 10], 2] - knee)))
    keep = grid[max(row - 3, 0):row+4, 5:16]
    p, weights = v[keep] + o.k*.0033*n[keep], w[keep]
    tone = np.ones_like(p) * colour(0xbb8a58)
    tone[:, [0, -1]] *= .76
    tone[[0, -1]] *= .71
    o.sheet('Homespun', p, weights, tone, cyclic=False, tag='patch', scale=.24)
    for edge in ((0, slice(None)), (-1, slice(None)), (slice(None), 0), (slice(None), -1)):
        thread(o, p[edge], weights[edge], 0x72401d, .0017, 'patch')
        stitches(o, p[edge] + [0., .0019, 0.], weights[edge], 0xe1c492, 'patch', .0071)


def beard_shadow(o):
    """Dark follicles on Leon's jaw follow the animated skin surface."""
    key = o.pieces['visible'][0]
    mat, v, w, uv, f, c, n = o.buffers[key]
    x, y, z = ((v - np.mean(o.a.eye, axis=0))/o.k).T
    line = -.078 + .041 * ease((np.abs(x) - .014)/.047)
    line += .023 * np.exp(-(x/.021)**2)
    stubble = ease((line-z) / .014) * ease((y+.04)/.036) * ease((z+.137)/.029)
    stubble *= 1.-.93*np.exp(-(x/.024)**4 - ((z+.065)/.006)**2)
    tint = 1. - stubble[:, None] * [.33, .27, .20]
    o.buffers[key] = (mat, v, w, uv, f, c * tint, n)
    # Sample by triangle area, removing the bias toward dense loops at the lip.
    a, b, d = v[f].transpose(1, 0, 2)
    chance = stubble[f].mean(1)**1.31 * np.linalg.norm(np.cross(b-a, d-a), axis=1)
    keep = f[o.rng.choice(len(f), 1436, p=chance/chance.sum())]
    coeff = o.rng.dirichlet([1., 1., 1.], size=len(keep))
    sample = lambda val: np.einsum('ij,ijk->ik', coeff, val[keep])
    point, normal, weights = sample(v), unit(sample(n)), sample(w)
    tilt = normal + o.rng.normal(size=normal.shape) * .18 + [0., -.09, -.57]
    a = point - normal*.0004
    b = point + unit(tilt) * o.rng.uniform(.00075, .0029, size=(len(point), 1))
    x_axis = unit(np.cross(tilt, [0., 0., 1.]))
    y_axis = unit(np.cross(x_axis, tilt))
    offset = np.array([0., tau/3, 2*tau/3])
    rim = x_axis[:, None]*np.cos(offset)[None, :, None] + y_axis[:, None]*np.sin(offset)[None, :, None]
    hair = np.concatenate([a[:, None]+.000168*rim, b[:, None]], axis=1)
    tri = np.array([[0, 3, 1], [1, 3, 2], [2, 3, 0]]) + np.arange(len(hair))[:, None, None] * 4
    dye = o.hair * o.rng.uniform(.71, 1.23, size=(len(hair), 1))
    o.emit('Lock', hair, np.repeat(weights, 4, axis=0), hair[:, :, [0, 2]]/.034,
           tri.reshape(-1, 3), np.repeat(dye, 4, axis=0), tag='stubble')


def wear(o, key):
    # Dye and flour are attached to anatomical skin regions, not world space.
    i = o.pieces['visible'][0]
    mat, v, w, uv, f, c, n = o.buffers[i]
    tint = c.copy()
    for side, sign in LR:
        p = (v - o.a.joint('hand' + side))/o.k
        finger = np.maximum.reduce([w[:, o.rig.b[f'{k}_0{j}{side}']]
                                    for k in ('index', 'thumb', 'middle') for j in (1, 2, 3)])
        region = ease((.197-np.linalg.norm(p, axis=1))/.071)
        rubbed = .6 + .19*np.cos(p[:, 1]*132 + p[:, 2]*49) + .17*np.sin(p[:, 0]*227 - p[:, 2]*61)
        if key == 'irene':
            tint = between(tint, np.array([.19, .36, .56]), .54 * finger * rubbed)
        if key == 'anna':
            tint = between(tint, np.array([1.34, 1.28, 1.19]), .79 * region * rubbed)
        if key == 'leon':
            tint *= 1. - .14*region[:, None]*rubbed[:, None]
    o.buffers[i] = mat, v, w, uv, f, tint, n


def make_outfit(key, spec):
    tone = {k: int(spec[k][1:], 16) for k in ('dye', 'trim', 'leather', 'eyes', 'hair', 'accent', 'hose')}
    sex = 'female' if key in ('anna', 'irene', 'zoe') else 'male'
    a = motion.Human(sex, spec['age'], spec['height'], spec['mass'], spec['muscle'],
                     spec['form'], spec['features'])
    o = tailor.Outfit(key, a, skin=spec['portrait'], dye=tone['dye'], band=tone['trim'],
                      lining=tone['hose'], leather=tone['leather'], hair=tone['hair'], eyes=tone['eyes'])
    rolled = key in ('anna', 'leon')
    o.exposed(rolled)
    tailoring.collar_fit(o)
    o.brows()
    o.eyeset()
    o.hairline({'player': 'curly', 'leon': 'short', 'anna': 'capped', 'irene': 'capped',
                'zoe': 'veiled', 'stranger': 'receding'}[key])
    if key == 'player':
        o.whiskers(.51)
    if key == 'stranger':
        o.whiskers(.68)
    o.trunk(spec['hem'], ornate=key == 'player', tabard=key in ('player', 'anna'), collar=False)
    o.sleeves(rolled)
    tailoring.reshape(o)
    tailoring.shoulders(o)
    o.boots(spec['boot'])
    if key == 'anna':
        kerchief(o)
        apron(o, tone['accent'])
    if key == 'irene':
        o.veil(tone['accent'], 0x405c70, tail=.71)
        tailoring.scarf(o, tone['accent'], 0x405c70)
        shuttle(o)
    if key == 'leon':
        sash(o, tone['accent'])
        knee_patch(o)
    if key == 'zoe':
        occupations.linen(o)
        occupations.cuff(o, tone['accent'])
    if key == 'stranger':
        occupations.salt(o)
        occupations.cuff(o, None, repair=True)
        occupations.mantle(o, tone['accent'])
    portrait.dress(o, bakers.extra)
    if key == 'leon':
        beard_shadow(o)
    if key == 'player':
        # Use the district traveller's drafted mantle. The woven control net
        # also gives individual attachment points to the bag, edging and cowl.
        bakers.extra(o, [f'gore_{j}' for j in range(5)])
        bakers.extra(o, [f'wool_{i:02d}_{j:02d}' for i in range(13) for j in range(13)])
        # Preserve covered back faces. The duel camera can look beneath the
        # edge of the moving mantle during a high swing.
        tunic = o.pieces['tunic'][0]
        under = o.buffers[tunic]
        visitor.travelling_clothes(o)
        o.buffers[tunic] = under
        tailoring.mantle_clasp(o)
        boost = colour(tone['accent']) / np.maximum(1.e-4, colour(0x974835))
        for idx, (mat, v, w, uv, f, c, n) in enumerate(o.buffers):
            if mat == 'MadderWool':
                o.buffers[idx] = mat, v, w, uv, f, c*boost, n
    atelier.fitted(o)
    wear(o, key)
    o.drape = occupations.Cloaked(o) if key == 'stranger' else Drape(o)
    return o


def skin_maps(o, model, age):
    """Keep only the mapped head, neck, forearms and hands of the CC0 portrait."""
    material, v, w, uv, faces, c, normals = o.buffers[o.pieces['visible'][0]]
    with Image.open(TEXTURES / (material + '_C.png')) as image:
        rgb = np.array(image.convert('RGB'))
    h, width = rgb.shape[:2]
    pixels = np.rint(uv * [width-1, h-1]).astype('i')
    mask = np.zeros((h, width), dtype='u1')
    for triangle in pixels[faces]:
        cv2.fillConvexPoly(mask, triangle, 255)
    safe = cv2.dilate(mask, np.ones((49, 49), 'u1')) > 0
    rgb[~safe] = [123, 86, 59]
    model.resource[material + '_C'] = jpeg(rgb, 96)
    # Sample the district's metric wrinkle masks in the rest-space face plane.
    with Image.open(WEAVE / 'Expression_M.png') as image:
        chart = np.asarray(image.convert('RGB'), dtype='f') / 255.
    x, y, z = ((v - np.mean(o.a.eye, axis=0))/o.k).T
    sx = np.clip(np.rint((.5+x/.194)*1023), 0, 1023).astype(int)
    sy = np.clip(np.rint((.358-z/.194)*1023), 0, 1023).astype(int)
    density, flush, smooth = (chart[sy, sx] - [.14, .19, .42]).T
    fade = ease((y+.031)/.046) * ease((.096-abs(x))/.029) * ease((.119+z)/.031)
    value = 1. - density * (1.1 + .78*ease((age-23)/34.)) * fade
    tint = np.column_stack([value+.15*flush*fade, value-.47*flush*fade, value-.34*flush*fade])
    o.buffers[o.pieces['visible'][0]] = material, v, w, uv, faces, c*tint, normals
    # Fine, nonperiodic pore relief. The high-resolution pigment map stays unique.
    with Image.open(WEAVE / 'Visage_N.png') as texture:
        micro = np.array(texture)
    micro[:, :, 1] = 255 - micro[:, :, 1]
    model.resource['Pores_N'] = jpeg(micro)
    skin = {'player': [.97, .92, .88], 'anna': [.77, .67, .60],
            'irene': [.81, .74, .66], 'leon': [.67, .55, .46],
            'zoe': [.782, .688, .616], 'stranger': [.591, .486, .381]}[o.name]
    surface[material].update(color=skin, normalMap='Pores_N', normalScale=.46, rough=.7)
    surface['Cobbler'].update(rough=.63)
    surface['Lock'].update(rough=.71, normalScale=.52)


def sections(o):
    """Preserve separate arms for first person, but batch by view and material."""
    tags = {i: label for label, indices in o.pieces.items() for i in indices}
    face_tags = {'brows', 'lashes', 'beard', 'moust', 'eyes', 'cap', 'stray', 'locks',
                 'stubble', 'sheen', 'kerchief', 'veil'}
    arm_tags = {'sleeves', 'cuff'}
    groups = defaultdict(list)
    for i, (mat, v, w, uv, f, c, n) in enumerate(o.buffers):
        tag = tags[i]
        if o.name == 'leon' and tag in ('girdle','buckle'):
            continue
        if tag == 'visible':
            limb = np.abs(v[f, 0]).mean(axis=1) > .20
            for part, include in (('arms', limb), ('head', ~limb)):
                indices, compact = np.unique(f[include], return_inverse=True)
                groups[part, mat].append((v[indices], w[indices], uv[indices], compact.reshape(-1, 3),
                                         c[indices], n[indices]))
        else:
            part = 'arms' if tag in arm_tags else 'head' if tag in face_tags else 'body'
            groups[part, mat].append((v, w, uv, f, c, n))
    for (role, mat), group in groups.items():
        v, w, uv, f, c, n = zip(*group)
        offsets = np.cumsum([0] + [len(q) for q in v])
        faces = np.concatenate([q + offset for q, offset in zip(f, offsets)])
        lift = 1.33 if mat in ('Homespun', 'MadderWool', 'Brocade', 'Lock', 'Cobbler') else 1.
        yield role, mat, np.concatenate(v), np.concatenate(w), np.concatenate(uv), faces, np.concatenate(c)*lift, np.concatenate(n)


def clothe(o, model, spec, hands=None):
    skin_maps(o, model, spec['age'])
    if hands:
        hands.model.resource.update(model.resource)
    for part, mat, *data in sections(o):
        model.primitive(part + '_' + mat, mat, *data, view=part)
        if hands and part == 'arms':
            hands.mesh(mat, *data)
