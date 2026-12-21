"""Pharos. An inferred four-column, three-apsed palace chapel.

The dimensions and masonry courses are scenic, not surveyed. The western
court is a place of transition rather than a second congregational church.
"""
from math import cos,sin,pi,tan,sqrt
from palace_mason import pair,shaft,frame
from east_gold_art import (
    SIDES, BOND, BLOCK, VEIN, VINE, GOLD, FIRE, DARK, RED, GREEN, WHITE,
    SILVER, OAK, HIT, fascia, crown, strip, tile, arcwall, octafoil,
    lantern, cupola, leadlight, chandelier, pendant, veining)
from east_gold_state import image, settle, silver
from east_gold_hall import EAST

PIN=(90.,571.,-13.5)
A=3.13
H=3.61
R=6.63
ARM=3.011
SPR=6.947
EXT=R+.31
NARTHEX=10.123
CIP='Cipollino'


def carpet(p):
    """Interlacing quincunx within a square border rather than a radial hall."""
    p.box(VEIN,0,0,-.035,12.877,12.819,.064,c=.97)
    p.box(GREEN,0,0,.021,6.59,6.59,.024)
    p.box('Giallo',0,0,.025,6.374,6.374,.023)
    p.box(DARK,0,0,.024,6.212,6.212,.026)
    p.box(WHITE,0,0,.025,6.014,6.014,.027)
    for j in range(4):
        f=p.sub(a=j*90)
        f.box('RedMarble',0,4.709,.021,4.814,2.61,.013)
        f.box(WHITE,0,4.707,.026,4.574,2.362,.013)
        for i in (-1,0,1):
            octafoil(f.sub(i*1.441,4.7),.601,.041,(DARK,GREEN,'Giallo'),8)
        for x in (-2.382,2.382):
            for i in range(4):
                a=f.sub(x,1.66-.91*i,a=45)
                for mat,s,z in ((DARK,.473,.054),('Giallo',.36,.057),(RED,.27,.059)):
                    a.box(mat,0,0,.033,s,s,z-.033)
    # Large cross-and-roundel scheme cut in green, white, porphyry and jet.
    for n in range(5):
        f=p.sub(a=90*n)
        if n!=4:f=f.sub(1.755,1.755,k=.6)
        for j,(r,mat) in enumerate(((1.712,DARK),(1.62,'Giallo'),(1.566,GREEN),
                                     (1.42,WHITE),(1.308,RED),(1.111,DARK))):
            f.drum(mat,0,0,.049/f.k,r,.013/f.k+j*.002,n=36)
        octafoil(f,1.054,.078/f.k,(RED,VEIN,GREEN,VEIN),12)
    for s in SIDES:
        p.box(GREEN,-8.411,3.317*s,.023,3.175,5.611,.014)


