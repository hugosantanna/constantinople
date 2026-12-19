"""Audience pavilion of the upper palace. All dimensions are model choices.
The cruciform hall takes up one of several readings of the Magnaura. The
east conch and portico borrow from other halls, without equating the hall
with the excavated mosaic court. Local +Y is the approach from the garden.
"""
from verger import *
from palace import COURT,platform
from courtcloth import hanging
from courtlight import hang,imperial as standard
from civic_stone import hall_path
import royal_paving
from vaulting import curved_cap
from lapidary import carving
from palacewalk import SHOW_CARVING

AXIS=(66.9,216.6,COURT+3*.141,90)
BAY=13.34
T=1.12
R=5.34
POST=2.08
S=8.662
EAVE=14.91

def porch(p,q):
    platform(p.sub(y=2.458),q.sub(y=2.458),26.554,7.206,3,.141,.417,'Chalk')
    for i in range(-3,4):
        if not i:continue
        banded_floor(p,i*3.733,2.963,.017,3.71,4.402,
                     'Cipollino' if abs(i)==3 else 'Pavonazzetto','Verde','Giallo')
    hall_path(p,0.,2.998,.023,3.688,True)
    # An elevated middle arch between two pairs of smaller ones.
    row=(-11.606,-7.317,-3.028,3.028,7.317,11.606)
    for i,x in enumerate(row):
        p.instance('CourtVeins' if i in (2,3) else 'CourtLight',x,4.722,.012,180*(i%2))
        supports(q,x,4.722,-.034,.367,6.422)
        a=p.sub(x,2.487)
        a.box('Cedar',0,0,8.643,.352,5.324,.454,.023,grain=2)
        a.box('Giallo',0,0,8.871,.371,5.317,.049,.007)
        a.box('Limestone',0,2.238,6.359,1.252,1.194,.336,.019,c=.877)
        if not i:continue
        r=(x-row[i-1])/2.
        b=p.sub(x-r,4.722)
        z=6.668
        b.spandrel('OldBrick',0,0,z,r,1.101,10.482 if i==3 else 9.496,n=28)
        b.arch('Verde',0,0,z,r-.091,1.133,.208,n=32)
        for s in (-1,1):
            b.voussoirs('MarbleCut',0,s*.568,z,r-.092,.226,.463,31,'Porphyry',4)
            b.arch('Giallo',0,s*.658,z,r+.366,.114,.102,n=35)
        b.rod('Iron',(-r,0,6.377),(r,0,6.377),.038,n=7)
        if i!=3:
            b.box('MarbleCut',0,.022,9.413,2*r+.02,1.24,.313,.022)
            hang(b,0.,-1.417,9.653,4.252,'Flask',1.354,1.421)
    for s in (-1,1):
        u=p.sub(s*7.317,2.698)
        u.box('Cedar',0,0,9.252,8.611,5.014,.247,.02,grain=1)
        tiled_slope(u,'Tiles',0,0,8.854,5.911,9.736,.987)
        decorated_rim(u.sub(y=2.621),8.613,9.174,.97)
        for i in range(16):
            u.box('Wood',(i-7.5)*.532,0,9.134,.116,5.17,.196,.012,c=.741,grain=2)
        sitting(p,q,s*8.932,1.656,.018)
        standard(p,q,s*4.094,1.416,.034,25*s,2.286)
        pots(p,s*10.883,1.862,.013,0,'Fern',1.288,27+s)
        # Side walls of the raised bay, long enough to touch the facade.
        p.box('PaleBrick',s*3.033,2.42,9.222,.361,4.855,1.359)
    a=p.sub(y=2.711)
    a.box('Cedar',0,0,10.325,6.161,5.154,.189,.018,c=.854,grain=1)
    a.box('Chalk',0,0,10.48,6.539,5.399,.238,.027,c=.862)
    hipped_roof(a,6.401,5.584,10.709,.344,.514,.446,'Tiles',1)
    a.box('Limestone',0,2.601,10.236,6.534,.527,.313,.031)
    for s in (-1,1):
        for j in range(2):
            b=p.sub(s*(3.711+4.228*j),4.886)
            rosette(b,0,.433,8.588,.398,'Gilt','Porphyry',8)

