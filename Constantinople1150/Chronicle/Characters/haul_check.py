"""Verify the loaded letter transfer between two different storeys."""
from __future__ import annotations

import numpy as np
from scipy.spatial.transform import Rotation

from charge_check import feet, ground, require
from contact import Article, Hands
from defence_check import angle
from post_check import envelope, matches


def distances(skin,a,b):
    axis = b-a
    delta = skin-a
    where = np.clip(delta@axis/(axis@axis),0.,1.)
    return np.linalg.norm(delta-where[:,None]*axis,axis=1)


def anchor(letter):
    require('cord' in letter.nodes,'Update the letter with its knot socket')
    point = letter.transforms()[0][0,letter.nodes['cord']]
    thread = next(attr for node,attr,_ in letter.meshes() if node['extras']['finish']=='Thread')
    r,g,b = thread['COLOR_0'][:,:3].T
    gold = thread['POSITION'][(r>180)&(g>53)&(b<33)]
    require(point[0]>.016 and point[1]>.009 and point[2]>.004
            and np.linalg.norm(gold-point,axis=1).min()<.0005,'Cord misses the yellow knot')
    return point


def pair(player,zoe,letter,full):
    name = 'lift_letter'
    info = zoe.meta[name]
    start,top,off = info['receive'],info['top'],info['release']
    require(not info['loop'] and info['socket']=='item' and info['props']==['letter']
            and info['seconds']==info['hold']==5.45,'Incorrect gallery staging')
    require((start,top,off)==(1.,4.35,4.65) and player.meta['pass_letter']['contact']==start,
            'Gallery timing changed')
    require(info['line']==dict(start='rope',end='cord',radius=.00135),'Wrong guide')
    tie = anchor(letter)
    shape = Article(letter)
    p,q = zoe.transforms(name,midpoints=full)
    rest = zoe.transforms()[0]
    hands = Hands(zoe,rest)
    node = zoe.nodes['item']
    center,axes = p[:,node],q[:,node]
    knot = center+axes@tie
    guide = p[:,zoe.nodes['rope']]
    time = np.linspace(0.,info['seconds'],len(p))
    rate = (len(time)-1)/info['seconds']
    active = time<=off+1.e-6
    require(np.min((guide-knot)[active,1])>.117,'Packet crosses the leading hand')
    require(np.min(knot[active,2])>.51,'Cord comes inside the rail')
    require(ground(feet(zoe),rest,p,q)<.004,'Unplanted feet during gallery pull')
    for s in ('_l','_r'):
        upper,elbow,wrist,mcp = [p[:,zoe.nodes[k+s]] for k in
                                 ('upperarm','lowerarm','hand','middle_01')]
        require(angle(elbow-upper,wrist-elbow).max()<145.,'Locked elbow at the rail')
        require(angle(wrist-elbow,mcp-wrist).max()<49.,'Folded wrist during gallery pull')
    # Use the true sample rate for acceleration. Midpoint samples of linear
    # keyframes agree in position but concentrate changes of speed at keys.
    step = 2 if full else 1
    up = knot[time<=top+1.e-6,1][::step]
    require(np.diff(up).min()>-.0001 and 3.20<up[-1]-up[0]<3.26,'Reversing or short lift')
    require(np.diff(up,n=2).min()*(rate/step)**2>-9.81,'Negative line tension')
    require(np.linalg.norm(np.diff(guide[active][::step],axis=0),axis=1).max()*rate/step<5.7,
            'Uncontrolled guide motion')
    # World marks in the published WellHouse scene. Rotate the traveller
    # exactly once from local coordinates at the foot of the gallery.
    source = info['source']
    origin = np.array(source['position'])
    facing = Rotation.from_quat(source['rotation']).as_matrix()
    require(np.max(abs(origin-[-.134315,-3.301,1.102302]))<.00001 and
            np.max(abs(facing-np.diag([-1.,1.,-1.])))<.00001,'Gallery marker moved')
    at,turn = matches(zoe,name,start,info['transfer'])
    sx,sr = player.transforms('pass_letter',midpoints=True)
    send = Hands(player,player.transforms()[0])
    offer = player.nodes['item']
    for i in range(9):
        # Each 50 ms sample lands on an exact key or a verified half-key.
        t = start+.05*i
        j = round(t*rate)
        frame = round(t*(len(sx)-1)/player.meta['pass_letter']['seconds'])
        if i==0:
            error = np.linalg.norm(at-origin-facing@sx[frame,offer])
            require(error<.00005 and np.max(abs(turn-facing@sr[frame,offer]))<.00005,
                    'Letter jumps on transfer to the hanging line')
        skin = send.world(sx,sr,frame)@facing.T+origin
        require(envelope(shape,(skin-center[j])@axes[j]).min()>-.0015,
                'Packet hits the retreating hand')
        require(distances(skin,guide[j],knot[j]).min()>.003,'Traveller touches the suspension line')
    # At least one thumb and index stay on the line. Check the rising hand
    # during each individual stroke so a motion with only a static guide fails.
    pad = np.full((len(time),2),np.inf)
    pinch = 0.
    for j in range(0,len(time),1 if full else 2):
        skin = hands.world(p,q,j)
        if active[j]:
            gap = distances(skin,guide[j],knot[j])
            for column,s in enumerate(('_l','_r')):
                pad[j,column] = max(abs(gap[hands.tips[d+'_03'+s]].min()-info['line']['radius'])
                                    for d in ('thumb','index'))
        if time[j]>=4.01:
            gap = envelope(shape,(skin-center[j])@axes[j])
            require(gap.min()>-.0015,f'Packet through fingers at {time[j]:.3f} s')
            for label,mask in hands.tips.items():
                if time[j]>=(4.60 if label.endswith('_l') else 5.28):
                    pinch = max(pinch,abs(gap[mask].min()))
    drift = pad[active][::1 if full else 2].min(1).max()
    require(drift<.0028,f'No finger on cord for {drift*1000:.1f} mm')
    require(pinch<.0023,f'Gallery note pinch misses by {pinch*1000:.1f} mm')
    strokes = [*info['pulls'],top]
    require(len(strokes)==9 and .31<np.diff(strokes).min(),'Missing hand-over-hand stroke')
    for i,(a,b) in enumerate(zip(strokes,strokes[1:])):
        frame = round((a+b)*.5*rate)
        if not full:
            frame -= frame%2
        require(pad[frame,i%2]<.0028,f'Hand {i+1} misses its stroke')
    end,rotation = zoe.transforms('show_letter')
    require(np.max(abs(end[0]-p[-1]))<1.e-5 and np.max(abs(rotation[0]-q[-1]))<1.e-5,
            'Gallery lift jumps into the reading pose')
    print(f'OK  Gallery handoff {error*1000:.3f} mm, cord gap ≤ {1000*drift:.2f} mm, '
          f'fold grip ≤ {1000*pinch:.2f} mm, eight strokes')
