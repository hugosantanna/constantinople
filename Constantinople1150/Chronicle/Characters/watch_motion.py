"""Walking patrol, lookout signals and a nonlethal attempt to catch a sleeve.

The incoming forearm belongs to a facing, braced player. Press with the
outer palm and let the fingertips follow the curve of the rolled cuff.
"""
from __future__ import annotations

from math import cos, sin, tau

import numpy as np

import charge
import forearm
from kit import LR, Pose, angle, atelier, ease, tailor, unit, visitor
from performance import Clip, beat, descendants, expression, locomotion, socket, torso


MOVES = {
    'brisk': Clip(.715,40,True),
    'signal': Clip(1.10,44,False),
    'search': Clip(2.60,104,True),
    'reach': Clip(.90,45,False,.42),
    'stagger': Clip(1.,50,False),
}
SPEED = {'watch_gate':1.78,'watch_lane':1.914,'watch_port':2.094}
SPACING = .820
# Hips XYZ in metres, yaw, lean and bank, head yaw and pitch, then the
# travel, lift and heel roll of each foot. Lateral adjustments follow the
# actor but the feet stay planted on the section between two moves.
WAIT = (-.012,.009,-.038,-6.,3.9,.72,1.,-2., .103,-.091,0.,0.,0.,0.)
CATCH = (-.027,.102,-.083,-13.2,15.42,1.1,3.,-8., .249,-.091,0.,0.,0.,-14.)
BODY = charge.curves({
    'signal': [
        (0.,*WAIT),
        (.16,.004,.031,-.061,-8.,6.3,-2.1,4.,2., .103,-.091,0.,0.,0.,0.),
        (.37,-.021,-.014,-.034,-13.7,2.,.4,5.1,6.2, .103,-.091,0.,0.,0.,0.),
        (.55,-.035,-.012,-.029,-15.7,.7,2.6,3.1,3.6, .103,-.091,0.,0.,0.,0.),
        (.76,-.032,.024,-.031,-11.1,2.8,2.2,-1.,1.4, .103,-.091,0.,0.,0.,0.),
        (.98,-.007,.016,-.045,-6.1,4.9,.2,-2.2,-2.3, .103,-.091,0.,0.,0.,0.),
        (1.10,*WAIT)],
    'reach': [
        (0.,*WAIT),
        (.14,.031,-.017,-.068,5.,2.4,-3.2,4.2,-5., .103,-.091,0.,0.,0.,0.),
        (.235,-.014,.009,-.059,2.,7.,-1.7,5.8,-8.3, .161,-.091,.053,0.,-5.,0.),
        (.338,-.021,.066,-.071,-11.5,12.7,1.3,4.3,-7.6, .249,-.091,0.,0.,2.,-5.),
        (.42,*CATCH),
        (.518,-.031,.117,-.092,-15.,16.,.6,3.,-8.6, .249,-.091,0.,0.,0.,-16.),
        (.61,.026,.051,-.078,-9.,11.,-2.1,1.,-7., .249,-.091,0.,0.,0.,-2.),
        (.712,.041,.012,-.057,-3.,7.3,-1.1,.5,-3., .203,-.091,.034,0.,-9.,0.),
        (.824,.014,-.007,-.049,-3.,5.,.1,2.,-2., .103,-.091,0.,0.,0.,0.),
        (.90,*WAIT)],
    'stagger': [
        (0.,*CATCH),
        (.095,-.076,.069,-.109,1.1,8.,-7.4,5.,1.1, .249,-.091,0.,0.,0.,-8.),
        (.202,-.026,.011,-.116,17.,-3.9,-8.,15.1,5.1, .249,-.197,0.,.042,0.,3.),
        (.332,.038,-.064,-.116,23.,-6.2,-4.1,14.2,-3., .249,-.237,0.,0.,0.,0.),
        (.487,.046,-.11,-.129,8.,7.2,4.1,6.,-13., .182,-.237,.041,0.,-6.,0.),
        (.608,-.03,-.063,-.109,-7.,14.,5.,-.9,-11., .103,-.237,0.,0.,0.,0.),
        (.758,-.032,.007,-.068,-8.,7.,2.3,-1.7,-5., .103,-.149,0.,.029,0.,-5.),
        (.901,-.008,.016,-.048,-4.1,3.,.1,.6,-2.4, .103,-.091,0.,0.,0.,0.),
        (1.,*WAIT)]
})
# Palm offset, forward distance and height on the standard-size figure.
# Then bearing, finger elevation, pronation, fold and elbow swivel.
LEFT = (.246,.189,.958, 8.,-36.,66.,.38,8.)
RIGHT = (.223,.214,.979, 11.,-27.,68.,.39,7.)
BARE = (.235,.223,1.044,9.,-14.,64.,.29,4.)
BACK = (.323,.164,1.013,-19.,-32.,62.,.24,-1.)
RAISED = (.404,.393,1.709,-9.,77.,-4.,.016,-26.)
MARK = (.206,.729,1.209,-4.,5.,64.,.151,-7.)
# Each wearer meets the same sleeve with a different part of the palm.
# The last three millimetre offsets put the named pressure socket on the
# measured skin over the base of the little finger or thumb.
FITTED = {
    'watch_gate': ((.19488,.70639,1.2052,-23.72,30.84,73.46,.164,-6.),(.14,11.63,-24.34)),
    'watch_lane': ((.19523,.70733,1.20865,-22.61,32.35,74.38,.258,-6.),(-.07,11.16,-24.51)),
    'watch_port': ((.20533,.71986,1.22594,-29.46,.54,68.06,.018,-6.),(9.24,-19.55,13.21)),
}
HANDS = charge.curves({
    'signal': [
        (0.,*LEFT,*RIGHT),
        (.16,*BARE,.24,.309,1.168, 5.,13.,59.,.36,3.),
        (.297,*LEFT,.374,.432,1.516, -3.,51.,31.,.157,-13.),
        (.435,*LEFT,.403,.349,1.736, -14.,78.,-3.,.024,-24.),
        (.55,*LEFT,*RAISED),
        (.70,*BARE,.369,.416,1.648, -6.,71.,1.,.011,-22.),
        (.85,*BARE,.311,.402,1.39, 3.,37.,22.,.16,-7.),
        (1.10,*LEFT,*RIGHT)],
    'reach': [
        (0.,*LEFT,*RIGHT),
        (.13,*BARE,.276,.248,1.075, -4.,-16.,63.,.29,9.),
        (.237,.324,.157,1.026,-17.,-26.,62.,.27,3.,
          .357,.408,1.14, -11.,-7.,61.,.19,3.),
        (.322,*BACK,.314,.601,1.223, -15.,3.,57.,.07,-2.),
        (.389,*BACK,.231,.702,1.222, -7.,6.,58.,.087,-5.),
        (.42,*BACK,*MARK),
        (.493,*BACK,*MARK),
        (.567,.329,.159,1.014,-19.,-19.,58.,.28,6.,
          .316,.61,1.194,-12.,6.,62.,.087,-3.),
        (.685,.255,.224,1.012,12.,-22.,72.,.32,11.,
          .312,.337,1.077,7.,-12.,64.,.36,6.),
        (.90,*LEFT,*RIGHT)],
    'stagger': [
        (0.,*BACK,*MARK),
        (.087,.389,.193,1.134,-44.,8.,41.,.17,-4.,
          .401,.495,1.349,-4.,24.,39.,.079,-7.),
        (.188,.421,.283,1.352,-21.,42.,26.,.09,1.,
          .475,.27,1.424,-13.,37.,19.,.11,-8.),
        (.321,.375,.331,1.325,-5.,23.,47.,.19,-2.,
          .412,.173,1.244,-11.,14.,41.,.25,-6.),
        (.55,.264,.312,1.156,21.,4.,64.,.29,6.,
          .33,.164,.963,-9.,-31.,62.,.29,4.),
        (.712,.244,.257,1.097,14.,-18.,68.,.42,5.,
          .264,.179,.914,1.,-46.,73.,.51,5.),
        (1.,*LEFT,*RIGHT)]
})


