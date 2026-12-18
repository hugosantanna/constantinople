"""Wear and the soft furnishings of the shops. Added after heavy tools.
All floor pieces use a walkable stone base. Clusters stay near a bench,
so a visitor's shadow still reads against the worn lane on the way in.
"""
from workshops import *
from finishes import noise,norm,basis
from transfer import writeimage

def loom_mat(index):
    # Alternating warp and weft, shaped by a different dye per loom.
    n=1024; rng=np.random.default_rng(120821+index)
    name='Flatweave'+str(index)
    if not (TEXTURES/(name+'_C.png')).exists():
        palette=[
            [(100,47,36),(198,151,86),(61,75,80),(189,196,172)],
            [(66,80,69),(106,52,37),(224,164,84),(184,169,128)],
            [(128,61,43),(65,48,56),(214,165,96),(183,122,78)],
            [(72,54,65),(166,89,39),(187,173,132),(89,126,127)],
            [(123,95,61),(111,62,42),(166,129,85),(149,110,73)]][index]
        v,u=np.mgrid[0:n,0:n].astype('f')/n
        U=u+.0013*noise(n,8,rng)+.0007*noise(n,32,rng)
        V=v+.002*noise(n,8,rng)+.0002*noise(n,32,rng)
        d=np.minimum.reduce([U,1-U,V,1.-V])
        pat=np.zeros((n,n),'u1')
        mask1=abs((U*11.+.5)%1.-.5)
        mask2=abs((V*11.+.5)%1.-.5)
        v0=np.where(abs(U-.5)>abs(V-.5),mask2,mask1)
        pat[(d>.021)&(d<.113)]=1
        pat[(d>.033)&(d<.102)]=2
        pat[(d>.042)&(d<.093)&(v0*1.14+abs(d-.067)*12<.418)]=3
        pat[(d>.04)&(d<.094)&(v0+abs(d-.068)*15<.231)]=0
        h=abs((U*4.)%1.-.5)+abs((V*4)%1.-.5)
        if index<4:
            for m,t in [(.479,1),(.451,0),(.386,2),(.363,1),(.332,0),(.237,1),(.132,2),(.093,3)]:
                pat[(d>.13)&(h<m)]=t
            a=np.abs((U*4.+.25)%1.-.5);b=np.abs((V*4.+.25)%1.-.5)
            pat[(d>.13)&(np.maximum(a,b)<.037)]=3
        else:
            pat[(d>.128)&(V%.098<.021)]=2
        xx=u*n;yy=v*n;warp=np.sin(xx*1.611+.21*np.sin(yy*.39))
        weft=np.sin(yy*.848+.31*np.sin(xx*.817))
        bumps=warp*.29+weft*.53+.32*warp*weft
        rough=basis(n,rng)
        im=np.array(palette,'f')[pat]*(.941+.132*bumps+.073*rough+.075*rng.normal(size=(n,n)))[:,:,None]
        writeimage(TEXTURES/(name+'_C.png'),im)
        if index==0:writeimage(TEXTURES/'RagWarp_N.png',norm(bumps+.13*rough,.531))
    finish(name,0xffffff,.883,.0,colorMap=name+'_C',normalMap='RagWarp_N')
    # Geometry at the margins. A little curling of individual corner
    # threads keeps the binding from appearing to be painted on the stone.
    p=Frame(Piece('Weave'+str(index),df=False))
    width=1.741;depth=2.764
    nx,ny=28,39
    def point(x,y):
        u=x/nx;v=y/ny
        lip=(abs(2*u-1)**9+abs(2*v-1)**15)
        return ((u-.5)*width+.018*sin(13*v), (v-.5)*depth+.011*sin(8*u+2*v),.009+.0022*sin(19*u+13*v)+lip*(.004+.004*sin(24*u+39*v)))
    for i in range(nx):
        for j in range(ny):
            inds=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            p.face(name,[point(x,y) for x,y in inds],.972,uv=[(x/nx,y/ny) for x,y in inds])
    for end in [0,ny]:
        s=-1. if not end else 1.
        for i in range(116):
            a=point(nx*i/116,end)
            b=plus(a,(p.rng.uniform(-.011,.009),p.rng.uniform(.037,.11)*s,-a[2]+.006))
            p.rod('Flax' if index<4 else 'Basket',a,b,.0048,c=p.rng.uniform(.571,.961),n=5,end=.571)
        for i in range(nx):p.rod('Rope',point(i,end),point(i+1,end),.006,n=6)
    for x in [0,nx]:
        for j in range(ny):p.rod('Rope',point(x,j),point(x,j+1),.0051,n=5)
    p.mesh.save(False)


