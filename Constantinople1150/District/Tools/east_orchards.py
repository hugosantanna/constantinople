"""Gardens between the eastern galleries, old peristyle and New Church.

The estate is worked from both sides. A carrier can cross the raised beds
without taking the ceremonial stairs. The pergolas shade an unobstructed
three-metre walk. All profiles and trellises use real district metres.
"""
from math import cos, pi, sin

from palace_mason import pair, shaft, lantern, floor, rail
from first_hill_garden import pot, vine, overgrown
from east_fabric import deck, travel, exedra, cornice, coping, bed
from east_garden_plants import orchard, reflecting_pool, herb_beds
from east_westwood_crowns import crowns

Z=-13.60
HIGH=-9.32


def pergola(p,q,x,y,z,n=4,a=0.,width=5.18,d=4.89):
    """Open timber shade with living vines and marble corner columns."""
    t,b=p.sub(x,y,z,a),q.sub(x,y,z,a)
    h=3.52
    w=width*.5
    length=n*d
    for s in (-1,1):
        u=w*s
        for i in range(n+1):
            v=(i-.5*n)*d
            stone=i in (0,n)
            if stone:
                shaft(t,b,u,v,0,h,.208,'Cipollino')
            else:
                t.box('PalatineBlock',u,v,-.031,.632,.671,.428,.024,c=.858,chip=.87)
                t.slab('Proconnesian',u,v,.462,.664,.689,.129,.014,c=.923)
                t.box('Cedar',u,v,.438,.221,.233,h-.438,.017,c=.784,grain=3)
                for level in (.503,2.95,h-.119):
                    t.box('Bronze',u,v,level,.246,.251,.071,.01,c=.741)
                b.box('Collision',u,v,0,.529,.552,h)
                for k in (-1,1):
                    t.beam('PalaceOak',(u,v+.054*k,2.63),(u,v+k*.829,h+.049),
                           .119,.154,c=.756)
                vine(t,u,v,.437,yaw=-s*90.,scale=1.156)
            if s<0:
                t.box('PalaceOak',0.,v,h+.173,width+.933,.195,.204,.021,c=.809,grain=1)
            if s<0 and i%2==0:
                lantern(t,0.,v,h+.21,.479,.741,power=129,reach=603)
            if i<n and not (a==90. and s>0 and i==1):
                overgrown(t,u+s*.254,v+.52*d,h+.382,yaw=-s*90.,
                          scale=.809+(i%3)*.068,variant=(i+int(s))%3)
        t.box('Cedar',u,0.,h,.267,length+.998,.184,.017,c=.814,grain=2)
        t.box('PalaceOak',u+s*.398,0.,h+.356,.098,length+.771,.107,.01,c=.712,grain=2)
    for j in range(n*9+1):
        v=(j-4.5*n)*d/9.
        t.box('Cedar',0.,v,h+.368,width+.994,.073,.089,.008,c=t.rng.uniform(.62,.818),grain=1)
    for i in range(n):
        for k in range(3):
            t.box('PalaceOak',(k-1)*1.182,(i+.5-n*.5)*d,h+.241,.071,d,.11,.008,c=.757,grain=2)
    for s in (-1,1):
        for i in (0,n):
            pot(t,s*(w+.67),(i-.5*n)*d,0.,'rose' if i else 'iris',i*61+s*24,1.126)
    b.box('Collision',0.,0.,h-.017,width+.59,length+.7,.501)


def stripes(t,x,y,length,w=3.7,a=0.,m='PalatineVein'):
    f=t.sub(x,y,0,a)
    f.slab(m,0,0,.005,w,length,.041,c=.878)
    for s in (-1,1):
        f.slab('Verde',s*(w/2-.196),0,.008,.179,length-.011,.035,c=.921)
        f.slab('Giallo',s*(w/2-.346),0,.009,.065,length-.046,.033,c=.837)
        for j in range(round(length/2.8)):
            at=(j+.5)*length/round(length/2.8)-length*.5
            t2=f.sub(s*(w/2-.196),at,0.,45.)
            t2.slab('Porphyry',0.,0.,.012,.225,.225,.027,c=.822)
            t2.slab('PalatineVein',0.,0.,.014,.119,.119,.026,c=.928)


