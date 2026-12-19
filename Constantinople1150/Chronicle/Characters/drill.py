"""Two stationary partners at a measured distance, in both camera rigs.

Every path has one rigid moving staff. The right hand leads and the rear
hand always follows the same shaft. Both palms are solved against the same
physical dimensions in metres even though the actors are different heights.
The attacker targets either a protected angle on the ash or a fabric sleeve.
"""
from functools import lru_cache
from math import degrees, pi, sin, tau

import numpy as np
from scipy.interpolate import PchipInterpolator

import forearm
from kit import LR, Pose, angle, atelier, ease
import performance as motion
from performance import Clip
from staff import SEPARATION

MARK = 1.54
EYE = dict(lateral=0.,back=.103,height=1.59,pitch=-.105)
LIGHT = ('staff_check','staff_touch')
HEAVY = ('staff_press','staff_drive')
BIND = ('staff_check','staff_press')
SLEEVE = ('staff_touch','staff_drive')
CLIPS = {
    'staff_open': Clip(3.2,64,True),
    'staff_cover': Clip(1.8,48,True),
    'staff_raise': Clip(.12,12,False),
    'staff_close': Clip(.44,44,False),
    'staff_answer': Clip(.54,54,False,0.),
    'staff_tagged': Clip(.54,54,False,0.),
    **{key:Clip(.72,72,False,.32) for key in LIGHT},
    **{key:Clip(1.23,123,False,.60) for key in HEAVY},
}

