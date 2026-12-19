"""Reversible fixtures for the east end. See the source register for the
accounts, the alternatives for the screen and the status of the dimensions.
Coordinates of freestanding pieces remain independent of the church import.
"""
from baptism import *
from finishes import maps,norm,noise,basis,writeimage
from fixtures import hang,standard
from marble import floor_field
import cv2
SCREEN_X=24.52
SIDE=6.57
HIGH=.156
ALTAR=33.24
RANGE=2.316
POST=4.77

def chase():
    # Hammered sheets. Sub-millimetre irregularities in the plane, specular
    # variation at seams and a few reddish traces of copper in the tarnish.
    key='Planished'
    if not (TEXTURES/(key+'_M.png')).exists():
        n=1024
        yy,xx=np.mgrid[0:n,0:n].astype('f')/n
        rng=np.random.default_rng(521059)
        dents=np.zeros((n,n),'f')
        for scale,weight in [(1,.72),(3,.33)]:
            hits=np.zeros_like(xx)
            x,y=(rng.uniform(0,n,(2,1105*scale**2))).astype('i')
            hits[y,x]=1
            torus=np.pad(hits,60,'wrap')
            d=cv2.distanceTransform((torus==0).astype('u1'),cv2.DIST_L2,cv2.DIST_MASK_PRECISE)[60:-60,60:-60]
            dents+=weight*np.cos(np.minimum(pi,d*scale*.134))
        grain=basis(n,rng)
        fine=rng.normal(size=(n,n)).astype('f')
        bruise=np.clip(-.48-.34*grain+.08*fine,0.,.55)
        marks=np.zeros((n,n),'f')
        for _ in range(1150):
            x,y=rng.uniform(0,n,2)
            angle=.6+.46*rng.normal() if rng.random()<.6 else rng.uniform(0,pi)
            d=rng.uniform(3,42)
            cv2.line(marks,(int(x),int(y)),(int(x+d*cos(angle)),int(y+d*sin(angle))),float(rng.uniform(.12,.7)),1)
        shade=.932+.019*grain+.016*fine+.026*dents-.83*bruise-.058*marks
        base=shade[:,:,None]*np.array([224,226,221])+bruise[:,:,None]*np.array([34,6,-42])
        wear=.327+.081*grain+.137*bruise+.023*dents+.042*marks
        h=.33*grain+.78*dents+.078*fine-.138*marks
        writeimage(TEXTURES/(key+'_C.png'),base)
        writeimage(TEXTURES/(key+'_N.png'),norm(h,.81))
        writeimage(TEXTURES/(key+'_M.png'),np.dstack([.989-.21*bruise,wear,.944-.58*bruise])*255.)
    maps(key,1.,.93,(.512,.512))
    clone('CarvedGold',key,[1.056,.622,.18],rough=.883,metal=.974)
    clone('Niello',key,[.061,.07,.096],rough=1.215,metal=.779)
    clone('RedSilk','Samite0',[.983,.782,.866],rough=.342)
    clone('WhiteSilk','MilkCloth',[1.041,1.012,.96],rough=.433,metal=.083)
    finish('Pearl',0xebe9ce,.234,.172)
    finish('Sapphire',0x154b7d,.185,.148)
    finish('Beryl',0x097359,.13,.107)
    finish('Garnet',0x8a1727,.136,.089)

def cabochon(p,x,z,r,stone='Garnet',y=0.):
    """Setting on the +Y face, with a rounded top, rolled bezel and collar."""
    p.rod('Niello',(x,y-.004,z),(x,y+.009,z),r*1.214,n=14)
    p.rod('CarvedGold',(x,y+.007,z),(x,y+.023,z),r*1.135,n=14)
    p.rod(stone,(x,y+.018,z),(x,y+.024,z),r*.922,n=14)
    p.round(stone,x,y+.005,z-1.02*r,r*.948,2.04*r,n=12)

def filigree(p,h,b=.061,metal='CarvedGold',stem=1.,rim=True):
    """Cross pattée in the XZ plane. Lower limb can be lengthened."""
    a=.119*h
    w=.236*h
    l=stem*h
    tips=[(-w,h),(w,h),(a,.174*h),(h,w),(h,-w),(a,-.153*h),(w,-l),(-w,-l),
          (-a,-.153*h),(-h,-w),(-h,w),(-a,.174*h)]
    p.profile(metal,tips,0,b,c=.949)
    if rim:
        p.profile('Niello',[(x*.896,z*.896) for x,z in tips],0,b+.008,c=.871)
        p.profile(metal,[(x*.809,z*.809) for x,z in tips],0,b+.014,c=.999)
    return tips

def facing(p,h=.41,metal='Planished',colour='Garnet',ring=True):
    if ring:
        for m,r,t in [(metal,h*1.102,.036),('Niello',h*1.006,.044),('CarvedGold',h*.916,.055),(metal,h*.848,.064)]:
            p.rod(m,(0,-.024,0),(0,t,0),r,n=40)
        p.arch('CarvedGold',0,.046,0,h*.989,.026,.014,n=36,start=2,span=356)
    filigree(p.sub(y=.068),h*.67,.038,'CarvedGold')
    cabochon(p,0,0,h*.144,colour,.079)

def boss():
    p=Frame(Piece('RoundelChased',df=False))
    facing(p,.311)
    for i in range(16):
        a=tau*i/16
        p.round('Pearl',.292*cos(a),.058,.292*sin(a)-.0135,.0135,n=8)
    for i in range(4):
        a=tau*(i+.5)/4
        p.rod('Niello',(.176*cos(a),.061,.176*sin(a)),(.176*cos(a),.071,.176*sin(a)),.027,n=10)
        p.rod('CarvedGold',(.176*cos(a),.069,.176*sin(a)),(.176*cos(a),.078,.176*sin(a)),.019,n=10)
    p.mesh.save(False)
    p=Frame(Piece('TreeCross',df=False))
    filigree(p,.691,.096,stem=1.506)
    for angle in (0,180):
        a=p.sub(a=angle)
        for i,(x,z) in enumerate([(0,0),(.571,0),(-.571,0),(0,.572),(0,-.917)]):
            cabochon(a,x,z,.089 if i==0 else .059,['Garnet','Sapphire','Beryl'][i%3],.053)
        for x,z in [(0,1),(0,-1),(1,0),(-1,0)]:
            for j in range(1,6 if z==-1 else 4):
                p1=.146*j
                a.round('Pearl',p1*x,.055,p1*z-.029,.029,n=10)
    p.mesh.save(False)

