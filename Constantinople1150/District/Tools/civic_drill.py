"""Two palace trainees rehearsing a fictional, synchronized wooden-sword drill.

Use horizontal actor yaw 0 and 180 at the two marks and identical normalized
Idle time. All angles below are model-space angles. A model faces +Y and its
left hand is on +X. The choreography needs no travelling root or runtime IK.
"""
from math import pi, sin, cos, tau
import struct

import numpy as np
from scipy.interpolate import PchipInterpolator

from bakers import extra, reach, settle, tool, track
from civic_dress import dress
from motion import Pose, angle, ease, unitrow, vector_rotation
from stonework import finish, surfaces


NAMES = ('DrillEast', 'DrillWest')
MARKS = ((52.50, 169.50, 0.), (53.95, 169.50, 180.))
GAP = MARKS[1][0] - MARKS[0][0]
DURATION = 9.
FRAMES = 360
EDGE = .019
SWORD = 'PracticeSword'
SHIELD = 'PracticeShield'

# Seconds, attacker index, contact measured in the first player's frame,
# then the grip centres of both players in their respective local frames.
# High opening, answer, quick riposte, feint and a pair of closing beats.
_BEATS = (
    (1.225, 0, (.032, .751, 1.557), (-.188, .606, 1.350), (-.244, .422, 1.183)),
    (2.700, 1, (-.091, .703, 1.384), (-.184, .469, 1.155), (-.252, .608, 1.272)),
    (3.550, 0, (.072, .764, 1.500), (-.201, .596, 1.268), (-.214, .400, 1.145)),
    (5.950, 0, (-.021, .771, 1.606), (-.224, .608, 1.367), (-.190, .401, 1.266)),
    (6.900, 1, (-.049, .690, 1.455), (-.246, .423, 1.167), (-.207, .601, 1.282)),
)
CONTACTS = tuple(row[0] for row in _BEATS)
IMPACTS = tuple((t, NAMES[attacker], (MARKS[0][0] + y, MARKS[0][1] - x, z))
                for t, attacker, (x, y, z), *_ in _BEATS)
_MIRROR = np.array([-1., -1., 1.])


def materials():
    """Reuse the city's wood recipe and the dockworkers' animated wood slot."""
    if 'Wood' not in surfaces:
        # A stand-alone character pack can precede the architectural pass.
        finish('Wood', rough=1., metal=1., repeat=(.48, 1.81),
               colorMap='Wood_C', normalMap='Wood_N', armMap='Wood_M')
    surfaces.setdefault('HeldWood', dict(surfaces['Wood'], person=True))


def _waster(f):
    # The narrow blade has an unsharpened end. Its broad axis, local X,
    # faces the other wooden edge at each contact. Origin is inside the fist.
    f.box('Wood', 0., 0., .092, 2. * EDGE, .025, .642, .004, c=1.14, grain=3)
    f.lathe('Wood', 0., 0., 0., [(.727, .012), (.736, .013), (.743, .009), (.746, .003)],
            12, c=1.05)
    f.lathe('Wood', 0., 0., 0., [(-.109, .018), (-.103, .024), (-.088, .025),
                              (-.077, .017), (-.068, .014), (.071, .014), (.085, .022)],
            12, c=.71)
    f.drum('Cobbler', 0., 0., -.066, .0155, .132, 16, b=.0024, c=(61, 31, 16))
    for j in range(10):
        f.ring('Cobbler', 0., 0., -.059 + .013 * j, .0155, .0019, 14, 4,
               c=(91, 52, 27))
    f.box('Wood', 0., 0., .067, .158, .033, .029, .006, c=.72, grain=1)
    for sign in (-1, 1):
        f.box('Wood', sign * .074, 0., .061, .024, .037, .039, .005, c=.59)
    f.drum('Cobbler', 0., 0., .095, .022, .016, 12, b=.002, c=(71, 39, 22))


def _roundel(f, second):
    # The actual handle is clear of the backing. The fist is behind the
    # disc rather than embedded in it. A dull leather binding covers the rim.
    f.rod('Wood', (0., -.083, 0.), (0., .083, 0.), .0165, n=14, c=.68)
    for side in (-1., 1.):
        f.box('Wood', 0., .078 * side, -.014, .043, .028, .093, .005, c=.72, grain=3)
    f.lathe('Wood', 0., 0., 0., [(.068, .175), (.071, .192), (.080, .194),
                              (.089, .183), (.099, .125), (.104, .057)], 36, c=.91)
    f.ring('Cobbler', 0., 0., .079, .19, .0086, 40, 6, c=(60, 32, 17))
    paint = (50, 103, 119) if second else (155, 65, 32)
    f.lathe('Wood', 0., 0., 0., [(.089, .181), (.095, .166), (.101, .136),
                              (.099, .133)], 40, c=paint, caps=False)
    f.lathe('Wood', 0., 0., 0., [(.102, .071), (.109, .069), (.111, .058),
                              (.133, .046), (.146, .026), (.149, .007)], 24, c=.66)
    for j in range(10):
        a = j * tau / 10.
        f.drum('CopperThin', .15 * cos(a), .15 * sin(a), .098, .0058, .0037,
               8, b=.001, c=(162, 100, 39))