def casement(p,q,width,top,base,h,rise,lights,clear,inner,windows=True):
    """Wall from the foundations to the cornice. Frames on both reveals."""
    p.box('PaleBrick',0,0,-1.328,width,T,base+1.341,c=.842)
    q.box('Collision',0,0,-1.211,width,T+.028,top+1.225)
    f=p.sub(y=T/2.)
    a=p.sub(y=-T/2.,a=180)
    for s in (-1,1):
        x=(width+clear)*.25
        p.box('OldBrick',s*x,0,base,(width-clear)*.5,T,top-base,c=.897)
    real_window(p,clear,T,base,h,rise,lights,'OldBrick','MarbleCut',top,
                None,'Limestone',False,True)
    for i in range(lights):
        u=(i+.5-lights*.5)*clear/lights
        f.voussoirs('RedBrick',u,.037,base+h,clear/(2*lights),.324,.296,17,'Chalk',4,rise=rise)
    f.box('Proconnesian',0,.101,base-.228,clear+.57,.413,.237,.029,c=.878)
    bands(f,width,top-.487,.084,.298)
    if windows:
        for s in (-1,1):
            a.box('Verde',s*(clear/2+.194),.046,base-.113,.21,.173,h+.261,.012)
        revet(a,width,base-.455,inner,'Giallo',seed=738)
        bands(a,width,base-.47,.068,.269)
        bands(f,width,.804,.153,.362)
        f.box('Blocks',0,.08,-.927,width-.012,.424,1.879,.019,c=.812,chip=.654)
        if base>3.:
            for s in (-1,1):
                f.box('RedBrick',s*(width*.5-.227),.116,-.516,.454,.616,top+.516,.021,c=.746,chip=.748)
                for z in (.741,base-.389,top-.507):
                    f.box('Chalk',s*(width*.5-.227),.106,z,.473,.714,.231,.016)
            for j in range(max(1,round(width/3.52))):
                n=max(1,round(width/3.52))
                x=width*((j+.5)/n-.5)
                panel(f,x,.138,1.212,width/n-.807,base-1.68,'MarbleCut','Pavonazzetto','Chalk')

def portal(p,q):
    # Polished marble architrave. Withdraw the textiles from the path.
    w=4.823
    h=6.463
    for s in (-1,1):
        x=(R+.5*w)*.5
        a,b=inset(p,q,s*x,0)
        a.box('OldBrick',0,0,-1.111,R-.5*w,T,9.804,c=.814)
        b.box('Collision',0,0,-1.061,R-.5*w,T+.014,9.741)
        for j in (-1,1):
            c=a.sub(y=j*T/2,a=0 if j>0 else 180)
            revet(c,R-.5*w,8.221,'Porphyry','Verde',seed=114+s*4+j)
            panel(c,0,.097,1.263,2.087,4.487,'Chalk','Verde','Cipollino')
            rosette(c,0,.189,3.667,.742,'Giallo','Porphyry',12)
    p.box('PaleBrick',0,0,h-.081,w,T,S-h+.11)
    opening(p,q,w,h,T,True,'GardenHall','Porphyry',True)
    # Leaves swing outward under the portico. A second set of hangings
    # stands inboard, a short distance clear of the marble lintel.
    f=p.sub(y=-1.247,a=180)
    for s in (-1,1):
        hanging(f,2.752*s,0.,6.953,2.432,6.377,2,side=s,folds=7,seed=7+s)
        f.rod('Bronze',(s*3.903,0.,6.984),(s*3.903,-.792,7.423),.047,n=9)
    f.rod('Gilt',(-4.106,0,7.012),(4.106,0,7.012),.061,n=11)
    f.box('Pavonazzetto',0,-.621,7.791,10.611,.29,.703,.023)
    bands(f,10.672,8.412,-.528,.418)
    # A lunette of seven lights follows the central vault.
    p.box('OldBrick',0,0,S,2*R,T,.312)
    light=7.337
    for s in (-1,1):
        p.box('PaleBrick',s*(R/2+light/4),0,S+.29,R-light/2,T,EAVE-S-.29,c=.881)
    for i in range(7):
        step=light/7
        y=3.512-.16*(i-3)**2
        real_window(p.sub((i-3)*step),step,T,S+.307,y,.543,1,
                    'PaleBrick','Chalk',EAVE,None,'OldBrick',True,True)
    p.arch('Verde',0,-T/2-.019,S+.219,R-.777,.229,.234,n=48)
    p.arch('Giallo',0,-T/2-.036,S+.219,R-.883,.223,.108,n=48)

