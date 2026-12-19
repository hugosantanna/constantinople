"""Traveller's empty hands and footwork when Petros charges.

No root motion. A lateral loop covers 0.68 m in either direction. Reactions
compensate an external backward displacement applied over the first 0.30 s.
In these patterns +X is the performer's left, +Y is forward and +Z is up.
"""
from __future__ import annotations

from math import cos, pi, sin, tau

import numpy as np

from kit import LR, Pose, angle, atelier, ease
from performance import Clip, beat, expression, torso
import charge
import forearm


STRIDE = .68
CONTACT = .53
PUSH = .30
RECOIL = {'deflect':.085,'absorbed':.245,'unbraced':.53}
CLIPS = {
    'brace': Clip(3.2,80,True),
    'sidestep_l': Clip(.515,40,True),
    'sidestep_r': Clip(.515,40,True),
    'deflect': Clip(.85,51,False),
    'absorbed': Clip(.9,54,False),
    'unbraced': Clip(.9,54,False),
}

# Lateral distance, forward, height, bearing, elevation, pronation, curl
# and swivel at each pad. Use the measured pad on the hired guard's rig.
LEFT = np.array([.106,.1215,1.353, -8.,89.,8.,.069,-3.])
RIGHT = np.array([.112,.1312,1.313, -8.,89.,8.,.069,-3.])
REST_L = np.array([.282,.146,.913, 16.,-52.,76.,.27,-4.])
REST_R = np.array([.286,.148,.923, 12.,-55.,76.,.26,-3.])


def recoil(distance,seconds):
    u = np.clip(seconds/PUSH,0.,1.)
    return distance*(1.-(1.-u)**3)


def shuffle(t,g,direction,k):
    """Let the trailing boot close the stance before the leading one opens it."""
    u = (t+.25+(.5 if g==direction else 0.))%1.
    swing = np.clip((u-CONTACT)/(1.-CONTACT),0.,1.)
    lateral = g*.229+direction*STRIDE/k*(CONTACT*.5-u+ease(swing))
    air = sin(pi*swing)**2
    height = air*(.052 if direction==g else .033)
    turn = air*(-4.3+8.6*swing)
    return lateral,g*.096-.012*air,height,turn


def resisting(name,seconds,g,k):
    """Hold one planted boot against horizontal travel while the other catches up."""
    amount = RECOIL.get(name,0.)/k
    offset = recoil(amount,seconds)
    if name=='unbraced':
        start,stop = (.054,.263) if g>0 else (.0,.163)
        fall = .024
    elif name=='absorbed':
        start,stop = (.23,.43) if g>0 else (.026,.224)
        fall = .049
    else:
        start,stop = (.347,.526) if g>0 else (.126,.296)
        fall = .029
    u = np.clip((seconds-start)/(stop-start),0.,1.)
    air = sin(pi*u)**2 if amount else 0.
    step = offset-amount*ease(u)
    spread = .167+.021*air
    return g*spread,.096*g+step,fall*air,air*(8.6-17.*u)


def movement(o,name,t):
    seconds = CLIPS[name].duration*t
    p = Pose(o.rig)
    left,right = LEFT.copy(),RIGHT.copy()
    pelvis = np.array([-.004,-.091,-.076])
    yaw,lean,bank = 2.6,-1.1,.46
    pressure = 1.
    look,pitch = .0,-1.6
    if name.startswith('sidestep_'):
        left = np.array([.106,.194,1.413, 9.,72.,38.,.28,-14.])
        right = np.array([.117,.181,1.374, 13.,73.,44.,.36,-11.])
        pelvis = np.array([-.012,-.047,-.084])
        yaw,lean,bank = 5.,3.4,1.1
        pressure = 0.
        direction = 1 if name=='sidestep_l' else -1
        feet = [shuffle(t,g,direction,o.k) for s,g in LR]
        beat_x = direction*sin(tau*t+.24)
        yaw += 6.1*beat_x
        lean += 1.8*cos(tau*t)
        bank += 4.2*direction+2.2*beat_x
        pelvis += [.021*beat_x,.019,-.027+.013*cos(2*tau*t-.88)]
        pitch += 1.35*cos(tau*t)
        for target,g in ((left,1),(right,-1)):
            target += [.054+.062*g*beat_x,.078-.043*g*beat_x,
                       -.192-.027*g*beat_x,3.,-38.,19.,.16,8.]
    else:
        feet = [resisting(name,seconds,g,o.k) for s,g in LR]
        # Keep pressure against the moving hands for the first two or
        # three frames before the shoulders take the backward impulse.
        spring = (1.-(1.-min(1.,seconds/.08))**2.5)*(1.-ease((seconds-.061)/.135))
        if name=='brace':
            breath = sin(tau*t)
            pelvis += [.009*breath,0.,.004*breath]
            yaw += 1.1*breath
            bank -= .68*breath
            pitch += .53*breath
            left += [.005*breath,.001*breath,.004*breath,0.,.8*breath,0.,.01*breath,0.]
            right += [.004*breath,.001*breath,.005*breath,0.,.7*breath,0.,.01*breath,0.]
        elif name=='deflect':
            turn = beat(seconds,.026,.136,.18,.554)
            glance = beat(seconds,.02,.19,.263,.643)
            bend = beat(seconds,.059,.228,.308,.776)
            pelvis += [.074*turn,-.018*turn,-.042*bend]
            yaw += 29.*turn
            lean += 4.71*bend
            bank += 8.2*turn
            look += 12.4*glance
            pitch -= 6.1*glance
            extension = beat(seconds,.008,.034,.047,.076)
            left[1:3] += np.array([.061,.076])*spring
            right[1:3] += np.array([.061,.053])*spring
            left[1] += .009*extension
            right[1] += .016*extension
            left += np.array([-.171,.217,.063,22.,-21.,33.,.09,6.])*turn
            right += np.array([.149,.091,-.116,-12.,-44.,9.,.08,5.])*turn
            pressure -= .84*turn
        elif name=='absorbed':
            shock = beat(seconds,.0,.118,.171,.56)
            sink = beat(seconds,.035,.178,.294,.785)
            pelvis += [-.039*shock,.049*shock,-.061*sink]
            yaw -= 11.*shock
            lean -= 13.*shock-7.3*sink
            bank -= 4.7*shock
            pitch += 9.2*shock-6.2*sink
            left[1] += .064*spring
            right[1] += .061*spring
            left += np.array([.078,-.019,-.124,-5.,-16.,-21.,.12,4.])*shock
            right += np.array([.106,.014,-.197,-1.,-32.,-9.,.13,4.])*sink
            pressure -= .74*sink
        else:
            pelvis = np.array([-.012,-.005,-.084])
            yaw,lean,bank = 5.,3.4,1.1
            pressure = 0.
            shock = beat(seconds,.0,.132,.191,.668)
            sink = beat(seconds,.037,.213,.368,.874)
            flare = beat(seconds,.067,.318,.399,.867)
            pelvis += [.029*shock,.081*shock,-.084*sink]
            yaw -= 24.*shock
            lean -= 18.*shock-12.*sink
            bank += 7.3*sink
            pitch += 13.*shock-15.*sink
            left = REST_L+np.array([.15,.162,.274,-41.,43.,-15.,-.18,6.])*flare
            right = REST_R+np.array([.099,.197,.381,-17.,75.,-11.,-.09,9.])*flare
    torso(p,yaw,lean,bank,pelvis,(look,pitch),width=.167,fore=.096)
    side,advance,height,pitch = zip(*feet)
    charge.support(o,p,(*advance,*height,*pitch),side)
    for (s,g),values in zip(LR,(left,right)):
        charge.lift(p,s,g,values,pressure)
    expression(p,o.name,t,name)
    atelier.garment(p,t,idle=True)
    return p.solve()


