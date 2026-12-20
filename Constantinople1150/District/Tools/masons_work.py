"""Six adult trades for the district repair sites, one shared three-clip format.

DESIGNS maps a placement's activity to a resident key. Call materials() after
the district finishes, then worker(key) for the dressed actor and motion bytes.
Tool contact points are in the actor frame (+Y forward, +X wearer's left).
The runtime places each actor 4 mm below the recorded work surface.
"""
import struct
from math import atan2, cos, degrees, pi, sin, tau

import numpy as np

import street_faces
from bakers import extra, reach, settle, tool, track
from motion import LR, Pose, Rotation, angle, ease, footpath, motion, twobone, unitrow, vector_rotation
from stonework import surfaces
from tailor import between, color
from wardrobe import Person


DESIGNS = {
    'strike': 'CrewMason', 'check': 'CrewSurveyor', 'observe': 'CrewForeman',
    'lift': 'CrewHauler', 'tamp': 'CrewRammer', 'fit': 'CrewSetter',
}
_ACTIVITY = {v: k for k, v in DESIGNS.items()}
# Thirty samples per second. Strike times are sample indices, not floating
# approximations of the bottoms of the three arcs.
COUNTS = dict(strike=156, check=184, observe=206, lift=72, tamp=132, fit=168)
IMPACTS = dict(strike=(23, 43, 69, 94, 109), tamp=(21, 49, 76, 108),
               fit=(29, 62, 91, 132))
LIFT_SECONDS = 2.4
SOLE = .004
CONTACTS = dict(strike=(0., .5, .8), tamp=(0., .6, .018), fit=(0., .6, .063))
_V = np.array
_UP = _V([0., 0., 1.])
_TOOL = {'strike': 'ShapingHammer', 'check': 'Level', 'observe': 'WaxTablet',
         'fit': 'SettingMaul', 'tamp': 'Rammer'}

_PEOPLE = {
    'strike': Person('CrewMason', 46, 1.763, 2, 0x813e2f, .561, 0x49352a, 0x645128,
                     form=(.74, .07, .19), muscle=.44, mass=.233, trim=0xe4b271,
                     hose=0x5b5042, shoe=0x483629, hat=0xd5bd90, linen=True,
                     beard=.62, rolled=True),
    'check': Person('CrewSurveyor', 36, 1.671, 1, 0x315e66, .147, 0x36251b, 0x5e4b33,
                    form=(.67, .21, .12), mass=.159, trim=0xcba672, shoe=0x6c492e,
                    scarf=0xb99a66, border=True, purse=True, boot=.148),
    'observe': Person('CrewForeman', 57, 1.718, 0, 0x475138, .311, 0x827264, 0x4d3524,
                      mass=.297, trim=0xb68748, hose=0x643b30, shoe=0x482e1e,
                      beard=.853, cut='receding', purse=True, border=True),
    'lift': Person('CrewHauler', 29, 1.795, 4, 0xb78949, .539, 0x272021, 0x33251d,
                   form=(.54, .28, .18), mass=.209, muscle=.56, trim=0x543b29,
                   hose=0x443c39, shoe=0x513522, hat=0x623928, beard=.227,
                   boot=.232, rolled=True),
    'tamp': Person('CrewRammer', 34, 1.741, 6, 0xd8c49b, .568, 0x20191a, 0x39271e,
                   form=(.295, .616, .089), mass=.17, muscle=.393, trim=0x6d3e36,
                   hose=0x594535, shoe=0x6c4334, beard=.391, rolled=True),
    'fit': Person('CrewSetter', 26, 1.704, 0, 0x465d79, .605, 0x644331, 0x455449,
                  form=(.814, .099, .087), mass=.11, muscle=.316, trim=0xd3b083,
                  hose=0x6d5843, shoe=0x573822, hat=0x8c5435, beard=.09,
                  rolled=True, boot=.177),
}

