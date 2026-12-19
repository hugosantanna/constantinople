"""Show the purse by the tied end, catch its weight and give it back.

A separate carry bone travels with the leather. The supporting palm opens
only after the thumb and index of the other hand take the cord. These are
performed gestures, not a cloth simulation. Geometry is in District axes.
"""
from __future__ import annotations

from math import cos, sin, tau

import numpy as np

import forearm
from kit import LR, Pose, angle, atelier, ease
from performance import beat, expression, torso
from presentation import curl, finger, reach
from purses import PINCH, BASE


TAKES = {
    'changer': {
        'show_purse': ('purse_light',2.6),
        'rub_coin': ('coin',3.2),
    },
    'maria': {
        'show_purse': ('purse_heavy',3.),
        'return_purse': ('purse_heavy',2.6),
    }
}


def lifted(p,at,axes,coin,slide,release):
    """Touch the far end of the loop so the knot and tails stay visible."""
    s,g = '_l',1
    tip = np.array([.0025,.0,-.003]) if coin else PINCH
    target = at+axes@(tip+release*np.array([.078,-.029,.051]))
    normal = axes@[-.956,-.292,-.41]
    extension = axes@[-.292,.956,.12]
    frame,hand = reach(p,s,g,target,normal,extension,[.052,.113,.049],swivel=-9.)
    index = [0.,.00135 if coin else .0026+.018*release,.004*release]
    thumb = [-.002+.0041*slide,-.0005,-.001*slide] if coin else [0.,-.0031-.019*release,.0]
    finger(p,s,hand,'index',target+axes@index,axes@[.42,1.,.07],41.-15.*release)
    finger(p,s,hand,'thumb',target+axes@thumb,axes@[-.42,-.29,.84],29.)
    curl(p,s,g,hand,frame,'middle',[29.-8.*release,81.-26.*release,133.-48.*release],-.095)
    curl(p,s,g,hand,frame,'ring',[36.-8.*release,101.-34.*release,151.-54.*release],.042)
    curl(p,s,g,hand,frame,'pinky',[44.-7.*release,123.-33.*release,168.-53.*release],.093)


def receive(p,at,axes,heavy,air,release):
    """The round base seats against the palm and the second knuckle."""
    s,g = '_r',-1
    target = at+axes@[.004-.043*air,-.027*air,BASE-.00545-.067*air]
    normal = axes@[.04,.04,1.]
    extension = axes@[.67,.72,.027]
    frame,hand = reach(p,s,g,target,normal,extension,[.018,.113,.018],swivel=-5.)
    for digit,start,spread,bend in (('index',4.,.074,14.),('middle',7.,.0,12.),
                                    ('ring',8.,-.074,7.),('pinky',13.,-.17,6.)):
        flex = (bend if heavy else 2.*bend)*(1.-.52*release-.71*air)
        spread += (.043 if digit=='index' else -.023)*release
        curl(p,s,g,hand,frame,digit,[start+3.,start+11.+flex,start+40.+flex],spread)
    width = (.059 if heavy else .046)+.01*release
    finger(p,s,hand,'thumb',target+axes@[-width,.045,.033],axes@[-1.,.07,.33],27.)


def pose(o,name,t):
    p = Pose(o.rig)
    heavy = o.name=='maria'
    coin = name=='rub_coin'
    offer = name=='return_purse'
    u = tau*t
    rise = beat(t,.017,.407,.662,.983)
    lift = beat(t,.043,.254,.684,.982)
    release = beat(t,.127,.405,.704,.949) if offer else 0.
    hanging = beat(t,.067,.205,.228,.367) if name=='show_purse' else 0.
    # Less give when the smaller purse drops into Menas's palm.
    settle = beat(t,.354,.421,.425,.578)*(.037 if heavy else .012)
    check = beat(t,.026,.203,.367,.552)
    rub = .33+.66*sin(3.2*u-.63)
    sway = .009*sin(u-.33)
    shift = [.011+.009*sin(u),.004+.014*rise,-.022-.002*cos(u)-.17*settle]
    lean = 3.15+1.7*rise+1.46*check+3.1*release+36.*settle
    gaze = [1.16*sin(2*u)-3.17*check,-1.2-24.7*check-1.45*cos(u)]
    torso(p,5.8-5.7*rise-.91*sin(u),lean,.71+1.1*check,shift,gaze)
    yaw = 7.1-5.7*rise+2.1*sin(u+.7)
    if coin:
        at = np.array([.042+sway,.352+.074*rise,(1.176+.14*rise+.006*rub)*o.k])
        axes = angle(yaw-7.4*rub)@angle(8.+3.3*rub,'X')@angle(9.*rub,'Y')
    elif offer:
        at = np.array([.009-.051*rise+sway,.351+.208*rise,(1.113+.129*rise)*o.k])
        axes = angle(yaw)@angle(2.41*sin(u),'Y')@angle(1.-2.1*rise,'X')
    else:
        at = np.array([.012+sway+.025*hanging,.347+.094*rise,(1.097+.14*lift-settle)*o.k])
        # Let the load swing under the grip while suspended. The supporting
        # hand levels it at the catch, before the weight bends the elbows.
        axes = angle(yaw)@angle(2.2*sin(u)-24.*hanging,'Y')@angle(9.2*hanging,'X')
    idx = o.rig.b['carry']
    p.J[idx],p.R[idx],p.hold[idx] = at,axes,True
    for s,g in LR:
        p.bone('clavicle'+s,angle(g*(5.7+3.6*rise)) @ angle(-g*(1.6+3.44*lift),'Y'))
    lifted(p,at,axes,coin,rub,release)
    below = angle(yaw)@angle(2.2*sin(u),'Y') if hanging else axes
    if coin:
        # Keep the free palm beneath the coin, independent of the small
        # rotation between the opposing thumb and forefinger above it.
        rest = at+[-.068+.012*rise,-.037-.011*rise,-.029-.007*sin(u)]
        receive(p,rest,angle(1.8+1.6*sin(u)),False,0.,.84)
    else:
        receive(p,at,below,heavy,hanging,release)
    expression(p,o.name,t,name)
    for s,g in LR:
        p.bone('globe'+s,angle(1.21*g+2.3*g*check)@angle(-12.8*check,'X'))
    return atelier.garment(p,t,idle=True).solve()


def clips(o,model):
    for name,(prop,duration) in TAKES.get(o.name,{}).items():
        frames = []
        steps = round(duration*30)
        for i in range(steps+1):
            p = pose(o,name,i/steps)
            if p.shortfall>1.e-6:
                raise ValueError(f'{o.name} {name} exceeds reach by {1000*p.shortfall:.1f} mm')
            frames.append(forearm.fit(o.drape.fit(p)).local())
        cue = dict(loop=False,hold=duration*.6,socket='item',props=[prop])
        if name=='show_purse':
            cue['catch'] = round(steps*.367)/30.
        if name=='return_purse':
            cue['contact'] = duration*.66
        model.animation(name,duration,frames,**cue)