def mount(pose,name,t,k,anchor=None):
    """Keep elbows and palms together while lowering the shoulder pivot.

    The empty hand guard stays low enough for the player to read the
    warning. Neither arm receives an independent rotation or rescale.
    """
    pivot = .5*(pose.pos('upperarm_l')+pose.pos('upperarm_r'))
    if name=='brace' and anchor is not None:
        # The camera stays still during breathing. Compensating the moving
        # shoulders would detach the view and world hands between breaths.
        pivot = anchor
    pitch = 5.3
    x,y,z = 0.,.126,-.204
    if name.startswith('sidestep_'):
        side = 1 if name=='sidestep_l' else -1
        pitch = 17.4+1.1*cos(2.*tau*t)
        x = .014*side*sin(tau*t)
        y,z = .063,-.147
    elif name=='deflect':
        repel = beat(t,.017,.18,.245,.772)
        pitch -= 3.7*repel
        y -= .074*repel
        z -= .014*repel
    elif name=='absorbed':
        pitch += 7.1*beat(t,.033,.17,.246,.734)
    elif name=='unbraced':
        pitch = 3.+24.3*beat(t,.044,.203,.48,.785)
        y,z = .177,-.259
    turn = angle(pitch,'X')
    if name.startswith('sidestep_'):
        # Counter most of the vertical bounce. A literal eye-height mount
        # makes the player lose sight of the charge on each outward step.
        middle = .5*(charge.palm(pose,'_l',1)[0]+charge.palm(pose,'_r',-1)[0])
        _,depth,height = turn@(middle-pivot)/k
        z += .76*(-.47*(depth+y)-height-z)
    return pivot,turn,k*np.array([x,y,z])


def clips(o,model,hands):
    if o.name!='player':
        return
    for name,cue in CLIPS.items():
        frames,views = [],[]
        anchor = None
        options = dict(loop=cue.loop)
        if name.startswith('sidestep_'):
            direction = 1 if name=='sidestep_l' else -1
            options.update(stride=STRIDE,speed=round(STRIDE/cue.duration,6),
                           support=CONTACT,lateral=direction)
        elif name in RECOIL:
            options.update(recoil=dict(distance=RECOIL[name],seconds=PUSH))
        for frame in range(cue.steps+1):
            t = frame/cue.steps
            p = forearm.fit(o.drape.fit(movement(o,name,t)))
            if getattr(p,'shortfall',0.)>.00001:
                raise ValueError(f'{name} exceeds wrist reach at frame {frame}')
            if frame==0 and name in ('brace','absorbed','deflect'):
                # Invert the single shoulder mount to reproduce the world
                # contact at rest in the first-person camera. Positive X
                # is left. Negative pitch looks down from the horizon.
                pivot,turn,offset = mount(p,name,t,o.k)
                if name=='brace':
                    anchor = pivot
                x,y,z = pivot-turn.T@offset
                options['eye'] = dict(lateral=round(float(x),6),height=round(float(z),6),
                                      back=round(float(-y),6),
                                      pitch=round(float(-np.arcsin(turn[2,1])),7))
            frames.append(p.local())
            views.append(hands.sample(name,t,p,frames[-1],anchor=anchor))
        if cue.loop and not np.allclose(frames[0],frames[-1],atol=.0001):
            raise ValueError('Open defence loop '+name)
        model.animation(name,cue.duration,frames,**options)
        hands.model.animation(name,cue.duration,views,**options)