# Jaw, zygoma, bridge, nostrils, brow ridge, lid, height and lips, then
# fullness, mouth width, brow thickness, arch, tilt and chin taper.
_FACES = {
    'strike': ((.87, .43, .81, .34, .85, -.49, -.24, -.29),
               (.29, .44, 1.09, .82, -.42, -.69)),
    'check': ((-.62, .83, .32, -.19, .28, .41, .51, .33),
              (.42, -.46, .84, 1.07, .35, .57)),
    'observe': ((-.11, .71, .98, -.41, .72, -.66, .82, -.52),
                (.24, .37, 1.16, .69, -.68, .38)),
    'lift': ((.64, -.43, .12, .41, .46, .19, -.33, .27),
             (-.14, .76, 1.12, .62, .38, -.29)),
    'tamp': ((.46, .57, -.32, .87, .33, -.22, .44, .73),
             (.57, .34, .94, .84, .17, -.07)),
    'fit': ((-.47, -.34, .27, -.63, -.19, .31, .21, .19),
            (-.39, -.18, .81, .97, -.11, .62)),
}


def materials():
    # Same worn surface registration as the landing crew. These copies
    # participate in skinning without changing a district scene material.
    for name in ('Iron', 'Cedar', 'Rope', 'LeatherUmber'):
        if name in surfaces:
            surfaces.setdefault('Held'+name, dict(surfaces[name], person=True))


def _expression(o):
    # Keep the existing fitted eye and eyelid bones. Local shape fields
    # follow each face's registered lip seam, including attached hair.
    h = o.rig
    head = h.b['head']
    keys = ['crease_l', 'crease_r', 'cheek_l', 'cheek_r', 'brow_l', 'brow_r', 'chin']
    extra(o, keys)
    for key in keys:
        j = h.b[key]
        h.P[j], h.H[j], h.offsets[j] = head, h.H[head], 0.
    centre = np.mean(o.a.eye, axis=0)
    anchors, metric = street_faces.heights(o)
    for tag in ('visible', 'brows', 'moust', 'beard'):
        for i in o.pieces[tag]:
            mat, v, w, tex, faces, tint, normal = o.buffers[i]
            x, y, z = ((v-centre)*1000./o.k).T
            front = ease((y+9.)/22.)*ease((112.-abs(z))/11.)
            z = np.interp(z, anchors, metric)
            for side, g in LR:
                def weight(a, b, sx, sz):
                    return front*np.exp(-((x*g-a)/sx)**2-((z-b)/sz)**2)
                w = between(w, h.weight('brow'+side), ease((z-6.)/8.)*weight(28., 18., 23., 11.))
                w = between(w, h.weight('cheek'+side), .57*weight(39., -31., 22., 18.))
                w = between(w, h.weight('crease'+side), weight(23., -66., 14., 10.))
            lower = ease((-z-68.)/6.)*front*np.exp(-(x/29.)**2)
            w = between(w, h.weight('chin'), lower)
            o.buffers[i] = (mat, v, w, tex, faces, tint, normal)


def _apron(o, leather):
    # Trace a tapered panel over the actual tunic, including its fold weights.
    # A patched corner, stitched hem and irregular flecks follow the cloth.
    _, v, w, _, faces, _, n = o.buffers[o.pieces['tunic'][0]]
    width = int(faces[0, 2])
    grid = np.arange(len(v)).reshape(-1, width)
    waist = np.argmin(abs(v[grid[:, 0], 2]-o.a.joint('pelvis')[2]-.116*o.k))
    grid = grid[4:waist+1, np.arange(-15, 16) % (width-1)]
    pos = v[grid]+.0092*n[grid]
    weights = w[grid]
    u = np.linspace(-1., 1., pos.shape[1])[None, :]
    t = np.linspace(0., 1., pos.shape[0])[:, None]
    pos[:, :, 2] += (.011*np.cos(6.*u+.3)+.006*u)*(1.-t)
    pos[:, :, 1] += .008*np.sin(pi*t)*np.cos(11.*u+2.*t)
    material = 'Cobbler' if leather else 'Homespun'
    base = color(0x704730 if leather else 0xb69770)
    fade = .876+.064*np.sin(21.*u+7.*t)+.061*np.cos(16.*u-12.*t)
    fade *= 1.-.13*(u**2+(t-.6)**2)
    tint = fade[:, :, None]*base
    tint[1, :] *= .68
    tint[:, (1, -2)] *= .73
    tint[2:5, 5:11] *= _V([.74, .54, .43])
    o.sheet(material, pos, weights, tint, cyclic=False, tag='apron')
    for section in ((0, slice(None)), (slice(None), 0), (slice(None), -1)):
        o.tube('Homespun', pos[section], weights[section], .0026, base*.73, n=5, tag='seam')
    for j in range(4, 27, 2):
        v0 = pos[1, j:j+2]+.001*n[grid[1, j:j+2]]
        o.tube('Homespun', v0, weights[1, j:j+2], .00095, 0xcbb695, n=4, tag='seam')


