"""Site-specific performances for the gallery and the Milion.

Authoring uses District's z-up coordinates, with +Y toward the listener.
The rail geometry is the handrail built by neighbours.balustrade inside
domestic.loggia. An actor at depth 1.355 m stands 350 mm behind its centre.
"""
from math import cos, sin, tau

import numpy as np

from kit import LR, Pose, angle, atelier, between
from performance import beat, expression, torso
from presentation import curl, reach

RAIL = .350
TOP = .970 - .104 + .133


def resting_fingers(p,s,g,frame,hand,press,point=0.):
    """Splay the roots and close each distal joint a little more than the last."""
    for name,bias,spread in [('index',.71,.111), ('middle',.96,.018),
                             ('ring',1.12,-.047), ('pinky',1.29,-.153)]:
        strength = press*bias*(1.-point if name == 'index' else 1.)
        angles = [4.+strength*9.,7.+strength*26.,13.+strength*38.]
        curl(p,s,g,hand,frame,name,angles,spread*(1.-.59*strength))
    curl(p,s,g,hand,frame,'thumb',[16.,12.,9.],.829)


def gallery(o,name,t,gesture):
    """Brace one hand on the rail while the other reaches or covers her mouth."""
    p = Pose(o.rig)
    k = o.k
    u = tau*t
    speaking = name == 'talk'
    question = gesture*beat(t,.035,.187,.283,.458) if speaking else 0.
    answer = gesture*beat(t,.489,.631,.746,.937) if speaking else 0.
    inspect = beat(t,.028,.32,.577,.955) if name == 'inspect' else 0.
    offer = beat(t,.056,.39,.64,.945) if name == 'interact' else 0.
    point = beat(t,.046,.342,.637,.936) if name == 'point' else 0.
    cover = beat(t,.064,.321,.605,.94) if name == 'cough' else 0.
    cough = beat(t,.323,.41,.423,.52)+.52*beat(t,.474,.56,.579,.71) if name == 'cough' else 0.
    breath = .61*sin(u)+.26*sin(2.*u-.64)+.13*cos(5.*u)
    tilt = 1.74 + .79*sin(u-.74) + 2.3*answer - 2.66*cover
    yaw = 3.41 + 1.83*cos(u-.57) + 3.7*question - 4.1*answer - 5.8*point
    lean = 10.9 + 1.34*breath + 1.68*cover + 4.15*cough + 4.36*inspect + 2.17*offer
    # A taller or shorter actor leans from the hips to meet the same fixed rail.
    settle = np.clip(.84*(k-.954),-.047,.091)
    offset = [.012+.01*sin(u)+.013*cover, -.018+.0024*breath, -.024-.0024*cos(u)-.027*cough-settle]
    gaze = [2.6 + 3.1*sin(2*u) - 13.4*point - 6.*question + 4.6*answer,
            -17.6 - 1.1*sin(u) - 3.4*cover - 8.2*cough - 12.*inspect + 7.1*answer + 4.*speaking]
    torso(p,yaw,lean,tilt,offset,gaze,width=.1,fore=-.035)
    for s,g in LR:
        right = float(g<0)
        lift = right*(.76*question+offer+point+cover) + (1.-right)*.84*answer
        mask = right*cover
        p.bone('clavicle'+s,angle(g*(5.1+5.7*lift)) @ angle(-g*(1.1+.6*breath+3.7*lift-3.4*cough),'Y'))
        # The heel of each hand rests on top of the rail. It is world-locked
        # throughout the breath. Only the fingers beyond the edge may descend.
        target = np.array([.195*g+.013,RAIL-.004-.003*g,TOP])
        target += k*np.array([-.032*g,.055,.123])*lift
        target[2] += k*.033*sin(np.pi*lift)
        target += right*k*np.array([.074,.118,.014])*offer
        target += right*k*np.array([.126,.166,.066])*point
        normal = np.array([-.63*g*lift,-.11*lift,-1.+1.52*lift-1.19*point*right])
        along = np.array([-.115*g-.235*g*lift,1.,-.012+.44*lift-.72*point*right])
        if mask:
            head = p.rig.b['head']
            face = np.mean(o.a.eye,axis=0)-o.rig.H[head]
            target = between(target,p.J[head]+p.R[head]@(face+k*np.array([-.013,.035,-.092])),mask)
            # Turn the fingers up along the cheek, clear of her nose.
            target += k*np.array([-.011,.097,.05])*sin(mask*np.pi)
            normal = between(normal,p.R[head]@[.11,-1.,-.03],mask)
            along = between(along,p.R[head]@[.921,-.12,.389],mask)
        offset = [.0288+.002*mask,.089+.026*mask,.0]
        frame,hand = reach(p,s,g,target,normal,along,offset,swivel=g*(2.-8.*mask))
        resting_fingers(p,s,g,frame,hand,.38+.61*lift+1.31*point*right-.26*mask,point*right)
    expression(p,o.name,t,name)
    return atelier.garment(p,t,idle=True).solve()


