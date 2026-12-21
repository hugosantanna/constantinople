"""Eight curtained bays and the Tripeton. See Docs/EastGold.md.

The two pins came from the project atlas. Axes are rotated here about
those pins so the throne and sanctuary are at their geographical east.
"""
from math import tan, pi, cos, sin, sqrt, degrees
from palace_mason import pair, shaft, frame
from east_gold_art import (
    SIDES, BOND, BLOCK, VEIN, VINE, GOLD, FIRE, DARK, RED, GREEN, WHITE,
    SILVER, OAK, HIT, fascia, crown, strip, paving, arcwall, octafoil,
    lantern, cupola, leadlight, chandelier, pendant, veining)
from east_gold_state import image, clock, keys, settle, silver, drape, throne, rose_garden

PIN=(8.,554.,-9.40)
EAST=-33.5
A=10.0
R=17.8
T=tan(pi/8)
B=3.56
H=4.86
ROOF=8.69
GATE=17.495


def gate(p,q,k):
    """Transom light and doors at the outer end of each deep barrel."""
    width=2*B
    base=4.96
    d=.61
    r=2.11 if k==4 else 1.53
    if k==0:
        # Twin exits either side of the central seat and its backdrop.
        for i in SIDES:
            f=p.sub(2.4475*i)
            b=q.sub(2.4475*i)
            arcwall(f,b,GATE,2.225,d,0,3.137,.978,base,VEIN)
            f.arch('Giallo',0,GATE,3.137,.98,d+.106,.151,c=.96,n=14)
            for u in SIDES:
                x=u*.895
                t=f.sub(x,GATE-.76,a=90)
                silver(t,0,0,.057,.942,3.06,True)
                b.box(HIT,x,GATE-.76,0,.141,1.005,3.16)
        p.box(BOND,0,GATE,0,2.67,d,base)
        q.box(HIT,0,GATE,0,2.67,d,base)
        veining(p.sub(0,R,a=180),2.67,4.4,RED,steps=1)
    else:
        opened=k in (4,5,7)
        inner_h=3.358 if k==4 else 3.018
        arcwall(p,q,GATE,width,d,0,inner_h,r,base,BOND,1.043)
        for side in SIDES:
            s=p.sub(0,GATE,a=90+side*90)
            s.arch(VEIN,0,-.311,inner_h,r,.193,.219,n=18,rise=1.043)
            s.arch(GOLD,0,-.337,inner_h,r+.219,.195,.067,n=18,rise=1.262)
            for hand in SIDES:
                s.box(VEIN,hand*(r+.098),-.344,0,.196,.166,inner_h)
                s.box('Giallo',hand*(r+.123),-.349,inner_h-.211,.35,.211,.214,.014)
            s.box(OAK,0,-.228,inner_h-.007,2*r+.004,.133,.116)
            s.profile('PalaceDiaper',[(r*cos(j*pi/14),inner_h+1.06*sin(j*pi/14))
                                     for j in range(15)],-.114,.141,.82)
            fascia(s,'PalaceBraid',0,-.202,inner_h+.127,r*1.403,.326,3)
        for h in SIDES:
            if opened:
                a=p.sub((r-.113)*h,GATE-.306-r*.49,a=90*h)
                silver(a,0,0,.043,r-.037,inner_h-.046,True)
                q.box(HIT,h*(r-.113),GATE-.312-r*.49,0,.211,r-.031,inner_h)
            else:
                silver(p,h*r*.5,GATE,.038,r-.01,inner_h-.043)
        if not opened:q.box(HIT,0,GATE,0,2*r,d,inner_h)
    for h in (-1,0,1):
        x=h*width/3
        a=p.sub(x)
        b=q.sub(x)
        arcwall(a,b,GATE,width/3,d,base,5.764,.362,ROOF,BOND)
        leadlight(a,0,GATE,base,.362,5.764-base,VEIN,d)
    for hand in SIDES:
        x=hand*(B+R*T)*.5
        w=R*T-B
        ff=p.sub(x,R,a=180)
        ff.arch('PaleBrick',0,-.046,4.41,1.22,.18,.235,c=.87,n=18)
        ff.voussoirs(BLOCK,0,-.059,4.41,1.46,.175,.201,13,accent='PaleBrick')
        ff.box('PalaceDiaper',0,-.035,.419,2.39,.099,3.99,c=.91)
        for j in SIDES:
            ff.box(VEIN,j*1.335,-.049,.316,.29,.227,4.11,.018,c=.92)
            ff.box(WHITE,j*1.335,-.083,4.233,.369,.316,.219,.014)
        ff.box(BLOCK,0,-.038,.019,w,.223,.516,.017)
        ff.box(WHITE,0,-.037,1.006,2.529,.184,.167,.014,c=.9)
        ff.box(RED,0,-.096,1.223,1.992,.058,2.898,c=.87)
        ff.box(VEIN,0,-.111,1.315,1.828,.066,2.704,c=.94)
        fascia(ff,'PalacePeacock',0,-.148,1.863,1.57,1.57,1,.95)
        ff.box('Giallo',0,-.106,4.188,2.434,.164,.133)


