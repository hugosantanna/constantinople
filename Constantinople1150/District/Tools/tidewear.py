"""Separate material recipes for exposed harbour masonry and timber.

No changes to historic surfaces elsewhere in the district. The movement
of salt through the stone and the pattern of biological growth are artistic.
"""
from math import pi, cos, sin
import numpy as np
import cv2
from finishes import surfaces, scanned, clone, finish, TEXTURES, writeimage, noise, Piece
from mason import Frame
from shore_plan import SEA

COLONIES='TidalGrowth01'
STONE=('Blocks','Rubble','Limestone','PaleBrick','OldBrick','Cream','Bedrock',
       'PaleFlags','PaleRock','RedBrick','Mortar','MossFace','LichenFace','SeaCut','SeaAsh')
TIMBER=('Wood','Cedar','OldDoor','Panel')
DECK=('Setts','Flags','Steps','Shady')


def colonies():
    # A tile spanning a little more than two metres. Cluster spores around
    # moisture runnels, giving a dark centre and a lighter sporulating rim.
    path=TEXTURES/(COLONIES+'.png')
    if path.exists():return
    n=2048
    rng=np.random.default_rng(115007)
    def field(k):return noise(n,k,rng)
    def sat(x):return np.clip(x,0.,1.)
    rain=field(8)*.47+field(16)*.32+field(64)*.16
    for a,b,s in ((32,4,.32),(128,8,.23),(256,32,.184)):
        g=rng.standard_normal((b,a),dtype='f')
        x=n//a;y=n//b
        rain+=s*cv2.resize(np.pad(g,1,'wrap'),(n+2*x,n+2*y),interpolation=cv2.INTER_CUBIC)[y:y+n,x:x+n]
    growth=.48*field(4)+.37*field(16)+.21*field(64)+.154*field(128)+.095*field(512)
    colony=np.zeros((n,n),'u1')
    fine=rng.standard_normal((n,n),dtype='f')
    for y,x in rng.integers(0,n,(11400,2)):
        if rain[y,x]+.5*growth[y,x]<-.062:continue
        r=2+rng.random()**3*19.
        for i in range(11):
            a=i*2.394
            u=round(x+r*cos(a)*rng.uniform(.3,2.1))%n
            v=round(y+r*sin(a)*rng.uniform(.3,2.1))%n
            radius=max(1,round(r*rng.uniform(.046,.477)))
            strength=int(rng.integers(83,256))
            cv2.circle(colony,(u,v),radius,strength,-1,cv2.LINE_AA)
            if radius>3:cv2.circle(colony,(u,v),radius-2,strength*2//3,-1,cv2.LINE_AA)
    mould=cv2.GaussianBlur(colony,(3,3),.69).astype('f')/255.
    # R stores coarse drainage, G is a dense bloom pattern, B is the fine
    # spotting. Preserve seams even if a cluster straddles the repeat.
    spots=sat(mould*.83+.187*field(256)+.163*field(512)+.061*fine+.203)
    moss=sat(.47+growth*.43+rain*.137+.176*spots+.06*fine)
    writeimage(path,255.*np.stack([sat(.46+rain*.391),moss,spots],axis=-1))


def finishes():
    colonies()
    # A single dressed face should read as one block, without tiny
    # masonry joints printed across it. Keep the cracks in this scan.
    scanned('SeaCut','marble_rock_02',(2.387,2.387),neutral=(177,.778),
            tint=0xfff3db,rough=.933)
    clone('SeaAsh','SeaCut',0xd7cebb,rough=.979)
    scanned('MossFace','mossy_rock',(3.,3.),rough=.833)
    scanned('LichenFace','lichen_rock',(2.,2.),rough=.871)
    for group,keys in [('Oak',TIMBER),('Wall',STONE),('Way',DECK)]:
        for k in keys:
            if k not in surfaces or not surfaces[k].get('normalMap'):continue
            surface=dict(surfaces[k],patina=group,growth=COLONIES)
            surfaces['Tide'+k]=surface
    # Very small plants, dark-green water weeds, shell and dried deposits.
    for name,colour,rough in [('Clinging',0x43512c,.806),('MossTip',0x7d813d,.849),
            ('Bladder',0x373d18,.253),('ShellLip',0xbcb194,.623),('ShellFoot',0x493f35,.638)]:
        finish(name,colour,rough,both=name in ('Clinging','MossTip','Bladder'))


class Exposed(Piece):
    """Only these meshes receive the specialised wet / salt shader."""
    def slot(self,material):
        k='Tide'+material
        return super().slot(k if k in surfaces else material)


def exposed_pair(name,*pose):
    f=Frame(Exposed(name),*pose)
    return f,f.sub(mesh=Piece(name+'Collision','Proxy'))


def mats():
    # Individual leaves and splayed tufts break the masonry silhouette
    # at close viewing distance. They are shared at all wet joints.
    for j in range(4):
        f=Frame(Piece('MossClump'+str(j),df=False,cast=False))
        rng=f.rng
        for i in range(137):
            x,y=rng.uniform(-.154,.154),rng.uniform(-.052,.052)
            h=rng.uniform(.014,.081)*(1.-abs(x)*3.14)
            a=i*2.397
            mid=(x+.024*cos(a),y+.014*sin(a),h*.53)
            top=(x+.047*cos(a),y+.026*sin(a),h)
            r=rng.uniform(.004,.012)
            dx,dy=r*sin(a),r*cos(a)
            m='MossTip' if rng.random()<.28 else 'Clinging'
            f.face(m,[(x,y,-.008),(mid[0]-dx,mid[1]+dy,mid[2]),top,
                      (mid[0]+dx,mid[1]-dy,mid[2])],rng.uniform(.433,.979))
        f.mesh.save(False)
    # Encrusting groups on the vertical face of larger blocks.
    for j in range(3):
        f=Frame(Piece('ShellBed'+str(j),df=False))
        for i in range(32):
            a=i*2.398
            u=i/32.
            x=cos(a)*.231*u
            z=sin(a)*.128*u
            r=f.rng.uniform(.009,.037)
            d=f.rng.uniform(.017,.047)
            f.rod('ShellFoot',(x,-.008,z),(x,d,z),r,n=7,end=.71,c=.704)
            f.rod('ShellLip',(x,d-.01,z),(x,d+.003,z),r*.724,n=7,end=.677,
                  c=f.rng.uniform(.417,.833))
        f.mesh.save(False)


def joint(p,x,y,z,count,a=0.):
    f=p.sub(x,y,z,a)
    for j in range(count):
        f.instance('MossClump'+str(j%4),.179*j,f.rng.uniform(-.036,.024),
                   -.003,f.rng.uniform(-19.,19.),f.rng.uniform(.681,1.314),limit=27.)


def weed(p,x,y,z,a=0.):
    f=p.sub(x,y,z,a)
    # Strips tumble down a damp stone edge. Offset and hue differ between
    # individual blades. Only the lower tips reach the moving water.
    for j in range(9):
        length=f.rng.uniform(.111,.398)
        at=f.rng.uniform(-.131,.127)
        def leaf(t,side):
            return (at+.022*sin(10*t+j*.89)+side*.009*(1.-t*.971),
                    .008+.046*t+.019*sin(11*t+j),-t*length)
        for i in range(5):
            f.face('Bladder',[leaf(i/5,-1),leaf(i/5,1),
                   leaf((i+1)/5,1),leaf((i+1)/5,-1)],.599+.058*j)


def channel():
    # Submerged gravel receives refraction instead of sky showing up below
    # a two-dimensional beach cut. Grade down into deep open water.
    from shore_plan import shore
    rng=np.random.default_rng(115362)
    v,u=np.mgrid[12.:137.:.5,-88.:88.1:.5]
    x,y=shore(u,v)
    depth=1.167+.061*(v-21.)+.00088*(v-31.)**2
    depth+=np.maximum(abs(u)-48.,0.)*.098+np.maximum(v-69.,0.)*.138
    depth+=.049*np.sin(1.441*v+.671*u)+.103*np.sin(.341*v-.599*u)
    z=SEA-depth+rng.uniform(-.042,.042,u.shape)
    # Shoot the bed deeper at the submerged edges.
    z-=np.maximum(0.,24.-v)*.421
    xy=np.stack([x,y],axis=-1)
    pos=np.dstack([xy,z]).reshape(-1,3)
    a,b=np.gradient(z,.5,.5)
    from shore_plan import CA,SA
    normals=np.dstack([-b*CA+a*SA,-b*SA-a*CA,np.ones_like(a)]).reshape(-1,3)
    normals/=np.linalg.norm(normals,axis=1,keepdims=True)
    tint=rng.uniform(.29,.531,len(pos))
    colors=np.column_stack([tint*.749,tint,tint*.864,np.ones_like(tint)])
    n=u.shape[1]
    j=np.arange(u.size).reshape(u.shape)[:-1,:-1].ravel()
    faces=np.vstack([j[:,None]+np.array([0,1,n]),j[:,None]+np.array([n,1,n+1])])
    p=Piece('PebbleBed','Solid',df=False,cast=False,nanite=False)
    p.raw('Gravel',pos,normals,pos[:,:2]/2.61,faces,(colors*255.).astype('u1'))
    p.save()


def skerries():
    from shore_plan import GATE,YAW
    channel()
    p=Frame(Exposed('TideStones'),*GATE,SEA,YAW)
    rocks=[]
    rng=p.rng
    def stone(u,v,z,w,d,h,key):
        f=p.sub(u,v,z,rng.uniform(-24.,27.))
        n=11+key%4
        phase=rng.uniform(0.,pi)
        twist=rng.uniform(-.211,.221)
        rings=[]
        for k,(rise,scale) in enumerate(((-.669,.579),(-.152,1.),(.246,.93),(.493,.712),(.65,.399))):
            ring=[]
            for j in range(n):
                t=2*pi*j/n+twist*k*.161
                r=scale*(1.+.12*cos(3*t+phase)+.043*sin(7*t+phase)+rng.uniform(-.047,.047))
                x=w*r*cos(t)
                y=d*r*sin(t)
                ring.append((x,y,h*(rise+.088*cos(t+phase)+rng.uniform(-.057,.057))+.077*x))
            rings.append(ring)
        m='MossFace' if key%4 else 'LichenFace'
        shade=rng.uniform(.571,.927)
        for k,(lo,hi) in enumerate(zip(rings,rings[1:])):
            for i in range(n):
                j=(i+1)%n
                pts=(lo[i],lo[j],hi[j],hi[i])
                f.face(m,pts[:3],shade*(.7+.091*k))
                f.face(m,(pts[0],pts[2],pts[3]),shade*(.69+.089*k))
        top=rings[-1]
        for j in range(n):
            f.face(m,[top[j],top[(j+1)%n],(0.,0.,h*.691)],shade)
        if z+.67*h>-.081:rocks.append((u,v,min(w,d)*.75))
    for side in (-1,1):
        # Broken shore flanking the access, including the cut ends of
        # the two retaining walls. Leave the moored boats clear.
        for j in range(137):
            u=side*rng.uniform(32.4 if side<0 else 34.31,52.45)
            v=rng.uniform(16.64,40.57)+.28*(abs(u)-41.)
            w=rng.uniform(.362,2.134)
            z=1.3-.109*(v-16.)+.033*(abs(u)-42.)+rng.uniform(-.316,.246)
            stone(u,v,z,w,w*rng.uniform(.61,1.26),w*.671,j)
        p.mesh.flush()
    from foreshore import naturalise
    naturalise(stone,rocks)
    p.mesh.flush()
    for j in range(146):
        u=rng.uniform(-31.,33.)
        v=rng.uniform(29.55,37.)
        w=rng.uniform(.136,.731)
        stone(u,v,-1.479-rng.uniform(.017,.082)*(v-29.),w,w*.718,w*.899,j)
    p.mesh.save()
    return rocks
