"""An unarmed warning, rush, shove and recovery for a hired guard.

Patterns use District's +Y forward and +Z up, with distances in metres on
the standard actor. The exported palm markers and cue positions are glTF
+Z forward, +Y up. Character translation always belongs to the game.
"""
from __future__ import annotations

from math import cos, sin, tau

import numpy as np
from scipy.interpolate import PchipInterpolator

from kit import LR, Pose, angle, atelier, ease, motion, visitor
from performance import Clip, descendants, expression, locomotion, socket, torso
from presentation import curl, reach
import forearm


CLIPS = {
    'ready': Clip(3.26,82,True),
    'warning': Clip(1.05,63,False),
    'rush': Clip(.646,42,True),
    'shove': Clip(.78,39,False,.34),
    'recover': Clip(.80,40,False),
    'stagger': Clip(1.,50,False),
    'stand_down': Clip(1.75,70,False),
    'distracted': Clip(1.60,64,False),
}

# Each palm is measured on the fleshy pad between the thumb and the root of
# the middle finger. The corresponding socket follows the hand rigidly.
PAD = np.array([.022,.051,.013])


def marker(rig,s,g):
    joint,_,rest = socket(rig,s)
    frame = rest @ angle(18.,'X')
    axes = np.array([[0.,-g,0.],[0.,0.,1.],[-g,0.,0.]])
    return joint,frame @ (PAD*[-g,1.,1.])*rig.k,frame @ axes


def equip(o,slots):
    for s,g in LR:
        slots['palm'+s] = marker(o.rig,s,g)


def palm(p,s,g):
    key,offset,basis = marker(p.rig,s,g)
    rot = p.R[p.rig.b[key]]
    return p.pos(key)+rot @ offset, (rot @ basis)[:,1]


# Body key. Pelvis offset, chest yaw, forward lean and bank, gaze yaw/pitch,
# left and right ankle travel, respective lift and toe rotation.
READY = (-.014,.012,-.059, 13.,5.,.8, 0.,-2., .118,-.118,0.,0.,0.,0.)
WIND = (-.049,-.048,-.107, 24.,9.,2.4, 1.,-1., .118,-.118,0.,0.,0.,0.)
BRACE = (-.039,-.031,-.094, 14.,11.,1.6, 0.,1., .118,-.118,0.,0.,0.,0.)
DRIVE = (.039,.127,-.096, 1.,19.,-1., 0.,1., .269,-.118,0.,0.,1.,-19.)
END = (.024,.064,-.102, 6.,14.,.7, .2,-4., .269,-.118,0.,0.,0.,-3.)
BODY = {
    'warning': [
        (0.,*READY),
        (.18,-.008,.027,-.054, 19.,7.,1., 0.,-.5, .118,-.118,0.,0.,0.,0.),
        (.45,.023,.056,-.092, 24.,15.,-2.7, 1.,-5., .118,-.118,0.,0.,0.,0.),
        (.74,.012,.033,-.096, 25.,14.,-1.8, .1,-4., .118,-.118,0.,0.,0.,0.),
        (1.05,*WIND)],
    'shove': [
        (0.,*BRACE),
        (.11,-.069,-.052,-.103, 19.,9.,1.9, 0.,.8, .136,-.118,.047,0.,-8.,0.),
        (.20,-.021,.033,-.081, 12.,14.,1., 0.,1., .227,-.118,.062,0.,3.,-3.),
        (.275,.016,.083,-.092, 6.,18.,-.2, 0.,1., .269,-.118,.0,0.,4.,-12.),
        (.34,*DRIVE),
        (.40,.054,.158,-.102, -2.,21.,-1.3, 0.,.5, .269,-.118,0.,0.,0.,-26.),
        (.54,.042,.134,-.118, 2.,21.,.6, 1.,-3., .269,-.118,0.,0.,0.,-19.),
        (.78,*END)],
    'recover': [
        (0.,*END),
        (.24,-.025,.015,-.081, 12.,9.,1.3, 1.,-6., .269,-.118,0.,0.,0.,0.),
        (.37,-.052,-.013,-.061, 16.,7.,1.8, 0.,-3., .208,-.118,.042,0.,-7.,0.),
        (.52,-.033,.001,-.072, 15.,6.,.3, .2,-1., .118,-.118,0.,0.,0.,0.),
        (.8,*READY)],
    'stagger': [
        (0.,*DRIVE),
        (.097,.091,.114,-.136, -12.,14.,-9., -12.,10., .269,-.118,0.,0.,0.,-17.),
        (.22,.042,.029,-.116, -26.,-4.,-5., -24.,1., .269,-.243,0.,.036,0.,5.),
        (.32,-.007,-.047,-.134, -18.,-8.,2., -16.,-6., .269,-.308,0.,0.,0.,0.),
        (.48,-.069,-.125,-.105, 1.,4.,9., -3.,-14., .148,-.308,.053,0.,-6.,0.),
        (.59,-.04,-.098,-.133, 9.,14.,7., 2.,-13., .118,-.308,0.,0.,0.,0.),
        (.78,.014,-.026,-.061, 16.,10.,-.2, .2,-5., .118,-.208,0.,.027,0.,-8.),
        (.90,-.007,.009,-.072, 17.,7.,-.1, .2,-3., .118,-.118,0.,0.,0.,0.),
        (1.,*READY)],
    'stand_down': [
        (0.,*READY),
        (.32,-.047,-.014,-.051, 9.,-.8,1.2, -4.,2., .118,-.118,0.,0.,0.,0.),
        (.72,-.044,-.023,-.036, 3.,1.,1., -1.,-6., .051,-.118,.025,0.,-2.,0.),
        (.88,-.007,-.014,-.051, -2.,3.,-.6, 2.,-9., .051,-.118,0.,0.,0.,0.),
        (1.21,.036,.014,-.037, -5.,3.,-1.3, 2.,-5., .051,-.078,0.,.024,0.,-4.),
        (1.42,.014,.008,-.034, -4.,2.,-.8, 4.,-4., .051,-.051,0.,0.,0.,0.),
        (1.75,-.005,.003,-.022, -3.,1.6,.2, 2.,-1., .051,-.051,0.,0.,0.,0.)],
    'distracted': [
        (0.,*READY),
        (.26,-.024,.018,-.055, 6.,4.,.1, 19.,-6., .118,-.118,0.,0.,0.,0.),
        (.58,.017,.042,-.068, 23.,8.,-3., 43.,-19., .118,-.118,0.,0.,0.,0.),
        (.95,.027,.051,-.07, 28.,9.,-3.3, 49.,-24., .118,-.118,0.,0.,0.,0.),
        (1.32,.001,.027,-.067, 17.,5.,-.8, 6.,-4., .118,-.118,0.,0.,0.,0.),
        (1.6,*READY)],
}