def apse(f,b,r,top,large):
    """Five-facet exteriors around actual curved conches."""
    d=.44 if large else .328
    rad=r*cos(pi/10)
    f.floorpoly(WHITE,[(r*cos(i*pi/18),r*sin(i*pi/18)) for i in range(19)],.035,.067)
    # Small footprint for stone reveals. The slits are actual openings.
    for j in range(-2,3):
        p=f.sub(a=j*36)
        q=b.sub(a=j*36)
        w=2*r*sin(pi/10)
        exterior=rad+d
        for s in SIDES:
            tri=[(s*w*.5,rad),(s*w*.5,exterior),(s*exterior*tan(pi/10),exterior)]
            p.floorpoly(WHITE,tri,top,top+.031)
            q.floorpoly(HIT,tri,top,top+.031)
        q.box(HIT,0,rad+d*.5,-.03,w,d,top+.03)
        sill=1.476 if large else 1.978
        if (abs(j)==1 if large else j==0):
            arch=w*.262
            p.box('Pavonazzetto',0,rad+d*.5,-.02,w,d,sill+.02)
            arcwall(p,q,rad+d*.5,w,d,sill,top-.683,arch,top,VEIN,proxy=False)
            leadlight(p,0,rad+d*.5,sill,arch,top-.683-sill,VEIN,d)
        else:
            p.box(VEIN,0,rad+d*.5,-.043,w,d,top+.043)
            if w>1:
                veining(p.sub(0,rad),w-.023,top-.126,CIP,steps=1)
        g=p.sub(0,exterior,a=180)
        g.box('Pavonazzetto',0,.023,.007,w+.125,.168,.793)
        g.box(BLOCK,0,.013,.769,w+.224,.224,.157,.012,c=.94)
        g.box(WHITE,0,.028,top-.22,w+.278,.166,.246,.016)
        g.box('Lead',0,.039,top+.019,w+.349,.249,.071,.011)
        if large:fascia(g,VINE,0,-.104,.282,w,.322,1)
    for outside in (False,True):
        radius=r+(d+.137 if outside else -.011)
        rise=(r+.31 if outside else r)
        curve=[(rise*sin(j*pi/28),radius*cos(j*pi/28)) for j in range(15)]
        f.lathe('Lead' if outside else FIRE,0,0,top,curve if outside else curve[::-1],
                20,caps=False,span=180,c=.89 if outside else 1.)
        if outside:b.lathe(HIT,0,0,top,curve,12,caps=False,span=180)
    for j in range(1,10):
        p=f.sub(z=top,a=j*18-90)
        curve=[(0,(r+d+.137)*cos(i*pi/20),(r+.31)*sin(i*pi/20)) for i in range(11)]
        for l,m in zip(curve,curve[1:]):p.beam('Lead',l,m,.047,.043,c=.95)
    if large:
        # The orans is set into a fixed backing below the conch, above the altar.
        f.box(FIRE,0,1.436,3.339,2.093,.539,1.183)
        f.profile(FIRE,[(1.055*cos(i*pi/18),4.522+1.092*sin(i*pi/18))
                      for i in range(19)],1.313,.323)
        f.arch(GOLD,0,1.124,4.523,1.031,.155,.097,n=18)
        image(f,0,1.098,4.538,.961,True)
        for hand in SIDES:
            f.box(GOLD,hand*1.067,1.112,3.322,.106,.19,1.23,.011)
        f.box(GOLD,0,1.113,3.262,2.326,.224,.141,.017)
        f.box(FIRE,0,1.857,3.311,2.29,.438,1.396)
        f.box(VEIN,0,2.071,.01,2.151,.614,2.334,.03)
        veining(f.sub(0,1.765),2.143,2.374,'Pavonazzetto',steps=1)
        b.box(HIT,0,1.952,0,2.222,.831,4.135)


def east_end(f,b):
    for x,r,w,top in ((0,2.551,6.262,H),(-4.88,1.197,3.501,3.04),(4.88,1.197,3.501,3.04)):
        p=f.sub(x)
        q=b.sub(x)
        cap=SPR if x==0 else 4.934
        arcwall(p,q,R,w,.62,.002,top,r,cap,WHITE)
        p.arch(GOLD,0,R-.345,top,r-.025,.184,.128,n=20)
        p.arch(CIP,0,R-.301,top,r+.116,.233,.121,n=20)
        apse(p.sub(0,EXT),q.sub(0,EXT),r,top,x==0)
        for s in SIDES:
            p.box(WHITE,s*(r+.037),R-.281,.007,.155,.219,top)
            p.box('Giallo',s*(r+.096),R-.288,top-.173,.334,.341,.179,.012)


