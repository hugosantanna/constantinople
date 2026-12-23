"""Visible land, housing and water beyond the First Hill walking limit.

The original survey controls the shoreline and every building position.
No new colliders, paths, lights or resident routines beyond the playable cut.
The close edge keeps the real triangulation and the two original UV sets.
"""
from math import cos, radians, sin, hypot, ceil
import json

import numpy as np

import stonework as sw
from campaign_mesh import SEA_RIM, cut, load, planes
from hill_finish import hillside
from marmara_site import cutback
from mason import Frame
from shore_plan import SEA, coast
from strait import SPAN


PLANES=tuple(planes())
LAND=('Peninsula','Slopes','Sykai')
LANES=('QuarterLanes','QuarterSteps')
PREFIX='FH_Distance'
# The old city includes a later Galata Tower for the comparison map.
# The 1150 skyline instead carries the fortified harbour and settlement.
MARKS=('Kastellion','Landmark_Goths','Landmark_Sergios',
       'Landmark_Constantine','Landmark_Taurus','Landmark_Valens',
       'Landmark_Pantokrator','Landmark_Apostles','Landmark_Marcian','Landmark_Arcadius')


def outside(x,y):
    """Maximum outward distance to a supporting line of the convex rim."""
    distance = -np.inf
    for a,b,c in PLANES:
        distance=np.maximum(distance,-a*x-b*y-c)
    return distance


def compact(v,f):
    keep=np.zeros(len(v),bool)
    keep[f[:,:3]]=True
    f[:,:3]=(np.cumsum(keep,dtype='i')-1)[f[:,:3]]
    return v[keep],f


def exterior(v,f):
    """Take the geometric complement of cut(), sharing its exact edge rules.

    Reject whole faces cheaply. Split only straddling faces at the boundaries.
    At each cut retain the outside and clip the remainder by the next plane.
    In particular, a triangle near a polygon corner is emitted only once.
    """
    x,y=v['pos'][:,:2].astype('d').T
    interior=np.ones(len(f),'?')
    beyond=np.zeros(len(f),'?')
    for a,b,c in PLANES:
        d=a*x+b*y+c
        side=(d>=-.00004)[f[:,:3]]
        interior &= side.all(axis=1)
        beyond |= ~side.any(axis=1)
    yield compact(v,f[beyond])
    v,f=compact(v,f[~(beyond|interior)])
    for a,b,c in PLANES:
        if not len(f):
            break
        dist=a*v['pos'][:,0].astype('d')+b*v['pos'][:,1].astype('d')+c
        if dist.min()>=-.00004:
            continue
        yield cut(v,f,boundaries=[(-a,-b,0.,-c)])
        v,f=cut(v,f,boundaries=[(a,b,0.,c)])


def simplify(v,f):
    """Cluster distant grid samples while keeping each sheet's shared seams."""
    x,y,z=v['pos'].T
    d=outside(x,y)
    # Keep vertices on both sides of the rim, along the survey joins, and
    # around the closest beaches where a small vertical error moves the tide.
    fixed=(d<242.)|(x==72.)|(y==-306.)|((d<410.)&(abs(z-SEA)<2.6))
    selected=np.flatnonzero(~fixed)
    if not len(selected):
        return v,f
    scale=np.select([d<436.,d<915.,d<1620.,d<2800.],[12,18,30,48],80)
    scale=np.where((abs(z-SEA)<2.6)&(d<2310.),np.minimum(scale,14),scale)
    # Snap to an existing sample. Keep the colour, gradient and surface
    # coordinates together and leave the coast's original jitter intact.
    k=scale[selected]
    key=(k*4096+np.floor(x[selected]/k).astype('i'))*4096+np.floor(y[selected]/k).astype('i')
    _,first,inv=np.unique(key,return_index=True,return_inverse=True)
    ids=np.arange(len(v),dtype='i')
    ids[selected]=selected[first][inv.ravel()]
    f[:,:3]=ids[f[:,:3]]
    a,b,c=f[:,:3].T
    f=f[(a!=b)&(a!=c)&(b!=c)]
    v,f=compact(v,f)
    # Preserve the water-facing orientation at transitions between scales.
    a,b,c=(v['pos'][f[:,i],:2] for i in range(3))
    u,w=b-a,c-a
    area=u[:,0]*w[:,1]-u[:,1]*w[:,0]
    flip=area>0.
    f[flip,:3]=f[flip,:3][:,::-1]
    return compact(v,f[abs(area)>.0001])


