"""React to a lookout reaching across the traveller's near forearm.

The courier is stationary in the street, unlike the externally displaced
player at the exchange. Both take the same initial defensive stance. Only
the trailing foot gives ground here. Shift the spine inside that stance.
"""
from __future__ import annotations

from math import pi, sin

import numpy as np

import charge
import defence
import forearm
from kit import LR, Pose, atelier, ease
from performance import Clip, expression, torso


CLIPS = {
    'catch_deflect': Clip(.70,42,False),
    'catch_absorbed': Clip(.75,45,False),
    'catch_unbraced': Clip(.90,54,False),
}
# Back step in metres, sole lift, leaving, landing and recovering times.
STEP = {
    'catch_deflect': (.058,.026,.096,.234,.303,.45),
    'catch_absorbed': (.114,.043,.058,.202,.281,.45),
    'catch_unbraced': (.173,.065,.042,.232,.527,.732),
}
# Pelvis offset (lateral, forward, up), then trunk yaw, forward lean and
# bank. Head yaw and pitch are in actor space. Angles are in degrees.
STANCE = (-.004,-.091,-.076, 2.6,-1.1,.46, 0.,-1.6)
BODY = charge.curves({
    'catch_deflect': [
        (0.,*STANCE),
        (.053,-.018,-.107,-.081, -6.,-3.1,-1.79, 2.,-1.3),
        (.139,-.032,-.146,-.111, -17.1,-4.71,-7.17, 8.1,-4.6),
        (.225,-.021,-.143,-.119, -9.,-.1,-6.31, 15.3,-8.1),
        (.326,.018,-.112,-.095, 5.1,4.41,1.82, 5.4,-6.9),
        (.454,.013,-.097,-.084, 4.2,2.12,1.7, 1.1,-3.1),
        (.573,-.006,-.087,-.074, 1.8,-1.6,.32, -.8,-1.4),
        (.70,*STANCE)],
    'catch_absorbed': [
        (0.,*STANCE),
        (.05,-.008,-.115,-.081, -.5,-5.4,.99, 1.7,1.9),
        (.153,-.027,-.178,-.114, -9.7,-9.8,5.11, 3.1,5.39),
        (.241,-.019,-.171,-.147, -7.2,-4.39,6.19, 1.8,-1.81),
        (.354,.02,-.119,-.117, 1.82,2.3,-.67, -1.85,-6.9),
        (.451,.009,-.092,-.094, 6.,3.7,-2., -1.,-4.7),
        (.58,-.006,-.082,-.078, 3.7,.2,.14, .2,-1.2),
        (.75,*STANCE)],
    'catch_unbraced': [
        (0.,*STANCE),
        (.047,-.012,-.119,-.079, -.92,-5.1,1.8, 3.,2.7),
        (.138,-.041,-.184,-.093, -11.3,-14.3,6.4, 8.,10.6),
        (.219,-.068,-.213,-.135, -17.3,-12.8,8.4, 13.1,8.1),
        (.327,-.047,-.195,-.158, -19.6,-2.2,7.7, 19.61,-5.3),
        (.48,.021,-.148,-.125, -2.,6.3,1.2, 11.5,-17.1),
        (.604,.028,-.118,-.092, 5.2,5.8,-4.6, -.6,-18.3),
        (.753,.006,-.09,-.05, 4.1,4.03,-2.1, -4.,-13.7),
        (.90,-.006,-.083,-.053, 2.8,4.,.3, -3.,-16.3)]
})
# Each hand targets the soft pad of the palm. The lookout is at the
# traveller's left. Turn that side out, give at the elbow or lose balance.
WAIT = (*defence.LEFT,*defence.RIGHT,1.)
HANDS = charge.curves({
    'catch_deflect': [
        (0.,*WAIT),
        (.04, .151,.115,1.372, -18.,76.,16.,.083,-5.,
              .108,.119,1.338, -6.,84.,21.,.1,-6.,.87),
        (.124,.262,.103,1.42, -31.,54.,24.,.241,-9.,
              .082,.106,1.407, 21.,79.,43.,.21,-8.,.38),
        (.207,.289,.133,1.359, -23.,37.,42.,.29,-6.,
              .092,.157,1.391, 18.,71.,33.,.21,-4.,.21),
        (.337,.181,.209,1.28, -5.,46.,53.,.23,-4.,
              .147,.196,1.308, 5.,59.,41.,.32,-1.,.52),
        (.445,.117,.152,1.338, -5.,80.,21.,.15,-3.,
              .121,.149,1.302, -2.,81.,12.,.11,-3.,.8),
        (.57, .101,.116,1.354, -9.,89.,8.,.068,-3.,
              .112,.134,1.319, -9.,89.,9.,.07,-3.,1.),
        (.70,*WAIT)],
    'catch_absorbed': [
        (0.,*WAIT),
        (.053,.097,.089,1.331, -2.,83.,11.,.08,-6.,
              .109,.116,1.322, -5.,88.,13.,.109,-5.,.86),
        (.147,.117,.031,1.266, 12.,71.,28.,.244,-4.,
              .092,.093,1.342, 11.,84.,32.,.258,-8.,.35),
        (.236,.157,.036,1.212, 9.,53.,39.,.248,3.,
              .117,.116,1.275, 9.,71.,38.,.26,-1.,.13),
        (.353,.173,.14,1.254, 1.,54.,46.,.27,7.,
              .179,.145,1.213, 1.,49.,37.,.29,4.,.34),
        (.454,.126,.155,1.333, -3.,77.,21.,.143,-2.,
              .131,.138,1.272, -6.,67.,23.,.2,-2.,.71),
        (.621,.102,.116,1.362, -9.,88.,11.,.07,-4.,
              .108,.134,1.317, -7.,87.,9.,.084,-3.,.97),
        (.75,*WAIT)],
    'catch_unbraced': [
        (0.,*WAIT),
        (.051,.103,.084,1.328, -3.,82.,13.,.083,-4.,
              .12,.118,1.306, -11.,88.,13.,.087,-4.,.84),
        (.143,.139,.012,1.229, -12.,56.,32.,.153,-1.,
              .168,.069,1.278, -19.,76.,19.,.123,-3.,.31),
        (.249,.271,.002,1.101, -25.,19.,59.,.141,8.,
              .307,.042,1.28, -32.,38.,22.,.09,2.,.06),
        (.381,.353,.112,1.036, -22.,-17.,55.,.11,6.,
              .438,.171,1.182, -29.,18.,34.,.056,9.,.05),
        (.527,.335,.225,1.033, -14.,-23.,57.,.128,4.,
              .373,.213,1.069, -22.,-9.,51.,.103,5.,.04),
        (.711,.277,.178,.94, 8.,-35.,73.,.221,-2.,
              .263,.209,1.042, 8.,-19.,65.,.233,-2.,0.),
        (.90,*defence.REST_L,*defence.REST_R,0.)]
})