def pier(p,q):
    p.box('OldBrick',0,0,-.917,POST,POST,EAVE+.974,c=.847)
    q.box('Collision',0,0,-.911,POST+.327,POST+.327,EAVE+.917)
    p.box('Verde',0,0,-.116,POST+.58,POST+.58,.647,.058,c=.871)
    p.box('Giallo',0,0,.46,POST+.494,POST+.494,.113,.014)
    q.box('Collision',0,0,-.037,POST+.558,POST+.558,.644)
    for j in range(4):
        a=p.sub(a=90*j).sub(y=POST/2)
        revet(a,POST+.141,7.89,'Porphyry','Pavonazzetto',seed=123+j)
        panel(a,0,.077,1.17,1.804,2.337,'MarbleCut','Giallo','Cipollino')
        panel(a,0,.088,4.152,1.811,3.424,'Verde','Chalk','Porphyry')
        rosette(a,0,.202,6.112,.646,'Gilt','Verde',12)
        for s in (-1,1):a.box('Giallo',s*1.03,.042,.53,.097,.178,7.511,.011)
        festoon(a,POST+.259,7.738,'BlueSmalt',1.011)
        bands(a,POST+.512,8.11,.039,.482,1.312)
    p.box('Limestone',0,0,8.537,2.811,2.811,.167,.027)
    p.mesh.flush()

def crossing(p):
    """One high barrel over each arm and pendentives rising from the piers."""
    pos=R+.5*POST
    centre=(R+BAY)*.5
    d=BAY-R+.085
    for i in range(4):
        a=p.sub(a=i*90)
        a.arch('OldBrick',0,centre,S,R,d,.536,n=51)
        a.arch('GoldVault',0,centre,S,R-.063,d+.031,.088,n=51)
        a.arch('Lead',0,centre,S,R+.522,d+.035,.131,n=52)
        for j in range(13):
            a.arch('Lead',0,R+.317+j*.643,S,R+.641,.038,.051,n=52)
        for j,y in enumerate((R,R+POST,BAY-.567)):
            a.arch('Pavonazzetto',0,y,S,R-.267,.391,.473,n=51)
            a.voussoirs('Chalk',0,y,S,R-.214,.447,.341,47,'Verde' if j else 'Porphyry',3)
            for s in (-1,1):
                a.arch('Giallo',0,y+.216*s,S,R-.291,.114,.217,n=53)
        for j in range(4):
            y=R+POST+.796+j*1.179
            a.arch('BlueSmalt',0,y,S,R-.079,.297,.104,n=46)
            for k in (-1,1):a.arch('RedSmalt',0,y+k*.176,S,R-.09,.064,.139,n=45)
        # Tie beam between the springers, with a real drop chain.
        a.rod('Bronze',(-R-.173,pos,S-.04),(R+.173,pos,S-.04),.046,n=10)
        for t in (-1,1):
            a.rod('Bronze',(t*R,pos,S-.21),(t*(R-.741),pos,S+.529),.029,n=7)
        hang(a,0,pos,S-.04,5.248,'Boughs',1.622,1.242)
        # Close the spandrels where the cylinder meets the crossing.
        a.spandrel('OldBrick',0,pos,S,R+.43,POST,14.937,n=52,c=.82)
        a.slab('Lead',0,pos,15.004,2*pos+.245,POST+.27,.176,.044,c=.836)
        n=25
        def point(x,y):
            h=R*sin(pi*.5*x/n)
            r=sqrt(2*R*R-h*h)
            b=acos(min(1.,R/r))
            return circle(0,0,r,b+(pi*.5-2*b)*y/32,S+h)
        for x in range(n):
            for y in range(32):
                section=[(x,y),(x+1,y),(x+1,y+1),(x,y+1)]
                if not x:section.pop()
                pts=[point(u,v) for u,v in section]
                v=abs(y-15.5)
                m='BlueSmalt' if x in (1,23) or y in (0,31) else 'GoldVault'
                # Dark blue palmette with two tapering side leaves.
                if (v<1.86 and 5<x<19) or (3<x<14 and abs(v-(x-3)*.882)<1.733):m='BlueSmalt'
                if 5<x<13 and v<.91:m='RedSmalt'
                a.face(m,pts,.974,[((u-v)*.63,-z) for u,v,z in pts],
                       [unit(minus((0,0,S),t)) for t in pts])
        a.mesh.flush()