def bay(p,q,k):
    """Fill polygonal piers between the side vaults. A through-light at each."""
    for u in SIDES:
        wall=[(u*B,A),(u*A*T,A),(u*R*T,R),(u*B,R)]
        p.floorpoly(BOND,wall,ROOF,ROOF+.067,.93)
        q.floorpoly(HIT,wall,ROOF,ROOF+.067)
        veining(p.sub(u*B,13.97,a=-90*u),6.483,4.536,
                ('Pavonazzetto',GREEN,RED,VEIN)[k%4],steps=2)
        # Longitudinal revetment fillets pick up the springing cornice.
        p.box('Giallo',u*(B-.06),13.68,4.495,.195,7.344,.227,.018)
        p.box(WHITE,u*(B-.05),13.68,4.724,.338,7.424,.168,.014)
        # Inner octagon joints are masked by paired full-height stone shafts.
        shaft(p,q,u*3.59,9.714,.019,H-.014,.304,RED if k in (0,4) else GREEN,GOLD)
        p.box(VEIN,u*(A*T+B)*.5,A-.027,0,A*T-B,.116,H,.018)
    finish=FIRE if k in (0,4) else 'Ivory'
    p.spandrel(BOND,0,(A+R-.61)/2,H,B,R-A-.61,ROOF,24,c=.886)
    q.spandrel(HIT,0,(A+R-.61)/2,H,B,R-A-.61,ROOF,12)
    p.arch(finish,0,13.631,H,B-.034,7.26,.067,c=.96,n=24)
    p.arch(WHITE,0,9.951,H,B-.088,.32,.253,c=.96,n=28)
    p.voussoirs(GOLD,0,9.897,H,B+.163,.241,.14,23,'Giallo',c=.91)
    p.arch(GREEN,0,9.968,H,B+.315,.158,.106,c=.94,n=24)
    for y in (11.432,13.972,16.542):
        p.arch(GOLD if k%2==0 else 'Giallo',0,y,H,B-.119,.118,.127,n=22)
        p.arch('BlueSmalt',0,y+.121,H,B-.045,.12,.052,n=22)
    gate(p,q,k)
    # Roof built in two falls above the high lights.
    strip(p,'Lead',A,11.221,9.202,9.121)
    strip(p,'Lead',11.221,R+.27,9.121,8.806)
    w=R*T*2
    p.box(BLOCK,0,R-.04,ROOF-.433,w,.349,.36,.019,c=.86)
    p.box(VEIN,0,R+.063,ROOF-.133,w+.153,.427,.242,.015,c=.95)
    p.box('Lead',0,R+.195,ROOF+.086,w+.221,.168,.053)
    e=p.sub(0,R,a=180)
    fascia(e,VINE,0,-.221,ROOF-.435,w,.286)
    for i in range(-6,7):
        x=i/7
        p.beam('Lead',(x*11.218*T,11.218,9.121),
               (x*(R+.265)*T,R+.265,8.806),.05,.05,c=.88)
    for i in SIDES:
        p.beam('Lead',(i*11.218*T,11.218,9.121),
               (i*(R+.26)*T,R+.26,8.806),.122,.105,c=.96)
    q.box(HIT,0,13.81,ROOF-.03,2*B,7.6,.35)
    # The triplights give on to the barrel, even for closed rooms.
    if k!=0:
        # A narrow pavement carpet leads to each branch.
        p.box(WHITE,0,13.647,-.044,5.813,7.19,.078,c=.95)
        for u in SIDES:
            p.box(GREEN,u*2.717,13.647,.021,.204,7.168,.017)
            p.box('Giallo',u*2.497,13.647,.021,.061,7.168,.017)
        octafoil(p.sub(0,13.522),1.448,.039,(RED,GREEN),8)


