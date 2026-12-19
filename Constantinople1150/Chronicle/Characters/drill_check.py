"""Audit the exported training pairs and their contacts, independent of the baker."""
import numpy as np

from charge_check import feet, ground, require, skinned
from contact import Article
from defence_check import shoulder_edges

DRILL = {
    'staff_open': (3.2,True,None),
    'staff_cover': (1.8,True,None),
    'staff_raise': (.12,False,None),
    'staff_close': (.44,False,None),
    'staff_check': (.72,False,.32),
    'staff_touch': (.72,False,.32),
    'staff_press': (1.23,False,.60),
    'staff_drive': (1.23,False,.60),
    'staff_answer': (.54,False,0.),
    'staff_tagged': (.54,False,0.),
}


def timing(name,meta):
    seconds,loop,contact = DRILL[name]
    if meta.get('mark')!=1.54:
        raise ValueError('Incorrect training distance')
    return dict(seconds=seconds,loop=loop,contact=contact)



SWINGS = ('staff_check','staff_press','staff_touch','staff_drive')
COVER = ('staff_check','staff_press')


def assess(actor,full=False):
    """The whole lesson forms a set. Legacy casts have none of these tracks."""
    present = actor.meta.keys() & DRILL.keys()
    if not present:
        return
    require(present==DRILL.keys(),f'{actor.key} incomplete paired training')
    tracks = {}
    for name in DRILL:
        xyz,rot = actor.transforms(name,midpoints=full)
        p = [actor.nodes[key] for key in ('grip_r','grip_l','lowerarm_l','lowerarm_r')]
        tracks[name] = (xyz[:,p],rot[:,p])
        if name in SWINGS:
            meta = actor.meta[name]
            require(meta['target']==('stock' if name in COVER else 'sleeve'),'Wrong drill target')
            deadline = .20 if meta['seconds']==.72 else .46
            require(meta['decision']==deadline,name+' late branch')
        if name=='staff_close':
            advance = actor.meta[name]['advance']
            require(advance==dict(distance=.4,curve='smoothstep'),'Changed training step')
        if actor.item['kind']=='actor' and name=='staff_close':
            deviation = ground(feet(actor),actor.transforms()[0],xyz,rot)
            require(deviation<.002,name+' unsupported steps')
            u = np.linspace(0.,1.,len(xyz))
            for side in ('_l','_r'):
                boot = xyz[:,actor.nodes['foot'+side]].copy()
                boot[:,2] += advance['distance']*u*u*(3.-2.*u)
                support = u>=.5 if side=='_l' else u<=.5
                require(np.ptp(boot[support],axis=0).max()<.0005,name+' planted boot slides')
                require(np.linalg.norm(boot[-1]-boot[0]-[0.,0.,.4])<.0001,'Wrong drill step')
        if actor.item['kind']=='actor' and name in SWINGS:
            deviation = ground(feet(actor),actor.transforms()[0],xyz,rot)
            require(deviation<.002,name+' unsupported feet')
            lf = xyz[:,actor.nodes['foot_l']]
            require(.039<np.ptp(lf[:,2])<.085,name+' deliberate lead step missing')
            require(np.max(abs(lf[0]-lf[-1]))<.00002,name+' does not reset')
    for a,b in zip(COVER,SWINGS[2:]):
        count = len(tracks[a][0])
        meta = actor.meta[a]
        end = round(meta['decision']/meta['seconds']*(count-1))
        for left,right in zip(tracks[a],tracks[b]):
            require(np.max(abs(left[:end+1]-right[:end+1]))<2.e-5,
                    f'{actor.key} {a} and {b} differ before their decision')
    for take,start,end in [
            ('staff_raise','staff_open','staff_cover'),
            ('staff_close','staff_open','staff_open'),
            ('staff_answer','staff_cover','staff_cover'),
            ('staff_tagged','staff_open','staff_open'),
            *((k,'staff_open','staff_open') for k in SWINGS)]:
        for cue,frame in ((start,0),(end,-1)):
            for a,b in zip(tracks[take],tracks[cue]):
                require(np.max(abs(a[frame]-b[0]))<.0001,f'{take} does not join {cue}')