def _wrap(o, side):
    # Soft guards around the wrist where the line slides between pulls.
    wrist = o.a.joint('hand'+side)
    axis = unitrow(o.a.joint('lowerarm'+side)-wrist)
    x = unitrow(np.cross(axis, _UP))
    y = np.cross(axis, x)
    key = 'lowerarm'+side
    def band(t, a):
        return wrist + o.k*(axis*t + (.031+.127*t)*(
            x*np.cos(a)+y*.89*np.sin(a)))
    angles = tau*np.arange(18)/18.
    rings = np.array([[band(t, a) for a in angles] for t in (.028, .037, .083, .099)])
    o.sheet('Cobbler', rings, key, 0x714934, tag='wraps')
    path = np.array([band(.032+.063*t, tau*3.27*t) for t in np.linspace(0., 1., 65)])
    o.tube('Homespun', path, key, .0031, 0xb69a71, n=5, tag='wraps')


# The origins of all impact tools lie on the centre of their striking face.
_HAMMER_GRIP = _V([0., -.209, .085])
_MAUL_SOCKET = _V([0., 0., .087])
_MAUL_AXIS = unitrow(_V([-.18, -.39, .903]))


def _hammer(f):
    f.rod('Cedar', (0., -.307, .085), (0., .048, .085), .0185, end=1.19, n=17, c=.87)
    # Reworked poll and a narrow peen. The lower face is flat.
    f.box('Iron', 0., 0., 0., .068, .066, .112, .005, c=.718)
    f.profile('Iron', [(-.031, .101), (.031, .101), (.013, .181),
                       (-.014, .181)], 0., .055, c=.776)
    f.box('Iron', 0., 0., .006, .071, .069, .019, .003, c=.936)
    for j in range(4):
        y = -.29+.019*j
        f.rod('LeatherUmber', (0., y, .085), (0., y+.016, .085), .0198,
              c=.712+.034*j, n=11)


def _level(f):
    f.box('Cedar', 0., 0., .004, .474, .03, .036, .004, c=.874, grain=1)
    for side in (-1, 1):
        f.beam('Cedar', (.193*side, 0., .031), (0., 0., .221), .027, .026, c=.84)
        f.rod('CopperThin', (.189*side, -.024, .027), (.189*side, .021, .027),
              .011, n=9, c=.806)
    for i in range(-7, 8):
        f.box('Iron', .024*i, -.0153, .008, .0023, .0018, .025 if i%3 == 0 else .014,
              c=.715)
    f.rod('CopperThin', (0., -.033, .217), (0., .021, .217), .011, n=10, c=.872)


def _plumb(f):
    f.rod('Rope', (0., 0., .001), (0., 0., -.125), .0023, n=8, c=.796)
    f.drum('Rope', 0., 0., -.124, .0041, .011, n=9, c=.717)
    f.lathe('Iron', 0., 0., -.188, [(0., .001), (.041, .018), (.049, .017),
            (.057, .009), (.069, .006)], n=13, c=.711)
    f.drum('CopperThin', 0., 0., -.144, .0184, .006, n=13, c=.89)


def _tablet(f):
    f.box('Cedar', 0., 0., -.019, .256, .175, .018, .004, c=.95)
    f.box('LeatherUmber', 0., 0., -.004, .225, .145, .005, .001, c=.65)
    f.box('LeatherUmber', 0., .075, -.002, .232, .007, .006, .001, c=.863)
    # Incised marks on dark wax, kept short and uneven.
    for i in range(11):
        x = -.086+.014*i
        y = .044+.005*cos(6*i)
        f.rod('Cedar', (x-.003, y-.019, .001), (x+.002, y, .001), .0012, n=4, c=.65)
    for side in (-1, 1):
        f.rod('Rope', (side*.068, .091, -.018), (side*.068, .083, .006),
              .0045, n=10, c=.777)


def _stylus(f):
    f.rod('CopperThin', (0., 0., 0.), (0., 0., .027), .001, n=8, end=5., c=.841)
    f.drum('Cedar', 0., 0., .024, .0058, .133, n=9, c=.884)
    f.box('CopperThin', 0., 0., .146, .015, .006, .031, .002, c=.858)


