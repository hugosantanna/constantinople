"""At the meeting of two garden paths, with hand-work and traffic."""
from math import cos,sin
from random import Random
import struct

from city_cast import WORK,FRUIT,role
from fig_plan import WELL,VINES,HOUSES,ground
from fig_cellars import fruit
from monastery_craft import solid,tube
from monastery_front_work import WOOD,hanging,vessel,bench
from monastery_vine import leaf,cluster
from quay_trades import oil_dish
from shore_fishing_gear import basket


def well(p,q,b):
    x,y=WELL
    z=ground(x,y)
    p,q,b=(f.sub(x,y,z,-16.) for f in (p,q,b))
    # The kerb is assembled from individual stones with a straight joint
    # on either side for the oak supports. It is a shallow scenic well.
    p.drum('Rubble',0,0,-.491,1.018,.702,n=18,c=.733,b=.026)
    b.drum('Collision',0,0,-.426,1.008,.662,n=18)
    p.drum('GroveRainPool',0.,0.,.206,.68,.101,n=32,c=.548)
    for height,d,stone,r in ((.195,.136,'Blocks',.896),(.334,.454,'TideRubble',.803),
                             (.791,.146,'TideLimestone',.887)):
        for j in range(12):
            a=j*30.+(0. if d>.2 else 15.)
            p.lathe(stone,0.,0.,height,[(0.,.583),(.0,r-.014),(.016,r),
                    (d-.014,r),(d,r-.021),(d,.583),(0.,.583)],
                    n=4,c=.716+.18*p.rng.random(),a=a,span=29.64,smooth=False)
    b.drum('Collision',0.,0.,.21,.849,.712,n=16)
    for s in (-1,1):
        solid(p,b,WOOD,s*.96,0.,.167,.155,.205,2.332,.012,c=.729,grain=3)
        p.beam('Cedar',(s*.96,0.,1.67),(s*.411,0.,2.271),.091,.089,.784)
        q.box('Iron',s*.96,0.,.581,.171,.22,.067,.004,c=.692)
        p.rod('Iron',(s*.96,-.07,1.62),(s*.96,-.138,1.62),.037,n=8)
    p.box('Cedar',0,0,2.31,2.261,.229,.147,.007,.711,grain=1)
    p.rod('Cedar',(-1.24,0.,1.489),(1.13,0.,1.489),.092,n=12)
    for i in range(12):
        x=.021*i-.117
        q.rod('Rope',(x,0,1.489),(x+.017,.0,1.489),.115,n=12,c=.77+.036*(i%3))
    p.rod('Rope',(.115,-.117,.303),(.113,-.108,1.487),.013,n=6)
    p.box(WOOD,-1.194,0.,1.413,.065,.092,.382,.004,.737,grain=3)
    p.rod('Cedar',(-1.48,0.,1.749),(-1.18,0.,1.749),.038,n=8)
    vessel(q.sub(.17,.711,.939,15.,.942),'Ware_ClayPale',2)


