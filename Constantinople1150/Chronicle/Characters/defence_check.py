"""Measure the traveller's steps and pressure against Petros in decoded clips."""
from __future__ import annotations

import numpy as np
from scipy.spatial import cKDTree

from charge_check import feet, ground, require, skinned
from contact import TriangleMesh, rtcore_scene


DURATIONS = {'brace':3.2, 'sidestep_l':.515, 'sidestep_r':.515,
             'deflect':.85, 'absorbed':.9, 'unbraced':.9}
# Distance and the two airborne intervals in seconds, left then right.
IMPULSES = {'deflect':(.085,(.347,.526),(.126,.296)),
            'absorbed':(.245,(.23,.43),(.026,.224)),
            'unbraced':(.53,(.054,.263),(.0,.163))}


def angle(a,b):
    u = np.sum(a*b,axis=1)/(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1))
    return np.rad2deg(np.arccos(np.clip(u,-1.,1.)))


def support(name,phase,g,ankle,meta):
    """Travel belongs to the host. Measure skidding in the host's frame."""
    if name.startswith('sidestep_'):
        sign = 1 if name=='sidestep_l' else -1
        require(meta['lateral']==sign and meta['support']==.53,name+' support phase')
        require(abs(meta['stride']-.68)<1.e-6 and
                abs(meta['speed']*meta['seconds']-.68)<1.e-6,name+' speed')
        u = (phase+.25+(.5 if g==sign else 0.))%1.
        stance = u<=.53
        return max(np.ptp((ankle[:,0]+sign*u*.68)[stance]),
                   np.ptp(ankle[stance,2]))
    if name=='brace':
        return np.ptp(ankle,axis=0).max()
    distance,lead,rear = IMPULSES[name]
    require(meta['recoil']=={'distance':distance,'seconds':.30},name+' impulse')
    t = phase*meta['seconds']
    start,end = lead if g>0 else rear
    z = ankle[:,2]-distance*(1.-np.maximum(1.-t/.30,0.)**3)
    skid = 0.
    for stance in (t<=start,t>=end):
        skid = max(skid,np.ptp(z[stance]),np.ptp(ankle[stance,0]))
    return skid


def assess(actor,rest,full):
    if not DURATIONS.keys() & actor.meta.keys():
        return ''  # Old packs use the host's generic hit reaction.
    require(DURATIONS.keys()<=actor.meta.keys(),'Partial empty-handed defence')
    joints = actor.nodes
    measured = [joints[limb+side] for limb in ('hand','foot') for side in ('_l','_r')]
    soles = feet(actor)
    skid = bend = 0.
    for name,duration in DURATIONS.items():
        meta = actor.meta[name]
        require(abs(meta['seconds']-duration)<1.e-6,name+' duration')
        require(meta['loop']==(name not in IMPULSES),name+' looping')
        xyz,rot = actor.transforms(name,midpoints=full)
        phase = np.linspace(0.,1.,len(xyz))
        # The hard unguarded blow briefly lifts both boots from the street.
        floor = ground(soles,rest,xyz,rot)
        require(floor<(.021 if name=='unbraced' else .004),
                f'{name} ground error {1000*floor:.2f} mm')
        if name=='brace':
            initial = xyz[0,measured]
        if name in ('deflect','absorbed'):
            require(abs(xyz[[0,-1]][:,measured]-initial).max()<.0001,
                    name+' loses the brace at a transition')
        width = xyz[:,joints['foot_l'],0]-xyz[:,joints['foot_r'],0]
        require(width.min()>.062 and width.max()<.91,name+' crossed or split feet')
        for s,g in (('_l',1),('_r',-1)):
            shoulder,elbow,wrist,palm,ankle = (
                xyz[:,joints[j+s]] for j in ('upperarm','lowerarm','hand','middle_01','foot'))
            skid = max(skid,support(name,phase,g,ankle,meta))
            bend = max(bend,angle(wrist-elbow,palm-wrist).max())
            require(angle(elbow-shoulder,wrist-elbow).max()<155.,name+' elbow angle')
            require(skid<.004,f'{name} slides {1000*skid:.2f} mm')
            require(bend<54.,f'{name} wrist angle {bend:.1f} degrees')
    return f', defensive step drift ≤ {1000*skid:.2f} mm, wrist ≤ {bend:.1f}°'


def shoulder_edges(player,view):
    """Find the open sleeve seams in the arms-only camera geometry."""
    def cloth(model,layer):
        for node,attr,_ in model.meshes():
            e = node['extras']
            if e['view']==layer and e['finish']=='Homespun':
                yield attr
    def wrist(model):
        return model.transforms()[0][0,model.nodes['hand_r']]
    origin = wrist(view)-wrist(player)
    body = np.concatenate([a['POSITION'] for a in cloth(player,'body')])
    near = cKDTree(body+origin)
    for sleeve in cloth(view,'arms'):
        distances,_ = near.query(sleeve['POSITION'])
        seam = np.flatnonzero(distances<1.e-6)
        if len(seam):
            yield sleeve,seam


