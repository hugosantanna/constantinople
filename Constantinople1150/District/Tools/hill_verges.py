"""Low broken kerbs, gravel and little tufts where the new lanes meet soil.

No collision, landscape edits or movement changes. The height of each
stone comes from all four contact points on the street survey.
"""
import numpy as np
import shapely as shp
from shapely.ops import orient
import stonework as sw
from district_land import ground_z


def courses(plan,rng):
    # Oriented loops have the street on the left, including at inner courts.
    segments=[]
    for poly in shp.get_parts(plan):
        p=orient(poly)
        for ring in (p.exterior,*p.interiors):
            line=np.array(ring.coords)
            step=np.diff(line,axis=0)
            for a,d in zip(line,step):
                length=np.linalg.norm(d)
                if length<.21:
                    continue
                unit=d/length
                n=max(1,int(round(length/.446)))
                sizes=rng.uniform(.68,1.38,n)
                sizes*=length/sizes.sum()
                for mid,w in zip(sizes.cumsum()-sizes*.5,sizes):
                    segments.append((*list(a+unit*mid),*unit,w))
    return np.asarray(segments)


def rubble(mesh,mat,rng,centres,directions,length,width,lift):
    count=len(length)
    if not count:return
    # Chamfered top and four field-dressed sides, sunk to just under grade.
    a=np.asarray([[-1.,-1.],[1.,-1.],[1.,1.],[-1.,1.]])
    corners=.5*np.stack([length,width],axis=1)[:,None,:]*a[None,:,:]
    corners*=rng.uniform(.907,1.056,corners.shape)
    def rotate(coords):
        x,y=np.moveaxis(coords,-1,0)
        dx,dy=directions.T
        return centres[:,None,:]+np.stack([x*dx[:,None]-y*dy[:,None],
                                           x*dy[:,None]+y*dx[:,None]],axis=2)
    base=rotate(corners)
    cap=rotate(corners*np.asarray([.933,.814]))
    level=ground_z(base[:,:,0],base[:,:,1])
    top=level+lift[:,None]
    crown=ground_z(cap[:,:,0],cap[:,:,1])+lift[:,None]+rng.uniform(.005,.014,(count,4))
    quads=[]
    def xyz(xy,z):
        return np.concatenate((xy,z[:,:,None]),axis=2)
    bottom=xyz(base,level-.034)
    lip=xyz(base,top)
    face=xyz(cap,crown)
    for low,high in ((bottom,lip),(lip,face)):
        for j in range(4):
            k=(j+1)%4
            quads.append(np.stack([low[:,j],low[:,k],high[:,k],high[:,j]],axis=1))
    quads.append(face)
    vertices=np.stack(quads,axis=1).reshape(-1,4,3)
    pos=vertices.reshape(-1,3)
    ns=np.cross(vertices[:,1]-vertices[:,0],vertices[:,3]-vertices[:,0])
    ns/=np.maximum(np.linalg.norm(ns,axis=1,keepdims=True),1e-8)
    axis=np.abs(ns).argmax(axis=1)
    u,v=sw.matfactors(mat)
    s,t,z=pos.T
    flat=np.repeat(axis,4)
    uv=np.column_stack([np.where(flat==0,t,s)/u,np.where(flat==2,t,-z)/v])
    idx=np.arange(len(pos)).reshape(-1,4)
    faces=idx[:,[0,1,2,0,2,3]].reshape(-1,3)
    tint=rng.uniform(.45,.88,(count,1,1))*np.array([.975,.965,.929])
    colours=np.full((len(pos),4),255,dtype='u1')
    colours[:,:3]=(tint*255).astype('u1')[:,0].repeat(36,axis=0)
    mesh.raw(mat,pos,np.repeat(ns,4,axis=0),uv,faces,colours)


def edge(plan):
    rng=np.random.default_rng(10831150)
    records=courses(plan,rng)
    xy,t,span=np.split(records,[2,4],axis=1)
    span=span.ravel()
    n=len(xy)
    normal=np.column_stack([-t[:,1],t[:,0]])
    p=sw.Piece('FH_KerbStones',cast=False,df=False)
    x,y=xy.T
    loss=.29+.19*np.sin(.78*x+.49*y)+.14*np.cos(.23*x-.84*y)
    keep=(rng.random(n)>loss)&(span>.151)
    w=rng.uniform(.119,.181,n)
    lip=xy+normal*rng.uniform(.054,.086,(n,1))
    rubble(p,'Bedrock',rng,lip[keep],t[keep],span[keep]-.029,w[keep],
           rng.uniform(.018,.049,keep.sum()))
    # A few chips and pebbles catch the light in the missing lengths.
    chip=(~keep)|(rng.random(n)<.18)
    places=np.repeat(lip[chip],3,axis=0)+rng.normal(0.,.163,(3*chip.sum(),2))
    count=len(places)
    a=rng.uniform(-np.pi,np.pi,count)
    width=rng.uniform(.028,.085,count)
    rubble(p,'GrovePaleStone',rng,places,np.column_stack([np.cos(a),np.sin(a)]),
           width*rng.uniform(1.,1.7,count),width,rng.uniform(.012,.035,count))
    p.save()
    # Reuse the bending herbage mesh in small groups set back from the kerb.
    mask=(rng.random(n)<.26+.13*np.cos(x*.6-y*.91))
    plants=xy[mask]-normal[mask]*rng.uniform(.19,1.12,(mask.sum(),1))
    inside=plan.buffer(.145,quad_segs=2)
    shp.prepare(inside)
    plants=plants[~shp.contains_xy(inside,*plants.T)]
    z=ground_z(*plants.T)
    for (x,y),h in zip(plants,z):
        sw.place('GroveGrass',(float(x),float(y),float(h-.018)),rng.uniform(-180.,180.),
                 float(rng.uniform(.28,.79)),limit=40.)
    return dict(stones=int(keep.sum()),chips=count,vergeTufts=len(plants))