def _tamper(f):
    f.box('Cedar', 0., 0., .007, .242, .181, .127, .007, c=.85)
    f.box('Iron', 0., 0., 0., .248, .184, .023, .003, c=.782)
    f.box('Iron', 0., 0., .081, .245, .183, .017, .003, c=.6)
    f.lathe('Cedar', 0., 0., .113, [(0., .052), (.052, .057), (.128, .028),
            (.181, .021), (1.322, .02), (1.35, .026), (1.379, .021)], n=15, c=.843)
    for z, radius in ((.16, .058), (.238, .031), (1.422, .023)):
        f.drum('Iron', 0., 0., z, radius, .012, n=15, c=.652)
    for side in (-1, 1):
        f.beam('Cedar', (.088*side, 0., .106), (.018*side, 0., .258),
               .026, .042, c=.734)


def _maul(f):
    # A broad wooden shoe and a swept haft, held in both hands.
    f.box('Cedar', 0., 0., 0., .193, .125, .118, .011, c=.874)
    for side in (-1, 1):
        f.box('LeatherUmber', .068*side, 0., .001, .026, .13, .121, .006, c=.736)
    f.rod('Cedar', _MAUL_SOCKET, _MAUL_SOCKET+.832*_MAUL_AXIS, .026,
          end=.809, n=15, c=.927)
    for d in (.073, .107, .136, .798):
        f.rod('Rope', _MAUL_SOCKET+d*_MAUL_AXIS, _MAUL_SOCKET+(d+.021)*_MAUL_AXIS,
              .029, n=13, c=.871)


def _outfit(activity):
    name = DESIGNS[activity]
    shape, expression = _FACES[activity]
    street_faces.SHAPES.setdefault(name, shape)
    street_faces.EXPRESSION.setdefault(name, expression)
    o = _PEOPLE[activity]()
    _expression(o)
    if activity in ('strike', 'tamp'):
        _apron(o, activity == 'strike')
    if activity == 'lift':
        for side, _ in LR:
            _wrap(o, side)
    forms = {'strike': (_hammer,), 'check': (_level, _plumb),
             'observe': (_tablet, _stylus), 'tamp': (_tamper,), 'fit': (_maul,)}
    if activity in forms:
        keys = [_TOOL[activity]]
        if activity == 'check':
            keys.append('Plumb')
        if activity == 'observe':
            keys.append('Stylus')
        extra(o, keys)
        for key, shape in zip(keys, forms[activity]):
            # The anatomical Root can be several millimetres forward of
            # the actor origin. Cancel it for independently placed tools.
            o.rig.offsets[o.rig.b[key]] = -o.rig.H[0]
            tool(o, key, shape)
    o.soles = [o.buffers[i][1][:, 2].min() for i in o.pieces['shoes']]
    return o


def _base(o, t, lean, offset, twist, roll, gaze, stance=.132, fore=.059):
    p = Pose(o.rig)
    p.grips = {}
    settle(p, t, lean, offset, twist, roll, gaze, stance, fore)
    ankles = [_V([g*stance*o.k, .008+g*fore, o.a.joint('foot'+s)[2]+SOLE-o.soles[i]])
              for i, (s, g) in enumerate(LR)]
    p.legs(ankles, 8.75, [0., 0.])
    # The lower tunic shares the moving knee's forward pitch. Leave the
    # entirely free fabric behind the hips to settle under its own weight.
    if o.hem > .45:
        pitch = []
        for s, _ in LR:
            d = p.pos('calf'+s)-p.pos('thigh'+s)
            pitch.append(degrees(atan2(d[1], -d[2])))
        for j in (0, 1, 2, 6, 7):
            lateral = sin(j*pi/4.)
            bend = sum(pitch)*.5 if j == 0 else pitch[0 if lateral > 0. else 1]
            fraction = .53 if j == 0 else .76 if j in (1, 7) else .56
            # Keep the stone dresser's apron on the near side of both
            # trestles, the deeper of which starts only .295 m ahead.
            if o.name == DESIGNS['strike']:
                fraction *= .186
            p.bone('fold_'+str(j), angle(fraction*bend, 'X')@angle(-lateral*.176*bend, 'Y'))
    return p