def lit_arm(f,b):
    """Three windows above a continuous marble dado in each transverse arm."""
    for k in (-1,0,1):
        t=f.sub(2*k*A/3)
        s=b.sub(2*k*A/3)
        t.box(VEIN,0,R,-.04,A*2/3,.62,1.596)
        arcwall(t,s,R,2*A/3,.62,1.556,3.247,.48,SPR,WHITE)
        s.box(HIT,0,R,0,2*A/3,.62,1.61)
        leadlight(t,0,R,1.556,.48,3.247-1.556,WHITE)
        t.arch(GOLD,0,R-.362,3.247,.63,.122,.111,n=14)
        t.arch(GREEN,0,R-.353,3.247,.772,.113,.081,n=15)
        g=t.sub(0,EXT,a=180)
        g.box(BLOCK,0,-.021,.098,A*2/3,.092,.336)
        g.box(CIP,0,-.044,.43,A*2/3-.095,.088,.843)
        g.box(WHITE,0,-.026,1.196,A*2/3,.211,.181,.019)
        g.voussoirs(VEIN,0,-.044,3.247,.633,.163,.171,11,'Giallo',4)
    # A high inlaid roundel is a facing, not a modern rose window.
    for face in (f.sub(0,R-.312),f.sub(0,EXT,a=180)):
        for mat,r,y in ((CIP,.987,-.019),(WHITE,.927,-.047),(GREEN,.681,-.068),
                        ('Giallo',.506,-.082),(WHITE,.417,-.108)):
            face.profile(mat,[(r*cos(i*pi/13),5.249+r*sin(i*pi/13))
                             for i in range(26)],y,.064)
        face.profile(RED,[(0,5.638),(.281,5.248),(0,4.849),(-.281,5.248)],-.139,.041)
    veining(f.sub(0,6.317),6.114,1.47,CIP,steps=3)


def cross_arm(f,b,i):
    # Square-to-drum transition follows the springing arch. The lower four
    # corner compartments have their own vaults and can be explored.
    d=EXT-A+.275
    y=A-.275+d*.5
    f.spandrel(VEIN,0,y-.31,H,ARM,d-.62,SPR,20)
    b.spandrel(HIT,0,y-.31,H,ARM,d-.62,SPR,14)
    f.arch(FIRE,0,y-.301,H,ARM-.035,d-.599,.051,n=18)
    for z,mat,t,w in ((ARM-.131,GOLD,.124,.53),(ARM-.026,CIP,.195,.55),(ARM+.175,WHITE,.096,.603)):
        f.arch(mat,0,A,H,z,w,t,n=22)
    for t in (3.945,5.677):
        f.arch('BlueSmalt',0,t,H,ARM-.084,.184,.062,n=22)
        f.arch(GOLD,0,t+.117,H,ARM-.069,.049,.049,n=22)
    # The outer gable rises above the small lead-covered corners.
    f.profile('PaleBrick',[(-A-.06,SPR-.061),(A+.06,SPR-.061),(0,SPR+.895)],
              (A+EXT)/2,EXT-A+.12)
    for s in SIDES:
        f.profile('BurntTiles',[(s*(A+.214),SPR-.11),(0,SPR+.879),
                  (0,SPR+1.006),(s*(A+.214),SPR+.044)],(A+EXT)/2,EXT-A+.533)
        f.beam('PaleBrick',(s*(A+.237),EXT+.241,SPR-.053),
               (0,EXT+.241,SPR+.94),.18,.155,c=.957)
        for j in range(10):
            k=(j+.451)/10
            f.rod('BurntTiles',(s*(A+.21)*k,A-.214,SPR+1.003-k*.95),
                  (s*(A+.21)*k,EXT+.221,SPR+1.003-k*.95),.049,c=.94,n=5)
        b.beam(HIT,(s*(A+.21),(A+EXT)/2,SPR-.026),(0,(A+EXT)/2,SPR+.946),
               EXT-A+.441,.259)
        # Vertical margin of each arm above the capped bays.
        f.box(VEIN,s*(A-.054),y+.034,H,.142,d-.218,SPR-H-.031,c=.96)
        b.box(HIT,s*(A-.064),y+.034,H,.162,d-.216,SPR-H-.031)
    f.box(WHITE,0,EXT,SPR-.267,2*A+.227,.291,.217,.017)
    f.box(GREEN,0,EXT,SPR-.39,2*A+.101,.157,.121)
    if i==0:east_end(f,b)
    if i in (1,3):lit_arm(f,b)