def crown(p):
    # Ring of clerestory windows tangent to a twelve-sided brick drum.
    z=S+R
    p.lathe('OldBrick',0,0,z,[(-.041,R),(-.043,R+1.39),(1.262,R+1.32),
            (1.372,R),(-.041,R)],n=60,caps=False)
    for m,h,t in [('Giallo',.019,.114),('Porphyry',.258,.213),
                  ('Proconnesian',.453,.168),('BlueSmalt',.708,.173),
                  ('Gilt',1.004,.128),('Verde',1.182,.181)]:
        p.ring(m,0,0,z+h,R,t,96,8)
    n=12
    w=(R+.486)*2*tan(pi/n)
    depth=1.029
    for i in range(n):
        a=p.sub(a=i*360/n).sub(y=R+.487,z=z)
        a.box('RedBrick',0,.0,1.142,w+.274,depth,.519,c=.821)
        a.box('Verde',0,-.501,1.218,w+.064,.168,.277)
        light=1.826
        for s in (-1,1):
            a.box('OldBrick',s*(w+light+.3)*.25,0,1.601,(w+.308-light)*.5,depth,3.281,c=.824)
            a.box('GoldVault',s*(w+light)*.25,-.484,1.605,(w-light)*.5,.122,3.092)
        real_window(a,light,depth,1.646,1.713,.843,1,'PaleBrick','MarbleCut',
                    4.881,None,'OldBrick',False,True)
        a.voussoirs('Chalk',0,.53,3.354,.906,.247,.284,23,'OldBrick',4,rise=.825)
        a.arch('RedSmalt',0,-.563,3.344,.958,.122,.171,n=23,rise=.922)
        decorated_rim(a.sub(y=.482),w+.228,4.403,.855)
    base=z+4.865
    p.ring('Gilt',0.,0.,base-.113,R,.183,105,10)
    curved_cap(p,base,R,4.636,96,32,'Lead','BlueSmalt',thickness=1.087,seams=24)
    # A radiating canopy of gold stars. No holy figure is assigned here.
    for j in range(24):
        a=p.sub(a=15*j)
        for k in range(4):
            t=.129+k*.286+.074*(j%2)
            c=cos(t)
            s=sin(t)
            b=(0,(R-.027)*c,base+(4.636-.027)*s)
            pts=[]
            for i in range(16):
                r=(.258-k*.031)*(.424 if i%2 else 1.)
                angle=tau*i/16.
                pts.append(plus(b,(r*cos(angle),-s*r*sin(angle),c*r*sin(angle))))
            for i in range(16):a.face('GoldVault',[b,pts[i],pts[i-1]])
        for k in range(25):
            aa,bb=k*pi/64,(k+1)*pi/64
            def end(t):return (0,(R-.026)*cos(t),base+(4.636-.026)*sin(t))
            a.rod('GoldVault',end(aa),end(bb),.049,n=6)
    p.ring('Giallo',0,0,base+4.287,1.893,.11,72,7)
    for d,m in [(1.77,'GoldVault'),(1.611,'RedSmalt'),(1.513,'GoldVault'),(1.419,'BlueSmalt')]:
        p.drum(m,0,0,base+4.104+.091*d,d,.087,n=56)
    for j in range(16):
        a=p.sub(z=base+4.192,a=22.5*j)
        a.floorpoly('Gilt',[(-.116,.641),(0,.167),(.116,.641),(.072,1.071),(0,1.267),(-.072,1.071)],.073,.064)
    p.round('Gilt',0,0,base+3.914,.311,.47,n=20)
    hang(p,0,0,base+4.011,6.037,'Boughs',3.,2.61)
    p.lathe('Bronze',0,0,base+5.711,[(0,.674),(.233,.443),(.419,.213),(.549,.183)],n=28)
    cross_finial(p,0,0,base+6.175,2.437,'Gilt',0)
    p.mesh.flush()

