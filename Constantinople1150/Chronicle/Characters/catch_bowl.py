"""Leon keeps the dish to his left and points down Maria's alley."""
from __future__ import annotations

from math import sin, tau

import numpy as np

import charge
import defence
import forearm
from gltf import orientation, xyz
from kit import LR, Pose, angle, atelier, unit
from performance import Clip, beat, expression, torso
from presentation import curl, finger, reach


CLIPS = {
    'hold_bowl': Clip(3.8,95,True),
    'point_bowl': Clip(2.6,78,False),
    'save_bowl': Clip(1.12,84,False),
}
DIRECTION = np.array([-.81,.59,.03])
RELEASE = .08


def under(p,at,axes):
    """A broad palm under the flat base, thumb to one side."""
    s,g = '_l',1
    center = at+axes@[.011,-.011,-.00895]
    frame,hand = reach(p,s,g,center,axes@[-.014,.014,1.],axes@[-.62,.78,.006],
                       [.018,.1,.022],swivel=3.)
    for digit,start,spreading in (('index',6.3,.102),('middle',10.1,0.),
                                  ('ring',11.05,-.081),('pinky',10.2,-.147)):
        curl(p,s,g,hand,frame,digit,[start,start+8.,start+19.],spreading)
    finger(p,s,hand,'thumb',at+axes@[.089,.023,.011],axes@[.73,.37,.62],27.)


def show(p,at,axes,swing,point,cover,flinch,breath):
    """Draw the hand back, then indicate the opening rather than the sky."""
    s,g = '_r',-1
    k = p.rig.k
    idle = k*np.array([-.265,.151+.005*breath,.884+.006*breath])
    tell = k*np.array([-.619,.359,1.315])
    over = at+axes@[-.064,.012,.116]
    target = idle+(tell-idle)*point+(over-idle)*cover
    target += k*np.array([-.043*flinch,.11*swing+.108*flinch,.084*swing+.073*flinch])
    # Raise the hand before swinging it across the lip in either direction.
    target[2] += .51*cover*(1.-cover)
    normal = (1.-point-cover)*np.array([.917,.06,-.26])
    normal += point*np.array([.37,.34,-.82])+cover*(axes@[.0,.18,-1.])
    toward = (1.-point-cover)*np.array([.063,.665,-.747])
    toward += point*DIRECTION+cover*(axes@[.893,.65,-.129])
    toward += np.array([-.12,.15,.18])*(4.*cover*(1.-cover))
    frame,hand = reach(p,s,g,target,normal,toward,[.02,.1,.019],swivel=7.-16.*point-5.3*cover)
    for digit,fold,fan in (('index',.187,.138),('middle',.226,.037),
                           ('ring',.27,-.067),('pinky',.32,-.16)):
        first = digit=='index'
        angles = np.array([41.,164.,239.])*fold+[-4.,4.,9.]
        closed = np.array([-1.,.0,.0]) if first else [43.,115.,169.]
        angles = angles+(closed-angles)*point
        angles = angles+(np.array([.6,7.,15.])-angles)*(cover+.43*flinch)
        curl(p,s,g,hand,frame,digit,angles,fan*(1.-point+.31*flinch))
    thumb = target+frame@[.024-.011*point,-.021-.011*point,.066-.047*point]
    finger(p,s,hand,'thumb',thumb,frame@[-.02,-.37,1.],37.)


