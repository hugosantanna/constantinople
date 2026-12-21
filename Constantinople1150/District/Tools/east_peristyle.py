"""Earlier mosaic peristyle, glimpsed beneath a patched marble floor.

Keep 55.5 by 66.5 metres overall with nine-metre passages. Two long
colonnades have been partly enclosed and much of the roof is gone.
The gaps, repairs and borrowed garden are hypotheses for the game.
"""
from math import sin, cos, pi

import stonework as sw
from mason import Frame
from palace_mason import pair, shaft, floor, garden, lantern, foliage
from first_hill_garden import pot, overgrown
from east_fabric import deck, travel, cornice, exedra, coping, bed
from palatine_dress import dress, frieze
from house import hipped_roof

Z=-4.15
X,Y=65.,400.
HX,HY=27.75,33.25
IX,IY=HX-9.,HY-9.
STEP=2*IY/12.


def drum_offcut(t,b,x,y,z,r,h,tag):
    # The end of a reused shaft rests on the stylobate. A streak of green
    # marble ties the fallen order to the pieces that still carry the eaves.
    t.drum('Proconnesian',x,y,z,r+.117,.176,18,top=r+.084,b=.009,c=.763)
    t.drum('Cipollino',x,y,z+.171,r,h,18,b=.012,c=.724)
    t.drum('PalatineBlock',x,y,z+.158+h,r-.015,.064,17,top=r-.062,c=.79)
    b.drum('Collision',x,y,z-.012,r+.069,h+.22,12)
    for j in range(3):
        a=(tag*1.34+j*2.562)
        f=t.sub(x+cos(a)*.116,y+sin(a)*.133,z+h+.22,a=31*tag+21*j)
        f.box('PalatineBlock',0,0,-.046,.236,.156,.083,.023,c=.65,chip=.84)


def core_template():
    name='FH_EastAcanthus'
    p,q=Frame(sw.Piece(name)),Frame(sw.Piece(name+'Body','Proxy'))
    shaft(p,q,0,0,0.,5.73,.436,'Cipollino','Giallo')
    for i in range(10):
        t=p.sub(a=i*36+17)
        t.rod('Ivory',(0,.397,4.836),(0,.494,5.204),.078,n=7,end=1.34)
        for s in (-1,1):
            t.rod('PalatineVein',(0,.403,4.951),(s*.113,.478,5.113),.047,n=6,end=.53)
    p.mesh.save(False)
    q.mesh.save(False)


def post(t,x,y):
    for key in ('FH_EastAcanthus','FH_EastAcanthusBody'):
        t.instance(key,x,y,.114)


def pebbles(p,x,y,amount,radius=.96):
    for j in range(amount):
        f=p.sub(x+p.rng.uniform(-radius,radius),y+p.rng.uniform(-radius,radius),
                .039,a=p.rng.random()*360)
        r=p.rng.uniform(.074,.273)
        m=p.rng.choice(('PalatineBlock','RedBrick','OldBrick','Chalk','Limestone'))
        f.box(m,0,0,-.051,r,r*.83,r*.548,.019,c=p.rng.uniform(.548,.88),chip=.94)


def wall_bay(t,b,u,w,h,back=False):
    # A stretch of late infill robbed of its facing stones.
    f=t.sub(u)
    g=b.sub(u)
    f.box('PalatineBond',0,0,.021,w,.795,h,.017,c=.819)
    g.box('Collision',0,0,0,w,.798,h+.026)
    f.box('Limestone',0,0,.043,w,.943,.266,.018,c=.75)
    for zz in (1.284,2.54,4.037):
        if zz<h-.307:f.box('PaleBrick',0,0,zz,w,.818,.125,.008,c=.765)
    n=max(2,round(w/.817))
    if back and h>4.:
        for s in (-1,1):
            f.box('Proconnesian',s*(w*.5-.147),0,.058,.284,1.025,h,.026,c=.829,chip=.73)
        dress(f,0,.416,.24,w-.011,.92,2,.854,.044,tint=.853)
    if not back:
        for j in range(n):
            x=(j+.5)*w/n-w*.5
            d=f.rng.uniform(.09,.358)
            f.box('PalatineBlock',x,f.rng.uniform(-.08,.082),h-.008,w/n-.014,.797,d,.018,
                  c=f.rng.uniform(.66,.973),chip=.848)
            if f.rng.random()<.27:
                f.box('RedBrick',x-.075,0.,h+d-.033,w/n*.674,.522,.103,.014,c=.757)
    else:f.slab('PalatineVein',0,0,h+.081,w,1.051,.169,.013,c=.864)