def distant_margin(points):
    """Lose the far survey's squared ends inside the last kilometre of haze.

    The survey stops 4.9 to 9.3 km from the city. Across that outer band
    alone, taper the silhouette below water before the last triangles end.
    No settlement or visible monument is re-graded here.
    """
    x,y,z=points['pos'].T
    edge=np.minimum(np.minimum(x+4918.,9316.-x),np.minimum(y+5778.,6248.-y))
    margin=1130.+169.*np.sin((x-y)*.0029)+115.*np.sin((x+y)*.0067)
    f=np.clip((edge-148.)/margin,0.,1.)
    z-=np.maximum(z-SEA+3.,0.)*(1.-f*f*(3.-2.*f))


def surface(name,meta):
    v,f=load(sw.ART/'Scene'/(name+'.regia'))
    if name in LANES:
        # Carry the actual road pavement past the edge of every street.
        # Avoid long free-standing segments where the hill becomes coarse.
        x,y=v['pos'][:,:2].T
        extent=194.+23.*np.sin(x*.045+y*.031)+14.*np.cos((x-y)*.036)
        v,f=compact(v,f[np.all((outside(x,y)<extent)[f[:,:3]],axis=1)])
    m=sw.Piece(PREFIX+name,cast=False,df=False)
    for j,(points,triangles) in enumerate(exterior(v,f)):
        if not len(triangles):
            continue
        if name in LAND:
            if j==0:
                points,triangles=simplify(points,triangles)
            distant_margin(points)
            if name!='Sykai':
                cutback(points)
        ids=triangles[:,3]
        slots=np.empty(len(meta['materials']),'i')
        for slot in np.unique(ids):
            slots[slot]=m.slot(hillside(name,meta['materials'][slot]))
        triangles[:,3]=slots[ids]
        triangles[:,:3]+=m.vertices
        m.vertices+=len(points)
        m.batches.append((points,triangles))
    if m.vertices:
        m.save()
        return sw.mesh_records[m.name]['triangles']
    return 0