def _hold(p, s, g, grip, direction, back, curl=59., elbow=.21, thumb=43.):
    got = reach(p, s, g, grip, direction, back, curl, elbow=elbow, thumb=thumb)
    # Record solved grip, independent of the prop transform, for CPU checks.
    p.grips[s] = got


def _shaft(p, s, g, grip, direction, radius, slack=0., elbow=.215, dorsal=None, lead=0.):
    # Wrap the metacarpals across the shaft. The grip point lies between
    # the curled second phalanges and the palm, forward of the hand heel.
    axis = unitrow(direction)
    forward = -g*unitrow(np.cross([g, .097, .028] if dorsal is None else dorsal, axis))
    back = -g*np.cross(axis, forward)
    wide = (radius-.016)/.006
    spread = (.0034+radius+.005*slack)*back-(.035-.004*wide-lead)*forward
    _hold(p, s, g, grip+spread, forward, back, 0., elbow, 45.)
    # The little finger's shorter reach needs much less bending than
    # the long fingers. These limits are measured on the
    # shared base hand, for the line and the thickest ash handle.
    narrow = _V([[33., 49., 25.], [35., 58., 31.], [26., 49., 33.], [4., 28., 22.]])
    broad = _V([[31., 36., 24.], [32., 46., 28.], [24., 38., 26.], [3., 21., 20.]])
    curls = np.deg2rad(narrow+wide*(broad-narrow))*(1.-.39*slack)
    local = p.R[p.rig.b['hand'+s]].T@(g*axis)
    for finger, bends in zip(('index', 'middle', 'ring', 'pinky'), curls):
        for j, bend in enumerate(bends):
            p.bone(finger+'_0'+str(j+1)+s, Rotation.from_rotvec(bend*local).as_matrix())
    p.grips[s] -= spread
    p.targets[s] = _V(grip)
    # Opposing thumb extends around the near side of the handle.
    a, b, c = ['thumb_0'+str(i)+s for i in (1, 2, 3)]
    h = p.rig
    u, v = h.a.joint(b)-h.a.joint(a), h.a.joint(c)-h.a.joint(b)
    root = p.pos(a)
    end = grip - back*(radius+.004) - forward*(radius+.008) + axis*.037
    pivot = twobone(root, end, -forward+.35*axis, np.linalg.norm(u), np.linalg.norm(v))
    for key, orig, dest in ((a, u, pivot-root), (b, v, end-pivot)):
        current = p.R[h.b[key]]
        p.bone(key, vector_rotation(current@orig, dest)@current, world=True)
    d = h.a.joint(c, True)-h.a.joint(c)
    current = p.R[h.b[c]]
    p.bone(c, vector_rotation(current@d, forward-.16*axis-.307*back)@current, world=True)


def _arc(activity, t):
    # A short follow-through/recoil after each contact, then a longer
    # reset. All three tools coast above the surface between clusters.
    n = COUNTS[activity]
    frame = t*n
    impact = IMPACTS[activity]
    if frame < impact[0]:
        frame += n
    i = max(j for j, f in enumerate(impact) if f <= frame)
    gap = (impact[i+1] if i+1 < len(impact) else impact[0]+n)-impact[i]
    x = frame-impact[i]
    # The last few samples accelerate into contact. The next frame is
    # already rebounding. A tamper stays planted while its weight settles.
    wait = 3. if activity == 'tamp' else 0.
    rebound = .16*ease(x/2.)*(1.-ease((x-2.)/3.)) if not wait else 0.
    rest = ease((x-wait)/min(6., .3*gap))
    lift = ease((x-max(gap-18., wait+1.))/min(10., gap*.4))
    fall = 1.-max(0., (x-(gap-6.))/6.)**2
    amplitude = (.851, .717, .963, .812, .887)[i]
    return (.119*rest+amplitude*.851*lift)*fall+rebound


def _impact(activity):
    return _V(CONTACTS[activity])+SOLE*_UP