def corner(p,q,u,v):
    mid=(A+R)*.5
    for i in (0,1):
        if i==0:
            t=p.sub(u*mid,v*A)
            s=q.sub(u*mid,v*A)
        else:
            t=p.sub(u*A,v*mid,a=90)
            s=q.sub(u*A,v*mid,a=90)
        t.spandrel(WHITE,0,0,H,1.75,.477,5.028,16,rise=1.243)
        t.arch(GREEN,0,0,H,1.716,.553,.14,n=14,rise=1.209)
        t.arch('Giallo',0,0,H,1.699,.544,.031,n=16,rise=1.191)
        s.box(HIT,0,0,H,3.522,.477,1.433)
    # These lower vaulted compartments read as four distinct side spaces.
    t=p.sub(u*mid,v*mid)
    s=q.sub(u*mid,v*mid)
    t.spandrel(VEIN,0,0,H,1.721,3.476,5.038,16,rise=1.222)
    t.arch(FIRE,0,0,H,1.687,3.359,.055,n=16,c=.936,rise=1.188)
    t.box('Lead',0,0,4.988,4.206,4.301,.236,.029,c=.859)
    s.box(HIT,0,0,4.714,4.167,4.235,.513)
    for j in (-1,0,1):
        t.box('Lead',j*1.051,0,5.209,.064,4.287,.046)
    f=p.sub(u*mid,v*R,a=90-90*v)
    f.box(WHITE,0,0,-.047,3.529,.62,5.061)
    q.box(HIT,u*mid,v*R,-.047,3.534,.62,5.071)
    veining(f.sub(0,-.31),3.257,3.352,'Pavonazzetto',steps=1)
    face=f.sub(0,.31,a=180)
    face.box(CIP,0,0,.114,3.431,.092,4.646,.011)
    face.box(WHITE,0,-.032,.427,3.087,.119,3.949,.018)
    face.box(VEIN,0,-.106,.626,2.759,.046,3.543)
    face.arch(GREEN,0,-.113,2.554,1.139,.104,.125,n=19)
    for hand in SIDES:
        face.box(WHITE,hand*1.201,-.111,.766,.11,.124,1.789)
    face.profile(CIP,[(0,1.106),(1.049,2.429),(0,3.443),(-1.049,2.429)],-.143,.063)
    face.profile(WHITE,[(0,1.459),(.765,2.398),(0,3.168),(-.765,2.398)],-.175,.043)
    for h in (.071,4.698):face.box(WHITE,0,-.029,h,3.709,.228,.214,.018)
    # Corner returns cover the joints where stone courses change direction.
    p.box(WHITE,u*R,v*R,.02,.788,.804,4.985,.016,c=.917)
    q.box(HIT,u*R,v*R,0,.76,.76,5.041)
    pendant(t,0,0,3.192,.137,1.662,72)