def vines(p,q,b):
    x,y=VINES
    p,q,b=(f.sub(x,y,ground(x,y),-90.) for f in (p,q,b))
    # Work table along a contour so all four feet reach ground.
    table=-1.406
    for s in (-1.,1.):
        v=s*1.951
        p.box('Cedar',0.,v,2.618,9.928,.177,.211,.011,.761,grain=1)
        for j in range(4):
            u=(j-1.5)*2.954
            foot=ground(*p.pt(u,v,0.)[:2])-p.z
            solid(p,b,'Rubble',u,v,foot-.152,.377,.354,.49,.015,c=.767)
            solid(p,b,WOOD,u,v,foot+.318,.163,.181,2.377-foot,.011,.721,grain=3)
            p.beam('Cedar',(u,v,2.138),(u,v-.631*s,2.812),.101,.118,.712)
            g=p.sub(u,v,0.)
            g.rod('Stem',(.132,0.,foot-.03),(.154,.017*s,1.62),.068,n=8,end=.73)
            tube(g,'Stem',[(.154,.017*s,1.62),(.086,.152*s,1.948),(-.063,.117*s,2.29),
                      (-.141,.127*s,2.624),(-.127,.06*s,2.975)],.041,7,.82)
            for k in range(5):
                g.instance('VineSprig'+str(k%4),.133-.064*k,.128*s,1.694+k*.223,
                           k*51.+u,1.15,limit=52.)
            for z in (1.77,2.433):
                q.ring('Rope',u,v,z,.163,.018,n=12)
        if s==1.:
            oil_dish(q.sub(1.477,v,2.394))
    # Real vines, hanging bunches and shafts of sun between the poles.
    for j in range(24):
        u=(j-11.5)*.407
        p.rod('Cedar',(u,-2.268,2.867),(u,2.268,2.867),.056,n=7,c=.779)
    rng=Random(5275)
    for i in range(7):
        y=(i-3)*.633
        shoot=[(-4.74+j*.316,y+.122*sin(j*.871+i*3.76),2.928+.063*cos(j*.62+i)) for j in range(31)]
        tube(p,'Stem',shoot,.023,6,.752)
        for j,(u,v,z) in enumerate(shoot):
            if rng.random()>.197:
                for d in (0.,180.):
                    leaf(p,(u,v,z),d+rng.uniform(-55.,55.),rng.uniform(.313,.686),
                         rng.uniform(-.659,.19),rng.random())
            if j%4==1 and rng.random()<.712:
                cluster(q,(u,v,z-.016),rng.uniform(.878,1.371),i==1)
    # A striped end falls clear of the route and marks the stall.
    for s in (-1,1):
        p.box('Cedar',s*4.48,0.,2.602,.144,4.133,.134,.008,.747,grain=2)
        hanging(q.sub(s*4.579,0.,2.69,-90.*s),3.928,.402,'Flax','Indigo',.42*s)
    # Stone pad and produce. The worker stands at the open side.
    base=ground(*p.pt(.0,table-.485,0.)[:2])-p.z+.029
    solid(p,b,'Blocks',.0,table,base-.354,2.648,1.013,.354,.012,.812)
    a,d,g=[f.sub(.0,table,base) for f in (p,q,b)]
    bench(a,d,g,.0,2.451,.754,.802,.0,trestle=True)
    fruit(d.sub(-.155,.081,.754,-7.))
    basket(d.sub(.696,-.054,.754,-17.),'grapes')
    basket(d.sub(-.889,-.047,.754,8.),None)
    vessel(d.sub(-.315,-.197,.754,k=.654),'Earthenware')


def cast(street):
    start=len(street.records)
    def at(x,y):return x,y,ground(x,y)+.014
    def outing(name,body,path,pace,delay,purpose=None):
        from campaign_life import sample
        # Short chords follow the slope even around a bend.
        route=sample(path,1.08)
        pts=[(*at(x,y),delay[0] if i==0 else delay[1] if i+1==len(route) else 0.)
             for i,(x,y) in enumerate(route)]
        street.add('Mangana',name,body,pts+pts[-2:0:-1],clearance=.364)
        row=street.visits.visits[-1]
        struct.pack_into('<f',row,20,pace)
        struct.pack_into('<ff',row,32,1.,delay[0])
        if purpose:role(street.visits,purpose)
    def still(name,model,spot,angle,talk=False):
        street.add('Mangana',name,model,[spot],angle,talk=talk,clearance=.305)
        struct.pack_into('<ff',street.visits.visits[-1],32,1.,0.)
    still('offer dried fruit','GardenMatron',at(257.238,-381.31),-22.,True)
    still('inspect the trays','Guest',at(258.433,-381.86),151.,True)
    h=HOUSES[5].frame()
    still('sweep the fruit bay','YardSweep',h.pt(.653,-.872,0.),h.a+178.)
    role(street.visits,WORK)
    outing('water from the garden well','WaterCarrier',[
        (241.625,-375.981),(241.586,-376.96),(240.873,-377.864),
        (238.16,-378.861),(235.505,-378.533),(234.361,-376.522),(233.102,-373.18)],
        .848,(5.117,6.43))
    outing('grapes to the shade','FH_VineCarrier',[
        (249.118,-381.891),(249.217,-380.478),(250.18,-379.084),
        (252.365,-378.124),(254.719,-377.737),(257.282,-378.127),(257.39,-379.687)],
        .928,(6.741,8.628),FRUIT)
    outing('fetch a new jar','Cook',[
        (233.718,-364.31),(235.16,-364.57),(237.387,-366.811),
        (237.981,-368.878),(239.44,-370.269),(242.679,-370.177)],
        1.061,(9.17,5.37))
    return [r['task'] for r in street.records[start:]]