def _strike(o, t, walk):
    u = tau*t
    lift = _arc('strike', t)
    rest = ease((t-.738)/.089)*(1.-ease((t-.872)/.095))
    if walk:
        p = _walking(o, t)
        rot = angle(-11.)@angle(-32.+9.*sin(u), 'X')
        grip = _V([-.308, .147+.076*cos(u), .975+.029*sin(u)])
    else:
        p = _base(o, t, 27.2-5.9*lift+1.55*sin(u), [-.018+.021*lift, .005, -.081+.024*lift],
                  -8.7+7.4*lift, 2.1*sin(2*u), (-5.*sin(u)+12.*rest, -42.+17.*rest))
        rest_rot = angle(-29.)
        rot = angle(-29.-7.*lift)@angle(53.*lift, 'X')
        grip = _impact('strike') + rest_rot@_HAMMER_GRIP
        grip += _V([-.042*lift, -.053*lift, .142*lift])
        _hold(p, '_l', 1, [.188-.079*rest, .433+.017*sin(u), .868+.027*rest+.008*lift],
              [-.213, 1., -.164], [.26, .16, 1.], 17., .15, 13.)
    p.bone('ShapingHammer', rot, grip-rot@_HAMMER_GRIP, True)
    _shaft(p, '_r', -1, grip, rot[:, 1], .02, elbow=.24, lead=.0068)
    return p.solve()


def _check(o, t, walk):
    u = tau*t
    examine = ease((t-.186)/.16)*(1.-ease((t-.626)/.163))
    p = _walking(o, t) if walk else _base(
        o, t, 8.1+5.7*examine, [.016*sin(u), .02+.026*examine, -.039-.016*examine],
        5.9*cos(u), -2.2*sin(u), (12.*sin(u), -19.6-15.4*examine), .106, .042)
    base = _V([.015*sin(u), .376+.073*examine, 1.025+.113*examine+.014*sin(3.*u)])
    if walk:
        base = _V([.018*sin(u), .336, 1.047+.024*cos(2.*u)])
    turn = angle(6.2*cos(u))
    rot = turn@angle((6.9-6.5*examine)*cos(2.*u), 'Y')
    p.bone('Level', rot, base, True)
    pivot = base+rot@_V([0., -.029, .217])
    bob = turn@angle((3.1-2.9*examine)*sin(6.*u), 'Y')
    p.bone('Plumb', bob, pivot, True)
    for s, g in LR:
        grip = base+rot@_V([.163*g, 0., .022])
        _shaft(p, s, g, grip, rot[:, 0]*g, .022, dorsal=-rot[:, 2], lead=.0118)
    return p.solve()


def _observe(o, t, walk):
    u = tau*t
    watch = ease((t-.249)/.131)*(1.-ease((t-.688)/.146))
    p = _walking(o, t) if walk else _base(
        o, t, 8.4-6.1*watch, [.023*cos(u), .012, -.031+.008*watch],
        -6.1+13.*watch, -2.9*cos(u), (5.+watch*(14.+12.*sin(2.*u)), -36.+41.*watch))
    base = _V([.048, .321+.041*(1.-watch), 1.062+.031*cos(2.*u)-.049*watch])
    rot = angle(-12.+6.*sin(u))@angle(16.+2.7*cos(u), 'X')
    if walk:
        base = _V([.057, .321, 1.09+.017*cos(2.*u)])
        watch = 1.
    p.bone('WaxTablet', rot, base, True)
    _hold(p, '_l', 1, base+rot@_V([.097, -.023, -.031]),
          rot@_V([-.84, .53, -.264]), rot@_V([.16, .029, -.982]), 11., .11, 18.)
    stroke = _V([-.032+.029*cos(4.*u), -.015+.013*sin(12.*u), .002+.005*(1.+cos(12.*u))])
    tip = base+rot@stroke+_V([-.127, -.01, .072])*watch
    shaft = rot@angle(-7.-18.*watch, 'X')@angle(-38.-11.*watch, 'Y')
    p.bone('Stylus', shaft, tip, True)
    _hold(p, '_r', -1, tip+shaft@_V([0., 0., .104]), [.622, .531, -.572],
          [-.64, .071, .83], 43., .15, 39.)
    return p.solve()


def _lift(o, t, walk):
    if walk:
        return _walking(o, t).solve()
    u = t*tau
    phase = (2.*t) % 1.
    pull = ease(phase*2.) if phase <= .5 else 1.-ease((phase-.5)*2.)
    release = ease((phase-.5)/.13)*(1.-ease((phase-.813)/.187))
    p = _base(o, t, 10.-11.*pull, [.012*sin(u), .036-.057*pull, -.033-.061*pull],
              2.6*sin(u), 1.8*sin(2.*u), (4.*sin(u), 12.-27.*pull), .158, .084)
    for s, g in LR:
        grip = _V([g*.11, .42, 1.32+SOLE-.34*pull])
        _shaft(p, s, g, grip, _UP, .016, release, .12+.16*pull)
    return p.solve()