def _equipment(o, player):
    extra(o, [SWORD, SHIELD])
    tool(o, SWORD, _waster)
    tool(o, SHIELD, lambda f: _roundel(f, player))


def _meeting(row):
    """Offset both straight blades by one half-width from a common plane.

    Direction and grip are solved in a shared coordinate system. Each
    weapon's long chamfered edge touches the other edge at the same instant.
    """
    _, _, point, first, second = row
    a = np.asarray(first)
    b = _MIRROR * second + [0., GAP, 0.]
    da, db = unitrow(point - a), unitrow(point - b)
    n = unitrow(np.cross(da, db))
    if n[0] < 0.:
        n = -n
    return ((a - n * EDGE, da, n),
            (np.asarray(second) + _MIRROR * n * EDGE, _MIRROR * db, -_MIRROR * n))


def _key(grip, point, shield, lean, twist, side, fore, sink, edge=(.82, -.55, .06)):
    return np.r_[grip, unitrow(np.array(point)), edge, shield, lean, twist, side, fore, sink]


def _guard(player, variant=0.):
    height = .035 * player
    return _key((-.25 + .026 * variant, .364 - .024 * variant, 1.119 + height + .029 * variant),
                (.17 + .09 * variant, .42 + .052 * variant, .87),
                (.257 + .024 * player, .381 + .012 * variant, 1.192 + height),
                6. - variant, 9. + 3. * variant, .023 * variant, -.008, -.059 - .012 * variant)


def _cycle(player):
    """Interpolate recovery, preparation, the instant of contact and recoil."""
    keys = {0.: _guard(player, .37 - .72 * player)}
    for j, beat in enumerate(_BEATS):
        at, lead, _, _, _ = beat
        grip, point, edge = _meeting(beat)[player]
        high = beat[2][2] > 1.49
        active = player == lead
        if active:
            prepare = _key((-.397, .291, 1.324 if high else 1.185),
                           (-.38, .12, .93) if high else (-.53, .56, .58),
                           (.242, .407, 1.249), 5., 17., .036, -.036, -.072)
            impact = _key(grip, point, (.321, .324, 1.129 + .05 * high),
                          9.7, -15., -.036, .054, -.077, edge)
        else:
            prepare = _key((-.278, .339, 1.083 + .076 * high),
                           (.05, .39, .94), (.241, .412, 1.281),
                           6., 12., .036, -.019, -.068)
            impact = _key(grip, point, (.307, .378, 1.248 + .042 * high),
                          7., -6., .031, -.012, -.081, edge)
        rest = _guard(player, (-1) ** (j + player) * .88)
        # The defender follows the wind-up a fraction later. The short
        # intervals either side of contact keep a crisp impact and rebound.
        keys[at - .418] = rest
        keys[at - (.228 if active else .164)] = prepare
        keys[at - .055] = .39 * prepare + .61 * impact
        keys[at - .025] = .16 * prepare + .84 * impact
        keys[at] = impact
        keys[at + .050] = .13 * prepare + .87 * impact
        withdraw = .48 * rest + .52 * impact
        withdraw[0] -= .031
        withdraw[3] -= .12
        keys[at + .165] = withdraw
        keys[at + .388] = _guard(player, -.69 if active else .52)
    # A false start and a visible rest after the fifth exchange.
    keys[4.578] = _guard(player, -.58)
    keys[4.844] = _key((-.29, .428, 1.249), (.024, .59, .84), (.282, .432, 1.296),
                       8., -9., -.022, .032, -.077) if not player else _guard(player, .95)
    keys[5.166] = _guard(player, .29)
    keys[7.88] = _key((-.297, .323, 1.053), (-.29, .62, .71), (.282, .31, 1.061),
                      3., 4., .006, -.031, -.037)
    keys[8.34 + .16 * player] = _guard(player, .84)
    # Repeat the two neighbouring keys across the splice so even the
    # derivative of the final sample joins the beginning of the next lap.
    times = np.array(sorted(keys))
    data = np.stack([keys[k] for k in times])
    return PchipInterpolator(np.r_[times[-2:] - DURATION, times, times[:2] + DURATION],
                             np.vstack((data[-2:], data, data[:2])))


