"""Service rooms and houses at the eastern palace. The trades are inventions.

The attendants have two ways around the audience chamber. A reception path
leads up through the garden. A service street reaches the bath and stores
below it without cutting through the ceremonial room.
"""
from math import cos, pi, sin, tau

from east_magnaura_craft import (
    arcade, bench, border, cistern, crossing, deck, dress, garden, grille, inlay, lantern,
    portal, ribbon, roof, roundel, support, window,
)
from east_magnaura_hall import AUDIENCE, AXIS, BATH, canopy
from palace_mason import pair

OFFICE=-10.28
MIDDLE=-12.89
COURTYARD=-14.22
LOWER=-15.54
BACK=-15.43


def writing(p,x,y,h):
    for i in range(5):
        f=p.sub(x+p.rng.uniform(-.026,.026),y+p.rng.uniform(-.019,.019),h+.011*i,p.rng.uniform(-6.,6.))
        f.slab('Vellum',0,0,.013,.48,.332,.011,c=p.rng.uniform(.824,.987))
        if i==4:
            for k in range(5):
                f.slab('BlackInk',-.012,-.116+k*.029,.015,.325-.034*(k%3),.006,.004)
            f.drum('Cinnabar',.136,.086,.013,.034,.011,9)
    p.lathe('Blackware',x+.439,y-.074,h,[(0,.063),(.102,.047),(.113,.026)],12)
    p.rod('Cedar',(x+.437,y-.071,h+.101),(x+.519,y+.005,h+.367),.009,n=6)
    p.rod('WhiteSilk',(x+.471,y-.037,h+.219),(x+.523,y+.011,h+.418),.027,n=7,end=.004)


