"""Read the exported lookout clips and measure the catch against the traveller.

World roots stand .820 m apart and face one another. Freeze the traveller at
frame zero of brace, so a different hand path or a changed sleeve fails here.
"""
from __future__ import annotations

import numpy as np

from charge_check import feet, ground, marker_error, require, skinned
from contact import Surface
from defence_check import angle


ROLES = ('watch_gate','watch_lane','watch_port')
DURATION = {'brisk':None,'signal':1.10,'search':2.60,'reach':.90,'stagger':1.}
SPACING = .820


def assess(actor,rest,full):
    joints = actor.nodes
    hands = [joints[k] for k in ('palm_r','palm_l','foot_r','foot_l','pelvis','head')]
    palm = hands[0]
    soles = feet(actor)
    floor = wrist = 0.
    for name,duration in DURATION.items():
        item = actor.meta[name]
        require(item['loop']==(name in ('brisk','search')),name+' looping')
        if duration is None:
            require(1.68<item['speed']<2.20 and item['support']>.5,'Lookout gait')
        else:
            require(abs(item['seconds']-duration)<1.e-6,name+' duration')
        xyz,rot = actor.transforms(name,midpoints=full)
        floor = max(floor,ground(soles,rest,xyz,rot))
        for s in ('_l','_r'):
            arm,elbow,hand,mcp = (xyz[:,joints[k+s]] for k in
                                   ('upperarm','lowerarm','hand','middle_01'))
            bend = angle(elbow-arm,hand-elbow)
            require(bend.min()>9. and bend.max()<139.,name+' locked or folded elbow')
            wrist = max(wrist,angle(hand-elbow,mcp-hand).max())
        if name=='signal':
            mid = len(xyz)//2
            require(item['hold']==.55 and item['socket']=='palm_r','Missing signal cue')
            require(xyz[mid,palm,1]>.94*actor.item['height'] and
                    xyz[mid,palm,0]<-.28 and rot[mid,palm,2,2]>.86,'Hidden signal palm')
        if name=='search':
            head = rot[:,joints['head'],:,2]
            yaw = np.degrees(np.arctan2(-head[:,0],head[:,2]))
            a,b = [yaw[round(t/duration*(len(xyz)-1))] for t in item['looks']]
            require(a*b<0. and abs(abs(a)-item['sweep'])<3. and abs(abs(b)-item['sweep'])<3.
                    and 55.<np.ptp(yaw)<72.,'Lookout misses an end of the search')
        if name=='reach':
            hit = item['impact']
            require(item['contact']==.42 and item['release']==.50 and hit['type']=='forearm'
                    and hit['socket']=='palm_r' and hit['spacing']==SPACING,'Catch cue changed')
            f = round(item['contact']/duration*(len(xyz)-1))
            catch = xyz[f,hands]
            require(np.max(abs(xyz[f,palm]-hit['right']))<2.e-6 and
                    np.max(abs(rot[f,palm,:,2]-hit['normal']))<2.e-6,'Moving pressure socket')
            gap = marker_error(actor,rest,xyz[f],rot[f],palm)
            require(gap<.0006,f'Catch marker is {1000*gap:.2f} mm from palm')
        if name=='stagger':
            require(np.max(abs(xyz[0,hands]-catch))<.0001,'Discontinuous catch to stagger')
    require(floor<.004,f'Lookout loses ground by {1000*floor:.2f} mm')
    require(wrist<49.,f'Lookout bends a wrist by {wrist:.1f}°')
    return f', sole error ≤ {1000*floor:.2f} mm, wrist bend ≤ {wrist:.1f}°'


def pair(player,patrol,gear,full):
    rest = player.transforms()[0]
    xyz,rot = player.transforms('brace')

    def panels(actors,regions):
        for actor in actors:
            for node,attr,faces in actor.meshes():
                if node['extras']['view'] not in regions:
                    continue
                p = skinned(attr,rest,xyz[0],rot[0],slice(None))
                yield p*[-1.,1.,-1.]+[0.,0.,SPACING],faces

    sleeves = Surface(panels([player],{'arms'}))
    clothes = Surface(panels([player,*gear],{'arms','body'}))
    for actor in patrol:
        pos = actor.transforms()[0]
        joint = actor.nodes['palm_r']
        attrs = [a for n,a,_ in actor.meshes() if n['extras']['view']=='arms']
        worst = np.inf
        for name in ('reach','stagger'):
            item = actor.meta[name]
            x,r = actor.transforms(name,midpoints=full)
            times = np.linspace(0.,item['seconds'],len(x))
            if name=='reach':
                hold = (times>=item['contact']-1.e-6)&(times<=.48+1.e-6)
                gap = abs(sleeves.gaps(x[hold,joint])).max()
                require(gap<.0015,f'{actor.key} misses the braced forearm by {1000*gap:.2f} mm')
            # Check the approach and withdrawal, including the alternate
            # withdrawal on a successful deflection. Reject visible overlap
            # even if the near-side palm marker is exactly on the cuff.
            for i,t in enumerate(times):
                if not full and (name=='stagger' or abs(t-.42)>1.e-6):
                    continue
                if x[i,joint,2]<.30:
                    continue
                v = np.vstack([skinned(a,pos,x[i],r[i],slice(None)) for a in attrs])
                near = v[v[:,2]>.49]
                if len(near):
                    worst = min(worst,clothes.gaps(near).min())
        require(-.0015<worst<.002,f'{actor.key} sleeve clearance {1000*worst:.2f} mm')
        print(f'OK  {actor.key} catch at {SPACING:.3f} m, marker gap ≤ {1000*gap:.2f} mm, '
              f'sampled clearance ≥ {1000*worst:.2f} mm')
