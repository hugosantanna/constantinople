"""Binocular attention for the named adults, in the district's Z-up frame."""
from __future__ import annotations

from math import atan2, degrees, hypot

import numpy as np

from kit import LR, angle


VERSION = 1
FOCUS = 2.20


def directed(yaw,pitch,convergence=1.19):
    """One sightline per eye, in degrees relative to the animated head."""
    return {s:(yaw+convergence*g,pitch) for s,g in LR}


def aim_at(p,point,amount,rest=None):
    """Converge on a prop while it is held, preserving the speaker's stance."""
    if rest is None:
        rest = directed(0.,0.)
    bearing = {}
    for s,g in LR:
        # Reading begins just below the centre of the skull's eye joint.
        centre = p.pos('globe'+s)
        x,y,z = p.R[p.rig.b['head']].T @ (point-centre)
        z += .00248*p.rig.k
        # Late in a toss or at handover, a hand may be almost behind the
        # eyes. Let the head carry the rest of the turn.
        yaw = np.clip(degrees(atan2(-x,y)),-16.,16.)
        pitch = np.clip(degrees(atan2(z,hypot(x,y))),-14.,11.)
        a,b = rest[s]
        bearing[s] = a+(yaw-a)*amount,b+(pitch-b)*amount
    return bearing


def pose(p,clip,side,sign,aim,look,lid,edge,bearing=None):
    if bearing is not None:
        yaw,look = bearing[side]
    elif clip in ('idle','talk'):
        # Fit the convergence to the distance between the actual globes.
        left,right = p.rig.a.eye
        half = abs(left[0]-right[0])*.5
        yaw = aim+degrees(atan2(half,FOCUS))*sign
    else:
        yaw = aim+1.19*sign
    p.bone('globe'+side,angle(yaw) @ angle(look,'X'))

    # The upper rim follows a glance in both directions. Near a blink
    # there is no travel left. Keep both the arc over the cornea and the
    # outward offset available to the listener correction at runtime.
    base = 34.*lid+2.1*edge
    free = np.clip(1.-base/34.,0.,1.)
    pitch = np.clip(-look,-14.,14.)
    change = pitch*(.78 if pitch>=0. else .57)
    finish = max(-.68,base+change*free)
    glide = np.clip(lid+(finish-base)/34.,0.,1.)
    delta = p.rig.k*np.array([0.,.00132*glide,0.])
    p.bone('lid'+side,angle(-finish,'X'),delta=delta)
