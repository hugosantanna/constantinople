"""Work and storage at a modest landing. Nothing marks an attested shop."""

from courts import *
from shore_plan import GATE,YAW,HIGH,WHARF,MERCHANT,SEA,shore
from wharf import cord,coil
from ships import DECK
from tidewear import exposed_pair,joint
from headland import lantern
from upper_trade import post

FISH_STALLS=(-25.113,-20.381,-15.617)


def pitcher(k):
    f=Frame(Piece('StowedJar'+str(k),df=False))
    m=('Amphora','Pottery','RustClay')[k]
    # Broad shoulder, short neck and handles rising above the rim.
    f.lathe(m,0,0,0,[(0,.072),(.059,.119),(.174,.182),(.339,.203),
            (.503,.206),(.568,.183),(.631,.092),(.649,.081),(.746,.069),
            (.757,.087),(.779,.088),(.782,.058),(.722,.056)],24,c=.813,warp=.007)
    for j in range(9):
        z=.23+.039*j
        r=.207-1.71*max(0.,.419-z)**2
        f.ring(m,0,0,z,r,.005,21,5,c=.728)
    for s in (-1,1):
        def handle(t):
            return (s*(.149*(1.-t)+.071*t+.086*sin(pi*t)),0,.563+.167*t+.178*sin(pi*t))
        for j in range(14):
            f.rod(m,handle(j/14.),handle((j+1)/14.),.029,n=8,c=.841)
    f.drum('Wood',0,0,.742,.061,.051,12,c=.671,b=.007)
    for i in range(2):
        f.ring('Rope',0,0,.711+.013*i,.078,.009,n=11,sides=5,c=.708)
    f.mesh.save(False)