def frond():
    p=Frame(Piece('CalyxLeaf',df=False))
    # Slightly concave chased acanthus tongue with five pairs of lobes.
    def shape(i,t):
        a=i/12.
        w=(.055+.078*sin(a*pi))*(.717+.284*cos(pi*i))*min(1.,(1-a)*4+.03)
        return (w*t,.138*a-.035*sin(pi*a)+.077*a**6+.034*t*t,.453*a-.078*a**8)
    for i in range(12):
        for j in range(-2,2):
            u=j*.5
            points=[shape(i,u),shape(i+1,u),shape(i+1,u+.5),shape(i,u+.5)]
            p.face('CarvedGold',points,c=.82+.113*(abs(j)%2))
            p.face('Planished',list(reversed(points)),c=.689)
        p.rod('Planished',shape(i,0.),shape(i+1,0.),.009,n=6)
    p.mesh.save(False)

def pillar():
    p=Frame(Piece('RevettedPost'))
    p.box('Niello',0,0,0,.642,.642,.073,.012)
    p.box('Planished',0,0,.049,.602,.602,.122,.017)
    p.lathe('Planished',0,0,.166,[(0,.273),(.04,.279),(.07,.251),(.091,.238),(.131,.23),(.169,.242),(.196,.237),(.215,.199),
        (.254,.202),(.821,.204),(1.471,.202),(2.213,.196),(3.07,.18),(3.792,.164),(3.825,.184),(3.876,.182),(3.919,.163)],36)
    p.lathe('Planished',0,0,4.068,[(0,.174),(.041,.209),(.058,.182),(.211,.213),(.401,.319),(.449,.342),(.488,.341),(.513,.322)],24)
    for z,r,t in [(.213,.276,.021),(.348,.242,.014),(.442,.202,.011),(1.089,.206,.013),(1.229,.205,.013),(3.899,.167,.01),(3.946,.172,.011),(4.071,.181,.012),(4.131,.199,.014),(4.495,.322,.016),(4.576,.338,.02)]:
        p.ring('CarvedGold',0,0,z,r,t,32,7)
    # Seams in the plate and narrow inlaid bands.
    for z,r in [(1.1,.205),(1.981,.201),(2.868,.191),(3.885,.168)]:
        p.drum('Niello',0,0,z,r,.011,n=30)
    for j in range(12):
        a=p.sub(a=30*j)
        for z,r in [(1.157,.202),(4.523,.344)]:
            a.round('CarvedGold',0,r,z-.026,.026,n=9)
        if j%3==0:
            a.box('Planished',0,.298,4.516,.594,.117,.123,.027)
            for s in (-1,1):
                a.rod('CarvedGold',(s*.256,.23,4.553),(s*.256,.361,4.553),.088,n=19)
                a.rod('Niello',(s*.256,.35,4.553),(s*.256,.365,4.553),.059,n=14)
                a.rod('Planished',(s*.256,.363,4.553),(s*.256,.369,4.553),.043,n=14)
            cabochon(a,0,4.552,.049,'Beryl',.352)
    p.box('Planished',0,0,4.599,.731,.731,.086,.019)
    p.box('Niello',0,0,4.677,.691,.691,.043,.011)
    p.box('CarvedGold',0,0,4.714,.784,.784,POST-4.714,.01)
    p.mesh.save(False)

def post(p,q):
    p.instance('RevettedPost',limit=103.)
    for j in range(12):
        p.sub(a=30*j).instance('CalyxLeaf',0,.183,4.132,0,.919,limit=37.)
    q.box('Collision',0,0,-.06,.528,.528,POST)


def arm(p,horizontal=.381):
    # A two-sided candlestick, branched below a third light.
    p.lathe('Planished',0,0,0,[(0,.164),(.057,.157),(.114,.089),(.134,.054),(.256,.026),(.294,.082),(.366,.078),(.399,.039),(.914,.022),(.946,.047),(.99,.041)],16)
    for i in range(-1,2):
        x=i*horizontal
        z=.995-.292*abs(i)
        if i:
            last=(0,0,.441)
            for j in range(1,13):
                t=j/12.
                tip=(x*(.5-.5*cos(t*pi)),0,.441+.206*t+.056*t**3-.081*sin(pi*t))
                p.rod('Planished',last,tip,.019,n=8)
                last=tip
            p.round('CarvedGold',x*.5,0,.423,.053,.089,n=9)
        p.lathe('CarvedGold',x,0,z-.018,[(0,.034),(.038,.031),(.067,.07),(.08,.09),(.099,.105),(.107,.081),(.079,.044),(.071,.03)],14)
        p.drum('Fit_Wax',x,0,z+.05,.033,.185,12,b=.005)
        p.round('Fit_Flame',x,0,z+.231,.018,.078,n=8)