def apse(p,q):
    """Curved easterly conch with a clear lateral exit on each side."""
    rad=3.404
    f=p.sub(0,13.56)
    curve=[(rad*sin(j*pi/32),rad*cos(j*pi/32)) for j in range(16,-1,-1)]
    f.lathe(FIRE,0,0,H,curve,28,caps=False,span=180,c=.98)
    f.lathe('Giallo',0,0,0,[(H,rad),(3.067,rad)],28,caps=False,span=180)
    f.lathe(RED,0,0,0,[(3.292,rad-.011),(3.087,rad-.011)],28,caps=False,span=180)
    for u in SIDES:
        f.box(VEIN,u*rad,0,0,.223,.364,H,.029)
        f.box('Giallo',u*1.139,2.277,0,.245,1.216,3.277,.018)
    p.arch('Giallo',0,13.556,H,rad-.066,.199,.221,n=24)
    f.box(VEIN,0,2.901,.018,2.324,1.552,3.246)
    f.box(RED,0,2.155,.52,2.277,.122,2.498)
    q.box(HIT,0,16.434,0,2.533,1.987,3.423)
    for j in range(1,8):
        u=f.sub(z=H,a=j*22.5-90)
        curve=[(0,(rad-.025)*cos(t*pi/22),(rad-.025)*sin(t*pi/22)) for t in range(12)]
        for a,b in zip(curve,curve[1:]):u.rod(GOLD,a,b,.032,n=5)
    # Separate lunette rather than a free-floating disk in the half-dome.
    f.profile(FIRE,[(-1.69,3.14),(1.69,3.14)]+[(1.69*cos(j*pi/20),5.06+1.69*sin(j*pi/20))
                                               for j in range(21)],1.966,.278)
    f.arch(GOLD,0,1.823,5.06,1.617,.195,.111,n=22)
    for s in SIDES:f.box(GOLD,s*1.645,1.823,3.152,.131,.195,1.911,.013)
    image(f,0,1.803,4.978,1.494)
    throne(p.sub(0,14.13),q.sub(0,14.13))
    for s in SIDES:pendant(p,s*2.168,14.242,3.616,.25,3.676,183)


def furnishing(f,b,k):
    if k==0:
        apse(f,b)
        return
    drape(f,b,10.336,6.916,4.726,'PalaceCarmine' if k%2==0 else 'RedSilk')
    pendant(f,0,12.67,4.994,.287,3.417,139)
    if k==4:return
    for s in SIDES:
        if k==7 and s<0:
            # A vesting cupboard and its hanging court tunic.
            a=f.sub(-3.062,13.54,a=90)
            a.box(OAK,0,0,0,2.437,.713,2.548,.036,c=.82)
            a.box('Bronze',0,-.051,2.462,2.522,.783,.146,.013)
            for j in SIDES:
                a.box('PalaceOak',j*.592,-.372,.176,1.112,.088,2.203,.024)
                a.box('Giallo',j*.128,-.444,1.029,.132,.066,.174,.016)
            fascia(a,'DragonSilk',0,-.427,.472,1.514,1.643,1)
            b.box(HIT,-3.01,13.54,0,.842,2.468,2.622)
        else:
            settle(f,b,s*2.924,13.467,.03,2.887,-s*90,3)
    if k==5:keys(f.sub(2.93,13.361,.665,146))
    if k==6:
        rose_garden(f.sub(B,13.432,1.086,a=-90))
    if k==1:
        # A breakfast arrangement, clear of the curtain line.
        t=f.sub(0,13.543)
        t.lathe(WHITE,0,0,.032,[(0,.504),(.077,.516),(.158,.247),
                (.579,.224),(.649,.411),(.709,.951),(.765,.967)],18)
        t.ring(RED,0,0,.791,.93,.026,24,5)
        b.drum(HIT,0,13.543,.01,.981,.801,12)
        for i in range(4):
            s=t.sub(a=i*90)
            s.lathe(SILVER,0,.532,.794,[(0,.136),(.047,.202),(.064,.197),
                    (.056,.15),(.023,.114)],12)
            s.round('Apples',.042,.492,.822,.061,.127,7)
            s.round('Apples',-.047,.552,.822,.059,.103,7)
            s.lathe(GOLD,.357,.384,.797,[(0,.081),(.027,.054),(.106,.034),
                    (.163,.103),(.219,.096),(.205,.082)],9)
    if k in (3,6):
        for s in SIDES:
            t=f.sub(s*2.792,15.77)
            t.lathe('GreenCopper',0,0,.029,[(0,.294),(.165,.276),(.291,.512),
                    (.857,.377),(1.046,.162),(1.249,.218),(1.274,.111)],14)
            b.drum(HIT,s*2.792,15.77,.009,.493,1.282,n=9)


