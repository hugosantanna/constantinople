"""Open templon, ciborium, lateral stations, candles and oil lamps."""
from math import cos,sin,pi,tau,sqrt
import stonework as sw
from mason import Frame

from east_nea_order import site,C,A,SPRING
from east_nea_images import icon
from east_nea_paving import paving


def _cup(p,x,y,z):
    f=p.sub(x,y,z)
    f.lathe('OilInAmber',0,0,0,[(0,.013),(.027,.048),(.097,.069),
            (.126,.077),(.135,.064)],10)
    f.ring('Gilt',0,0,.111,.072,.008,10,5,c=.837)
    f.lathe('CourtWick',0,0,.13,[(0,.011),(.025,.02),(.063,.012),(.103,.002)],7)


def _candle(p,x,y,z,h):
    p.drum('Bronze',x,y,z,.049,.042,9,c=.924,top=.058)
    p.drum('WaxIvory',x,y,z+.026,.031,h,9,c=.932)
    p.lathe('CourtWick',x,y,z+h+.023,[(0,.011),(.027,.016),(.068,.007),(.087,.002)],7)


def _polykandelon(p,q):
    # Four chains reach the four spherical pendentives of the main dome.
    h=5.525
    r=1.617
    f=p.sub(z=h)
    for z,m,d in ((0,'UmberBronze',.061),(.109,'Gilt',.027),(.253,'Bronze',.035)):
        f.ring(m,0,0,z,r,d,48,6,c=.897)
    for i in range(16):
        a=tau*i/16
        g=f.sub(a=360*i/16)
        g.rod('Bronze',(r,0,0),(r,0,.277),.023,n=5)
        g.rod('PalaceSilver',(r,0,.066),(r+.197,0,.068),.03,n=7)
        _cup(g,r+.191,0,.062)
        if i%4==2:
            u=3.535
            t=SPRING+sqrt(2.*(A*A-u*u))
            x,y=u*sqrt(2.)*cos(a),u*sqrt(2.)*sin(a)
            p.rod('UmberBronze',(r*cos(a),r*sin(a),h+.21),(x,y,t+.109),.023,n=6)
            p.drum('Gilt',x,y,t-.086,.102,.199,10,c=.711)
        if i%2==0:
            g.rod('Bronze',(r,0,-.012),(r,0,-.218),.009,n=5)
            g.round('PalaceSilver',r,0,-.224,.044,.119,n=7)
    sw.lamp(f.pt(0,0,.247),'Oil',339.,785.,2490)


def _screen(p,q):
    f=p.sub(4.78,0,.268,90)
    c=q.sub(4.78,0,.268,90)
    for s in (-1,1):
        for x in (1.071,2.193,3.292):
            g=f.sub(s*x)
            g.box('PalatineVein',0,0,0,.323,.343,.208,.012,c=.934)
            g.lathe('PalaceSilver',0,0,0,[(.196,.152),(.238,.164),(.313,.11),
                    (.996,.089),(1.072,.123),(1.195,.117),(1.26,.094),
                    (2.534,.079),(2.601,.121),(2.643,.131),(2.738,.163)],16)
            for z in (.301,1.163,2.586):
                g.drum('Gilt',0,0,z,.122,.051,12,c=.893)
            g.box('PalaceSilver',0,0,2.708,.35,.332,.124,.014,c=.922)
        # Pierced silver rails above opaque stone closure slabs.
        for x in (1.632,2.742):
            g=f.sub(s*x)
            g.box('PalatineVein',0,0,.027,.947,.131,1.007,.017,c=.935,chip=.55)
            g.box('PalaceSilver',0,.066,.072,.853,.051,.897,.012,c=.937)
            g.arch('Niello',0,.092,.524,.321,.051,.026,n=24,span=360)
            g.arch('Gilt',0,.091,.524,.268,.056,.019,n=24,span=360)
            g.box('Gilt',0,.118,.279,.067,.043,.516,.009,c=.877)
            g.box('Gilt',0,.127,.542,.397,.042,.058,.009,c=.907)
            for j in (-1,1):
                g.rod('Sapphire',(.285*j,.085,.214),(.285*j,.132,.214),.043,n=8)
                g.rod('Garnet',(.285*j,.085,.84),(.285*j,.132,.84),.043,n=8)
            g.box('PalaceSilver',0,0,1.006,.982,.182,.097,.01,c=.917)
            for k in (-.285,0.,.285):
                g.arch('PalaceSilver',k,0,1.106,.121,.092,.027,n=11)
            g.box('Gilt',0,0,1.243,1.071,.132,.053,.008,c=.856)
            icon(g,0,.198,3.197,.239,elder=x>2.)
        c.box('Collision',s*2.203,0,0,2.572,.316,1.305)
        for x in (1.071,2.193,3.292):
            c.drum('Collision',s*x,0,1.272,.126,1.486,10)
    f.box('PalaceSilver',0,0,2.792,7.03,.412,.239,.024,c=.943)
    f.box('Gilt',0,0,2.827,6.997,.445,.063,.008,c=.887)
    f.box('Enamel',0,0,3.027,6.881,.254,.386,.017,c=.843)
    f.box('Gilt',0,0,3.384,6.967,.378,.088,.017,c=.858)
    for i in range(-12,13):
        x=i*.264
        f.rod('Garnet' if i%2 else 'Sapphire',(x,.203,2.951),(x,.231,2.951),.036,n=8,end=.689)
    f.arch('PalaceSilver',0,0,2.06,.917,.267,.112,n=32,rise=.703)
    f.arch('Gilt',0,.141,2.06,.94,.051,.026,n=32,rise=.74)
    f.rod('Gilt',(0,.108,3.243),(0,.175,3.243),.204,n=16)
    f.box('Gilt',0,0,3.438,.082,.074,.704,.009,c=.932)
    f.box('Gilt',0,0,3.821,.462,.077,.086,.007,c=.911)
    c.box('Collision',0,0,2.758,7.022,.394,.686)
    c.spandrel('Collision',0,0,2.06,.927,.279,2.813,n=11,rise=.699)


