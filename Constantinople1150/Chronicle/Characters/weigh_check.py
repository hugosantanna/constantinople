"""Validate the two purses and the four hand performances against the GLBs."""
from __future__ import annotations

import numpy as np
from scipy.spatial import cKDTree


ITEMS = {
    ('changer','show_purse'): 'purse_light',
    ('maria','show_purse'): 'purse_heavy',
    ('changer','rub_coin'): 'coin',
    ('maria','return_purse'): 'purse_heavy',
}


def require(condition,message):
    if not condition:
        raise ValueError(message)


def pair(light,heavy):
    """The contents change the shape below the string but never the tying."""
    def profile(model):
        points = []
        for node,attributes,_ in model.meshes():
            v = attributes['POSITION']
            if node['extras']['finish']=='Thread':
                points.append(v[v[:,1]>-.02])
            else:
                points.append(v[v[:,1]>.022])
        return np.concatenate(points)
    for model,load in ((light,'light'),(heavy,'heavy')):
        desc = model.item
        require(desc['load']==load and desc['kind']=='evidence','Incorrect purse type')
        require(abs(desc['bounds'][0][1]-desc['base'])<.0002,'Incorrect purse base')
        require(np.allclose(desc['tie'],[.041,.029,.020]),'Incorrect cord grip')
    a,b = profile(light),profile(heavy)
    require(len(a)>1000 and np.array_equal(a,b),'The knot, tails or closing folds differ')
    small,large = [np.ptp(model.item['bounds'],axis=0) for model in (light,heavy)]
    require(abs(small[1]-large[1])<.0002 and np.all(large[[0,2]]>small[[0,2]]+.008),
            'The heavier purse should be fuller at the bottom')


def assess(actor,name,hands,article,full):
    """Check only the pads that bear weight at each instant.

    The left thumb and index grip the loop until the final offer. The right
    palm supports the bag below, except while watching it hang by the cord.
    """
    meta = actor.meta[name]
    prop = ITEMS[(actor.key,name)]
    require(meta['props']==[prop] and meta['socket']=='item','Incorrect held object')
    require(not meta['loop'] and 0.<meta['hold']<meta['seconds'],'Missing hold')
    coin = name=='rub_coin'
    offer = name=='return_purse'
    catch = 0
    xyz,rot = actor.transforms(name,midpoints=full)
    count = len(xyz)-1
    hold = round(count*meta['hold']/meta['seconds'])
    obj = xyz[:,actor.nodes['item']]
    require(obj[hold,1]>obj[0,1]+.08 and obj[hold,2]>.382,'Object never raised')
    for side in ('_l','_r'):
        elbow,wrist,index = (xyz[:,actor.nodes[j+side]] for j in ('lowerarm','hand','middle_01'))
        a,b = wrist-elbow,index-wrist
        cosine = (a*b).sum(1)/(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1))
        require(cosine.min()>np.cos(np.deg2rad(50.)),name+' extreme wrist angle')
    if offer:
        require(obj[hold,2]>.5 and meta['contact']>=meta['hold'],'Purse handoff missing')
    if name=='show_purse':
        require(0.<meta['catch']<meta['hold'],'Purse catch missing')
        catch = round(count*meta['catch']/meta['seconds'])
        drop = obj[catch,1]-obj[catch:hold,1].min()
        require(drop>(.026 if actor.key=='maria' else .006),'No visible response to the weight')
    against = article(prop)
    lower = against.bounds[:,0].min(0)-.011
    upper = against.bounds[:,1].max(0)+.011
    support = hands.j[:,0]==actor.nodes['hand_r']
    left = np.array([actor.doc['nodes'][i]['name'].endswith('_l') for i in hands.j[:,0]])
    worst = 0.
    sample = set(np.rint(np.linspace(0,count,9)).astype(int))|{hold}
    if name=='show_purse':
        sample.add(catch)
    for frame in range(count+1) if full else sorted(sample):
        t = frame/count
        skin = hands.relative(xyz,rot,frame)
        nearest = cKDTree(skin[left]).query(skin[~left])[0].min()
        require(nearest>.007,f'{name} fingers collide at frame {frame}')
        selected = np.all((skin>lower)&(skin<upper),axis=1)
        require(selected.any(),'Hands missing from '+name)
        gaps = np.full(len(skin),np.inf)
        gaps[selected] = against.gaps(skin[selected])
        require(gaps.min()>-.0035,f'{name} hand intersects {prop} at frame {frame}')
        if not offer or t<.12 or t>.96:
            for label in ('index_03_l','thumb_03_l'):
                gap = gaps[hands.tips[label]].min()
                require(gap<.0035,f'{name} {label} misses {prop} at frame {frame}')
                worst = max(worst,abs(gap))
        if offer or (not coin and (t<.065 or frame>=catch)):
            # A fingertip brushing the side is not a seated base. Sample
            # only the palm directly under the central part of the purse.
            below = support & (np.linalg.norm(skin[:,[0,2]],axis=1)<.026) & (skin[:,1]<-.047)
            gap = gaps[below].min(initial=np.inf)
            require(gap<.0035,f'{name} support palm misses {prop} at frame {frame}')
            worst = max(worst,abs(gap))
    return worst