def water():
    """Continue the *same* water material and coastal UV coordinates to 26 km.

    The inner rectangle shares the edge of the three dense water pieces.
    Outer vertices form a circle inside the moving atmosphere's 30 km dome.
    """
    inner=[]
    for start,end in zip(SEA_RIM,SEA_RIM[1:]+SEA_RIM[:1]):
        n=ceil(hypot(end[0]-start[0],end[1]-start[1])/80.)
        inner.extend(np.linspace(start,end,n,endpoint=False))
    n=len(inner)
    near=np.array(inner)
    far=near*26000./np.linalg.norm(near,axis=1,keepdims=True)
    # Several rings keep texture interpolation stable at the distant shore.
    xy=np.vstack([near+(far-near)*t for t in (0.,.04,.14,.36,.64,1.)])
    a=np.arange(5*n,dtype='i')
    b=(a//n)*n+(a+1)%n
    faces=np.vstack((np.column_stack((a,a+n,b)),np.column_stack((b,a+n,b+n))))
    positions=np.column_stack((xy,np.full(len(xy),SEA)))
    u,v=coast(*xy.T)
    colours=np.full((len(xy),4),255,'u1')
    colours[:,3]=0
    p=sw.Piece(PREFIX+'Sea',df=False,cast=False,nanite=False)
    p.raw('Marmara',positions,np.tile([0.,0.,1.],(len(xy),1)),xy/8.,faces,colours,
          np.column_stack((.5+u/SPAN,v/SPAN)))
    p.save()
    return len(faces)


def roof(p,w,d,eaves,ridge,tile,gable=False):
    x,y=.5*w,.5*d
    r=x if gable else max(.24,x-.79*y)
    a,b=(-r,0,ridge),(r,0,ridge)
    corners=[(-x,-y,eaves),(x,-y,eaves),(x,y,eaves),(-x,y,eaves)]
    for j,top in enumerate(((b,a),(b,),(a,b),(a,))):
        p.face(tile,[corners[j],corners[(j+1)%4],*top],.84)


def house(key,levels,tone,near,gable):
    """A courtyard silhouette. The dimensions are rescaled to its real parcel."""
    from quarters_palette import PROSPECTS
    p=Frame(sw.Piece(key,cast=near==2,df=False))
    plaster,tile=PROSPECTS[tone]
    h=3.12*levels
    p.box(plaster,0,0,-6.8,9.,7.,h+6.8,c=.79,omit=(4,5))
    roof(p,9.78,7.72,h,h+1.53,tile,gable)
    if near:
        p.slab('Wood',0,0,h+.011,9.764,7.716,.196,c=.54,omit=(5,))
        if near==2:
            p.box('Rubble',0,0,-3.,9.06,7.06,3.69,c=.733,omit=(4,))
            p.box('OldDoor',-2.34,3.52,.09,1.27,.13,2.136,c=.67)
            p.box('Wood',-2.34,3.54,2.222,1.67,.3,.186,c=.483)
            for x in (-4.49,4.49):
                for y in (-3.49,3.49):
                    p.box('Wood',x,y,.66,.158,.158,h-.78,c=.62,omit=(4,5))
        for side in range(4):
            f=p.sub(a=90*side).sub(y=4.516 if side%2 else 3.516)
            for j in range(levels):
                if j and near==2:
                    f.box('Wood',0,0,j*3.12,7.112 if side%2 else 9.116,.145,.186,c=.544)
                for i in ((-1,0,1) if near==2 else (-1,1)):
                    if side==0 and j==0 and i<0:
                        continue
                    x=i*(2.12 if side%2 else 2.64)
                    z=j*3.12+1.12
                    f.face('Dark',[(x-.43,.041,z),(x-.43,.041,z+1.03),
                                   (x+.43,.041,z+1.03),(x+.43,.041,z)],.57)
                    if near==2 and (side+j+tone)%3:
                        for sign in (-1,1):
                            a=x+sign*.679
                            f.face('Shutter',[(a-.208,.053,z),(a-.208,.053,z+1.063),
                                              (a+.208,.053,z+1.063),(a+.208,.053,z)],.773)
                        f.box('Wood',x,.072,z-.109,1.13,.236,.122,c=.531,omit=(2,4))
        if tone%3==0:
            p.box('PaleBrick',2.14,1.55,h,.76,.72,2.79,c=.796)
    p.mesh.save(False)


def trees(key,k):
    p=Frame(sw.Piece(key,cast=False,df=False))
    if k>=2:
        # On the far side of the strait a crown covers only a few pixels.
        # Merge the lower foliage into the bank and break up the outline
        # with a taller tree behind the neighbouring eaves.
        for j,(x,y,w,h) in enumerate(((0.,0.,4.56,6.41),(4.71,-2.11,3.89,5.31),
                                    (-4.56,1.49,2.13 if k==2 else 3.68,9.79 if k==2 else 7.43))):
            p.lathe('GreenSpray',x,y,0.,[(-4.,.69*w),(.41*h,w),(h,.18*w)],n=5,
                    c=.584+.127*j,warp=.14,a=47.*j)
        p.mesh.save(False)
        return
    p.drum('Stem',0,0,-3.,.38,6.,5,c=.69)
    profile=([(0.,.57),(.8,1.21),(4.3,.914),(7.45,.07)] if k==0 else
             [(0.,1.04),(.9,2.831),(2.51,2.71),(4.688,.54)])
    p.lathe('GreenSpray',0.,0.,1.11,profile,n=6,c=.58 if k==0 else .78,warp=.09)
    p.mesh.save(False)


def fit(x,y,yaw,rx,ry):
    """Keep the entire silhouette beyond the walking area."""
    c,s=cos(radians(yaw)),sin(radians(yaw))
    return max(-x*a-y*b-t-abs(c*a+s*b)*rx-abs(c*b-s*a)*ry for a,b,t in PLANES)>.24


def neighbourhoods(actors):
    """Place only the source survey's buildings, courts and orchard anchors.

    The middle distance keeps irregular streets, parcel heights and eaves.
    Beyond the opposite ridge a gradual density reduction avoids a straight
    terminal row. There are no scripts, lamp actors or shadow maps out there.
    """
    rng=np.random.default_rng(3531150)
    report=dict(close=0,middle=0,city=0,opposite=0,trees=0)
    active=set()

    def plant(x,y,z,a,size,k):
        key=PREFIX+'Tree'+str(k)
        if key not in active:
            trees(key,k)
            active.add(key)
        sw.place(key,(x,y,z),a,size,limit=3660. if k>=2 else 2380.)
        report['trees']+=1

    def home(x,y,z,a,width,depth,height,levels,tone,gable,near):
        # Mix the same simple roof prototypes through each band. The
        # projected eaves height and scale still come from the actual lot.
        if not near:
            levels=2
        tone=(tone%(5 if near else 6))*2+int(gable)
        key=f'{PREFIX}Roof{int(near)}{levels}{tone:02d}{int(gable)}'
        if key not in active:
            house(key,levels,tone,near,gable)
            active.add(key)
        scale=(width/9.78,depth/7.72,height/(3.12*levels))
        sw.place(key,(x,y,z),a,scale,limit=2180. if near else 3660.)

    lots=json.loads((sw.OUT/'Quarters.json').read_bytes())['lots']
    xy=np.asarray([lot['pose'][:2] for lot in lots])
    for lot,d in zip(lots,outside(*xy.T)):
        if d<=0. or d>2930. or (d>1550. and rng.uniform(1550.,2930.)<d):
            continue
        x,y,z,a,sx,sy,_=lot['pose']
        levels=lot['levels']
        if not levels:
            if d<1590. and fit(x,y,a,3.5,3.5):
                plant(x,y,z,a,.89+.23*rng.random(),int(rng.random()>.41))
            continue
        p0,p1,p2,_=lot['eaves']
        w=hypot(p0[0]-p1[0],p0[1]-p1[1])
        depth=hypot(p1[0]-p2[0],p1[1]-p2[1])
        if d<19. and not fit(x,y,a,w*.51,depth*.51):
            continue
        # Scatter the three levels across adjoining blocks. Never leave
        # a continuous featureless belt parallel to the playable limit.
        seed=lot['seed']
        near=2 if d<57.+seed%31 else (1 if d<254.+(seed//31)%127 else 0)
        tone=seed%30
        home(x,y,z,a,w,depth,p0[2]-z,levels,tone,lot['roof']=='gable',near)
        report[('city','middle','close')[near]]+=1
    del lots
    for key,x,y,z,a,sx,sy,sz,*_ in actors:
        if key.startswith('Prospect') and key[8:].isdigit():
            if not 400.<outside(x,y)<3600.:
                continue
            i=int(key[8:])
            w=9.611+sin(5*i)*2.
            d=7.181+(i%4)*.627
            if x>1500.:
                # The original panorama enlarged these across the Bosporus
                # by 10–79 percent. At native scale the sparse hamlets sit
                # much lower against the bank. Cluster trees along the same
                # contour as the parcel, keeping the open shore free.
                sx=.73+.21*sx
                sy=.73+.21*sy
                sz=.72+.18*sz
                if z>SEA+4.4:
                    side=1. if sin(.144*y+.017*x)>0. else -1.
                    size=.87+.18*sin(.075*x-.129*y)
                    plant(x+4.1,y+side*9.12,z-.96,a,size,2+i%2)
                    if i%3==1:
                        plant(x+7.86,y-side*8.64,z-1.12,31.-a,.81*size,3)
            home(x,y,z,a,(w+.854)*sx,(d+.854)*sy,(3.711+2.644*(i%3))*sz,
                 1+i%3,i,False,False)
            report['opposite']+=1
        elif key.startswith('DistantTree') and key[11:].isdigit():
            if not 400.<outside(x,y)<2350.:
                continue
            plant(x,y,z,a,sx,int(key[-1])%2)
        elif key in ('YardSetCypress','YardSetFig'):
            if 0.<outside(x,y)<315. and fit(x,y,a,3.5,3.5):
                plant(x,y,z,a,(sx,sy,sz),int(key=='YardSetFig'))
    return report


def stronghold(row):
    # The platform, curtain and two unequal watches use the fort builder's
    # own dimensions. Omit all moving machinery on the comparison shoreline.
    from galata_site import WIDTH, DEPTH, LIP
    _,x,y,z,a,*_=row
    p=Frame(sw.Piece(PREFIX+'Kastellion',cast=False,df=False))
    p.box('TideRubble',0,0,-4.,WIDTH,DEPTH,4.+LIP+3.5,c=.83)
    p.box('OldBrick',0,0,LIP+3.5,WIDTH,DEPTH,6.21,c=.842)
    for j in range(4):
        t=p.sub(a=90.*j)
        u,v=(WIDTH,DEPTH) if j%2==0 else (DEPTH,WIDTH)
        for h in (5.1,8.71,10.69):
            t.box('PaleBrick',0,v/2,h,u,.19,.327,c=.77)
        n=round(u/2.56)
        for i in range(n):
            t.box('Rubble',(.5+i)*u/n-u/2,(v-1.38)*.5,10.83,1.16,1.38,1.15,c=.77)
    for x0,y0,w,d,h in ((-9.55,17.31,12.428,14.961,19.733),(14.74,-19.61,9.928,10.27,15.638)):
        t=p.sub(x0,y0)
        t.box('Rubble',0,0,10.72,w,d,h-10.72,c=.848)
        t.box('Limestone',0,0,h-.563,w+.48,d+.48,.61,c=.85)
        if x0>0:
            roof(t,w+.72,d+.72,h,h+2.01,'BurntTiles')
        else:
            t.drum('Cedar',4.5,4.31,h,.116,5.19,6)
    p.mesh.save(at=(x,y,z),yaw=a)


def landmarks(actors,meshes):
    kept=[]
    for row in actors:
        key=row[0]
        if key=='Kastellion':
            stronghold(row)
        elif key in MARKS:
            # Keep recognisable profiles in their measured or inferred
            # positions. The actors are scenic even in the original city.
            meta=meshes[key]
            assert not meta['collision'] and not meta['proxy']
            v,f=load(sw.ART/'Scene'/(key+'.regia'))
            m=sw.Piece(PREFIX+key.removeprefix('Landmark_'),cast=False,df=False)
            for mat in meta['materials']:
                m.slot(mat)
            m.vertices=len(v)
            m.batches=[(v,f)]
            m.save(at=row[1:4],yaw=row[4])
        else:
            continue
        assert row[5:8]==[1.,1.,1.]
        kept.append(key)
    assert sorted(kept)==sorted(MARKS)
    return kept


def build(world):
    full=json.loads((sw.ART/'Scene'/'world.json').read_bytes())
    start=len(sw.chunks)
    ground={key:surface(key,full['meshes'][key]) for key in LAND+LANES}
    ground['sea']=water()
    sites=landmarks(full['actors'],full['meshes'])
    buildings=neighbourhoods(full['actors'])
    added=sw.chunks[start:]
    names={row[0] for row in added}
    assert all(row[-2] and not row[-1] for row in added)
    assert not names&world['meshes'].keys()
    for key in names:
        meta=sw.mesh_records[key]
        assert key.startswith(PREFIX) and not meta['collision'] and not meta['proxy']
        assert set(meta['materials'])<=world['materials'].keys()
    return dict(terrain=ground,scenic=buildings,landmarks=sites,models=len(names),
                placements=len(added),triangles=sum(sw.mesh_records[k]['triangles'] for k in names))
