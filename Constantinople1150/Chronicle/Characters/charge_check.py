"""Measure stance and two open-hand contacts on an exported guard."""
from __future__ import annotations

import numpy as np


CLIPS = {'ready':3.26, 'warning':1.05, 'rush':.646, 'shove':.78,
         'stagger':1., 'stand_down':1.75, 'distracted':1.60, 'recover':.80}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def surface(v,faces,at):
    """Outermost triangle at a sample, along the local Z axis."""
    def area(a,b):
        return a[:,0]*b[:,1]-a[:,1]*b[:,0]
    a,b,c = v[faces].transpose(1,0,2)
    left,right = b-a,c-a
    det = area(left,right)
    valid = abs(det)>1.e-12
    divisor = np.where(valid,det,1.)
    u = area(at-a,right)/divisor
    w = area(left,at-a)/divisor
    inside = valid & (u>=0.) & (w>=0.) & (u+w<=1.)
    depth = a[:,2]+u*left[:,2]+w*right[:,2]
    return depth[inside].max(initial=-np.inf)


def skinned(attr,rest,xyz,rot,selected):
    joints = attr['JOINTS_0'][selected]
    weights = attr['WEIGHTS_0'][selected]/255.
    offset = attr['POSITION'][selected,None,:]-rest[0,joints]
    transformed = xyz[joints]+np.einsum('vkij,vkj->vki',rot[joints],offset)
    return (weights[:,:,None]*transformed).sum(1)


def marker_error(actor,rest,xyz,rot,idx):
    """Sample the open palm skin, rejecting a marker embedded in the wrist."""
    top = -np.inf
    for node,attr,faces in actor.meshes():
        if node['extras']['view']!='arms' or not node['extras']['finish'].startswith('Portrait'):
            continue
        v = skinned(attr,rest,xyz,rot,slice(None))
        local = (v-xyz[idx])@rot[idx]
        near = np.linalg.norm(local[:,:2],axis=1)<.058
        active = near[faces].any(axis=1) & (np.abs(local[faces,2])<.043).all(axis=1)
        top = max(top,surface(local,faces[active],np.zeros(3)))
    return abs(top)


def feet(actor):
    surfaces = []
    for node,attr,_ in actor.meshes():
        if node['extras']['finish']=='Cobbler':
            low = np.flatnonzero(attr['POSITION'][:,1]<.02)
            if len(low):
                surfaces.append((attr,low))
    require(len(surfaces)>0,'Guard has no soles')
    return surfaces


def ground(soles,rest,xyz,rot):
    lowest = np.full(len(xyz),np.inf)
    for attr,choose in soles:
        joints = attr['JOINTS_0'][choose]
        weights = attr['WEIGHTS_0'][choose]/255.
        delta = attr['POSITION'][choose,None,:]-rest[0,joints]
        y = np.einsum('nijd,ijd->nij',rot[:,joints,1,:],delta)
        y += xyz[:,joints,1]
        lowest = np.minimum(lowest,(y*weights).sum(2).min(1))
    return np.max(abs(lowest))


def assess(actor,rest,full):
    joints = actor.nodes
    tracks = {}
    indices = [joints['palm_'+side] for side in ('l','r')]
    soles = feet(actor)
    floor_error = 0.
    for key,duration in CLIPS.items():
        meta = actor.meta[key]
        require(abs(meta['seconds']-duration)<1.e-5,key+' duration changed')
        require(meta['loop']==(key in ('ready','rush')),key+' looping')
        xyz,rot = actor.transforms(key,midpoints=full)
        tracks[key] = xyz[:,indices]
        if key=='rush':
            # The general stride test checks toe-off and flight separately.
            require(3.3<meta['speed']<4.48,key+' pace')
            continue
        floor_error = max(floor_error,ground(soles,rest,xyz,rot))
        for s in ('_l','_r'):
            elbow,wrist,mcp = (xyz[:,joints[x+s]] for x in ('lowerarm','hand','middle_01'))
            a,b = wrist-elbow,mcp-wrist
            cosine = np.sum(a*b,axis=1)/(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1))
            require(cosine.min()>np.cos(np.deg2rad(76.)),key+' wrist angle')
        if key=='warning':
            require(0.<meta['hold']<meta['lock']<duration,'Missing warning lock cue')
            hand = tracks[key][round(meta['hold']/duration*(len(xyz)-1)),0]
            require(hand[1]>.76*actor.item['height'] and hand[2]>.43,'Warning is hidden')
        if key!='shove':
            continue
        hit = meta['impact']
        require(hit['type']=='palms' and abs(meta['contact']-.34)<1.e-6,
                'Unexpected contact cue')
        frame = round(meta['contact']/duration*(len(xyz)-1))
        target = np.array([hit['left'],hit['right']])
        pads = tracks[key][frame]
        require(np.max(abs(target-pads))<2.e-6,'Incorrect impact markers')
        require(np.min(rot[frame,indices,2,2])>.92,'Palms turned away at impact')
        size = actor.item['height']/1.791
        require(.16*size<pads[0,0]-pads[1,0]<.29*size,'Palm spacing')
        require(np.all((pads[:,2]>.72*size)&(pads[:,2]<.843*size)),'Shove misses the chest')
        require(np.all((pads[:,1]>1.20*size)&(pads[:,1]<1.445*size)),'Shove height')
        error = max(marker_error(actor,rest,xyz[frame],rot[frame],idx) for idx in indices)
        require(error<.003,f'Palm marker is {1000*error:.2f} mm from the skin')
    require(floor_error<.0045,f'Guard loses ground contact by {1000*floor_error:.2f} mm')
    for first,last in (('shove','recover'),('recover','ready'),('ready','warning'),
                       ('stagger','ready'),('distracted','ready'),('ready','stand_down')):
        require(np.max(abs(tracks[first][-1]-tracks[last][0]))<.0001,
                f'Hand discontinuity from {first} to {last}')
    require(np.max(abs(pads-tracks['stagger'][0]))<.0001,'Parry detaches the hands')
    return f', palm error ≤ {error*1000:.2f} mm, footing ≤ {floor_error*1000:.2f} mm'
