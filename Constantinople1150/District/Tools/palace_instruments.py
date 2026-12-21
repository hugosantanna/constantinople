"""Bronze bowls and a monumental kithara in the invented lower sanctuary.

Three heights, visibly different diameters and one to three bands repeat
the rising phrase without written instructions or dependence on hearing.
The torches use the actual carved sockets. All motion belongs to Regia.
"""
from math import cos, sin, pi, tau
import stonework as sw
from mason import Frame
from palace_mason import pair
from palace_depths import DEEP, GATE

LYRE=(6.19,314.,DEEP)
BOWLS=(('ApolloLow',23.,310.78,.623,.752),
       ('ApolloMid',19.78,314.,.51,.838),
       ('ApolloHigh',23.,317.22,.416,.937))
BRAZIERS=('HekateOne','HekateTwo','HekateThree')



def reused_plate(f):
    """Fictional enlarged bronze boss inspired by Julian's bull and two stars.

    The back still shows the older seven strings. A different alloy, punched
    nail heads and a broken beaded border distinguish the overlaid plate.
    """
    g=f.sub(.139,0,1.807,-90)
    g.rod('GreenCopper',(0,-.025,0),(0,.002,0),.353,n=44)
    for i in range(38):
        if i in (3,4,5,16,23,31,32):continue
        a=tau*i/38
        u,v=.323*cos(a),.323*sin(a)
        g.rod('DullGold',(u,-.002,v),(u,.018,v),.009,n=7)
    # The relief is modelled at doorway scale. The ground line and legs are
    # separate so the gap between the hooves reads in oblique torchlight.
    flank=[(-.209,.031),(-.148,.072),(-.037,.061),(.066,.083),(.116,.113),
           (.177,.082),(.199,.021),(.163,-.082),(.102,-.108),(.032,-.073),
           (-.048,-.096),(-.151,-.061),(-.186,-.098)]
    g.profile('DullGold',flank,.012,.028,c=.846)
    g.profile('Bronze',[(.122,.09),(.199,.117),(.247,.078),(.227,.013),
                         (.209,-.033),(.161,-.026),(.135,.016)],.033,.026)
    for x,k in ((-.186,-1),(-.137,1),(.092,-1),(.143,1)):
        g.profile('DullGold',[(x-.022,-.042),(x+.021,-.041),(x+.011+k*.013,-.151),
                              (x+.028+k*.013,-.193),(x-.011+k*.013,-.19),
                              (x-.023+k*.013,-.124)],.013,.023,c=.786)
    for x,k in ((.159,-1),(.218,1)):
        g.rod('Gilt',(x,.041,.082),(x+.024*k,.051,.157),.016,n=7,end=.182)
        g.rod('Black',(x,.039,.064),(x,.057,.064),.009,n=8)
    g.rod('Gilt',(-.2,.017,.048),(-.236,.015,-.066),.009,n=8)
    g.rod('DullGold',(-.236,.015,-.062),(-.212,.018,-.144),.009,n=8,end=1.52)
    g.box('Bronze',0,.011,-.205,.396,.024,.018,.003)
    for u in (-.107,.054):
        star=[]
        for i in range(16):
            a=tau*i/16
            r=.051 if i%2==0 else .018
            star.append((u+r*cos(a),.212+r*sin(a)))
        g.profile('Gilt',star,.015,.032)
    for u,v in ((-.288,.019),(.276,-.061),(-.089,-.262)):
        g.rod('Iron',(u,-.011,v),(u,.028,v),.022,n=7)