def high_walk(p,q):
    # Cool sitting room beside the high revetted face. The short path to
    # the east is the only opening on the lower side of the private bower.
    deck(p,q,107.,141.,349.,397.,HIGH,-19.08,'PaleFlags',e=((364.,5.6),),w=None)
    travel(p,q,(141.,364.,HIGH),(155.,364.,Z),5.4,base=-18.71)
    cornice(p,141.,381.985,HIGH,29.86,-90.,6.623,1)
    cornice(p,123.926,397.,HIGH,33.834,0.,6.121,4)
    t=p.sub(z=HIGH)
    b=q.sub(z=HIGH)
    reflecting_pool(t.sub(123.3,377.45))
    pergola(p,q,123.3,364.,HIGH,4,90.,5.112,5.087)
    stripes(t,123.8,364.,32.029,a=90.)
    for s in (-1,1):
        x=123.3+s*11.61
        bed(t,b,x,377.69,.0,3.91,17.188,38+s,'high',front=True)
        bed(t,b,123.63+s*7.722,354.3,.0,4.078,12.318,47+s,'olive',90.)
        bed(t,b,123.65+s*7.722,393.435,.0,4.094,11.361,51+s,'fig',90.,True)
        coping(t,b,x,387.849,.0,4.879,.689)
    for i in range(5):
        pot(t,108.067,369.88+i*4.,0.,('iris','rose','herbs')[i%3],65.*i,1.371)
    # A lower strip of tall green between the storey change and service stair.
    # These plants grow at grade in the sheltered hollow beneath the bower.
    deck(p,q,141.,155.,366.939,397.,-12.597,-19.41,'WardEastPaving',
         n=None,w=None,e=None,s=None,faces='SE')
    bed(p,q,148.,381.93,-12.597,11.,26.75,783,'high')


def north(p,q):
    deck(p,q,155.,216.,349.,397.,Z,-23.8,'WardEastPaving',
         n=((170.,5.861),),w=((364.,5.6),),s=None,e=((364.,5.6),),faces='NEW')
    t=p.sub(z=Z)
    b=q.sub(z=Z)
    orchard(t.sub(196.,364.,0.,90.))
    exedra(t,b,170.,352.77,0.,5.462,0.,2.36,3.24)
    bed(t,b,160.74,355.344,.0,6.75,7.77,652,'fig',front=True)
    bed(t,b,177.671,355.344,.0,4.415,7.77,754,'high',front=True)
    for j in range(2):
        bed(t,b,159.491+j*5.88,380.585,.0,3.875,22.67,76+j,'high' if not j else 'olive')
    stripes(t,168.62,364.,26.711,a=90.)
    stripes(t,170.,356.559,10.802,w=3.)
    # The treadle, rotating mechanism, rills, crops and gardener are
    # inserted once by east_water after the household roster is known.
    for i in range(2):
        x=171.+i*11.
        coping(t,b,x+1.1,374.67,.0,3.67,.528)
        for k in (-1,1):
            pot(t,x+1.1+k*2.237,374.579,.0,'rose',53*i+k*38,1.21)
    herb_beds(t.sub(199.69,386.806,.0,180.))
    for j in range(3):
        bed(t,b,213.732,374.553+j*9.051,.0,1.91,7.771,73+j,'olive',front=True)
    for x in (186.188,179.131):
        for i in range(3):
            pot(t,x+.361*i,395.484,.0,('iris','rose','herbs')[i],63.*i,1.16-.207*i)