def pose(o,name,t):
    seconds = CLIPS[name].duration*t
    p = Pose(o.rig)
    breath = sin(tau*t)
    point = swing = glance = flinch = cover = shock = lower = spring = 0.
    if name=='point_bowl':
        point = beat(t,.04,.315,.657,.899)
        swing = beat(t,.008,.153,.194,.365)+beat(t,.682,.795,.838,.986)
        glance = beat(t,.0,.237,.572,.857)
    if name=='save_bowl':
        breath = 0.
        shock = beat(seconds,.0,.125,.182,.462)
        lower = beat(seconds,.072,.215,.307,.761)
        spring = beat(seconds,.0,.076,.094,.242)
        cover = beat(seconds,.042,.245,.499,1.06)
        flinch = beat(seconds,.0,.083,.106,.244)
        glance = -beat(seconds,.089,.229,.626,.962)
    offset = [.014+.003*breath-.022*point+.031*shock,
              -.0104-.0014*breath+.014*point+.082*shock,
              -.023+.003*breath-.073*lower-.032*spring]
    yaw = 1.1+.4*breath+14.2*point-14.3*shock-8.2*cover
    lean = 1.78+.14*breath+2.8*point-16.*shock+12.*lower+5.*cover
    roll = .77-.49*breath-3.2*point+7.2*shock
    gaze = [33.*max(0.,glance)+19.*min(0.,glance)+1.2*breath,
            -1.77+1.21*breath+1.4*point+17.*shock+24.*min(0.,glance)]
    torso(p,yaw,lean,roll,offset,gaze,width=.167,fore=.096)
    response = 'unbraced' if name=='save_bowl' else 'brace'
    track = [defence.resisting(response,seconds,g,o.k) for _,g in LR]
    side,depth,up,pitch = zip(*track)
    charge.support(o,p,(*depth,*up,*pitch),side)
    at = o.k*np.array([.225+.009*breath+.009*point+.029*shock-.052*cover,
                       .339+.004*breath+.042*point+.086*shock+.023*flinch,
                       1.069+.007*breath-.022*point+.029*spring-.093*lower])
    # Keep the dish to the outside until the guard's sleeve has passed,
    # then pull it toward the body so the other hand can cover the coins.
    outside = 1.-beat(seconds,.024,.219,.668,1.052) if name=='save_bowl' else 1.-point
    at += outside*np.array([.158,.036,-.032])
    axes = (angle(8.+1.6*breath-13.3*point-14.*shock-32.*outside)
            @angle(.8+1.2*breath+5.6*shock-5.8*lower,'X')
            @angle(-.56+.47*breath-5.7*spring+3.2*lower,'Y'))
    carry = o.rig.b['carry']
    p.J[carry],p.R[carry],p.hold[carry] = at,axes,True
    for s,g in LR:
        forward = 5.6+(9.1*point+12.*cover if g<0 else 4.7*shock)
        high = 1.47+(4.7*point+2.4*cover if g<0 else 2.2*spring)
        p.bone('clavicle'+s,angle(g*forward)@angle(-g*high,'Y'))
    under(p,at,axes)
    show(p,at,axes,swing,point,cover,flinch,breath)
    expression(p,o.name,t,name)
    for s,g in LR:
        aim = 13.1*max(0.,glance)+6.1*min(0.,glance)
        p.bone('globe'+s,angle(1.23*g+aim)@angle(12.1*min(0.,glance),'X'))
    return atelier.garment(p,t,idle=True).solve()


def clips(o,model):
    """Use a single carry socket through the contact, rebound and recovery."""
    index = o.rig.b['carry']
    for name,cue in CLIPS.items():
        frames,path = [],[]
        for frame in range(cue.steps+1):
            p = pose(o,name,frame/cue.steps)
            if p.shortfall>1.e-6:
                raise ValueError(f'{name} exceeds arm reach by {1000*p.shortfall:.1f} mm')
            p = forearm.fit(o.drape.fit(p))
            frames.append(p.local())
            if name=='save_bowl' and frame in (0,4,6,8,11,15,20,24,30,39,48,66,84):
                path.append(dict(time=round(frame*cue.duration/cue.steps,7),
                                 position=xyz(p.J[index]).round(6).tolist(),
                                 rotation=orientation(p.R[index]).round(7).tolist()))
        if cue.loop and not np.allclose(frames[0],frames[-1],atol=.0001):
            raise ValueError('Open loop when balancing the dish')
        options = dict(loop=cue.loop,socket='item',props=['coin_bowl'])
        if name=='point_bowl':
            options.update(hold=cue.duration*.5,direction=xyz(unit(DIRECTION)).round(6).tolist())
        if name=='save_bowl':
            options.update(release=RELEASE,toss=['bowl_coin_06','bowl_coin_07'],itemPath=path,
                           recoil=dict(seconds=defence.PUSH,distance=defence.RECOIL['unbraced']))
        model.animation(name,cue.duration,frames,**options)
