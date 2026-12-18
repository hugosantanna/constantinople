"""A weaver's home beside the gallery, and the family work space below.
The uncertain plan is intentionally separable from the surrounding street.
"""
from occupied import *
from street import streetFrame
from house import hardware
from scholars import implements
from marble import point_pair,paired
from bema import filigree
ORIGIN=(-53.362,-41.943)
STOREY=3.06
def from_home(name):
    return point_pair(name,*streetFrame(None).pt(*ORIGIN,0.),streetFrame(None).a)

def soft_box(p,m,w,d,h,b=.14,phase=0.,dyed=True,folds=1.,tint=.927):
    # Soft rounded edges with compression at the corners. Directional little
    # creases near the seam and four hand tacks that depress the upper side.
    n=45;rows=24
    def exponent(f,t):return copysign(abs(f)**t,f)
    def point(u,v):
        t=u*tau
        a=.5*pi*(v*2-1)
        s=max(.001,cos(a))**b
        x=s*exponent(cos(t),.264)
        y=s*exponent(sin(t),.264)
        z=exponent(sin(a),.549)
        crease=sin(53*x+1.2*cos(5*y)+phase)+.8*sin(47*y+1.1*sin(24*x+phase))
        dent=sum(exp(-((x-i*.394)**2+(y-j*.429)**2)*97) for i,j in product((-1,1),repeat=2))
        shape=1.+(.031*crease-.224*dent+.052*sin(11*x+phase)*sin(5*y)+.06*sin(x*3.42+y*4.92))*folds
        return (.5*w*x+.006*folds*sin(15*y+x*8),.5*d*y+.004*folds*cos(x*21-y),
                    .5*h*(1.+z*(shape if z>0 else .984))+.0032*folds*sin(33*t+phase)*s)
    def uv(u,v):
        x,y,z=point(u,v)
        return (.104+x/.63,.637-(y+.734*z)/.63)
    # Parametrize through a circular seam. The mid ring does not identify
    # the poles. Compute averaged normals at the four narrow corners.
    U=[j/n for j in range(n+1)];V=[j/rows for j in range(rows+1)]
    P=[[point(u,v) for v in V] for u in U]
    N=[]
    for i,u in enumerate(U):
        line=[]
        for j,v in enumerate(V):
            if j==0 or j==rows:
                line.append((0.,0.,1. if j else -1.));continue
            line.append(unit(cross(minus(P[(i+1)%n][j],P[(i-1)%n][j]),minus(P[i][j+1],P[i][j-1]))))
        N.append(line)
    for i in range(n):
        for j in range(rows):
            idx=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            p.face(m,[P[x][y] for x,y in idx],tint,[uv(U[x],V[y]) for x,y in idx],[N[x][y] for x,y in idx])
        p.rod('Saffron' if dyed else 'Flax',P[i][rows//2],P[i+1][rows//2],.005,n=6)
        for k in [0,rows]:p.face(m,[(0,0,.001 if not k else h),P[i][k],P[i+1][k]][::(-1 if k==0 else 1)],tint)
def bedclothes(p,colour='Ivy',alt='MilkCloth',light=False):
    f=p.sub(z=.271)
    soft_box(f,'Flax',1.164,2.044,.191,.11,.15,False,.64,.817)
    a=f.sub(z=.181)
    # Wool cover woven with narrow indigo stripes and fringes. Crosswise
    # parameter measures arc length over both mattress sides and the foot.
    def edge1(x,r,t=.08):
        if x<r:return x,0.
        if x<r+t*pi/2:return r+t*sin((x-r)/t),t*(1-cos((x-r)/t))
        return r+t,t+x-r-t*pi/2
    def pt(i,j):
        u=(i/28.-1.)*.846;v=j/54.
        cx,bx=edge1(abs(u),.517,.091)
        y,by=edge1(1.866*v,1.484,.117)
        damp=exp(-8.*(abs(v-.074)))
        folds=.019*sin(v*51.+u*3)+.023*sin(u*23.+v*13)+.008*cos(v*72-u*35.)
        x=copysign(cx,u)+.024*sin(v*16.13)*abs(u)**3+.006*sin(u*45.)
        drop=hypot(bx,by)
        z=.074+.068*damp+.026*cos(u*4.13+v*9)+folds*(.48+abs(u)**2*.86)-drop
        y-=.557+.039*cos(u*9.+v*6.)-.024*cos(u*13.)*v**9
        return (x,y,z)
    W,H=56,54
    P=[[pt(i,j) for j in range(H+1)] for i in range(W+1)]
    N=[]
    for i in range(W+1):
        line=[]
        for j in range(H+1):
            du=minus(P[min(W,i+1)][j],P[max(0,i-1)][j])
            dv=minus(P[i][min(H,j+1)],P[i][max(0,j-1)])
            line.append(unit(cross(du,dv)))
        N.append(line)
    for i in range(W):
        for j in range(H):
            mat=colour
            if i in (0,W-1) or j in (0,H-1,2,5,47,48,51):mat=alt
            if j in (3,4,49,50):mat='Saffron' if not light else 'Walnut'
            if j in (7,8,9,45):mat=alt if i%4 in (0,1) else 'Flax'
            idx=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            a.face(mat,[P[x][y] for x,y in idx],.938,[(x/W*2.,y/H*2.) for x,y in idx],[N[x][y] for x,y in idx])
        x,y,z=P[i][-1]
        a.rod('Flax',(x,y,z),(x+.01*sin(i*3),y+.022,z-.055-.012*cos(i*12.)),.0026,n=6)
    soft_box(a.sub(-.082,-.774,.023,4.5),alt,.829,.327,.167,.337,1.41,True,1.11)
    for i in (-1,1):
        a.box('Saffron',i*.347,-.758,.109,.011,.221,.032,.005,c=.771)
def bench_bed():
    p=Frame(Piece('PlankBed'))
    # Uprights, inserted slats, feet and rope lashing through the rails.
    for s,t in product((-1,1),repeat=2):
        a=p.sub(s*.566,t*.997)
        h=.446 if t>0 else .776
        a.box('Cedar',0,0,0.,.086,.086,h,.009,c=.728,grain=3)
        a.lathe('Pine',0,0,h-.029,[(.0,.061),(.027,.057),(.048,.032),(.077,.041),(.106,.036),(.139,.0)],12)
        a.drum('IronTools',0,0,.061,.061,.031,10)
        a.rod('Bronze',(.018*s,0,.172),(.058*s,0,.172),.018,n=7)
    for i in (-1,1):
        p.box('Wood',i*.551,0,.144,.109,1.975,.159,.01,c=.811,grain=2)
        p.box('Wood',0,i*.98,.163,1.136,.084,.128,.006,c=.743,grain=1)
        p.box('Pine',i*.516,0,.217,.061,1.962,.04,.007,c=.832,grain=2)
    for j in range(14):
        p.box('Pine',0,(j-6.5)*.135,.243,1.032,.127,.041,.004,c=.801,grain=1)
        for s in (-1,1):
            x=s*.569;y=(j-6.5)*.135
            for t in (-1,1):
                p.rod('Rope',(x+s*.038,y+t*.026,.17),(x+s*.038,y+t*.026,.304),.005,n=5)
                p.rod('Rope',(x+s*.038,y+t*.026,.302),(x-s*.089,y+t*.029,.297),.005,n=5)
    for z in (.423,.616):
        p.box('Cedar',0,-.988,z,1.138,.096,.113,.009,c=.82,grain=1)
    for j in range(-4,5):
        p.drum('Pine',j*.111,-.976,.442,.017,.217,n=8)
    bedclothes(p,'Cinnabar','MilkCloth')
    p.mesh.save(False)


def chest_frame():
    # A cypress chest used for storing the finished lengths, with rebated
    # edges, through-pegs and a loop of iron for a lock.
    p=Frame(Piece('CypressCoffer',df=False))
    w=1.452;d=.634;h=.626
    p.box('Char',0,0,.071,w-.052,d-.062,h-.066,.023,c=.734)
    for i in (-1,1):
        for j in (-1,1):
            x=.647*i;y=.262*j
            p.box('Cedar',x,y,0,.106,.102,h,.009,c=.761,grain=3)
            p.box('Iron',x,y,.038,.119,.117,.026,.004,c=.753)
        for j in range(4):
            z=.084+j*.136
            p.box('Wood',0,i*.303,z,w-.016,.048,.134,.006,c=.799+.052*sin(j),grain=1,offset=True)
            p.box('Pine',i*.711,0,z,.059,d-.011,.133,.006,c=.721+.047*j,grain=2)
        for j in [-1,1]:
            p.box('Iron',i*.609,j*.332,.048,.054,.027,.613,.006,c=.77)
            for k in range(5):p.rod('Bronze',(i*.609,j*.339,.111+k*.104),(i*.609,j*.348,.111+k*.104),.013,n=8)
        p.box('Cedar',0,i*.329,.119,w,.022,.029,.003,c=.963)
        a=p.sub(i*.747,0,.361,-90*i)
        a.box('Iron',0,.0,-.048,.304,.026,.122,.013,c=.73)
        for sign in (-1,1):
            a.rod('Bronze',(.103*sign,0,.007),(.103*sign,.044,.007),.024,n=10)
            a.rod('IronTools',(.103*sign,.031,.0),(.139*sign,.067,-.117),.011,n=9)
        a.rod('IronTools',(-.139,.067,-.117),(.139,.067,-.117),.011,n=9)
    p.box('Pine',0,0,h,1.539,.697,.071,.009,c=.836,grain=1,chip=.324)
    p.box('Wood',0,0,h-.013,1.513,.688,.029,.005,c=.839,grain=1)
    for x in (-.612,.612):p.box('Iron',x,0,h+.067,.063,.682,.013,.004,c=.8)
    p.box('Iron',0,.343,.479,.158,.029,.183,.009,c=.777)
    p.box('Bronze',0,.364,.529,.055,.018,.157,.006)
    hoop(p,'IronTools',(0,.389,.561),.037,.011,18)
    p.box('BronzeScales',0,.388,.463,.103,.051,.076,.011)
    p.rod('Black',(.006,.398,.511),(.006,.416,.511),.012,n=8)
    for i in (-1,1):
        a=p.sub(i*.336,.331,.378,0.)
        for m,rad,y in [('Walnut',.161,.003),('Cedar',.143,.008),('Pine',.109,.012)]:
            a.rod(m,(0,-.012,0),(0,y,0),rad,n=28)
        for j in range(8):
            t=tau*j/8.
            a.rod('Bronze',(.091*cos(t),.009,.091*sin(t)),(.091*cos(t),.018,.091*sin(t)),.009,n=7)
        filigree(a.sub(y=.017),.079,.012,'Wood',rim=False)
    p.mesh.save(False)
def basket_lid():
    p=Frame(Piece('LidReed',df=False))
    p.lathe('Basket',0,0,0,[(.0,.268),(.024,.274),(.041,.253),(.067,.213),(.073,.091),(.083,.027)],28)
    for j in range(23):
        a=p.sub(a=j*360/23)
        a.rod('Rope',(0.,.253,.036),(0,.013,.081),.006,n=6)
    for z,r in [(.031,.26),(.061,.212),(.078,.084)]:
        p.ring('Basket',0,0,z,r,.012,n=29)
    p.arch('Cedar',0,0,.078,.041,.031,.011,n=10)
    p.mesh.save(False)
def flax_distaff():
    p=Frame(Piece('Distaff',df=False))
    p.drum('Cedar',0,0,.002,.175,.054,n=20,b=.008)
    p.lathe('Pine',0,0,.039,[(0.,.056),(.089,.029),(.893,.02),(1.228,.014),(1.491,.016),(1.514,.0)],13)
    for j in range(7):
        a=p.sub(a=j*360/7)
        a.rod('Cedar',(0,0,.956),(0,.078,1.446),.011,n=7)
    p.lathe('MilkCloth',0,0,0,[(.93,.031),(.971,.046),(1.134,.091),(1.273,.127),(1.383,.124),(1.482,.089),(1.514,.005)],25,c=.844,warp=.073)
    for j in range(39):
        a=p.sub(a=j*360./39.)
        prev=(0,.049,.976)
        for k in range(10):
            t=(k+1)/10
            pt=(.011*sin(t*10+j),.044+.093*sin(t*2.19)+.013*sin(j)+.003*cos(39*t),.974+.493*t+.014*cos(j*4.211))
            a.rod('MilkCloth' if j%4 else 'Linen',prev,pt,.004,n=5,c=p.rng.uniform(.647,.927))
            prev=pt
    for z,r in [(1.087,.091),(1.278,.147),(1.397,.146)]:
        p.ring('Cinnabar',0,0,z,r,.006,n=25)
    p.mesh.save(False)
def comb():
    p=Frame(Piece('Comb',df=False))
    p.box('Bone',0,0,.002,.146,.029,.009,.003,c=.876)
    for s in [-1,1]:
        p.box('Bone',s*.071,0,0,.014,.094,.01,.002,c=.84)
        n=23 if s>0 else 13
        for j in range(n):
            if s==1 and j==2:continue
            x=(j+.5-n*.5)*.132/n
            p.rod('Bone',(x,.013*s,.006),(x,.044*s,.006),.044/n,n=6,c=p.rng.uniform(.771,.893),end=.34)
        p.box('Cedar',0,s*.011,.01,.144,.002,.001,c=.567)
        for x in (-.047,0,.047):
            p.drum('Bark',x,0,.01,.008,.002,n=11)
            p.drum('Bone',x,0,.012,.005,.001,n=10)
    p.mesh.save(False)
def hearth_pot():
    p=Frame(Piece('IronCauldron',df=False))
    p.lathe('IronTools',0,0,0,[(0,.137),(.044,.193),(.107,.229),(.167,.245),(.286,.238),(.358,.211),(.377,.247),(.389,.24),
            (.399,.208),(.343,.19),(.269,.212),(.192,.216),(.084,.162),(.056,.07),(.046,.0)],31,warp=.018)
    for s in (-1,1):
        p.rod('Iron',(s*.199,0,.284),(s*.257,0,.346),.027,n=9)
        hoop(p,'IronTools',(s*.247,0,.364),.044,.013,15,90.)
    p.arch('IronTools',0,0,.358,.253,.019,.016,n=28,rise=.329)
    p.ring('Bronze',0,0,.321,.221,.009,n=30)
    p.drum('Lentil',0,0,.233,.223,.044,n=25)
    for j in range(38):
        x,y,_=circle(0,0,p.rng.uniform(.061,.182),j*2.396,.272)
        p.round(('Olive','HoneyDip','Grain','Grain')[j%4],x,y,.266,.016,.018,n=8,c=p.rng.uniform(.541,.901))
    p.mesh.save(False)
def house_library():
    bench_bed();flax_distaff();comb();chest_frame();basket_lid();hearth_pot()


def broadcloth(p,x,y,z,w,d,k):
    """Small folded bolt with a hem on the exposed fold."""
    f=p.sub(x,y,z,a=-7+k*5.24)
    m=['Flax','Turquoise','Cinnabar','Lapis','Saffron','Ivy'][k%6]
    for j in range(3):
        f.box(m,0,.007*j,.018*j,w-.008*j,d-.003*j,.019,.008,c=.77+.035*j)
        f.box('Saffron' if k%6!=4 else 'Walnut',0,d*.5+.0047*j,.018*j+.007,w-.023,.005,.006,.002,c=.816)
    f.box('Flax',w*.337,0,.052,.046,d-.003,.005,.002,c=.887)
    f.box('Flax',w*.337,d*.5+.009,.001,.046,.011,.054,.003,c=.831)

def clothing(p,q):
    # Sleeping space in the far corner. The curtain is pinned over the
    # entrance at one end and gathered at the post beside the mattress.
    p.instance('PlankBed',-7.518,-4.341,0.,0.,1.,36.)
    q.box('Collision',-7.518,-4.341,-.035,1.224,2.091,.735)
    p.box('Cedar',-7.446,-5.718,.222,1.771,.199,.324,.013,c=.839)
    curtain(p,2,-7.453,-5.659,2.418,1.786,1.656)
    p.box('Pine',-6.437,-4.105,.0,.094,.104,2.81,.009,c=.721,grain=3)
    q.box('Collision',-6.437,-4.105,.0,.112,.126,2.59)
    a=p.sub(-6.437,-4.953,0,-90.)
    curtain(a,1,.0,.0,2.641,1.63,2.381)
    q.box('Collision',-6.41,-4.979,.212,.091,1.621,2.296)
    p.rod('Wood',(-6.442,-4.104,2.637),(-6.442,-5.91,2.637),.022,n=8)
    p.rod('Pine',(-6.441,-4.117,2.628),(-7.038,-4.122,2.88),.043,n=8)
    p.instance('CypressCoffer',-5.423,-5.437,.0,0.,1.,49.)
    q.box('Collision',-5.423,-5.437,-.016,1.519,.666,.745)
    t=p.sub(-5.423,-5.437,.702)
    for i in range(3):broadcloth(t,-.339,0.,.057*i,.583,.441,i)
    t.instance('Comb',.097,.129,.003,37.,1.,17.)
    t.instance('Unguent1',.383,-.09,.003,21.,1.,21.)
    t.instance('Unguent2',.561,-.107,.003,21.,1.117,21.)
    t.instance('Basin',.39,.145,.003,4.,.716,28.)
    p.instance('Weave3',-5.062,-3.727,.004,-4.,(1.182,.741,1.),37.)
    # Clipped border on the side wall and a shelf of folded pieces.
    f=p.sub(-3.389,-3.91,0.,90)
    dado(f,3.24,'Rubble','Lime','Cinnabar',3)
    for h in [1.339,1.822]:
        f.box('Cedar',0,.197,h,2.473,.372,.062,.009,c=.771,grain=1)
        for i in (-1,1):
            f.beam('Pine',(i*1.022,.027,h-.209),(i*1.022,.298,h),.049,.054,.731)
    for i in range(4):
        n=(2+i)%3+1
        for j in range(n):broadcloth(f,-.854+.557*i,.203,1.401+.057*j,.437,.273,i+j)
        if i%2:f.instance('ReedBasket',-.844+i*.561,.186,1.889,24*i,.668,31.)
        else:
            for j in range(3):f.instance('Unguent'+str((i+j)%4),-.889+i*.561+j*.145,.19,1.886,7*j,.991,23.)
    # A circular bronze-backed looking glass mounted on a peg.
    f.rod('Pine',(-.02,.027,1.079),(-.02,.17,1.079),.014,n=8)
    hoop(f,'Rope',(-.02,.142,1.016),.071,.005,15)
    f.rod('Bronze',(-.019,.101,.879),(-.019,.134,.879),.141,n=32)
    f.rod('SilverScales',(-.019,.133,.879),(-.019,.137,.879),.127,n=32)
    for i in (-1,1):
        p.instance('ReedBasket',-4.057,-3.694+.579*i,.006,61*i,1.073,33.)
        p.instance('LidReed',-4.057,-3.699+.579*i,.294,7*i,1.087,28.)
    q.box('Collision',-4.026,-3.686,-.046,.53,1.734,.389)
    p.instance('WritingBag',-4.164,-3.711,.004,68,1.24,35.)
    p.instance('Distaff',-4.577,-4.695,.0,18.,1.,42.)
    q.drum('Collision',-4.577,-4.695,-.029,.126,1.512,9)

def meal(p,q):
    """The low meal table facing the open windows, two places, egg,
    herbs and a small loaf torn apart. West wall backed by the bed."""
    f,g=inset(p,q,-6.373,-1.593,0.,-9.1)
    f.instance('Weave1',0,.119,0.,90.,(.93,.913,1.),37.)
    # Cross-footed board with two slightly wider cleats.
    for i,j in product((-1,1),repeat=2):
        f.beam('Pine',(.411*i,.269*j,.009),(.339*i,-.169*j,.432),.073,.057,c=.812)
    for i in (-1,1):
        f.box('Pine',i*.404,0,.391,.064,.57,.065,.009,c=.771)
        f.rod('Iron',(.36*i,0,.263),(.431*i,0,.263),.014,n=9)
    f.box('Cedar',0,0,.236,.856,.063,.057,.006,c=.797)
    for k in (-1,0,1):
        f.box('Cedar',0,k*.223,.43,1.274,.221,.048,.006,c=.811+.05*k,grain=1,offset=True)
    g.box('Collision',0,0,-.051,1.234,.668,.551)
    s=f.sub(z=.483)
    for k in (0,1):
        sign=1 if k else -1
        t=s.sub(sign*.387,-.067,0.,-78.*sign)
        t.instance('DishWhorl' if k else 'DishBird',0,0,.0,-21,.831,21.)
        t.instance('Goblet2',-.213,.012,.0,18.,.739,25.)
        t.rod('Bone',(.143,.133,.006),(.148,-.047,.007),.005,n=7)
        t.round('Wood',.149,-.063,.0,.023,.012,n=9)
        for j in range(17):
            u=sin(2.411*j)*j/234;v=cos(2.411*j)*j/234
            t.round('Lentil' if j%3 else 'Olive',u,v,.046,.014,.017,n=8)
    s.instance('Pitcher',.017,.166,.0,-2.,.876,32.)
    s.instance('RoundLoaf',-.064,-.137,.0,186.,.78,27.)
    for i in range(19):
        x,y,_=circle(0,0,s.rng.uniform(.088,.172),i*2.399,.003)
        s.round('Grain',x-.064,y-.137,.0,.004,.007,n=6,c=.937)
    for i in [-1,1]:
        b=f.sub(.984*i,0,0.,-12*i)
        soft_box(b,'Indigo' if i>0 else 'Ivy',.503,.583,.146,.237,1.33*i,True,1.1)
    # A quiet pool of light, kept above head height.
    hang(p,-6.024,-2.207,2.861,2.188,'Lamp_GlassSingle',1.1,.952)
    hang(p,-5.418,-4.541,2.886,2.219,'Lamp_GlassSingle',1.488,.97)
    p.instance('Pitcher',-7.968,-2.813,.0,12.,1.334,38.)
    p.instance('Basin',-7.549,-2.818,.001,31.,1.427,32.)
    p.drum('Water',-7.549,-2.818,.124,.203,.009,n=32)
    for k in range(2):
        p.instance('Unguent'+str(k),-7.976-.128*k,-2.423,.0,126.,1.,29.)
    p.instance('Jar',-8.035,-.763,.0,12.,1.348,41.)
    q.drum('Collision',-8.035,-.763,-.067,.217,.662,n=12)
    for i in (-1,1):
        a=p.sub(-8.374,-1.544+i*.446,0,-90)
        a.rod('Cedar',(0,-.04,1.957),(0,.193,1.957),.026,n=9)
        drape(a,0,.106,1.89,.68,1.146,'Indigo' if i==-1 else 'Flax',int(i>0))


def apartment(p):
    # Same construction as the gallery. Shorter boards stop on the beams,
    # alternately jointed at two different joists, through-pegged in pairs.
    x0=-8.422;x1=-3.344
    for k in range(24):
        d=5.651/24
        y=-5.931+(k+.5)*d
        joint=-8.484+(.941*(2+k%2))
        for lo,hi in ((x0,joint),(joint,x1)):
            c=.713+p.rng.uniform(-.048,.121)
            p.slab('Pine' if k in (4,11,19) else 'FloorBoard',(lo+hi)*.5,y,.004,hi-lo-.003,d-.003,.041,.003,c=c,grain=1,offset=True)
            for u in (lo+.071,hi-.071):
                for v in (-.066,.066):
                    p.drum('Walnut' if k%4 else 'Wood',u,y+v,.003,.009,.002,n=7,c=.735)
    for i in range(15):
        x=p.rng.uniform(-8.163,-3.534)
        y=p.rng.uniform(-5.649,-.711)
        mark(p,'LoomDust' if i%4 else 'SootTrack',x,y,.005+.0001*i,.613,.309,2.*i,.819)
    # A warmer painted finish on the inner face of the old back wall,
    # with an uneven old lower coat peeping through.
    p.box('HoneyLime',-5.87,-5.889,.014,5.085,.077,2.902,.01,c=.913)
    backs=[(p.sub(-5.86,-5.856),5.038),(p.sub(-8.41,-3.132,0,-90.),5.663)]
    for f,w in backs:
        dado(f,w,'Ash','Lime','Cinnabar',4)
        for j in range(9):
            mark(f,'ClayHole' if j%4 else 'Shroud',f.rng.uniform(.34-w*.5,w*.5-.346),.019+j*.0013,
                 f.rng.uniform(1.361,2.616),.487,.369,color=.794,wall=True)
        for z,m,h in [(2.441,'Cinnabar',.038),(2.512,'Pine',.089),(2.648,'Cedar',.107)]:
            f.box(m,0.,.023,z,w,.117,h,.004,c=.733,grain=1)
        for x in (-w*.499+.17,w*.5-.27):
            f.beam('Cedar',(x,.051,2.142),(x,.471,2.764),.116,.128,c=.774)
    # Window boards and oak lintels are fully modelled on the inside too.
    for x in (-7.21,-4.947,-1.761,4.981,7.361):
        p.box('Pine',x,-.363,.686,1.324,.226,.068,.007,c=.811,grain=1)
        p.box('Cedar',x,-.348,2.176,1.432,.103,.11,.008,c=.693,grain=1)
        for side in (-1,1):
            p.box('Wood',x+side*.61,-.316,.735,.103,.097,1.464,.008,c=.79,grain=3)
    p.instance('HerbPot2',-7.565,-.283,.752,-8.,.753,31.)
    p.instance('HerbPot1',-4.618,-.243,.752,56.,.777,32.)
    p.instance('Bowl',-5.211,-.294,.753,-30.,.787,27.)

def coalpan():
    # A portable metal brazier on three legs with a shallow bed of ash.
    p=Frame(Piece('EmberPan',df=False))
    p.lathe('Iron',0,0,.026,[(0,.204),(.069,.211),(.114,.276),(.202,.344),
        (.213,.359),(.231,.353),(.236,.318),(.122,.243),(.081,.161),(.076,.0)],28)
    p.drum('Ash',0,0,.155,.266,.033,n=26,c=.367)
    for j in range(3):
        a=p.sub(a=j*120.)
        a.box('IronTools',0,.253,.169,.046,.052,.183,.008,c=.682)
        a.box('Iron',0,.238,.329,.057,.122,.031,.006,c=.823)
        a.rod('IronTools',(0,.186,.123),(0,.286,.017),.022,n=9)
        a.drum('Iron',0,.28,.0,.044,.031,n=10,c=.693)
    for j in range(94):
        x,y,_=circle(0,0,.239*sqrt(j/94.),j*2.399,.189)
        a=p.sub(x,y,.173,a=j*168.)
        a.box('Coal' if j%3 else 'Dust',0,0,0.,.068,.047,p.rng.uniform(.032,.078),.014,c=p.rng.uniform(.39,.814))
    for s in [-1,1]:
        hoop(p,'IronTools',(s*.336,0,.189),.063,.013,16,90.)
    p.mesh.save(False)

def pantry(p,q):
    # Leave the path through the arcade clear. A small, free-standing pan
    # with dying coals just inside the wide opening to the yard.
    a,b=inset(p,q,5.724,-1.217,.065,180.)
    a.slab('Bedrock',.558,0.,.059,2.903,1.054,.097,.021,c=.654,chip=1.31)
    mark(a,'SootTrack',.58,.094,.063,2.75,.933,3.,.571)
    a.instance('EmberPan',.922,.04,.059,8.,1.,44.)
    a.instance('IronCauldron',.922,.039,.418,13.,1.,36.)
    b.box('Collision',1.029,.037,-.018,.84,.834,.987)
    t=stallbench(a,b,-.367,.071,0.,1.752,.813,.799,'Cedar')
    t.instance('ReedGreen',-.51,-.058,.002,26.,.951,26.)
    t.instance('MortarPestle',.51,-.063,.0,27.,.973,27.)
    t.instance('Jug',.057,-.15,.0,17.,.873,32.)
    t.box('Wood',.107,.196,.003,.692,.314,.034,.007,c=.815,grain=1)
    for i in range(29):
        t.round('Olive' if i%2 else 'Grain',.091+.117*cos(i*2.399)*i/29.,.197+.114*sin(i*2.399)*i/29.,.036,.015,.032,n=7,c=.796)
    t.rod('Cedar',(-.161,.292,.044),(-.093,.041,.043),.011,n=7)
    t.round('Bone',-.098,.076,.039,.032,.017,n=9)
    for i in range(6):
        f=a.sub(.166-1.143*i/5.,-.38,.106,13.+i*4)
        f.rod('Bark',(-.133,.071,.064),(.211,.283,.049),.039,n=8)
    hanging_herbs(a.sub(-.31,-.232,2.053),1.646,1)
    hang(a,.117,.64,2.787,2.133,'Lamp_GlassSingle',1.693,.82)
    # Baskets and a hand quern for grinding grains close to the open bay.
    f,g=inset(p,q,-2.292,-3.071,.067,-90.)
    f.box('Rubble',0,0,0.,2.491,.871,.419,.022,c=.788)
    f.box('Limestone',0,0,.392,2.481,.907,.096,.015,c=.773)
    g.box('Collision',0,0,-.046,2.536,.913,.868)
    f.instance('ReedGrain',.831,-.072,.489,-32.,1.074,41.)
    f.instance('ReedBasket',-.87,-.03,.49,51.,1.04,28.)
    for z,m in ((.492,'Bedrock'),(.608,'Limestone')):
        f.lathe(m,0,0,z,[(.0,.298),(.013,.337),(.068,.34),(.111,.33),(.116,.294),(.116,.067),(.002,.062)],32,c=.672,caps=False,warp=.009)
    f.drum('Grain',0,0,.66,.068,.043,n=16,c=.818)
    f.drum('Cedar',.221,-.079,.69,.026,.228,n=10,c=.821)
    f.drum('Iron',.221,-.079,.726,.031,.029,n=10,c=.636)
    for j in range(61):
        u=f.rng.uniform(-.558,.596);v=f.rng.uniform(-.343,.404)
        if hypot(u,v)>.333:f.round('Grain',u,v,.489,.007,.006,n=5,c=.833)
    f.instance('ReedGreen',-.379,.758,-.001,-6.,.981,23.)
    f.instance('Bowl',.211,.751,0.,32.,1.473,24.)
    hang(f,-.491,.067,2.784,2.117,'Lamp_GlassSingle',1.923,.91)

def visits():
    # Walk from the street to the stair, past the warp to the private room
    # and return to the stores. Reuse the same journey as the loom visit.
    def room(label,x,y,pitch,yaw,t=1.231,z=STOREY,warp=False,night=False):
        return view(label,x+ORIGIN[0],y+ORIGIN[1],z,pitch,yaw,t,warp,night)
    trip=json.loads((TESTS/'Weavers.json').read_text('utf8'))['stops']
    def index(label):return [x[0] for x in trip].index(label)
    inspection('Hearth',trip[:index('Turn')+1]+[
        room('Crossing',2.256,-1.115,-4,187),
        room('Pass',-1.629,-1.116,-6,-165),
        room('Threshold',-3.841,-1.321,-21,-146),
        room('Table',-4.86,-1.281,-33,-166),
        room('Room',-4.727,-2.295,-11,-140,1.716),
        room('Bed',-5.616,-2.685,-25,-139),
        room('Coffer',-5.430,-3.976,-36,-91),
        room('Shelf',-5.253,-3.593,-9,-9),
        room('Windows',-5.315,-3.288,-9,119),
        room('_Back',-4.543,-1.345,0,6,.081),
        room('Door',-.619,-1.097,-8,-12),
        room('_Exit',2.279,-1.124,0,77,.121)
    ]+trip[index('View'):index('Stores')+1]+[
        room('Grind',-1.013,-2.893,-35,-169,z=.061),
        room('Stores2',1.878,-2.897,-5,34,z=.061),
        room('Meal',4.917,-2.638,-28,81,z=.061),
        room('_BackDoor',2.302,-2.213,0,106,.082,z=.061)
    ]+trip[index('_Out'):])
    inspection('RoomLife',[room(label,x,y,pitch,yaw,1.713,z,True,night)+[fov]
        for label,x,y,pitch,yaw,z,fov,night in [
        ('Wool',-6.127,-3.132,-33,-151,STOREY,46,False),
        ('Linen',-5.228,-4.345,-39,-87,STOREY,39,False),
        ('Supper',-5.771,-2.672,-43,118,STOREY,47,False),
        ('Flax',-5.494,-3.831,-17,-23,STOREY,48,False),
        ('Light',-4.47,-2.574,-11,-161,STOREY,75,True),
        ('Shade',-6.181,-2.843,-10,-128,STOREY,71,True),
        ('Preparing',5.319,-2.661,-23,77,.061,68,True),
        ('Pan',4.521,-2.416,-38,80,.061,42,False),
        ('Quern',-.921,-3.021,-34,-179,.061,42,False)]])
def home():
    house_library();coalpan()
    p,q=from_home('WeavingLodging')
    a,b=inset(p,q,0,0,STOREY)
    apartment(a);clothing(a,b);meal(a,b)
    pantry(p,q)
    paired(p,q);visits()