def marker(o):
    joint,offset,axes = charge.marker(o.rig,'_r',-1)
    local = np.array(FITTED[o.name][1])*.001*o.k
    frame = socket(o.rig,'_r')[2]@angle(18.,'X')
    return joint,offset+frame@local,axes


def equip(o,slots):
    charge.equip(o,slots)
    slots['palm_r'] = marker(o)
    fit_sleeve(o,pose(o,'signal',.5))


def fit_sleeve(o,sample):
    """Keep the underarm from catching the rim light through a raised sleeve.

    Linear skinning turns normals as if each fold were rigid. At a raised
    elbow the stretched inside fold can see the opposite side of the lamp.
    Pull a little of the raised surface normal back into the bind pose only
    where the two disagree. Never touch the closed seam or its skin weights.
    """
    for i in o.pieces['sleeves']:
        m,v,w,uv,f,c,n = o.buffers[i]
        if v[0,0]>0:
            continue
        ids = np.flatnonzero(w.any(axis=0))
        matrix = sample.R[ids]
        shift = sample.J[ids]-np.einsum('nij,nj->ni',matrix,o.rig.H[ids])
        blend = np.einsum('vj,jab->vab',w[:,ids],matrix)
        raised = np.einsum('vij,vj->vi',blend,v)+w[:,ids]@shift
        expected = tailor.normals(raised,f)
        current = unit(np.einsum('vij,vj->vi',blend,n))
        correction = unit(np.einsum('vij,vi->vj',blend,expected))
        width = int(f[0,2])
        rows = np.arange(len(v))//width
        last = rows[-1]
        influence = ease((rows-last+11.)/4.)*ease(last-rows)
        mix = .54*influence*ease((.75-np.sum(current*expected,axis=1))/.69)
        normals = unit(n+mix[:,None]*(correction-n))
        grid = normals.reshape(-1,width,3)
        grid[:,0] = grid[:,-1] = unit(grid[:,0]+grid[:,-1])
        o.buffers[i] = m,v,w,uv,f,c,normals


