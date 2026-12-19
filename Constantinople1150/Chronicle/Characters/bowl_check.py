"""Inspect the dish, its contents and both hands using actual exported meshes."""
from __future__ import annotations

import numpy as np
from scipy.spatial.transform import Rotation

from charge_check import feet, ground, require, skinned
from defence_check import angle, depth, support


CLIPS = {'hold_bowl':3.8,'point_bowl':2.6,'save_bowl':1.12}


def prop(model):
    group = model.nodes[model.item['contents']]
    coins = {model.nodes[c['node']] for c in model.item['coins']}
    require(len(coins)==7 and coins==set(model.doc['nodes'][group]['children']),
            'The seven coins must be individually accessible')
    xyz,rot = model.transforms()
    low,high = [],[]
    for node,attr,faces in model.meshes():
        j = model.nodes[node['name']]
        v = attr['POSITION'] @ rot[0,j].T+xyz[0,j]
        r,h = np.hypot(v[:,0],v[:,2]),v[:,1]
        if j in coins:
            low.append(h.min())
            high.append(h.max())
            require(.014<np.ptp(v[:,0])<.019 and r.max()<.039,'Loose coin size or placement')
            continue
        require(node['extras']['finish']=='Planished','Unexpected part of the bowl')
        require(abs(h.min())<1.e-6 and abs(h.max()-model.item['rim'])<1.e-6,'Inversion height')
        require(.215<np.ptp(v[:,0])<.230 and .083<h.max()<.097,'Bowl scale')
        require(np.ptp(r[h>.086])>.012,'Flattened section of rim missing')
        # Weld the UV cuts at both poles, the folded lip and the meridian.
        _,idx = np.unique(np.rint(v*1.e6).astype(int),axis=0,return_inverse=True)
        edges = idx.ravel()[faces[:,[[0,1],[1,2],[2,0]]]].reshape(-1,2)
        _,counts = np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
        require((counts==2).all(),'Open or folded metal seam')
    require(len(low)==7 and abs(np.sort(low)[:6]-.00105).max()<.00001,
            'Loose coins float above the floor')
    require(abs(max(low)-np.sort(high)[-2])<.0001,'Upper coin misses its support')


def covered(bowl,purse):
    """Place a purse on its back, then turn the dish over it."""
    from contact import Article
    dish = Article(bowl)
    v = np.vstack([a['POSITION'] for _,a,_ in purse.meshes()])
    x,y,z = v.T
    local = np.stack((x,bowl.item['rim']+z.min()-z,y),axis=1)
    gap = dish.gaps(local).min()
    require(gap>.007,'The smaller purse no longer fits under the overturned bowl')
    print(f'OK  {1000*gap:.1f} mm sampled clearance over the covered purse')


def vertical(article,points,below):
    """Test one side of thin sheet metal, including a finger through both walls."""
    start,sign = (-.057,1.) if below else (.181,-1.)
    origins = points.astype('f')
    origins[:,1] = start
    rays = np.zeros_like(origins)
    rays[:,1] = sign
    hit = article.scene.run(origins,rays,output=True)
    return np.where(hit['geomID']>=0,hit['tfar']+sign*(start-points[:,1]),np.inf)


def grip(actor,hands,dish,xyz,rot,full):
    left = np.array([actor.doc['nodes'][j]['name'].endswith('_l') for j in hands.j[:,0]])
    palm = hands.j[:,0]==actor.nodes['hand_l']
    fingers = [hands.j[:,0]==actor.nodes[digit+'_03_l']
               for digit in ('thumb','index','middle','ring','pinky')]
    worst = 0.
    frames = range(len(xyz)) if full else np.linspace(0,len(xyz)-1,15,dtype=int)
    for i in frames:
        v = hands.relative(xyz,rot,i)
        radius = np.hypot(v[:,0],v[:,2])
        distance = vertical(dish,v,True)
        under = distance[palm & (radius<.035)].min(initial=np.inf)
        require(distance[left].min()>-.0019,'Supporting hand inside the dish')
        require(under<.002,'Dish lifted off supporting palm')
        require(all(distance[take].min(initial=np.inf)<.004 for take in fingers),
                'Loose fingertip beneath bowl')
        worst = max(worst,abs(under))
        near = ~left & (radius<.126) & (v[:,1]<.149) & (v[:,1]>-.022)
        if near.any():
            require(vertical(dish,v[near],False).min()>-.002,
                    f'Covering hand clips rim at sample {i}')
    return worst