def side_arch(p,q):
    # Between outer wall and crossing pier. This wall also supports the
    # high barrel and the independent roofs of the four corner rooms.
    h=5.246
    a,b=inset(p,q,0,0,0,90)
    half=(BAY-T/2-R-POST)/2.
    a.spandrel('PaleBrick',0,0,h,half,POST,9.261,n=34)
    a.arch('Pavonazzetto',0,0,h,half-.113,POST+.042,.317,n=37)
    for s in (-1,1):
        a.voussoirs('MarbleCut',0,s*1.093,h,half-.106,.218,.461,33,'Verde',3)
        a.arch('Giallo',0,s*1.202,h,half+.328,.113,.116,n=32)
        for z in (4.883,5.128):
            a.box('MarbleCut',s*half,0,z,.466,2.329,.198,.026,c=.861)
    for j in range(3):
        a.box('OldBrick',0,0,9.168+j*1.573,2*half,POST,1.586,c=.81)
        a.box('Limestone',0,0,9.336+j*1.573,2*half,POST+.106,.233,c=.889)
    a.box('OldBrick',0,0,13.871,2*half,POST,1.011,c=.863)
    tiled_slope(a,'Tiles',0,0.,2*half+.189,POST+.36,14.827,.265)
    a.mesh.flush()

def corner(p,q,index):
    # Quiet bays under lower timber roofs. Geometry touches the side
    # arches at both edges. Light enters from two paired windows.
    span=BAY-T/2-R-POST
    a=p.sub(R+POST+span/2,R+POST+span/2)
    a.box('Cedar',0,0,8.756,span+.173,span+.177,.328,.024,grain=1)
    for s in range(7):
        x=(s-3)*span/6.
        a.box('Wood',x,0,8.493,.164,span+.126,.317,.019,c=.836,grain=2)
        a.box('Giallo',x,0,8.608,.177,span+.133,.053)
    hipped_roof(a.sub(.483,.483),span+1.145,span+1.145,9.232,.311,.274,.348,'Tiles',1)
    hang(a,0,0,8.657,3.532,'Flask',2.263,1.576)
    if index%2==0:
        from scholars import scribe,chest
        scribe(p,q,9.422,11.943,180,0 if not index else 2)
        chest(p,q,11.773,9.954,90.)
    else:
        sitting(p,q,10.163,11.854,.014)
        sitting(p,q,11.868,9.691,.018,90)
        pots(p,11.764,11.847,.02,2,'Fern',1.383,12+index)
    p.mesh.flush()