# In District axes. Right grip X, forward, height, bearing, pitch, then
# palm roll and elbow swivel for each arm, chest yaw, lean, pelvic XYZ.
OPEN = (-.102,.533,1.278, -57.,44., -89.,1., -22.,-45., 7.,5., 0.,.016,-.061)
COVER = (-.145,.512,1.372, -82.,-7., -127.,-67., -126.,-39., -6.,9., 0.,.016,-.097)
BRANCH = {key:(.20 if key in LIGHT else .46) for key in LIGHT+HEAVY}
LOAD = [
    (0.,*OPEN),
    (.106, -.188,.405,1.309, -75.,39., -105.,4., -38.,-36., 15.,3., -.042,-.017,-.079),
    (.157, -.199,.392,1.358, -79.,46., -109.,2., -41.,-30., 17.,2., -.051,-.026,-.071),
    (.20, -.196,.493,1.301, -57.,39., -86.,13., -16.,-37., 6.,4., -.036,-.008,-.068),
    (.227, -.192,.545,1.245, -45.,34., -70.,23., 2.,-45., 1.,6., -.027,.004,-.065),
    (.277, -.143,.648,1.225, -31.,36., -57.,33., 17.,-49., -13.,8., -.018,.028,-.066),
]
OVER = [
    (0.,*OPEN),
    (.136, -.197,.392,1.286, -64.,55., -94.,7., -22.,-28., 15.,4., -.041,-.021,-.101),
    (.282, -.185,.336,1.494, -52.,84., -70.,5., -4.,-19., 23.,-3., -.066,-.048,-.115),
    (.398, -.152,.358,1.578, -48.,97., -65.,7., -1.,-21., 19.,-2., -.057,-.037,-.081),
    (.460, -.137,.433,1.532, -41.,82., -69.,13., 3.,-26., 8.,3., -.043,-.012,-.070),
    (.482, -.128,.485,1.482, -36.,71., -70.,21., 9.,-33., 0.,6., -.035,.004,-.066),
    (.539, -.136,.624,1.346, -30.,48., -62.,31., 16.,-39., -10.,9., -.022,.026,-.073),
    (.570, -.105,.657,1.249, -29.,40., -59.,37., 21.,-49., -18.,10., -.016,.034,-.078),
]
STRIKE = {
    'staff_check': (-.143,.671,1.194, -19.1869,31.1339, -45.,43., 32.,-48., -18.,8., -.010,.033,-.061),
    'staff_press': (-.127,.679,1.190, -22.791,31.60, -48.,39., 32.,-58., -23.,10., -.013,.037,-.080),
}
PITCH = {'player':(15.00,16.07),'leon':(9.92,10.97)}
TOUCH = ((-.069,.716,1.195, -20.4647),(-.074,.723,1.184, -20.2682))
# Rounded points on the two posed surfaces in glTF metres. Both stocks
# share one crossing angle. Upper sleeves differ between the two builds.
IMPACT = {
    'staff_check':(-.2784,1.4363,1.0794),
    'staff_press':(-.2984,1.4414,1.0838),
    'player':(-.2922,1.3595,1.3427),
    'leon':(-.2924,1.2983,1.3467),
}
ADVANCE = dict(distance=.40,curve='smoothstep')
# A small loading of the back foot keeps the upper sleeve tangent to a
# passing staff. A purely vertical breath moves it into the wood by 2 mm.
BREATH = {'player':(-.002,.0034,-.00082),'leon':(-.002,.0034,-.00115)}
EASE = [
    (.363, -.095,.656,1.208, -31.,40., -54.,29., 19.,-51., -22.,10., -.004,.038,-.080),
    (.443, -.125,.619,1.216, -38.,40., -65.,23., 5.,-39., -14.,8., .013,.021,-.087),
    (.586, -.082,.551,1.292, -53.,49., -82.,5., -14.,-37., 1.,6., .009,.013,-.074),
    (.72,*OPEN),
]
RESET = [
    (.648, -.114,.668,1.191, -32.,39., -55.,31., 21.,-49., -25.,12., -.010,.044,-.093),
    (.726, -.133,.632,1.248, -36.,45., -65.,22., 6.,-42., -18.,12., .009,.031,-.106),
    (.86, -.106,.530,1.363, -53.,60., -84.,9., -12.,-34., -4.,5., .021,.004,-.083),
    (1.032, -.122,.468,1.321, -64.,49., -97.,3., -29.,-38., 10.,3., .006,-.01,-.075),
    (1.23,*OPEN),
]
# Checking short on the cover arrests the lever high. Let the sleeve
# variant fall gradually over the same elapsed time and turn out later.
# Otherwise the hands try to reverse together in about thirty ms.
TAG_LOAD = [
    *LOAD[:-1],
    (.277, -.129,.661,1.216, -29.,24., -54.,37., 19.,-52., -13.,8., -.018,.028,-.066),
]
TAG_OVER = [
    *OVER[:-2],
    (.539, -.126,.638,1.318, -30.,39., -61.,32., 18.,-41., -10.,9., -.022,.026,-.073),
    (.570, -.092,.696,1.222, -24.,23., -48.,43., 31.,-53., -18.,10., -.016,.034,-.078),
]
TAG_EASE = [
    (.373, -.082,.688,1.205, -26.,24., -47.,37., 29.,-53., -22.,10., -.004,.038,-.080),
    *EASE[1:],
]
TAG_RESET = [
    (.658, -.092,.687,1.192, -26.,24., -48.,37., 29.,-54., -25.,12., -.010,.044,-.093),
    *RESET[1:],
]
DEFENCE = {
    'staff_close':[
        (0.,*OPEN),
        (.082, -.132,.51,1.293, -61.,46., -94.,2., -26.,-44., 9.,6., -.033,.019,-.062),
        (.204, -.133,.54,1.230, -61.,45., -93.,4., -25.,-46., 2.,8., -.018,.021,-.112),
        (.306, -.087,.566,1.243, -55.,43., -87.,1., -18.,-48., 1.,8., .03,.017,-.094),
        (.44,*OPEN),
    ],
    'staff_raise':[
        (0.,*OPEN),
        (.064, -.101,.566,1.301, -71.,15., -114.,-33., -74.,-46., 1.,7., 0.,.02,-.074),
        (.12,*COVER),
    ],
    'staff_answer':[
        (0.,*COVER),
        (.037, -.155,.491,1.366, -85.,-4., -129.,-64., -124.,-40., -3.,8., -.004,.013,-.103),
        (.104, -.173,.433,1.349, -90.,3., -135.,-56., -117.,-37., 5.,4., -.015,-.009,-.111),
        (.222, -.159,.453,1.388, -85.,1., -131.,-59., -119.,-39., 3.,5., -.022,-.016,-.100),
        (.38, -.14,.517,1.381, -81.,-8., -126.,-67., -127.,-39., -7.,10., -.002,.014,-.092),
        (.54,*COVER),
    ],
    'staff_tagged':[
        (0.,*OPEN),
        (.035, -.105,.504,1.263, -56.,46., -88.,2., -23.,-40., 10.,4., -.005,.013,-.066),
        (.120, -.136,.394,1.267, -58.,44., -92.,8., -22.,-33., 19.,-3., -.038,-.041,-.092),
        (.208, -.159,.363,1.242, -63.,42., -96.,11., -27.,-35., 23.,-6., -.056,-.067,-.117),
        (.357, -.137,.491,1.305, -57.,47., -89.,6., -20.,-42., 12.,2., -.022,-.025,-.092),
        (.54,*OPEN),
    ],
}


@lru_cache(None)
def path(who,key):
    if key in DEFENCE:
        rows = DEFENCE[key]
    else:
        # Identical approach up to the decision. The final angle meets the
        # taller or shorter partner's actual outside sleeve above the elbow.
        heavy = key in HEAVY
        reach = list(STRIKE[BIND[heavy]])
        approach,release = (OVER,RESET) if heavy else (LOAD,EASE)
        if key in SLEEVE:
            reach[:4] = TOUCH[heavy]
            reach[4:9] = [PITCH[who][heavy],-38.,49.,39.,-60.]
            approach,release = (TAG_OVER,TAG_RESET) if heavy else (TAG_LOAD,TAG_EASE)
        rows = [*approach,(CLIPS[key].contact,*reach),*release]
    curve = np.array(rows)
    return PchipInterpolator(curve[:,0],curve[:,1:],axis=0)


def motion_at(who,key,t):
    if key in ('staff_open','staff_cover'):
        line = np.array(OPEN if key=='staff_open' else COVER)
        # Keep the aim still. Let the knees and trunk take the breath.
        line[-3:] += np.array(BREATH[who])*sin(tau*t/CLIPS[key].duration)
        return line
    return path(who,key)(t)


