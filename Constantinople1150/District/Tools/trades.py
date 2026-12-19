"""Shops under the portico and two lesser yards on the cross street.
Interpretive room fittings. Prices, inscriptions and the exact arrangement
of the guilds in 1150 are unknown. +Y is outward across the shop threshold.
"""
from workshops import *

def currency():
    # Shallow irregular cup. A schematic relief at a diameter of 28–31 mm.
    # Construct in centimetres for the tiny ridges, then return to metres.
    for i,m in enumerate(['BronzeScales','Gilt','Pewter']):
        a=Frame(Piece('Aspron'+str(i),df=False,cast=False),k=.01)
        r=[1.53,1.413,1.477][i]
        a.lathe(m,0,0,0,[(0,.37),(.026,.711),(.116,1.073),(.252,r-.095),(.338,r),(.401,r-.021),(.379,r-.114),(.221,1.039),(.147,.684),(.105,.303)],23,c=.877,warp=.034)
        a.ring(m,.0,.0,.327,r-.224,.041,22,5,c=.743)
        a.drum(m,0,0,.103,.437,.106,11,top=.302)
        for j in range(4):
            b=a.sub(a=90*j+13)
            b.box(m,0,.619,.141,.123,.593,.069,c=.941)
            b.box(m,0,.845,.169,.418,.097,.079,c=.739)
        a.mesh.save(False)
def reckoning(f,x,y,z,turn=0):
    g=f.sub(x,y,z,turn)
    g.box('Cedar',0,0,0,.373,.229,.019,.006,grain=1,c=.742)
    g.box('Uncut',.009,.0,.018,.337,.213,.007,.002,grain=1,c=.947)
    for col in range(4):
        u=-.13+col*.081
        for row in range(7):
            v=-.081+row*.024
            for i in range(2+(row+col*2)%4):
                p=g.sub(u+.011*i,v,.025,-7+row*4)
                p.box('BlackInk',0.,.0,.0001,.0016,.011,.0005,c=.781)
                if (row+col+i)%2:p.box('BlackInk',.002,.004,.0002,.004,.0014,.0005,c=.691)
def tray(t,x,y,z,idx,angle=0):
    # Separate compartments in a shallow wood tray lined in felt.
    a=t.sub(x,y,z,angle)
    a.box('Wood',.0,.0,.003,.477,.374,.019,.005,c=.82,grain=1)
    a.box('Mulberry' if idx else 'Indigo',0.,.0,.017,.452,.349,.01,c=.634)
    for s in [-1,1]:
        a.box('Pine',.0,s*.182,.014,.474,.016,.052,.003,c=.782,grain=1)
    for s in [-1,0,1]:
        a.box('Cedar',s*.233,.0,.013,.016,.36,.049,.002,c=.764,grain=2)
    for i in range(8):
        for j in range(5):
            if (i+3*j+idx*4)%7==4 or (i>4 and j>2):continue
            u=(i-3.5)*.051+copysign(.008,i-3.5)
            v=(j-2.39)*.054
            for k in range(1+max(0,(j+i*2+idx*3)%5-2)):
                a.instance('Aspron'+str((idx+(i>3))%3),u+.0031*sin(i+j*7+k),v+.0043*cos(k*4+i),.027+k*.00164,
                           59.*i+33*j+91*k,a.rng.uniform(.94,1.037),limit=13.)
def cashier(a,b,i,w,d):
    # Security grille in the left half bay, ledger and scale beneath.
    t=stallbench(a,b,-2.281,-.791,.0,2.196,.791,.932,'Cedar')
    t.instance('TrayBalance',.256,.023,.005,8.,.93,31.)
    tray(t,-.481,.017,.002,0,-6)
    t.instance('NestedWeights',.829,.094,.0,14.,1.,29.)
    implements(t,.737,-.207,.003,31.)
    f=a.sub(-2.32,-.176)
    for s in (-1,1):f.box('Wood',0,.0,1.472+.906*(s+1)*.5,1.608,.122,.113,.009,c=.683,grain=1)
    for j in range(11):
        x=(j-5)*.142
        f.rod('Iron',(x,0,1.552),(x,0,2.418),.013,n=7)
        f.rod('Bronze',(x,.027,1.94),(x,-.027,1.94),.031,n=8)
    f.box('Iron',0,0,1.918,1.516,.032,.039,.003,c=.693)
    # Deep return, cross-wall on the rear transom. A second customer
    # can watch a weighing from the right side of the central aisle.
    g=stallbench(a,b,w*.5-2.277,-d*.55,81.,3.347,1.079,.874,'Wood')
    g.instance('TrayBalance',.813,.041,.001,167.,1.12,36.)
    g.instance('NestedWeights',1.372,.262,.001,12.,.946,26.)
    tray(g,.016,.312,.001,1,-4)
    tray(g,-.49,.174,.001,0,2)
    g.instance('WritingKit',-.933,.041,.003,3.,1.082,32.)
    g.instance('Binding2',-1.392,.144,.003,7.,.81,31.)
    implements(g,-.81,-.289,.008,-31)
    reckoning(g,-.129,-.172,.002,11)
    for j in range(9):
        g.instance('Aspron'+str(j%2),.249+j*.048,-.317+.047*sin(j*7),.013,j*81,.997,15.)
    chest(a,b,w*.5-1.096,-d+.967,12)
    chest(a,b,w*.5-1.073,-1.049,171.)
    for s in [-1,1]:chest(a,b,-w*.5+1.039,-d*.56+s*1.022,-90.,.717)
    safe_return(a,b,w,d,1)
    a.instance('ClerksSeat',w*.5-1.118,-d*.498,.0,74.,1.,51.)
    b.box('Collision',w*.5-1.118,-d*.498,.007,.51,.539,.556)
