"""Common table, outside stair and lodging over the kitchens' small court."""
from math import sin

from monastery_front_work import vessel
from east_kitchens_craft import arcade, backed, bench, both, cap, shell, table, wall
from east_kitchens_levels import HIGH
from first_hill_garden import overgrown, pot, vine
from palace_mason import lantern, pair

FLOOR=3.768
CENTRE=(26.53,290.66,HIGH,180.)
FOOT=(-6.302,9.782)
HEAD=(1.326,9.782)
DOOR=2.499


def walk():
    def stop(x,y,z):
        return (CENTRE[0]-x,CENTRE[1]-y,z+HIGH)
    return [stop(-7.828,15.76,0.),stop(-7.828,9.782,0.),stop(*FOOT,0.),
            stop(*HEAD,FLOOR),stop(DOOR,9.782,FLOOR),stop(DOOR,6.87,FLOOR),
            stop(DOOR,.29,FLOOR),stop(-4.573,.29,FLOOR)]


def flight(p,q):
    # Open inclined timber stringers support 23 treads up to the upper room.
    # Match the proxy exactly on the landing and centre of each tread.
    t,b=p.sub(*FOOT),q.sub(*FOOT)
    run=HEAD[0]-FOOT[0]
    n=23
    b.profile('Collision',[(0.,-.281),(run,FLOOR-.281),(run,FLOOR),(0.,0.)],0.,2.449)
    for i in range(n+1):
        left=max(.0,run*(i-.5)/n)
        right=min(run,run*(i+.5)/n)
        level=FLOOR*i/n
        mid=(right+left)*.5
        t.slab('WardEastTimber',mid,.0,level,right-left,2.446,.124,.008,c=.745+.038*(i%5),grain=2)
        if i:
            t.box('Wood',left+.013,.0,level-.214,.042,2.331,.132,.004,c=.681,grain=2)
    for s in (-1,1):
        y=s*1.15
        for z,m,w in ((-.167,'WardEastTimber',.213),(.997,'PalaceOak',.113)):
            t.beam(m,(0.,y,z),(run,y,z+FLOOR),w,.16,c=.793)
        b.profile('Collision',[(0.,-.17),(run,FLOOR-.17),(run,FLOOR+1.074),(0.,1.074)],y,.167)
        for i in (0,5,11,17,23):
            u=run*i/n
            z=FLOOR*i/n
            t.box('Cedar',u,y,z-.217,.154,.167,1.34,.009,c=.821,grain=3)
            t.drum('Bronze',u,y,z+.983,.117,.128,8,c=.855)
            if i>5:
                both(t,b,'Cedar',u,y,-.016,.174,.179,z-.145,.706)
                t.box('PalatineBlock',u,y,-.033,.348,.337,.28,.017,c=.764)
    p.slab('FloorBoard',DOOR,8.963,FLOOR,2.346,4.218,.217,.007,c=.774)
    q.slab('Collision',DOOR,8.963,FLOOR,2.346,4.218,.221)
    for x in (1.438,3.55):
        for y in (7.338,10.923):
            if x>3. and y>10.:
                both(p,q,'Cedar',x,y,-.03,.191,.206,FLOOR-.07,.716)
            p.box('Wood',x,y,FLOOR-.04,.151,.167,1.07,.009,c=.872,grain=3)
        if x>3.:
            p.box('Cedar',x,9.026,FLOOR+.947,.117,4.219,.143,.011,c=.783)
            q.box('Collision',x,9.026,FLOOR,.153,4.127,1.068)
        else:
            p.box('Cedar',x,7.752,FLOOR+.947,.117,1.516,.143,.011,c=.783)
            q.box('Collision',x,7.752,FLOOR,.153,1.522,1.068)
    p.box('Cedar',DOOR,10.928,FLOOR+.95,2.392,.118,.153,.012,c=.861)
    q.box('Collision',DOOR,10.928,FLOOR,2.392,.153,1.08)
    for z in (.326,.658):
        p.box('WardEastTimber',DOOR,10.928,FLOOR+z,2.291,.069,.094,.007,c=.619)
        p.box('WardEastTimber',3.55,8.977,FLOOR+z,.069,3.914,.094,.007,c=.621)