def camera(player,view):
    """The whole teaching sequence can be seen through one real camera."""
    if not DRILL.keys() & player.meta.keys():
        return
    assess(view)
    rest = view.transforms()[0]
    cuts = list(shoulder_edges(player,view))
    require(sum(len(seam) for _,seam in cuts)>=72,'Missing view sleeve seam')
    eye = view.meta['staff_open']['eye']
    c,s = np.cos(-eye['pitch']),np.sin(-eye['pitch'])
    rotation = np.array([[1.,0.,0.],[0.,c,-s],[0.,s,c]])
    origin = np.array([eye['lateral'],eye['height'],-eye['back']])
    for name in DRILL:
        require(view.meta[name]['eye']==eye,name+' moves the training camera')
        xyz,rot = view.transforms(name,midpoints=True)
        target = player.transforms(name,midpoints=True)[0]
        for layer,seam in cuts:
            edge = np.stack([skinned(layer,rest,v,b,seam) for v,b in zip(xyz,rot)])
            x,y,z = edge.transpose(2,0,1)
            require((z<np.maximum(abs(x)/1.65,abs(y)/.68)).all(),name+' cut sleeve in frame')
        for side in ('_l','_r'):
            for part in ('grip','upperarm','lowerarm','hand','index_03'):
                key = part+side
                world = xyz[:,view.nodes[key]]@rotation.T+origin
                delta = np.linalg.norm(world-target[:,player.nodes[key]],axis=1)
                require(delta.max()<.0006 and delta[::2].max()<.00001,
                        f'{name} {key} drifts from the training camera')



def facing(vertices,distance):
    """The practice partners stand face to face on their local positive Z."""
    return vertices*[-1.,1.,-1.]+[0.,0.,distance]


def axis_distance(vertices):
    radial = vertices.copy()
    radial[:,1] -= np.clip(radial[:,1],-.5,1.1)
    return np.linalg.norm(radial,axis=-1)


def edge_cast(surface,vertices,faces,near):
    """A clear vertex can still span the stick. Cast actual triangle edges."""
    active = faces[near[faces].any(axis=1)]
    tri = vertices[active]
    start = tri.reshape(-1,3)
    step = (tri[:,[1,2,0]]-tri).reshape(-1,3)
    result = surface.scene.run(start.astype('f'),step.astype('f'),output=True)
    return np.any((result['geomID']>=0) & (result['tfar']<=1.000001))


def closest(surface,parts,anchor,rotation,label):
    """Minimum sampled gap and location in the actor basis, with edge tests."""
    best,location = np.inf,None
    for points,faces in parts:
        local = (points-anchor)@rotation
        radial = axis_distance(local)
        near = radial<.046
        if not near.any():
            continue
        require(not edge_cast(surface,local,faces,near),f'{label} passes through the target')
        region = np.flatnonzero(radial<.028)
        if len(region):
            gap = surface.gaps(local[region])
            i = gap.argmin()
            if gap[i]<best:
                best,location = gap[i],points[region[i]]
    return best,location


def stock_parts(model):
    xyz,rot = model.transforms()
    for node,a,faces in model.meshes():
        i = model.nodes[node['name']]
        yield a['POSITION']@rot[0,i].T+xyz[0,i],faces


def opposite(parts,anchor,rotation,distance):
    return [(facing(vertices@rotation.T+anchor,distance),faces) for vertices,faces in parts]


def reaction(echo,name,offsets,held=False):
    guard = name in COVER
    calls = np.full(len(offsets),'staff_cover' if guard else 'staff_open',dtype=object)
    times = np.zeros(len(offsets))
    if guard and not held:
        calls[offsets<0.] = 'staff_raise'
        times[offsets<0.] = np.maximum(0.,offsets[offsets<0.]+.12)
    calls[offsets>0.] = 'staff_answer' if guard else 'staff_tagged'
    times[offsets>0.] = offsets[offsets>0.]
    xyz = np.empty((len(offsets),len(echo.doc['nodes']),3))
    rot = np.empty((*xyz.shape,3))
    for key in np.unique(calls):
        take = calls==key
        xyz[take],rot[take] = echo.transforms(key,sample_times=times[take])
    return xyz,rot