def corridor(p,q,side):
    # Local X runs along the gallery, positive Y from the blocking wall
    # towards the garden. Leave the eastern link at world Y=405 open.
    t=p.sub(side*IX,0,a=side*90.)
    b=q.sub(side*IX,0,a=side*90.)
    # The floor remains intact across a missing stylobate, no invisible step.
    for j in range(12):
        u=(j+.5)*STEP-IY
        if j in (5,6,7):continue
        t.box('PalatineBlock',u,0,.012,STEP-.013,1.606,.144,.014,c=.81,chip=.711)
        h=([5.73,5.73,5.73,4.164,1.202,0,0,0,.666,2.795,5.73,5.73]
           if side>0 else [5.73,5.73,5.73,5.73,3.156,0,0,0,1.353,2.315,3.917,5.73])[j]
        wall_bay(t,b,u,STEP-.012,h,h==5.73)
        if h>3.5 and j%2==0:
            overgrown(t,u,.439,h+.127,scale=.864,variant=j%3)
    for j in (5,8):
        u=j*STEP-IY
        drum_offcut(t,b,u,0,.014,.404,.815 if j==8 else 1.727,j)
    # On the outside of the paired corridor almost all the middle wall
    # has collapsed, leaving views uphill to Daphne and down into the trees.
    for j,h in enumerate((6.,6.,6.,4.343,.841,0,0,0,1.183,2.964,5.182,5.973)):
        if not h:continue
        u=(j+.5)*STEP-IY
        wall_bay(t.sub(0,-9.),b.sub(0,-9.),u,STEP-.014,h,j<3)
        if j in (3,11):
            overgrown(t,u,-8.573,h+.133,scale=.91,variant=(1 if side==1 else 2))
        if j in (4,8):
            pebbles(t,u,-7.82,25)
            foliage(t,u,-7.572,.027,13,1.27,.691)
    # Short section of tiled roof and the sawn ends beyond the last full bay.
    r=t.sub(-IY+STEP*1.474,-4.5)
    g=b.sub(-IY+STEP*1.474,-4.5)
    r.box('PalaceOak',0,0,5.839,STEP*3,9.638,.255,c=.638)
    hipped_roof(r,STEP*3,9.386,6.058,.244,.332,tiles='UmberTiles',proxy=g)
    for j in range(6):
        r.box('TideWood',-4.989+2.04*j,0,5.563,.234,9.689,.279,.015,c=.673,grain=2)
    lantern(r,-1.136,.24,5.841,1.313,1.13,power=159,reach=653)
    r.box('TideWood',6.456,-1.849,5.66,.251,6.172,.316,.011,c=.746,grain=2)
    for j in range(4):
        r.box('TideCedar',6.81+j*.207,-4.329,6.001,.192,3.245-j*.57,.11,.009,c=.768)


def portico(p,q,side):
    # Ten positions including both corners. Three broken bays open the porch.
    t=p.sub(0,side*IY,a=180. if side>0 else 0.)
    b=q.sub(0,side*IY,a=180. if side>0 else 0.)
    w=IX*2/9
    marks=range(10)
    intact={0,1,2,7,8,9} if side<0 else {0,1,8,9}
    for j in marks:
        u=-IX+j*w
        if j in intact:
            t.slab('PalatineBlock',u,0,.121,1.51,1.51,.252,.023,c=.81)
            post(t,u,0.)
        elif j not in (4,5):
            drum_offcut(t,b,u,0,.039,.426,.816+(j%3)*.67,j)
        else:
            # Empty sockets show where the old central pair once stood.
            t.slab('PalatineBlock',u,0,.098,1.355,1.307,.142,.025,c=.706,chip=.792)
            t.drum('Dark',u,0,.096,.162,.006,12)
        if j in intact and j+1 in intact:
            t.box('PalatineVein',u+w/2,0,5.838,w-.009,1.29,.731,.024,c=.85,chip=.787)
            t.box('Giallo',u+w/2,0,6.543,w,1.492,.167,.014,c=.839)
            frieze(t,u+w/2,.643,5.984,w-.017,.353,.811)
            if j==0:overgrown(t,u+1.12,.719,6.659,scale=1.031,variant=(1 if side<0 else 0))
    # The displaced shaft does not span a public route.
    x=-9.434 if side>0 else 9.368
    f=t.sub(x,-2.41,a=13.)
    g=b.sub(x,-2.41,a=13.)
    f.rod('Cipollino',(-2.16,0,.399),(2.16,0,.411),.394,n=21,end=.93)
    g.box('Collision',0,0,-.041,4.394,.79,.878)
    f.rod('Ivory',(-2.36,0,.417),(-2.118,0,.417),.427,n=18)
    pebbles(t,x-2.138,-2.85,21)
    foliage(t,x+1.285,-2.998,.011,11,1.15,.777)
    for s in (-1,1):
        # Corner return. Keep the central opening towards the small apse.
        for i,h in enumerate((5.788,3.882,2.295,1.304)):
            u=s*(IX+6.43-i*5.05)
            if side>0 and s<0 and i==3:
                # A missing bay keeps the stair on the east side of the
                # little apse accessible from the main south colonnade.
                pebbles(t,u+1.63,-9.03,14,.367)
                continue
            wall_bay(t.sub(0,-9.),b.sub(0,-9.),u,5.011,h,False)
            if i==0:overgrown(t,u,-8.539,h+.098,scale=1.035,variant=(side+s)%3)