def partition_depth():
    return 2.901

def safe_return(a,b,w,d,k):
    # Partition of wood or plaster with an open service doorway. Right or
    # left of centre. Visitors can walk through to the rear chamber.
    y=-d+partition_depth()
    x=1.196*k
    edges=[(-w*.5+.388,x-.78),(x+.78,w*.5-.388)]
    for j,(l,h) in enumerate(edges):
        f=a.sub((l+h)*.5,y)
        if k<0:
            f.box('DryRose',0.,0.,.0,h-l,.183,3.446,c=.761)
            for z in [.063,2.121,2.257]:f.box('Cedar',0,.081,z,h-l,.129,.11,.007,c=.696,grain=1)
        else:
            f.box('Bark',0,0,.0,h-l,.111,3.416,c=.671,grain=3)
            n=max(1,round((h-l)/.231))
            for i in range(n):
                u=(h-l)*((i+.5)/n-.5)
                f.box('Cedar' if i%3 else 'Pine',u,.0,.006,(h-l)/n-.008,.153,3.416,.003,c=a.rng.uniform(.606,.849),grain=3,offset=True)
            for z in [.086,.943,2.346,3.169]:f.box('Wood',0,.006,z,h-l,.239,.117,.008,c=.716,grain=1)
        b.box('Collision',.5*(l+h),y,-.096,h-l,.201,3.453)
    for s in (-1,1):
        a.box('Wood',x+s*.767,y,0,.146,.298,3.373,.011,c=.736,grain=3)
    a.box('Cedar',x,y,2.298,1.791,.269,.193,.007,c=.781,grain=1)
    for j in range(-6,7):a.box('Wood',x+j*.102,y,2.48,.061,.093,.91,.003,c=.652,grain=3)
    a.instance('Storage',-k*1.437,-d+1.321,.0,12.,1.014,limit=41.)
    b.drum('Collision',-k*1.437,-d+1.321,-.089,.322,.926,9)
    a.box('Wood',x,y,3.294,1.829,.189,.111,.006,c=.699,grain=1)
    curtain(a.sub(x+k*.48,y-.229),2,0,0,2.421,.562,2.148)
def candles(t,x,y,n,length,r=.026):
    g=t.sub(x,y)
    for i in range(n):
        if not i:u=v=0
        else:u,v=.059*cos(tau*i/(n-1)),.059*sin(tau*i/(n-1))
        h=length+.0125*sin(i*24.)
        g.drum('WaxIvory' if (i+n)%4 else 'Beeswax',u,v,.0,r,h,12,top=r*.862,b=.002,c=.934)
        g.drum('Char',u,v,h-.002,.0024,.018,n=6)
    for k in (1,3):g.ring('Rope',0,0,length*.25*k,.059+.84*r,.0024,n=17,sides=5,c=.841)
def stockroom(a,b,i,w,d):
    # Shipping room for bowls. The throwing wheel and clay remain outside
    # the public colonnade at the western yard.
    pottery_room(a,b,i,w,d)
    t=stallbench(a,b,-w*.5+1.432,-d*.526,-90.,3.073,1.026,.79)
    for j in range(4):
        u=(j-1.5)*.682
        t.instance('DishUp'+SHAPES[j%3],u,-.29,.004,j*4.,1.073,38.)
        for k in (-1,1):
            for z in range(3 if j%2 else 2):
                t.instance('Dish'+SHAPES[(j+k+z)%3],u+k*.153,.174,.029*z,-7*z+21*j,.853,32.)
    chest(a,b,-2.616,-2.412,-6,.641)
    a.instance('ReedBasket',-2.648,-2.427,.659,32.,.817,limit=47.)