def patchwork():
    # Interrupted chalk, smoke and dry earth. These are material masks on a
    # thin mesh following the walls and paving, without transparent blending.
    for i,name in enumerate(['Spatter','PlasterPatch','ShoeDust','Shroud']):
        n=512;rng=np.random.default_rng(1872+i)
        path=TEXTURES/(name+'_C.png')
        if not path.exists():
            v,u=np.mgrid[0:n,0:n].astype('f')*2./n-1.
            f=basis(n,rng)*.194
            f+=(.5-u*u-v*v)*.44
            if i==0:
                alpha=np.zeros((n,n),'u1')
                for j in range(232):
                    x,y=rng.normal(size=2)*.327
                    r=2+int(rng.exponential(6.))
                    cv2.circle(alpha,(int(n*(x+1)*.5),int(n*(y+1)*.5)),r,255,-1,cv2.LINE_AA)
                a=np.abs(np.sqrt((u+.14)**2+v*v)-.382)
                alpha[(a<.026)&(f>-.05)]=255
                alpha[f<-.03]=0
            else:
                alpha=255*(f>(.027 if i in [1,3] else .134))
            alpha[(u*u+v*v)>.952]=0
            b=(179. if i==1 else 146.)+f*41+rng.normal(size=(n,n))*17
            img=np.dstack((b,b*.949,b*.872,alpha))
            writeimage(path,img)
        finish(name,0xffffff,.93,.0,colorMap=name+'_C',normalMap='Lime_N',cutout=True)
    for key,base,tint in [
        ('ClayHole','PlasterPatch',0xb9a07c),('SootTrack','Shroud',0x625141),
        ('FallenLime','ShoeDust',0xd5c6b4),('LoomDust','ShoeDust',0xa68a69),
        ('DyerBlue','Spatter',0x3e476f),('DyerRed','Spatter',0x893123),
        ('OreWash','Spatter',0x716557),('SlipWash','Spatter',0xb36331)]:
        clone(key,base,tint)
def mark(f,mat,x,y,z,w,d,angle=0.,color=.867,wall=False):
    t=f.sub(x,y,z,0. if wall else angle)
    corners=[(-1,-1),(1,-1),(1,1),(-1,1)]
    if wall:
        pts=[]
        for i,j in corners:
            u,v=rot(i*.5*w,-j*.5*d,angle)
            pts.append((u,0.,v))
    else:pts=[(i*.5*w,j*.5*d,0.) for i,j in corners]
    t.face(mat,pts,color,uv=[(.5+i*.5,.5+j*.5) for i,j in corners])
def scatter(f,w,d,i,kind):
    from avenue import lamp_point
    rng=f.rng
    lx,ly,lz=lamp_point(i,w,d)
    for s in [-1,1]:
        u=f.sub(s*(w*.5-.386),-d*.44,0.,90.*s)
        for j in range(rng.randrange(1,4)):
            x=rng.uniform(-.348,.318)*d
            mark(u,rng.choice(['ClayHole','PlasterPatch','FallenLime']),x,.015+j*.0017,
                rng.uniform(1.263,2.479),rng.uniform(.233,.741),rng.uniform(.129,.471),
                rng.uniform(-131,136),rng.uniform(.647,.893),True)
        if abs(lx-s*.5*w)<1.948:
            # The iron hook and wall closest to the lamp give a likely
            # origin to the streak. Keep other walls largely clean.
            x=(ly+d*.44)*s
            mark(u,'SootTrack',x,.019,2.886,rng.uniform(.211,.67),.835,rng.uniform(-21.,19.),.913,True)
            mark(u,'ClayHole',x-.06,.016,3.122,.831,.412,-29.,.671,True)
    for j in range(rng.randrange(5,12)):
        x=rng.uniform(-w*.361,w*.365)
        y=rng.uniform(-d*.862,-d*.157)
        mark(f,'LoomDust' if j%5 else 'FallenLime',x,y,.0017+.00016*j,rng.uniform(.312,1.071),rng.uniform(.163,.449),rng.uniform(0,180),.631+.312*rng.random())
    for j in range(rng.randrange(1,4)):
        x=rng.choice([-1,1])*(w*.5-rng.uniform(.633,.982))
        mark(f,'SootTrack' if j%2 else 'ShoeDust',x,-d*rng.uniform(.224,.798),.003+.0006*j,.687,rng.uniform(1.,1.95),rng.uniform(-18.,23.),.786)
    if kind in ('skeins','ceramics','silversmith','druggist','tavern'):
        for j in range(rng.randint(4,12)):
            u=-w*.5+rng.uniform(1.093,2.527)
            v=-d*.51+rng.uniform(-1.61,1.62)
            color={'silversmith':'OreWash','druggist':'LoomDust','skeins':'LoomDust','ceramics':'FallenLime','tavern':'SootTrack'}[kind]
            mark(f,color,u,v,.0024+.00021*j,rng.uniform(.1,.533),rng.uniform(.113,.615),rng.uniform(-180,180),.651+.271*rng.random())
    for j in range(rng.randrange(9,18)):
        u=rng.choice([-1,1])*rng.uniform(w*.5-1.183,w*.5-.536)
        v=rng.uniform(-d+.661,-.573)
        f.box('Wood' if j%5 else 'ClayLoam',u,v,.002,.009,rng.uniform(.024,.082),.007,b=.001,c=rng.uniform(.531,.83),grain=2)