# The older man's left arm hangs loose, the woman guards the edge of her
# mantle and the runner has his elbows bent to start moving immediately.
SCANNING = {
    'watch_gate': ((.258,.121,.863,-5.,-55.,69.,.37,-1.),(.164,.259,1.013,24.,-18.,63.,.56,-13.)),
    'watch_lane': ((.265,.15,.899,5.,-43.,69.,.32,4.),(.112,.256,1.238,17.,47.,51.,.16,-17.)),
    'watch_port': ((.227,.278,1.019,11.,-17.,69.,.52,-6.),(.243,.145,.926,3.,-43.,65.,.28,-15.)),
}


def search(o,t):
    """Focus down the lane, turn after the eyes and pause on either side."""
    turn = -1. if o.name=='watch_lane' else 1.
    u = tau*t
    look = turn*(beat(t,.013,.204,.288,.476)-beat(t,.437,.681,.752,.994))
    shoulder = turn*(beat(t,.061,.236,.328,.522)-beat(t,.497,.728,.807,.998))
    breath = sin(u)
    weight = .023*shoulder+.006*sin(2.*u)
    posture = np.array(WAIT)
    posture[:8] += [weight,.012*breath,.0034*breath,14.1*shoulder,
                    3.11*abs(shoulder),-1.43*shoulder,31.9*look,1.94*breath-1.19*look]
    left,right = SCANNING[o.name]
    hands = np.array([*left,*right])
    hands[[0,8]] += weight*np.array([1.,-1.])
    hands[[1,9]] += .053*shoulder*np.array([1.,-1.])
    hands[[2,10]] += .013*breath
    hands[[3,11]] += np.array([1.,-1.])*12.5*shoulder
    if o.name=='watch_lane':
        # Her fingertips turn with the toggle rather than sweeping back
        # through the mantle at the far end of the search.
        yaw = 14.1*shoulder
        x,y,_ = angle(yaw) @ [-right[0],right[1],0.]
        hands[8] = -x-weight
        hands[9] = y+.012*breath+.36*np.deg2rad(3.11*abs(shoulder))
        hands[11] = right[3]-yaw
    return posture,hands


