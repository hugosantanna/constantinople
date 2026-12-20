"""Audience pavilion of the upper palace. All dimensions are model choices.
The court, upper windows, lintels and timber roof are a synthesis. The
Tekfur comparison is later. This is neither a survey nor an identification
of the Magnaura. Local +Y is the approach from the garden.
"""
from verger import *
from functools import partial
import civic_fittings as civic
bench=partial(civic.seat,style='Hall')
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
import palatine as range_art
EAVE=range_art.EAVE

def porch(p,q):
    platform(p.sub(y=2.458),q.sub(y=2.458),26.554,7.206,3,.141,.417,'Chalk')
    for i in range(-3,4):
        if not i:continue
        banded_floor(p,i*3.733,2.963,.017,3.71,4.402,
                     'Cipollino' if abs(i)==3 else 'Pavonazzetto','Verde','Giallo')
    hall_path(p,0.,2.998,.023,3.688,True)
    # A straight terrace over all five arches. The broad arch at the centre
    # is shallower, so the gallery floor can run in one unbroken line.
    row=(-11.606,-7.317,-3.028,3.028,7.317,11.606)
    for i,x in enumerate(row):
        p.instance(civic.shaft('HallVeined' if i in (2,3) else 'HallIvory',.354,6.362),x,4.722,.012,180*(i%2))
        supports(q,x,4.722,-.034,.367,6.422)
        a=p.sub(x,2.487)
        a.box('Cedar',0,0,8.691,.352,5.324,.453,.023,grain=2)
        a.box('Giallo',0,0,8.872,.371,5.317,.047,.007)
        a.box('Limestone',0,2.238,6.359,1.252,1.194,.336,.019,c=.877)
        if not i:continue
        r=(x-row[i-1])*.5
        b=p.sub(x-r,4.722)
        rise=2.081 if i==3 else 1.847
        b.spandrel('OldBrick',0,0,6.668,r,1.101,9.23,n=28,rise=rise)
        b.arch('Verde',0,0,6.668,r-.091,1.133,.208,n=32,rise=rise-.09)
        for s in (-1,1):
            b.voussoirs('MarbleCut',0,s*.568,6.668,r-.092,.226,.463,31,'Porphyry',4,rise=rise-.091)
            b.arch('Giallo',0,s*.658,6.668,r+.366,.114,.102,n=35,rise=rise+.368)
        b.rod('Iron',(-r,0,6.377),(r,0,6.377),.038,n=7)
        if i!=3:
            hang(b,0.,-1.417,9.127,4.252,'Flask',1.354,1.421)
    for s in (-1,1):
        u=p.sub(s*11.606,4.722)
        u.box('OldBrick',s*.22,0,6.654,.452,1.103,2.586,c=.827)
        u.box('MarbleCut',s*.126,.573,6.787,.312,.126,2.16,.016)
        bench(p,q,s*8.932,1.656,.018)
        standard(p,q,s*4.094,1.416,.034,25*s,2.286)
        pots(p,s*10.883,1.862,.013,0,'Fern',1.288,27+s)
    for i in range(35):
        p.box('CourtOak',(i-17)*.701,2.716,8.909,.135,4.619,.199,.01,c=.722,grain=2)
    range_art.balcony(p.sub(y=.523),24.316,5.016,rich=True)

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
            civic.tablet(c,0,.189,3.667,.742,'Giallo','Porphyry',12)
    p.box('PaleBrick',0,0,h-.081,w,T,S-h+.11)
    civic.portal(p,q,w,h,T,True,'GardenHall','Porphyry',True)
    # Leaves swing outward under the portico. A second set of hangings
    # stands inboard, a short distance clear of the marble lintel.
    f=p.sub(y=-1.247,a=180)
    for s in (-1,1):
        hanging(f,2.752*s,0.,6.953,2.432,6.377,2,side=s,folds=7,seed=7+s)
        f.rod('Bronze',(s*3.903,0.,6.984),(s*3.903,-.792,7.423),.047,n=9)
    f.rod('Gilt',(-4.106,0,7.012),(4.106,0,7.012),.061,n=11)
    f.box('Pavonazzetto',0,-.621,7.791,10.611,.29,.703,.023)
    bands(f,10.672,8.412,-.528,.418)
    p.box('OldBrick',0,0,S,2*R,T,range_art.STOREY-S,c=.831)