def offcuts(f,g,w,d,i,kind):
    rng=f.rng
    if kind in ('cloth','skeins'):
        for j in range(11):
            x=rng.uniform(-w*.5+1.919,-1.196)
            y=-d*.619+rng.uniform(-1.014,.914)
            cut=f.sub(x,y,.011+j*.0009,rng.uniform(-82,26))
            mat=['Mulberry','Saffron','Indigo','Ivy','Turquoise'][j%5]
            if j%3:
                cut.slab(mat,0,0,.008,rng.uniform(.119,.301),.052,.009,.003,c=.66)
            else:
                for n in range(19):
                    def cur(k):return (.065*cos(.263*k),.021*sin(.427*k)+.206*sin(.263*k),.009+.008*sin(.991*k))
                    cut.rod(mat,cur(n),cur(n+1),.004,n=5)
        f.instance('ReedBasket',-w*.5+1.66,-d*.227,.003,173.,1.024,43.)
        for j in range(6):f.instance('Thread'+str(j%4),-w*.5+1.66+.133*cos(j),-d*.227+.133*sin(j),.164,j*31.,1.11,33.)
        g.drum('Collision',-w*.5+1.66,-d*.227,-.04,.239,.402,9)
    if kind=='potter':
        for j in range(18):
            t=f.sub(-w*.5+2.67+rng.uniform(-.41,.531),-d*.558+rng.uniform(-.461,.641),.002,rng.uniform(0,360))
            t.lathe(['Amphora','Pottery','HoneyDip'][j%3],0,0,.0,[(0,.052),(.008,.081),(.015,.083),(.016,.072),(.006,.046)],6,caps=False,a=0.,span=rng.uniform(27.,79.),c=.77)
    if kind=='druggist':
        for j in range(31):
            t=f.sub(-w*.5+rng.uniform(.84,1.849),-d*.516+rng.uniform(-1.553,1.691),.003+j*.0002,rng.uniform(0.,180.))
            t.floorpoly('Olive' if j%3 else 'Grain',[(0.,-.011),(.044,-.018),(.091,.003),(.043,.014)],.004,.003,.751)
    if kind in ('tavern','grocer'):
        for j in range(22):
            t=f.sub(-w*.5+rng.uniform(.61,2.107),-d*.562+rng.uniform(-1.723,1.68),.003+j*.00016,rng.uniform(0.,180.))
            t.rod('Basket',(-.055,-.021,.01),(.047,.017,0.),.003,n=5)
        for j in range(7):
            x=-w*.5+rng.uniform(.941,2.107);y=-d*.493+rng.uniform(-1.436,1.316)
            f.round(['Grain','Apples','Olive'][j%3],x,y,.008,.027,.053,9,c=.648)


