"""Hand-height fittings for the workrooms of East gardens."""
from math import pi,sin,cos
from first_hill_garden import pot
from monastery_front_work import hanging, bowl, vessel, herb
from quay_trades import bolt


def scroll(p,length=2.4,study=False):
    """Interlace sample on a timber backing with a few unfilled cells."""
    n = 53 if study else 43
    rows = 21 if study else 17
    t = length/n
    width = rows*t
    p.box('Cedar',0.,0.,-.054,length+.106,.068,width+.102,.009,.77,grain=1)
    p.box('Rubble',0.,.047,-.006,length+.012,.027,width+.015,.003,.628)
    for j in range(rows):
        for i in range(n):
            u = (i+.5)/n
            v = (j+.5)/rows-.5
            b = min(i,n-1-i,j,rows-1-j)
            if study and i+j*.23>n-3+sin(j*.643)*2.:
                continue
            if b==0:
                tile = 'RedSmalt'
            elif b==1:
                tile = 'Ochre' if (i+j)%2 else 'CreamSlip'
            elif abs(v-.219*sin(5.*pi*u))<.041:
                tile = 'Olive'
            elif any(((u-a)*2.36)**2+(v-b)**2<.0097 for a,b in
                     ((.128,-.104),(.311,.141),(.508,-.101),(.716,.123),(.875,-.128))):
                tile = 'RedSmalt' if (i+j)%4 else 'HoneyLime'
            elif abs(v+.091*sin(5.*pi*u))<.078 and abs(sin(5.*pi*u))>.489:
                tile = 'VineGreen'
            else:
                tile = 'CreamSlip' if (i+j)%8 else 'Battered'
            x,z = (i-n/2)*t,j*t
            h = t*.912
            y = .062+.002*cos(1.8*i+.9*j)
            p.face(tile,[(x,y,z),(x,y,z+h),(x+h,y,z+h),(x+h,y,z)],
                   .773+.097*cos(i+2*j))


def mat(p,w,d,n):
    """A short household runner with stepped selvedges and a frayed end."""
    dark=('Ivy','WardEastCloth','Mulberry','Indigo')[n%4]
    rows=25
    for i in range(13):
        for j in range(rows):
            u,v=abs(6-i),abs(rows//2-j)
            if u==6 or v>=11:
                color = 'Rush'
            elif u==5 or v==10:
                color = dark
            elif u==4 or v==9:
                color = 'MilkCloth'
            elif u+abs((j-2)%7-3) in (1,3):
                color = dark
            else:
                color = 'Flax'
            def point(x,y):
                return ((x/13.-.5)*w+.008*sin(y*1.21),
                        (y/rows-.5)*d+.014*cos(x*.81),.012+.003*sin(.704*y-.423*x))
            p.face(color,[point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1)],
                   .534+.058*(j%3))
    for i in range(29):
        u=(i-14)*w/29.
        p.rod('Flax',(u,d*.5-.016,.01),(u+.015,d*.5+.05+.021*cos(i*3.),.005),
              .006,c=.653,n=4)


def chest(p,q,b,n):
    p.box('WardEastTimber',0.,0.,.032,1.348,.686,.493,.017,.715,grain=1)
    p.box('Char',0.,0.,.522,1.192,.577,.02,c=.386)
    for x in (-.529,.529):
        for y in (-.277,.277):
            p.box('Cedar',x,y,0.,.124,.123,.127,.009,.622)
        q.box('Bronze',x,.341,.046,.053,.015,.456,.004,c=.51)
        for z in (.127,.441):
            q.rod('Iron',(x,.326,z),(x,.365,z),.018,n=7)
    p.box('Cedar',0.,-.297,.522,1.363,.103,.691,.012,c=.753,grain=1)
    for z in (.655,1.043):
        q.box('WardEastTimber',0.,-.241,z,1.326,.042,.057,c=.716,grain=1)
    if n%2:
        bolt(q.sub(.18,.082,.552),'Indigo',.791)
        bowl(q.sub(-.394,.033,.555))
    else:
        for j in range(4):
            herb(q.sub((j-1.5)*.265,.042,.505,a=56*j,k=.68))
    b.box('Collision',0.,0.,-.028,1.349,.669,.566)
    b.box('Collision',0.,-.289,.517,1.356,.089,.684)