def frames():
    p=Frame(Piece('TriCandle',df=False))
    arm(p)
    p.mesh.save(False)
    # A single sheet on each panel, with cast lugs, bosses, and niello inlay.
    p=Frame(Piece('TemplonPanel'))
    for material,z,w,d,h in [('Niello',.01,2.335,.248,1.048),('Planished',.168,2.197,.264,.849),
                    ('CarvedGold',.029,2.4,.371,.073),('Planished',.1,2.38,.321,.091),
                    ('Planished',1.006,2.38,.312,.104),('CarvedGold',1.116,2.38,.333,.047),('Planished',1.157,2.39,.382,.069)]:
        p.box(material,0,0,z,w,d,h,.011)
    for side in (0,180):
        f=p.sub(a=side)
        for s in (-1,1):
            a=f.sub(s*.805)
            for m,w in [('Niello',.021),('CarvedGold',.014)]:
                y=.134 if m=='Niello' else .15
                for sx in (-1,1):
                    a.beam(m,(0,y,.229),(sx*.221,y,.603),w,.011)
                    a.beam(m,(0,y,.967),(sx*.221,y,.603),w,.011)
                    a.beam(m,(-.242,y,.605),(0,y,.605+sx*.258),w,.011)
                    a.beam(m,(.242,y,.605),(0,y,.605+sx*.258),w,.011)
                a.box(m,0,y,.565,.079,w,.079,.005)
            f.box('CarvedGold',.52*s,.144,.219,.031,.026,.765,.004)
            for x in (.43,.527):
                for dz in (.257,.947):
                    f.round('CarvedGold',s*x,.141,dz-.019,.019,n=8)
            for m,y,w in [('Niello',.134,.022),('CarvedGold',.15,.012)]:
                f.box(m,0,y,.608+s*.365-w*.5,2.2,.015,w,.003)
            f.rod('CarvedGold',(s*.81,.133,.603),(s*.81,.153,.603),.068,n=19)
            cabochon(f,s*.81,.603,.039,'Beryl',.147)
            for j in range(9):
                f.round('Planished',s*(.086+j*.115),.162,1.072,.023,n=7)
        for z in (.1,1.086):f.box('Niello',0,.156,z,2.151,.016,.017,.003)
    p.mesh.save(False)
    # Half doors, shown folded into the openings.
    p=Frame(Piece('HolyDoor'))
    for x in (-.611,.611):
        p.box('CarvedGold',x,0,.016,.084,.114,1.668,.011)
        p.round('Planished',x,0,1.635,.065,.138,n=12)
    for i in range(11):
        p.box('Cedar',.112*(i-5),0,.067,.111,.071,1.429,.003,grain=3)
    p.box('Planished',0,0,.09,1.224,.094,1.421,.011)
    for z in [.053,.91,1.476]:
        p.box('Niello',0,0,z,1.25,.127,.088,.008)
        p.box('CarvedGold',0,0,z+.029,1.25,.138,.032,.007)
        for i in range(-6,7):
            for yy in [-.068,.068]:p.round('Planished',i*.094,yy,z+.034,.014,n=7)
    for s in [0,180]:
        a=p.sub(a=s)
        for i in (-1,1):
            for j in (-1,1):
                a.beam('Niello',(.329*i,.048,1.06),(.329*i+j*.19,.048,1.257),.023,.015)
                a.beam('Niello',(.329*i,.048,1.448),(.329*i+j*.19,.048,1.257),.023,.015)
            a.rod('CarvedGold',(.329*i,.041,1.255),(.329*i,.061,1.255),.094,n=17)
            filigree(a.sub(.329*i,.067,1.255),.072,.019,'Niello',rim=False)
        a.rod('CarvedGold',(0,.036,1.245),(0,.079,1.245),.064,n=18)
        a.arch('CarvedGold',0,.086,1.216,.068,.021,.019,n=18,span=358)
        a.rod('Niello',(0,.067,1.276),(0,.097,1.276),.037,n=12)
        for i in (-1,1):
            a.box('Niello',.493*i,.042,.192,.047,.023,.69,.006)
            for j in range(4):
                a.round('CarvedGold',i*.493,.056,.277+.154*j,.018,n=8)
    p.mesh.save(False)

def leafset(p,q,w):
    # Front axis at +Y, hinges open inwards. Keep the collision envelope
    # within the visual brass strips, including the inward-projecting leaf.
    span=(w-.48)*.49
    for s in (-1,1):
        x=s*(w*.5-.237)
        y=-.148
        a=85.*s
        f=p.sub(x,y,.031,a).sub(-s*span*.5)
        g=q.sub(x,y,.031,a).sub(-s*span*.5)
        f.instance('HolyDoor',k=(span/1.311,1.,1.),limit=90.)
        g.box('Collision',0,0,0,span,.145,1.654)
        for d in (0,180):f.instance('RoundelChased',0,.049 if d==0 else -.049,.532,d,.881,limit=42.)
        for z in (.201,1.398):
            p.drum('CarvedGold',x,y,z,.05,.171,n=14)
            p.rod('Niello',(x,y,z+.076),(x+s*.165,-.02,z+.076),.036,n=8)

def architrave(p,q,xs,entry):
    """A line of evenly framed panels with a single passage."""
    for j,(l,r) in enumerate(zip(xs,xs[1:])):
        half=(l+r)*.5
        w=r-l
        f=p.sub(half)
        g=q.sub(half)
        if j==entry:
            leafset(f,g,w)
        else:
            f.instance('TemplonPanel',k=(w/2.48,1.,1.),limit=99.)
            for angle in (0,180):
                f.sub(a=angle).instance('RoundelChased',0,.13,.598,0,1.05,limit=49.)
            g.box('Collision',0,0,-.05,w,.326,1.279)
        for m,z,d,h in [('Planished',0,.617,.134),('CarvedGold',.128,.73,.073),('Niello',.197,.583,.131),
                         ('Planished',.281,.578,.342),('Niello',.622,.611,.067),('Planished',.68,.738,.12),('CarvedGold',.791,.813,.057)]:
            f.box(m,0,0,z+POST,w-.003,d,h,.008,c=.93)
        for a in (0,180):
            face=f.sub(a=a)
            n=4 if w>2.65 else 3
            if w<2.4:n=2
            for k in range(n):
                xx=(k-(n-1)*.5)*w/n
                face.instance('RoundelChased',xx,.291,POST+.444,0,.56,limit=79.)
            for k in range(n+1):
                xx=(k-n*.5)*w/n
                if k==n and j<len(xs)-2:continue
                for t in [-1,1]:
                    face.beam('CarvedGold',(xx-.112,.291,POST+.447),(xx,.291,POST+.447+.115*t),.021,.019)
                    face.beam('CarvedGold',(xx+.112,.291,POST+.447),(xx,.291,POST+.447+.115*t),.021,.019)
                face.rod('Garnet',(xx,.282,POST+.447),(xx,.307,POST+.447),.041,n=12)
        if j!=entry or len(xs)<6:f.instance('TriCandle',0,0,POST+.844,limit=79.)
        hang(f,0,.289,POST,2.846 if j==entry else 2.327,'Lamp_SilverDish',.861 if j==entry else .55,.931)
    # Keep the tops seated at the corners.
    for x in (xs[0],xs[-1]):
        p.box('Planished',x,0,POST,.594,.594,.801,.017)
        p.box('CarvedGold',x,0,POST+.785,.796,.796,.062,.013)
    for x in xs:
        if len(xs)==4 and x==0.:continue
        p.instance('TriCandle',x,0,POST+.845,90.,.928,limit=64.)