def saddle(p,q,x,y,angle,tone=0,plain=False):
    # Turned three-legged working stool, X across the seat.
    a,b=inset(p,q,x,y,.0,angle)
    for i in range(3):
        t=a.sub(a=120*i)
        t.rod('Cedar',(.211,0.,.015),(.124,.0,.426),.033,n=8,end=.734)
        t.rod('Pine',(.182,0.,.122),(-.091,.156,.124),.016,n=7)
        t.drum('Iron',.206,0.,.024,.033,.031,n=9)
    a.drum('Pine',.0,.0,.394,.236,.067,29,c=.814,b=.009)
    a.ring('Cedar',0.,0.,.416,.233,.008,n=25,sides=5)
    if not plain:
        m=['Indigo','Cinnabar','Ivy','Walnut'][tone%4]
        a.lathe(m,0.,0.,.46,[(0,.214),(.011,.221),(.037,.222),(.063,.18),(.071,.119),(.069,.047),(.066,.002)],28,c=.845,warp=.023)
        a.ring('Rope',0.,0.,.489,.219,.003,n=29,sides=6)
    b.drum('Collision',.0,.0,-.061,.217,.532,n=9)
def clay_tools(a,b,w,d,i):
    f=a.sub(-w*.5+.524,-d*.525,.0,-90)
    # Slips in a painter's rack and flanged wood battens across the wall.
    f.box('Cedar',0,.017,1.624,3.023,.27,.069,.007,c=.783,grain=1)
    for s in [-1,1]:
        f.beam('Wood',(s*1.371,-.071,1.273),(s*1.371,.146,1.661),.073,.074)
        f.box('Wood',s*1.377,-.051,1.273,.063,.069,.362,.006,c=.848,grain=3)
    for j in range(8):
        t=f.sub(-1.212+.349*j,.036,1.693,29*j)
        t.instance('Pitcher' if j%3 else 'Bowl',k=f.rng.uniform(.741,.947),limit=36.)
    for x in [-.774,0.,.774]:
        f.drum('Pine',x,.069,2.013,.06,.066,13)
        hoop(f,'Cedar',(x,.076,2.24),.231,.011,24)
        for j in range(12):
            t=tau*j/12
            f.rod('Rope',(x+.193*cos(t),.076,2.24+.193*sin(t)),(x+.242*cos(t),.076,2.24+.242*sin(t)),.005,n=5)
        f.rod('Bronze',(x,-.144,2.474),(x,.147,2.474),.014,n=8)
    t=stallbench(a,b,-w*.5+2.763,-d+2.114,-7 if i==3 else 17,1.291,.777,.556)
    t.instance('Tub',-.34,-.006,.0,-18.,.873,38.)
    t.drum('ClayLoam',-.34,-.005,.263,.199,.029,22,c=.852)
    for k in range(4):
        t.rod('Wood',(-.41,-.09,.211),(-.412+.057*k,.086,.564+.036*k),.007,n=7)
        t.rod('Bark',(-.412+.057*k,.086,.549+.036*k),(-.412+.056*k,.105,.617+.036*k),.011,n=6,end=.416)
    t.instance('DishBird',.363,.03,.001,7,1.,35.)
    t.instance('DishWhorl',.177,-.144,.001,3.,.678,31.)
    t.rod('Bone',(.12,.238,.009),(.421,.255,.008),.008,n=9)
    for j in range(3):a.instance('PlankBox',w*.5-.901,-d+1.727,.486*j,3*j,1.,51.)
    b.box('Collision',w*.5-.901,-d+1.727,-.047,.723,.594,1.498)
