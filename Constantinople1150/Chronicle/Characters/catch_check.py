"""Synchronise two exported rigs to test the courier's stationary defence."""
from __future__ import annotations

import numpy as np

from charge_check import feet, ground, require, skinned
from contact import Surface
from defence_check import angle
from watch_check import SPACING


# Seconds to finish, seconds to recover, trailing step, minimum recoil of
# the upper spine and struck shoulder after 150 ms, in metres.
REACTIONS = {'catch_deflect':(.70,.45,.058,.032,.077),
             'catch_absorbed':(.75,.45,.114,.068,.121),
             'catch_unbraced':(.90,.73,.173,.090,.150)}


def assess(player,rest,full):
    if not REACTIONS.keys() & player.meta.keys():
        return ''  # Earlier couriers used the merchant's root-motion clips.
    require(REACTIONS.keys()<=player.meta.keys(),'Incomplete courier reactions')
    joints = player.nodes
    soles = feet(player)
    pos,basis = player.transforms('brace')
    worst = 0.
    for name,(seconds,recover,step,spine,shoulder) in REACTIONS.items():
        item = player.meta[name]
        require(not item['loop'] and item['seconds']==seconds and item['contact']==0.
                and item['step']==step and item['recover']==recover
                and item['eye']==player.meta['brace']['eye'],name+' cue mismatch')
        xyz,rot = player.transforms(name,midpoints=full)
        # For a broken defence both hands drop, so only its start must align.
        ends = [0] if name=='catch_unbraced' else [0,-1]
        require(np.max(abs(xyz[ends]-pos[0]))<.0001 and
                np.max(abs(rot[ends]-basis[0]))<.001,name+' jumps from the brace')
        require(ground(soles,rest,xyz,rot)<.003,name+' loses the ground')
        t = np.linspace(0.,seconds,len(xyz))
        rear = pos[0,:,2]-xyz[:,:,2]
        for part,at,distance in (('hand_l',.05,.010),('spine_03',.15,spine),
                                 ('upperarm_l',.15,shoulder)):
            require(rear[np.argmin(abs(t-at)),joints[part]]>distance,
                    f'{name} does not yield at {part}')
        for side in ('_l','_r'):
            arm,elbow,wrist,hand = (
                xyz[:,joints[k+side]] for k in ('upperarm','lowerarm','hand','middle_01'))
            require(angle(wrist-elbow,hand-wrist).max()<49.,name+' wrist bend')
            require(angle(elbow-arm,wrist-elbow).max()<151.,name+' folded elbow')
        lead,trail = joints['foot_l'],joints['foot_r']
        worst = max(worst,np.abs(xyz[:,lead]-pos[0,lead]).max())
        require(worst<.0015,name+' slides the planted foot')
        require(abs(rear[:,trail].max()-step)<.0015 and
                abs(xyz[t>=recover,trail]-pos[0,trail]).max()<.0015,
                name+' rear step or recovery')
    return f', courier step drift ≤ {1000*worst:.2f} mm'


def pair(player,patrol,gear,full):
    """Check moving palms against the moving sleeves, also with quilt and wraps.

    The two rigs have different frame intervals. Sample both at the same time
    including the withdrawal and the earliest moment the player can move away.
    A separate static test checks the approach before the catch.
    """
    if not REACTIONS.keys() & player.meta.keys():
        return
    times = np.linspace(0.,.48,61) if full else np.array([0.,.024,.056,.096,.18,.32,.48])
    rest = player.transforms()[0]
    panels = [(a,f) for model in (player,*gear) for node,a,f in model.meshes()
              if node['extras']['view'] in ('arms','body') or
              node['extras']['finish'].startswith('Portrait')]
    opponents = [(model,model.transforms()[0],
                  [a for node,a,_ in model.meshes() if node['extras']['view']=='arms'])
                 for model in patrol]
    for name in REACTIONS:
        xyz,rot = player.transforms(name,sample_times=times)
        turn = name=='catch_deflect'
        action = 'stagger' if turn else 'reach'
        targets = []
        for model,bind,arms in opponents:
            clock = times if turn else np.minimum(times+model.meta['reach']['contact'],
                                                model.meta['reach']['seconds'])
            p,r = model.transforms(action,sample_times=clock)
            targets.append((model.key,bind,arms,p,r))
        worst = {role:np.inf for role,*_ in targets}
        for i,t in enumerate(times):
            palms = [(role,np.vstack([skinned(a,bind,p[i],r[i],slice(None)) for a in arms]))
                     for role,bind,arms,p,r in targets]
            # Save building a ray scene for separate actors. Reject only
            # complete panels beyond the furthest finger of all three.
            reach = max(v[:,2].max() for _,v in palms)
            dressed = []
            for attr,faces in panels:
                v = skinned(attr,rest,xyz[i],rot[i],slice(None))
                if v[:,2].max()+reach>=SPACING-.01:
                    dressed.append((v*[-1.,1.,-1.]+[0.,0.,SPACING],faces))
            if not dressed:
                continue
            person = Surface(dressed)
            front = person.bounds[:,0,2].min()
            for role,hands in palms:
                near = hands[hands[:,2]>=front-.01]
                if not len(near):
                    continue
                gap = person.gaps(near).min()
                require(gap>-.0015,f'{role} through {name} at {t:.3f} s by {-1000*gap:.2f} mm')
                worst[role] = min(worst[role],gap)
        for role,gap in worst.items():
            require(gap<.002,f'{role} misses {name} at contact')
        print(f'OK  {name} sampled clearance ≥ {1000*min(worst.values()):.2f} mm '
              f'over {len(times)} × {len(targets)} paired poses')