def partition():
    p,q=point_pair('GreatTemplon',SCREEN_X,0,HIGH,90)
    xs=[-SIDE,-4.105,-1.643,1.643,4.105,SIDE]
    for x in xs:post(p.sub(x),q.sub(x))
    architrave(p,q,xs,2)
    for s in (-1,1):
        angle=-90.*s
        a=p.sub(SIDE*s,0,0,angle)
        b=q.sub(SIDE*s,0,0,angle)
        mid=[0,2.427,4.93,7.366]
        positions=[s*t for t in mid]
        for u in positions[1:]:post(a.sub(u),b.sub(u))
        architrave(a,b,sorted(positions),1)
        # A low return up to the projecting masonry of the apse.
        a.box('Planished',s*7.338,.414,.031,.259,.946,1.08,.018)
        b.box('Collision',s*7.338,.418,0,.239,.957,1.113)
        a.box('CarvedGold',s*7.338,.438,1.102,.293,.962,.046,.007)
    p.drum('CarvedGold',0,0,POST+.826,.238,.203,n=24,top=.112)
    p.instance('TreeCross',0,0,POST+2.068,0,1.053,limit=100.)
    paired(p,q)


def pavement():
    p,q=point_pair('BemaFloor')
    front=SCREEN_X-.576
    width=SIDE+.456
    import apse
    end=apse.X+.104
    length=end-front
    cx=.5*(front+end)
    q.slab('Collision',cx,0,HIGH,length,width*2,.342)
    p.slab('Proconnesian',cx,0,HIGH-.022,length,width*2,.237,.016,c=.88)
    for z,r in [(HIGH-.014,.071),(HIGH-.047,.035)]:
        p.box('Chalk' if z>HIGH-.02 else 'Black',front,0,z-.013,r,2*width,.018,.006,c=.864)
    for side in (-1,1):
        u=p.sub(cx,side*(width-.327),HIGH,0 if side==1 else 180.)
        u.slab('Proconnesian',0,.131,-.004,length,.391,.153,.016,chip=.646)
        u.slab('Black',0,-.119,-.008,length,.172,.073,.008)
        u.slab('Giallo',0,-.119,-.005,length,.116,.073,.008)
        u.slab('RedMarble',0,-.119,-.001,length,.069,.073,.008)
    floor_field(p,front+.027,end,-width+.514,width-.514,HIGH-.004,1.48,2.173)
    for x,dx in [(SCREEN_X,1.01),(ALTAR,5.709)]:
        a=p.sub(x,0,HIGH)
        for j,(m,d) in enumerate([('Niello',0.),('Planished',.066),('Giallo',.119),('Black',.162),('Verde',.227)]):
            a.slab(m,0,0,.002+j*.003,dx-d,6.135-d,.093,.004,c=.941)
        if dx>2.:
            a.slab('Proconnesian',0,0,.018,dx-.439,5.713,.082,.007,c=.836)
            for k in range(4):
                g=a.sub(a=k*90.)
                for m,t,d in [('Niello',.024,.647),('Giallo',.027,.572),('RedMarble',.03,.486)]:
                    g.drum(m,0,1.744,.009,d,t-.009,30,b=.003)
                for i in range(-4,5):
                    a1=g.sub(i*.471,2.598,.02,45)
                    a1.slab('Black',0,0,.006,.218,.218,.032,.003)
                    a1.slab('Porphyry' if i%2 else 'Verde',0,0,.009,.172,.172,.032,.003)
        else:
            for j in range(-4,5):
                a1=a.sub(0,.622*j,.015,45.)
                a1.slab('Proconnesian',0,0,.006,.406,.406,.041,.003,c=.934)
                a1.drum('Planished',0,0,-.017,.178,.029,24)
    # D-shaped end, lapping the bottom riser of the existing synthronon.
    rad=4.478
    p.lathe('MarbleCut',apse.X,0,0,[(.004,rad),(HIGH-.008,rad),(HIGH-.008,0.)],50,caps=False,a=-90.,span=180.)
    q.lathe('Collision',apse.X,0,0,[(-.262,rad),(HIGH-.002,rad),(HIGH-.002,0.)],30,caps=False,a=-90.,span=180.)
    p.ring('Verde',apse.X,0,HIGH-.026,3.978,.053,n=70,a=-90.,span=180.)
    paired(p,q)

def finial():
    p=Frame(Piece('SilverFlambeau',df=False))
    # The silver lights at the corners are reflective emblems, not flames.
    p.lathe('Planished',0,0,0,[(0,.168),(.052,.191),(.071,.138),(.128,.086),(.187,.129),(.229,.179),(.282,.244),(.359,.303),
         (.444,.327),(.465,.362),(.49,.36),(.513,.313),(.433,.279),(.367,.241),(.342,.148),(.352,.083),(1.06,.068),(1.133,.032),(1.188,.0)],29)
    for z,r in [(.049,.182),(.198,.14),(.441,.323),(.502,.33),(.999,.073)]:
        p.ring('CarvedGold',0,0,z,r,.011,n=25)
    for i in range(12):
        a=p.sub(a=i*30.)
        a.rod('CarvedGold',(0,.103,.164),(0,.315,.393),.014,n=6)
    p.mesh.save(False)