def brisk(o,t):
    """Keep the planted foot of the District walk and lean into the next step."""
    p = locomotion(o,'walk',t)
    p.hold[descendants(o.rig,'spine_01')] = False
    u = tau*t
    lead = cos(u-.11)
    bend = 3.8 if o.name=='watch_gate' else 5.7 if o.name=='watch_port' else 4.3
    p.bone('spine_01',angle(-6.1*lead)@angle(-1.8*sin(u),'Y')@angle(-bend,'X'))
    p.bone('spine_02',angle(-5.6*lead)@angle(-1.8,'X'))
    p.bone('spine_03',angle(-4.5*lead)@angle(-1.17+sin(2.*u),'X'))
    p.look(10.4*lead,bend+.31-1.38*sin(2.*u),-.92*sin(u))
    for s,g in LR:
        swing = -g*lead
        p.bone('clavicle'+s,angle(g*(2.2+5.8*swing))@angle(-g*(4.3+1.8*swing),'Y'))
        p.arm(s,g,-5.1+21.6*swing,44.+9.*swing,16.8,13.-5.2*swing,
              roll=7.+4.1*swing,curl=13.4,wrist=1.)
        hand = p.R[o.rig.b['hand'+s]]
        frame = hand@socket(o.rig,s)[2]@angle(18.,'X')
        charge.fingers(p,s,g,frame,hand,.47+.12*swing,0.)
    expression(p,o.name,t,'brisk')
    return p.solve()


def pose(o,name,t):
    if name=='brisk':
        return brisk(o,t)
    p = Pose(o.rig)
    time = t*MOVES[name].duration
    if name=='search':
        body,hands = search(o,t)
    else:
        body,hands = BODY[name](time),HANDS[name](time)
    x,y,z,yaw,lean,bank,glance,pitch,*feet = body
    weight = (beat(time,.198,.381,.511,.664) if name=='reach'
              else 1.-ease(time/.116) if name=='stagger' else 0.)
    if weight:
        # The traveller's sleeve occupies one fixed place regardless of the
        # reaching person's height. Preserve that mark through the deflection.
        mark = np.array(FITTED[o.name][0])
        mark[:3] /= o.k
        hands[8:] += (mark-MARK)*weight
    torso(p,yaw,lean,bank,[x,y,z],(glance,pitch),width=.119,fore=.103)
    charge.support(o,p,feet,[.119,-.119])
    for i,(s,g) in enumerate(LR):
        charge.lift(p,s,g,hands[i*8:i*8+8],pressure=0.)
    expression(p,o.name,t,name)
    return atelier.garment(p,t,idle=True).solve()


def clips(o,model):
    for name,cue in MOVES.items():
        frames = []
        seconds = cue.duration
        options = dict(loop=cue.loop)
        if name=='brisk':
            length = visitor.WALK*o.k
            seconds = round(length/SPEED[o.name],6)
            options.update(stride=round(length,6),speed=round(length/seconds,6),support=.58)
        if name=='search':
            options.update(sweep=32.,looks=[.56,1.86])
        if name=='signal':
            options.update(hold=.55,socket='palm_r')
        for i in range(cue.steps+1):
            p = forearm.fit(o.drape.fit(pose(o,name,i/cue.steps)))
            if getattr(p,'shortfall',0.)>.00001:
                raise ValueError(f'{o.name} {name} frame {i} exceeds reach by {1000*p.shortfall:.2f} mm')
            if cue.contact and i==round(cue.contact/seconds*cue.steps):
                joint,offset,axes = marker(o)
                rotation = p.R[o.rig.b[joint]]
                hand,normal = p.pos(joint)+rotation@offset,(rotation@axes)[:,1]
                options.update(contact=cue.contact,release=.50,
                               impact=dict(type='forearm',socket='palm_r',spacing=SPACING,
                                           radius=.038,right=hand[[0,2,1]].round(7).tolist(),
                                           normal=normal[[0,2,1]].round(7).tolist()))
            frames.append(p.local())
        if cue.loop and not np.allclose(frames[0],frames[-1],atol=.0001):
            raise ValueError('Open lookout loop '+name)
        model.animation(name,seconds,frames,**options)