def backs(p,q,b,a):
    n=a.u
    w,d=a.width,a.depth
    work = a.work in ('wool','linen','wind')
    pigment=a.service in ('pigment','tesserae','slip painting')
    g = q.sub(y=-d+.324)
    for s in (-1,1):
        x=s*(w*.5-.705)
        p.box('WardEastTimber',x,-d+.351,0.,.124,.152,2.964,.009,c=.673,grain=3)
        g.beam('Cedar',(x,.039,1.991),(x-.712*s,.039,2.778),.104,.111,c=.675)
    g.box('Cedar',0.,.038,2.622,w-.876,.136,.137,.009,c=.695,grain=1)
    # The loom itself fills the centre. Paper, drying bundles and a sample
    # board break up the light across the other continuous plaster backs.
    if pigment:
        scroll(g.sub(y=.081,z=1.499),2.184,True)
    elif not work:
        for j in range(5):
            x=(j-2)*.438
            if j%2 or n%2:
                g.rod('Iron',(x,.029,2.659),(x,.286,2.612),.015,c=.653,n=6)
                herb(g.sub(x,.269,2.618,13*j,k=.911+.071*(j%3)),hanging=True)
        if a.work!='scales':
            g.box('WardEastTimber',0.,.136,1.456,2.318,.301,.057,.006,c=.738,grain=1)
            for i in (-1.,0.,1.):
                bowl(g.sub(i*.573,.186,1.513,a=i*43.))
    x = (1 if n%3 else -1)*(w*.5-1.381)
    g.rod('Cedar',(x-.692,.183,2.534),(x+.692,.183,2.534),.024,n=8)
    hanging(g.sub(x,.18,2.559),1.211,1.278 if not work else 1.502,
            ('WardEastCloth','Ivy','Indigo','Mulberry')[a.finish%4],
            'Flax',.66*n,pattern='check' if n%2 else 'lozenge')
    x=-x
    g.box('Cedar',x,.182,1.512,1.351,.375,.065,.005,c=.734,grain=1)
    for s in (-1.,1.):
        g.beam('Cedar',(x+s*.483,.018,1.228),(x+s*.483,.273,1.526),.064,.064,c=.784)
    for i in range(3):
        vessel(g.sub(x+(i-1)*.391,.195,1.578,a=i*51.,k=.841+.065*i),
               'CreamSlip' if i==1 else 'Ware_Clay')
    x=-(w*.5-1.498)
    chest(*(f.sub(x,-1.232,a=5.) for f in (p,q,b)),n)
    if n%4!=2:
        mat(q.sub(y=-d*.464,a=n%7-3),min(2.14,w*.256),d*.478,n)
    if not pigment:
        pot(p,w*.5-1.371,-.89,.008,'herbs' if n%3 else 'rose',n*17,.904)
    # A few mundane repairs and pegs on the inside of the frame.
    for side in (-1.,1.):
        x=side*.977
        g=q.sub(x,-.364,2.063,a=180.)
        g.box('WardEastTimber',0.,.038,0.,.459,.082,.126,.009,c=.641,grain=1)
        for i in (-1,0,1):
            g.rod('Cedar',(i*.147,.046,.061),(i*.147,.171,.092),.015,n=6)


def sales(p,q,a):
    # Trades share the carpenter's counter, but keep a different sample
    # on the wider pier. Leave the whole blind and its draw rope clear.
    x=-(a.width*.5-1.081)
    if a.width>8.61:
        # A little screened storage vent above the samples. The angled leaf
        # sits entirely inside the width of the pier.
        s=q.sub(-x-.237,.013,1.429)
        s.box('Char',0.,0.,0.,.811,.046,.724,c=.265)
        s.box('Limestone',0.,.011,-.106,1.158,.302,.118,.009,c=.81)
        s.box('WardEastTimber',0.,.079,.724,1.136,.208,.119,.011,c=.74,grain=1)
        for j in range(7):
            s.rod('Cedar',((j-3)*.126,.081,.012),((j-3)*.126,.081,.732),.016,n=6)
        for j in range(3):
            s.rod('Iron',(-.396,.098,.167+.19*j),(.394,.098,.167+.19*j),.014,n=6)
        for sign in (-1.,1.):
            s.box('WardEastTimber',.439*sign,.068,.006,.083,.126,.729,.006,c=.67,grain=3)
            t=s.sub(.467*sign,.141,.012,sign*17.)
            t.box('WardEastTimber',.177*sign,0.,0.,.354,.056,.687,.006,
                  c=(126,162,149),grain=3)
            for z in (.153,.581):
                t.box('Iron',.158*sign,.028,z,.302,.021,.028,c=.601)
    if a.work in ('tally','dye'):
        scroll(q.sub(x,.049,1.331),.952)
    elif a.work in ('bread','spices'):
        q.rod('WardEastTimber',(x-.486,.217,1.948),(x+.486,.217,1.948),.033,n=7)
        for sign in (-1,1):
            q.beam('Cedar',(x+sign*.36,0.,1.81),(x+sign*.36,.217,1.954),.061,.053)
        for i in (-1,0,1):
            herb(q.sub(x+.312*i,.219,1.942,a=i*41.,k=.81),hanging=True)
    else:
        q.rod('Cedar',(x-.378,.15,2.11),(x+.378,.15,2.11),.023,n=6)
        hanging(q.sub(x,.159,2.131),.673,1.079,'WardEastCloth','Flax',a.u*.26)