def grille():
    f=Frame(sw.Piece('FH_ApolloGrille',df=False))
    for j in range(-6,7):
        y=j*.232
        f.box('UmberBronze',0,y,.012,.117,.068,2.991,.009,c=.777)
        for h in (.235,1.073,2.817):
            f.drum('GreenCopper',0,y,h,.092,.114,8,smooth=False)
    for z in (.078,1.099,2.47,2.948):
        f.box('Bronze',0,0,z-.067,.176,2.984,.136,.012,c=.88)
    for sign in (-1,1):
        x=sign*.106
        f.rod('GreenCopper',(0,0,1.807),(x,0,1.807),.442,n=36)
        f.rod('Gilt',(x,0,1.807),(x*1.18,0,1.807),.366,n=28)
        for k in range(16):
            a=tau*k/16
            dy,dz=cos(a),sin(a)
            f.beam('DullGold',(x,.425*dy,1.807+.425*dz),
                   (x,.635*dy,1.807+.635*dz),.057,.087,end=.132)
        if sign>0:continue
        for j in range(7):
            y=(j-3)*.079
            f.rod('Bronze',(x*1.21,y,1.632),(x*1.21,y,1.982),.016,n=8)
    reused_plate(f)
    f.mesh.save(False)
    sw.place(f.mesh.name,GATE,static=False,style='ApolloGrille')


def kithara(p,q):
    x,y=LYRE[:2]
    t=p.sub(x,y)
    t.drum('Porphyry',0,0,-.06,1.61,.19,24,b=.024)
    t.drum('Verde',0,0,.128,1.417,.183,24,b=.017)
    t.ring('DullGold',0,0,.306,1.321,.021,32)
    t.box('MarbleCut',0,0,.298,.93,2.419,.326,.045,c=.855)
    q.drum('Collision',x,y,-.041,1.598,.189,24)
    q.box('Collision',x,y,.09,.927,2.482,4.034)
    f=Frame(sw.Piece('FH_ApolloLyre'))
    outline=[(-1.042,.635),(-1.196,1.699),(-.79,1.946),(-.486,1.729),
             (.486,1.729),(.79,1.946),(1.196,1.699),(1.042,.635)]
    for side in (-1,1):
        g=f.sub(a=90*side)
        if side==1:g.profile('Cedar',outline,0,.67,c=.724)
        g.profile('DullGold',[(u*.923,1.14+(z-1.14)*.817) for u,z in outline],-.347,.037,c=.837)
        g.profile('Verde',[(u*.871,1.14+(z-1.14)*.736) for u,z in outline],-.371,.029,c=.742)
        for j in range(3):
            g.box('Giallo',0,-.386,.798+j*.219,1.832-j*.105,.033,.043,.007)
        f.rod('Gilt',(0,side*.904,1.35),(.406,side*.904,1.35),.093,n=12)
        u=f.sub(y=side*.81)
        elbows=[(0,0,.977),(0,.193*side,1.639),(0,.419*side,2.116),
                (0,.247*side,2.677),(0,.336*side,3.466),(0,.541*side,4.02)]
        for i,(a,b) in enumerate(zip(elbows,elbows[1:])):
            u.beam('UmberBronze',a,b,.301,.31,c=.734,end=.825)
            u.rod('Gilt',(.169,a[1],a[2]),(.169,b[1],b[2]),.028,n=10)
            u.round('DullGold',a[0],a[1],a[2]-.169,.186,n=14)
        u.round('Gilt',0,.541*side,3.882,.179,n=18)
        u.rod('Bronze',(-.216,0,.744),(-.524,0,.329),.076,n=10)
    f.rod('Cedar',(0,-1.632,3.684),(0,1.632,3.684),.114,n=16)
    f.rod('GreenCopper',(.458,-.714,1.449),(.458,.714,1.449),.061,n=12)
    for i in range(7):
        v=(i-3)*.199
        f.rod('DullGold',(-.204,v,3.687),(.217,v,3.687),.054,n=9)
        f.drum('GoldBand',.181,v,3.521,.066,.31,9,b=.019)
        f.rod('Gilt',(.394,v*.67,.869),(.508,v,1.442),.014,n=6)
        f.rod('Gilt',(.508,v,1.442),(.181,v,3.687),.014,n=6)
    f.mesh.save(False)
    sw.place(f.mesh.name,LYRE,style='ApolloLyre')
    sw.lamp((x+1.214,y-.656,DEEP+2.874),'Oil',241,478,2820)


