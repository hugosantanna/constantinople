"""Character-specific performance for listening and conversational beats.

Keep this layer below the language-dependent delivery pass. Motions here
also play correctly on a bare GLB. No eyes, jaw or torso offsets accumulate.
"""
from dataclasses import dataclass
from math import cos, radians, sin, tau

import numpy as np
from scipy.spatial.transform import Rotation

from kit import ease, motion, unit


@dataclass(frozen=True)
class Manner:
    side: int              # Expressive side, +1 is the actor's left
    lid: float             # Fractional closure when looking at the listener
    focus: float           # Glance gain
    answer: float          # First speaking blink in seconds
    thought: float         # Second speaking blink in seconds
    waiting: float         # Later blink in idle
    lift: float            # Brow and cheek emphasis


CAST = {
    'anna':       Manner(-1,.111,.95, .84,3.54,4.7, 1.06),
    'irene':      Manner( 1,.137,.73,1.15,3.87,4.0, .74),
    'leon':       Manner( 1,.103,1.1,1.51,3.36,4.4, 1.14),
    'zoe':        Manner( 1,.153,.74,1.09,2.93,4.1, .79),
    'stranger':   Manner(-1,.146,.64,1.72,4.05,4.9, .67),
    'player':     Manner(-1,.098,.85,1.36,3.89,4.3, .84),
    'petros':     Manner(-1,.105,1.1,1.04,3.68,4.6, 1.14),
    'changer':    Manner( 1,.127,.83,1.54,3.93,4.8, .82),
    'maria':      Manner( 1,.118,.92, .95,3.08,4.2, 1.01),
    'watch_gate': Manner( 1,.135,.84,1.60,3.39,4.5, .78),
    'watch_lane': Manner(-1,.161,.90,1.32,3.57,4.1, 1.02),
    'watch_port': Manner(-1,.106,1.1, .94,3.45,4.7, 1.14),
}
DURATION = {'idle':5.8,'talk':4.6}


def blinks(who,name):
    """Full closures in clip seconds, before the host applies a tempo."""
    style = CAST[who]
    if name=='talk':
        return [style.answer,style.thought]
    return [.27*DURATION['idle'],style.waiting]


def beat(t,start,on,off,end):
    return ease((t-start)/(on-start))-ease((t-off)/(end-off))


def close(seconds,centre,side):
    """A quick closure and a slower return. Both eyes meet on the key."""
    return beat(seconds,centre-.086+.005*side,centre-.021+.004*side,
                centre+.024+.003*side,centre+.157+.013*side)


def face(who,name,t,side,blink,smile,brow,glance,pitch):
    if name not in DURATION:
        return blink,smile,brow,glance,pitch
    style = CAST[who]
    speaking = name=='talk'
    u = tau*t
    seconds = t*DURATION[name]
    leading = side*style.side
    early,late = blinks(who,name)
    shut = close(seconds,early,leading)+close(seconds,late,-leading)
    # A glance precedes a slower movement of the head. Hold focus between
    # changes of direction instead of drifting from one side to the other.
    first = beat(seconds,early-.47,early-.408,early-.16,early-.09)
    second = beat(seconds,late-.61,late-.542,late-.231,late-.167)
    gaze = 2.18*first-3.46*second
    glance = (.16*glance+style.side*style.focus*gaze+.18*sin(4*u+.26)
              +.11*side*(first+second))
    pitch -= .53*first+1.45*second
    lift = beat(seconds,early-.71,early-.53,early-.40,early-.11)
    late_lift = beat(seconds,late-.86,late-.49,late-.35,late+.027)
    thinking = beat(seconds,early+.15,early+.32,early+.54,early+.85)
    energy = style.lift*(1. if speaking else .34)
    brow += energy*((.25+.28*leading)*lift+(.16-.30*leading)*late_lift-.29*thinking)
    brow += .052*leading*sin(2*u+.51)-.11*shut
    smile += energy*((.041+.066*leading)*thinking+(.084-.059*leading)*late_lift)
    # The lower cheek follows emphasis slightly after the brow. Let the
    # more active eyelid rest lower on one side without producing a wink.
    rest = style.lid+.016*leading+.009*sin(2*u+.36*leading)
    rest += energy*(.042*thinking-.063*lift-.028*late_lift)
    rest = min(.31,max(rest,blink))
    blink = rest+(1.-rest)*shut
    return blink,smile,brow,glance,pitch


def stance(who,name,t,gaze,offset):
    """Add the larger torso motion before solving either shoulder."""
    if who not in ('anna','leon','irene') or name not in ('idle','talk','point'):
        return 0.,0.,0.,0.
    style = CAST[who]
    speaking = name=='talk'
    direction = style.side
    u = tau*t
    attention = beat(t,.019,.156,.223,.442) if speaking else 0.
    recall = beat(t,.386,.548,.663,.917) if speaking else 0.
    argument = (.42 if name=='point' else 1.)*style.lift
    bank = direction*(.75*sin(2*u+.69)-1.39*attention+2.1*recall)
    turn = direction*(5.3+4.24*attention-3.1*recall+1.1*sin(u+.31))
    lean = 1.7*attention-.32*recall+.45*sin(2*u-.6)
    offset[0] += direction*argument*(.013*attention-.017*recall+.004*sin(2*u-.12))
    offset[1] += .012*attention-.007*recall
    if name!='point':
        glance = beat(t,.083,.223,.276,.504) if speaking else 0.
        nod = beat(t,.287,.337,.367,.462) if speaking else 0.
        bow = beat(t,.552,.69,.719,.813) if speaking else 0.
        gaze[0] += direction*argument*(3.3*glance-4.3*recall+.46*sin(3*u-.047))
        gaze[1] += argument*(.9*glance-3.66*nod-2.29*bow+.35*sin(4*u+.16))
    return argument*turn,argument*lean,argument*bank,argument*(attention-.73*recall)


