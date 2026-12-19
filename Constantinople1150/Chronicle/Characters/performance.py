"""Root-free gestures, weapon handling and footwork for the adult cast.

All poses are evaluated in District coordinates before the glTF axis change.
A clip includes its end sample. Contact times are seconds, not frame numbers.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from math import cos, pi, radians, sin, tau

import numpy as np
from scipy.interpolate import PchipInterpolator

from kit import LR, Pose, angle, atelier, between, ease, motion, unit, visitor
import conversation
import forearm
import handles
import mouth


@dataclass(frozen=True)
class Clip:
    duration: float
    steps: int
    loop: bool
    contact: float | None = None


COMMON = {
    'idle': Clip(conversation.DURATION['idle'], 116, True),
    'walk': Clip(.83, 40, True),
    'run': Clip(.548, 36, True),
    'talk': Clip(conversation.DURATION['talk'], 116, True),
    'interact': Clip(1.42, 48, False, .79),
    'point': Clip(1.65, 52, False, .83),
    'inspect': Clip(2.34, 72, False, 1.19),
}
DUEL = {
    'ready': Clip(3.2, 64, True),
    'armed_walk': COMMON['walk'],
    'armed_run': COMMON['run'],
    'guard': Clip(1.8, 48, True),
    'attack': Clip(.72, 36, False, .32),
    'heavy': Clip(1.23, 82, False, .60),
    'dodge': Clip(.54, 36, False),
    'hit': Clip(.27, 18, False),
    'yield': Clip(1.55, 62, False, .45),
}
FIGHTERS = ('player', 'leon')


def neutral(rig, side):
    """Fit grip to the actual metacarpals, allowing room for the shaft and thumb."""
    joint = rig.a.joint
    wrist = joint('hand' + side)
    fingers = joint('middle_01' + side) - wrist
    axis = unit(joint('index_01' + side) - joint('pinky_01' + side))
    x = unit(np.cross(fingers, axis))
    frame = np.column_stack([x, np.cross(axis, x), axis])
    side_sign = 1 if side == '_r' else -1
    anchor = frame @ np.array([.0305 * side_sign, .090, .016]) * rig.k
    # The shaft lies diagonally across the palm. A transverse grip would
    # require extreme wrist flexion to bring the staff down to the target.
    return 'hand' + side, anchor, frame @ angle(-18., 'X')


def fit_handles(o):
    if o.name in FIGHTERS:
        _,offset,frame = neutral(o.rig,'_r')
        o.rig.handle = handles.fit(o,offset,frame)


@lru_cache(maxsize=16)
def socket(rig, side):
    joint,offset,frame = neutral(rig,side)
    if hasattr(rig,'handle'):
        offset = rig.handle.anchor(offset,frame,side)
    return joint,offset,frame


def sockets(rig):
    eyes = np.mean(rig.a.eye, axis=0) - rig.a.joint('head')
    return {'grip_r': socket(rig, '_r'), 'grip_l': socket(rig, '_l'),
            'eyes': ('head', eyes, np.eye(3))}


def held(pose, side='_r'):
    hand, anchor, frame = socket(pose.rig, side)
    r = pose.R[pose.rig.b[hand]]
    return pose.pos(hand) + r @ anchor, r @ frame


def beat(t, start, on, off, end):
    return ease((t-start)/(on-start)) - ease((t-off)/(end-off))


def expression(p, who, t, clip):
    """Keep the facial performance separate from the jaw and neck silhouettes."""
    u = tau*t
    blink = beat(t, .253, .267, .274, .294) + beat(t, .804, .818, .823, .849)
    if clip in conversation.DURATION:
        blink = 0.
    smile = {'anna': .34, 'leon': .04, 'irene': .17, 'player': .09, 'zoe': -.12, 'stranger': -.04,
             'petros': -.224, 'changer': -.07, 'maria': -.14,
             'watch_gate': -.13, 'watch_lane': -.06, 'watch_port': .021}[who]
    jaw = .14 + .066 * sin(2*u+.41)
    rounding = lift = 0.
    brow = .16
    glance = 1.87*sin(3*u) + 3.21*(beat(t, .141, .156, .33, .353) - beat(t, .521, .537, .67, .699))
    pitch = -.36
    if clip == 'talk':
        # Short syllable groups punctuated by pauses. No lip-sync is implied.
        phrase = beat(t,.021,.107,.438,.477) + beat(t,.531,.576,.856,.938)
        jaw += phrase * (.54 + .21*sin(16*u+.51) + .12*cos(23*u) + .15*sin(9*u))
        # A few brief seals punctuate the two clusters, even before a
        # dialogue cue track or individual language timing is available.
        seal = (beat(t,.142,.154,.162,.178) + beat(t,.352,.365,.376,.394)
                +beat(t,.715,.733,.749,.766))
        jaw *= 1.-.86*seal
        rounding = phrase*ease((jaw-.27)/.42)*(.31+.57*sin(7*u+.13))
        lift = phrase*ease(.39+.61*sin(14*u+.82))
        brow += .74*beat(t,.024,.091,.24,.33) - .54*beat(t,.547,.635,.731,.918)
        smile += (.33 if who == 'anna' else .14)*beat(t,.289,.418,.56,.635)
        pitch = -4.8*beat(t,.44,.477,.526,.568)
    if clip in ('point', 'interact', 'inspect'):
        glance += (9 if clip == 'point' else -4.6)*beat(t, .027, .092, .57, .77)
        brow += .4*beat(t, .125, .24, .526, .691)
        pitch -= (2 if clip == 'point' else 4.5)*beat(t, .096, .133, .59, .72)
    if clip in DUEL:
        smile = 0.
        brow = -.31 if clip != 'yield' else .42
        glance *= .23
        blink = beat(t,.154,.272,.402,.704) if clip == 'hit' else 0.
        if clip in ('attack','heavy','hit'):
            jaw += .74*beat(t, .21, .412, .55, .796)
    if who=='player' and clip in ('brace','sidestep_l','sidestep_r','deflect','absorbed','unbraced'):
        glance *= .17
        blink = .079
        brow -= .59
        smile = -.167
        if clip in ('deflect','absorbed','unbraced'):
            reflex = beat(t,.009,.058,.097,.215)
            shock = beat(t,.038,.155,.308,.694)
            blink += reflex*(.44 if clip=='deflect' else .91)
            jaw += shock*(.32 if clip=='deflect' else .78)
            brow += .83*shock
    if who=='leon' and clip=='save_bowl':
        reflex = beat(t,.0,.049,.083,.147)
        shock = beat(t,.033,.134,.261,.589)
        blink = .98*reflex
        smile -= .39*shock
        brow += .97*shock-.51*beat(t,.217,.343,.448,.694)
        jaw += .63*shock
        pitch -= 11.7*beat(t,.095,.27,.489,.73)
    if who=='leon' and clip=='point_bowl':
        brow += .61*beat(t,.07,.239,.541,.763)
        jaw += .24*beat(t,.11,.286,.36,.477)
    if who == 'zoe':
        # She is looking down to the street, easing her eyelids with her gaze.
        breath = beat(t,.245,.356,.486,.78)
        pitch -= 5.4 if clip in ('idle','talk','point','inspect','interact') else .9
        blink += .109 + .035*sin(2*u)
        brow += .21 - .12*breath
        if clip == 'cough':
            blink = max(blink,.94*beat(t,.329,.4,.473,.641))
            jaw += .41*breath
            brow -= breath*.71
    if who == 'stranger':
        # He watches the proof once without turning to face his questioner.
        look = beat(t,.175,.239,.402,.454) if clip == 'talk' else 0.
        glance = .27*glance + 1.42 - 10.5*look
        brow -= .31
        pitch -= 3.1 + 3.3*look
    if who == 'maria':
        breath = beat(t,.181,.31,.441,.622)
        blink = max(blink,.117+.046*sin(2.*u))
        brow += .14+.31*breath
        if clip=='show_purse':
            jaw += .26*beat(t,.356,.424,.462,.538)
            brow -= .51*beat(t,.302,.404,.414,.534)
        if clip=='return_purse':
            brow += .21*breath
            blink += .052*breath
    if who == 'changer':
        doubt = beat(t,.086,.423,.517,.849)
        brow += .19-.33*doubt
        glance *= .46
        if clip=='point':
            brow -= .61*doubt
            jaw += .49*doubt
        if clip=='rub_coin':
            blink = max(blink,.086+.08*doubt)
    if who=='petros':
        # A moment of doubt before committing. Look down toward the bowl
        # before turning the head. Keep the eyes on the mark during a rush.
        brow -= .22
        blink = max(blink,.085)
        if clip in ('ready','warning','rush','shove','recover','stagger','stand_down'):
            glance *= .088
            pitch = -.79
            blink = .069
            brow = -.44
            if clip=='warning':
                gather = beat(t,.09,.244,.473,.864)
                brow += .57*gather-.49*ease((t-.56)/.26)
                jaw += .66*gather
                pitch += 1.86*gather
            elif clip in ('shove','stagger'):
                onset = beat(t,.17,.37,.51,.83) if clip=='shove' else beat(t,.0,.097,.25,.61)
                brow += onset*(.86 if clip=='stagger' else -.40)
                blink += onset*(.69 if clip=='stagger' else .21)
                jaw += onset*.55
            elif clip=='stand_down':
                brow += .92*beat(t,.07,.24,.52,.91)
                blink += .88*beat(t,.412,.471,.487,.566)
                glance += 5.7*beat(t,.39,.52,.74,.94)
        if clip=='distracted':
            inspect = beat(t,.061,.143,.563,.742)
            glance = 12.3*inspect-6.3*beat(t,.657,.714,.776,.914)
            pitch -= 7.4*inspect
            brow += .54*inspect
            blink = .09+.93*beat(t,.636,.682,.703,.752)
    if who.startswith('watch_'):
        brow -= .15
        if clip=='signal':
            warn = beat(t,.18,.37,.59,.84)
            jaw += .482*warn
            blink *= .34
            brow += .67*warn
            glance *= .13
        if clip=='search':
            brow += .15*cos(2.*u+.41)
            direction = -1. if who=='watch_lane' else 1.
            glance = direction*(7.8*beat(t,.0,.046,.145,.26)-8.2*beat(t,.291,.40,.58,.691)
                                +5.4*beat(t,.709,.763,.811,.994))
            blink = .12+.74*beat(t,.326,.341,.352,.391)
        if clip in ('reach','stagger'):
            contact = beat(t,.16,.39,.62,.91) if clip=='reach' else 1.-ease((t-.17)/.51)
            smile -= .26*contact
            jaw += .344*contact
            brow -= .47*contact
            glance = .096*glance+4.9*contact
            pitch -= 5.2*contact
            blink = .084+.91*beat(t,.03,.093,.158,.287)*(clip=='stagger')
        if who=='watch_lane':
            # A measured 8.8 mm opening at rest made the patrol look
            # alarmed even at a standstill. Keep the complete blink.
            blink = .154+blink*.846
            if clip=='idle':
                glance = 3.31*beat(t,.062,.093,.292,.333)-4.17*beat(t,.514,.55,.718,.777)
                pitch -= 1.66
    for s,g in LR:
        k = p.rig.k
        lid,edge,arch,aim,look = conversation.face(who,clip,t,g,blink,smile,brow,glance,pitch)
        corner = edge*(1.+g*.16)*np.array([.0025*g,-.0018,.0052])
        corner += rounding*np.array([-.00442*g,.00185,-.00043])
        p.bone('crease'+s,delta=k*corner)
        p.bone('cheek'+s, delta=k*np.array([.0008*g,.0013,.0032])*(edge+.17*lid))
        p.bone('brow'+s, delta=k*np.array([.00021*g,.00028,.0034])*(arch*(1.+.24*g)+.086*sin(3*u+.61*g)))
        p.bone('globe'+s, angle(aim+1.19*g) @ angle(look,'X'))
        # As the upper rim rolls around the cornea, let it advance slightly
        # over the convex eye rather than cut through the reflected glint.
        p.bone('lid'+s, angle(-34.*lid-2.1*edge-.091*max(0.,-look),'X'),
               delta=k*np.array([0.,.00132*min(1.,lid),0.]))
    drift = .00017*sin(3*u)*max(0.,jaw-.22)
    p.bone('chin',delta=p.rig.k*np.array([drift,-.0013*jaw,-.0039*jaw]))
    mouth.articulate(p,jaw,rounding,lift)


def hand_grip(p, s, g, palm, grip=1.):
    """Curl the three phalanges of each digit around a 32 mm grip."""
    _, _, frame = socket(p.rig, s)
    if grip and hasattr(p.rig,'handle'):
        return p.rig.handle.curl(p,s,g,palm,frame,grip)
    a = p.rig.a
    # Each finger follows a slightly different arc. Maintain bone lengths.
    for finger, angles in (
            ('index', (29., 78., 154.)), ('middle', (63., 126., 185.)),
            ('ring', (74., 119., 179.)), ('pinky', (70., 113., 154.))):
        for j, theta in enumerate(angles, start=1):
            key = f'{finger}_0{j}{s}'
            original = a.joint(key, True) - a.joint(key)
            angle0 = radians(theta)
            spread = {'index': -.029, 'middle': -.002, 'ring': -.048, 'pinky': -.103}[finger]
            target = frame @ np.array([-g*sin(angle0), cos(angle0), spread])
            direction = unit(between(unit(original), unit(target), grip))
            p.bone(key, palm @ motion.vector_rotation(original, direction), world=True)
    for j, vector in enumerate(((.025,.014,.018), (.025,.029,.011), (.006,.029,-.004)), start=1):
        key = f'thumb_0{j}{s}'
        original = a.joint(key, True) - a.joint(key)
        target = frame @ np.array([-g*vector[0], vector[1], vector[2]])
        p.bone(key, palm @ motion.vector_rotation(original, between(unit(original), unit(target), grip)), world=True)


def arm(p, s, g, grip_centre, frame, close=1., swivel=0.):
    """Reach a world-space socket by solving the shoulder and elbow analytically."""
    a = p.rig.a
    hand, anchor, at_rest = socket(p.rig, s)
    palm = frame @ at_rest.T
    wrist = grip_centre - palm @ anchor
    upper = 'upperarm' + s
    lower = 'lowerarm' + s
    start = p.pos(upper)
    u, v = a.joint(lower) - a.joint(upper), a.joint(hand) - a.joint(lower)
    lengths = np.linalg.norm(u), np.linalg.norm(v)
    diff = wrist - start
    distance = np.linalg.norm(diff)
    reserve = sum(lengths) - distance
    p.shortfall = max(getattr(p, 'shortfall', 0.), -reserve)
    if reserve < .0006:
        wrist = start + unit(diff)*(sum(lengths) - .0006)
    pole = np.array([.72*g, -.68, -.91])
    # Rotating the pole around the shoulder-wrist line lets the elbow clear
    # the shaft while keeping both the strike and the wrist on their path.
    pole = motion.Rotation.from_rotvec(unit(diff)*radians(swivel)).apply(pole)
    elbow = motion.twobone(start, wrist, pole, *lengths)
    source = np.cross(u, v)
    goal = np.cross(elbow - start, wrist - elbow)
    p.bone(upper, motion.basis(elbow - start, goal) @ motion.basis(u, source).T, world=True)
    p.bone(lower, motion.basis(wrist - elbow, goal) @ motion.basis(v, source).T, world=True)
    p.bone(hand, palm, world=True)
    hand_grip(p, s, g, palm, close)


def torso(p, yaw, lean, roll, offset, gaze, width=.112, fore=.052):
    k = p.rig.k
    p.bone('pelvis', angle(.34*yaw) @ angle(roll*.48,'Y') @ angle(-lean*.11,'X'), np.array(offset)*k)
    for i, part in enumerate((.214, .297, .489), 1):
        p.bone(f'spine_0{i}', angle(.66*yaw*part) @ angle(roll*.52*part,'Y') @ angle(-lean*.89*part,'X'))
    p.look(gaze[0]-yaw, gaze[1]+lean, -roll*.72)
    ankles = [np.array([width*g*k, fore*g*k, p.rig.a.joint('foot'+s)[2]+.011*k]) for s,g in LR]
    p.legs(ankles, 8., [0., 0.])
    for j in range(8):
        side, front = sin(j*pi/4), cos(j*pi/4)
        p.bone(f'fold_{j}', angle(2.3*side + 36*fore*side + 2.12*front, 'X') @ angle(.39*roll,'Y'))


def manner(o, name, t, gesture):
    """Each resident carries a different posture, cadence and dominant hand."""
    who = o.name
    p = Pose(o.rig)
    u = tau*t
    side = {'anna': -1., 'leon': 1., 'irene': 1., 'player': -1.,
            'petros': -1., 'changer': 1., 'maria': 1.,
            'watch_gate': 1., 'watch_lane': -1., 'watch_port': -1.}[who]
    age = 1. if who in ('irene','changer','watch_gate') else 0.
    speaking = name == 'talk'
    opening = beat(t, .036, .259, .323, .503) if speaking else 0.
    reply = beat(t, .413, .639, .72, .976) if speaking else 0.
    gesture1 = beat(t, .058, .356, .624, .936) if name == 'point' else 0.
    offer = beat(t, .03, .412, .65, .981) if name == 'interact' else 0.
    inspect = beat(t, .024, .349, .654, .964) if name == 'inspect' else 0.
    breath = sin(u + .35)
    tilt = side*(1.69+.69*sin(u))
    yaw = side*(3.8 + 2.*sin(2.*u) + 6.3*opening - 9.6*reply + 11.3*gesture1)
    lean = 1.42 + age*2.3 + .74*breath + 4.9*offer + 11.37*inspect + .91*opening
    sway = side*(.015 + .012*sin(u+.041) - .024*reply)
    offset = [sway, .005*sin(2*u) + .021*offer, -.018-.004*cos(u) - .012*inspect]
    gaze = [side*(2.3*sin(2*u) + (1.9 if speaking else 7.6)*sin(u+.52) + 21.5*gesture1),
            -.94 - 1.47*sin(3*u) + 2.14*opening - 2.4*reply - 14.6*offer - 25.3*inspect]
    if who=='changer':
        # He looks before pointing. When the purses are compared he lowers
        # his chin and finishes speaking with a small, deliberate nod.
        first = beat(t,.02,.18,.68,.937) if name=='point' else 0.
        gaze[0] += 7.9*first-4.3*reply
        gaze[1] -= 4.2*reply+2.9*opening
        yaw += 7.2*gesture1
        lean += 4.7*gesture1-1.4*reply
        offset[0] -= .014*gesture1
    if who=='maria':
        glance = beat(t,.126,.28,.46,.704)
        offset[0] += .014*glance
        gaze[0] -= 9.7*glance
        gaze[1] -= 4.1*glance
        yaw -= 3.3*glance
        tilt += 1.65*opening-1.3*reply
    if who.startswith('watch_'):
        look = beat(t,.127,.222,.318,.45)-beat(t,.552,.636,.753,.888)
        if who=='watch_gate':
            tilt += 2.1
            offset[0] += .021
        if who=='watch_lane':
            gaze[0] += 12.8*look
            yaw += 4.1*look
        if who=='watch_port':
            lean += 4.7-.91*breath
            offset[2] -= .01
            gaze[1] += 2.4*look
    turn,forward,bank,emphasis = conversation.stance(who,name,t,gaze,offset)
    p.emphasis = emphasis*side
    torso(p, yaw+turn, lean+forward, tilt+bank, offset, gaze)
    for s,g in LR:
        primary = side == g
        count = (opening+.41*reply if primary else .23*opening+.69*reply) * gesture
        present = (1. if primary else .31)*offer
        reach = (1. if primary else .0)*gesture1
        eye = (1. if primary else .74)*inspect
        casual = (.21 if who == 'leon' else .66 if who == 'anna' else .79 if who == 'irene' else .18)
        if who=='changer':
            casual = .814
        if who=='maria':
            casual = .56
        if who.startswith('watch_'):
            casual = .87 if who=='watch_gate' else .48 if who=='watch_lane' else .35
        prop = (1. if not primary else .33) * casual * (1. - max(count, present, eye))
        lift = -9. + 1.28*g*sin(2*u) + 21.*count + 43.*present + 28.*eye + 69.*reach
        bend = 21. + 42.*prop + 58.*count + 24.*present + 49.*eye - 7.*reach
        a,b,c,d,e,f,h = conversation.arm(who,name,t,primary,g,emphasis)
        p.arm(s,g,lift+a,bend+b,18.5+2.1*prop+6.8*count+10.4*reach+c,
              4.+32.*prop+19.*count+20.*present+26.*eye+d,roll=6.-49.*count-49.*present-26.*eye+e,
              curl=24.+3.*sin(u)-14.*count-15.*present+22.*reach+f,wrist=-3.+12.*count+h)
        if reach and who in ('anna','irene','leon'):
            conversation.indicate(p,s,g,reach)
        elif reach:
            for i in range(1,4):
                joint = p.rig.b[f'index_0{i}{s}']
                parent = p.rig.P[joint]
                rel = p.R[parent].T @ p.R[joint]
                turn = motion.Rotation.from_matrix(rel).as_rotvec()
                p.bone(f'index_0{i}{s}', motion.Rotation.from_rotvec(turn*(1.-reach)).as_matrix())
        if who == 'irene' and g > 0:
            p.bone('index_02_l', angle(39. + 8*count))
            p.bone('index_03_l', angle(23.))
    expression(p, who, t, name)
    return atelier.garment(p, t, idle=True).solve()


# seconds, grip XYZ, shaft bearing and elevation, torso twist and lean, hip shift.
# The leading wrist is deliberately outside the body at full extension to give
# the long staff's butt room to pass the ribcage.
READY = (-.258, .413, 1.172, 17., 57., -8., 6., -.013, .014, -.051)
PATHS = {
    'attack': [
        (0., *READY),
        (.084, -.348,.337,1.267, -12.,66., 8.,3., -.035,-.013,-.057),
        (.156, -.412,.285,1.309, -39.,58., 17.,2., -.053,-.030,-.067),
        (.237, -.352,.492,1.292, -26.,38., -6.,8., -.025,.015,-.060),
        (.32, -.184,.666,1.125, 10.,8., -22.,8., -.004,.032,-.052),
        (.422, -.075,.603,.994, 38.,-15., -32.,14., .029,.062,-.082),
        (.557, -.183,.487,1.061, 29.,18., -17.,9., .018,.032,-.066),
        (.72, *READY),
    ],
    'heavy': [
        (0., *READY),
        (.112, -.355,.324,1.309, 17.,75., 10.,2., -.029,-.016,-.078),
        (.321, -.368,.217,1.582, 9.,102., 23.,-4., -.061,-.048,-.086),
        (.447, -.313,.29,1.694, 7.,106., 16.,1., -.053,-.028,-.053),
        (.524, -.294,.549,1.487, -2.,64., -10.,9., -.027,.036,-.057),
        (.60, -.202,.711,1.125, 11.,8., -27.,13., .015,.052,-.074),
        (.704, -.134,.641,.895, 27.,-22., -31.,22., .032,.082,-.155),
        (.824, -.157,.562,.947, 31.,-18., -29.,18., .025,.077,-.114),
        (1.037, -.239,.459,1.083, 19.,23., -15.,11., .019,.027,-.083),
        (1.23, *READY),
    ],
    'dodge': [
        (0., *READY),
        (.122, -.387,.362,1.048, 8.,65., 8.,16., -.079,-.053,-.173),
        (.244, -.43,.357,.996, 7.,72., 12.,25., -.101,-.097,-.226),
        (.389, -.333,.424,1.09, 18.,68., -4.,17., -.056,-.053,-.123),
        (.54, *READY)
    ],
    'hit': [
        (0., *READY),
        (.051, -.336,.32,1.211, 4.,67., 13.,-7., -.042,-.046,-.046),
        (.119, -.361,.279,1.15, 2.,74., 17.,-8., -.059,-.063,-.091),
        (.27, *READY),
    ],
    'yield': [
        (0., *READY),
        (.231, -.355,.31,1.06, 12.,48., -6.,9., -.018,-.024,-.067),
        (.45, -.389,.296,1.017, 2.,35., -2.,14., .015,-.011,-.108),
        (.687, -.294,.256,1.144, 4.,73., 4.,9., .004,-.024,-.07),
        (1.123, -.388,.21,1.453, -4.,96., 7.,1., .027,-.018,-.032),
        (1.55, -.373,.208,1.43, -6.,86., 7.,2., .028,-.017,-.036),
    ],
}
CURVES = {key: PchipInterpolator(a[:, 0], a[:, 1:], axis=0)
          for key, values in PATHS.items() for a in (np.asarray(values),)}


# Rotation about the handle, then elbow swivel in degrees at each path key.
WRIST = {
    'attack': [(1,13),(-14,14),(-39,15),(-34,18),(-9,56),(-3,79),(-3,49),(1,13)],
    'heavy': [(1,13),(6,10),(-5,0),(-10,0),(-18,10),(-5,55),(5,87),(-3,73),(-5,43),(1,13)],
    'dodge': [(1,13),(-5,6),(-6,2),(3,7),(1,13)],
    'hit': [(1,13),(3,1),(9,-7),(1,13)],
    'yield': [(1,13),(1,9),(-4,10),(1,3),(8,4),(11,7)],
}
ROLLS = {key: PchipInterpolator(np.asarray(PATHS[key])[:,0], values, axis=0)
         for key, values in WRIST.items()}


def wield(p, pos, bearing, pitch, grip=1., turns=(1.,13.)):
    roll, swivel = turns
    frame = angle(-bearing) @ angle(pitch-90., 'X') @ angle(roll)
    arm(p, '_r', -1, np.asarray(pos)*p.rig.k, frame, grip, swivel)


def fight(o, name, t):
    p = Pose(o.rig)
    u = t*tau
    if name in CURVES:
        values = CURVES[name](t*DUEL[name].duration)
    else:
        base = READY if name == 'ready' else (-.23,.465,1.189,69.,37.,-3.,8.,-.017,.016,-.078)
        values = np.array(base) + sin(u)*np.array([.009, .012, .013, 2., 2.4, 1.5, 1.8, .005, .003, .008])
    x, y, z, bearing, pitch, yaw, lean, dx, dy, dz = values
    duck = beat(t, .018, .27, .58, .967) if name == 'dodge' else 0.
    hurt = beat(t, .012, .262, .44, .872) if name == 'hit' else 0.
    wave = ease((t-.288)/.283) if name == 'yield' else 0.
    loaded = beat(t, .043, .224, .322, .546) if name in ('attack', 'heavy') else 0.
    counter = beat(t, .29, .489, .598, .953) if name in ('attack', 'heavy') else 0.
    braced = float(name == 'guard')
    torso(p, yaw, lean, -12.*duck+4.*hurt, [dx,dy,dz], (3.*hurt,-3.-5.*loaded+6.*hurt), .165, .159)
    extension = ease((y-.354)/.31)
    overhead = ease((z-1.31)/.372)
    p.bone('clavicle_r', angle(3.*loaded-8.2*extension)
           @ angle(9.2*extension+12.1*overhead,'Y'))
    turns = (ROLLS[name](t*DUEL[name].duration) if name in ROLLS
             else (51.,12.) if name == 'guard' else (1.,13.))
    wield(p, [x,y,z], bearing, pitch, 1.-wave, turns)
    # The off hand guards the throat, draws back against the body's turn and
    # opens as Leon concedes the exchange.
    p.arm('_l',1,-1.+7.*loaded+10.*braced+29.*wave-13.*counter,
          112.+4.*loaded+14.*braced-19.*wave-5.*counter,17.+7.*loaded+18.*wave,
          26.-8.*braced-34.*wave,roll=-8.-26.*wave,curl=43.-37.*wave,wrist=1.)
    expression(p, o.name, t, name)
    return atelier.garment(p, t, idle=True).solve()


def roll_feet(o, p, t, run):
    """Roll off the forefoot instead of stretching the leg on the last plant.

    Keep the District rhythm, arm counter-rotation and step length. Lift the
    ankle around the ball of the foot and set its height from the actual sole.
    """
    k = o.k
    stride = (visitor.RUN if run else visitor.WALK)*k
    turn = 3.6 if run else 5.
    targets, heels = [], []
    for j,(s,g) in enumerate(LR):
        foot = o.rig.b['foot'+s]
        ball = o.rig.b['ball'+s]
        heel = p.R[foot]
        toe = p.R[ball]
        pitch = np.degrees(np.arctan2(heel[2,1],heel[2,2]))
        f = (t+.5*j)%1.
        if run:
            swing = np.clip((f-.317)/.683,0.,1.)
            # Keep the rear ankle within reach on the shorter-legged cast.
            travel = stride*(.1235-f+ease(swing))
            lift = .218*k*sin(pi*swing)**2*(1.+.417*cos(pi*swing))
        else:
            swing = np.clip((f-.58)/.42,0.,1.)
            travel = stride*(.259-f+ease(swing))
            lift = .046*k*sin(pi*swing)**2
        flat = angle(-g*turn)
        base = o.rig.H[foot]
        fore = o.rig.H[ball]-base
        pad = k*np.array([0.,.032,-.011])-np.array([0.,0.,o.rig.H[ball,2]])
        pivot = flat @ (fore + pad) - (heel @ fore + toe @ pad)
        delta = ease(-pitch/6.)*pivot
        _,v,w,*_ = o.buffers[o.pieces['shoes'][j]]
        sole = v[:,2]<.015*k
        points = v[sole] - base
        z1 = points @ heel[2]
        z2 = (points-fore) @ toe[2] + heel[2]@fore
        height = -np.min(z1 + w[sole,ball]*(z2-z1))
        ankle = np.array([(.057 if run else .076)*k*g,.012*k+travel,height+lift+.0005])
        ankle[:2] += delta[:2]
        targets.append(ankle)
        heels.append(pitch)
    p.legs(targets,turn,heels)


def locomotion(o, name, t):
    running = name.endswith('run')
    p = visitor.stride(o.rig, t, run=running)
    roll_feet(o, p, t, running)
    if name.startswith('armed'):
        u = tau*t
        bob = .025 + .023*cos(2.*u-.15) if running else .01 + .018*cos(2.*u-.29)
        wield(p, [-.314-.016*sin(u), .367-.057*cos(u), 1.143-bob-.046*cos(u)],
              6.+4.1*cos(u), 45.+6.8*sin(u), turns=(13.,5.))
    expression(p, o.name, t, name)
    return p.solve()


@lru_cache(maxsize=16)
def descendants(rig, name):
    indices = {rig.b[name]}
    for child,parent in enumerate(rig.P):
        if parent in indices:
            indices.add(child)
    return np.asarray(sorted(indices))


def shoulder_motion(p, name):
    """Let the collarbone rise and sweep with each free arm.

    The weapon arm already has a constrained shoulder and an IK target.
    Preserve all relative rotations down the free arm, including the fingers.
    """
    r = p.rig
    for s,g in LR:
        if name in DUEL and g<0:
            continue
        clavicle = r.b['clavicle'+s]
        upper = r.b['upperarm'+s]
        elbow = r.b['lowerarm'+s]
        parent = r.P[clavicle]
        direction = p.R[parent].T @ unit(p.J[elbow]-p.J[upper])
        lift = np.degrees(np.arccos(np.clip(-direction[2],-1.,1.)))
        elevation = 13.6*ease((lift-16.)/82.)-.73
        sweep = 8.4*direction[1] + 2.1*ease((lift-8.)/54.)
        shoulder = getattr(p,'emphasis',0.)*g
        elevation += 4.5*shoulder
        sweep += 2.8*shoulder
        p.bone('clavicle'+s, angle(g*sweep) @ angle(-g*elevation,'Y'))
        target = p.J[clavicle] + p.R[clavicle] @ r.offsets[upper]
        movement = target - p.J[upper]
        p.J[descendants(r,'upperarm'+s)] += movement
    return p


def pose(o, name, t, spec):
    if name.endswith(('walk', 'run')):
        p = locomotion(o, name, t)
    elif o.name in ('zoe','stranger'):
        # Hands are pinned against a specific rail, sleeve or face. Shoulder
        # motion is solved before reaching, so leave the finished limbs intact.
        from residents import gallery, milion
        return (gallery if o.name == 'zoe' else milion)(o,name,t,spec['gesture'])
    elif name in DUEL:
        p = fight(o, name, t)
    else:
        p = manner(o, name, t, spec['gesture'])
    return shoulder_motion(p,name)


def clips(o, spec, model, hands=None):
    catalog = dict(COMMON)
    if o.name in FIGHTERS:
        catalog.update(DUEL)
    if o.name == 'zoe':
        catalog['cough'] = Clip(2.2,72,False,.93)
    for name, clip in catalog.items():
        frames = []
        first_person = []
        miss = 0.
        for i in range(clip.steps+1):
            p = forearm.fit(o.drape.fit(pose(o, name, i / clip.steps, spec)))
            frames.append(p.local())
            if hands:
                first_person.append(hands.sample(name, i/clip.steps, p, frames[-1]))
            miss = max(miss, getattr(p, 'shortfall', 0.))
        options = {'loop': clip.loop}
        seconds = clip.duration
        if name in conversation.DURATION:
            options['blinks'] = conversation.blinks(o.name,name)
        if clip.contact is not None:
            options['contact'] = clip.contact
        if name.endswith(('walk','run')):
            length = (visitor.RUN if name.endswith('run') else visitor.WALK)*o.k
            seconds = round(seconds / spec['gait'], 6)
            options.update(stride=round(length, 6), speed=round(length/seconds, 6),
                           support=.317 if name.endswith('run') else .58)
        if miss > 1.e-5:
            print(f'  {o.name}/{name} - wrist limit {miss*1000:.2f} mm', flush=True)
        if clip.loop and not np.allclose(frames[0], frames[-1], atol=.0001):
            raise ValueError(f'Unclosed loop {o.name}/{name}')
        model.animation(name, seconds, frames, **options)
        if hands:
            hands.model.animation(name, seconds, first_person, **options)