def skeins(a,b,i,w,d):
    yarn_rack(a,b,i,w,d)
    t=stallbench(a,b,-w*.5+1.339,-d*.537,-90.,3.71,.957,.811)
    for j in range(4):
        f=t.sub((j-1.5)*.842,.0,.0,j*4.)
        f.instance('ReedBasket',.0,.0,0,j*13.,1.136,51.)
        for k in range(6):
            f.instance('Thread'+str(j if k else (j+1)%4),.116*cos(tau*k/6),.116*sin(tau*k/6),.207,k*63.,1.071,36.)
    t=stallbench(a,b,-2.02,-.976,14,1.697,.639,.723)
    for k in range(4):
        t.instance('Shuttle'+str(k),.334*(k-1.5),-.014,.008,46.+15*k,.935,25.)
def wax_shop(a,b,i,w,d):
    finish('Beeswax',0xb5783b,.62)
    finish('WaxIvory',0xdfc184,.71)
    # Sale by the bundle. Racks and trays of finished tapers. No furnace.
    t=stallbench(a,b,-w*.5+1.164,-d*.537,-90,3.648,.971,.891,'Wood')
    for j in range(14):
        candles(t,(j%7-3)*.256+.519,-.168+.322*(j//7),5+j%3,.364+.062*(j%4))
    t.instance('TrayBalance',-.978,.039,.0,-3.,.913,32.)
    t.instance('NestedWeights',-1.503,.169,.0,6.,.912,28.)
    for row in range(4):
        for col in range(3-row%2):
            f=t.sub(-1.494+.26*col,-.293,.049+row*.098,3.*row)
            f.rod('Beeswax',(-.271,.0,0),(.021,0,0),.049,n=14)
    f=a.sub(-w*.5+.629,-d*.54,0,-90)
    for h in (1.907,2.674):
        f.rod('Cedar',(-1.824,.0,h),(1.824,.0,h),.041,n=9)
        for s in (-1,1):f.beam('Wood',(s*1.642,-.278,h-.269),(s*1.642,.117,h),.092,.102,c=.683)
        for j in range(33):
            u=(j-16)*.102
            for s in [-1,1]:
                z=h-.158-.176*sin(j*13.)**2
                f.rod('Flax',(u,.0,h+.047),(u,s*.081,z-.037),.003,n=5)
                f.rod('Beeswax' if (j//7)%2 else 'WaxIvory',(u,s*.081,z),(u,s*.082,z-.264),.018,n=9,end=1.27)
    cupboard(a,b,.412,-d+.56,0.,4.14,'tavern',i,2,True)
    for j in range(3):
        u=w*.5-1.119
        f=a.sub(u,-2.192-j*1.713)
        cubby(f,0.,0.,.0,.858,1.523,.703,'Iron','Pine')
        b.box('Collision',u,-2.192-j*1.713,-.043,.868,1.536,.759)
        for m in range(2):
            f.instance('CensingDish' if j==1 else 'Goblet2',.0,.328-m*.628,.709,74*m,1.088,42.)
    f=a.sub(-3.135,-.963)
    cubby(f,0,0,0.,1.324,.574,.741)
    b.box('Collision',-3.135,-.963,-.03,1.342,.617,.827)
    for j in range(4):candles(f.sub(z=.741),(j-1.5)*.263,.019,7,.212+.061*j)
def jewel_store(a,b,i,w,d):
    # A visitor can move through the inner door. The smith works in the
    # side light beyond it. Finished goods stand on the public side.
    safe_return(a,b,w,d,-1)
    f=stallbench(a,b,-w*.5+1.549,-d*.469,-90,2.996,.929,.883,'Bark')
    f.instance('TrayBalance',1.022,.091,.002,4.,.91,38.)
    f.instance('NestedWeights',.464,.047,.002,8.,1.03,28.)
    for j in range(6):
        t=f.sub(-1.221+.519*(j//2),-.169+.403*(j%2),.0,a.rng.uniform(-6.,6.))
        h=.052+.044*(j%3)
        t.box('LeatherRed',0,0,.0,.423,.361,h,.006,c=.833)
        for n in range(2):
            k=.097*(2*n-1)
            t.ring('Gilt' if (j+n)%2 else 'SilverScales',k,0,h+.01,.074,.006,26)
            for p in range(11):
                an=tau*p/11
                t.round('RubyDrop' if j%3 else 'Lentil',k+.068*cos(an),.068*sin(an),h+.017,.008,.009,8)
    for j in range(3):
        x=w*.5-1.287
        t=a.sub(x,-1.927-j*1.619,.0,90)
        cubby(t,0,0,0.,1.524,.649,.904,'Bronze','Bark')
        b.box('Collision',x,-1.927-j*1.619,-.047,.651,1.513,.993)
        for k in [-1,0,1]:
            p=t.sub(.454*k,.0,.906)
            p.instance('SilverDish',k=1.147,limit=38.)
            p.instance('Goblet'+str((j+k)%2),0,.0,.043,17*k,1.+.126*j,limit=33.)
    t=stallbench(a,b,-.641,-d+.993,0.,3.514,.911,.817)
    bench_tools(a.sub(-.392,-d+.488))
    implements(t,.403,.188,.004,-6)
    for j in range(5):
        t.ring('SilverScales' if j%2 else 'BronzeScales',.946,-.093,.017+.033*j,.179,.009,n=25)
        t.instance('Goblet'+str(j%2),-1.36+.253*j,.001,.0,-18.*j,1.,34.)
    tray(t,.046,-.104,.004,1,11)
    chest(a,b,w*.5-1.31,-d+1.27,133)


def work_yards():
    """The wet work is behind the porticoes, on the two lesser lanes."""
    from occupied import clay_tools
    from lanes import yardframe
    from house import drape
    p,q=yardframe('WetYards')
    # Yard doorway faces back along the side street. Local +Y is east.
    for s in (-1,1):
        a,b=inset(p,q,-99.12,25.62*s,-.027,-90.)
        W,D=11.35,14.583
        # Timber rain cover bears against the return wall.
        off=1 if s<0 else -1
        e=a.sub(-3.29,-7.951,.0,-90.)
        for j in range(16):
            u=(j-7.5)*.661
            e.beam('Cedar',(u,-2.212,3.255),(u,1.584,2.72),.093,.129,.79)
            e.beam('Tiles',(u,-2.212,3.353),(u,1.584,2.818),.67,.096,.784)
        e.box('Cedar',0.,1.277,2.594,10.677,.221,.238,.014,c=.693,grain=1)
        for u in [-5.02,-.721,4.973]:
            e.box('Wood',u,1.277,.0,.209,.204,2.737,.013,c=.716,grain=3)
            e.box('Bedrock',u,1.277,-.083,.367,.362,.364,.014,c=.644,chip=1.16)
            b.sub(-3.29,-7.951,.0,-90.).box('Collision',u,1.277,-.083,.311,.313,2.834)
        if s<0:
            wheel(a.sub(-1.62,-6.721),b.sub(-1.62,-6.721),3)
            clay_tools(a,b,W,D,3)
            t=stallbench(a,b,4.357,-7.437,90.,5.374,.91,.711)
            for i in range(10):
                t.instance(('Hydria','Pitcher','Jar','Bowl')[i%4],(i-4.5)*.511,.064*sin(i),.0,13*i,.936,42.)
            for j in range(4):
                a.instance('Storage',2.591+j*.603,-13.536,.002,j*11,.936,52.)
            b.box('Collision',3.474,-13.579,.0,2.39,.521,.864)
        else:
            for j in range(4):
                t=a.sub(-4.478,-5.214-j*1.474,.0,13+35*j)
                t.instance('Tub',k=2.04,limit=41.)
                t.drum('Indigo' if j%2 else 'Mulberry',0,0,.541,.464,.057,29,c=.654)
                t.rod('Pine',(-.112,.226,.572),(-.373,.354,1.346),.031,n=10)
                b.drum('Collision',-4.478,-5.214-j*1.474,-.01,.564,.737,12)
            t=stallbench(a,b,3.662,-10.27,90.,4.61,.843,.81)
            for j in range(5):
                t.instance('ReedBasket',(j-2)*.851,.011,.001,18*j,1.29,44.)
                for i in range(4):
                    v=tau*i/4
                    t.instance('Thread'+str((j+i)%4),(j-2)*.851+.172*sin(v),.151*cos(v),.203,i*43,1.146,37.)
            for k in [-1,1]:
                a.box('Wood',k*3.16,-12.934,.0,.122,.134,2.67,.012,c=.721,grain=3)
                b.box('Collision',k*3.16,-12.934,.0,.134,.124,2.67)
            a.rod('Wood',(-3.2,-12.934,2.473),(3.2,-12.934,2.473),.026,n=9)
            for j in range(5):
                drape(a,(j-2)*1.168,-12.934,2.421,1.04,1.581+.216*sin(j*23),['Saffron','Mulberry','Indigo','Ivy','Mulberry'][j])
            b.box('Collision',0.,-12.934,.0,6.38,.173,2.497)
        p.mesh.flush()
    p.mesh.save(limit=79.);q.mesh.save()
    inspection('Yards',[
        view('North',-96.28,-22.126,-.034,2,201,2.17),
        view('Clay',-104.26,-24.756,-.033,-13.,-145.,1.87),
        view('Return',-111.155,-24.313,-.033,4.,-9.,1.92),
        view('South',-93.221,21.616,-.033,1.,160.,2.37),
        view('Tubs',-104.374,27.441,-.033,-11,133.,1.912),
        view('Yarn',-108.411,25.941,-.033,-5.,182.,1.89)])