def lifting(t,b):
    """A small bay of older pavement, exposed where slabs have been lifted."""
    import east_tesserae
    for i in (-1,1):
        for j in (-1,1):
            # Several individual pieces, turned back from the repair opening.
            f=t.sub(i*2.167,j*.868,a=i*j*9.)
            f.box('PalatineVein',0,0,.032,1.18,1.652,.096,.016,c=.84,chip=.883)
            t.slab('Limestone',.828*i,j*2.192,.146,1.641,1.208,.164,.019,c=.834)
    east_tesserae.lay(t,0,0,.024)
    for s in (-1,1):
        f=t.sub(s*1.739,0,a=s*90.)
        f.box('Rubble',0,.107,-.011,3.307,.044,.034,c=.736)
        for j in range(7):
            f.box('OldBrick',j*.47-1.421,.058,-.014,.443,.193,.091,.021,chip=.813,c=.749)
    rack=t.sub(-3.101,-1.874,a=-21.)
    g=b.sub(-3.101,-1.874,a=-21.)
    for s in (-1,1):
        rack.box('PalaceOak',s*.961,0,0,.21,1.123,.254,.018,c=.736)
        rack.beam('TideCedar',(s*.932,-.513,0),(s*.932,.408,1.683),.143,.123)
        rack.box('Cedar',s*.932,.43,.032,.126,.133,1.756,.018,c=.731,grain=3)
    for j in range(4):
        rack.slab('PalatineVein',0,.03,.406+j*.176,2.046-j*.163,1.139,.162,.013,
                  c=rack.rng.uniform(.663,.843),chip=.779,offset=True)
    g.box('Collision',0,0,0,2.028,1.173,1.153)
    rack.box('Wood',0,.139,.999,.685,.156,.179,.011,c=.841)
    rack.rod('Cedar',(.063,-.456,1.006),(.063,.181,1.071),.033,n=9)
    t.instance('ReedBasket',-3.184,.776,0.,a=173.,k=1.05,limit=46.)
    t.instance('Jar',-2.969,1.332,.012,a=61.,k=.912,limit=63.)
    for j in range(11):
        f=t.sub(-3.168+t.rng.uniform(-.15,.15),.777+t.rng.uniform(-.12,.12),.253,
                a=t.rng.uniform(-180,180))
        f.box('Proconnesian',0,0,0,.115,.156,.057,.013,c=.77,chip=.624)


def crown(p,q):
    """Only the spring of the former apsed range. Enter from the north."""
    t=p.sub(0,33.26)
    b=q.sub(0,33.26)
    for s in (-1,1):
        wall_bay(t.sub(s*6.34,2.118,a=s*90.),b.sub(s*6.34,2.118,a=s*90.),
                 0.,4.236,1.122 if s<0 else 2.698)
    for j in range(14):
        a=(j+.5)*pi/14.
        w=pi*6.34/14.
        x,y=cos(a)*6.34,sin(a)*6.34+4.221
        k=t.sub(x,y,a=a*180/pi+90)
        g=b.sub(x,y,a=a*180/pi+90)
        h=(1.798+1.11*cos(3.64*a)+.579*sin(1.702*a))
        wall_bay(k,g,0,w+.008,h)
        if j%3==0:
            foliage(k,0,.717,.008,10,1.831,.767)
            pebbles(k,0,-.644,9,.626)
        if h>2.55:overgrown(k,-.16,.433,h+.119,scale=.624,variant=j%3)
    t.drum('RedMarble',0,4.205,.019,3.189,.049,42,c=.797)
    t.drum('PalatineVein',0,4.205,.064,2.94,.039,42,c=.88)
    for j in range(8):
        k=t.sub(0,4.205,a=j*45.)
        k.drum('Giallo',0,2.013,.101,.678,.017,16,c=.831)
        k.drum('Porphyry',0,2.013,.115,.563,.014,16,c=.825)
    t.drum('Verde',0,4.205,.097,1.281,.031,24,c=.826)
    # The route round the east shoulder of the apse goes to the Triconch.
    for s in (-1,1):
        u=s*10.635
        for i in range(3):
            t.box('Verde',u+i*.293,3.444,.011,.143,11.612,.025,c=.731)