def conch(p,q):
    # Faces in toward the audience. A high half-dome over the throne.
    p.spandrel('OldBrick',0,0,S,R,T,EAVE,n=46,rise=4.824)
    p.arch('Porphyry',0,-T/2,S,R-.169,.384,.447,n=44,rise=4.687)
    p.voussoirs('MarbleCut',0,-T/2-.17,S,R-.128,.256,.437,41,'Verde',3,rise=4.723)
    # Radial ashlar is open in front. Inside and outside share each seam.
    n=16
    angle=180/n
    v=R+.519
    w=2*v*tan(pi*.5/n)
    for j in range(n):
        a,b=inset(p,q,0,0,0,(j+.5)*angle-90)
        f=a.sub(y=v)
        f.box('RedBrick',0,0,-1.633,w+.121,1.076,S+1.749,c=.782)
        b.box('Collision',0,v,-.833,w+.173,1.294,S+.811)
        for h in (.883,3.691,6.133,8.165):
            f.box('Limestone',0,.447,h,w+.177,.367,.267,c=.858)
        f=f.sub(y=-.539,a=180)
        panel(f,0.,.046,.379,w-.083,3.789,'Verde','Giallo','Pavonazzetto')
        panel(f,0.,.063,4.456,w-.079,3.296,'Verde','Chalk','Porphyry')
        for h in (3.994,7.927):bands(f,w,h,.093,.226,1.139)
    curved_cap(p,S,R,4.822,54,24,'Lead','GoldVault',0.,180.,1.013,14)
    # A filigree of vine ribs rising from the twelve marble boards.
    for j in range(17):
        a=p.sub(a=180*j/n-90)
        for k in range(16):
            def spot(t):return (0,(R-.048)*cos(t),S+4.773*sin(t))
            a.rod('BlueSmalt',spot(k*pi/32),spot((k+1)*pi/32),.066,n=8)
        for h in range(4):
            t=.127+h*.253
            a.round('RedSmalt',0,(R-.128)*cos(t),S+4.632*sin(t),.114,.193,n=8)
    for j in (0,1,2):
        p.ring(['Porphyry','Gilt','Verde'][j],0,0,S-.341+.163*j,R-.1,.127,54,8,a=0,span=180)
    p.mesh.flush()

def opus(p,q):
    # The stair platform runs to y = -1.979 at the foot of the entrance.
    # Carry the flags under the jambs and around the rear of the apse.
    d=BAY*2-1.24
    p.slab('Mortar',0,-.627,-.037,2*BAY,d,.62,c=.52)
    q.slab('Collision',0,-.627,0.,2*BAY,d,.53)
    for a,m in ((p,'Cipollino'),(q,'Collision')):
        a.lathe(m,0,-BAY,-.575,[(0,R+.517),(.575,R+.517)],n=41,a=180,span=180)
    # Compare the bedchamber described in Vita Basilii, chapter 89.
    royal_paving.materials()
    banded_floor(p,0,0,-.018,10.621,10.621,'Pavonazzetto','Black','Verde')
    for i in range(4):
        a=p.sub(a=90*i)
        for j in range(3):
            x=(j-1)*3.531
            for k in range(2):
                y=7.168+k*3.783
                hall_path(a,x,y,.002,3.505,j==1)
                a.slab('Giallo',x,y-1.809,-.013,3.524,.135,.084,.005)
                a.slab('Black',x,y+1.807,-.013,3.524,.139,.087,.005)
        a.slab('Verde',0,12.991,-.016,10.682,.583,.133,.008)
        for s in (-1,1):
            a.slab('Black',s*5.305,9.18,-.017,.102,7.617,.124)
        for j in range(2):
            for k in range(2):
                banded_floor(a,7.322+3.908*j,7.322+3.911*k,-.013,3.891,3.889,
                             'Cipollino' if j==k else 'MarbleCut','Porphyry','Giallo')
        for j in range(3):
            a.slab('Black',0,4.637+j*.137,.003,9.14,.078,.093,.007)
            for s in (-1,1):
                a.slab('Verde',s*(2.636+.137*j),0,.002,.082,4.592,.087,.006)
        # Paired triangular inlays with a small gold-coloured stone key.
        for j in range(13):
            f=a.sub((j-6)*.357,3.898)
            f.floorpoly('Black',[(-.155,-.615),(.155,-.615),(0,.376)],.005,.047)
            f.floorpoly('Giallo',[(-.096,-.523),(.096,-.523),(0,.179)],.009,.044)
        # Narrow streams of green Thessalian stone meet the corner roundels.
        u=a.sub(a=45.)
        for s in (-1,1):
            for m,w,h in [('Black',.393,-.002),('Giallo',.331,.001),('Verde',.241,.0055)]:
                u.slab(m,3.21,.387*s,h,1.374,w,.053)
        b=a.sub(3.432,3.432)
        for j,(r,m) in enumerate([(1.447,'Verde'),(1.374,'Giallo'),(1.191,'Black'),(1.058,'Cipollino')]):
            b.drum(m,0,0,-.079,r,.087+j*.004,n=48)
        royal_paving.disk(b.sub(a=-45.),'PalaceEagle',.023)
        for j in range(24):
            b.sub(a=j*15).floorpoly('Porphyry',[(0,1.218),(.112,1.299),(0,1.364),(-.112,1.299)],.019,.058)
    for j,(r,m) in enumerate([(3.211,'Black'),(3.142,'Giallo'),(2.986,'Verde'),(2.523,'Black'),
                              (2.407,'Giallo'),(2.273,'Porphyry')]):
        p.drum(m,0,0,-.087,r,.095+j*.003,n=96)
    royal_paving.disk(p,'PalacePeacock',.026)
    for j in range(60):
        a=p.sub(a=6*j)
        a.floorpoly('Chalk',[(0,2.53),(.138,2.753),(0,2.974),(-.137,2.753)],.019,.083)
        a.floorpoly('Porphyry' if j%2 else 'Black',[(0,2.606),(.089,2.753),(0,2.892),(-.089,2.753)],.023,.072)
    p.mesh.flush()

