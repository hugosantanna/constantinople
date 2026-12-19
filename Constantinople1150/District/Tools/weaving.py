"""Late use of the vaulted structures at Zeuxippos. Silk materials, looms
and their tools. Every frame is a conjectural assembly. The two sample mounts
use square material storage with the catalogue aspect ratio recovered in UVs.
"""
from palace import *
from cloth_sources import DB
from house import shelf,canopy
from fixtures import catalog
from functools import lru_cache

def silks():
    for rec,key in zip(json.loads((DB/'manifest.txt').read_text('utf8')),['DragonSilk','SilkRoundel','GoldBand']):
        im=DB/rec['image']
        assert rec['license']=='CC0' and digest(im.read_bytes())==rec['sha256']
        if not (TEXTURES/(key+'_C.png')).exists():
            inject(key+'_C',Image.open(im).convert('RGB').resize((1024,1024 if key!='GoldBand' else 512),Image.Resampling.LANCZOS))
        finish(key,[1.181,1.074,.984],.694,.019,colorMap=key+'_C',normalMap='Linen_N',both=True)
    # A new repeating damask, stylised paired birds of prey separated by a
    # tree. CC0 fragments serve as technical and compositional analogies.
    for i,(field,bird,eye) in enumerate([
        ((114,29,35),(220,167,71),(43,66,77)),
        ((36,66,78),(164,69,61),(202,162,79)),
        ((61,34,69),(211,159,92),(127,44,45)),
        ((169,103,35),(57,77,78),(116,39,47))]):
        name='Samite'+str(i)
        path=TEXTURES/(name+'_C.png')
        if not path.exists():eagles(path,field,bird,eye)
        finish(name,0xffffff,.379,.074,(.728,.728),colorMap=name+'_C',normalMap='Linen_N',both=True)
    for i in range(4):
        shuttle(i)
        silk_roll(i)
        rack(i)
        woven_fabric(i)
    loom(0);loom(1)