def markethouse(a,b,w,d,i,kind):
    # Constrain the centre lane from the doorway through to the rear wall.
    if kind in ('silversmith','druggist'):
        f=a.sub(-w*.5+.492,-d*.56,0.,-90.)
        f.box('Cedar',0.,.034,2.076,3.089,.238,.083,.007,c=.822,grain=1)
        for s in [-1,1]:
            f.box('Wood',s*1.361,-.046,1.92,.067,.086,.527,.009,c=.72)
            f.beam('Wood',(s*1.361,-.049,1.837),(s*1.361,.178,2.074),.058,.062)
        if kind=='silversmith':
            a.instance('Weave'+str(i%4),-.824,-d*.481,.007,6.*(-1 if i==1 else 1),1.054,45.)
            for j in range(7):
                f.instance('Goblet'+str(j%2) if j%3 else 'Jug',(j-3)*.368,.054,2.159,j*61.,.924,27.)
            # Raw sheet, wire, a stack of locked storage and a seat.
            u=stallbench(a,b,w*.5-2.098,-d*.664,17,1.52,.94,.579)
            u.instance('PlankBox',.341,.0,.001,-7.,.961,45.)
            for j in range(7):
                u.ring('BronzeScales' if j%3 else 'IronTools',-.362+sin(j)*.014,.121,.013+.023*j,.187,.011,n=26,sides=7)
                u.sub(-.327,-.233,.003+j*.008,4*j).box('SilverScales',0,0,0,.369,.141,.004,.001,c=.823)
            saddle(a,b,-w*.5+1.957,-d*.532,-11.,i)
            saddle(a,b,w*.5-2.271,-d*.435,37.,i,True)
        else:
            a.instance('Weave4',-w*.5+1.992,-d*.537,.0,4.,(.71,1.16,1.),45.)
            saddle(a,b,w*.5-2.321,-d*.658,31.,i)
            for j in range(10):
                # Drying stock tucked behind the hanging bundles.
                f.instance('Unguent'+str((j+i)%4) if j%3 else 'Bowl',.283*(j-4.5),.021,2.16,j*63.,.87,32.)
            f=a.sub(w*.5-.537,-d*.48,0.,90.)
            f.box('Pine',0,.021,1.774,3.119,.294,.059,.009,c=.816,grain=1)
            for k in range(9):
                f.instance('Unguent'+str(k%4) if k%4 else 'Flask',.296*(k-4),0.,1.833,9.*k,1.,32.)
            for j in range(2):a.instance('ReedBasket' if j else 'Storage',-w*.5+1.081,-d+1.17+.652*j,.002,73*j,.989,47.)
            b.box('Collision',-w*.5+1.081,-d+1.512,-.04,.688,1.213,.892)
    if kind=='cashier':
        saddle(a,b,-w*.5+1.862,-d*.592,-10.,3)
        a.instance('Weave1',1.224,-d*.651,.001,7.,.713,48.)
    if kind=='jeweller':
        saddle(a,b,-w*.5+2.516,-d*.527,41.,3)
        a.instance('Weave2',-.634,-d*.427,.005,-3.,1.03,45.)
    if kind=='candles':saddle(a,b,-w*.5+2.37,-d*.523,17.,i,True)
    if kind=='ceramics':a.instance('Weave4',-w*.5+1.746,-d*.552,.007,-6.,.76,42.)
    if kind=='cloth':
        a.instance('Weave'+str(i%4),.32 if i==12 else .164,-d*.584,.0,-6.115,(1.252,1.088,.841),51.)
        if i==2:saddle(a,b,-w*.5+2.261,-d*.49,-31,i)
    if kind=='skeins':
        saddle(a,b,-w*.5+2.757,-d*.446,-31,i,True)
        a.instance('Weave4',1.76,-d*.514,.005,17.,.817,47.)
    if kind=='grocer':
        a.instance('Weave4',-.125,-d*.595,.0,3.1,1.026,38.)
        a.instance('ReedGreen',w*.5-1.873,-d*.662,.005,-36.,1.3,43.)
        b.drum('Collision',w*.5-1.873,-d*.662,-.04,.318,.454,n=12)
        saddle(a,b,w*.5-1.592,-d*.363,-6.,i,True)
        u=stallbench(a,b,w*.5-2.164,-d*.505,74.,1.684,.712,.714)
        u.instance('TrayBalance',-.28,.0,.0,11.,.861,31.)
        u.instance('NestedWeights',.263,.131,.0,7.,.862,26.)
        u.instance('ReedGrapes',.53,-.124,.0,-81.,.763,36.)
    if kind=='tavern':
        a.instance('Weave4',-.112,-d*.55,.0,-2.,(.746,1.275,.742),43.)
        a.instance('Storage',-w*.5+.917,-1.266,.0,91.,1.055,54.)
        b.drum('Collision',-w*.5+.917,-1.266,-.079,.342,1.087,n=12)
def occupation():
    patchwork()
    for j in range(5):loom_mat(j)
    for x,y,turn,w,d,i,kind in market_blocks():
        p,q=yardframe('CraftRoom'+str(i).zfill(2))
        a,b=inset(p,q,x,y,.065,turn)
        scatter(a,w,d,i,kind)
        offcuts(a,b,w,d,i,kind)
        markethouse(a,b,w,d,i,kind)
        p.mesh.save(limit=48.)
        if q.mesh.P:q.mesh.save()