def movement(o,name,t):
    p = Pose(o.rig)
    seconds = t*CLIPS[name].duration
    x,y,z,yaw,lean,bank,look,pitch = BODY[name](seconds)
    torso(p,yaw,lean,bank,[x,y,z],(look,pitch),width=.167,fore=.096)
    retreat,rise,leave,land,back,close = STEP[name]
    u = np.clip((seconds-leave)/(land-leave),0.,1.)
    v = np.clip((seconds-back)/(close-back),0.,1.)
    advance = retreat*(ease(u)-ease(v))/o.k
    air = sin(pi*(u+v))**2
    lift = rise*air/o.k
    charge.support(o,p,[.096,-.096-advance,0.,lift,0.,-air*8.7],
                   [.167,-.167-.022*air])
    target = HANDS[name](seconds)
    for i,(s,g) in enumerate(LR):
        charge.lift(p,s,g,target[8*i:8*i+8],target[-1])
    expression(p,o.name,t,name.removeprefix('catch_'))
    return atelier.garment(p,t,idle=True).solve()


def clips(o,model,hands):
    for name,cue in CLIPS.items():
        frames,views = [],[]
        for i in range(cue.steps+1):
            t = i/cue.steps
            p = forearm.fit(o.drape.fit(movement(o,name,t)))
            if p.shortfall>.00001:
                raise ValueError(f'{name} exceeds wrist reach at frame {i}')
            if i==0:
                pivot = defence.mount(p,'brace',0.,o.k)[0]
            frames.append(p.local())
            views.append(hands.sample('brace',t,p,frames[-1],anchor=pivot))
        options = dict(loop=False,contact=0.,recover=.73 if name=='catch_unbraced' else .45,
                       eye=model.actions['brace']['eye'],step=STEP[name][0])
        model.animation(name,cue.duration,frames,**options)
        hands.model.animation(name,cue.duration,views,**options)