def _tamp(o, t, walk):
    u = t*tau
    lift = _arc('tamp', t)
    if walk:
        p = _walking(o, t)
        base = _V([-.337, .229+.055*sin(u), .183+.023*cos(2.*u)])
        rot = angle(4.*cos(u), 'X')
    else:
        p = _base(o, t, 25.7-7.2*lift, [.016*sin(u), .086-.028*lift, -.122+.079*lift],
                  1.6+3.*sin(u), -2.4, (-3.+5.*sin(u), -36.+4.7*lift), .154, -.077)
        base = _impact('tamp')+lift*_V([.021*sin(u), -.015, .185])
        rot = angle(lift*3.21, 'X')@angle(lift*1.8*sin(u), 'Y')
    p.bone('Rammer', rot, base, True)
    for s, g in LR:
        if walk and g > 0:
            continue
        h = .831 if walk else 1.12 if g < 0 else .891
        _shaft(p, s, g, base+rot@_V([0., 0., h]), rot[:, 2], .021)
    return p.solve()


def _fit(o, t, walk):
    lift = _arc('fit', t)
    u = tau*t
    if walk:
        p = _walking(o, t)
        rot = angle(22.)@angle(17.+6.*cos(u), 'X')
        base = _V([-.295, .127+.047*sin(u), 1.011])-rot@(_MAUL_SOCKET+.63*_MAUL_AXIS)
    else:
        p = _base(o, t, 57.-10.*lift, [-.011, -.026, -.208+.054*lift],
                  4.-7.*lift, -3.2-2.*lift, (3.*sin(u), -46.+5.*lift), .185, .088)
        rot = angle(6.*sin(u)*lift)@angle(17.*lift, 'X')
        pivot = _MAUL_SOCKET+.69*_MAUL_AXIS
        base = _impact('fit')+pivot-rot@pivot+lift*_V([-.014, -.026, .076])
    p.bone('SettingMaul', rot, base, True)
    for s, g in LR:
        if walk and g > 0:
            continue
        d = .63 if walk else .718 if g < 0 else .536
        grip = base+rot@(_MAUL_SOCKET+d*_MAUL_AXIS)
        _shaft(p, s, g, grip, rot@_MAUL_AXIS, .022, elbow=.26)
    return p.solve()


def _walking(o, t):
    p = motion(o.rig, t, 'Walk', o.name)
    # Preserve the district gait and adjust its nominal support height to
    # the measured soles and the same actor origin used in the task.
    ankles, heels = [], []
    for i, (s, g) in enumerate(LR):
        y, z, pitch = footpath(t+.5*i, o.rig.stride, o.k)
        ground = o.a.joint('foot'+s)[2]+SOLE-o.soles[i]
        ankles.append(_V([.074*o.k*g, .012*o.k+y, ground+z]))
        heels.append(pitch)
    p.legs(ankles, 4.8, heels)
    p.errors, p.targets, p.grips = [], {}, {}
    return p


_PLAY = dict(strike=_strike, check=_check, observe=_observe, lift=_lift, tamp=_tamp, fit=_fit)


def pose(o, t, walking=False):
    return _PLAY[_ACTIVITY[o.name]](o, t % 1., walking)


def worker(name):
    """Return the outfit and the standard bone-count, stride and three tracks."""
    activity = _ACTIVITY[name]
    o = _outfit(activity)
    count = COUNTS[activity]
    task = track(name, count, count/30., lambda t: pose(o, t))
    walk = track(name+' carry', 36, 1.12, lambda t: pose(o, t, True))
    return o, struct.pack('<if', len(o.rig.H), 100.*o.rig.stride)+task+task+walk