def common(p,q):
    shell(p,q,16.118,13.74,FLOOR-.161,'WardEastPlaster',3,4)
    arcade(p.sub(y=6.87),q.sub(y=6.87),16.118,3,FLOOR-.183,2.332,.851,
           'PalatineBond','PaleBrick',True)
    p.slab('FloorBoard',0.,.0,FLOOR,16.621,14.147,.237,.014,c=.849)
    q.slab('Collision',0.,.0,FLOOR,16.559,14.127,.232)
    for j in range(-3,4):
        p.box('Cedar',j*2.273,.0,FLOOR-.434,.187,14.292,.207,.011,c=.817,grain=2)
    for s in (-1,1):
        for y in (-2.733,1.866):
            x=s*3.913
            table(p,q,x,y,.0,'supper')
            for off in (-1,1):
                bench(p,q,x+.316*off,y+off*1.015,.0)
        backed(p,q,s*4.403,-6.137,4.846,'jars' if s>0 else 'flour')
        lantern(p,s*4.553,-1.39,FLOOR-.423,.363,.784,'Flask',151)
    vine(p,8.012,7.312,.0,0.,1.158)
    pot(p,-7.188,7.004,.0,'iris',36.,1.216)


def screen(p,w,tint):
    """Pulled folds, darker sewn hem and cords hanging from a rail."""
    def at(u,v):
        x=w*(u-.5)+.028*v*sin(u*13.)
        y=(.028+.031*v)*sin(37.*u+.84*v)+.075*v*v
        z=2.578-1.644*v-.091*sin(13.*u)*v*v
        return x,y,z
    for j in range(24):
        a,b=j/24.,(j+1)/24.
        if not j%4:
            p.rod('Rope',(w*(a-.5),.0,2.58),at(a,.055),.012,n=5)
        for c,d in ((.021,.375),(.375,.71),(.71,.917),(.917,.953),(.953,1.)):
            v=[at(a,c),at(b,c),at(b,d),at(a,d)]
            p.face('WardEastCloth',v,(177,138,93) if c==.917 else tint,
                   [(a,c),(b,c),(b,d),(a,d)])


def washstand(f,b):
    for s in (-1,1):
        u=s*1.571
        f.box('Cedar',u,.0,-.019,.123,.682,.961,.014,c=.813,grain=3)
    f.slab('WardEastTimber',.0,.0,.939,3.627,.792,.091,.011,c=.723,grain=1)
    f.slab('Wood',.0,.0,.291,3.264,.628,.083,.012,c=.783,grain=1)
    b.box('Collision',.0,.0,.0,3.636,.789,.943)
    f.lathe('Bronze',.124,.0,.938,[(0.,.163),(.043,.193),(.126,.263),
            (.174,.323),(.183,.297),(.063,.189),(.027,.138)],21,c=.857)
    f.drum('Water',.124,.0,1.061,.251,.017,n=18,c=.827)
    for k in range(3):
        f.slab('MilkCloth',-.809,.018,.997+k*.073,.641,.391,.074,.027,c=.822)
    vessel(f.sub(1.037,-.058,.94,14.,1.549),'CreamSlip')
    f.instance('Ware_Bucket',-.572,.0,.293,.0,1.246,limit=38.)
    for j in range(4):
        f.instance('Ware_Bowl',.429+j*.023,.0,.292+.043*j,16.*j,1.279,limit=32.)