_CURVES = tuple(_cycle(player) for player in (0, 1))


def _feet(p, player, sec):
    """Small step, plant, then recover. Each foot moves only off the floor."""
    p.plants = []
    for suffix, sign in (('_l', 1.), ('_r', -1.)):
        fore = -.108 if sign > 0 else .122
        turn = -17. if sign > 0 else 5.5
        advance = lift = tilt = 0.
        for at, lead, *_ in _BEATS:
            if (player == lead) != (sign < 0.):
                continue
            arrive = ease((sec - at + .394) / .252)
            leave = ease((sec - at - .124) / .272)
            advance += (arrive - leave) * (.116 if sign < 0. else -.062)
            swing = sin(pi * arrive) ** 2 + sin(pi * leave) ** 2
            lift += .039 * swing
            tilt += 5. * swing * (arrive - leave - .5)
        floor = p.rig.a.joint('foot' + suffix)[2] + .011 * p.rig.k
        target = np.array([sign * (.143 + .012 * player), fore + advance, floor + lift])
        p.plants.append((target, tilt, turn))


def _frame(axis, transverse):
    z = unitrow(axis)
    y = unitrow(np.cross(z, transverse))
    return np.column_stack([np.cross(y, z), y, z])


def _wrap_fingers(p, side, grip, across, back):
    """Close each finger about the physical handle, preserving phalanx length.

    Follow chords around the shaft. Long proximal segments need a slightly
    larger orbit than the tips to keep their pads off the wood. The thumb
    crosses the index finger on the outside of this curl.
    """
    rig, a = p.rig, p.rig.a
    forward = np.cross(back, across)
    sign = 1. if side == '_r' else -1.

    def bend(finger, j, target):
        name = finger + '_0' + str(j) + side
        old = p.R[rig.b[name]].copy()
        # Refresh the current pivot after rotating its immediate parent.
        p.bone(name, old, world=True)
        base = p.pos(name)
        if j < 3:
            vec = a.joint(finger + '_0' + str(j + 1) + side) - a.joint(name)
        else:
            vec = a.joint(name, True) - a.joint(name)
        direction = target(base, np.linalg.norm(vec))
        p.bone(name, vector_rotation(old @ vec, direction) @ old, world=True)

    for finger in ('index', 'middle', 'ring', 'pinky'):
        def curve(base, length):
            delta = base - grip
            x = float(delta @ forward)
            y = float(delta @ back)
            radius = max(.001, np.hypot(x, y))
            reach = (.030, .0275, .025)[j - 1] * rig.k
            arc = np.arccos(np.clip((radius * radius + reach * reach - length * length)
                                    / (2. * radius * reach), -.99, .99))
            theta = np.arctan2(y, x) - arc
            return (reach * cos(theta) - x) * forward + (reach * sin(theta) - y) * back

        for j in (1, 2, 3):
            bend(finger, j, curve)
    for j, (x, y, z) in enumerate(((.042, -.049, -.002), (.034, -.027, -.039),
                                   (.006, -.005, -.043)), 1):
        tip = grip + rig.k * (sign * x * across + y * forward + z * back)
        bend('thumb', j, lambda base, length: tip - base)


def _skirts(p, player):
    """Bias the eight existing skirt levers around each planted knee."""
    # The blue tunic is cut wider. Preserve the straight fall at the hem
    # by adding only the extra ease needed by the bent leg in each cut.
    fit = (.71, .66)[player]
    hip = p.pos('pelvis')
    inverse = p.R[p.rig.b['pelvis']].T
    knee = {g: p.pos('calf' + s) - hip for s, g in (('_l', 1.), ('_r', -1.))}
    front = max(knee[1][1], knee[-1][1])
    for j in range(8):
        sign = 1 if j <= 4 else -1
        leg = knee[sign]
        row = min(j, 8 - j)
        swing = max(0., leg[1] - .081)
        lift = (.36 * max(0., front - .109), .35 * swing, .11 * swing, 0., 0.)[row]
        fore = (.52 * max(0., front - .109), .64 * swing, .36 * swing, .035, .006)[row]
        spread = max(.012, sign * leg[0] - .099)
        out = sign * (0., .72, .86, .51, 0.)[row] * spread
        target = inverse @ [fit * out, fit * fore, .008 * sin(row * pi / 4.)]
        p.bone('fold_' + str(j), angle(fit * lift * 147., 'X'), target)