def milion(o,name,t,gesture):
    """The messenger shelters both palms behind the edge of his opposite sleeve."""
    p = Pose(o.rig)
    k = o.k
    u = tau*t
    point = beat(t,.051,.339,.632,.967) if name == 'point' else 0.
    offer = beat(t,.064,.379,.612,.982) if name == 'interact' else 0.
    inspect = beat(t,.037,.323,.612,.943) if name == 'inspect' else 0.
    glance = beat(t,.173,.297,.402,.527) if name == 'talk' else 0.
    speak = gesture*beat(t,.417,.611,.682,.876) if name == 'talk' else 0.
    yaw = 29.4 + 2.31*sin(u+.23) - 5.74*glance - 18.*point - 17.*offer
    pitch = 4.2 + 1.11*sin(u-.62) + 4.6*inspect + 2.66*offer
    shift = [-.021+.006*sin(u-.69),-.004+.012*point,-.022-.003*cos(u)]
    gaze = [37.2 + 4.13*sin(u) - 21.3*glance - 30.7*point - 27.*offer - 21.*inspect,
            -1.5 - .88*sin(2*u) - 4.72*glance - 19.1*inspect - 10.5*point]
    torso(p,yaw,pitch,-1.89-.56*cos(u),shift,gaze,width=.099,fore=-.087)
    spine = p.rig.b['spine_03']
    for s,g in LR:
        release = (point+offer+.16*speak) if g>0 else 0.
        p.bone('clavicle'+s,angle(g*(11.9-2.9*release)) @ angle(-g*(3.1+.6*sin(u)+1.88*release),'Y'))
        # The right hand is lower, the left withdraws from the opposite crook.
        # Folding two sleeves also needs space for their thickness. Move each
        # elbow out as the wrist crosses the tunic, then relax on release.
        if g>0:
            local = [-.11,.301,.139]
            palm,fore,up,swivel = .59,-.277,-.17,-57.+50.*release
        else:
            free = point+offer
            local = [.128-.071*free,.26-.018*free,.004-.012*free]
            palm,fore,up,swivel = -1.1+.64*free,-.2+.17*free,-.08,37.-22.*free
        at = p.J[spine] + k*p.R[spine] @ local
        normal = p.R[spine] @ [0.,-1.,palm]
        along = p.R[spine] @ [-g,fore,up]
        if release:
            at = between(at,k*np.array([.057,.484+.086*point,1.211-.054*point]),release)
            normal = between(normal,np.array([-.38,-.14,-.87*point+.87*offer]),release)
            along = between(along,np.array([-.11,.95,-.19*point+.18*offer]),release)
        frame,hand = reach(p,s,g,at,normal,along,[.023,.103,.0],swivel=swivel)
        fold = 1.43+1.39*point-.81*offer if g>0 else 1.36-.21*offer
        resting_fingers(p,s,g,frame,hand,fold,point*float(g>0))
    expression(p,o.name,t,name)
    return atelier.garment(p,t,idle=True).solve()