def _holy_table(p,q):
    f=p.sub(7.751,0,.268)
    c=q.sub(7.751,0,.268)
    # Silver sheathing, punched dots, gilded borders and a bound book.
    f.box('Proconnesian',0,0,0,1.438,2.089,.168,.027,c=.875)
    f.box('PalaceSilver',0,0,.136,1.33,1.963,.871,.025,c=.896)
    f.box('Gilt',0,0,.962,1.448,2.094,.125,.023,c=.813)
    f.box('PalatineVein',0,0,1.077,1.469,2.111,.073,.014,c=.963)
    c.box('Collision',0,0,-.014,1.476,2.126,1.188)
    for s in (-1,1):
        for y in (-.648,0.,.648):
            f.rod('Niello',(.633*s,y,.566),(.676*s,y,.566),.269,n=16)
            f.rod('PalaceSilver',(.67*s,y,.566),(.691*s,y,.566),.247,n=16)
            f.rod('Gilt',(.687*s,y,.566),(.711*s,y,.566),.162,n=10,end=.665)
        f.box('Gilt',0,.959*s,.152,1.404,.08,.832,.011,c=.908)
        for i in range(14):
            f.round('PalaceSilver',s*.724,(i-6.5)*.139,1.029,.023,.042,n=7)
        _candle(f,.139,s*.811,1.144,.41)
    f.box('RedSilk',0,0,1.145,1.347,.709,.036,.007,c=.825)
    f.box('LeatherRed',-.116,0,1.182,.469,.355,.101,.009,c=.832)
    f.box('Gilt',-.116,0,1.273,.411,.282,.023,.006,c=.868)
    f.box('Enamel',-.116,0,1.292,.361,.232,.017,.005,c=.922)
    f.box('Gilt',-.116,0,1.307,.271,.036,.011,c=.897)
    f.box('Gilt',-.061,0,1.309,.046,.182,.011,c=.823)
    # A four-sided canopy, open below. The raised chancel stays accessible.
    for i in range(4):
        g=f.sub(a=i*90)
        d=c.sub(a=i*90)
        g.lathe('PalaceSilver',1.42,1.42,0,[(0,.199),(.157,.201),(.205,.136),
                (.271,.114),(2.704,.093),(2.771,.139),(2.979,.197)],15,c=.93)
        g.box('Gilt',1.42,1.42,2.895,.406,.406,.123,.016,c=.825)
        d.drum('Collision',1.42,1.42,0,.154,3.123,10)
        g.spandrel('PalaceSilver',0,1.42,3.,1.429,.213,3.941,n=20,c=.902,rise=.793)
        g.arch('Gilt',0,1.542,3.,1.413,.078,.076,n=22,c=.876,rise=.796)
        g.box('PalaceSilver',0,1.42,3.899,3.176,.393,.172,.02,c=.942)
        g.face('PalaceSilver',[(-1.56,1.56,4.028),(0,0,5.289),(1.56,1.56,4.028)],.852)
        g.face('GoldVault',[(-1.551,1.551,4.01),(1.551,1.551,4.01),(0,0,5.261)],.92)
        g.rod('Gilt',(1.561,1.561,4.03),(0,0,5.309),.046,n=8,c=.862)
    f.box('Gilt',0,0,5.23,.069,.064,.526,.008,c=.887)
    f.box('Gilt',0,0,5.527,.063,.344,.061,.007,c=.879)
    f.rod('PalaceSilver',(0,0,2.723),(0,0,5.265),.013,n=6)
    _cup(f,0,0,2.584)
    sw.lamp(f.pt(0,0,2.761),'Oil',168.,438.,2310)


def _station(p,q,s):
    f=p.sub(9.383,s*C,0,90)
    f.box('PalatineBlock',0,0,.041,1.33,.753,.827,.026,c=.922,chip=.731)
    f.box('GreenCopper',0,0,.773,1.402,.814,.124,.013,c=.906)
    f.slab('PalatineVein',0,0,.978,1.438,.873,.111,.017,c=.893)
    q.box('Collision',9.383,s*C,0,.88,1.429,.99)
    for i in range(5):
        _candle(f,-.423+.181*i,-.087,.977,.19+(i%3)*.073)
    f.lathe('PalaceSilver',.416,.126,.973,[(0,.124),(.057,.043),(.182,.039),
            (.304,.125),(.362,.141),(.372,.114),(.321,.087)],16,c=.882,caps=False)
    sw.lamp(f.pt(0,0,1.416),'Oil',91.,459.,2220)
    for x in (-5.33,5.33):
        g=p.sub(x,s*3.116)
        g.lathe('UmberBronze',0,0,0,[(.005,.277),(.103,.227),(.218,.082),
                (.769,.063),(.891,.141),(.943,.312),(1.013,.336)],16,c=.95)
        g.drum('Gilt',0,0,1.002,.341,.034,16,c=.75)
        for j in range(6):
            _candle(g,.231*cos(j*tau/6),.231*sin(j*tau/6),1.031,
                    .154+g.rng.random()*.246)
        q.drum('Collision',x,s*3.116,0,.333,1.254,n=10)
        sw.lamp(g.pt(0,0,1.493),'Oil',72.,354.,2260)


def build():
    with site('Chancel') as (p,q):
        paving(p,q)
        _screen(p,q)
        _holy_table(p,q)
        _polykandelon(p,q)
        for s in (-1,1):_station(p,q,s)
