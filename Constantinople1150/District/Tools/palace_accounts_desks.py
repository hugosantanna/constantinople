"""Furnishings at the Tribunal. Invented working arrangements for play.

All dimensions are in metres. Positive Y faces the visitor. The clerk has
0.64 m to the worktop and the proposed customer 0.73 m. Keep the scale and
the writing tools on the worktop side of the service line.
"""
from math import cos, sin, pi, exp, tau

import stonework as sw


def curtain(p, side, cloth):
    """Make a tied-back patterned panel with a weighted vermilion hem."""
    f=p.sub(side*1.22,.11,3.09)
    def knot(u,v):
        tie=exp(-((v-.64)/.195)**2)
        width=.66-.53*tie
        phase=6.*pi*u+.48*v
        return ((u-.5)*width+side*.17*tie,
                .045*sin(phase)*(1.-.56*tie)+.08*v*v,
                -1.854*v+.027*v*cos(phase)-.044*v*u)
    f.rod('Bronze',(-.405,.012,.061),(.405,.012,.061),.021,n=7)
    for x in (-.349,.349):
        f.rod('Bronze',(x,.012,.06),(x,-.211,.08),.022,n=6)
    for i in range(4):
        x,y,z=knot(i/3.,0.)
        f.rod('Saffron',(x,y,z),(x,.012,.061),.017,n=5)
    rows=(0.,.052,.18,.32,.46,.55,.61,.65,.71,.79,.89,.934,.954,.988,1.)
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        for i in range(18):
            s,t=i/18.,(i+1)/18.
            points=((s,a),(t,a),(t,b),(s,b))
            m='Saffron' if i in (0,17) or j in (0,11,13) else 'Cinnabar' if j==12 else cloth
            f.face(m,[knot(u,v) for u,v in points],uv=[(u,v*2.8) for u,v in points])
    x,y,z=knot(.5,.642)
    f.box('Saffron',x,y,z-.05,.186,.121,.082,.012)
    f.rod('Saffron',(x,y+.04,z),(x-.046*side,y+.126,z-.218),.013,n=5)
    f.drum('Saffron',x-.046*side,y+.126,z-.324,.04,.118,8,top=.018)


def register(p):
    """Open vellum, rubricated tally marks, inkwell and reed pens."""
    p.box('LeatherRed',0,0,0,.418,.349,.045,.009)
    for side in (-1,1):
        q=p.sub(.101*side)
        q.box('Vellum',0,0,.045,.197,.331,.034,.007)
        for row in range(13):
            for x,w in ((-.024,.090+.028*sin(row*5+side)),(.056,.027)):
                q.box('Cinnabar' if row in (0,9) else 'BlackInk',x,.125-row*.021,.079,
                      w,.006 if row==0 else .003,.001)
        q.box('Cinnabar',.027,0,.079,.002,.281,.001)
    p.box('RedCord',-.005,-.022,.08,.012,.418,.002)
    f=p.sub(.326,.062)
    f.lathe('BlackInk',0,0,0,[(0,.041),(.021,.051),(.076,.047),(.094,.025),
                              (.103,.032),(.109,.023),(.085,.022)],10)
    f.ring('Bronze',0,0,.067,.048,.005,10,4)
    for n in (-1,1):
        f.rod('Saffron',(0,0,.086),(n*.062,.051,.255+n*.036),.005,n=5)
    p.rod('Cedar',(-.35,-.073,.008),(-.262,.145,.008),.006,n=5)


def balance(p):
    """Paired scale pans suspended from the ends of a bronze beam."""
    p.drum('Bronze',0,0,0,.098,.066,12,top=.051)
    p.rod('Bronze',(0,0,.05),(0,0,.60),.022,n=8,end=.72)
    p.ring('Bronze',0,0,.073,.047,.009,10,4)
    # Elevation of one beam end is the fall of the other.
    p.beam('Bronze',(-.294,.041,.493),(.294,.041,.543),.021,.025)
    p.rod('Bronze',(0,0,.518),(0,.10,.518),.029,n=9)
    p.rod('Gilt',(0,.059,.518),(-.007,.059,.612),.008,n=5,end=.19)
    for sign in (-1,1):
        x=.274*sign
        z=.127+sign*.0233
        p.lathe('Bronze',x,.041,z,[(0,.037),(.018,.104),(.036,.119),
                                   (.039,.112),(.021,.102),(.006,.039)],12)
        for j in range(3):
            a=tau*j/3+pi/2.
            p.rod('RedCord',(x,.041,.518+sign*.0233),
                  (x+.111*cos(a),.041+.111*sin(a),z+.032),.0035,n=4)
        if sign==1:
            p.drum('Bronze',x,.041,z+.006,.032,.048,6,top=.021)
        else:
            p.drum('Gilt',x,.041,z+.006,.021,.025,9)
    for n in range(3):
        for j in range(3-n):
            x=.454+j*.065
            y=-.082+n*.061
            p.drum('Bronze',x,y,0,.022,.058-.012*j,6,top=.014)
    f=p.sub(-.57,-.003,0,-7)
    f.box('PalaceOak',0,0,0,.211,.319,.022,.004)
    for i in (-1,1):
        f.box('PalaceOak',i*.105,0,.02,.021,.327,.054)
        f.box('PalaceOak',0,i*.158,.02,.203,.019,.054)
    for i in range(3):
        for j in range(4):
            f.drum('Gilt',-.052+i*.051,.081-j*.052,.023,.024,.016+.008*((i+j)%5),9)