def quarters(p,q):
    f,b=p.sub(z=FLOOR),q.sub(z=FLOOR)
    shell(f,b,16.118,13.74,3.466,'ShopPlaster',3,4)
    for x0,x1,n in ((-7.853,1.488,3),(3.51,7.853,1)):
        offset=((x0+x1)*.5,6.87)
        wall(f.sub(*offset),b.sub(*offset),x1-x0,3.465,'ShopPlaster',n)
    both(f,b,'WardEastTimber',DOOR,6.87,2.596,2.151,.439,.884)
    f.box('Cedar',DOOR,6.87,2.51,2.461,.717,.181,.011,c=.861,grain=1)
    for s in (-1,1):
        f.box('Cedar',DOOR+s*1.037,6.87,-.021,.132,.573,2.575,.012,c=.763,grain=3)
        f.box('WardEastTimber',s*8.159,7.061,.004,.149,.153,3.415,.007,c=.818,grain=3)
    for x in (-7.991,-5.522,-3.182,-.77,1.784,3.761,5.573,7.91):
        f.beam('Wood',(x,7.039,2.455),(x,7.651,3.42),.133,.145,c=.67)
    cap(f,b,16.118,13.74,3.466,'UmberPans',.355,.869)
    # Beds leave two open transverse aisles. Chests at the foot.
    for s in (-1,1):
        for j,y in enumerate((-4.982,-2.019,1.966,4.976)):
            u,v=s*6.49,y
            f.instance('PlankBed',u,v,.0,-s*90.,.984,limit=59.)
            b.box('Collision',u,v,-.041,2.147,1.213,.627)
            h=f.sub(s*4.737,y,.0,-s*90.)
            h.instance('Ware_Box_Wooden',0.,.0,.0,4.,1.431,limit=48.)
            h.slab('WardEastTimber',0.,.0,.546,.933,.683,.058,.012,c=.663)
            b.box('Collision',s*4.737,y,.0,.674,.897,.547)
            if j%2==int(s>0):
                h.slab('MilkCloth',0.,.073,.631,.645,.316,.096,.028,c=.914)
            else:
                h.instance('Ware_OilLamp',.226,.0,.548,17.,1.14,limit=32.)
        for y in (-3.491,3.471):
            f.box('Cedar',s*6.317,y,2.583,3.138,.087,.078,.007,c=.831)
            screen(f.sub(s*6.387,y),2.751,(121,78,48) if y*s>0 else (92,142,147))
            f.box('Cedar',s*4.844,y,-.03,.093,.121,2.689,.007,c=.773,grain=3)
            b.box('Collision',s*6.303,y,.0,3.022,.115,2.58)
    f.slab('WardFirsthillCloth',-.152,.214,.019,7.202,1.411,.027,.004,c=(146,56,36))
    for s in (-1,1):
        f.slab('MilkCloth',s*3.331-.152,.214,.023,.054,1.399,.015,c=.848)
        f.slab('MilkCloth',-.152,.214+s*.579,.023,7.161,.041,.012,c=.862)
    for j in range(13):
        x=.484*(j-6)-.152
        pts=[(x-.167,.214,.023),(x,-.153,.023),(x+.167,.214,.023),(x,.581,.023)]
        f.face('WardEastCloth',pts,(199,149,86))
        pts=[(x-.089,.214,.024),(x,.041,.024),(x+.089,.214,.024),(x,.387,.024)]
        f.face('WardEastCloth',pts,(37,73,74))
    washstand(f.sub(y=-5.964),b.sub(y=-5.964))
    lantern(f,.0,-2.379,3.422,.491,.733,'Hood',131)
    table(f,b,-1.486,5.668,.0,'supper',3.787)
    for x in (-2.414,-.651):
        f.instance('Ware_Stool',x,4.846,.0,36.,.93,limit=47.)
        b.drum('Collision',x,4.846,.0,.185,.406,8)
    overgrown(f,-4.381,7.137,.243,0.,.501,1)
    f.box('Limestone',-4.381,7.198,.046,3.593,.473,.184,.017,c=.794)
    for j,key in enumerate(('iris','herbs','rose')):
        pot(f,-5.413+j*.861,7.239,.231,key,53.*j,.711)


def lodging():
    with pair('KitchenHouse') as (p,q):
        f,b=p.sub(*CENTRE),q.sub(*CENTRE)
        common(f,b)
        flight(f,b)
        quarters(f,b)