def pendentives(p,q):
    """Curved gold spandrels rise from the four shafts into a circular spring."""
    for j in range(4):
        f=p.sub(a=j*90)
        for s in SIDES:
            def pt(i,t):
                a=i*pi/48
                y=ARM*tan(a)
                z=H+sqrt(max(0.,ARM**2-y**2))
                r=(1-t)*ARM/cos(a)+t*2.638
                return (r*cos(a),s*r*sin(a),z+(SPR-.041-z)*sqrt(t))
            for i in range(12):
                for l in range(6):
                    dots=[pt(i,l/6),pt(i+1,l/6),pt(i+1,(l+1)/6),pt(i,(l+1)/6)]
                    f.face('GreenSmalt' if l==5 else FIRE,dots[::-s])
    for j in range(4):
        f=p.sub(a=j*90-90)
        a=3.255
        pts=[(a*tan((j-5)*pi/20),a) for j in (0,10)]
        pts+=[(2.684*sin(i*pi/20),2.684*cos(i*pi/20)) for i in range(5,-6,-1)]
        f.floorpoly(WHITE,pts,SPR+.194,.271)
        q.sub(a=j*90-90).floorpoly(HIT,pts,SPR+.196,.248)
    crown(p,GOLD,16,2.586,3.017,SPR-.106,.127)
    crown(p,WHITE,8,2.634,3.442,SPR+.009,.355)
    z=lantern(p,q,SPR+.349,2.736,.571,8,2.37,1.084,.36,True)
    cupola(p,q,z+.056,2.796,2.746,8,.834,True)
    image(p,0,0,z+2.592,.915,ceiling=True)
    chandelier(p,3.926,z+2.627,1.172,12,1.148)


def entrance(f,b):
    """The church and vestibule each have a large central opening."""
    for j in range(2):
        y=(R,NARTHEX)[j]
        p=f.sub(0,y)
        q=b.sub(0,y)
        high=SPR if j==0 else 4.702
        center=1.273 if j==0 else 1.607
        arcwall(p,q,0,A*2,.62,.001,2.912,center,high,WHITE,.98)
        for s in SIDES:
            v=p.sub(a=90+s*90)
            v.arch(CIP,0,-.332,2.912,center,.189,.187,n=17,rise=.987)
            v.arch(GOLD,0,-.363,2.912,center+.184,.173,.058,n=17,rise=1.172)
            for u in SIDES:
                v.box(VEIN,u*(center+.099),-.339,0,.21,.2,2.975,.016)
                v.box('Giallo',u*(center+.098),-.356,2.66,.274,.261,.217,.015)
                v.box(CIP,u*2.718,-.264,.056,.086,.206,high-.226)
                v.box(WHITE,u*2.581,-.278,.027,.135,.198,high-.194)
                v.box(WHITE,u*2.425,-.25,.032,.124,.169,high-.198)
        if j==0:
            for s in SIDES:
                x=(center-.092)*s
                silver(p.sub(x,.913,a=90*s),0,0,.051,1.267,2.846,True)
                q.box(HIT,x,.913,0,.197,1.296,2.914)
            fascia(p,VINE,0,-.327,4.742,5.023,.37)
        for s in SIDES:
            u=4.904*s
            a=p.sub(u)
            c=q.sub(u)
            if j==0:
                arcwall(a,c,0,3.551,.62,0,2.633,.872,4.98,CIP)
                a.arch(GOLD,0,0,2.633,.84,.704,.092,n=14)
            else:
                # Polished slabs at the west, fine coloured stone rules only.
                a.box(WHITE,0,0,-.035,3.559,.62,high+.035)
                c.box(HIT,0,0,-.035,3.559,.62,high+.035)
                face=a.sub(0,.311,a=180)
                face.box(CIP,0,-.02,.441,2.73,.098,3.762)
                face.box(WHITE,0,-.046,.493,2.59,.088,3.655)
                face.box('Giallo',0,-.091,.569,2.411,.048,3.497)
                face.box(VEIN,0,-.121,.61,2.34,.027,3.423)
                for z in (1.57,3.083):
                    for r,m,t in ((.742,GREEN,.136),(.7,WHITE,.151),(.491,VEIN,.169)):
                        face.profile(m,[(0,z-r),(r,z),(0,z+r),(-r,z)],-t,.033)
                veining(a.sub(0,-.311),3.43,3.569,CIP,steps=1)
        p.box(VEIN,0,.271,4.405,13.614,.29,.174,.016)
        p.box('Giallo',0,.295,4.366,13.511,.192,.05)
    mid=.5*(R+NARTHEX)
    for s in SIDES:
        t=f.sub(s*R,mid,a=-90*s)
        t.box(VEIN,0,0,-.022,4.123,.616,4.734,c=.99)
        veining(t.sub(0,-.309),3.012,3.632,'Pavonazzetto',steps=2)
        b.box(HIT,s*R,mid,-.036,.622,4.121,4.801)
        settle(f,b,s*5.896,mid,.021,2.074,90)
    for j in (-1,0,1):
        xx=4.42*j
        f.spandrel(VEIN,xx,mid,3.136,2.21,2.903,4.854,16,rise=1.45)
        f.arch(FIRE,xx,mid,3.136,2.167,2.899,.082,n=16,rise=1.412)
        pendant(f,xx,mid,3.19,.164,1.42,83)
    f.box(WHITE,0,mid,4.607,14.211,4.541,.275,.016)
    f.box('Lead',0,mid,4.858,14.32,4.678,.177,.027)
    b.box(HIT,0,mid,4.568,14.32,4.678,.484)
    for j in range(-7,8):
        f.box('Lead',j*.907,mid,5.015,.066,4.624,.05)
    # Continuous front relief, cut into narrow modules rather than a decal.
    fascia(f.sub(0,mid+2.295,a=180),VINE,0,-.024,4.612,14.018,.265)