def bundle(p,length=.273,count=3):
    """Tied scrolls seen both on the bench and in storage."""
    for k in range(count):
        z=.039+.066*(k//2)
        y=.044*(1-2*k) if k<2 else 0.
        p.rod('Vellum',(-length*.5,y,z),(length*.5,y,z),.039,n=8,c=.85+.065*k)
        p.rod('RedCord',(-.041,y,z),(-.023,y,z),.042,n=8)
        p.rod('LeatherUmber',(-length*.5-.001,y,z),(length*.5+.001,y,z),.013,n=6)


def weights(p):
    """A corded dispatch, notarial seal, wax tablets and tied rolls."""
    bundle(p.sub(-.36,.017,0,14.))
    f=p.sub(.08,-.007,0,-8.)
    f.box('Vellum',0,0,0,.352,.241,.051,.005)
    for i in (-1,1):
        f.box('RedCord',.095*i,0,.003,.018,.245,.051)
    f.box('RedCord',0,0,.004,.356,.019,.052)
    f.drum('Cinnabar',.091,0,.056,.043,.012,11)
    f.drum('OchreInk',.091,0,.068,.029,.005,7)
    for i in (-1,1):
        p.box('PalaceOak',.487+.079*i,.027,0,.155,.225,.028)
        p.box('Beeswax',.487+.079*i,.027,.028,.127,.196,.004)
    p.rod('Bronze',(.375,-.011,.038),(.517,.089,.038),.005,n=6)
    p.drum('Bronze',-.085,.178,0,.044,.023,9)
    p.lathe('PalaceOak',-.085,.178,.023,[(0,.034),(.044,.018),(.092,.028),(.103,.012)],8)


def cabinet(p, q, role):
    """Partitioned shelves for scrolls and bound stacks at the rear wall."""
    for x in (-1.24,0,1.24):
        p.box('PalaceOak',x,0,0,.065,.437,2.02,grain=3,c=.70)
    for i in range(5):
        p.box('Cedar',0,0,.121+i*.466,2.61,.461,.051,grain=1)
    q.box('Collision',0,0,0,2.59,.461,2.045)
    lock=role in (0,3)
    if lock:
        # A closed strongbox cupboard under the scales and at the tally.
        for side in (-1,1):
            p.box('OakBlue' if role==3 else 'OakRed',side*.625,.244,.135,
                  1.231,.073,.918,.012,grain=3)
            for h in (.241,.855):
                p.box('Iron',side*.873,.287,h,.737,.041,.055)
                p.rod('Bronze',(side*.537,.289,h+.028),(side*.537,.334,h+.028),.018,n=6)
        p.box('Iron',0,.281,.548,.299,.045,.097)
        p.box('Bronze',.038,.303,.476,.067,.021,.203)
        q.box('Collision',0,.239,.129,2.51,.133,.924)
    for j in range(2 if lock else 0,4):
        f=p.sub(0,0,.172+j*.466)
        for side in (-1,1):
            if (j+side+role)%3==0 or role==4 and side==1:
                for k in range(2):
                    bundle(f.sub(side*(.414+k*.421),.036,0,77.+11.*k))
            else:
                for k in range(1+(j+side+role)%4):
                    a=f.sub(side*(.507+.071*((j+role)%3)),0,.089*k,2.-k*2.)
                    a.box('LeatherRed' if k%2 else 'LeatherUmber',0,0,0,.713,.347,.089)
                    a.box('Vellum',0,.034,.015,.664,.319,.059,c=.88)
                    a.box('RedCord',-.192,0,.001,.045,.395,.089)


def side_table(p,q,role):
    """A second writing station, clear of the door and cross-aisle."""
    for s in (-1,1):
        p.box('Cedar',s*.569,0,.006,.091,.521,.717,grain=3,c=.804)
        p.box('PalaceOak',s*.569,0,.001,.134,.655,.078,.009)
    p.box('Cedar',0,0,.162,1.198,.085,.104,grain=1)
    p.box('PalaceOak',0,0,.719,1.37,.69,.081,.013,grain=1)
    q.box('Collision',0,0,0,1.37,.69,.809)
    if role==4:
        weights(p.sub(0,0,.80,180.))
    elif role==1:
        register(p.sub(-.035,0,.80,174.))
        bundle(p.sub(.456,-.055,.80,88.))
    else:
        # Shallow divided tray for loose coin, balance weights and the
        # ordinary working kit stored separately from the locked cupboard.
        a=p.sub(.218,.031,.8,8.)
        a.box('Cedar',0,0,0,.704,.438,.043)
        for s in (-1,0,1):
            a.box('PalaceOak',s*.339,0,.043,.022,.438,.071)
            if s:
                a.box('PalaceOak',0,s*.207,.043,.671,.023,.071)
        for j in range(7):
            a.drum('Bronze' if j%3 else 'Gilt',.082+.066*(j%3),.099-.082*(j//3),
                   .043,.022,.038+.013*(j%2),8)
        a.drum('Bronze',-.166,-.029,.043,.081,.091,6,top=.064)
        bundle(p.sub(-.404,.006,.8,76.),.317,2)
    # Low three-legged stool. Angled raked legs leave the passage clear.
    a=p.sub(.118,.754,0,role*37.)
    for j in range(3):
        b=tau*j/3.
        a.rod('Cedar',(.239*cos(b),.239*sin(b),0),(.14*cos(b),.14*sin(b),.469),.029,n=7,end=1.43)
    a.drum('PalaceOak',0,0,.439,.217,.061,12,top=.227)
    q.box('Collision',.118,.754,0,.461,.461,.50)


def box_of_records(p, q):
    """Banded store chest with hinged lid and hanging hasp."""
    p.box('PalaceOak',0,0,0,1.278,.671,.607,.028,grain=1)
    p.box('Cedar',0,0,.607,1.319,.726,.094,.019,c=.75,grain=1)
    for side in (-1,1):
        for z in (.049,.513):
            p.box('Iron',0,side*.337,z,1.283,.017,.045,c=.71)
        p.box('Iron',.464*side,0,.02,.066,.706,.597)
        p.box('Iron',.464*side,0,.604,.066,.739,.103)
        for z in (.107,.486,.648):
            p.rod('Bronze',(.464*side,.345,z),(.464*side,.378,z),.019,n=6)
    p.box('Bronze',0,.376,.437,.127,.027,.231,.007)
    p.rod('Iron',(0,.39,.506),(0,.422,.506),.019,n=7)
    q.box('Collision',0,0,0,1.32,.771,.707)


def pendant(p, x, y, top, foot, power):
    """A saucer lamp suspended on three rods. All heights local."""
    source=p.sub(x,y,foot)
    source.rod('Bronze',(0,0,.621),(0,0,top-foot),.011,n=6)
    source.lathe('Bronze',0,0,0,[(0,.058),(.035,.143),(.099,.161),(.125,.201),
                                 (.146,.192),(.13,.163),(.042,.106)],13)
    source.drum('Bronze',0,0,.606,.047,.107,9,top=.026)
    for j in range(3):
        a=tau*j/3
        source.rod('Bronze',(0,0,.679),(.179*cos(a),.179*sin(a),.136),.007,n=5)
        source.round('Flame',.088*cos(a+1.),.088*sin(a+1.),.12,.028,.112,6)
    sw.lamp(source.pt(0,0,.241),'Oil',power,495,2300)


def workstation(p, q, role):
    """The centre of the counter is the local origin."""
    wood=('OakBlue','PalaceOak','OakRed','PalaceOak','OakBlue')[role]
    for side in (-1,1):
        p.box(wood,side*1.419,0,0,.156,.454,.938,.014,grain=3)
        p.box('Bronze',side*1.419,0,.068,.17,.465,.046)
        p.box('Bronze',side*1.419,0,.815,.17,.465,.055)
        p.box('Cedar',0,side*.19,.044,2.766,.059,.875,c=.74,grain=1)
        curtain(p,side,('Samite0','PalaceCarmine','Samite2','Samite1','Samite0')[role])
    for j in range(-2,3):
        x=j*.524
        p.box(wood,x,.221,.108,.496,.043,.711,grain=3)
        p.box('PalaceBraid',x,.249,.723,.387,.019,.069)
        for s in (-1,1):
            p.box('Cedar',x+s*.227,.245,.135,.046,.027,.565,grain=3)
        p.box('Cedar',x,.245,.108,.454,.027,.044,grain=1)
    p.box('PalaceOak',0,0,.912,3.041,.531,.075,.016,grain=1)
    p.box('Bronze',0,.261,.928,2.957,.021,.018)
    q.box('Collision',0,0,0,3.04,.54,.987)
    surface=p.sub(0,0,.987)
    if role==0:
        balance(surface.sub(.16,0))
        bundle(surface.sub(-.833,0,0,77),.296,2)
    elif role in (1,3):
        register(surface.sub(-.138,.002,0,4))
        bundle(surface.sub(.738,-.028,0,-6))
        surface.box('LeatherUmber',-.775,0,0,.386,.309,.077,.008)
        surface.box('RedCord',-.803,0,.001,.031,.315,.078)
    else:
        weights(surface)
    cabinet(p.sub(.288,-4.56),q.sub(.288,-4.56),role)
    if role in (0,1,4):
        side_table(p.sub(-3.468,-4.074),q.sub(-3.468,-4.074),role)
    box_of_records(p.sub(-1.949,-4.128,0,-4.),q.sub(-1.949,-4.128,0,-4.))
    pendant(p,-.422,-.696,4.72,2.49,136)