def salted():
    # Silver-sided catch with a darker back and a forked tail. The
    # assembled tray, including the pierced wicker, is instanced as one.
    for name,c,r in [('Gills',0x935344,.291),('Mackerel',0x3b5c5c,.224),
                     ('SilverFish',0xb6c1b2,.192),('FishEye',0x181b1b,.083)]:
        finish(name,c,r,.104,both=True)
    p=Frame(Piece('Catch',df=False))
    p.slab('Wood',0,0,.041,.926,.564,.064,.011,c=.813)
    for s in (-1,1):
        p.box('Cedar',s*.45,0,0,.035,.566,.137,.009,c=.825,grain=2)
        p.box('Cedar',0,s*.268,0,.884,.035,.137,.009,c=.783,grain=1)
    for j in range(8):
        f=p.sub((j//4-.5)*.409,(j%4-1.5)*.109,.106+j%2*.036,p.rng.uniform(-6.,6.)+(j%3==0)*180)
        def pt(t,k):
            radius=.057*sin(pi*t)**.782*(1.243-.539*t)
            return (.318*(t-.46),radius*cos(k*tau/12),radius*.671*sin(k*tau/12))
        for i in range(12):
            for k in range(12):
                m='SilverFish' if 3<=k<9 else 'Mackerel'
                if i==2 and k in (2,3,4,5):m='Gills'
                f.face(m,[pt(i/12,k),pt(i/12,k+1),pt((i+1)/12,k+1),pt((i+1)/12,k)],
                       .751+.11*sin(i*3.12))
        for sign in (-1,1):
            f.face('Mackerel',[(.127,.016*sign,0),(.212,.041*sign,0),(.189,0.,.004),(.139,0,0)],.792)
            f.drum('FishEye',-.103,.022*sign,.006,.009,.017,8,c=.682,top=.006)
        f.face('Mackerel',[(-.056,.048,0),(.029,.079,.011),(.078,.043,0)],.814)
    p.mesh.save(False)


def jars(p,q,x,y,n=4,d=2,a=0.,z=.0):
    f,g=inset(p,q,x,y,z,a)
    w=n*.468
    length=d*.47
    for i in range(n):
        for j in range(d):
            u=.468*(i+.5-n*.5)
            v=.47*(j+.5-d*.5)
            f.instance('StowedJar'+str((i+2*j)%3),u,v,.003,
                       f.rng.uniform(-66.,66.),f.rng.uniform(.914,1.026),limit=52.)
            f.ring('Rope',u,v,.073,.156,.026,n=13,sides=5,c=.673)
    for s in (-1,1):
        f.box('OldDoor',0,s*length*.5,-.023,w,.073,.142,.008,c=.752,grain=1)
        f.box('Wood',s*w*.5,0,-.016,.071,length+.077,.139,.01,c=.716,grain=2)
    g.box('Collision',0,0,-.05,w+.047,length+.037,.893)


def bale(f,g,x,y,z=0.,k=0):
    t=f.sub(x,y,z,k*77%8-4)
    t.box('Sackcloth',0,0,0,.943,.623,.581,.111,c=.681+.06*(k%3),chip=.356,offset=True)
    for s in (-1,1):
        for r in (-1,1):
            u=.283*s
            t.rod('Rope',(u,r*.317,.068),(u,r*.317,.512),.014,n=7,c=.517)
            t.rod('Rope',(u,r*.317,.516),(u,r*.237,.588),.014,n=7,c=.614)
            t.rod('Rope',(u,r*.239,.588),(u,0,.588),.014,n=7,c=.64)
        t.rod('Rope',(s*.397,0,.591),(s*.48,0,.503),.014,n=7,c=.556)
        t.rod('Rope',(s*.48,0,.503),(s*.48,0,.069),.014,n=7,c=.547)
    t.rod('Rope',(-.397,0,.591),(.397,0,.591),.014,n=7,c=.687)
    g.box('Collision',x,y,z-.028,.943,.621,.607)


def dry_net(p,q,x,y,w,angle=0.):
    f,g=inset(p,q,x,y,0,angle)
    for s in (-1,1):
        f.drum('OldDoor',s*w*.5,0,-.066,.094,2.637,11,c=.803,top=.071)
        for j in range(3):
            f.ring('Rope',s*w*.5,0,2.186+.027*j,.079,.017,11,5)
    g.box('Collision',0,0,-.117,w+.141,.254,2.427)
    def loc(u,v):
        return ((u-.5)*w+.109*v*sin(19*u),.047*sin(12*u+5*v)+.118*v*v*sin(9*u),
               2.247-1.612*v-.226*sin(u*pi)+.092*v*cos(u*11))
    n=round(w/.121)
    for j in range(15):
        for i in range(n):
            if (i+j)%2:continue
            for k in (-1,1):
                if not 0<=i+k<=n:continue
                f.rod('Rope',loc(i/n,j/15.),loc((i+k)/n,(j+1)/15.),.006,n=4,c=.562)
    for j in range(n):
        f.rod('Rope',loc(j/n,0.),loc((j+1)/n,0.),.016,n=6,c=.753)
        if not j%3:
            u,v,z=loc(j/n,0.)
            f.rod('Wood',(u,v,z-.046),(u+.093,v,z-.046),.043,n=8,c=.741)
            u,v,z=loc(j/n,1.)
            f.drum('Bedrock',u,v,z-.066,.032,.087,8,c=.591,b=.008)


def storage(p,q,x,y,w,d,high,covered=True):
    f,g=inset(p,q,x,y)
    for s in (-1,1):
        for i in range(4):
            u=(i/3-.5)*w
            v=d*.5*s
            post(f,g,u,v,0.,high,.219)
            f.beam('Wood',(u,v,high-.744),(u,v-.829*s,high-.057),.125,.158,c=.791)
            if i!=3:f.beam('Wood',(u,v,high-.801),(u+.871,v,high-.111),.134,.141,c=.761)
            f.box('Cedar',u,0,high-.302,.234,d+.191,.32,.015,c=.792,grain=2)
        f.box('Cedar',0,d*.5*s,high-.319,w+.446,.26,.291,.015,c=.806,grain=1)
    if covered:
        hipped_roof(f,w+.616,d+.659,high,.346,.337,.523,'TileShade',1)
    else:
        from house import canopy
        canopy(f,0,-d*.5,high,w+.412,d+.34,'Flax','Indigo',.293)
    g.box('Collision',0,0,high-.233,w+.138,d+.249,1.673)
    for s in (-1,1):
        hang(f,s*w*.25,0,high-.03,2.596,'Lamp_SilverDish',1.159,.897)
        lamp(f.pt(s*w*.25,0,2.63),'Vesper',83,532,2130)


def work():
    for i in range(3):pitcher(i)
    salted()
    # A shaded court inside the gate with scales, stored oil and a
    # well. No signboard or emblem identifies the owner of the wharf.
    p,q=exposed_pair('ManganaStores',*GATE,HIGH,YAW)
    storage(p,q,18.302,-8.49,18.124,7.16,4.616)
    for i in range(3):
        jars(p,q,11.113+i*5.578,-10.686,6,3)
        bale(p,q,12.183+i*5.427,-8.52,k=i)
        bale(p,q,11.156+i*5.427,-8.51,k=i+1)
        bale(p,q,11.716+i*5.427,-8.52,.576,i)
    dry_net(p,q,-15.344,-11.473,7.755,-2.)
    stall(p,q,-24.169,-8.408,9.,3,'potter')
    courtyard_well(p,q,-10.086,-8.427,cover=False)
    sitting(p,q,-20.775,-12.365,0.,0)
    for u in (-27.54,-6.67,6.83,28.213):
        bed(p,q,u,-13.746,3.36,2.641,-.022)
        tree(p,'Pillar' if u<0 or u>20 else 'Fig',u,-13.746,.208,u*16,
             1.376 if u<0 else 1.661)
    for s in (-1,1):
        jars(p,q,16.189*s,3.716,5,2)
        sitting(p,q,22.319*s,8.786,-.021,180.)
        lantern(p,s*17.34,1.386,-.096,0.)
    paired(p,q)

    p,q=exposed_pair('FishQuay',*GATE,WHARF,YAW)
    from docklife import workshop
    workshop(p,q)
    for i,u in enumerate(FISH_STALLS):
        stall(p,q,u,15.982,0.,i+2,'landing')
        p.instance('Tub',u-.397,18.436,.0,i*36,1.21,limit=43.)
        q.drum('Collision',u-.397,18.436,-.086,.339,.551,n=11)
        p.instance('Catch',u-.41,18.463,.518,i*32,.772,limit=29.)
    dry_net(p,q,-21.69,11.501,11.24)
    dry_net(p,q,29.213,16.361,7.522,90)
    storage(p,q,19.946,15.522,12.44,6.916,3.757)
    for i in range(3):
        jars(p,q,15.486+4.172*i,13.813,5,2,i*2.)
        for j in range(3):
            x=15.42+4.218*i+.738*j
            p.instance('OpenCrate',x,16.822,0.,3.*j,limit=61.)
            p.instance('ReedGrain' if j%2 else 'ReedFruit',x,16.831,.297,33*i,.911,limit=35.)
            q.box('Collision',x,16.814,-.043,.714,.567,.773)
    for i in range(4):
        x=12.267+4.743*i
        joint(p,x,10.231,.023,4)
    for j,x in enumerate((-29.314,-17.739,-10.923,11.476,23.276,30.12)):
        y=27.933
        p.box('Cedar',x,y,-.079,.191,.196,3.719,.021,c=.681,grain=3)
        q.box('Collision',x,y,-.239,.219,.219,3.931)
        lantern(p,x,y-.13,.396,180)
        coil(p,x+.529,y-.169,.002,.263,4,-21.)
        if not j%2:jars(p,q,x+1.617,y,3,2)
    paired(p,q)

    p,q=exposed_pair('PierLoads',*GATE,WHARF,YAW)
    for s in (-1,1):
        x=s*2.713
        for y in (35.313,46.134):
            p.box('Cedar',x,y,-.239,.164,.173,3.849,.011,c=.632,grain=3)
            q.box('Collision',x,y,-.241,.197,.19,3.853)
            lantern(p,x,y,.333,90*s)
            f=p.sub(x,y,.333,90*s)
            # Heavy iron swivel and suspension hoop behind the fine lamp
            # chains. These stay legible against the sky at walking range.
            f.rod('Iron',(0,.837,3.201),(0,.837,2.917),.016,n=9,c=.386)
            for k in range(3):
                a=k*tau/3.
                f.rod('Iron',(0,.837,2.941),(.118*cos(a),.837+.118*sin(a),2.502),
                      .009,n=7,c=.637)
        u=s*8.261
        jars(p,q,u,52.479,6,2,4.*s,z=.012)
        for i in range(2):
            bale(p,q,s*(4.681+i*1.074),52.449,.01,i)
        bale(p,q,s*5.237,52.446,.587,3)
        p.instance('Tub',s*10.819,57.563,.007,0.,1.424,limit=53.)
        q.drum('Collision',s*10.819,57.563,-.152,.409,.788,n=12)
    paired(p,q)
    p,q=exposed_pair('CargoHatch',*shore(*MERCHANT[:2]),SEA+DECK,YAW)
    jars(p,q,-1.63,1.255,4,2)
    bale(p,q,2.934,1.258,0.,2)
    bale(p,q,3.901,1.245,0.,3)
    # Cover the cargo hatch, leaving a passage round all sides.
    p.box('OldDoor',-1.981,-1.13,.0,1.513,.99,.249,.019,c=.635)
    for i in range(6):
        p.slab('Cedar',-2.607+.25*i,-1.13,.292,.236,1.073,.107,.007,c=.751,grain=2)
    q.box('Collision',-1.981,-1.13,-.061,1.534,1.079,.478)
    paired(p,q)