# Each hand is independent. Fields are unsigned lateral distance, forward,
# height, bearing, finger elevation, pronation, curl, elbow swivel.
LEFT = (.194,.357,1.157, 24.,11.,72.,.48, 4.)
RIGHT = (.231,.269,1.103, 9.,-12.,68.,.59, 6.)
BLOCK = (.14,.591,1.445, 7.,82.,4.,.05, -8.)
COIL_L = (.189,.397,1.29, 13.,51.,37.,.29,-4.)
COIL_R = (.208,.302,1.238, 14.,31.,47.,.41,2.)
PRESS_L = (.108,.768,1.243, 7.,80.,.0,.03,-6.)
PRESS_R = (.101,.776,1.282, 11.,81.,2.,.02,-7.)
END_L = (.189,.487,1.209, 10.,18.,39.,.26,0.)
END_R = (.242,.426,1.173, 8.,11.,59.,.38,4.)
HANDS = {
    'warning': [
        (0.,*LEFT,*RIGHT),
        (.123,.23,.379,1.216, 10.,36.,51.,.26,1., .24,.247,1.125, 10.,-8.,68.,.56,3.),
        (.298,*BLOCK, .218,.253,1.208, 13.,24.,58.,.44,2.),
        (.53,.136,.629,1.426, 8.,80.,6.,.094,-5., .218,.303,1.19, 18.,17.,52.,.56,6.),
        (.75,.151,.578,1.403, 7.,77.,15.,.12,-4., .216,.299,1.179, 14.,14.,55.,.57,6.),
        (1.05,*COIL_L,*COIL_R)],
    'shove': [
        (0.,*COIL_L,*COIL_R),
        (.137,.207,.332,1.335, 10.,54.,29.,.18,1., .208,.273,1.273, 8.,47.,26.,.31,5.),
        (.231,.186,.446,1.271, 4.,70.,12.,.07,-8., .184,.418,1.3, 7.,69.,15.,.12,-8.),
        (.304,.114,.686,1.251, 8.,79.,3.,.05,-7., .104,.689,1.283, 13.,79.,5.,.055,-8.),
        (.34,*PRESS_L,*PRESS_R),
        (.404,.124,.796,1.228, 7.,80.,-3.,.06,-5., .117,.806,1.273, 13.,81.,-1.,.07,-7.),
        (.549,.174,.641,1.192, 5.,57.,17.,.17,-5., .208,.655,1.229, 6.,63.,24.,.19,-2.),
        (.78,*END_L,*END_R)],
    'recover': [
        (0.,*END_L,*END_R),
        (.25,.214,.389,1.08, 10.,-7.,61.,.43,2., .285,.302,.985, 5.,-21.,67.,.41,3.),
        (.57,.18,.371,1.122, 27.,4.,66.,.42,4., .226,.257,1.061, 6.,-18.,74.,.57,6.),
        (.80,*LEFT,*RIGHT)],
    'stagger': [
        (0.,*PRESS_L,*PRESS_R),
        (.097,.246,.657,1.458, 0.,79.,17.,.09,-6., .103,.644,1.531, 24.,83.,11.,.17,-3.),
        (.21,.434,.401,1.522, -19.,60.,30.,.17,14., .042,.342,1.553, 46.,61.,45.,.34,12.),
        (.32,.523,.194,1.342, -35.,32.,54.,.29,23., .165,.277,1.385, 32.,29.,56.,.48,10.),
        (.53,.372,.246,.991, -14.,-29.,42.,.41,6., .342,.165,1.041, 7.,-8.,46.,.57,8.),
        (.72,.205,.326,1.043, 4.,-19.,52.,.37,2., .309,.214,1.103, 11.,-3.,48.,.55,6.),
        (1.,*LEFT,*RIGHT)],
    'stand_down': [
        (0.,*LEFT,*RIGHT),
        (.354,.253,.378,1.376, 8.,66.,44.,.11,7., .273,.348,1.331, 4.,61.,43.,.13,11.),
        (.78,.281,.334,1.349, 2.,59.,42.,.06,9., .283,.307,1.297, 4.,54.,49.,.12,14.),
        (1.26,.319,.254,1.06, -6.,-19.,43.,.25,4., .239,.21,1.072, 2.,-12.,48.,.27,9.),
        (1.75,.276,.109,.889, 4.,-52.,71.,.32,8., .296,.069,.876, 4.,-57.,72.,.39,12.)],
    'distracted': [
        (0.,*LEFT,*RIGHT),
        (.48,.168,.351,1.096, 34.,-4.,72.,.39,4., .283,.236,1.057, 14.,-22.,67.,.49,7.),
        (.93,.197,.31,1.046, 39.,-11.,76.,.38,7., .296,.195,1.003, 11.,-21.,65.,.44,7.),
        (1.6,*LEFT,*RIGHT)],
}