def templon(f,b):
    """Low chancel with an open epistyle, not a later full iconostasis."""
    for s in SIDES:
        for x in (.796,1.751,2.706):
            u=x*s
            f.box(WHITE,u,0,.037,.196,.227,.987,.024)
            f.lathe(SILVER,u,0,1.003,[(0,.114),(.112,.12),(.171,.066),
                    (1.214,.061),(1.306,.124),(1.415,.149)],12,c=.96)
            f.drum(GOLD,u,0,2.21,.096,.087,10)
            f.box(GOLD,u,0,2.345,.269,.221,.118,.013)
        for x in (1.278,2.227):
            u=x*s
            f.box('Pavonazzetto',u,0,.125,.842,.112,.834,.009)
            f.profile(GOLD,[(u,.934),(u-.378,.548),(u,.172),(u+.378,.548)],-.048,.048)
            f.profile(GREEN,[(u,.838),(u-.293,.548),(u,.247),(u+.293,.548)],-.092,.05)
            f.round(GOLD,u,-.122,.422,.104,.232,9)
        f.box(VEIN,s*1.739,0,.044,2.114,.337,.161,.017)
        f.box(GOLD,s*1.748,0,.964,2.072,.268,.092,.01)
        b.box(HIT,s*1.741,0,.01,2.07,.301,2.442)
    f.box(SILVER,0,0,2.402,5.841,.318,.232,.021)
    fascia(f,'PalaceBraid',0,-.168,2.428,5.732,.164,5)
    b.box(HIT,0,0,2.38,5.825,.31,.282)
    for j in (-2,-1,1,2):
        pendant(f,j*.934,-.174,1.969,.086,.494,0)


