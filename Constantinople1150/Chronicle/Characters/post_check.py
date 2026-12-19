"""Verify the folded slip, decoded grips and common handoff mark."""
from __future__ import annotations

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

from charge_check import feet, ground, require, skinned
from contact import Article, Hands
from defence_check import angle, shoulder_edges


PLAYER = {'check_letter':(2.,1.),'pass_letter':(1.88,1.),'drop_decoy':(1.08,.42)}
READER = {'show_letter':(2.4,1.4)}


def prop(model):
    a = model.item
    width,height,depth = np.ptp(a['bounds'],axis=0)
    require(a['origin']=='centre' and a['displayNormal']=='+Z','Packet axes')
    require(.098<width<.103 and .063<height<.072 and .007<depth<.017,'Hand-sized packet')
    thread = next(attr for node,attr,_ in model.meshes() if node['extras']['finish']=='Thread')
    pts = thread['POSITION']*1000.
    r,g,b = thread['COLOR_0'][:,:3].T
    gold = pts[(r>180)&(g>53)&(b<33)]
    if model.key=='letter':
        require(a['stitches']==5 and a['missing']==6 and a['closure']=='yellow','Wrong stitch count')
        for i,y in enumerate((-15.,-9.,-3.,2.65,6.95,13.6)):
            q = np.array([-3.+.728*y,-2.+y])
            visible = np.count_nonzero(np.linalg.norm(gold[:,:2]-q,axis=1)<1.85)
            require(visible>=8 if i<5 else visible==0,f'Gold at mark {i+1}')
        require(gold[:,2].min()<-2. and gold[:,2].max()>4.,'Closure does not cross the fold')
        return 'five gold stitches, the sixth picked out'
    require(a['closure']=='flax' and a['stitches']==0 and not len(gold),'Wrong offcut')
    return 'flax offcut, unmarked'


def envelope(article,points):
    """Signed distance along the packet normal to the nearer external wall.

    A sheet can be crossed completely between its two faces. Trace both
    from outside so a fingertip buried between the folds cannot pass.
    """
    gaps = []
    for sign in (-1.,1.):
        start = points.astype('f')
        start[:,2] = .05*sign
        ray = np.zeros_like(start)
        ray[:,2] = -sign
        hit = article.scene.run(start,ray,output=True)
        gaps.append(np.where(hit['geomID']>=0,sign*points[:,2]-.05+hit['tfar'],np.inf))
    return np.maximum(*gaps)


def cue(model,name,marker):
    meta = model.meta[name]
    xyz,rot = model.transforms(name)
    i = model.nodes['item']
    frame = round(marker/meta['seconds']*(len(xyz)-1))
    return xyz[frame,i],rot[frame,i]


def matches(model,name,marker,entry):
    at,q = cue(model,name,marker)
    require(np.max(abs(at-entry['position']))<.000002 and
            np.max(abs(q-Rotation.from_quat(entry['rotation']).as_matrix()))<.00001,
            name+' detached from item marker')
    return at,q


def actor(model,hands,article,full):
    moves = PLAYER if model.key=='player' else READER
    if not moves.keys() & model.meta.keys():
        return ''
    require(moves.keys()<=model.meta.keys(),'Incomplete letter animation')
    joints = model.nodes
    if moves is PLAYER:
        require(model.parent[joints['item']]==joints['hand_r'],'Packet needs dominant hand')
    rest = model.transforms()[0]
    soles = feet(model)
    worst = 0.
    for name,(duration,marker) in moves.items():
        meta = model.meta[name]
        decoy = name=='drop_decoy'
        key = 'decoy' if decoy else 'letter'
        require(not meta['loop'] and meta['socket']=='item' and meta['props']==[key],
                'Wrong packet attachment')
        require(meta['seconds']==duration and meta['release' if decoy else 'hold']==marker,
                'Wrong packet cue')
        xyz,rot = model.transforms(name,midpoints=full)
        frame = round(marker/duration*(len(xyz)-1))
        time = np.linspace(0.,duration,len(xyz))
        require(ground(soles,rest,xyz,rot)<.004,name+' floating stance')
        for side in ('_l','_r'):
            upper,elbow,wrist,palm = [xyz[:,joints[k+side]] for k in
                                      ('upperarm','lowerarm','hand','middle_01')]
            require(angle(elbow-upper,wrist-elbow).max()<151.,name+' closed elbow')
            require(angle(wrist-elbow,palm-wrist).max()<49.,name+' wrist fold')
        if name=='pass_letter':
            require(meta['contact']==marker and meta['spacing']==1.10,'Wrong handoff mark')
            matches(model,name,marker,meta['transfer'])
        if decoy:
            start,q = matches(model,name,marker,meta['launch'])
            velocity = np.array(meta['launch']['velocity'])
            require(3.1<velocity[2]<4.8 and 1.15<velocity[1]<2.32,'Bad decoy trajectory')
            step = 2 if full else 1
            a,b,c = xyz[frame-np.arange(3)*step,joints['item']]
            outgoing = (3.*a-4.*b+c)/(2.*step*duration/(len(xyz)-1))
            require(np.linalg.norm(outgoing-velocity)<.16,'Decoy gains speed outside the hand')
        if article is None:
            continue  # A detached wardrobe export includes only practice weapons.
        packet = article(key)
        for j in (range(len(xyz)) if full else sorted({0,frame,len(xyz)-1,*range(3,len(xyz),7)})):
            t = time[j]
            if decoy and t>marker:
                if t-marker>.077:
                    break
                dt = t-marker
                center = start+dt*velocity-[0.,4.905*dt*dt,0.]
                skin = (hands.world(xyz,rot,j)-center)@q
            else:
                if name=='pass_letter' and t>marker:
                    break
                skin = hands.relative(xyz,rot,j)
            gap = envelope(packet,skin)
            require(gap.min()>-.0015,f'{name} hand through {key} by {-1000*gap.min():.1f} mm at {t:.3f}')
            if decoy and t>marker-.019:
                continue
            both = name=='check_letter' or name=='show_letter' and (t>1. or model.key=='zoe')
            for label,mask in hands.tips.items():
                if label=='index_03_r' and t<meta.get('receive',0.):
                    continue
                if not both and label.endswith('_l'):
                    continue
                error = abs(gap[mask].min())
                require(error<.0023,f'{name} {label} gap {1000*error:.2f} mm at {t:.3f}')
                worst = max(worst,error)
    return f', note pinch ≤ {1000*worst:.2f} mm' if article is not None else ''