def curves(table):
    return {key:PchipInterpolator(a[:,0],a[:,1:],axis=0) for key,a in
            ((key,np.array(points)) for key,points in table.items())}


STEPS = curves(BODY)
REACH = curves(HANDS)


def support(o,p,feet,lateral=None):
    """Lock the loaded sole to the ground through a step or heel roll."""
    ankles,heels = [],[]
    k = o.k
    yaw = 8.
    for i,(s,g) in enumerate(LR):
        foot,ball = [o.rig.b[part+s] for part in ('foot','ball')]
        pitch = feet[i+4]
        flat = angle(-g*yaw)
        heel = flat @ angle(pitch,'X')
        toe = heel @ angle(-min(0,pitch)*.8,'X')
        base = o.rig.H[foot]
        arch = o.rig.H[ball]-base
        pad = k*np.array([0.,.032,-.011])-np.array([0.,0.,o.rig.H[ball,2]])
        pivot = flat @ (arch+pad) - (heel @ arch+toe @ pad)
        shift = ease(-pitch/6.)*pivot
        _,v,w,*_ = o.buffers[o.pieces['shoes'][i]]
        sole = v[:,2]<.015*k
        points = v[sole]-base
        a = points @ heel[2]
        b = (points-arch)@toe[2]+heel[2]@arch
        height = -np.min(a+w[sole,ball]*(b-a))
        x = .136*g if lateral is None else lateral[i]
        ankle = np.array([x*k,feet[i]*k,height+feet[i+2]*k+.0005])
        ankle[:2] += shift[:2]
        ankles.append(ankle)
        heels.append(pitch)
    p.legs(ankles,yaw,heels)


def fingers(p,s,g,frame,hand,fold,press):
    for digit,bend,spread in (('index',.76,.153),('middle',.93,.039),
                              ('ring',1.09,-.074),('pinky',1.24,-.207)):
        angles = np.array([-3.,3.,10.])+np.array([31.,86.,123.])*bend*fold
        angles -= np.array([11.,15.,18.])*press
        curl(p,s,g,hand,frame,digit,angles,spread*(1.-fold*.74))
    # As the palm opens, draw the thumb back in the plane of the hand.
    # An unmodified bind thumb meets a flat surface before the palm does.
    close = ease(fold/.64)
    straight = np.array([[15.,13.,29.],[4.,35.,22.],[-6.,25.,9.]])
    curled = np.array([[20.,12.,22.],[13.,29.,6.],[2.,22.,-4.]])
    for i,vector in enumerate(straight+(curled-straight)*close,1):
        name = f'thumb_0{i}{s}'
        original = p.rig.a.joint(name,True)-p.rig.a.joint(name)
        target = frame @ (vector*[-g,1.,1.])
        p.bone(name,hand @ motion.vector_rotation(original,hand.T@target),world=True)