def south(p,q):
    deck(p,q,132.,216.,397.,468.,Z,-25.53,'WardEastPaving',
         n=((185.5,61.),),s=((166.,6.),),w=((405.,6.),(464.,5.33)),
         e=((437.,5.6),),faces='WSE')
    # The north edge above is shared for x=155..216. Short return wall
    # below the upper pergola protects the seam in the narrow planting bed.
    t=p.sub(z=Z)
    b=q.sub(z=Z)
    travel(p,q,(107.,405.,-4.15),(132.,405.,Z),5.811,base=-19.)
    travel(p,q,(106.,468.,-8.25),(132.,464.,Z),4.856,base=-20.5)
    travel(p,q,(166.,468.,Z),(166.,473.,-15.),5.596,base=-24.4)
    cornice(p,146.719,468.,Z,29.205,0.,8.045,1)
    cornice(p,192.379,468.,Z,46.96,0.,9.915,0)
    for y,length in ((418.855,29.646),(453.735,28.339)):
        cornice(p,216.,y,Z,length,-90.,10.793,int(y)%4)
    orchard(t.sub(148.,422.))
    orchard(t.sub(197.,419.,0.,-90.))
    herb_beds(t.sub(148.,449.))
    reflecting_pool(t.sub(188.29,451.021))
    pergola(p,q,166.,429.777,Z,8,.0,5.338,5.58)
    exedra(t,b,166.,464.,0.,5.775,0.,2.41,3.117)
    stripes(t,166.,432.551,70.438,w=4.2)
    stripes(t,192.009,437.,47.261,w=3.71,a=90.)
    stripes(t,148.055,405.,31.409,w=3.01,a=90.)
    # One side looks down the hillside to the flower market. Keep the
    # axes open so the fruit gatherer can cut across to the herb bench.
    for x in (174.336,179.46):
        for y,d in ((415.468,26.537),(453.053,22.028)):
            if x>176 and y>440:continue
            bed(t,b,x,y,.0,3.317,d,round(x+y),'high' if x<176 else 'olive',front=True)
    for y in (444.712,459.117):
        bed(t,b,205.254,y,.0,6.741,14.081,int(y),'fig',90.,True)
    for s in (-1,1):
        coping(t,b,205.,451.71+s*2.713,.0,5.896,.624)
        pot(t,208.612,451.71+s*2.713,.0,'iris',s*87.,1.31)
    exedra(t,b,212.91,437.,0.,5.295,90.,2.205,3.13)
    exedra(t,b,135.131,405.,0.,5.11,90.,2.214,3.233)
    # Keep a slender cypress group west of the low pergola. Broader
    # shade branches here would emerge through the gallery roof.
    for x,y,d,n in ((134.301,415.01,8.,9),(134.301,429.677,8.,10),
                    (134.301,446.753,17.94,8),(161.171,400.34,3.,4),
                    (162.06,422.533,24.,12),(161.837,448.491,17.15,56),
                    (213.52,409.864,15.441,3),(213.52,425.799,7.812,4)):
        bed(t,b,x,y,.0,1.886,d,95+n,'olive' if n%2 else 'high')
    for i in range(4):
        x=187.051+i*6.886
        bed(t,b,x,401.796,.0,4.922,5.38,113+i,'high' if i%2 else 'fig',front=True)
    for i in range(3):
        bed(t,b,141.894+i*8.109,400.078,.0,6.534,2.174,22+i,'low',front=True)


@crowns()
def build(world):
    with pair('Bower') as (p,q):high_walk(p,q)
    with pair('WaterGarden') as (p,q):north(p,q)
    with pair('ChurchWalk') as (p,q):south(p,q)
    return dict(reflectingPools=[[123.3,377.45,HIGH],[188.29,451.021,Z]],
                fruit=[[196.,364.],[148.,422.],[197.,419.]],herbs=[[199.69,386.806],[148.,449.]],
                gates=[[170.,349.,Z],[216.,364.,Z],[216.,437.,Z],[166.,473.,-15.]])