def tripeton(f,b):
    """Main entrance, deep shade for the clepsydra beside the western doors."""
    # A triple-fronted porch, the high alabaster lights continue above it.
    z=3.292
    y=23.11
    for s in SIDES:
        for x in (2.154,6.462):
            shaft(f,b,s*x,y,.012,z,.284,'Pavonazzetto',GOLD)
        shaft(f,b,s*6.462,20.338,.012,z,.252,GREEN,GOLD)
        for k in range(2):
            p=f.sub(s*6.462,19.176+k*2.61,a=90)
            p.spandrel(BLOCK,0,0,z,1.341,.526,4.746,14,rise=1.056)
            p.voussoirs(VEIN,0,0,z,1.326,.621,.157,11,accent=RED,rise=1.048)
            b.box(HIT,s*6.462,19.176+k*2.61,z,.58,2.671,1.445)
    for k in (-1,0,1):
        x=k*4.308
        f.spandrel(BOND,x,y,z,2.154,.613,4.746,18,rise=1.194)
        f.voussoirs(VEIN,x,y,z,2.152,.667,.204,15,'PaleBrick',rise=1.192)
        f.arch(GOLD,x,y,z,2.122,.638,.053,n=18,rise=1.16)
        b.box(HIT,x,y,z,4.309,.637,1.445)
        pendant(f,x,20.249,3.761,.192,.764,83)
    f.box(VEIN,0,20.593,4.669,13.691,5.996,.211,.021,c=.94)
    f.box('Lead',0,20.622,4.856,13.905,6.061,.137,.023)
    b.box(HIT,0,20.6,4.52,13.867,6.026,.478)
    for j in range(-6,7):
        f.box(OAK,j*1.067,20.615,4.433,.193,5.592,.239,c=.736)
        f.box('Lead',j*1.067,20.615,4.976,.078,6.08,.043,c=.9)
    for j in range(-3,3):
        f.box('PalaceDiaper',(j+.5)*2.138,20.326,4.614,2.122,5.147,.063,c=.86)
    # Clock faces out into the porch. Leave the central arch and both aisles open.
    clock(f.sub(4.29,18.772,a=180),b.sub(4.29,18.772,a=180))
    settle(f,b,-4.21,18.642,.033,2.339)
    for s in SIDES:
        f.box('Giallo',2.196*s,20.793,.005,.127,5.728,.011)
        f.box(GREEN,2.083*s,20.793,.002,.086,5.728,.013)