def plant(p,key,t):
    """A short step with a planted trailing toe, then feet back under load."""
    heavy = key in HEAVY
    if heavy:
        advance = (.321,.532,.761,1.07)
        press = (.37,.603,.668,.89)
    else:
        advance = (.108,.258,.412,.622)
        press = (.17,.321,.372,.488)
    step = motion.beat(t,*advance)
    k = p.rig.k
    lift = motion.beat(t,*press)
    heel = -(8.2 if heavy else 4.4)*lift
    feet = []
    for s,g in LR:
        foot = p.rig.a.joint('foot'+s)
        target = np.array([g*.165*k,g*.159*k,foot[2]+.011*k])
        if g>0:
            target += k*step*np.array([.014,.076 if heavy else .045,0.])
            target[2] += k*(.037 if heavy else .023)*sin(pi*step)
        else:
            # Rotate about a point just under the ball of the back foot.
            toe = p.rig.a.joint('ball'+s)-foot
            toe[2] = -target[2]
            target += angle(8.)@(toe-angle(heel,'X')@toe)
        feet.append(target)
    p.legs(feet,8.,[0.,heel])


def close_step(p,phase):
    """Alternate support without baking any displacement into the hips."""
    k = p.rig.k
    feet,heels = [],[]
    for s,g in LR:
        start,end = (.015,.487) if g>0 else (.513,.985)
        step = ease((phase-start)/(end-start))
        foot = p.rig.a.joint('foot'+s)
        target = np.array([g*.165*k,g*.159*k,foot[2]+.011*k])
        target[1] += ADVANCE['distance']*(step-ease(phase))
        target[2] += .047*k*sin(pi*step)
        feet.append(target)
        heels.append(-5.8*sin(tau*step))
    p.legs(feet,8.,heels)


def pose(o,key,t):
    cue = CLIPS[key]
    phase = t/cue.duration
    x,y,z,b,h,r,s,l,u,yaw,lean,dx,dy,dz = motion_at(o.name,key,t)
    swinging = key in LIGHT or key in HEAVY
    well = motion.beat(phase,.063,.247,.373,.702) if swinging else 0.
    sway = motion.beat(phase,.012,.245,.38,.842) if key=='staff_tagged' else 0.
    pulse = motion.beat(phase,.025,.164,.26,.675) if key=='staff_answer' else 0.
    bank = 3.1*sway-2.2*pulse
    look = (1.7*sway,-3.-3.*well+2.5*sway-.73*pulse)
    p = Pose(o.rig)
    motion.torso(p,yaw,lean,bank,[dx,dy,dz],look,.165,.159)
    if swinging:
        plant(p,key,t)
    if key=='staff_close':
        close_step(p,phase)
    expression = ('attack' if swinging else 'hit' if key=='staff_tagged' else 'guard')
    motion.expression(p,o.name,phase,expression)
    axis = angle(-b)@angle(h-90.,'X')
    anchor = np.array([x,y,z])
    for side,g in LR:
        p.bone('clavicle'+side,angle(g*7.)@angle(-g*5.,'Y'))
        p.bone('upperarm'+side)
    motion.arm(p,'_r',-1,anchor,axis@angle(r),swivel=s)
    motion.arm(p,'_l',1,anchor-SEPARATION*axis[:,2],axis@angle(l),swivel=u)
    atelier.garment(p,phase,idle=True)
    p.solve()
    return p


def mount():
    return np.array([0.,-EYE['back'],EYE['height']]),angle(-degrees(EYE['pitch']),'X'),np.zeros(3)


def clips(o,model,hands):
    if o.name not in motion.FIGHTERS:
        return
    for key,cue in CLIPS.items():
        options = dict(grip='staff',spacing=SEPARATION,loop=cue.loop,mark=MARK)
        if cue.contact is not None:
            options['contact'] = cue.contact
        if key in BRANCH:
            options.update(decision=BRANCH[key],target='stock' if key in BIND else 'sleeve')
            position = IMPACT[key if key in BIND else o.name]
            options['impact'] = dict(local=list(position),
                                     receiver='staff_cover' if key in BIND else 'staff_open',
                                     response='staff_answer' if key in BIND else 'staff_tagged')
        if key=='staff_close':
            options['advance'] = ADVANCE
        frames,view = [],[]
        for i in range(cue.steps+1):
            t = cue.duration*i/cue.steps
            p = forearm.fit(o.drape.fit(pose(o,key,t)))
            if getattr(p,'shortfall',0.)>1.e-6:
                raise ValueError(f'{o.name} {key} frame {i} exceeds reach by {1000*p.shortfall:.2f} mm')
            frames.append(p.local())
            if hands:
                view.append(hands.sample(key,i/cue.steps,p,frames[-1]))
        if cue.loop and not np.allclose(frames[0],frames[-1],atol=.0001):
            raise ValueError(f'Unclosed loop {o.name}/{key}')
        if hands:
            options['eye'] = EYE
        model.animation(key,cue.duration,frames,**options)
        if hands:
            hands.model.animation(key,cue.duration,view,**options)