def eagles(path,field,bird,eye):
    rng=np.random.default_rng(6574)
    n=1024
    img=np.full((n,n,3),field,dtype=np.uint8)
    for tx,ty,r in [(512,512,1),(0,0,.428),(0,1024,.428),(1024,0,.428),(1024,1024,.428)]:
        def xy(x,y):
            return (int(tx+r*x),int(ty-r*y))
        def shape(s,pts,c=bird):cv2.fillPoly(img,[np.array([xy(s*x,y) for x,y in pts],dtype='i')],c,lineType=cv2.LINE_AA)
        def sphere(x,y,a,c=bird,t=-1):
            cv2.circle(img,xy(x,y),max(1,int(r*a)),c,t,lineType=cv2.LINE_AA)
        for radius,color in [(483,bird),(472,field),(463,bird),(408,field),(398,bird),(388,field)]:
            sphere(0,0,radius,color)
        for k in range(55):
            d=k*tau/55
            sphere(435*cos(d),435*sin(d),21,field)
            sphere(435*cos(d),435*sin(d),13,eye)
        for k in range(14):
            a=(k+.5)/14*tau
            sphere(369*cos(a),369*sin(a),12)
        # Central palmette between two raptors in profile. Legs, breast,
        # beaks, eye beads and wing primaries follow the curve of the medallion.
        shape(1,[(-8,-283),(-9,169),(9,169),(8,-283)])
        for s in [-1,1]:
            shape(s,[(0,-214),(23,-181),(53,-177),(60,-2),(104,123),(91,167),(69,179),(54,173),(28,156),(42,192),(86,202),(105,225),(156,234),(192,208),(235,212),(203,180),(171,177),(160,128),(188,96),(249,27),(266,-55),(279,-157),(249,-184),(204,-169),(154,-118),(122,-116),(120,-158),(135,-173),(171,-193),(163,-204),(133,-190),(96,-203),(93,-190),(104,-178),(97,-104),(80,-98),(74,-146),(102,-182),(74,-202),(35,-197),(19,-219)])
            shape(s,[(175,100),(238,71),(282,82),(329,147),(318,68),(295,54),(358,84),(323,9),(297,-2),(353,10),(318,-47),(274,-59),(294,-141),(228,-149),(147,-51),(124,28)])
            shape(s,[(129,80),(155,117),(198,63),(236,-18),(191,7),(159,-26),(123,9)],field)
            for k in range(5):
                u=180+k*16;v=8-k*19
                shape(s,[(u,v),(u+37,15+v),(u+64,v-41),(u+42,v-34),(u+31,v-16)],field if k%2==0 else eye)
            shape(s,[(111,154),(141,152),(159,184),(152,132),(130,103),(110,116)],eye)
            shape(s,[(87,151),(113,142),(136,93),(105,101)],field)
            shape(s,[(60,198),(96,221),(86,253),(138,238),(126,279),(175,246),(210,261),(195,229),(245,226),(217,206),(178,214),(118,225)])
            sphere(s*125,204,16,field);sphere(s*125,204,8,eye)
            for x,y in [(85,-57),(88,-28),(102,6),(93,37),(111,74),(153,-77),(195,-94),(232,-115)]:sphere(x*s,y,9,eye)
            shape(s,[(0,120),(11,124),(56,229),(43,297),(26,251),(13,176)])
            shape(s,[(0,-194),(39,-220),(141,-212),(118,-251),(79,-278),(82,-243),(32,-252),(12,-285),(0,-312)])
            shape(s,[(0,-274),(34,-280),(55,-324),(17,-311),(0,-343)])
            sphere(s*55,-317,16,eye)
            for k in range(4):
                x=32+k*27
                sphere(s*x,315-7*k,7)
            shape(s,[(0,146),(16,212),(13,302),(0,353)])
    # Slight discontinuities of the draw and fine changes of thread colour.
    y,x=np.mgrid[:n,:n].astype('f')
    jitter=.673*rng.standard_normal((n,1),dtype='f')+.32*noise(n,128,rng)
    im=cv2.remap(img,x+jitter,y+.87*noise(n,32,rng),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    grain=1.+.069*np.sin((y-x*.33)*1.87)+.041*noise(n,16,rng)+rng.normal(0,.067,(n,n)).astype('f')
    writeimage(path,im.astype('f')*grain[:,:,None])
def shuttle(i):
    # A boat-shaped burnished weaving shuttle, bored with space for a spindle.
    p=Frame(Piece('Shuttle'+str(i),df=False))
    m=['Pine','Bone','Cedar','Wood'][i]
    thread=['Cinnabar','Saffron','Indigo','MilkCloth'][i]
    rim=[(-.19,.0),(-.145,-.021),(-.079,-.032),(.079,-.032),(.145,-.021),(.19,0),(.145,.021),(.079,.032),(-.079,.032),(-.145,.021)]
    outer=Polygon(rim)
    cut=LineString([(-.072,0),(.072,0)]).buffer(.018)
    pierced(p,m,outer.difference(cut),.004,.031)
    p.rod('Bronze',(-.112,0,.018),(.112,0,.018),.005,n=8)
    p.rod(thread,(-.066,0,.019),(.066,0,.019),.0174,n=18)
    for s in [-1,1]:
        p.rod('Bone',(.068*s,0,.019),(.073*s,0,.019),.018,n=11)
        p.drum('BronzeEdge',s*.126,0,.031,.008,.003,n=12)
        p.drum('Black',s*.126,0,.034,.003,.0008,n=8)
    for k in range(3):
        x=.114+k*.003
        for s in [-1,1]:p.box('BronzeEdge',x*s,0,.031,.0017,.049,.001)
    p.mesh.save(False)
def silk_roll(i):
    p=Frame(Piece('Brocade'+str(i),df=False))
    m='Samite'+str(i)
    size=[.092,.128,.109,.147][i]
    w=[.926,1.071,.891,1.179][i]
    p.rod(m,(-w*.5,0,size),(w*.5,0,size),size,n=29)
    for s in [-1,1]:
        p.rod('Cedar',((w*.5-.01)*s,0,size),((w*.5+.043)*s,0,size),.037,n=19)
        for j in range(6):
            u=w*.5+j*.00076
            p.rod('Mulberry' if j%2 else 'Flax',(s*u,0,size),(s*(u+.001),0,size),size*(.972-.087*j),n=27)
        for j,mat in enumerate(['MilkCloth','GoldBand','Saffron']):
            x=w*(.468-j*.028)*s
            p.rod(mat,(x,0,size),(x+.013*s,0,size),size+.001,n=28)
    p.mesh.save(False)
def rack(i):
    # A small spool with thin conical layers of yarn.
    p=Frame(Piece('Thread'+str(i),df=False))
    m=['Turquoise','MilkCloth','Cinnabar','Saffron'][i]
    p.drum('Pine',0,0,0,.014,.184,n=11)
    p.lathe(m,0,0,.008,[(0,.039),(.016,.054),(.095,.053),(.137,.044),(.15,.027)],n=19)
    for z in [.031,.036,.041,.044,.048,.067,.071,.082,.093,.101]:
        p.ring(m,0,0,z,.0535,.0017,16,4,c=.731+.221*p.rng.random())
    for s in [0,1]:
        p.drum('Cedar',0,0,.161*s,.052,.011,n=16,b=.002)
    p.mesh.save(False)
def woven_fabric(i):
    p=Frame(Piece('CourtHanging'+str(i),df=False))
    w=1.225;h=2.389
    curve=lambda u,v:((u-.5)*w+v*v*.049*sin(7*u+i),.064*cos(24*u+1.39*v)+.107*v*v+.014*sin(11*v+18*u),-v*h+.051*sin(11*u+2*i)*v*v+.055*cos(24*u)*v)
    # Use custom UVs including a selvedge woven with a repeating star design.
    M=51
    V=[0.,.012,.015,.049,.058]+list(np.linspace(.067,.881,19))+[.888,.893,.947,.951,.963,.991,1.]
    for k in range(M):
        for j,(a,b) in enumerate(zip(V,V[1:])):
            u0=k/M;u1=(k+1)/M
            ab=[(u0,a),(u1,a),(u1,b),(u0,b)]
            m='Samite'+str(i)
            if k in [0,M-1] or j in [1,3,24,26,29]:m='Saffron'
            if j in [0,4,25,27]:m='Indigo'
            if j in [2,28]:m='Cinnabar' if i%2==0 else 'Ivy'
            if j==25 and 0<k<M-1:m='GoldBand'
            uv=[(u*w/.728,v*h/.728) for u,v in ab]
            if m=='GoldBand':uv=[((u*w/.351),.098+.781*(v-a)/(b-a)) for u,v in ab]
            p.face(m,[curve(u,v) for u,v in ab],.912,uv=uv)
        for z in range(2):
            a=curve((k+z*.5)/M,1.)
            p.rod('Saffron',a,plus(a,(.004,.019,-.062-.015*p.rng.random())),.0038,n=5,end=.53)
    p.rod('Pine',(-w*.5-.146,0,0),(w*.5+.146,0,0),.035,n=10)
    for s in [-1,1]:
        p.rod('Bronze',(s*.735,0,0),(s*.819,0,0),.043,n=10)
        p.round('Gilt',s*.803,0,-.058,.056,n=11)
        p.rod('Iron',(s*.726,0,0),(s*.726,-.393,0),.019,n=8)
    p.mesh.save(False)

def loom(i):
    # Working side toward +Y. Front and warp beams carry the cloth, treadles
    # reach forward from below, two alternating sheds run between heddles.
    # Larger frame includes a bank of pattern cords and an elevated rail.
    p=Frame(Piece('FrameLoom'+str(i),df=False))
    width=1.883 if i else 1.466;w=width*.5
    length=2.927 if i else 2.137
    f=length*.5;m='Pine' if i else 'Wood'
    top=2.771 if i else 2.214
    warp='Saffron' if i else 'Flax'
    cloth='Samite2' if i else 'Samite0'
    for s in [-1,1]:
        a=p.sub(w*s,0)
        for v in [-1,1]:
            a.box('Wood',0,f*v,.014,.127,.13,1.073,.007,c=.817,chip=.748,grain=3)
            a.box('Wood',0,f*v,0,.16,.163,.088,.008,c=.789,grain=3)
            for h in [.161,.779]:
                a.box('Iron',0,f*v,h,.143,.139,.045,.005,c=.697)
            for j in [.201,.901]:a.rod('BronzeDoor',(-.079,f*v,j),(.079,f*v,j),.019,n=8)
        for t in [-1,1]:
            a.box('Cedar',0,t*.441,.022,.107,.106,top+.024,.006,c=.877,grain=3)
            a.beam('Pine',(0,f*t,.411),(0,.441*t,1.69),.083,.073,c=.746)
            a.beam('Cedar',(0,.441*t,1.704),(0,-.026*t,top-.088),.045,.062,c=.731)
            a.box('Pine',0,.441*t,top-.102,.131,.171,.134,.008,c=.885,grain=2)
            if t==1:
                a.rod('Cedar',(.044*t,0,top-.067),(-.061*t,0,top-.067),.045,n=14)
        for z in [.161,.794]:
            a.box(m,0.,0,z,.101,length+.321,.103,.009,c=.867,grain=2)
        a.box('Cedar',0,.03,top-.117,.111,1.379,.124,.007,c=.887,grain=2)
        if i:
            a.box('Cedar',0,-.871,.061,.101,.113,top-.218,.009,c=.736,grain=3)
            a.box(m,0,-.633,top-.34,.097,.687,.114,.009,grain=2)
            a.beam('Cedar',(0,-.871,1.967),(0,-.41,top-.28),.079,c=.817)
    for t in [-1,1]:
        p.rod('Pine',(-w-.184,f*t,.931),(w+.214,f*t,.931),.052,n=17,c=.871)
        p.box('Cedar',0,f*t,.288,width+.126,.117,.097,.007,c=.763,grain=1)
        p.box(m,0,t*.441,top-.13,width+.407,.101,.128,.011,c=.818,grain=1)
        for s in [-1,1]:
            for z in [.169,.713]:
                p.rod('Pine',(s*w,f*t*.33,z),(s*w,f*t,z),.018,n=7)
            x=(w+.144)*s
            for j in range(4):p.rod('Iron',(x,t*f,.931),(x,t*f+.107*cos(pi*j/2),.931+.107*sin(pi*j/2)),.014,n=7)
            p.rod('Cedar',(s*(w+.042),t*f,.931),(s*(w+.073),t*f,.931),.105,n=22)
            p.rod('Bone',(s*(w+.069),t*f,.931),(s*(w+.087),t*f,.931),.08,n=21)
        p.rod(cloth if t==1 else warp,(-w+.117,f*t,.931),(w-.117,f*t,.931),.112 if t>0 else .081,n=25,c=.923)
    for j in range(4):
        x=(j-1.5)*.178
        y=.122*j-.263
        dz=.069 if j%2 else -.049
        p.beam('Cedar',(x,-f,.206),(x,f+.122,.161-dz),.095,.031,c=.913)
        p.rod('Rope',(x,.228,.196),(x,.228,.529+dz),.005,n=6)
        for s in [-1,1]:
            p.rod('Rope',(x,.228,.529+dz),(s*w*.733,y,.704+dz),.0049,n=5)
            p.rod('Rope',(s*w*.733,y,1.403+dz),(s*w*.672,0,top-.254),.005,n=5)
        for z in [.707,1.397]:
            p.box('Pine',0,y,z+dz,width-.18,.043,.039,.003,c=.767,grain=1,offset=True)
    p.rod('Cedar',(-w-.111,0,top-.161),(w+.132,0,top-.161),.045,n=12)
    for s in [-1,1]:
        p.rod('Pine',(s*w*.629,0,top-.162),(s*w*.736,0,top-.162),.09,n=15)
        p.rod('Bronze',(s*w*.671,0,top-.162),(s*w*.689,0,top-.162),.099,n=16)
    # The repeated cords are finer than a pixel at a distance. Use material
    # grouping and a limited placement radius, keeping both sheds legible.
    n=136 if i else 112
    for j in range(n):
        u=(j+.5)/n;x=(width-.236)*(u-.5)
        z=.997+(.063 if j%2 else -.047)
        v=.122*(j%4)-.263
        for a,b in [((-f,1.012),(v,z)),((v,z),(f*.626,1.039))]:
            p.rod(warp if j%3 else 'MilkCloth',(x,*a),(x,*b),.003 if j%5 else .0037,n=4,c=.83+p.rng.uniform(-.16,.12))
        if j%2:
            dz=.069 if j%4 in [1,3] else -.049
            p.rod('Rope',(x,v,.714+dz),(x,v,1.39+dz),.002,n=4,c=.862)
        else:p.rod('Flax',(x,v,.661),(x,v,1.338),.0023,n=4,c=.922)
    # Reed and swinging beater toward the cloth beam.
    for s in [-1,1]:
        p.beam('Pine',(s*(w-.118),.441,top-.06),(s*(w-.118),f*.492,.883),.069,.071,c=.879)
    for z in [.889,1.186]:
        p.box('Cedar',0,f*.486,z,width-.116,.067,.054,.006,c=.806,grain=1)
    for j in range(n//2):
        x=((j+.5)/(n//2)-.5)*(width-.24)
        p.rod('Pine',(x,f*.486,.939),(x,f*.486,1.193),.0048,n=4)
    t=w-.115
    p.face(cloth,[(-t,.626*f,1.039),(t,.626*f,1.039),(t,f,1.043),(-t,f,1.043)],.956,[(0,0),(t*2.8,0),(t*2.8,.58*f),(0,.58*f)])
    for s in [-1,1]:
        for j in [0,1]:
            x=s*(t-.009-.016*j)
            p.beam('MilkCloth' if j else 'Saffron',(x,f*.626,1.045),(x,f,1.048),.015,.005)
    if i:
        p.rod('Cedar',(-w-.13,-.883,top-.321),(w+.212,-.883,top-.321),.047,n=13)
        p.rod('Pine',(-w-.117,-.523,top-.418),(w+.157,-.523,top-.418),.046,n=11)
        for j in range(36):
            x=(width-.262)*((j+.5)/36-.5)
            for v in [-.032,.032]:
                p.rod('Flax',(x+v,-.598,1.038),(x,-.579,1.581),.003,n=4)
            p.rod('Flax',(x,-.579,1.581),(x,-.87,top-.299),.005,n=4)
            p.rod('Rope',(x,-.87,top-.299),(x,-.922,1.45+(j%5)*.104),.0054,n=5)
            p.drum('Bone',x,-.922,1.45+(j%5)*.104,.018,.059,n=9,top=.011)
    p.mesh.save(False)
def place_loom(p,q,x,y,yaw,large=1,z=0.):
    a,b=inset(p,q,x,y,z,yaw)
    a.instance('FrameLoom'+str(large),limit=88.)
    f=(2.927 if large else 2.137)*.5
    a.instance('Shuttle'+str(large),.132,f*.782,1.045,-11,1.147,27.)
    b.box('Collision',0.,0,-.099,2.027 if large else 1.609,2*f+.271,1.351)
    # Short stool with worn timber foot-rail. Leave space at its ends.
    t=a.sub(-.063,f+.691,0,3.433)
    for i in [-1,1]:
        for j in [-1,1]:t.beam('Wood',(.401*i,.146*j,.009),(.368*i,.129*j,.447),.056,.059,c=.821)
        t.box('Pine',0,.138*i,.145,.83,.056,.057,.005,c=.873,grain=1)
    t.box('Cedar',0,0,.424,1.064,.379,.074,.011,c=.848,chip=.85,grain=1)
    b.sub(-.063,f+.69,0,3.433).box('Collision',0,0,-.036,1.014,.378,.534)
    for i in [2,3]:
        t.instance('Thread'+str(i),-.431+(i-2)*.126,.042,.496,29*i,1.,limit=19.)
    a.instance('ReedBasket',.704,f+.587,.004,56,.747,limit=36.)
    for j in range(4):
        a.instance('Thread'+str(j),.719+.069*cos(j*1.59),f+.576+.073*sin(j*1.59),.197,42*j,1.,limit=23.)

FLOOR_Z=-.403
BATHS=(-47.125,168.882,FLOOR_Z+.068,180.)
BAY=7.125
NAVE=13.443
def old_baths():
    # Twin workshop doors face the south gates of the Augustaion. Remains
    # of a series of groins, patched plaster, cut-down window arcades and
    # an older column stump distinguish this room from the northern hall.
    p,q=point_pair('ZeuxipposWest',*BATHS)
    z=6.51;top=10.294
    d=NAVE*.5
    w=BAY*5
    for s in [-1,1]:
        a,b=inset(p,q,s*w*.5,0,0,-s*90.)
        archway(a,b,NAVE+.862,3.59,top,1.083,False,False,'BathRear','OldBrick')
        decorated_rim(a.sub(y=.53),NAVE+.893,top-.642)
        for j in [-1,1]:
            a.instance('CourtHanging'+str((int(s*1.5)+2*j)%4),4.671*j,-1.014,3.319,180,1.216,limit=60.)
            chest(a,b,4.671*j,-1.342,180)
    a,b=inset(p,q,0,-d,0,180)
    hall_wall(a,b,5,BAY,3.604,z,top,'Proconnesian')
    for i in range(5):
        x=BAY*(i-2)
        a,b=inset(p,q,x,0)
        u,v=inset(a,b,0,d)
        if i in [0,4]:
            archway(u,v,BAY,3.674,top,1.077,True,False,'SilkWorks','OldBrick',True)
            decorated_rim(u.sub(y=.515),BAY,top-.594)
            u.slab('Limestone',0,1.587,-.014,5.347,2.017,.319,.021,c=.81,chip=.941)
            v.slab('Collision',0,1.577,-.012,5.331,2.016,.287)
            # Fixed iron brackets beside the doors.
            for s in [-1,1]:
                u.rod('Iron',(s*2.543,.511,3.113),(s*2.543,1.113,3.467),.021,n=8)
                u.rod('Bronze',(s*2.543,.521,3.491),(s*2.543,1.178,3.491),.046,n=9)
                hang(u,s*2.543,1.089,3.456,2.462,'Lamp_GlassSingle',1.337,1.141)
        else:
            hall_wall(u,v,1,BAY,4.264,z,top,'Chalk')
            u.instance('CourtHanging'+str(i),0.,1.146,3.869,k=1.25,limit=82.)
            canopy(u,0,.823,3.983,3.177,2.414,'Mulberry' if i==2 else 'Lapis','Flax',.416,False)
            for s in [-1,1]:
                u.rod('Wood',(1.439*s,.596,2.454),(1.439*s,3.185,3.514),.049,n=8)
                u.rod('Wood',(1.439*s,.606,3.824),(1.439*s,3.311,3.496),.054,n=8)
            if i==2:
                sitting(u,v,0,1.986,-.069)
                for s in [-1,1]:pots(u,s*1.535,1.816,-.072,1,'Nettle',1.277,15+s)
            else:
                rack_table(*inset(u,v,0.,2.584,-.073),i)
        # Groined bay and transverse arch wall, with exposed sections of
        # two different brick fabrics.
        vault(a,BAY+.024,NAVE-.946,z,3.238,'Ivory','Limestone',23)
        if i<4:
            c,e=inset(a,b,BAY*.5,0,0,90)
            r=d-1.62
            c.spandrel('OldBrick',0,0,z,r,.591,top,36,.862,3.167)
            c.arch('PaleBrick',0,0,z,r-.146,.737,.376,n=37,rise=3.051)
            for s in [-1,1]:
                c.voussoirs('RedBrick',0,.33*s,z,r-.164,.187,.359,29,'MarbleCut',6,.933,3.038,.016)
                u0=(r+.538)*s
                c.box('OldBrick',u0,0,-.571,1.236,1.079,top+.611,.031,c=.843)
                c.box('Blocks',u0,0,-.41,1.443,1.271,1.362,.024,c=.748,chip=1.1)
                e.box('Collision',u0,0,-.361,1.468,1.294,8.829)
                for h in [.832,1.093,3.233,5.628,6.126,6.324]:
                    c.box('MarbleCut' if h>.88 else 'Limestone',u0,0,h,1.493,1.351,.206,.014,c=.871)
            c.rod('Iron',(-r-.143,0.,z-.127),(r+.143,0.,z-.127),.05,n=9,c=.778)
        a.slab('Rubble',0,0,top+.031,BAY+.043,NAVE+.896,.375)
        for s in [-1,1]:
            hang(a,0,s*2.239,9.811,3.647,'Lamp_SilverDish',2.722,1.411)
        lamp(a.pt(0,0,5.928),'SkyFill',112.,907,4711)
        p.mesh.flush()
    hipped_roof(p,w+.973,NAVE+1.112,top,.486,.347,.28,'TileShade',1)
    p.slab('SmallGrey',0,0,-.023,w+.896,NAVE+1.268,.349,c=.796)
    q.slab('Collision',0,0,.003,w+.891,NAVE+1.275,.365)
    for j in range(7):
        for i in range(23):
            x=(i-11)*1.511;y=(j-3)*1.74
            a=p.sub(x,y,p.rng.uniform(-.007,.004),p.rng.choice([0,180]))
            a.slab(p.rng.choice(['AbbeyStone','SlabGrey','AbbeyStone','FadedStep']),0,0,0,1.501,1.723,.134,.012,c=p.rng.uniform(.69,.852),offset=True,chip=.964)
    for j in [-1,1]:
        p.slab('Verde',0,j*1.491,.008,w-.953,.266,.187,.012,c=.593)
        for e in [-1,1]:
            p.slab('Limestone',e*BAY*2,j*1.469,.016,2.972,.822,.172,.012,c=.802,chip=.818,offset=True)
    paired(p,q)
def rack_table(a,b,i=0):
    a.instance('OilTable',limit=74.)
    b.box('Collision',0,0,-.114,1.933,.707,.998)
    # Solve the resting centres as a triangle of touching radii. A fixed
    # stack height leaves daylight under the thinner rolls.
    ids=[(j+i)%4 for j in range(3)]
    r,t,s=[(.092,.128,.109,.147)[j]*.943 for j in ids]
    d=2.*sqrt(r*s)
    vx,vy=d/(r+s),(s-r)/(r+s)
    along=((r+t)**2-(s+t)**2+(r+s)**2)/(2.*(r+s))
    high=sqrt((r+t)**2-along**2)
    for key,y,dz in [(ids[0],-d*.5,0.),(ids[1],-d*.5+vx*along-vy*high,r+vy*along+vx*high-t),(ids[2],d*.5,0.)]:
        a.instance('Brocade'+str(key),-.117,y,.868+dz,0.,.943,52.)
    for j in range(4):a.instance('Thread'+str((j+1)%4),.781-(j%2)*.139,.05-.171*(j//2),.869,73*j,1.,27.)
    a.instance('Shuttle'+str(i%4),-.822,.016,.872,-84,.866,23.)
def sample_table(p,q):
    a,b=inset(p,q,6.474,3.364,0,21)
    a.instance('OilTable',k=(1.428,1.528,1.),limit=78.)
    b.box('Collision',0,0,-.117,2.799,1.017,1.013)
    for j,(m,w,d,x,y,ang,uv) in enumerate([
        ('DragonSilk',.411,.562,-.349,.081,12,(.151,.052,.919,.941)),
        ('SilkRoundel',.581,.493,.224,.024,-8,(.114,.233,.835,.877)),
        ('GoldBand',.633,.231,-.986,.093,-81,(.051,.112,.935,.866))]):
        f=a.sub(x,y,.895,ang)
        f.slab('Walnut',0,0,.014,w+.031,d+.027,.018,.004,c=.917)
        # A little rippling on the edge. The warp runs away from the viewer.
        def pt(u,v):
            return ((u-.5)*w,(v-.5)*d,.019+.007*v*v*cos(13*u+v*3)+.004*sin(25*u+v*4)+.004*v)
        for k in range(22):
            for l in range(9):
                uvw=[(k/22,l/9),((k+1)/22,l/9),((k+1)/22,(l+1)/9),(k/22,(l+1)/9)]
                f.face(m,[pt(u,v) for u,v in uvw],1.0,uv=[(mix(uv[0],uv[2],u),mix(uv[1],uv[3],v)) for u,v in uvw])
        for k in range(41):
            u=k/41
            f.rod('Saffron',pt(u,1),plus(pt(u,1),(.001,.021+f.rng.random()*.021,-.004)),.0011,n=4)
    for j in range(4):a.instance('Thread'+str(j),.822+.134*(j%2),-.042-.161*(j//2),.887,13*j,1.,32.)
    a.instance('Shuttle2',.92,.223,.885,19,1.182,24.)
    implements(a,1.173,-.131,.905,71.)
    hang(a,1.108,-.163,8.467,2.038,'Lamp_GlassSingle',1.18,1.088)
def workrooms():
    p,q=point_pair('Drawroom',*BATHS,df=False)
    # A home loom in the upstairs weaving room north of the Mese.
    t=streetFrame(None).sub(-53.362,-41.943,3.06)
    place_loom(t.sub(mesh=p.mesh),t.sub(mesh=q.mesh),-1.435,-2.564,-90.,0)
    # A clear strip down the middle links the two open entrances.
    for j,x in enumerate([-11.913,-4.751,3.178,10.381]):
        place_loom(p,q,x,-3.583,-90 if j%2==0 else 90,1 if j!=2 else 0)
        a=p.sub(x,-5.867,0,0)
        a.instance('CourtHanging'+str(j),0,.117,3.147,0,1.121,57.)
        if j in [0,2]:a.instance('Storage',1.54,.586,.011,16*j,.934,65.)
    for j,x in enumerate([-7.132,0.,7.121]):
        a,b=inset(p,q,x,5.551,0,180)
        for i in [-1,1]:
            a.instance('CourtHanging'+str((j+i)%4),i*1.396,.103,3.738,0,1.295,68.)
            for k in [0,1,2]:
                a.instance('Brocade'+str((k+j+2)%4),i*1.45,.477+.269*k,.009,2*i if k==2 else 0,.88,37.)
            b.box('Collision',i*1.45,.711,-.031,1.154,.581,.331)
        shelf(a,0,.047,0,1.319,2.281,'dyer',5)
        b.box('Collision',0,.014,-.032,1.341,.41,2.332)
        if j!=2:rack_table(*inset(a,b,.931,2.304,0,12-j*27),j)
    sample_table(p,q)
    p.instance('ReedBasket',11.441,4.972,.003,91,.874,41.)
    park(p,q,-10.852,3.807,.017,22,.863,'crates')
    for s in [-1,1]:
        chest(p,q,s*15.867,-3.233,90*s)
        p.instance('Hydria',s*15.938,-2.072,0.,43*s,1.286,51.)
        pots(p,s*15.953,3.844,.013,1,'Fern',1.194,33+s)
    paired(p,q)


def workshop_yards():
    p,q=point_pair('BathPavement',0,0,FLOOR_Z)
    # A broad lane south of the square with a narrow, uneven western mouth.
    paved(p,q,-100.164,20.987,148.147,158.987,-.052,False)
    ground(p,q,[(-130.331,153.151),(-95.131,148.181),(-95.235,156.723),(20.411,156.791),(20.551,184.489),(-122.814,184.352)],-.089,'SmallGrey',.836)
    # The entrance edge is oblique, matching the back of the market houses.
    ground(p,q,[(-132.335,151.968),(-124.064,148.29),(-114.623,159.421),(-113.219,174.607),(-126.493,174.532)],-.116,'Setts',.798)
    for x in [-61.375,-32.875]:
        stripe(p,q,x,148.164,160.051,3.823,.018,2,int(x*2))
        p.slab('Proconnesian',x,148.979,.021,4.632,1.237,.201,.021,c=.756,chip=.773)
    p.slab('Setts',-47.125,165.189,-.015,38.333,13.519,.173,c=.767)
    q.slab('Collision',-47.125,165.189,-.012,38.398,13.533,.317)
    paired(p,q)
    p,q=point_pair('SouthStoaStreet',0,0,FLOOR_Z-.029)
    stoa_back(*inset(p,q,-40.,147.157,.002),22,[6,12],style=1)
    segment(p,q,(-98.226,146.821),(-91.747,146.821),finish='PaleBrick',h=7.88)
    segment(p,q,(11.983,146.821),(18.872,146.821),finish='OldBrick',h=7.88)
    # Port to the old Mese and a short lane beside a covered yard.
    stoa_back(*inset(p,q,-99.14,108.,.016,90),14,[8],style=1,omit=(7,8,9))
    segment(p,q,(-98.794,67.66),(-98.794,75.309),h=7.444,finish='OldBrick')
    segment(p,q,(-98.794,140.429),(-98.794,147.002),h=7.594,finish='OldBrick')
    paired(p,q)
    p,q=point_pair('HouseOfTheDyers',0,0,FLOOR_Z-.072)
    # The town opens into the back lane. The porch meets a small corner
    # dwelling and the old bath arch. Leave two routes round the well.
    house(p,4,-127.964,142.946,-.012,-15.914,7.782,8.174,light=True)
    house(p,10,-107.376,141.913,.0,180.,9.578,6.112,light=True)
    bed(p,q,-105.449,130.16,3.811,9.479,-.01)
    for j in range(3):
        tree(p,['Pillar','Shade','Spire'][j],-105.562,127.873+j*2.819,.194,27+j*61,1.217-.094*j)
    sitting(p,q,-108.347,130.381,.002,90)
    sitting(p,q,-102.837,129.314,.002,-90)
    courtyard_well(p,q,-117.988,132.247,0.,True)
    roots(p,-118.02,131.322,1.76,.318,-.003,13)
    pots(p,-113.568,137.626,.012,0,'Nettle',1.24,191)
    park(p,q,-127.458,130.396,.017,13,.902,'pottery')
    # Entry toward the southern lane. A small wicket beside the arch opens
    # into a yard visible over the boundary.
    plain_opening(p,q,-117.482,148.97,2.266,3.551,7.224,'PaleBrick','Chalk','Giallo',1.36)
    segment(p,q,(-130.521,146.354),(-120.613,149.08),h=3.054,finish='Rubble',doors=(0,))
    segment(p,q,(-114.271,148.969),(-111.569,147.711),h=3.327,finish='PaleBrick')
    for x in [-125.543,-110.461]:
        pots(p,x,148.777,.011,0,'Bloom',1.228,13+int(x))
    house(p,12,-124.372,152.892,-.002,178.,7.911,7.873)
    # Back wall and the small guest quarters at either side of the former
    # baths. The course is broken by a second wall pierced by a large arch.
    segment(p,q,(-129.628,157.178),(-122.943,182.417),h=5.162,finish='OldBrick')
    segment(p,q,(-126.514,166.893),(-122.514,167.126),h=4.28,finish='Blocks')
    segment(p,q,(-122.994,182.061),(18.885,182.061),h=7.887,finish='PaleBrick',doors=(0,2,9,16,23,26,28,30))
    segment(p,q,(18.816,181.931),(18.816,150.903),h=7.381,finish='PaleBrick',doors=(4,))
    # Dressing and laundry yard facing a range of simple homes.
    house_line(p.sub(a=180),-.021,-166.241,87.721,123.743,[2,5,1,6],963,.238,True)
    range_house(p,q,-76.019,171.59,180,15.441,10.812,3,2,'PaleBrick',True,z=-.021,posts=('Post1','Post2','Salvage2','Brick1'))
    segment(p,q,(-123.471,172.424),(-66.211,177.791),h=4.443,finish='Rubble',roots=False)
    segment(p,q,(-66.312,177.789),(-64.241,175.071),h=4.187,finish='OldBrick',roots=False)
    bed(p,q,-103.734,156.469,7.186,3.236,-.006)
    for k in [-1,1]:tree(p,'Shade' if k==1 else 'Fig',-103.784+1.926*k,156.531,.205,24*k,1.375)
    sitting(p,q,-103.88,154.142,.036,180)
    park(p,q,-91.148,162.913,.009,162,.944,'grain')
    bed(p,q,-74.981,156.518,2.521,9.724,.027)
    for k in [-1,0,1]:tree(p,'Pillar' if k else 'Spire',-74.889,156.451+3.262*k,.251,30+29*k,1.191+k*.122)
    for s in [-1,1]:sitting(p,q,-74.91+2.219*s,156.813,.028,-90*s)
    stall(p,q,-82.921,156.43,187.,5,'dyer')
    for j in range(4):
        a,b=inset(p,q,-101.152+4.243*j,164.491,-.017,180)
        for k in range(2):
            a.instance('Cooperage' if j%3 else 'Storage',k*.776,0,.018,j*37+k*.91,1.046,59)
            b.drum('Collision',k*.776,0,-.109,.372,.962,n=9)
    # Eastern approach from the palace. Break the wall with a broad port
    # into the dyers' yard. Both street ends open into covered spaces.
    plain_opening(p,q,-17.144,160.331,2.332,3.611,7.831,'OldBrick','Proconnesian','Verde',1.373)
    segment(p,q,(-20.54,160.318),(-29.688,160.318),h=4.146,finish='Blocks',doors=(0,))
    segment(p,q,(-1.981,160.387),(-13.766,160.31),h=3.559,finish='PaleBrick',doors=(1,),wear=False)
    # The wicket is a closed store. Span the pilasters with a stone
    # relieving arch and carry the sandstone return into the lintel.
    lintel=p.sub(-7.8735,160.3485,0.,180.3744)
    lintel.voussoirs('RedBrick',0,.314,2.302,.894,.174,.216,19,'Limestone',5,rise=.472)
    lintel.arch('Limestone',0,.341,2.302,1.106,.14,.048,n=26,rise=.69)
    lintel.profile('Battered',[(-.891,2.275),(.891,2.275)]+[
        (.892*cos(pi*j/23.),2.299+.47*sin(pi*j/23.)) for j in range(24)],.316,.065,c=.932)
    for s in (-1,1):
        lintel.box('Limestone',s*.78,.314,.023,.166,.184,2.161,.019,c=.859)
        lintel.box('RedBrick',s*1.484,.282,.53,.628,.098,.139,.011,c=.834)
    range_house(p,q,7.648,164.744,180.,19.938,11.103,4,2,'OldBrick',True,z=-.021,posts=('Brick0','Post3','Post0','Post2','Salvage3'))
    house_line(p.sub(a=180),-.026,-176.207,-18.276,27.884,[2,9,4,12,7],412,.572,True)
    segment(p,q,(-28.783,175.226),(-26.662,182.267),h=4.237,finish='Rubble')
    segment(p,q,(-64.891,175.867),(-29.327,175.867),h=3.416,finish='Blocks')
    bed(p,q,8.115,153.553,8.318,3.183,.023)
    tree(p,'Orchard',6.775,153.394,.248,36,1.436)
    tree(p,'Shade',10.186,153.256,.249,79,1.277)
    for x in [5.316,11.177]:sitting(p,q,x,156.126,.019)
    park(p,q,-9.102,157.427,.023,3.,.821,'crates')
    stall(p,q,-22.013,157.186,182,4,'cloth')
    bed(p,q,-5.976,169.477,5.059,5.967,-.011)
    tree(p,'Fig',-5.861,169.341,.234,31,1.471)
    sitting(p,q,-9.378,169.277,-.014,90)
    fig_line(p)
    courtyard_well(p,q,-21.548,168.637,-.014,False)
    for i in range(3):
        rack_table(*inset(p,q,-14.817+i*5.482,174.972,-.028,176+i*5),i)
    # Ground plugs under the outer side of the three corridors. Stop at
    # the enclosing walls, with natural rear horizons above.
    paired(p,q)
def fig_line(p):
    """The fig and the courtyard wall share one short span. Coordinates
    follow the surveyed sloping fork of FigBark at yaw 31 and scale 1.471.
    Height here is relative to the yard floor, not to the district datum.
    """
    def cord(nodes,d=.014,v=.91):
        for a,b in zip(nodes,nodes[1:]):
            p.rod('Rope',a,b,d,n=9,c=v)
    # The section of bark at z 2.30 m is 166 by 138 mm. Its centre
    # shifts 8 cm in +X for every 10 cm up this fork.
    def wrap(t,z):
        return (-6.38+.786*z+.097*cos(t),168.766-.291*z+.086*sin(t),2.771+z)
    cord([wrap(t,-.061+.032*t/tau) for t in np.linspace(0,tau*4.4,91)],.017,.79)
    cord([wrap(t,.052-.03*t/tau) for t in np.linspace(0,tau*1.18,26)],.015)
    tail=[(-6.392,168.684,2.766),(-6.471,168.673,2.752),(-6.512,168.642,2.714),
          (-6.512,168.616,2.65),(-6.488,168.593,2.524),(-6.49,168.57,2.417)]
    cord(tail,.013,.749)
    end=(-6.414,168.639,2.742)
    cord([wrap(-1.18,.058),(-6.365,168.641,2.788),end,(-6.419,168.69,2.713),wrap(-2.,-.03)])
    for i in range(3):
        y=end[1]-.024*i
        cord([(end[0]+.031*cos(t),y,end[2]+.027*sin(t)) for t in np.linspace(0,tau,13)],.012)
    # Hand-forged eye on an embedded peg at the opposite end.
    start=(-4.541,160.753,3.273)
    p.box('Walnut',-4.541,160.663,3.138,.152,.199,.213,.018,c=.76)
    p.rod('Iron',(-4.541,160.59,3.262),(-4.541,160.79,3.262),.032,n=10)
    for j in range(2):
        x=-4.563+j*.044
        cord([(x,160.754+.045*cos(t),3.251+.046*sin(t)) for t in np.linspace(0,tau,17)],.012)
    # Use horizontal arc position so every peg sits on the cord even
    # at a difference in anchor heights. No panels in the leafy end.
    def span(u):
        x,y,z=blend(start,end,u)
        return x,y,z-1.283*u*(1.-u)
    cord([span(i/48) for i in range(49)],.012,.89)
    angle=degrees(atan2(end[1]-start[1],end[0]-start[0]))
    along=dist(start[:2],end[:2])
    a=p.sub(*start,angle)
    rng=random.Random(81487)
    for j,(m,u,w,h) in enumerate([('Flax',.171,1.129,.909),('MilkCloth',.335,1.173,1.067),
                                 ('MilkCloth',.515,1.113,.946),('Saffron',.674,.876,.702)]):
        phase=rng.uniform(0,tau)
        def pos(t,v):
            x=u+(t-.5)*w/along
            return (x*along+.019*v*sin(8*v+phase),
                    .057*sin(17*t+4*v+phase)*v**.591+.092*v**1.5,
                    span(x)[2]-start[2]-.003-h*v+.022*v*sin(17*t+phase))
        for k in range(18):
            for r in range(11):
                coords=[(i/18,l/11) for i,l in [(k,r),(k+1,r),(k+1,r+1),(k,r+1)]]
                a.face('Walnut' if j==1 and r in (1,9) else m,[pos(*q) for q in coords],.87,uv=[(x*w/6,y*h/4) for x,y in coords])
        for f in [.059,.509,.939]:
            x,y,z=pos(f,0)
            a.box('Cedar',x,0,z-.076,.027,.061,.138,.004,c=.76)
            a.box('Walnut',x,0,z+.022,.031,.067,.019,.003,c=.79)

def dyebath():
    p,q=point_pair('Vats',0,0,FLOOR_Z-.097)
    # Stave-built vats, paired rims and metal ties. A twist of yarn is
    # lowered over a rail to dry. The whole is seen from the main passage.
    for id,x,y in [(0,-26.235,162.491),(1,-26.118,165.119),(2,-26.211,172.368),(3,-25.96,174.701)]:
        a,b=inset(p,q,x,y,0,2)
        r=.792
        a.lathe('Cedar',0,0,0,[(0,.647),(.844,.773),(.932,.793),(.942,.731),(.033,.596)],n=33,c=.75,caps=False)
        for j in range(27):
            a.lathe('Wood',0,0,0,[(.003,.657),(.932,.796),(.978,.798),(.977,.73),(.94,.728)],n=2,c=a.rng.uniform(.711,.936),caps=False,a=j*360/27.,span=13.012)
        for z in [.103,.284,.713,.893]:
            a.lathe('Iron' if id%2 else 'Bronze',0,0,z,[(0,.665+.148*z),(.054,.678+.144*z),(.064,.661+.14*z)],n=31,c=.849,caps=False)
        col=[(.382,.021,.03),(.032,.119,.256),(.726,.233,.038),(.197,.05,.122)][id]
        finish('Bath'+str(id),col,.146,.15)
        a.drum('Bath'+str(id),0,0,.714,.713,.037,n=48)
        a.rod('Pine',(-.463,.073,.214),(.722,.098,1.464),.026,n=10)
        b.drum('Collision',0,0,-.144,.812,1.118,n=15)
    for y0 in [163.547,173.422]:
        a,b=inset(p,q,-27.414,y0)
        for s in [-1,1]:
            a.box('Cedar',.0,1.987*s,-.011,.114,.131,2.654,.008,c=.886,grain=3)
            b.box('Collision',0,1.987*s,-.082,.133,.151,2.781)
            a.beam('Pine',(0,1.987*s,1.81),(0,1.274*s,2.559),.089)
        a.rod('Wood',(0,-2.061,2.593),(0,2.061,2.593),.081,c=.837,n=12)
    for j in range(24):
        m=['Cinnabar','Indigo','Saffron','Mulberry'][j//6]
        a=p.sub(-27.414,163.547 if j<12 else 173.422)
        y=(j%12-5.5)*.303
        height=a.rng.uniform(.332,.677)
        top=2.593-height
        for k in range(18):
            u=(k-8.5)*.007+(.024 if j%3 else -.027)
            for t in range(26):
                def pt(v):
                    return (.129*cos(v)+.076*sin(v*2+.294*k),y+u+.047*sin(v*3+u),top+(height+.112+u)*sin(v))
                a.rod(m,pt(t*tau/26),pt((t+1)*tau/26),.006,n=4,c=.853+.087*cos(k))
        if j%4==0:p.mesh.flush()
    paired(p,q)

def silk_trade():
    silks();old_baths();workrooms();workshop_yards();dyebath();silk_visits()

def silk_visits():
    inspection('Zeuxippos',[
        stop('Milion',-127.417,115.626,-.38,8,73,1.972),
        stop('Well',-127.168,125.897,-.47,6,38,1.711,False),
        stop('_Cart',-122.13,127.17,-.46,4,37,.117,False),
        stop('Cloth',-120.983,139.244,-.464,7,57,1.542,False),
        stop('_Arch',-117.529,146.481,-.467,6,89,.176,False),
        stop('Lane',-117.437,153.229,-.477,6,4,1.501,False),
        stop('_House',-110.339,152.241,-.419,6,-3,.098,False),
        stop('End',-99.337,151.832,-.447,9,3,1.651,False),
        stop('Stalls',-87.461,152.584,-.446,2,34,1.361,False),
        stop('_Gatehouse',-79.918,150.731,-.451,8,7,.116,False),
        stop('Front',-73.327,150.739,-.451,12,21,1.244,False),
        stop('Door',-61.361,155.811,-.447,12,90,1.527,False),
        stop('Store',-61.339,164.722,-.341,3,37,1.491,False),
        stop('Through',-61.302,168.738,-.341,7,0,1.421,False),
        stop('Sample',-54.842,168.281,-.331,-19,-67,1.586,False),
        stop('Loom',-51.789,169.144,-.332,4,74,1.457,False),
        stop('Work',-42.284,168.742,-.331,6,69,1.481,False),
        stop('Vestibule',-32.837,168.766,-.331,6,-92,1.479,False),
        stop('Outside',-32.895,158.542,-.447,4,-88,1.671,False),
        stop('Return',-32.873,149.531,-.382,8,-89,1.382,False),
        stop('Church',-32.812,132.241,-.316,23,-98,1.382,False)])
    inspection('Yarns',[
        stop('Back',-29.,128.261,-.316,6,113,1.893),
        stop('Port',-32.837,138.525,-.31,5,91,1.313,False),
        stop('Lane',-32.811,153.476,-.424,3,3,1.324,False),
        stop('_Turn',-17.417,154.171,-.44,8,67,.11,False),
        stop('Arch',-17.254,157.624,-.44,7,88,1.247,False),
        stop('Fibre',-17.124,165.316,-.488,8,156,1.527,False),
        stop('Vats',-23.377,164.387,-.489,-9,134,1.379,False),
        stop('Red',-24.651,164.923,-.489,-18,-154,1.378,False)+[51.],
        stop('Wool',-24.331,170.722,-.49,11,140,1.426,False),
        stop('Sky',-13.627,172.267,-.49,13,-30,1.517,False),
        stop('Turn',-16.752,163.863,-.493,5,-94,1.261,False),
        stop('_Gate',-17.111,152.831,-.45,4,-90,.143,False),
        stop('Stoa',.452,151.277,-.45,8,-3,1.212,False),
        stop('East',20.621,150.16,-.34,4,-78,1.324,False),
        stop('Green',21.211,139.521,-.34,11,-47,1.293,False),
        stop('_Lamps',24.234,126.462,-.34,7,-64,.158,False),
        stop('Court',36.073,122.239,-.34,7,-64,1.421,False)])
    def g(t,x,y,z=None,pitch=-24,yaw=0,zoom=0,night=False):
        return stop(t,-47.125-x,168.882-y,FLOOR_Z+.068 if z==None else z,pitch,yaw+180.,1.437,True,night)+([zoom] if zoom else [])
    inspection('Shuttles',[
        g('Table',6.654,2.044,pitch=-31,yaw=99,zoom=68),
        g('Basilisk',5.862,4.423,pitch=-48,yaw=-71,zoom=42),
        g('Thread',7.119,4.652,pitch=-36,yaw=-62,zoom=39),
        g('Loom',-2.511,-2.493,pitch=-8,yaw=-154),
        g('Warp',-4.364,-2.238,pitch=-21,yaw=-114,zoom=45),
        g('Shaft',11.792,-1.783,pitch=-17,yaw=-133),
        g('Crown',9.281,.264,pitch=54,yaw=-157),
        g('Fly',4.687,-2.639,pitch=-28,yaw=-143,zoom=54),
        g('Tree',2.411,1.632,pitch=3,yaw=123,zoom=63),
        g('Roll',-1.521,2.052,pitch=-26,yaw=94,zoom=68),
        g('Warm',-3.294,.177,pitch=9,yaw=21,night=True),
        stop('West',-119.046,153.216,-.49,6,-161,1.516),
        stop('East',-115.037,158.674,-.49,11,23,1.312),
        stop('Aisle',-82.736,158.964,-.51,7,167,1.415),
        stop('Mese',-117.448,154.411,-.49,4,-88,1.615),
        stop('Augustaion',-52.251,154.503,-.46,9,-108,1.244),
        stop('Workshop',-45.862,154.821,-.45,10,93,1.377),
        stop('Night',-48.447,155.439,-.45,6,145,2.522,True,True),
        stop('Corner',-28.,154.191,-.45,3,49,1.371)])
    inspection('HouseLoom',[
        view('Balcony',-51.04,-40.824,3.06,4,-114,1.862),
        view('Room',-51.085,-43.691,3.061,-11,-164,1.333,False),
        view('Loom',-52.109,-44.182,3.061,-7,-178,1.412,False)+[59.],
        view('Detail',-52.876,-45.621,3.061,-23,150,1.574,False)+[37.]])