def dais(p,q):
    # Rectilinear marble steps meeting the continuous curved pavement.
    # Align joints across the first riser. The risers also support the
    # gilded tree and the paired guardians, clear of the central stairs.
    for j in range(4):
        h=(j+1)*.146
        front=-8.374-.428*j
        back=-15.905
        w=9.876-.647*j
        y=(front+back)/2
        q.slab('Collision',0,y,h,w,front-back,.219)
        p.slab('Proconnesian',0,y,h-.018,w,front-back,.196,.016,c=.861)
        for k in range(8):
            x=(k-3.5)*w/8.
            p.slab('MarbleCut',x,front-.193,h,w/8.-.006,.435,.118,.014,c=.891,offset=True)
            p.box('Verde',x,front+.008,h-.123,w/8.-.009,.052,.039,.004)
    banded_floor(p,0,-13.013,.587,7.841,5.72,'Cipollino','Black','Giallo')
    for s in (-1,1):
        standard(p,q,s*3.498,-10.57,.592,17*s,3.72)
        standard(p,q,s*4.657,-6.607,.009,41*s,2.22)
    from embassy import reception
    reception(p.sub(y=-13.884,z=.602),q.sub(y=-13.884,z=.602))

def shell():
    p,q=point_pair('CourtOfAudience',*AXIS)
    porch(p,q)
    p=p.sub(y=-BAY)
    q=q.sub(y=-BAY)
    opus(p,q)
    dais(p,q)
    for i in range(4):
        a,b=inset(p,q,0,0,0,90*i)
        u,v=inset(a,b,0,BAY)
        if i==0:portal(u,v)
        elif i==2:conch(u,v)
        else:
            casement(u,v,2*R,EAVE,4.322,3.587,1.234,5,8.133,'Pavonazzetto')
            # A second tier of inset arcades to the side arms.
            for j in range(5):
                x=(j-2)*1.756
                f=u.sub(x,-T/2,a=180)
                blind_arch(f,0,.047,10.134,1.428,2.671,'Chalk','Verde')
                rosette(f,0,.251,11.437,.459,'Gilt','Porphyry',8)
            for sign in (-1,1):
                sitting(a,b,sign*2.933,BAY-1.521,.012)
                standard(a,b,sign*4.434,BAY-1.676,.023,23*sign,1.746)
            hanging(a.sub(y=BAY-1.135,a=180),0,0,4.014,2.286,3.271,3,folds=5,seed=32+i)
            lamp(a.pt(0.,BAY-3.,6.),'SkyFill',483,903,5541)
        for sign in (-1,1):
            # Two outer cheeks terminate the high barrel. Narrow corner
            # windows below outer hips light the attendants' seats.
            pos=R+POST/2.
            g,h=inset(u,v,sign*pos,0)
            g.box('PaleBrick',0,0,-1.282,POST,T,EAVE+1.288,c=.854)
            h.box('Collision',0,0,-1.111,POST,T+.224,EAVE+1.123)
            g.box('RedBrick',0,.511,-.578,1.143,.871,EAVE+.761,.026,c=.859)
            for z in (.76,3.686,6.292,8.119,10.411,12.537,14.321):
                g.box('Chalk',0,.585,z,1.419,.997,.231,.022,c=.87)
            revet(g.sub(y=-.536,a=180),POST,8.129,'Porphyry','Verde',seed=142+i*31+sign)
            side_arch(*inset(a,b,sign*pos,(R+POST+BAY-T/2)/2))
            distance=BAY+T/2.-R-POST
            c,d=inset(u,v,sign*(R+POST+distance/2),0)
            casement(c,d,distance,9.236,3.486,3.412,1.32,2,3.719,'Cipollino')
        decorated_rim(u.sub(y=.583),2*(R+POST),EAVE-.568,1.212)
        pier(*inset(a,b,pos,pos))
        corner(a,b,i)
    paired(p,q)
    p,q=point_pair('AudienceVault',*AXIS)
    a=p.sub(y=-BAY)
    crossing(a)
    crown(a)
    p.mesh.save()
    lamp(a.pt(0,0,8.34),'SkyFill',932,1427,5700)
    lamp(a.pt(0,-10.3,5.422),'SkyFill',636,845,4654)
    if SHOW_CARVING:
        carving(*a.pt(-10.856,0,.002))
        inspection('Lapidary',[
            stop('Crossing',80.235,216.603,.08,8,-90,1.55),
            stop('Stand',80.232,209.136,.08,-7,-90,1.637,False),
            stop('Hinge',80.241,206.916,.08,-11,-90,1.724,False)+[52.],
            stop('Lip',81.147,206.649,.08,-11,-137,1.658,False)+[41.],
            stop('Dome',80.241,212.322,.08,41,83,1.74,False)])
    audience_walk()