def arm(who,name,t,primary,g,emphasis):
    """Seven anatomical offsets in degrees, starting at the upper arm."""
    if who not in ('anna','leon','irene'):
        return (0.,)*7
    if name=='point':
        if who=='anna' and not primary:
            # Keep the free fingers off the bag on her left hip.
            return 1.8,0.,2.4,-1.7,0.,0.,0.
        if primary:
            direct = beat(t,.068,.387,.625,.89)
            avoid = (1.-beat(t,.04,.22,.676,.94)) if who=='leon' else 0.
            return 0.,3.2*direct,1.9*avoid,0.,-27.*direct,0.,2.*direct
    if name not in ('talk','idle'):
        return (0.,)*7
    style = CAST[who]
    u = tau*t
    loose = 1. if primary else -.61
    settle = 4.7 if primary else 9.2
    lift = -1.8+loose*1.47*sin(u+.38)
    bend = settle-1.21*sin(u-.46)
    spread = -4.1+loose*1.2*sin(2*u+.7)
    toward = .86*loose+2.4*sin(u+g*.42)
    roll = 2.2*g+1.34*sin(2*u+g*.29)
    curl = 4.9*loose-1.14*sin(u)
    wrist = 1.41*sin(2*u+.15)
    down = 1.
    if name=='talk':
        gather = beat(t,.014,.122,.207,.353)
        explain = beat(t,.17,.302,.341,.495)
        offer = beat(t,.476,.607,.694,.87)
        reply = beat(t,.53,.68,.758,.924)
        sweep = explain if primary else reply
        down -= beat(t,.035,.176,.343,.481) if primary else beat(t,.437,.601,.759,.935)
        lift += (6.1*gather+7.3*explain if primary else 3.7*offer)+1.9*loose*emphasis
        bend += (7.2*gather-6.8*explain if primary else 6.1*offer-2.1*reply)
        spread += (4.3*explain-1.6*gather if primary else 3.1*reply)
        toward += (2.8*gather-9.4*explain if primary else 5.1*offer-4.8*reply)
        # Supinate as the hand crosses the breastbone. Keep the ring and
        # little fingers relaxed rather than extending every digit together.
        accent = style.lift*sweep
        roll += -29.6*accent-41.*sweep+4.3*loose*emphasis
        curl += -8.6*accent+12.8*sweep+4.1*gather
        wrist += -7.8*accent+3.4*sweep
    # Rest the forearm slightly forward when the hand passes a thick hem.
    # Leon's sash falls on his left, the side he opens the exchange with.
    spread += (7.5 if who=='leon' and primary else 4.)*down
    return lift+3.8*down,bend+1.3*down,spread,toward-4.4*down,roll,curl,wrist


# Finger directions measured in degrees in the palm frame. First component
# opens toward the thumb. Second curls toward the heel of the hand.
SHOW = (
    ('thumb',  ((23.,60.),(-5.,37.),(-15.,20.))),
    ('index',  ((4.,13.),(4.,14.),(5.,17.))),
    ('middle', ((-3.,54.),(-1.,124.),(1.,171.))),
    ('ring',   ((-6.,65.),(-2.,143.),(6.,188.))),
    ('pinky',  ((-5.,73.),(1.,152.),(8.,194.))),
)


def indicate(p,side,g,amount):
    """Curl around the palm, easing in with the wrist as the arm rises."""
    a = p.rig.a
    forward = unit(a.joint('middle_01'+side)-a.joint('hand'+side))
    span = a.joint('index_01'+side)-a.joint('pinky_01'+side)
    across = unit(span-forward*(span@forward))
    inward = unit(np.cross(across,forward))*g
    chart = np.stack((across,inward,forward),axis=1)
    # Solve each joint relative to its target parent and blend those short
    # local turns. Blending wrist-to-tip rotations can flip the little finger.
    for label,curls in SHOW:
        # Pose.arm leaves a relaxed thumb implicit until the hand is solved.
        p.pos(label+'_03'+side)
        parent = np.eye(3)
        initial = p.R[p.rig.b['hand'+side]]
        for j,(spread,curl) in enumerate(curls,1):
            key = f'{label}_0{j}{side}'
            rest = a.joint(key,True)-a.joint(key)
            u,v = radians(spread),radians(curl)
            shaft = chart @ [sin(u),cos(u)*sin(v),cos(u)*cos(v)]
            goal = motion.vector_rotation(parent@rest,shaft)@parent
            saved = p.R[p.rig.b[key]].copy()
            start = initial.T@saved
            end = parent.T@goal
            delta = Rotation.from_matrix(end@start.T).as_rotvec()
            p.bone(key,Rotation.from_rotvec(amount*delta).as_matrix()@start)
            parent,initial = goal,saved