def camera(player,view):
    if 'check_letter' not in player.meta:
        return
    cuts = list(shoulder_edges(player,view))
    rest = view.transforms()[0]
    for name,(duration,marker) in PLAYER.items():
        xyz,rot = view.transforms(name,midpoints=True)
        for sleeve,seam in cuts:
            edge = np.stack([skinned(sleeve,rest,v,r,seam) for v,r in zip(xyz,rot)])
            x,y,z = edge.transpose(2,0,1)
            require((z<np.maximum(abs(x)/1.65,abs(y)/.68)).all(),name+' open sleeve in view')
        frame = round(marker/duration*(len(xyz)-1))
        x,y,z = xyz[frame,view.nodes['item']]
        require(z>.158 and abs(x)<z*.88 and abs(y)<z*.53,name+' off-screen marker')
        if name=='check_letter':
            require(.16<z<.233 and abs(x)<.043 and abs(y)<.055,'Unreadable letter position')
            require(rot[frame,view.nodes['item'],2,2]<-.88,'Clue faces away from traveller')
        if name=='drop_decoy':
            matches(view,name,marker,view.meta[name]['viewLaunch'])


def pair(player,irene,zoe,stranger,letter):
    """A single physical packet passes between opposite edges of the slip."""
    require(PLAYER.keys()<=player.meta.keys(),'Build courier player clips')
    require(all('show_letter' in actor.meta for actor in (irene,zoe,stranger)),
            'Build all three readers for the courier')
    require('receive' not in zoe.meta['show_letter'],'The gallery is above the street')
    arrival = player.meta['pass_letter']
    spacing = arrival['spacing']
    reflect = np.array([-1.,1.,-1.])
    origin = np.array([0.,0.,spacing])
    packet = Article(letter)
    def grip(actor,name,marker):
        xyz,rot = actor.transforms(name,midpoints=True)
        i = actor.nodes['item']
        hands = Hands(actor,actor.transforms()[0])
        def sample(time):
            k = round((time+marker)/actor.meta[name]['seconds']*(len(xyz)-1))
            return xyz[k,i],rot[k,i],hands.world(xyz,rot,k)
        return sample
    give = grip(player,'pass_letter',arrival['contact'])
    for receiver in (irene,stranger):
        info = receiver.meta['show_letter']
        require(info['receive']==.2 and info['spacing']==spacing,'Wrong receiving distance')
        take = grip(receiver,'show_letter',info['receive'])
        gap = np.inf
        # 50 ms is an exact sample of both takes with the midpoints included.
        for dt in np.arange(-4,5)/20.:
            holder,axes,fingers = give(dt)
            at,basis,tips = take(dt)
            offered,turn = at*reflect+origin,reflect[:,None]*basis
            tips = tips*reflect+origin
            if dt==0.:
                miss = np.linalg.norm(offered-holder)
                require(miss<.0005 and abs(turn-axes).max()<.0005,
                        f'{receiver.key} misses packet by {miss*1000:.2f} mm')
            free = (tips-holder)@axes if dt<0. else (fingers-offered)@turn
            require(envelope(packet,free).min()>-.0015,
                    f'{receiver.key} fingers through letter at contact {dt:+.3f}')
            gap = min(gap,cKDTree(fingers).query(tips)[0].min())
            require(gap>.012,receiver.key+' fingers collide at transfer')
        print(f'    {receiver.key} handoff error {miss*1000:.3f} mm, finger spacing {gap*1000:.1f} mm')