def annex(f,b,k):
    """Short attached wings, not a detached fantasia of a palace church."""
    depth=4.285 if k in (5,7) else 4.722
    lo=R
    hi=R+depth
    z=4.489
    for u in SIDES:
        x=u*4.648
        f.box(BOND,x,(lo+hi)*.5,-.03,.676,depth,z+.05,c=.928)
        b.box(HIT,x,(lo+hi)*.5,-.03,.676,depth,z+.05)
        for h in SIDES:
            a=f.sub(x+h*.338,(lo+hi)*.5,a=h*90)
            veining(a,depth-.091,2.667,VEIN,steps=2)
        f.box(VEIN,x,hi-.116,.017,.824,.647,4.476,.016)
        f.box(WHITE,x,hi-.116,3.287,.938,.761,.205,.019)
    f.box(BLOCK,0,(lo+hi)*.5,z-.119,10.217,depth+.47,.271,.027)
    f.box('Lead',0,(lo+hi)*.5,z+.132,10.494,depth+.551,.123,.021)
    b.box(HIT,0,(lo+hi)*.5,z-.124,10.274,depth+.47,.379)
    for j in range(-5,6):
        f.box(OAK,j*.807,(lo+hi)*.5,4.186,.13,depth+.043,.196,c=.81)
        f.box('Lead',j*.807,(lo+hi)*.5,z+.245,.061,depth+.503,.047,c=.91)
    if k in (5,7):
        for s in SIDES:
            shaft(f,b,s*1.548,hi-.218,.02,2.971,.243,RED,GOLD)
            settle(f,b,3.816*s,(lo+hi)*.5,.009,2.821,90)
        for x,r in ((0,1.552),(-2.94,1.418),(2.94,1.418)):
            f.spandrel(BOND,x,hi-.217,2.986,r,.431,4.437,12,rise=1.037)
            f.voussoirs(WHITE,x,hi-.217,2.986,r,.529,.166,11,
                        'PaleBrick',rise=1.037)
        b.box(HIT,0,hi-.217,2.993,9.042,.49,1.416)
        pendant(f,0,(lo+hi)*.5,3.217,.17,1.181,94)
    else:
        # Closed private quarter. Recessed, shuttered lights are not exits.
        f.box(BOND,0,hi-.236,-.02,9.312,.472,z+.04)
        b.box(HIT,0,hi-.236,-.02,9.312,.472,z+.04)
        f.box(BLOCK,0,hi-.163,.01,9.385,.491,.668,.019)
        for k in (-1,0,1):
            g=f.sub(k*2.672,hi,a=180)
            g.box(DARK,0,-.048,1.151,1.656,.132,1.842)
            for s in SIDES:
                g.box(VEIN,.888*s,-.074,1.108,.166,.213,2.007,.013)
                g.box('PalaceOak',.383*s,-.081,1.221,.729,.147,1.726,.019,c=.814)
                for i in range(3):
                    g.box('Bronze',.387*s,-.151,1.413+i*.647,.702,.045,.061)
            for i in (1.048,3.071):
                g.box(VEIN,0,-.119,i,2.071,.384,.131,.009)
            g.arch('PaleBrick',0,-.027,3.162,.846,.186,.187,n=14,rise=.669)


def build_hall():
    with pair('Chrysotriklinos',PIN[2]) as (a,c):
        p=a.sub(*PIN[:2],a=EAST)
        q=c.sub(*PIN[:2],a=EAST)
        p.drum(VEIN,0,0,-.074,(R-.157)/cos(pi/8),.092,8,c=.93,
               smooth=False,a=22.5)
        paving(p,9.847)
        for k in range(8):
            f,b=p.sub(a=k*45-90),q.sub(a=k*45-90)
            bay(f,b,k)
        crown(p,WHITE,8,A-.211,A+.32,ROOF-.13,.257)
        crown(p,GOLD,8,A-.267,A+.04,ROOF+.093,.091)
        crown(p,VEIN,8,A-.39,A+.908,ROOF+.177,.425)
        for i in range(8):
            f=p.sub(a=i*45-90)
            fascia(f,'DaphneLaurel',0,A-.394,ROOF+.187,
                   2*(A-.391)*T,.396,5)
    with pair('ChrysotriklinosCrown',PIN[2]) as (a,c):
        p=a.sub(*PIN[:2],a=EAST)
        q=c.sub(*PIN[:2],a=EAST)
        crown(p,FIRE,16,9.353,10.664,ROOF+.573,.274)
        crown(q,HIT,16,9.353,10.664,ROOF+.514,.309)
        z=lantern(p,q,9.411,9.431,1.126,16,3.545,1.533,.914)
        cupola(p,q,z+.019,9.604,5.988,16,1.157)
        chandelier(p,6.168,19.1,2.58,18)
    with pair('ChrysotriklinosBela',PIN[2]) as (a,c):
        for k in range(8):
            f=a.sub(*PIN[:2],a=EAST-90+k*45)
            b=c.sub(*PIN[:2],a=EAST-90+k*45)
            furnishing(f,b,k)
    with pair('Tripeton',PIN[2]) as (a,c):
        for k in (2,4,5,7):
            f=a.sub(*PIN[:2],a=EAST-90+k*45)
            b=c.sub(*PIN[:2],a=EAST-90+k*45)
            if k==4:tripeton(f,b)
            else:annex(f,b,k)