def ground(p,q):
    # Four stretches of marble bedding with repairs. The garden paths meet
    # the old portico between half-buried and missing shafts.
    for side in (-1,1):
        t=p.sub(0,side*IY)
        for i in range(22):
            for j in range(6):
                u=(i-10.5)*1.67
                v=(j+.5)*1.466*side
                t.slab('Proconnesian' if (j+i)%8 else 'PalatineVein',u,v,.024,
                       1.661,1.452,.127,.013,c=p.rng.uniform(.776,.93),chip=.643,offset=True)
        for i in range(32):
            for j in range(5):
                x=side*(IX+.89+j*1.757)
                y=(i-15.5)*1.502
                if side<0 and -13.61<y<-5.79:continue
                p.slab('Pavonazzetto' if i%12==7 else 'Proconnesian',x,y,.023,
                       1.749,1.493,.119,.011,c=p.rng.uniform(.754,.944),chip=.687,offset=True)
    lifting(p.sub(-23.066,-9.622),q.sub(-23.066,-9.622))
    for x in (-15.264,15.264):
        for j,y in enumerate((-17.574,-7.575,9.517,17.878)):
            garden(p,q,x,y,1.737,'Fig' if j%2 else 'GroveCypressLean',0.,
                   scale=.714+.13*(j%2),num=j if x>0 else j+4)
            if j%2:
                pebbles(p,x,y-1.629,8,.783)
                foliage(p,x-1.486,y-.743,.006,13,1.327,1.198)
    # One modest restored trough beside a ruined court. The principal
    # fountain still lies downhill, by the Sigma.
    import east_garden_plants
    east_garden_plants.reflecting_pool(p.sub(0.,3.414))
    coping(p,q,-11.304,2.,.012,3.031,.641,90.)
    coping(p,q,11.304,2.,.012,3.031,.641,90.)
    for i in (-1,1):
        for j in (-1,1):
            pot(p,i*11.26,2.+2.281*j,.004,'iris',yaw=39*i+64*j,scale=1.134)
        foliage(p,i*10.32,-18.64,.009,10,1.31,1.677)
        p.slab('Giallo',i*8.644,3.414,.007,.181,16.942,.042,c=.753)
        p.slab('Verde',i*8.862,3.414,.008,.134,17.321,.043,c=.804)
    for i in range(3):
        x=12.669-3.027*i
        coping(p,q,x,-19.378,.016,2.829,.585)
    for i in (-1,1):
        for j,y in enumerate((-25.,-11.5,18.7,32.273)):
            bed(p,q,34.516*i,y,0.,5.07,10.544,26+j+2*i,
                'high' if (j+i)%2 else 'olive')
        bed(p,q,i*9.575,-13.118,0.,6.219,7.786,18+i,'olive',front=True)
        bed(p,q,i*9.779,16.665,0.,5.16,7.127,19-i,'high',front=True)
        bed(p,q,12.49*i,-39.338,0.,3.59,13.7,54+i,'olive',a=90.)
    # Dislodged flooring at the old lime kiln. Leave both diagonals open.
    from palace_terraces import shelter
    shelter(p,q,-18.72,39.958,depth=4.52)
    coping(p,q,-18.759,40.641,.021,4.488,.612)
    for j in range(3):
        pot(p,-22.98+j*.73,42.962,.002,'herbs',yaw=18.*j,scale=1.08)
    p.instance('Handcart',27.884,-38.761,.015,a=18.,k=.932,limit=116.)
    q.box('Collision',29.17,-37.861,.0,3.259,1.865,1.292)


def build(world):
    core_template()
    with pair('PeristyleWalk') as (p,q):
        deck(p,q,25.,107.,355.5,446.,Z,-16.73,'PaleFlags',n=((65.,6.),),
             w=((360.4,7.),(410.,6.)),e=((405.,6.),),s=((76.,6.),))
        stair=travel(p,q,(16.,360.4,-.76),(25.,360.4,Z),6.6,base=-6.78)
        exedra(p,q,28.71,360.4,Z,6.02,90.,2.71)
        # Turn the repaired facade towards the gardeners' stair.
        for y,d in ((378.57,45.697),(427.12,37.5)):
            cornice(p,107.,y,Z,d,-90.,10.176)
        cornice(p,48.914,446.,Z,47.81,0.,6.874,2)
        cornice(p,93.,446.,Z,27.853,0.,9.96,1)
    with pair('MosaicCorridor',Z) as (p,q):
        for s in (-1,1):
            corridor(p.sub(X,Y),q.sub(X,Y),s)
            portico(p.sub(X,Y),q.sub(X,Y),s)
        crown(p.sub(X,Y),q.sub(X,Y))
    with pair('LiftedPavement',Z) as (p,q):
        ground(p.sub(X,Y),q.sub(X,Y))
    return dict(datum=Z,size=[2*HX,2*HY],gallery=9.,centre=[X,Y],
                exposed=[X-23.066,Y-9.622,Z+.024],stair=stair)