def actor(model,hands,article,full):
    if not CLIPS.keys() & model.meta.keys():
        return ''
    require(CLIPS.keys()<=model.meta.keys(),'Incomplete dining gesture set')
    dish = article('coin_bowl')
    rest,soles = model.transforms()[0],feet(model)
    joints = model.nodes
    item = joints['item']
    slip = bend = error = 0.
    for name,duration in CLIPS.items():
        meta = model.meta[name]
        require(meta['props']==['coin_bowl'] and meta['socket']=='item',name+' dish socket')
        require(abs(meta['seconds']-duration)<1.e-6 and meta['loop']==(name=='hold_bowl'),
                name+' timing')
        xyz,rot = model.transforms(name,midpoints=full)
        error = max(error,grip(model,hands,dish,xyz,rot,full))
        phase = np.linspace(0.,1.,len(xyz))
        for s,g in (('_l',1),('_r',-1)):
            elbow,wrist,palm,ankle = (xyz[:,joints[part+s]]
                                      for part in ('lowerarm','hand','middle_01','foot'))
            bend = max(bend,angle(wrist-elbow,palm-wrist).max())
            if name=='save_bowl':
                slip = max(slip,support('unbraced',phase,g,ankle,meta))
        require(bend<52.,name+' wrist bend')
        require(slip<.004,name+' foot slide')
        require(ground(soles,rest,xyz,rot)<(.021 if name=='save_bowl' else .004),
                name+' ground contact')
        if name=='hold_bowl':
            origin = xyz[0,item]
            basis = rot[0,item]
        require(abs(xyz[[0,-1],item]-origin).max()<.0001 and
                abs(rot[[0,-1],item]-basis).max()<.0001,name+' misses the resting pose')
        if name=='point_bowl':
            i = round(meta['hold']/duration*(len(xyz)-1))
            axis = xyz[i,joints['index_03_r']]-xyz[i,joints['index_02_r']]
            require(np.dot(axis/np.linalg.norm(axis),meta['direction'])>.995 and
                    np.dot(meta['direction'],[-.81,.03,.59])>.99,'Leon points away from the alley')
        if name=='save_bowl':
            require(meta['toss']==['bowl_coin_06','bowl_coin_07'] and
                    abs(meta['release']-.08)<1.e-6,'Unmarked coin rebound')
            require(len(meta['itemPath'])>8,'Missing bowl trajectory')
            for knot in meta['itemPath']:
                i = round(knot['time']/duration*(len(xyz)-1))
                axes = Rotation.from_quat(knot['rotation']).as_matrix()
                require(abs(knot['time']-phase[i]*duration)<1.e-6 and
                        abs(xyz[i,item]-knot['position']).max()<.000002 and
                        abs(rot[i,item]-axes).max()<1.e-5,'Incorrect bowl socket sample')
    return f', dish support ≤ {1000*error:.2f} mm, step drift ≤ {1000*slip:.2f} mm'


def pair(leon,guard,full):
    """Check the paired take at the authored heights, facing on level ground."""
    if 'save_bowl' not in leon.meta or (leon.item['height'],guard.item['height'])!=(1.782,1.791):
        return
    start = .959
    hit = guard.meta['shove']['contact']
    launch = guard.transforms('shove',midpoints=full)
    rest = guard.transforms()[0]
    timing = np.linspace(0.,guard.meta['shove']['seconds'],len(launch[0]))-hit
    contact = np.argmin(abs(timing))
    step = .002 if full else .004
    grid = np.meshgrid(np.arange(-.23,.23,step),np.arange(1.196,1.56,step))
    xy = np.stack(grid,axis=-1).reshape(-1,2)
    target = leon.transforms('hold_bowl')
    pads = start-depth(guard,launch,contact,xy,-1)
    error = 0.
    for frame in (0,len(target[0])//4,3*len(target[0])//4):
        gap = pads-depth(leon,target,frame,xy,1,arms=False)
        for side in (-1,1):
            error = max(error,abs(gap[xy[:,0]*side>0].min()))
    require(error<.021,'Guard misses the chest at the bowl')
    # A cylinder slightly larger than the dish catches a sleeve passing
    # through the rolled rim on approach, even between visible contacts.
    xyz,rot = leon.transforms('save_bowl',midpoints=full)
    item = leon.nodes['item']
    clearance = np.inf
    arms = [attr for node,attr,_ in guard.meshes() if node['extras']['view']=='arms']
    for i,t in enumerate(timing):
        dt = max(0.,t)
        j = round(dt/leon.meta['save_bowl']['seconds']*(len(xyz)-1))
        distance = start+.53*(1.-max(0.,1.-dt/.30)**3)
        for attr in arms:
            p = skinned(attr,rest,launch[0][i],launch[1][i],slice(None))
            v = p*[-1.,1.,-1.]+[0.,0.,distance]
            x,y,z = ((v-xyz[j,item])@rot[j,item]).T
            outside = np.maximum.reduce((np.hypot(x,z)-.113,-y,y-.0915))
            clearance = min(clearance,outside.min())
    require(clearance>.003,'A sleeve strikes the dish')
    print(f'OK  Leon at {start} m, chest error ≤ {1000*error:.2f} mm, '
          f'sampled sleeve clearance ≥ {1000*clearance:.1f} mm')