def crowns():
    p=Frame(Piece('HangingCrown',df=False))
    p.lathe('CarvedGold',0,0,0,[(0,.329),(.189,.339),(.191,.313),(.001,.298),(0,.329)],40,caps=False)
    p.lathe('Niello',0,0,0,[(.036,.332),(.149,.34)],40,caps=False)
    for z in [.004,.037,.149,.191]:
        p.ring('CarvedGold',0,0,z,.332 if z<.1 else .337,.011,n=40)
    for j in range(24):
        a=p.sub(a=15.*j)
        if j%2==0:
            cabochon(a,0,.092,.049,['Garnet','Beryl','Sapphire'][j//2%3],.333)
            a.round('Pearl',0,.336,.148,.018,n=9)
            a.round('Pearl',0,.336,.008,.016,n=9)
        else:
            a.box('CarvedGold',0,.333,.038,.029,.021,.104,.006)
            a.round('Pearl',0,.347,.073,.019,n=8)
        if j%2==0:
            h=.384 if j%6==0 else .278
            a.rod('CarvedGold',(0,.321,.004),(0,.321,.008-h),.006,n=6)
            for i in range(3):
                a.round('Pearl',0,.321,-.049-h*i*.284,.019,n=8)
            a.round('CarvedGold',0,.321,-h,.028,n=10)
            a.round('Garnet' if j%4 else 'Beryl',0,.321,-h-.093,.03,.108,n=10)
        if j%8==0:
            low=(0,.321,.181);high=(0,0,.736)
            a.rod('CarvedGold',low,high,.008,n=6)
            for i in range(6):a.round('Pearl',*blend(low,high,i/6.),.021,n=8)
    p.round('CarvedGold',0,0,.717,.05,n=12)
    p.mesh.save(False)

def suspension(p,x,y,z,ceil,k=1.,angle=0.):
    p.instance('HangingCrown',x,y,z,angle,k,limit=63.)
    h=z+.746*k
    p.rod('CarvedGold',(x,y,h),(x,y,ceil),.0087,n=8)
    for j in range(1,round((ceil-h)*2.81)):
        p.round('CarvedGold',x,y,h+.345*j,.018,n=9)

def veil():
    """Half a curtain woven on one material grid. Under gathering the upper
    edge settles under individual rings and the lower pleats fan out again.
    """
    p=Frame(Piece('TiedSilk',df=False))
    height=4.018
    xs=36;rows=46
    def pt(u,v):
        t=max(.0,min(1.,v/.618))
        box=.5+.5*cos(pi*t)
        w=.241+.933*box+.379*max(0.,v-.618)/.382
        t2=tau*(u*5.5+.125*v+.04*sin(v*5.7+u*5.01))
        hem=sin(7.08*u+3.1)+.44*sin(3.5*u+4.)+.48*sin(t2)
        x=u*w+.063+.051*sin(v*10.2)+.032*sin(t2+.97)*sin(pi*v)+.053*v
        y=.012+.122*sin(pi*v)*(.16+u)-.112*sin(tau*v-1.35)*sin(pi*v)+(.069-.04*exp(-((v-.618)/.112)**2))*sin(t2)
        z=-v*height+.083*hem*v**8-.026*(1.-cos(10*pi*u))*(1-v)**6
        return (x,y,z)
    P=[[pt(i/xs,j/rows) for j in range(rows+1)] for i in range(xs+1)]
    normals=[]
    for i in range(xs+1):
        line=[]
        for j in range(rows+1):
            a=minus(P[min(xs,i+1)][j],P[max(i-1,0)][j])
            b=minus(P[i][min(rows,j+1)],P[i][max(j-1,0)])
            line.append(unit(cross(a,b)))
        normals.append(line)
    for i in range(xs):
        for j in range(rows):
            pts=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            gold=i in (1,2,xs-3,xs-2) or j in (1,2,rows-4,rows-3)
            seam=i in (0,xs-1) or j in (0,rows-1)
            m='Cinnabar' if seam else 'GoldBand' if gold else 'RedSilk'
            uv=[(x/xs*2.71,(y/rows)*4.105+.106*x/xs) for x,y in pts]
            if gold:
                if i in (1,2,xs-3,xs-2):uv=[(y/rows*7.,(x-min(i,xs-3))*.5) for x,y in pts]
                else:uv=[(x/xs*3.,(y-min(j,rows-4))*.5) for x,y in pts]
            p.face(m,[P[x][y] for x,y in pts],.916,uv,[normals[x][y] for x,y in pts])
    for j in range(6):
        x,y,z=pt(j/5.,0)
        a=p.sub(x,0,.024,90.)
        a.arch('CarvedGold',0,0,0,.061,.014,.012,n=18,span=357.)
        p.rod('CarvedGold',(x,0,-.018),(x,y,z-.04),.009,n=6)
    x,y,z=pt(.52,.618)
    p.ring('CarvedGold',x,.121,z,.193,.02,24,7)
    p.ring('CarvedGold',x,.121,z+.041,.194,.018,24,7)
    for s in (-1,1):
        base=(x,.305,z);end=(x+.016+.041*s,.302,z-.266-.087*s)
        p.rod('CarvedGold',base,end,.014,n=7)
        p.round('Garnet',*end,.029,.062,n=9)
        p.lathe('CarvedGold',*end,[(-.137,.042),(-.094,.036),(-.036,.029),(-.009,.04),(.02,.013)],12)
    p.mesh.save(False)


def ciborium():
    p,q=point_pair('HighCiborium',ALTAR,0,HIGH+.02,90)
    # A vault made of four narrow silver arches framing an inner canopy.
    b=RANGE
    spring=POST
    top=POST+2.481
    r=b-.237
    for s in (-1,1):
        for t in (-1,1):
            post(p.sub(s*b,t*b),q.sub(s*b,t*b))
            p.instance('SilverFlambeau',s*b,t*b,top+.198,limit=87.)
            if s<0:
                standard(p,q,s*(b+.618),t*b,.011,-45.,1.723)
    for i in range(4):
        a=p.sub(a=i*90).sub(y=b)
        a.spandrel('Planished',0,0,spring,r,.421,top,n=39,rise=2.066)
        a.arch('Niello',0,0,spring,r-.004,.442,.242,.92,39,rise=2.06)
        a.arch('Planished',0,0,spring,r+.048,.457,.145,.943,39,rise=2.106)
        for rad in [r-.013,r+.186]:a.arch('CarvedGold',0,0,spring,rad,.493,.038,n=45)
        for j in range(1,32):
            v=pi*j/32
            x,z=(r+.118)*cos(v),spring+(r+.096)*sin(v)
            a.rod('CarvedGold',(x,.213,z),(x,.243,z),.052,n=15)
            a.rod('Beryl' if j%2 else 'Garnet',(x,.241,z),(x,.256,z),.033,n=11)
        for s in (-1,1):
            a.box('Planished',s*(b-.016),0,spring,.524,.442,top-spring,.008)
            a.instance('RoundelChased',s*1.833,.211,top-.491,0,1.239,limit=68.)
            # Silk starts beyond the shaft. Opposing sides on separate rails.
            a.instance('TiedSilk',s*(b-.184),-.057,POST-.337,180 if s>0 else 0,k=1.031,limit=92.)
        for y0 in (-.114,0.):
            a.rod('CarvedGold',(-b,y0,POST-.313),(b,y0,POST-.313),.038,n=14)
        for m,d,z,h in [('Niello',.589,-.135,.161),('CarvedGold',.656,-.067,.071),
                        ('Planished',.727,0,.148),('CarvedGold',.742,.139,.062)]:
            a.box(m,0,0,top+z,2*b+d-.008,d,h,.011,c=.924)
        for j in range(15):a.instance('CalyxLeaf',(j-7)*.305,.312,top+.159,0,.728,limit=67.)
        for j in (-1,1):
            # Keep the pendants in front of the pleats, with the top of
            # each drop on a projecting bracket under the silver arch.
            a.rod('CarvedGold',(j*1.104,.074,spring+1.82),(j*1.104,.554,spring+1.714),.022,n=9)
            suspension(a,j*1.104,.533,3.825-.192*j,spring+1.719,.808,11.*i)
        a.instance('RoundelChased',0,.243,top-.212,0,.909,limit=75.)
    # Octagonal panels on a timber deck with a circular underside.
    base=top+.192
    p.box('Cedar',0,0,top-.198,4.622,4.622,.394,.021)
    p.drum('CarvedGold',0,0,top-.214,2.131,.103,64)
    p.drum('Niello',0,0,top-.218,2.075,.103,64)
    p.drum('Planished',0,0,top-.226,2.038,.103,64)
    for j in range(12):
        a=p.sub(a=30.*j)
        a.drum('CarvedGold',0,1.712,top-.236,.221,.084,n=20)
        a.drum('Sapphire',0,1.712,top-.24,.156,.046,n=18)
        a.ring('CarvedGold',0,1.712,top-.231,.169,.019,n=23)
    p.lathe('Planished',0,0,base,[(0,2.758),(.196,2.781),(.284,2.526),(.358,2.517),(4.111,.127)],
             n=8,smooth=False,a=22.5)
    for z,r0,t,m in [(.197,2.792,.054,'CarvedGold'),(.257,2.628,.078,'Niello'),(.363,2.503,.123,'CarvedGold')]:
        p.lathe(m,0,0,base,[(z,r0),(z+t,r0-.045)],n=8,smooth=False,caps=False,a=22.5)
    for i in range(8):
        a=p.sub(0,0,base,i*45+22.5)
        a.rod('CarvedGold',(2.54,0,.366),(.092,0,4.213),.063,n=12)
        a.rod('Niello',(2.462,.074,.343),(.096,.031,4.137),.037,n=10)
        a.rod('Niello',(2.462,-.074,.343),(.096,-.031,4.137),.037,n=10)
        for j in range(6):
            angle=22.5+(j-2.5)*6.82
            a.sub(a=angle).instance('CalyxLeaf',0,-2.322,.344,180.,1.63,limit=74.)
    p.lathe('Planished',0,0,base+4.04,[(.0,.137),(.157,.241),(.213,.317),(.281,.426),(.326,.422),(.361,.32)],28)
    for j in range(12):p.sub(a=30*j).instance('CalyxLeaf',0,.16,base+4.179,0,1.322,limit=88.)
    p.round('Planished',0,0,base+4.353,.379,.743,n=28)
    p.ring('CarvedGold',0,0,base+4.725,.372,.023,n=32)
    p.instance('TreeCross',0,0,base+6.141,k=1.252,limit=108.)
    # Three tiers of ex-votos and a central crown.
    for j in range(8):
        a=p.sub(a=45.*j+22.5)
        suspension(a,0,1.486,4.603+(.408 if j%2 else 0.),top-.201,1.071,j*11.)
    suspension(p,0,0,3.884,top-.217,1.866)
    p.instance('TreeCross',0,0,2.489,0,.661,limit=77.)
    p.rod('CarvedGold',(0,0,2.881),(0,0,5.203),.011,n=8)
    # A bird with folded wings and a gold tail hanging below the centre.
    p.round('CarvedGold',0,0,3.309,.104,.264,n=15)
    p.round('CarvedGold',0,.087,3.495,.063,.126,n=12)
    p.rod('CarvedGold',(0,.137,3.537),(0,.205,3.524),.016,n=9)
    for s in (-1,1):
        for i in range(5):
            p.rod('CarvedGold',(s*.051,.011,3.494),(s*(.217+i*.013),-.044-i*.037,3.421+.017*i),.024,n=8)
    for side in (-1,1):
        lamp(p.pt(side*1.796,.02,2.619),'Oil',27,489,2530)
    paired(p,q)


def gospel():
    p=Frame(Piece('Altargospel',df=False))
    for z in [.0,.092]:
        p.box('LeatherRed',0,0,z,.312,.405,.021,.004)
        p.box('CarvedGold',0,0,z+.014,.306,.399,.012,.004)
    p.box('Uncut',-.004,0,.021,.298,.388,.074,.011)
    p.box('LeatherRed',-.15,0,.015,.03,.403,.081,.009)
    for z in np.linspace(.023,.092,22):
        p.box('CarvedGold',0,0,z,.296+p.rng.uniform(-.004,.003),.389+p.rng.uniform(-.002,.005),.001,.0004,c=p.rng.uniform(.59,.869))
    p.box('Niello',0,0,.116,.277,.377,.007,.003)
    for a in [0.,180.]:
        q=p.sub(a=a)
        for x in (-.107,.107):
            q.box('CarvedGold',x,.153,.121,.051,.051,.01,.004)
            q.round('Garnet',x,.153,.127,.022,.022,n=12)
        for i in range(8):
            q.round('Pearl',.132,(i-3.5)*.03,.119,.006,n=7)
        for i in range(5):
            q.round('Pearl',.026*(i-2),.176,.119,.006,n=7)
        q.box('CarvedGold',0,.091,.121,.032,.167,.009,.003)
        q.box('CarvedGold',.066,0,.121,.124,.031,.009,.004)
        for j in range(4):
            q.round('Beryl',0,.058+.03*j,.126,.012,.014,n=8)
    p.drum('CarvedGold',0,0,.12,.047,.014,n=20)
    p.round('Sapphire',0,0,.124,.036,.031,n=14)
    p.mesh.save(False)

def cup():
    p=Frame(Piece('GoldVessel',df=False))
    p.lathe('CarvedGold',0,0,0,[(0,.09),(.011,.099),(.021,.071),(.046,.045),(.077,.031),(.091,.042),(.12,.046),(.137,.033),
            (.142,.033),(.157,.061),(.205,.104),(.266,.123),(.309,.124),(.315,.119),(.278,.115),(.225,.104),(.197,.081),(.176,.058),(.171,0)],32)
    p.ring('Niello',0,0,.107,.044,.006,n=20)
    p.ring('Niello',0,0,.257,.119,.009,n=36)
    for j in range(12):
        a=p.sub(a=30*j)
        cabochon(a,0,.257,.017,['Sapphire','Garnet'][j%2],.111)
        a.round('Pearl',0,.037,.083,.013,n=9)
        a.rod('CarvedGold',(0,.042,.146),(0,.096,.211),.006,n=6)
    for d in (0,180):
        a=p.sub(a=d)
        knots=[(.117,.284),(.151,.287),(.177,.27),(.17,.231),(.157,.2),(.13,.18),(.08,.176)]
        for u,v in zip(knots,knots[1:]):a.rod('CarvedGold',(u[0],0,u[1]),(v[0],0,v[1]),.009,n=8)
    p.mesh.save(False)

def table():
    p,q=point_pair('HolyTable',ALTAR,0,HIGH+.02,90)
    size=1.725
    q.box('Collision',0,0,-.071,size,size,1.213)
    for s,t in product((-1,1),repeat=2):
        a=p.sub(s*.687,t*.687,0.)
        a.lathe('CarvedGold',0,0,0,[(.0,.14),(.05,.131),(.078,.096),(.164,.073),(.189,.089),(.25,.067),(.761,.064),(.789,.071),(.831,.113),(.953,.146)],24)
        for j in range(6):
            b=a.sub(a=60*j)
            b.rod('CarvedGold',(0,.075,.246),(0,.065,.796),.009,n=8)
            cabochon(b,0,.863,.027,'Sapphire',.112)
    p.box('CarvedGold',0,0,.932,size,size,.123,.017)
    p.box('Niello',0,0,.967,size+.007,size+.007,.049,.012)
    for i in range(4):
        a=p.sub(a=i*90)
        a.box('CarvedGold',0,size*.5,.926,size+.026,.041,.026,.006)
        for j in range(16):
            cabochon(a,(j-7.5)*.103,.995,.027,['Pearl','Garnet','Beryl'][j%3],size*.5+.001)
    # A white cloth over the table with four dropping panels. No perfectly
    # planar duplicated surfaces near the polished top.
    p.box('WhiteSilk',0,0,1.048,size+.037,size+.037,.017,.007)
    for i in range(4):
        a=p.sub(a=90*i)
        def fall(u,v):
            x=(u-.5)*(size+.012)
            return x,.882+.099*v+.026*v*sin(u*35.+sin(v*3.03)),1.064-v*(.686+.028*sin(u*14.)+.018*cos(u*35.))
        for k in range(40):
            for j in range(12):
                m='WhiteSilk'
                if k in (1,38) or j in (9,10):m='GoldBand'
                if (19<=k<=20 and 1<=j<=7) or (14<=k<=25 and j==3):m='RedSilk'
                if (k in (5,34) and j in (6,7)) or ((5<=k<=8 or 31<=k<=34) and j==7):m='RedSilk'
                ij=[(k,j),(k+1,j),(k+1,j+1),(k,j+1)]
                a.face(m,[fall(u/40.,v/12.) for u,v in ij],.964,[(u/12.,v/12.) for u,v in ij])
        for k in range(42):
            x,y,z=fall((k+.5)/42.,1.)
            a.rod('WhiteSilk',(x,y,z+.006),(x,y+.004,z-.042-.013*sin(k)),.003,n=6)
    p.instance('Altargospel',-.258,.252,1.066,-4.,1.313,limit=44.)
    p.instance('GoldVessel',.39,-.039,1.064,7.,1.275,limit=58.)
    p.lathe('CarvedGold',-.184,-.338,1.065,[(.0,.126),(.03,.106),(.039,.153),(.08,.224),(.092,.259),(.097,.244),(.073,.201),(.058,.127),(.057,0)],38)
    p.ring('Niello',-.184,-.338,1.142,.207,.009,n=32)
    p.ring('CarvedGold',-.184,-.338,1.156,.238,.006,n=38)
    # The ordinary screen and canopy crosses are separate from this relic.
    from staurotheke import staurotheke
    p.lathe('CarvedGold',0,-.691,1.065,[(0,.154),(.036,.165),(.065,.076),(.095,.056),(.346,.024),(.366,.062),(.429,.071)],22)
    staurotheke(p)
    paired(p,q)


def bema_visits():
    inspection('RelicStudy',[
        stop('Approach',31.893,.026,HIGH,1.,-1.,2.8),
        stop('Object',31.893,.026,HIGH,1.,-1.,3.6),
        stop('FromSide',32.105,-.681,HIGH,1.,20.,3.4),
        stop('LookAway',31.893,.026,HIGH,0.,173.,1.4),
        stop('Behind',35.629,.056,HIGH,0.,179.,1.9),
        stop('Evening',31.912,.259,HIGH,1.,-8.,3.5,True,True)])
    # Walking all three doors and both connections from the side galleries.
    poses=[
        ('FromWest',-13.,-.042,0,8,0),
        ('Dome',.783,-.094,0,16,0),
        ('Reading',3.881,-3.972,0,8,7),
        ('View',13.189,-4.112,0,9,13),
        ('_Along',22.72,-3.26,0,5,3),
        ('Crossing',22.681,-.029,0,16,0),
        ('Silver',22.981,0.,0,13,0),
        ('Over',25.993,0.,HIGH,19,0),
        ('Canopy',27.491,0.,HIGH,29,0),
        ('Crown',30.912,.112,HIGH,27,-3),
        ('Gold',31.893,.026,HIGH,-21,-4),
        ('Silks',31.737,-1.295,HIGH,8,-112),
        ('North',33.52,-1.622,HIGH,1,177),
        ('Bowl',34.631,-1.54,HIGH,-21,136),
        ('Curtain',35.081,.585,HIGH,6,214),
        ('Bench',37.389,.096,HIGH,0,2),
        ('Stalls',41.177,.083,HIGH,23,180),
        ('Pulpit',36.978,3.151,HIGH,16,-142),
        ('CanopyBack',34.828,5.064,HIGH,21,-121),
        ('Seam',34.852,8.309,0,12,-89),
        ('ToAisle',34.83,13.172,0,11,177),
        ('Turning',27.593,13.342,0,9,-88),
        ('Branch',27.947,8.817,0,7,-69),
        ('Side',28.212,5.042,HIGH,8,-43),
        ('Beam',28.232,-2.212,HIGH,14,37),
        ('Third',28.175,-8.843,0,5,151),
        ('Exedra',21.494,-10.648,0,9,43),
        ('End',18.156,-3.621,0,9,19)]
    inspection('Sacristy',[stop(*k,1.268 if i else 1.862,not i) for i,k in enumerate(poses)])
    eyes=[
        ('Entry',-32.339,0.,0,8,0,68),('Ring',6.1,-2.43,0,9,7,49),
        ('Screen',17.219,-2.162,0,9,12,72),('Cross',20.118,0.,.164,54,0,45),
        ('Relief',23.012,2.872,0,-32,1,45),('Column',23.,-1.877,0,43,9,66),
        ('Hinge',24.23,.666,HIGH,-22,37,55),('Glass',25.754,-.095,HIGH,45,179,35),
        ('Balance',26.361,0,HIGH,18,0,69),('Drapery',28.663,-.137,HIGH,11,-33,53),
        ('Top',26.247,.379,HIGH,46,-3,69),('Votive',30.424,0.,HIGH,39,0,48),
        ('Book',31.954,-.301,HIGH,-28,6,48),('Chalice',32.663,1.38,HIGH,-23,-59,48),
        ('Apse',36.687,-3.113,HIGH,69,22,64),('Night',20.622,-2.282,0,11,17,66),
        ('Evening',29.792,0.,HIGH,17,1,71)]
    inspection('Chasing',[stop(*u[:-1],1.339,True,u[0] in ('Night','Evening'))+[u[-1]] for u in eyes])
def bema():
    chase();boss();frond();pillar();frames()
    finial();crowns();veil();gospel();cup()
    pavement();partition();ciborium();table();coronet();bema_visits()


def coronet():
    # The outer lamps hang on a shallow ring. Join inward-sloping chain
    # bundles at the stone rim to a set of vertical lower suspensions.
    from fixtures import catalog
    p=Frame(Piece('HangingCorona',df=False))
    # First screen-level test from the floor at the western doors. Carry
    # the rings above the tangent to the apse instead of across the halo.
    # Paul describes tiers and a central disk but gives no heights for 1150.
    outer,inner,centre=21.683,19.445,21.88
    for i in range(20):
        a=p.sub(a=18*i+9.)
        z=7.881+1.418*cos(i*pi*.2+.314)**2
        key='Polykandelon_Cross' if i%2==0 else 'Polykandelon_Disc'
        size=1.194 if i%2 else 1.014
        bottom=z-size*catalog[key]['lowest_m']
        hang(a,0,11.94,14.457,z,key,1.13 if i%2 else 0.,size,i*18.)
        drop=(outer-14.457)/7
        for j in range(7):
            a.instance('Fit_Chain_Large_1m',0,11.94,outer-j*drop,90*j,(1.1,1.1,drop+.006),limit=80.)
        a.rod('Bronze',(0,11.94,outer),(0,15.294,39.918),.021,n=7)
        a.rod('Iron',(0,15.157,39.64),(0,15.421,40.126),.056,n=6)
        a.round('CarvedGold',0,11.94,outer-.056,.093,.228,n=9)
        a.instance('Fit_Suspension_Roundel',0,11.94,13.769,0,2.754,limit=66.)
        a.rod('CarvedGold',(0,11.94,bottom+.093),(0,11.94,bottom+.173),.058,n=9)
        for j in range(2):
            f=a.sub(a=9.*j-4.5)
            f.rod('Bronze',(0,15.716,40.122),(0,14.572,39.565),.041,n=9)
            hang(f,0,14.582,39.611,37.763,'Lamp_SilverDish',0.,1.657)
        if i%2==1:
            a.rod('Bronze',(0,11.94,outer),(0,5.636,inner),.023,n=7)
            a.rod('Bronze',(0,5.636,inner),(0,15.26,39.711),.018,n=7)
            hang(a,0,5.636,inner,11.565,'Polykandelon_Disc',.65 if i in (3,7,13,17) else 0.,1.024,9.*i)
    for z,r,t in [(outer,11.94,.032),(inner,5.636,.027)]:
        p.ring('Bronze',0,0,z,r,t,120,6)
    hang(p,0,0,centre,16.94,'Polykandelon_Disc',2.203,1.94)
    # A disk above the corona, supported from the cornice at four points.
    for i in range(4):
        a=p.sub(a=90*i+36.)
        a.rod('Bronze',(0,0,centre),(0,15.38,39.996),.026,n=9)
    p.mesh.save()
    inspection('Coronet',[
        stop('FromAisle',-6.,13.134,0.,34,-62,1.882),
        stop('Curve',-14.26,6.113,0.,21,-27,1.291),
        stop('AtFoot',-1.741,0.,0.,68,-13,1.52),
        stop('FromNarthex',-37.,-.227,0.,11,0,1.28),
        stop('Cross',-5.587,1.191,0.,57,84,1.29)+[41.],
        stop('Dusk',-18.272,3.239,0.,19,-8,2.,True,True),
        stop('Crown',0.,0.,0.,84,90,1.49,True,True),
        stop('Evening',5.975,8.672,0.,23,-151,1.409,True,True),
        stop('Low',-28.661,-2.011,0.,1,6.,1.39,True,True)])