def exchange(actor,echo,name,surface,stock,full=False,held=False):
    meta = actor.meta[name]
    cue = meta['impact']
    guard = name in COVER
    require(cue['receiver']==('staff_cover' if guard else 'staff_open')
            and cue['response']==('staff_answer' if guard else 'staff_tagged'),
            name+' missing reaction')
    distance = meta['mark']
    label = actor.key+'/'+name
    # Sample on both sides of contact. A rigid staff may clear the active
    # frame and still cut through a withdrawing bent elbow on the way out.
    dt = np.arange(-30,49)*.005 if full else np.array([-.04,-.015,0.,.015,.04,.1])
    xyz,rot = actor.transforms(name,sample_times=dt+meta['contact'])
    pos,basis = reaction(echo,name,dt,held)
    a,b = actor.nodes['grip_r'],echo.nodes['grip_r']
    rest = echo.transforms()[0]
    sleeves = [(attr,faces) for n,attr,faces in echo.meshes()
               if n['extras']['view']=='arms' and n['extras']['finish']=='Homespun']
    require(sleeves,name+' missing sleeve material')
    witness = np.inf
    for i,t in enumerate(dt):
        grip,frame = xyz[i,a],rot[i,a]
        cloth = [(facing(skinned(attr,rest,pos[i],basis[i],slice(None)),distance),faces)
                 for attr,faces in sleeves]
        target = opposite(stock,pos[i,b],basis[i,b],distance)
        shaft = closest(surface,target,grip,frame,label+' stock')
        arm = closest(surface,cloth,grip,frame,label+' upper sleeve')
        hit,other = (shaft,arm) if guard else (arm,shaft)
        require(other[0]==np.inf,label+' unintended contact')
        if t==0.:
            witness,point = hit
            require(0.<=witness<.0021,f'{label} sampled gap {1000*witness:.2f} mm')
            require(np.linalg.norm(point-cue['local'])<.006,label+' incorrect impact marker')
            if not guard:
                shoulder,elbow = facing(pos[i,[echo.nodes['upperarm_l'],
                                               echo.nodes['lowerarm_l']]],distance)
                along = (point-shoulder)@(elbow-shoulder)/np.sum((elbow-shoulder)**2)
                require(.10<along<.79,label+' misses the upper sleeve')
                if full:
                    # Contact can occur at any phase of the defender's
                    # open loop. Check both breathing extremes as well.
                    x,r = echo.transforms('staff_open',sample_times=[.8,2.4])
                    for body,bones in zip(x,r):
                        moving = [(facing(skinned(attr,rest,body,bones,slice(None)),distance),faces)
                                  for attr,faces in sleeves]
                        gap,_ = closest(surface,moving,grip,frame,label+' at breath')
                        require(0.<=gap<.0021,f'{label} sleeve moves off target at breath')
            # The same path from the next marker out should visibly miss.
            miss = [points+[0.,0.,.40] for points,_ in (target if guard else cloth)]
            gap = min(axis_distance((v-grip)@frame).min() for v in miss)
            require(gap>.105,label+' insufficient miss at the outer mark')
    return witness


def pair(player,leon,staff,full=False):
    """Verify both sides, including a timed raise and a standing cover."""
    if not DRILL.keys() & (player.meta.keys() | leon.meta.keys()):
        return
    require(set(DRILL)<=player.meta.keys() & leon.meta.keys(),
            'Build both actors for the paired lesson')
    surface,stock = Article(staff),list(stock_parts(staff))
    gaps = []
    for actor,echo in ((player,leon),(leon,player)):
        for name in SWINGS:
            gaps.append(exchange(actor,echo,name,surface,stock,full))
            if name in COVER and full:
                gaps.append(exchange(actor,echo,name,surface,stock,full,held=True))
    print(f'OK  {len(gaps)} training pairs, worst sampled target gap {1000*max(gaps):.2f} mm')