def _verify():
    """Rebuild twice, including all LODs, without writing city or cache files."""
    import hashlib
    import json
    from unittest.mock import patch
    import ensemble
    import paving_crew
    import tailor
    from stonework import DATA

    surfaces.update(json.loads((DATA/'world.json').read_bytes())['materials'])
    materials()

    def encode(key):
        with patch.object(tailor, 'nap'), patch.object(ensemble, 'writebytes') as save:
            o, raw = worker(key)
            report = ensemble.rig_mesh(o)
            geo = save.call_args.args[1]
        assert report['key'] == key and len(report['lods']) == 4
        return o, raw, hashlib.sha256(geo+raw).hexdigest()

    def decode(o, raw):
        bones, stride = struct.unpack_from('<if', raw)
        assert bones == len(o.rig.H) and abs(stride-100.*o.rig.stride) < .0001
        start = 8
        for j in range(3):
            count, seconds = struct.unpack_from('<if', raw, start)
            start += 8
            data = np.frombuffer(raw, '<f4', count*bones*7, start).reshape(count, bones, 7)
            start += data.nbytes
            assert np.isfinite(data).all() and seconds > 0.
            yield data, seconds
        assert start == len(raw)

    def forward(o, data):
        # Decode the actual serialized tracks, including root and tool joints.
        local = data.astype('f8')
        quat = local[:, :, :4].reshape(-1, 4)
        assert np.abs(np.linalg.norm(quat, axis=1)-1.).max() < 1.e-6
        R = Rotation.from_quat(quat).as_matrix().reshape(*data.shape[:2], 3, 3)
        P = local[:, :, 4:]*.01
        for i, j in enumerate(o.rig.P):
            if j >= 0:
                P[:, i] = P[:, j]+np.einsum('nij,nj->ni', R[:, j], P[:, i])
                R[:, i] = R[:, j]@R[:, i]
        return P, R

    def ground(o, P, R):
        floor = []
        for i in o.pieces['shoes']:
            _, v, w, *_ = o.buffers[i]
            mask = v[:, 2] < .062
            ids = np.flatnonzero(w[mask].max(0) > 1.e-6)
            z = R[:, ids, 2, :]
            delta = P[:, ids, 2]-(z*o.rig.H[None, ids, :]).sum(2)
            wt = w[mask][:, ids]
            world_z = np.einsum('ntj,pt,pj->np', z, wt, v[mask])+delta@wt.T
            floor.append(world_z.min(1)-SOLE)
        return np.asarray(floor)

    for _, activity, x, y, z, yaw in paving_crew.WORKERS:
        if activity in paving_crew.CONTACTS:
            a = np.deg2rad(yaw)
            _, forward_m, height = CONTACTS[activity]
            point = [x+forward_m*cos(a), y+forward_m*sin(a), z+height]
            assert np.max(abs(_V(point)-paving_crew.CONTACTS[activity])) < 1.e-8

    for activity, name in DESIGNS.items():
        o, raw, checksum = encode(name)
        assert encode(name)[2] == checksum, name
        (task, seconds), (chat, duration), (walking, _) = decode(o, raw)
        assert np.array_equal(task, chat) and seconds == duration
        assert len(task) == COUNTS[activity]
        for data, walk in ((task, False), (walking, True)):
            assert np.array_equal(data[0], pose(o, 1., walk).local())
            P, R = forward(o, data)
            feet = ground(o, P, R)
            if walk:
                assert np.max(abs(feet.min(0))) < .0011
                continue
            assert np.max(abs(feet)) < .00001
            if activity in IMPACTS:
                joint = o.rig.b[_TOOL[activity]]
                target = _impact(activity)
                error = P[list(IMPACTS[activity]), joint]-target
                assert np.max(abs(error)) < .00001
                # A rolled head could dig below the surface between strikes.
                v = np.vstack([o.buffers[i][1] for i in o.pieces['tool']])
                z = R[:, joint, 2]@v.T+P[:, joint, 2, None]
                assert z.min() >= target[2]-.00001
            if activity == 'lift':
                assert abs(seconds-LIFT_SECONDS) < 1.e-6
                for i in range(len(data)):
                    p = pose(o, i/len(data))
                    phase = (i % 36)/18.
                    u = ease(phase if phase <= 1. else 2.-phase)
                    for s, g in LR:
                        goal = _V([.11*g, .42, SOLE+1.32-.34*u])
                        assert np.linalg.norm(goal-p.grips[s]) < .00001
        print(name, 'repeatable mesh and clips', checksum[:12])


if __name__ == '__main__':
    _verify()