def pier(p,q):
    p.box('OldBrick',0,0,-.917,POST,POST,S+.974,c=.847)
    q.box('Collision',0,0,-.911,POST+.327,POST+.327,S+.917)
    p.box('Verde',0,0,-.116,POST+.58,POST+.58,.647,.058,c=.871)
    p.box('Giallo',0,0,.46,POST+.494,POST+.494,.113,.014)
    q.box('Collision',0,0,-.037,POST+.558,POST+.558,.644)
    for j in range(4):
        a=p.sub(a=90*j).sub(y=POST/2)
        revet(a,POST+.141,7.89,'Porphyry','Pavonazzetto',seed=123+j)
        panel(a,0,.077,1.17,1.804,2.337,'MarbleCut','Giallo','Cipollino')
        panel(a,0,.088,4.152,1.811,3.424,'Verde','Chalk','Porphyry')
        civic.tablet(a,0,.202,6.112,.646,'Gilt','Verde',12)
        for s in (-1,1):a.box('Giallo',s*1.03,.042,.53,.097,.178,7.511,.011)
        civic.laurel(a,POST+.259,7.738,'BlueSmalt',1.011)
        bands(a,POST+.512,8.11,.039,.482,1.312)
    p.box('Limestone',0,0,8.537,2.811,2.811,.167,.027)
    p.mesh.flush()

def corner(p,q,index):
    # Working desks, braziers and benches below the two internal galleries.
    span=BAY-T/2-R-POST
    a=p.sub(R+POST+span/2,R+POST+span/2)
    hang(a,0,0,8.991,3.532,'Flask',2.263,1.576)
    if index%2==0:
        from scholars import scribe,chest
        scribe(p,q,9.422,11.943,180,0 if not index else 2)
        chest(p,q,11.773,9.954,90.)
    else:
        bench(p,q,10.163,11.854,.014)
        bench(p,q,11.868,9.691,.018,90)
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
    range_art.prepare()
    p,q=point_pair('CourtOfAudience',*AXIS)
    porch(p,q)
    p=p.sub(y=-BAY)
    q=q.sub(y=-BAY)
    opus(p,q)
    dais(p,q)
    for i in range(4):
        a,b=inset(p,q,0,0,0,90*i)
        u,v=inset(a,b,0,BAY)
        pos=R+POST*.5
        if i in (0,2):
            if not i:portal(u,v)
            else:conch(u,v)
            span=(BAY-R)*.5
            for sign in (-1,1):
                for j in (0,1):
                    x=sign*(R+(j+.5)*span)
                    range_art.lower(u,v,x,span,False,8*i+2*j+sign)
                    if i==2:
                        range_art.gallery_light(u,x,span,8*i+2*j+sign)
        else:
            span=2*BAY/6.
            for j in range(6):
                range_art.lower(u,v,(j-2.5)*span,span,True,6*i+j)
            for sign in (-1,1):
                bench(a,b,sign*2.933,BAY-1.521,.012)
                standard(a,b,sign*4.434,BAY-1.676,.023,23*sign,1.746)
            hanging(a.sub(y=BAY-1.135,a=180),0,0,4.014,2.286,3.271,3,folds=5,seed=32+i)
            lamp(a.pt(0.,BAY-3.,6.),'SkyFill',483,903,5541)
        if i!=2:range_art.upper_front(u,i)
        range_art.outside(u,i)
        # Each projecting corner quoin is placed once at the common mitre.
        f=a.sub(BAY,BAY)
        f.box('PaleBrick',0,0,-1.276,T+.062,T+.062,EAVE+1.319,c=.857)
        for j in range(19):
            f.box('Limestone',0,0,.268+.807*j,T+.182,T+.182,.221,.012,c=.894)
        pier(*inset(a,b,pos,pos))
        corner(a,b,i)
    paired(p,q)
    p,q=point_pair('AudienceRoof',*AXIS)
    a=p.sub(y=-BAY)
    range_art.roof(a)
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