def lift(p,s,g,data,pressure=None):
    lateral,fore,height,bearing,raise_hand,pronation,fold,swivel = data
    target = p.rig.k*np.array([g*lateral,fore,height])
    pose = angle(g*bearing) @ angle(raise_hand-90.,'X') @ angle(g*pronation)
    # Sweep the clavicle before reaching, so the palm lands on its mark.
    sweep = ease((fore-.28)/.47)
    shrug = ease((height-1.15)/.35)
    p.bone('clavicle'+s,angle(g*(3.+10.1*sweep)) @ angle(-g*(6.7*shrug+3.2*sweep),'Y'))
    p.bone('upperarm'+s)
    frame,hand = reach(p,s,g,target,pose[:,1],pose[:,2],PAD,swivel=-g*swivel)
    press = ease((fore-.63)/.127) if pressure is None else pressure
    fingers(p,s,g,frame,hand,fold,press)


def rush(o,t):
    p = locomotion(o,'run',t)
    # Start again at the ribs. A solved thumb would otherwise keep the
    # original runner's hand position as the new arm swings past it.
    p.hold[descendants(o.rig,'spine_01')] = False
    u = tau*t
    step = cos(u-.181)
    p.bone('spine_01',angle(-7.9*step) @ angle(-2.4*sin(u),'Y') @ angle(-9.5,'X'))
    p.bone('spine_02',angle(-6.9*step) @ angle(-5.7,'X'))
    p.bone('spine_03',angle(-7.4*step) @ angle(-3.2+sin(2.*u),'X'))
    p.look(11.8*step,14.2-1.33*sin(2.*u),-1.1*sin(u))
    for s,g in LR:
        lead = -g*step
        p.bone('clavicle'+s,angle(g*(3.7+8.1*lead)) @ angle(-g*(5.1+2.7*lead),'Y'))
        p.arm(s,g,8.+33.*lead,89.+10.*lead,20.4,13.-3.*lead,
              roll=11.+4.*lead,curl=21.,wrist=1.)
        hand = p.R[o.rig.b['hand'+s]]
        frame = hand @ socket(o.rig,s)[2] @ angle(18.,'X')
        fingers(p,s,g,frame,hand,.74+.076*lead,0.)
    expression(p,o.name,t,'rush')
    return p.solve()


def pose(o,name,t):
    if name=='rush':
        return rush(o,t)
    cue = CLIPS[name]
    seconds = t*cue.duration
    if name=='ready':
        q = sin(tau*t)
        body = np.array(READY)+q*np.array([.009,.002,.004,2.3,1.1,.7,-2.,-.7,0.,0.,0.,0.,0.,0.])
        hands = np.array([*LEFT,*RIGHT])
        hands += q*np.array([.006,.006,.013,1.,3.,2.,.061,1.,.004,-.008,.007,2.,-2.,-1.,.067,-1.])
    else:
        body = STEPS[name](seconds)
        hands = REACH[name](seconds)
    x,y,z,yaw,lean,roll,look,pitch,*feet = body
    p = Pose(o.rig)
    torso(p,yaw,lean,roll,[x,y,z],(look,pitch),width=.136,fore=.118)
    support(o,p,feet)
    for i,(s,g) in enumerate(LR):
        lift(p,s,g,hands[8*i:8*i+8])
    expression(p,o.name,t,name)
    atelier.garment(p,t,idle=True)
    return p.solve()


def clips(o,model):
    for name,cue in CLIPS.items():
        frames = []
        seconds = cue.duration
        options = dict(loop=cue.loop)
        if name=='rush':
            length = visitor.RUN*o.k
            options.update(stride=round(length,6),speed=round(length/seconds,6),support=.317)
        if name=='warning':
            options.update(hold=.49,lock=.743)
        for i in range(cue.steps+1):
            p = forearm.fit(o.drape.fit(pose(o,name,i/cue.steps)))
            if getattr(p,'shortfall',0.)>.00001:
                raise ValueError(f'{name} frame {i} exceeds reach by {1000*p.shortfall:.2f} mm')
            if cue.contact and i==round(cue.contact/seconds*cue.steps):
                options['contact'] = cue.contact
                impact = dict(type='palms',radius=.051)
                for s,g in LR:
                    point,normal = palm(p,s,g)
                    impact['left' if g>0 else 'right'] = point[[0,2,1]].round(6).tolist()
                options['impact'] = impact
            frames.append(p.local())
        if cue.loop and not np.allclose(frames[0],frames[-1],atol=.0001):
            raise ValueError('Unclosed guard loop '+name)
        model.animation(name,seconds,frames,**options)