def _grip(p, side, grip, across, forward):
    """Fit the grip diagonally in the fist, then relieve the wrist.

    The first solve locates the elbow. Select a modest amount of rotation
    about the haft in the second solve to follow the actual forearm.
    """
    sword = side == '_r'
    sign = -1 if sword else 1
    forward = unitrow(forward - across * np.dot(across, forward))
    tilt = .46 if sword else 0.
    for step in range(2):
        palm = unitrow(forward + tilt * across)
        back = np.cross(across, forward)
        offset = (.033 * palm - .009 * back) * p.rig.k
        centre = reach(p, side, sign, grip - offset, palm, back, curl=79. if sword else 82.,
                       thumb=58., elbow=.23 if sword else .20, lower=-.27 if sword else .08)
        if not step:
            p.errors.pop()
            fore = unitrow(p.pos('hand' + side) - p.pos('lowerarm' + side))
            axial = fore @ across
            transverse = fore - axial * across
            forward = unitrow(.36 * forward + .64 * transverse)
            tilt = np.clip(axial, .08, .78) if sword else np.clip(axial, -.52, -.08)
    centre = centre + offset
    p.targets[side] = centre
    _wrap_fingers(p, side, centre, across, back)
    return centre - p.J[0]


def _hands(p, controls, player):
    right, blade, edge, left = controls[:3], controls[3:6], controls[6:9], controls[9:12]
    sword = _frame(blade, edge)
    # A slightly oblique grip lets the heel of the wooden hilt pass the
    # little finger. Keep the dorsal direction on the outside of the wrist.
    shaft = sword[:, 2]
    forward = np.array([.18, 1., .02])
    centre = _grip(p, '_r', right, shaft, forward)
    p.bone(SWORD, sword, centre, world=True)
    outward = np.array([.19 + .06 * player, 1., .10 + .62 * (left[2] - 1.17)])
    buckler = _frame(outward, np.cross([0., 0., 1.], outward))
    centre = _grip(p, '_l', left, -buckler[:, 1], buckler[:, 2])
    p.bone(SHIELD, buckler, centre, world=True)


def _focus(p, sec, player):
    """Narrow the eyes and glance down to the meeting blades on an attack."""
    strain = glance = 0.
    for at, lead, *_ in _BEATS:
        t = sec - at
        strain += (1. if player == lead else .69) * ease((t + .32) / .26) * ease((.21 - t) / .19)
        glance += (1. if player == lead else .64) * ease((t + .21) / .13) * ease((.25 - t) / .25)
    for suffix, sign in (('_l', 1.), ('_r', -1.)):
        tight = strain * (1. + sign * (.12 - .25 * player))
        eye = 'globe' + suffix
        p.bone(eye, p.R[p.rig.b[eye]] @ angle(-3.9 * glance, 'X'), world=True)
        lid = 'lid' + suffix
        p.bone(lid, p.R[p.rig.b[lid]] @ angle(-4.7 * tight, 'X'), world=True)


def action(o, phase):
    """Return the solved pose at the shared, normalized Idle phase."""
    player = NAMES.index(o.name)
    phase %= 1.
    sec = phase * DURATION
    controls = _CURVES[player](sec)
    lean, twist, lateral, forward, sink = controls[12:]
    p = Pose(o.rig)
    _feet(p, player, sec)
    breath = sin(tau * (3. * phase + .316 * player))
    roll = 3.6 * sin(tau * (phase + .18 * player)) + 32. * lateral
    gaze = (-.92 * twist + .73 * sin(tau * phase), -1.6 - 2.9 * player)
    # Keep the blinks independent and out of the five impact frames.
    expression = (phase + (.081 if not player else -.11)) % 1.
    settle(p, expression, lean + .53 * breath, [lateral, forward, sink + .0045 * breath],
           twist=twist, roll=roll, gaze=gaze)
    _focus(p, sec, player)
    _skirts(p, player)
    _hands(p, controls, player)
    return p.solve()


def outfit(name):
    player = NAMES.index(name)
    materials()
    o = dress(name)
    _equipment(o, player)
    return o


def worker(name):
    """Use the ordinary dockworker record, with a job on the Idle track."""
    o = outfit(name)
    idle = track(name, FRAMES, DURATION, lambda phase: action(o, phase))
    rest = track(name + ' guard', 3, 3., lambda _: action(o, 0.))
    header = struct.pack('<if', len(o.rig.H), 100. * o.rig.stride)
    return o, header + idle + rest + rest