def audience_walk():
    inspection('Audience',[
        stop('Steps',49.897,216.571,COURT,18,0,1.77),
        stop('Arch',60.856,216.609,.08,19,1,1.54,False),
        stop('Bronze',66.796,216.612,.08,11,0,1.47,False),
        stop('Pavement',74.594,216.612,.08,-19,0,1.61,False),
        stop('Fan',77.108,216.612,.08,-35,0,1.69,False),
        stop('Vault',80.265,216.615,.08,88,0,1.49,False),
        stop('Throne',84.853,216.616,.08,9,0,1.778,False),
        stop('Tree',89.607,216.692,.518,15,-34,1.545,False),
        stop('Lions',91.211,216.422,.664,-6,37,1.637,False),
        stop('Gold',92.469,216.649,.664,8,0,1.83,False),
        # Descend all four risers before the camera holds. The 31 cm
        # capsule can still rest on the higher tread over a mid-stair mark.
        stop('Return',88.231,216.547,.08,18,180,1.81,False),
        stop('SideArm',80.209,216.421,.08,6,89,1.74,False),
        stop('Desk',80.231,224.875,.08,1,46,1.68,False),
        stop('Out',80.256,216.623,.08,6,180,1.54,False),
        stop('Columns',63.911,216.594,.08,4,177,1.52,False),
        stop('Garden',54.666,216.608,COURT,9,150,1.55,False)])