def table(p,q,x,y,a,task='records'):
    t,b=p.sub(x,y,0,a),q.sub(x,y,0,a)
    t.slab('PalaceOak',0,0,.917,2.392,.982,.092,.016,grain=1)
    b.box('Collision',0,0,.003,2.393,.992,.922)
    for side in (-1,1):
        for k in (-1,1):
            t.box('Cedar',side*.933,k*.326,.031,.112,.134,.819,.013,grain=3)
        t.box('Wood',side*.933,0,.013,.237,.911,.124,.015)
        t.box('Cedar',0,side*.331,.666,2.103,.091,.177,.014,grain=1)
    t.box('PalaceOak',0,0,.218,1.946,.107,.107)
    if task=='records':
        writing(t,-.421,.051,.92)
        for i in range(5):
            u=.279+.152*i
            t.rod('Vellum',(u,-.276,.985),(u,.302,.985),.061,c=.945,n=10)
            t.rod('RedCord',(u,.062,.985),(u,.094,.985),.066,n=10)
    elif task=='linen':
        for i in range(6):
            f=t.sub(-.501,.03,.918+i*.083,t.rng.uniform(-2.,2.))
            f.box('HearthLinen'+str(i%5),0,0,0,.891,.629,.095,.029,c=.913)
        for i in range(3):
            t.rod(('Cream','Saffron','EarthGreen')[i],(.151,.16,i*.185+1.),(.987,.16,i*.185+1.),.096,n=12)
    elif task=='wax':
        for i in range(7):
            t.box('Beeswax',-.793+(i%3)*.26,-.151+(i//3)*.165,.919,.231,.141,.098,.015,c=.839)
        t.instance('Bowl',.364,.106,.919,18,k=1.37,limit=26)
        t.instance('Flask',.824,-.196,.919,43,k=1.18,limit=26)
        t.rod('Bronze',(.633,.213,.933),(1.041,.168,.938),.021,n=8)
    else:
        for i,key in enumerate(('Pitcher','Bowl','ReedGrapes','Jug')):
            t.instance(key,-.924+i*.578,.117*(-1)**i,.921,i*49.,k=1.159,limit=33)


def cabinet(p,q,x,y,a,task='records'):
    t,b=p.sub(x,y,0,a),q.sub(x,y,0,a)
    t.box('Wood',0,-.278,.054,2.117,.086,2.323,c=.706)
    for s in (-1,1):
        t.box('Cedar',s*1.039,0,-.013,.103,.633,2.475,.012,grain=3)
    b.box('Collision',0,0,0,2.151,.623,2.422)
    for i in range(5):
        z=.217+i*.541
        t.slab('PalaceOak',0,0,z,2.177,.654,.067,.008)
        if i==4:continue
        if task=='records':
            for j in range(5+i%3):
                u=-.868+j*.262
                for k in range(1+int(t.rng.random()*2.)):
                    t.rod('Vellum',(u,-.166,z+.086+k*.173),(u,.291,z+.086+k*.173),
                          .086,c=t.rng.uniform(.691,.924),n=8)
                    t.rod('Garnet',(u,.059,z+.086+k*.173),(u,.101,z+.086+k*.173),.089,n=8)
        elif task=='linen':
            for j in (-1,1):
                for k in range(2+i%2):
                    t.box('HearthLinen'+str((k+i)%5),j*.461,0,z+.12*k,.721,.482,.13,.025,c=.806)
        else:
            for j in range(4):
                t.instance(('Jug','Pitcher','Flask','Bowl')[(j+i)%4],
                           -.781+j*.486,-.02,z+.003,j*53.,k=1.157,limit=24)


def coffer(p,q,x,y,yaw=0):
    t,b=p.sub(x,y,0,yaw),q.sub(x,y,0,yaw)
    t.box('Wood',0,0,.058,1.284,.729,.628,.021,grain=1)
    t.slab('Cedar',0,0,.787,1.378,.793,.141,.02,grain=1)
    for s in (-1,1):
        t.box('DullIron',s*.442,0,.013,.076,.761,.788,.011)
        t.box('PalaceOak',s*.44,0,-.013,.223,.591,.131)
        t.box('Bronze',s*.441,.391,.467,.047,.022,.112)
    t.box('DullGold',0,.382,.439,.172,.058,.258,.021)
    b.box('Collision',0,0,0,1.343,.789,.796)


def waiting_rooms(p,q):
    # Changing chamber and a daybed. The two doors from the hall stay usable.
    table(p,q,193.277,189.967,0)
    cabinet(p,q,188.414,192.24,180)
    coffer(p,q,201.948,188.636,-90)
    for x in (179.6,198.704):
        p.instance('HerbPot0',x,185.216,.005,int(x),limit=46)
    t,b=p.sub(201.252,216.899,0,90),q.sub(201.252,216.899,0,90)
    t.box('Cedar',0,0,.097,2.641,2.166,.531,.04,grain=1)
    t.box('HearthLinen1',0,0,.593,2.614,2.12,.238,.096)
    t.box('Samite2',0,.309,.801,2.639,1.462,.154,.051)
    for s in (-1,1):
        t.box('WhiteSilk',s*.628,-.594,.822,1.028,.447,.213,.102)
        for end in (-1,1):
            t.drum('PalaceOak',1.392*s,1.144*end,.003,.061,2.623,10)
        t.box('PalaceOak',1.389*s,0,2.593,.122,2.366,.113,.011)
    canopy(t,0,-1.129,.264,2.906,2.291,'Samite1')
    b.box('Collision',0,0,0,2.872,2.403,.955)
    cabinet(p,q,190.092,213.349,0,'linen')
    coffer(p,q,192.513,213.514,0)
    table(p,q,184.029,218.06,180,'linen')
    for x in (175.182,194.342):
        p.instance('HerbPot1',x,218.427,.007,97,limit=46)


def bath_screens(t,b):
    """Marble dado under a central shell, with a pair of peacock reliefs."""
    for j in (-1,0,1):
        f=t.sub(194.421,AXIS+j*8.63,0.,-90.)
        r=b.sub(194.421,AXIS+j*8.63,0.,-90.)
        f.box('Cipollino',0,.061,.081,8.17,.129,1.133,.011,c=.803,offset=True)
        f.slab('Verde',0,.111,1.261,8.264,.281,.136,.021)
        f.box('Giallo',0,.132,.269,8.106,.027,.049)
        for i in (-1,0,1):
            u=i*2.487
            height=1.376+(0.326 if not i else 0.)
            f.box('Verde',u,.028,1.341,2.312,.103,height,c=.739)
            f.box('Pavonazzetto' if i else 'Porphyry',u,.097,1.419,2.116,.069,
                  height-.139,.018,offset=True)
            f.arch('Giallo',u,.028,1.34+height,1.07,.156,.099,n=15,rise=.521)
            if i:
                f.box('Giallo',u,.139,1.544,1.816,.027,.98)
                f.box('Cipollino',u,.161,1.586,1.714,.032,.899,offset=True)
            else:
                roundel(f,0,.152,2.219,.741,'PalacePeacock' if j else 'DaphneRosette')
            for s in (-1,1):
                f.box('PalatineVein',u+s*1.177,.139,.045,.164,.247,2.725,.016)
                f.box('Giallo',u+s*1.177,.141,2.659,.225,.267,.147,.015)
        ribbon(f,-4.,4.,.041,3.556,.293)
        r.box('Collision',0,.099,0.,8.135,.221,2.866)


def shade(f,w,cloth):
    """A slightly drooping awning stretched over timber braces."""
    d=1.816
    l=w*.406
    t=f.sub(w*.233,.034,3.419)
    for s in (-1,1):
        x=s*l*.458
        t.rod('Cedar',(x,-.12,0.),(x,d,-.55),.044,n=8)
        t.rod('Wood',(x,-.08,-.861),(x,d*.862,-.473),.039,n=8)
        t.box('DullIron',x,.116,-.99,.104,.214,.297,.009)
    t.rod('PalaceOak',(-l*.532,d,-.551),(l*.532,d,-.551),.053,n=9)
    # Two faces let the fabric read from both the street and the roof walk.
    for i in range(7):
        x0,x1=l*(i/7-.5),l*((i+1)/7-.5)
        m='Flax' if i in (1,5) else cloth
        def vertex(x,v):
            return (x,v*d,.067-.553*v-.113*sin(v*pi)-.05*cos(x/l*pi))
        for k in range(5):
            a,c=k/5,(k+1)/5
            pts=[vertex(x0,a),vertex(x1,a),vertex(x1,c),vertex(x0,c)]
            t.face(m,pts,.881)
            t.face(m,pts[::-1],.722)
        left,right=vertex(x0,1.),vertex(x1,1.)
        q=[left,right,(x1,d+.038,-.793),(x0,d+.038,-.793)]
        t.face(m,q,.929)
        t.face(m,q[::-1],.738)
        t.rod('DullGold',q[2],q[3],.011,n=5)


def handcart(p,q,x,y,z,yaw):
    """Two spoked wheels carry a low sack tray. Shafts point along the wall."""
    t,b=p.sub(x,y,z,yaw),q.sub(x,y,z,yaw)
    t.rod('Wood',(-.48,-.731,.43),(-.48,.731,.43),.075,n=8)
    for s in (-1,1):
        t.box('Cedar',.734,s*.371,.484,3.321,.087,.097,.012,grain=1,c=.812)
        t.box('Wood',.791,s*.418,.006,.093,.096,.517)
        t.box('PalaceOak',0,s*.531,.638,2.021,.094,.297,.012)
        t.box('Cedar',s*.927,0,.621,.095,1.132,.247,grain=2)
        t.box('Iron',s*.85,0,.601,.049,1.166,.173)
        for i in range(16):
            a,c=i*tau/16,(i+1)*tau/16
            def edge(v):return (-.48+.417*cos(v),.688*s,.432+.417*sin(v))
            t.rod('DullIron',edge(a),edge(c),.026,n=6)
            if i%2==0:
                t.rod('Wood',(-.48,.688*s,.432),edge(a),.028,n=6)
    t.slab('Cedar',0,0,.643,1.968,1.113,.091,grain=1)
    for i,prop in enumerate(('ReedFruit','ReedGrain','ReedBasket')):
        t.instance(prop,-.542+.54*i,0,.647,i*67.,limit=32)
    b.box('Collision',0,0,.004,2.024,1.376,.928)
    b.box('Collision',1.68,0,.416,1.42,.823,.188)


def line(p,x,y0,y1,z):
    """Sagged wash line between real upper-floor brackets."""
    t=p.sub(x,y0,z)
    length=y1-y0
    def anchor(u):return (0.,length*u,5.392-.571*sin(pi*u))
    for i in range(16):
        t.rod('Rope',anchor(i/16),anchor((i+1)/16),.015,n=6)
    for u in (0.,1.):
        t.rod('Wood',(-.317,length*u,5.078),(.084,length*u,5.48),.049,n=7)
    for j,u in enumerate((.134,.246,.36,.668,.782)):
        m='HearthLinen'+str(j%5)
        w=.855 if j==2 else .694
        h=1.336 if j in (0,2) else .845
        y=length*u
        for i in range(8):
            def at(v,low):
                yy=y+w*(v-.5)
                return (.036*sin(v*4*pi)+low*.184,yy,anchor(yy/length)[2]+.013-low*(h+.035*cos(v*pi)))
            pts=[at(i/8,0),at((i+1)/8,0),at((i+1)/8,1),at(i/8,1)]
            t.face(m,pts,.887)
            t.face(m,pts[::-1],.842)
        for s in (-1,1):
            yy=y+s*w*.413
            t.box('Wood',0,yy,anchor(yy/length)[2]-.074,.058,.038,.12)


def bath(p,q):
    """Cross-lit lower wash rooms supported directly beneath the hall floor."""
    deck(p,q,194.,212.,190.,216.,BATH,'DaphneHex')
    t,b=p.sub(z=BATH),q.sub(z=BATH)
    for y in (198.433,207.167):
        xx=[194.158,198.51,202.862,207.214,211.566]
        arcade(t.sub(y=y),b.sub(y=y),xx,2.437,.245,.424,1.027,.671,'Verde')
    for y in (194.21,AXIS,211.51):
        # Transverse masonry ribs rise into the floor structure above.
        for x in (195.12,199.258,203.42,207.54,210.954):
            f=t.sub(x,y,0,90)
            f.arch('ArchBrick',0,0,2.958,4.135,.338,.242,n=21,rise=.982)
        t.box('PalatineBlock',194.2,y,0,.462,8.643,4.436,c=.774)
        b.box('Collision',194.2,y,0,.462,8.643,4.447)
        lantern(t,204.118,y,4.294,1.169,.784,'Flask',216)
        lantern(t,196.41,y,4.315,1.151,.854,'Hood',257)
    bath_screens(t,b)
    t.slab('PalatineBond',203.,203.,4.353,17.9,25.982,.162,c=.756)
    b.slab('Collision',203.,203.,4.351,18.,26.,.172)
    for y,d in ((190.146,1),(215.854,-1)):
        t.box('PalatineBond',203.,y,0,18.,.38,4.4)
        t.box('Cipollino',203.,y+d*.208,.124,17.93,.151,1.411,c=.754)
        b.box('Collision',203.,y,0,18.,.459,4.4)
        for x in (197.284,201.468,205.63,209.69):
            bench(t,b,x,y+d*.673,w=2.954)
    for s in (-1,1):
        y=AXIS+s*8.673
        t.slab('PalatineVein',200.666,y,.273,6.143,3.264,.312,.023)
        t.slab('GroveRainPool',200.666,y,.561,5.632,2.656,.305)
        for sign in (-1,1):
            t.box('Verde',200.666,y+sign*1.392,.227,5.861,.278,.397,.023)
            t.box('Verde',200.666+sign*2.826,y,.227,.272,2.912,.397,.023)
        b.box('Collision',200.666,y,0,6.094,3.242,.641)
        cabinet(t,b,208.369,y+s*2.538,180 if s>0 else 0,'linen')
        table(t,b,206.45,y,0,'linen' if s==1 else 'wash')
        t.instance('Hydria',198.807,y+s*2.141,.002,0,k=1.52,limit=43)
    # Window sills clear both the exterior plinth and the tubs.
    for j in range(6):
        y=190.+(j+.5)*26/6
        if j in (2,3):continue
        pose=(211.637,y,0,-90.)
        window(t.sub(*pose),b.sub(*pose),26/6,4.367,1.399,1.834,1.877,.64)
    portal(t.sub(211.637,203.,0,-90.),b.sub(211.637,203.,0,-90.),26/3,4.367,
           2.695,3.389,.64,'PalatineBond',.985)
    inlay(t,201.758,AXIS,2.362)
    cistern(t,b,196.58,AXIS,1.24)
    crossing(p,q,(212.,AXIS,BATH),(215.,AXIS,COURTYARD),4.056,7)


def upper_storey(p,q,w,d,z,task,wash):
    """Timber front carried on braces. The floor over public rooms is sealed."""
    t=p.sub(z=z)
    t.slab('Cedar',0,-d*.5+.151,0,w+.221,d+.597,.254,.017,grain=1)
    t.box(wash,0,-d*.5,-.012,w-.13,d-.08,2.826,c=.783,offset=True)
    t.box('PalaceOak',0,.017,.092,w+.13,.205,.175,c=.748)
    for s in (-1,1):
        t.box('PalaceOak',s*(w*.5-.118),-.009,0,.198,.211,2.761,grain=3)
        for i in range(2):
            t.box('Shutter',s*(w*.5-.035),-d*(.31+.388*i),.791,.151,1.287,1.315,c=.756)
        t.box('Wood',s*(w*.5-.118),-d*.5,.524,.169,d,.198,c=.782)
    for i in range(5):
        x=w*(i-2)/5
        t.beam('Wood',(x,-.05,-.87),(x,.441,-.124),.171,.158,c=.764)
        t.box('Wood',x,.033,0,.094,.145,2.773,c=.731)
        if i%2==0:
            t.box('Blackware',x,.081,.726,1.152,.117,1.335,c=.52)
            grille(t,x,.197,.748,1.046,1.261,5)
            t.box('PalatineVein',x,.112,.613,1.37,.378,.139,.019,c=.82)
    if task=='linen':
        for j in range(3):
            t.box('HearthLinen'+str(j),j*.64-.613,.511,-.763,.621,.044,.71,c=.917)
    q.box('Collision',0,-d*.5+.097,z-.24,w+.152,d+.419,3.054)


def office(p,q,x,y,z,a,w,d,number):
    """Ground-floor porticoes, stocked workrooms and shuttered service lofts."""
    f,b=p.sub(x,y,z,a),q.sub(x,y,z,a)
    task=('records','linen','wax','wash')[number%4]
    wash=('BuffWash','ShellWash','PinkWash','ShopPlaster','PaleBrick','AshWash')[number%6]
    high=number%3!=1
    h=3.97+(.251 if number%4==0 else 0.)
    storey=h+(2.801 if high else 0.)
    # Stagger rear walls and alternate door sides. A clear axis reaches each desk.
    for s in (-1,1):
        t,r=f.sub(s*.5*(w-.296),-d*.5,0,90),b.sub(s*.5*(w-.296),-d*.5,0,90)
        window(t,r,d,h,1.637,1.049,1.11,.335,'PalatineBond',False)
    f.box('PalatineBond',0,-d+.131,-.081,w,.391,h+.081,c=.828)
    b.box('Collision',0,-d+.131,-.121,w,.402,h+.127)
    if number%4 in (0,3):
        t,r=f.sub(y=-1.743),b.sub(y=-1.743)
        portal(t,r,w,h,2.334,2.334,.422,wash,.754)
        arcade(f,b,[-w*.452,0.,w*.452],2.513,.202,.379,.764,h-3.277,'Pavonazzetto')
        # Arrange a side passage between the middle arcade support and each pier.
    else:
        for i in (-1,0,1):
            t,r=f.sub(i*w/3),b.sub(i*w/3)
            if not i:
                portal(t,r,w/3,h,2.396,min(2.229,w/3-.491),.368,wash,.617)
            else:
                window(t,r,w/3,h,1.072,1.49,min(1.326,w/3-.454),.358,wash)
                dress(t,0,.184,.041,w/3-.016,.671,2,.814,.052,key=str(number))
            if abs(i)==1:
                f.box('Cedar',i*(w*.5-.159),.067,.157,.221,.337,h-.132,.01,c=.759)
    if high:
        upper_storey(f,b,w,d,h,task,wash)
    roof(f,b,0,-d*.5,w,d,storey,('RoofClay','Tiles','BurntTiles','RoseTiles')[number%4],
         .337+.05*(number%4),.322)
    if number%3==1:
        f.box('PalatineBond',w*.353,-d*.64,h-.161,.827,.89,2.131,c=.789)
        f.box('PalatineBlock',w*.353,-d*.64,h+1.806,.968,1.005,.149,.017)
    if number in (1,2,4,5,6,9,10,13,17,21,23,26):
        shade(f,w,('PalaceCarmine','EarthGreen','HearthLinen4','Saffron')[number%4])
    cabinet(f,b,-w*.211,-d+.679,0,task)
    coffer(f,b,w*.249,-d+.846,0)
    table(f,b,0,-d+2.04,0,task)
    bench(f,b,w*.5-.792,-d*.537,90,1.491)
    f.instance('HerbPot'+str(number%3),-w*.5+.688,.383,.004,number*27,limit=41)
    lantern(f,w*.15,-d*.409,h-.259,.677,.848,'Flask',139,647)
    # A bronze ring with a pierced plate marks the trades by material.
    sign=f.sub(-w*.257,.517,2.984)
    sign.rod('Iron',(0,-.594,.362),(0,.262,.362),.035,n=8)
    sign.rod('DullIron',(0,.121,.362),(0,.121,.139),.017,n=6)
    sign.box('PalaceOak',0,.133,0,.573,.097,.429,.032)
    roundel(sign,0,.19,.211,.173,('PalaceEagle','PalacePeacock','DaphneRosette','DaphneSpiral')[number%4],14)


def block(p,q):
    # The apse-side steps open into the breviary office street.
    deck(p,q,144.,193.,232.4,257.06,OFFICE,'Setts')
    crossing(p,q,(170.93,225.,AUDIENCE),(170.93,232.4,OFFICE),3.86,13,True)
    crossing(p,q,(106.,246.,-8.47),(144.,246.,OFFICE),6.641,mat='Setts')
    # Service porticoes sit either side of a deliberately wide delivery street.
    for args in (
        (150.,241.292,0,10.638,7.596,0),(162.226,241.852,0,10.519,7.684,1),
        (178.132,241.344,0,8.464,7.786,2),(188.143,240.94,0,8.487,7.518,3),
        (150.447,250.146,180,11.318,6.187,7),(162.397,250.69,180,9.517,5.827,5),
        (173.751,250.18,180,9.828,6.177,6),(188.347,250.546,180,8.414,5.928,4)):
        x,y,a,w,d,n=args
        office(p,q,x,y,OFFICE,a,w,d,n)
    line(p,176.35,241.21,250.272,OFFICE)
    handcart(p,q,153.29,242.754,OFFICE,-.7)
    handcart(p,q,177.41,249.071,OFFICE,183.)
    for x in (145.66,166.063,174.661,191.228):
        p.instance('OpenCrate',x,242.536,OFFICE+.004,18*x,limit=42.)
    for i,(x,y) in enumerate(((148.341,249.191),(155.23,249.224),(185.912,242.556),
                               (166.716,249.73),(191.279,249.489))):
        t=p.sub(x,y,OFFICE,-5+3*i)
        for j,prop in enumerate(('ReedBasket','Hydria','Jar')):
            t.instance(prop,(j-1)*.597,(-1)**j*.102,.009,42*i+j*13,k=1.188,limit=33)
    for side in (-1,1):
        p.slab('PalatineBlock',168.502,246.+side*2.331,OFFICE+.012,48.93,.249,.083,c=.847)
        p.slab('Road',167.786,246.+side*.811,OFFICE+.008,46.687,.233,.058,c=.772)
    for x in (145.714,171.382,189.214):
        inlay(p,x,246.,.725,OFFICE+.019,n=8)
    border(p,q,(144.172,232.635),(168.716,232.635),OFFICE)
    border(p,q,(173.301,232.635),(192.8,232.635),OFFICE)
    border(p,q,(192.812,232.73),(192.812,242.309),OFFICE)
    border(p,q,(192.812,249.535),(192.812,275.426),OFFICE)
    border(p,q,(144.181,256.862),(165.783,256.862),OFFICE)
    # An inner, quieter linen court and a well communicate with the galleries.
    deck(p,q,166.,193.,257.06,275.8,OFFICE,'PaleFlags')
    office(p,q,173.763,265.503,OFFICE,-90,13.957,7.001,9)
    garden(p,q,188.458,261.628,1.889,'Fig',OFFICE,.816,4)
    garden(p,q,188.458,271.346,1.822,'GroveCypressLean',OFFICE,.751,3)
    cistern(p.sub(z=OFFICE),q.sub(z=OFFICE),177.352,265.618,1.333)
    bench(p.sub(z=OFFICE),q.sub(z=OFFICE),187.217,266.336,90.,3.369)
    border(p,q,(166.226,257.27),(166.226,275.553),OFFICE)
    border(p,q,(166.22,275.553),(177.163,275.553),OFFICE)
    border(p,q,(184.543,275.553),(192.803,275.553),OFFICE)
    crossing(p,q,(193.,246.,OFFICE),(201.,246.,MIDDLE),6.746,16,True)
    deck(p,q,201.,211.2,230.,281.,MIDDLE,'PaleFlags')
    office(p,q,206.241,240.951,MIDDLE,0.,8.947,9.271,11)
    office(p,q,206.968,250.512,MIDDLE,180,7.34,8.299,12)
    office(p,q,206.269,270.233,MIDDLE,180,8.891,9.11,13)
    garden(p,q,204.517,265.168,1.394,'GroveCypressHigh',MIDDLE,.684,1)
    garden(p,q,208.315,265.168,1.407,'GroveCypressFork',MIDDLE,.67,1)
    bench(p.sub(z=MIDDLE),q.sub(z=MIDDLE),204.319,261.394,w=2.829)
    for x in (201.21,211.):
        border(p,q,(x,230.22),(x,242.372),MIDDLE)
        border(p,q,(x,249.693),(x,280.722),MIDDLE)
    border(p,q,(201.23,280.731),(210.965,280.731),MIDDLE)
    crossing(p,q,(211.2,246.,MIDDLE),(217.7,246.,LOWER),6.367,16,True)


def service(p,q):
    # Outside the bath the stair occupies its own slot in the landing.
    crossing(p,q,(217.5,161.,-14.73),(217.5,169.,COURTYARD),4.45,mat='Setts')
    for y0,y1 in ((169.,200.772),(204.828,235.)):
        deck(p,q,212.,222.,y0,y1,COURTYARD,'PaleFlags')
    deck(p,q,215.,222.,200.772,204.828,COURTYARD,'PaleFlags')
    crossing(p,q,(222.,AXIS,COURTYARD),(225.6,AXIS,BACK),5.776,8)
    deck(p,q,225.6,235.37,172.,232.,BACK,'RegiaPaving')
    office(p,q,230.50,187.4,BACK,0.,7.677,13.,10)
    office(p,q,230.50,215.771,BACK,180.,7.632,14.2,15)
    for x,y,k in ((230.392,194.34,1),(232.551,208.684,6),(213.894,173.487,4),(213.816,230.783,3)):
        garden(p,q,x,y,1.338,'GroveCypressFork' if k%2 else 'Fig',COURTYARD if x<222. else BACK,.721,k)
    cistern(p.sub(z=BACK),q.sub(z=BACK),231.004,AXIS,1.216)
    for x,z in ((221.789,COURTYARD),(225.819,BACK)):
        border(p,q,(x,172.231),(x,199.527),z)
        border(p,q,(x,206.073),(x,231.814),z)
    border(p,q,(235.146,172.233),(235.146,231.813),BACK)
    border(p,q,(225.867,172.238),(235.047,172.238),BACK)
    border(p,q,(225.867,231.783),(235.047,231.783),BACK)
    crossing(p,q,(219.807,235.,COURTYARD),(219.807,241.,LOWER),4.08,8,True)
    deck(p,q,217.7,234.737,241.,307.,LOWER,'Setts')
    for i,(y,w) in enumerate(((249.53,13.88),(263.94,12.15),(278.583,13.926),(295.28,14.412))):
        office(p,q,225.741+i*.167,y,LOWER,90,w,7.817,16+i)
    for y in (253.595,264.282,270.446,288.916,300.437):
        p.instance('ReedFruit',224.318,y,LOWER+.012,y,limit=45)
        p.instance('OpenCrate',224.335,y-.628,LOWER+.002,19.,limit=49)
    for y in (269.,304.):
        garden(p,q,220.087,y,1.38,'Fig',LOWER,.787,2)
    border(p,q,(234.534,241.241),(234.534,306.691),LOWER)
    border(p,q,(217.931,249.458),(217.931,306.819),LOWER)
    for x in (220.683,223.638):
        p.slab('PalatineBlock',x,278.166,LOWER+.004,.237,56.571,.084,c=.765)


def build():
    with pair('MagnauraCouches',AUDIENCE) as (p,q):
        waiting_rooms(p,q)
    with pair('MagnauraBath') as (p,q):
        bath(p,q)
    with pair('EastSecretariat') as (p,q):
        block(p,q)
    with pair('EastService') as (p,q):
        service(p,q)