def camera(player,view):
    if 'brace' not in player.meta:
        return
    edges = list(shoulder_edges(player,view))
    require(sum(len(i) for a,i in edges)>=72,'Camera sleeve seam missing')
    rest = view.transforms()[0]
    catches = [name for name in player.meta if name.startswith('catch_')]
    for name in [*DURATIONS,*catches]:
        fixed = name=='brace' or name in catches
        xyz,rot = view.transforms(name,midpoints=fixed)
        for sleeve,seam in edges:
            cut = np.stack([skinned(sleeve,rest,v,r,seam) for v,r in zip(xyz,rot)])
            x,y,z = cut.transpose(2,0,1)
            # 67 degree vertical field of view with room for a wide monitor.
            require((z<np.maximum(abs(x)/1.65,abs(y)/.68)).all(),
                    name+' exposes an open upper sleeve')
        if not fixed and name not in ('deflect','absorbed'):
            continue
        eye = view.meta[name]['eye']
        require(eye==view.meta['brace']['eye'],name+' shifts the camera at impact')
        c,s = np.cos(-eye['pitch']),np.sin(-eye['pitch'])
        to_world = np.array([[1.,0.,0.],[0.,c,-s],[0.,s,c]])
        origin = np.array([eye['lateral'],eye['height'],-eye['back']])
        target = player.transforms(name,midpoints=fixed)[0]
        frames = slice(None) if fixed else slice(1)
        for side in ('_l','_r'):
            for part in ('upperarm','lowerarm','hand','index_03','middle_03',
                         'ring_03','pinky_03','thumb_03'):
                here = xyz[frames,view.nodes[part+side]]
                there = target[frames,player.nodes[part+side]]
                delta = np.linalg.norm(here@to_world.T+origin-there,axis=1)
                if name in catches:
                    # The arm model has fewer parents than the torso. At
                    # keys they agree. Bound the small arc between keys.
                    require(delta.max()<.0005,f'{name} camera drift at {part+side}')
                    delta = delta[::2]
                require(delta.max()<.00001,f'{name} camera misses {part+side}')


def depth(actor,pose,frame,xy,side,arms=True):
    """Front surface along the line of the shove on a pair of facing rigs."""
    xyz,rot = pose
    rest = actor.transforms()[0]
    scene = rtcore_scene.EmbreeScene()
    meshes = []
    for node,attr,faces in actor.meshes():
        extra = node['extras']
        if extra['view']!=('arms' if arms else 'body'):
            continue
        if not arms and extra['finish'] not in ('Homespun','Brocade','WovenBands'):
            continue
        v = skinned(attr,rest,xyz[frame],rot[frame],slice(None))
        v[:,0] *= side
        meshes.append(TriangleMesh(scene,v.astype('f'),faces.astype('i')))
    origins = np.column_stack((xy,np.ones(len(xy)))).astype('f')
    rays = np.zeros_like(origins)
    rays[:,2] = -1.
    hit = scene.run(origins,rays,output=True)
    return np.where(hit['geomID']>=0,1.-hit['tfar'],-np.inf)


def pair(player,guard,full):
    """Estimate the two smallest gaps at the 0.94 m staging mark.

    This samples projected skin and fabric. It does not measure dynamic
    collisions, optional armour or each game's camera and animation blend.
    """
    if 'brace' not in player.meta:
        return
    if (player.item['height'],guard.item['height'])!=(1.712,1.791):
        print('    Custom actor heights. Rehearse the shove at a new mark.')
        return
    step = .002 if full else .004
    grid = np.meshgrid(np.arange(-.231,.231,step),np.arange(1.197,1.56,step))
    xy = np.stack(grid,axis=-1).reshape(-1,2)
    launch = guard.transforms('shove')
    cue = guard.meta['shove']
    moment = round(cue['contact']/cue['seconds']*(len(launch[0])-1))
    near = .94-depth(guard,launch,moment,xy,-1)
    hit = np.isfinite(near)
    xy,near = xy[hit],near[hit]
    for name in ('brace','unbraced'):
        poses = player.transforms(name)
        worst = 0.
        frames = (0,len(poses[0])//4,3*len(poses[0])//4) if name=='brace' else (0,)
        for frame in frames:
            gap = near-depth(player,poses,frame,xy,1,arms=name=='brace')
            for sign in (1,-1):
                closest = gap[xy[:,0]*sign>0].min(initial=np.inf)
                worst = max(worst,abs(closest))
        # Leave leeway at the chest for a trial build with the original
        # heights and different body mass or tunic. Palms are less variable.
        require(worst<(.006 if name=='brace' else .024),
                f'{name} misses the shove by {1000*worst:.2f} mm')
        print(f'OK  {name} at 0.94 m, sampled contact error ≤ {1000*worst:.2f} mm')
