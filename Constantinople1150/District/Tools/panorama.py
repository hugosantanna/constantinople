"""What is visible from the eastern terrace.
Use only the relief grids and coastline points of the earlier aerial study.
All scenic buildings, gardens and vessels here are independent game assets.
"""
from eastern import *
from finishes import clone,noise,norm,writeimage
BUILD=ROOT.parent/'City'/'Build'
SEA=-34.20
def tide():
    if not (TEXTURES/'WaveRelief_N.png').exists():
        n=1024
        rng=np.random.default_rng(189)
        y,x=np.mgrid[:n,:n].astype('f')/n*tau
        h=noise(n,16,rng)*.109
        # Two sets of waves cross a low-slope base. Integer wave numbers
        # make the derived normal continuous at each repeat.
        for i in range(76):
            j=i%4
            k=rng.integers(12,162)
            v=rng.integers(-14,14)
            p=2.946*(rng.random()+.113)/(k**1.143)
            h+=p*np.sin((x*k+y*v if j else x*v+y*k)+rng.random()*tau)
        writeimage(TEXTURES/'WaveRelief_N.png',norm(h,2.56))
    finish('Marmara',0x22566c,.234,.148,(61.311,29.448),normalMap='WaveRelief_N',waves=True)
    p=Frame(Piece('Propontis',cast=False,df=False,nanite=False))
    # The grid keeps enough precision for glints and near shore intersections.
    n=71
    for j in range(n):
        for k in range(n//2):
            u=287.+k*384.;v=(j-n*.5)*384.
            p.face('Marmara',[(u,v,SEA),(u+384,v,SEA),(u+384,v+384,SEA),(u,v+384,SEA)],.93)
    p.mesh.save()
def altitude_sampler():
    near=np.load(BUILD/'relief.npy')
    horizon=np.load(BUILD/'horizon.npy')
    ca,sa=angled(33.5)
    def interp(a,x,y):
        w=a.shape[0]-1
        x=np.clip(x,0.,w-.001);y=np.clip(y,0.,w-.001)
        i=x.astype(np.int32);j=y.astype(np.int32)
        fx=x-i;fy=y-j
        return (a[j,i]*(1-fx)+a[j,i+1]*fx)*(1-fy)+(a[j+1,i]*(1-fx)+a[j+1,i+1]*fx)*fy
    def altitude(x,y):
        u=x*ca-y*sa
        v=x*sa+y*ca
        z=interp(near,(u+6144)/8,(v+4672)/8)
        h=interp(horizon,(u+12288)/32,(v+11840)/32)
        l=np.clip(np.maximum((u-1741)/296,(v-3151)/349),0.,1.)
        g=(z*(1-l)+h*l+SEA)
        # Ease away from built surfaces and allow a water channel on
        # the eastern edge. No giant ground plane under the high walk.
        return np.where(x<160.,np.minimum(-.388,g),g)
    return altitude
def panorama_land(alt):
    finish('Upland',0xb2a882,.816)
    clone('Pasture','Dust',0x7c834d)
    clone('ClayLoam','Dust',0xc2ac77)
    rng=np.random.default_rng(779)
    p=Frame(Piece('Slopes',df=False,cast=False))
    # Tensor-product ground patch with a close grid at the terrace edge
    # and much longer intervals on the opposite shore.
    xs=np.concatenate([np.arange(72,611,4.),np.arange(614,2100,18.),np.arange(2100,9344,44.)])
    ys=np.concatenate([np.arange(-5778,-1474,52.),np.arange(-1468,-440,12.),np.arange(-438,455,6.),np.arange(462,1473,12.),np.arange(1478,6263,53.)])
    X,Y=np.meshgrid(xs,ys)
    Z=alt(X,Y)
    Z+=np.clip((X-524.)/2500.,0.,1.)*rng.uniform(-1.3,1.3,Z.shape)
    N=Z.size
    V=np.column_stack([q.ravel() for q in [X,Y,Z]])
    idx=np.arange(N).reshape(Z.shape)[:-1,:-1].ravel()
    F=np.vstack([idx[:,None]+np.array([0,1,len(xs)]),idx[:,None]+np.array([len(xs),1,len(xs)+1])])
    F=F[np.max(V[F,2],axis=1)>SEA-1.1]
    uv=V[:,:2]/4.127
    dv,du=np.gradient(Z,ys,xs)
    normal=np.dstack([-du,-dv,np.ones(Z.shape)]).reshape(-1,3)
    normal/=np.linalg.norm(normal,axis=1)[:,None]
    var=np.clip((V[:,2]-SEA-3.)/8.,0.,1.)
    low=np.array([.885,.804,.698])
    high=np.array([.381,.512,.346])
    col=high+(low-high)*(1-var[:,None])
    col*=rng.uniform(.644,1.12,(N,1))
    t=np.column_stack([np.clip(col*255,0,255),np.full(N,255)]).astype('u1')
    far=np.mean(V[F,0],axis=1)>535.
    p.mesh.raw('Upland',V,normal,uv,F[far],t)
    close=~far
    c=t.copy()
    c[:,:3]=np.clip(1.24*c[:,:3]+53.,0.,255.)
    p.mesh.raw('Pasture',V,normal,uv,F[close],c)
    p.mesh.save()
def horizon_houses():
    # Low-detail versions for the slopes below and the far side of the
    # strait. Patterns are irregular in height, finish, and use of wood.
    for k in range(12):
        p=Frame(Piece('Prospect'+str(k),df=False))
        rng=p.rng
        d=7.181+(k%4)*.627;w=9.611+sin(5*k)*2.
        h=3.711+2.644*(k%3)
        body=['HoneyLime','Battered','OldBrick','Ivory','Rubble','PaleBrick','Milk'][k%7]
        p.box('Rubble',0,0,-3.188,w,d,6.118,c=rng.uniform(.654,.884))
        if h>3.9:p.box(body,0,0,2.879,w+.241,d+.391,h-2.847,c=rng.uniform(.714,.871))
        if h<=3.9:p.box(body,0,0,2.837,w+.121,d+.157,h-2.81,c=.797)
        for j in range(4):
            u,v=(w,d) if j%2==0 else (d,w)
            a=p.sub(a=j*90).sub(y=.5*v)
            a.box('Wood',0,.031,2.849,u+.341,.449,.247,c=.534)
            for m in range(k%3+1):
                for t in range(3):
                    if (t+j+k+m)%5==0:continue
                    x=u*.277*(t-1)
                    a.box('Char',x,.198,m*2.717+1.342,.912,.111,1.214,c=.451)
                    if m>0:a.box('Wood',x,.25,m*2.717+1.261,1.011,.221,.137,c=.717)
        hipped_roof(p,w,d,h,.427,.336,.457,'Tiles' if k%3 else 'TileShade',0)
        if k%4==1:p.box('OldBrick',w*.24,-d*.265,h,1.214,.721,2.899,c=.811)
        p.mesh.save(False)
    for k in range(5):ridge_tree(k)
def ridge_tree(k):
    p=Frame(Piece('DistantTree'+str(k),df=False))
    rng=p.rng
    dark=k<2
    H=[9.1,10.31,5.57,6.66,4.961][k]
    R=[1.17,1.26,2.74,2.31,2.24][k]
    M='GreenSpray' if dark else 'Garden_tree_small_02_leaves'
    def trunk(t):return (.17*sin(t*4.61),.21*sin(t*4.627+k),H*t)
    for j in range(5):
        p.rod('Stem',trunk(j/5-.153 if not j else j/5),trunk((j+1)/5),.197-.034*j,n=7,c=.627,end=.721)
    def spray(origin,tip,sz,normal,tone):
        n=unit(plus(normal,(.283*rng.uniform(-1,1),.263*rng.uniform(-1,1),.177*rng.uniform(-1,1))))
        b=times(unit(cross(tip,n)),sz)
        f=unit(cross(b,tip))
        args=[(0,-1),(0,1),(1,1),(1,-1)]
        uv=[(.132+s*.101,.447-u*.416) for u,s in args] if dark else [(.248+s*.232,.551-u*.515) for u,s in args]
        pts=[plus(origin,plus(times(b,s),times(tip,u))) for u,s in args]
        p.face(M,pts,[shade(tone*(.641+.358*u)) for u,s in args],uv,normal=[unit(plus(times(n,.729),plus(times(tip,.354),times(b,s*.861)))) for u,s in args])
    n=108 if dark else 35
    for i in range(n):
        t=i/n;z=.17+t*.798 if dark else .316+.613*t
        theta=i*2.399+rng.uniform(-.35,.35)
        r=R*(1.-t**(2.42 if dark else 3.18))**.672*rng.uniform(.573,1.057)
        a=trunk(z);b=plus(a,circle(0,0,r,theta,rng.uniform(.14,.623) if dark else rng.uniform(.22,1.68)))
        p.rod('Stem',a,b,.029 if dark else .085,n=5,c=.831,end=.217)
        for j in range(4 if dark else 8):
            f=blend(a,b,(j+.741)/(4 if dark else 8))
            ang=theta+rng.uniform(-1.832,1.832)
            h=rng.uniform(.396,.787) if dark else rng.uniform(-.61,.74)
            d=plus(f,circle(0,0,(.181 if dark else .801)*rng.random(),ang,h))
            if not dark:p.rod('Stem',f,d,.027,n=4,c=.721,end=.241)
            for l in range(5 if dark else 10):
                v=ang+l*2.36
                u=blend(f,d,.123+.82*rng.random())
                radius=(.113 if dark else .411)*rng.uniform(.621,1.37)
                point=circle(0,0,radius,v,rng.uniform(.291,.918) if dark else rng.uniform(-.416,.661))
                nf=unit((cos(v),sin(v),rng.uniform(-.461,.853)))
                spray(u,point,rng.uniform(.152,.278) if dark else rng.uniform(.214,.386),nf,rng.uniform(.719,1.096))
        if i%12==0:p.mesh.flush()
    p.mesh.save(False)
def district_clumps(alt):
    p=Frame(Piece('ShoreStructures',df=False))
    rng=p.rng
    def block(x,y,z,kind=1,w=32,d=13):
        h=4.6+kind*3.1
        a=p.sub(x,y,z,rng.uniform(-16,16))
        a.box('PaleBrick' if kind==1 else 'OldBrick',0,0,-4.84,w,d,h+4.891,c=.822)
        for j in range(2):
            f=a.sub(a=j*180).sub(y=.5*d)
            for k in range(1+kind):
                n=round(w/4.28)
                for i in range(n):
                    u=(i+.5-.5*n)*w/n
                    f.box('Glass',u,.04,1.14+k*3.31,1.934,.083,1.718,c=.47)
                    f.arch('Limestone',u,.071,2.843+k*3.31,.957,.227,.316,n=7)
                f.box('MarbleCut',0,.0,.812+k*3.31,w+.341,.516,.319,c=.793)
        hipped_roof(a,w,d,h,.443,.378,.476,'Tiles',0)
        if kind>1:
            a.drum('RedBrick',w*.144,0,h+.117,d*.381,3.463,n=14,c=.793)
            a.drum('Limestone',w*.144,0,h+3.262,d*.383,.546,n=14,c=.831)
            b=a.sub(w*.144,0)
            top=roundroof(b,d*.398,0,h+3.711,top=.641,n=18,ribs=False)
            cross_finial(b,0,0,top,1.442)
    # A low orchard beneath the terrace offers a long window over the roofs.
    lower_garden(alt)
    # Staggered, stepped parcels. Distant scenes use the simple roof meshes.
    for i in range(27):
        x=107+i*13.431
        for j in range(35):
            y=(j-16.5)*14.878 + rng.uniform(-1.77,1.77)+sin(i*.317)*11.
            xx=x+4.214*sin(j*.467)+rng.uniform(-2.,2.)
            z=float(alt(xx,y))
            if z-SEA<1.57:continue
            if (x<210 and y>66) or (x<245 and y<-101):
                if i%5==3 and j%3==1:
                    block(xx,y,z,1 if rng.random()>.234 else 2,rng.uniform(24,42),rng.uniform(9.771,17.407))
                if i%5 in [0,4]:p.instance('DistantTree'+str((i+j)%5),xx,y,z,i*71+j*41,rng.uniform(.931,1.421))
                continue
            chance=rng.random()
            if i<3:
                if chance<.261:continue
                idx=rng.randrange(4)*3+(1 if abs(y)>24 and chance<.786 else 0)
            else:idx=rng.randrange(12)
            if chance<.682:
                if i<2 and abs(y)<94:
                    house(p,[0,1,3,5,7,8,9,11][idx%8],xx-2.351,y,z-.049,90.+rng.uniform(-6,9),k=rng.uniform(.783,.956),stage=True)
                else:
                    p.instance('Prospect'+str(idx),xx,y,z,rng.uniform(-14,8)+90*(j%2),rng.uniform(.867,1.225))
            if chance>.385:
                p.instance('DistantTree'+str(rng.randrange(5)),xx+5.16,y+5.681,z-.416,rng.uniform(-180.,180.),rng.uniform(.772,1.295))
        p.mesh.flush()
    for x,y,k in [(241,-51,1),(275,-141,2),(191,84,2),(354,27,1),(336,114,2)]:
        block(x,y,float(alt(x,y)),k,30,16)
    # City wall follows the first study's approximate tower coordinates.
    shore=[(389.12,-486.62),(432.69,-364.53),(439.48,-324.29),(445.78,-288.73),(500.94,-139.83),(508.71,-68.21),(478.4,45.74),(418.8,289.41),(381.41,472.7)]
    for A,B in zip(shore,shore[1:]):
        span=dist(A,B)
        angle=degrees(atan2(B[1]-A[1],B[0]-A[0]))
        n=max(1,round(span/58.))
        for j in range(n):
            x,y=blend(A,B,j/n)
            a=p.sub(x,y,SEA,angle)
            a.box('OldBrick',0,0,-1.823,8.611,8.661,17.427,c=.79)
            a.box('Limestone',0,0,14.441,8.768,8.841,.476,c=.86)
            hipped_roof(a,8.983,8.97,15.611,.127,.429,.49,'TileShade')
            a.box('Rubble',span/n*.5,0,-2.01,span/n,2.899,13.313,c=.767)
            for k in range(round(span/n/2.62)):
                a.box('OldBrick',k*2.62,.441,11.268,1.501,1.718,1.338,c=.867)
    # Coastal settlements across the strait.
    for i in range(450):
        x=rng.uniform(2310.,5704.)
        y=rng.uniform(-3400.,899.)
        z=float(alt(x,y))
        if 2.493<z-SEA<42.651:
            p.instance('Prospect'+str(rng.randrange(12)),x,y,z,rng.uniform(-45,45),rng.uniform(1.1,1.793))
    p.mesh.save()


def coaster():
    p=Frame(Piece('Lateen',df=False))
    # Small round-bellied, double-ended merchant hull. Sail ruled between
    # the sloping lateen yard and an aft sheet with a slight hollow.
    pts=[];n=22
    for j in range(n+1):
        t=j*pi/n
        pts.append((-8.193*cos(t),2.646*sin(t)**1.33,2.526-1.196*sin(t)**.91))
    for j in range(n):
        a,b=pts[j],pts[j+1]
        p.face('Panel',[(a[0],a[1],a[2]),(a[0],-a[1],a[2]),(b[0],-b[1],b[2]),(b[0],b[1],b[2])],.723)
        for side in [-1,1]:
            def h(t,u):return (t[0],t[1]*side*(1.-u*.17),t[2]-u*3.08)
            q=[h(a,0),h(a,1),h(b,1),h(b,0)]
            p.face('OldDoor',q if side<0 else q[::-1],.543)
            p.rod('PaleBrick',plus(h(a,0),(0,0,-.347)),plus(h(b,0),(0,0,-.347)),.121,n=5)
    p.rod('Char',(-.17,0,.07),(-1.13,0,13.247),.162,n=6,end=.72)
    u=(-7.393,.166,3.781);v=(4.623,.166,18.689);w=(7.081,.152,2.667)
    p.rod('Cedar',u,v,.142,n=7)
    for t in [-1,1]:
        p.rod('Char',(-1.048,0,12.267),(3.821,1.657*t,1.64),.047,n=6)
        p.rod('Char',w,(5.132,1.641*t,1.621),.047,n=6)
    def patch(i,j):
        s=i/13;t=j/8
        return plus(blend(blend(u,v,s),w,t),(0,2.486*sin(t*pi)*max(.0,1.-s*s),0))
    for i in range(13):
        for j in range(8):
            pts=[patch(i,j),patch(i+1,j),patch(i+1,j+1),patch(i,j+1)]
            if j==7:pts.pop()
            p.face('Flax' if i!=1 else 'Ochre',pts,c=.834)
            if not surfaces['Flax'].get('both'):p.face('Flax' if i!=1 else 'Ochre',pts[::-1],c=.732)
    p.mesh.save(False)
    for i,(x,y,deg,s) in enumerate([(713.,-248.,78,1.287),(1027.,-696.,-123,1.272),(894.,-168.,134,.933),(812.,41.,-104,1.17),(1193.,-514.,-87,1.623),(1327.,362.,118,1.447),(667.,389.,84,1.131),(1678.,239.,-72,1.31),(2211.,-217.,-133,1.368),(589.,-59.,58,1.185)]):
        place('Lateen',(x,y,SEA),deg,s)
def panorama():
    alt=altitude_sampler()
    tide();panorama_land(alt);horizon_houses();district_clumps(alt);coaster()
    inspection('Horizon',[
        stop('Lift',69.871,-7.891,6.431,8,76,2.479),
        stop('Asia',76.606,-.113,6.612,-3,-25,1.744),
        stop('Water',76.39,-2.133,6.612,-4,3,1.465),
        stop('Marmara',76.122,4.378,6.612,-2,38,1.267),
        stop('Top',73.636,-5.48,6.612,16,177,1.512),
        stop('Steps',69.859,-3.822,6.612,-19,-93,1.376),
        stop('Return',69.871,18.714,1.751,3,90,1.417),
        stop('Night',75.416,1.214,6.612,-2,-18,3.619,True,True)])


def lower_garden(alt):
    # Smaller, unvisited terraces beyond the playable parapet. Tiled
    # shelters, citrus-height foliage, and walls seen immediately below it.
    p=Frame(Piece('EastOrchards',df=True))
    rng=p.rng
    p.slab('Shady',89.449,1.291,-.218,25.841,134.734,1.514,c=.557)
    for j in [-1,1]:
        a=p.sub(0,0,0)
        y=9.717*j
        for k in range(4):
            xx=79.984+k*5.937
            f=a.sub(xx,y,-.226)
            w,d=4.032,11.23
            f.slab('Dust',0,0,.213,w,d,.568,.019,c=.673)
            for s in [-1,1]:
                f.box('Bedrock',s*.5*w,0,-.171,.231,d+.233,.541,.024,c=.748,chip=.84)
                f.box('Bedrock',0,s*d*.5,-.171,w,.237,.541,.024,c=.782,chip=1.04)
            for t in range(3):
                label=['Fig','Orchard','Shade','Pillar','Fig'][(k+t+j)%5]
                if label=='Pillar' and t==1:label='Shade'
                tree(f,label,rng.uniform(-.533,.621),-3.811+3.81*t,.169,t*124+k*19+j*77,
                    rng.uniform(.616,.776) if label=='Pillar' else rng.uniform(.894,1.238))
            naturalised(f,rng,w,d,.168,.797)
        for k in range(3):
            v=(23.687+16.32*k)*j
            house(p,[6,12,10][k if j>0 else 2-k],88.163,v,-.23,90.+rng.random()*5.,width=11.112,depth=8.743,k=.91,stage=True)
            for i in range(4):
                tree(p,['Orchard','Spire','Shade','Pillar'][i],81.181+rng.uniform(-1.162,2.536),v+(i-1.5)*3.761,-.206,i*59+j*128,1.283+i*.061)
            for i in range(4):
                p.instance('DistantTree'+str(rng.randrange(5)),99.116,v-7.+3.913*i,-.377,i*157,rng.uniform(.831,1.426))
        p.box('OldBrick',89.72,16.751*j,-.463,24.052,.584,2.811,.031,c=.776)
        hipped_roof(p.sub(89.72,16.751*j),24.487,.907,2.311,.169,.412,.464,'Tiles')
        roots(p,92.814,16.153*j,16.414,.376,-.214,16)
    p.box('Rubble',102.541,0,-2.043,.823,133.71,3.998,.016,c=.761)
    p.box('Bedrock',102.552,0,1.916,1.088,134.12,.256,.021,c=.872)
    for i in range(19):
        p.box('PaleBrick',102.529,(i-9)*7.347,-.413,1.133,.624,2.758,.016,c=.851)
        p.box('MarbleCut',102.529,(i-9)*7.347,2.282,1.299,.748,.163,.018,c=.812)
    # Cross lane and covered well centred on the lookout.
    for i in range(19):
        x=77.76+i*1.319
        p.slab('Steps',x,0,-.196,1.308,5.317,.217,.011,c=.628,chip=.917,offset=True)
    p.drum('Rubble',97.983,0,-.217,1.814,.343,n=18,b=.031)
    p.drum('Limestone',97.983,0,.119,1.325,.662,n=16,b=.024)
    p.drum('Water',97.983,0,.778,1.184,.034,n=16)
    p.ring('MarbleCut',97.983,0,.803,1.261,.135,18,7)
    for i in range(4):
        x=97.983+1.412*(-1)**i;y=1.412*(-1)**(i//2)
        from yard import use
        use(p,None,x,y,-.206,'Post'+str(i),.863)
    hipped_roof(p.sub(97.983,0),3.431,3.426,2.844,.424,.442,.456,'TileShade',1)
    for sign in [-1,1]:
        a=p.sub(0,0,0,90.)
        house_line(a,-.546,-91.86,63.981 if sign>0 else -125.426,125.426 if sign>0 else -63.981,[6,3,8,2,4,5,11],55+sign,.816,outline=True)
    p.mesh.save()