def voice(p,q,index,tag,x,y,r,h):
    # Rising note = taller support, smaller bell, more engraved bands.
    base=p.sub(x,y)
    base.drum('Blocks',0,0,-.04,.694,.135,18,b=.017)
    base.drum('Porphyry',0,0,.081,.468,.166,18,b=.022)
    base.lathe('UmberBronze',0,0,.213,[(0,.394),(.081,.391),(.19,.247),
                                      (h-.388,.19),(h-.259,.277),(h-.21,.304)],22)
    for j in range(index+1):
        base.ring('Gilt',0,0,.46+.073*j,.229,.022,24)
    base.ring('DullGold',0,0,.093,.574,.012,32)
    base.drum('GreenCopper',0,0,h-.028,.324,.049,20,b=.008)
    q.drum('Collision',x,y,-.072,.66,.18,16)
    q.drum('Collision',x,y,.09,max(.435,r),h+.286,16)
    f=Frame(sw.Piece('FH_'+tag,df=False))
    f.lathe('Bronze',0,0,h,[(.006,.204),(.052,.304),(.118,r*.825),(.217,r*.955),
                            (.313,r),(.364,r*.983),(.361,r*.914),(.284,r*.915),
                            (.188,r*.812),(.121,r*.596),(.099,.159)],44)
    f.ring('GreenCopper',0,0,h+.174,r*.919,.022,44)
    f.ring('Gilt',0,0,h+.344,r*.986,.016,44)
    for j in range(index+1):
        f.ring('DullGold',0,0,h+.218+.041*j,r*(.956+.019*j),.013,40)
    for a in (0,90,180,270):
        lip=f.sub(a=a)
        lip.rod('Gilt',(0,r-.041,h+.287),(0,r+.057,h+.287),.036,n=10)
        lip.rod('UmberBronze',(0,r+.036,h+.298),(0,r+.049,h+.081),.018,n=9)
        lip.round('DullGold',0,r+.049,h+.046,.031,n=12)
    f.mesh.save(False)
    sw.place(f.mesh.name,(x,y,DEEP),style=tag)


def torches():
    from palace_hekate import FLAMES
    fire=Frame(sw.Piece('FH_HekateFire',cast=False,df=False,nanite=False))
    fire.lathe('Flame',0.,0.,-.021,
               [(0.,.052),(.068,.116),(.195,.082),(.329,.051),(.483,.002)],12)
    for i in range(5):
        f=fire.sub(a=i*72)
        f.rod('BrandFire',(0,.021,.017),(.038,.141,.186+.043*(i%3)),.065,
              n=7,end=.061)
    fire.mesh.save(False)
    assert len(FLAMES)==len(BRAZIERS)
    for i,(point,key) in enumerate(zip(FLAMES,BRAZIERS)):
        sw.place(fire.mesh.name,point,yaw=i*109.,static=False,style=key)


def build(world):
    grille()
    torches()
    with pair('SacredCourt',DEEP) as (p,q):
        kithara(p,q)
        for i,record in enumerate(BOWLS):
            voice(p,q,i,*record)
        # A broken bronze line follows the note order around the pillar.
        for start in (103.,193.):
            p.ring('UmberBronze',23.,314.,.008,3.22,.028,26,a=start,span=64.)
            p.ring('Gilt',23.,314.,.01,3.31,.012,26,a=start,span=64.)
        for j in range(12):
            a=tau*j/12
            f=p.sub(23.,314.,.009,a*180/pi)
            for s in (-1,1):
                f.beam('Giallo',(1.622,.0,.0),(2.36,.181*s,.0),.044,.019,end=.418)
    return dict(lyre=LYRE,voices=BOWLS,torches=BRAZIERS)
