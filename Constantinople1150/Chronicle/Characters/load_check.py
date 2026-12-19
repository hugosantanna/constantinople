"""Basket performance audit on the decoded glTF.

The game hangs the basket under grip_r, with a bounded pendulum around the
handle. The shell here approximates the outermost willow in basket-prop.mjs
with a continuous elliptical bowl, including both reinforcement coils.
This samples vertices. It is not a general fabric collision solver.
"""
import numpy as np
from scipy.sparse import csr_matrix


CLIPS = {'carry', 'carry_walk', 'carry_run', 'carry_pick', 'carry_pass'}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def unit(v):
    return v / np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-9)


def clothing(actor, rest):
    """Linear blend skinning as a sparse matrix of homogeneous rest offsets."""
    points, ids, mass = [],[],[]
    for node,attr,_ in actor.meshes():
        if node['extras']['view']!='body':
            continue
        v = attr['POSITION']
        # Keep a generous margin on both sides of the belt and above the
        # hovering foot. Every coat, pleat, fastening and boot contributes.
        keep = (v[:,0]<.18) & (v[:,1]>.15)
        points.append(v[keep])
        ids.append(attr['JOINTS_0'][keep])
        mass.append(attr['WEIGHTS_0'][keep]/255.)
    points,ids,mass = map(np.concatenate,(points,ids,mass))
    row,slot = np.nonzero(mass)
    joints = ids[row,slot].astype(int)
    d = points[row]-rest[0,joints]
    offset = np.column_stack([d,np.ones(len(d))])*mass[row,slot,None]
    col = 4*joints[:,None]+np.arange(4)
    return csr_matrix((offset.ravel(),(np.repeat(row,4),col.ravel())),
                      shape=(len(points),4*rest.shape[1]))


def shell_gap(vertices, grip, axes, swing):
    """Lower bound near the bowl wall, versus the reinforced rim and foot."""
    delta = vertices-grip
    near = np.einsum('ij,ij->i',delta,delta)<.47**2
    x,y,z = (delta[near] @ axes).T
    if not len(x):
        return np.inf
    c,s = np.cos(swing),np.sin(swing)
    x,y = x*c+y*s, y*c-x*s
    t = np.clip((y+.330)/.159,0.,1.)
    arc = t*(1.-t)
    rx = .098+.035*t+.022*arc+.0075
    rz = .133+.044*t+.028*arc+.0075
    lateral = (np.sqrt((x/rx)**2+(z/rz)**2)-1.)*rx
    vertical = np.maximum(-.3375-y,y+.162)
    return float(np.maximum(lateral,vertical).min())


def counter_clearance(grip, axes):
    """Sample the willow foot as it passes the edge of the pickup surface."""
    theta = np.arange(80)*np.pi/40.
    rim = np.stack([.1055*np.sin(theta), np.full_like(theta,-.3375),
                    .1405*np.cos(theta)],axis=1)
    x,y,z = (grip[:,None,:]+rim@axes.transpose(0,2,1)).transpose(2,0,1)
    gap = np.maximum.reduce([-.60-x,x+.02,.35-z,z-.75,y-.72])
    check(gap.min()>-.001,'Basket foot clips the pickup counter')


def check_camera(name, xyz, basis, grip):
    if name not in CLIPS:
        return
    x,y,z = xyz[:,grip].T
    check((z>.30).all() and (np.abs(x/z)<.87).all() and (np.abs(y/z)<.60).all(),
          name+' grip off screen at 67 degrees and 4:3')
    check(np.abs(basis[:,grip,1,1]).max()<.71,name+' basket too steep')


def assess(actor, rest, full):
    if not CLIPS.intersection(actor.meta):
        return None  # older packs rely on the game-side fallback
    check(CLIPS.issubset(actor.meta),'Partial basket clip set')
    skin = clothing(actor,rest)
    results = {}
    for key in sorted(CLIPS):
        meta = actor.meta[key]
        check(meta['grip']=='basket' and meta['socket']=='grip_r',key+' grip')
        xyz,basis = actor.transforms(key,midpoints=full)
        n = len(xyz)
        g = actor.nodes['grip_r']
        grip = xyz[:,g]
        shaft = basis[:,g,:,1]
        x,y,z = grip.T
        elbow,wrist,mcp = [xyz[:,actor.nodes[h+'_r']]
                           for h in ('lowerarm','hand','middle_01')]
        cosine = (unit(wrist-elbow)*unit(mcp-wrist)).sum(axis=1)
        check(cosine.min()>np.cos(np.radians(60.)),key+' wrist angle')
        active = np.ones(n,dtype=bool)
        if key in ('carry_pick','carry_pass'):
            takes = key=='carry_pick'
            info = meta['basket']
            check(not meta['loop'] and info['takes']==takes,key+' contact direction')
            contact = meta['contact']
            phase = np.linspace(0.,meta['seconds'],n)
            i = int(np.argmin(abs(phase-contact)))
            check(abs(phase[i]-contact)<1e-6 and 0<i<n-1,key+' missing contact key')
            active = phase>=contact-1e-6 if takes else phase<=contact+1e-6
            check(np.allclose(grip[i],info['point'],atol=2e-6) and
                  np.allclose(shaft[i],info['axis'],atol=2e-6),key+' inaccurate socket')
            if takes:
                check(abs(y[i]-1.057)<.001 and abs(shaft[i,1])<.001,key+' counter height')
            else:
                check(0<meta['hold']<contact and y[i]>1.16,key+' gallery lift')
            dwell = (phase>contact+.01)&(phase<contact+.13) if takes else (
                (phase>meta['hold']-.05)&(phase<contact-.01))
            check(len(grip[dwell]) and np.max(abs(grip[dwell]-grip[i]))<.001,
                  key+' load slides at handoff')
        else:
            check(meta['loop'] and (x<-.34).all() and (z>.02).all() and
                  (shaft[:,2]>.98).all(),key+' unsteady load')
        lateral = unit(np.cross([0.,1.,0.],shaft))
        axes = np.stack((lateral,np.cross(shaft,lateral),shaft),axis=-1)
        if key=='carry_pick':
            counter_clearance(grip[active],axes[active])
        frames = np.flatnonzero(active)
        if not full:
            frames = frames[np.linspace(0,len(frames)-1,7,dtype=int)]
        gap = np.inf
        for i in frames:
            joints = np.concatenate([basis[i].transpose(0,2,1),xyz[i,:,None,:]],axis=1)
            vertices = skin @ joints.reshape(-1,3)
            for swing in (0.,.038) if meta['loop'] else (0.,):
                gap = min(gap,shell_gap(vertices,grip[i],axes[i],swing))
        check(gap>-.001,key+f' willow shell overlaps clothing by {-1000*gap:.1f} mm')
        results[key] = gap
    return min(results.values())