def holy_table(f,b):
    """Covered mensa and four slender silvered shafts under a baldachin."""
    f.box(VEIN,0,0,.024,2.26,2.119,.169,.018)
    f.box(WHITE,0,0,.161,1.384,1.124,.834,.027)
    f.box(GOLD,0,0,.937,1.524,1.23,.121,.015)
    f.box('WhiteSilk',0,0,1.04,1.62,1.344,.077,.028)
    # A textile frontal and one closed volume on the mensa.
    f.box('PalaceCarmine',0,-.564,.219,1.277,.036,.713,.012)
    f.box(GOLD,0,-.585,.299,.042,.016,.519)
    f.box(GOLD,0,-.585,.592,.363,.016,.044)
    fascia(f,'PalaceBraid',0,-.592,.222,1.272,.106,2)
    f.box(SILVER,0,-.077,1.117,.452,.387,.087,.012)
    f.box(GOLD,0,-.077,1.193,.48,.401,.034,.009)
    f.box(RED,0,-.077,1.224,.366,.323,.017)
    for u in SIDES:
        f.box(GOLD,u*.562,-.588,.216,.031,.028,.718)
        f.lathe(GOLD,u*.591,-.284,1.114,[(0,.099),(.032,.108),(.079,.042),
               (.279,.029),(.316,.079),(.359,.068)],9)
        f.drum('Ivory',u*.591,-.284,1.431,.032,.162,9)
        for v in SIDES:
            f.lathe(SILVER,.934*u,.845*v,.171,[(0,.147),(.11,.157),
                (.204,.102),(.242,.076),(2.031,.079),(2.117,.109),
                (2.232,.146),(2.343,.175)],12,c=.938)
            f.drum(GOLD,u*.934,v*.845,2.297,.106,.125,12)
    for j in range(4):
        p=f.sub(a=j*90)
        w,d=(.935,.846) if j%2==0 else (.846,.935)
        p.box(SILVER,0,d,2.498,2*w+.206,.182,.147,.016)
        p.arch(GOLD,0,d,2.497,w-.184,.18,.095,n=14,rise=.257)
        p.face(GOLD,[(-w-.123,d+.084,2.616),(0,0,3.441),
                    (w+.123,d+.084,2.616)])
        p.face(SILVER,[(w+.123,d+.084,2.616),(0,0,3.441),
                    (-w-.123,d+.084,2.616)])
        p.beam(SILVER,(-w-.096,d+.104,2.587),(0,0,3.459),.052,.058)
    f.round(GOLD,0,0,3.377,.069,.155,10)
    b.box(HIT,0,0,.001,2.189,2.028,3.382)


def chest(f,b,i):
    """Closed, anonymous precious coverings. No attempt to identify contents."""
    f.box(RED,0,0,.033,1.027,.721,.818,.029)
    f.box(WHITE,0,0,.816,1.197,.851,.142,.021)
    mat=GOLD if i==-1 else SILVER
    f.box(mat,0,0,.953,.714,.428,.254,.026,c=.895)
    f.profile(mat,[(-.39,1.194),(-.316,1.334),(0,1.421),(.315,1.334),
                    (.39,1.194)],0,.438,.957)
    for side in SIDES:
        f.box('Bronze',side*.216,0,.949,.043,.434,.404)
        for j in range(3):
            f.round('Garnet' if j!=1 else 'Beryl',side*(.041+.118*j),-.226,
                    1.012,.033,.064,8)
    f.box('Bronze',0,-.245,1.093,.103,.063,.182,.016)
    f.round(GOLD,0,-.283,1.123,.036,.071,9)
    b.box(HIT,0,0,.012,1.151,.856,1.431)


def build_chapel():
    with pair('PharosChapel',PIN[2]) as (a,c):
        p=a.sub(*PIN[:2],a=EAST)
        q=c.sub(*PIN[:2],a=EAST)
        carpet(p)
        for j in range(4):
            f,b=p.sub(a=j*90-90),q.sub(a=j*90-90)
            cross_arm(f,b,j)
        for x in SIDES:
            for y in SIDES:
                shaft(p,q,x*A,y*A,.052,H-.032,.271,CIP,GOLD)
                corner(p,q,x,y)
        entrance(p.sub(a=90),q.sub(a=90))
    with pair('PharosCrown',PIN[2]) as (a,c):
        p=a.sub(*PIN[:2],a=EAST)
        q=c.sub(*PIN[:2],a=EAST)
        pendentives(p,q)
        f=p.sub(a=-90)
        b=q.sub(a=-90)
        templon(f.sub(0,3.344),b.sub(0,3.344))
        holy_table(f.sub(0,5.961),b.sub(0,5.961))
        for s in SIDES:
            chest(f.sub(4.804*s,6.337),b.sub(4.804*s,6.337),s)
