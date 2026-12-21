"""Stores and labour on the two sides of the imperial landing.

An invented working day, not a claim that the individual jobs are documented.
The equipment is fitted to the same resident clips as the district workshops.
Keep the axial stair, the service door and a 3.1 m through lane unencumbered.
"""
from math import cos, pi, sin, tau
import struct

import stonework as sw
from mason import Frame
from city_cast import HOIST, WORK, role
from dockhands import BARREL_Y, RIM, pack
from monastery_front_work import bowl, cask, scales, sheet, vessel
from palace_mason import lantern
from shorework import bale
from squarefolk import DECK
from wharf import coil
import shore_fishing_gear as fishing

from boukoleon_ships import crates, jar
from marmara_site import ANGLE, QUAY, world

WARD='Boukoleon landing'
LIFT=-56.28
AXLE,BASE,EYE,TRAVEL=7.31,.267,1.163,5.36
LOADING=BASE+TRAVEL+.091
TALLY=-46.47
ROLLER=3.278
HOOPS=-35.68
REST=36.79
LOFT=54.18


def table(p,q,x,y,w,d=.61,h=.819):
    p.box('OakTar',x,y,h-.147,w-.081,d-.068,.113,.01,c=.57,grain=1)
    for a in (-1,1):
        for b in (-1,1):
            p.box('TideOldDoor',x+(w*.5-.081)*a,y+(d*.5-.081)*b,-.008,
                  .086,.086,h-.081,.009,c=.734,grain=3)
        p.box('TideCedar',x+(w*.5-.081)*a,y,.127,.061,d-.052,.089,.007,c=.75,grain=2)
    for i in (-1,0,1):
        p.slab('TideCedar',x,y+i*d/3,h,w,d/3-.006,.068,.007,c=.826-i*.07,grain=1)
    q.box('Collision',x,y,-.021,w-.02,d-.02,h+.019)


def box(p,q,x,y,w=.98,d=.68,h=.489,z=0.):
    crates(p,x,y,z,w,d,h)
    q.box('Collision',x,y,z-.009,w,d,h+.029)


def shade(p,q,cloth):
    """Portable trestles stand clear of the masonry arcade."""
    for x in (-2.05,2.05):
        for y,h in ((1.62,2.95),(3.16,2.61)):
            p.box('TideOldDoor',x,y,-.031,.122,.122,h+.086,.01,c=.691,grain=3)
            q.box('Collision',x,y,-.021,.124,.124,h+.089)
            for z in (.09,h-.214,h+.017):
                p.box('Iron',x,y,z,.136,.136,.049,.004,c=.677)
            p.beam('TideCedar',(x,y,h-.531),(x*.768,y,h-.087),.095,.098,c=.713)
        p.beam('TideCedar',(x,1.544,2.94),(x,3.272,2.559),.098,.119,c=.837)
    for y,z in ((1.621,2.878),(3.162,2.528)):
        p.box('TideCedar',0,y,z,4.291,.103,.107,.012,c=.775,grain=1)
    # A low catenary between the end frames. Cut the individual hems.
    def point(u,v):
        z=3.059-.369*v-.169*sin(pi*v)-.061*sin(pi*u)*sin(pi*v)
        return (u-.5)*4.33,1.531+1.773*v,z+.017*cos(32*pi*u)
    for i in range(16):
        a,b=i/16.,(i+1)/16.
        material=cloth if i in (0,2,3,7,8,12,13,15) else 'OiledCloth'
        for j in range(8):
            c,d=j/8.,(j+1)/8.
            pts=[(a,c),(b,c),(b,d),(a,d)]
            top=[point(u,v) for u,v in pts]
            uv=[(u*5.,v*2.) for u,v in pts]
            sheet(p,material,top,.944,uv)
        x,y,z=point(a,1.)
        u,_,_=point(b,1.)
        hem=[(x,y,z),(u,y,z),(u,y,z-.119),((u+x)/2,y+.025,z-.176),(x,y,z-.119)]
        sheet(p,material,hem,.83)
        p.rod('OakGold',(x,y,z),(u,y,z),.015,n=6,c=.819)
    p.box('TideCedar',-1.804,2.463,2.669,.596,.091,.079,.007,c=.782)
    lantern(p,-1.581,2.463,2.669,.311,.71,power=67,reach=446)


def curing(p,q):
    """Split cure racks, salt in a stave cask and a fresh catch by the pans."""
    for x in (-1.997,1.997):
        p.drum('TideOldDoor',x,1.685,-.011,.076,2.519,n=9,b=.013,c=.694)
        q.drum('Collision',x,1.685,-.011,.079,2.519,n=8)
        for h in (1.41,2.241):
            for i in range(4):
                p.ring('Hawser01',x,1.685,h+.034*i,.094,.021,12,5,c=.749)
    for j,z in enumerate((1.472,2.298)):
        p.rod('TideCedar',(-2.15,1.734,z),(2.15,1.734,z),.048,n=10)
        for i in range(11):
            x=(i-5)*.333+.079*j
            size=.34+.126*sin(11.*x+2.*j)**2
            top=z-.093-.112*cos(13.*x)**2
            p.rod('Rope',(x,1.742,z+.01),(x,1.797,top-.048),.007,n=5)
            fishing.fish(p.sub(x,1.797,top-.442*size,a=29.*sin(i*3.+j)),
                         size,hang=True,dry=bool(j),detail=False)
    table(p,q,-.17,1.97,2.41,.604,.732)
    for x in (-.915,-.273):
        fishing.basket(p.sub(x,2.022,.732,a=x*24),light=True)
    bowl(p.sub(.461,1.934,.732,k=1.51))
    p.drum('FH_Brine',.461,1.934,.852,.161,.033,14,top=.115)
    cask(p,p,q,1.546,2.164,1.083,True)
    p.drum('FH_Brine',1.546,2.164,.906,.237,.079,15,top=.203)
    # White patches break up the brine crust in the open barrel.
    for i in range(17):
        r=.18*(i/17.)**.5
        p.drum('FH_Brine',1.546+r*cos(2.4*i),2.164+r*sin(2.4*i),
               .971,.033,.026+.031*sin(i)**2,6,b=.005,c=.75+.22*cos(i)**2)
    cask(p,p,q,-2.846,2.166,.85,False)
    cask(p,p,q,-3.418,2.647,.711,False)
    fishing.basket(p.sub(-2.654,2.841),light=True)


def mending(p,q):
    for x in (-1.53,1.53):
        p.drum('TideCedar',x,1.884,0.,.074,2.262,9,c=.713)
        q.drum('Collision',x,1.884,0.,.079,2.262,8)
    def net(u,v):
        b=sin(pi*u)
        return 3.06*(u-.5),1.91+b*(.061+.122*sin(pi*v)),2.064-.31*b-1.251*v+.08*sin(19.*u)*v
    fishing.net(p,net,21,12,r=.0044,rope=.013)
    for j in range(10):
        fishing.cork(p,net((j+.5)/10.,0.))
        fishing.sinker(p,net((j+.5)/10.,1.))
    q.box('Collision',0.,1.951,.382,3.047,.117,1.565)
    box(p,q,1.98,2.546,.783,.671,.525)
    coil(p,1.977,2.52,.541,.21,4,218.)
    fishing.basket(p.sub(1.069,2.674),loaded=None,light=True)
    fishing.basket(p.sub(.397,2.653,a=34.),light=True)
    for x in (1.069,.397):
        q.drum('Collision',x,2.66,-.016,.208,.33,n=8)


def purchase(p):
    # Grove.cpp uses these two actor tags for a 5.36 m purchase. They are
    # controller slots, not mesh names. The local load and rope are unique.
    sling=Frame(sw.Piece('FH_BoukoleonCradle',nanite=False,df=False))
    line=Frame(sw.Piece('FH_BoukoleonPurchase',nanite=False,df=False))
    line.rod('Hawser01',(0.,0.,-1.),(0.,0.,0.),.021,n=9)
    for y in (-.295,0.,.295):
        sling.slab('TideCedar',0.,y,.091,1.406,.29,.089,.009,c=.721,grain=1)
    for x in (-.61,.61):
        sling.box('TideOldDoor',x,0.,-.038,.116,.95,.063,.007,c=.793,grain=2)
        for y in (-.411,.411):
            sling.rod('Hawser01',(x,y,-.024),(0.,0.,EYE-.072),.023,n=7)
    for x in (-.226,.226):
        for y in (-.171,.171):
            jar(sling.sub(x,y,.094,a=18.+x*22),.793,.78+x*.29)
    for s in (-1,1):
        sling.box('TideCedar',0.,s*.351,.091,.962,.056,.209,.012,c=.713,grain=1)
        sling.box('TideCedar',s*.453,0.,.091,.057,.685,.196,.008,c=.733,grain=2)
    sling.drum('Bronze',0.,0.,EYE-.16,.067,.164,n=10,b=.009,c=.82)
    for i in range(3):
        sling.ring('Rope',0.,0.,EYE-.133+.042*i,.07,.02,12,6)
    length=AXLE-BASE-EYE
    assert length>TRAVEL+.33
    p.instance(sling.mesh.save(False),0,0,BASE,static=False,limit=228.,style='ManganaSling')
    p.instance(line.mesh.save(False),0,0,AXLE,k=(1.,1.,length),
               static=False,limit=228.,style='ManganaCable')


def receiving(p,q):
    """An upper timber stage accepts the sling without cutting a palace window."""
    for y in (-.626,.626):
        p.box('TideOldDoor',-3.927,y,-.015,.156,.154,LOADING+1.132,.012,c=.786,grain=3)
        q.box('Collision',-3.927,y,-.015,.156,.154,LOADING+1.132)
        p.box('TideWood',-2.412,y,LOADING-.281,3.216,.161,.192,.013,c=.833,grain=1)
        p.beam('TideCedar',(-3.923,y,2.683),(-1.047,y,LOADING-.159),.126,.116,c=.8)
        p.beam('TideCedar',(-1.016,y,2.692),(-3.914,y,LOADING-.159),.131,.121,c=.749)
        for z in (.281,2.593,LOADING-.297):
            p.box('Iron',-3.927,y,z,.176,.182,.077,.006,c=.699)
        for z in (.406,.964):
            # Keep an opening in front of the ladder.
            for a,b in ([(-3.93,-.984)] if y<0 else [(-3.93,-3.229),(-2.575,-.984)]):
                p.box('TideCedar',(a+b)*.5,y,LOADING+z,b-a,.082,.076,.006,c=.82,grain=1)
                q.box('Collision',(a+b)*.5,y,LOADING+z,b-a,.082,.076)
    for i in range(7):
        p.slab('TideCedar',-2.424,(i-3)*.209,LOADING,3.126,.201,.108,.009,
               c=.715+.054*(i%4),grain=1)
    q.box('Collision',-2.424,0.,LOADING-.181,3.119,1.446,.181)
    for x in (-3.229,-2.575):
        p.beam('TideOldDoor',(x,.839,-.006),(x,.633,LOADING+1.121),.078,.081,c=.693)
    for i in range(19):
        z=(i+.58)*.301
        y=.839-.206*z/(LOADING+1.121)
        p.rod('TideCedar',(-3.231,y,z),(-2.572,y,z),.031,n=9,c=.754)
    q.box('Collision',-2.902,.748,-.023,.718,.115,LOADING-.021)
    box(p,q,-3.412,-.023,.684,.737,.441,LOADING)
    for x in (-3.559,-3.271):
        jar(p.sub(x,-.017,LOADING+.464,a=90.),.661,.804)
    for y in (-.221,.239):
        jar(p.sub(-2.672,y,LOADING,a=y*84.),.8,.726)
        q.drum('Collision',-2.672,y,LOADING-.009,.152,.603,n=8)


def gantry(p,q):
    """A twin sheave lift with a separate rope in each of the hauler's hands."""
    p,q=p.sub(0,2.369),q.sub(0,2.369)
    # Keep the floor under the cradle inaccessible even when the load rises.
    p.slab('TideOldDoor',0,0,.156,1.704,1.28,.171,.019,c=.69,grain=2)
    q.box('Collision',0,0,-.03,1.697,1.261,1.21)
    for x in (-.98,.987,3.042):
        p.box('TideCedar',x,0,AXLE+.227,.192,1.559,.191,.017,c=.817,grain=2)
    for y in (-.626,.626):
        for x in (-.98,.987,3.042):
            p.box('TideOldDoor',x,y,-.019,.182,.184,AXLE+.391,.012,c=.796,grain=3)
            q.box('Collision',x,y,-.019,.182,.184,AXLE+.391)
            p.box('TideCedar',x,y,.016,.214,.215,.358,.011,c=.727,grain=3)
            for h in (.226,1.239,3.35,5.47,AXLE-.162):
                p.box('Iron',x,y,h,.206,.208,.094,.012,c=.742)
        for i,h in enumerate((.834,3.49,5.647,AXLE+.038)):
            p.box('TideCedar',0.,y,h,2.075,.136,.162,.012,c=.747,grain=1)
            if i:
                p.box('TideCedar',2.04,y,h,2.058,.136,.162,.012,c=.747,grain=1)
                p.beam('TideWood',(.998,y,h-1.109),(1.983,y,h),.117,.12,c=.684)
                p.beam('TideWood',(3.048,y,h-1.109),(2.134,y,h),.117,.12,c=.684)
        p.beam('TideOldDoor',(-.92,y,1.),(1.013,y,3.49),.109,.119,c=.718)
        p.beam('TideCedar',(1.013,y,3.49),(-.92,y,5.661),.113,.116,c=.74)
        p.beam('TideOldDoor',(-.92,y,5.648),(1.012,y,AXLE+.033),.114,.118,c=.728)
        p.box('TideCedar',1.021,y,AXLE+.227,4.633,.193,.204,.012,c=.745,grain=1)
    for x in (-.98,.987):
        p.box('TideCedar',x,0.,.871,.154,1.362,.172,.007,c=.748,grain=2)
        q.box('Collision',x,0.,.812,.158,1.372,.174)
    radius=.206
    grip=1.738
    # One tangent leads to the moving cradle. The other divides at the
    # knot into the two 32 mm lines held by the CrewHauler clip.
    for x in (radius,grip-radius):
        p.rod('Iron',(x,-.751,AXLE),(x,.751,AXLE),.047,n=11)
        p.rod('TideCedar',(x,-.126,AXLE),(x,.126,AXLE),radius-.01,n=16,c=.746)
        for s in (-1,1):
            p.rod('OakTar',(x,s*.096,AXLE),(x,s*.119,AXLE),radius+.014,n=16)
        for i in (range(6,12) if x==radius else range(6)):
            def edge(j):
                a=pi*j/12.
                return x+radius*cos(a),0.,AXLE+radius*sin(a)
            p.rod('Hawser01',edge(i),edge(i+1),.021,n=8)
    p.rod('Hawser01',(radius,0.,AXLE+radius),(grip-radius,0.,AXLE+radius),.021,n=8)
    p.rod('Hawser01',(grip,0.,1.801),(grip,0.,AXLE),.021,n=8)
    for s in (-1,1):
        for start,end in (((0.,.528),(.11,.752)),((.11,.752),(.11,1.535)),
                          ((.11,1.535),(0.,1.801))):
            p.rod('Hawser01',(grip,s*start[0],start[1]),(grip,s*end[0],end[1]),.016,n=8)
    p.rod('Hawser01',(grip,0.,.528),(1.499,.219,.022),.021,n=8)
    coil(p,1.416,.229,.006,.18,4,172.)
    purchase(p)
    receiving(p,q)
    lantern(p,2.608,.647,3.488,.714,.836,power=108,reach=608)
    box(p,q,-2.351,.198,1.212,.719,.54)
    for j in range(3):
        jar(p.sub(-2.744+j*.391,.163,.564,a=23*j),.81,.741+.081*j)
    cask(p,p,q,-3.5,-.196,1.103,False)
    cask(p,p,q,-4.272,.237,.881,False)


def lockup(p):
    """The clerk's striped linen shutter and its separate rigid lower spar."""
    cloth=Frame(sw.Piece('FH_BoukoleonStoreBlind',nanite=False,df=False))
    bar=Frame(sw.Piece('FH_BoukoleonStoreRail',nanite=False,df=False))
    for i in range(20):
        mat='MilkCloth' if i in (2,3,9,10,16,17) else 'WardMarmaraCloth'
        cloth.box(mat,(i-9.5)*.196,.008*(i%2),-1.51,.197,.012,1.51,c=.767+.061*(i%3),grain=3)
    for z in (-.094,-1.462):
        cloth.box('ReefBand',0.,.021,z,3.929,.016,.039,c=.781)
    bar.box('TideOldDoor',0.,0.,-.088,3.942,.076,.082,.008,c=.75,grain=1)
    for x in (-1.679,0.,1.679):
        bar.box('Bronze',x,0.,-.092,.056,.093,.086,.005,c=.749)
    # The moving panel hangs just beyond both triangular roof braces.
    for x in (-2.05,2.05):
        p.box('Bronze',x,3.254,2.437,.089,.185,.116,.009,c=.77)
    p.rod('OakGold',(-2.054,ROLLER,2.495),(2.054,ROLLER,2.495),.058,n=10)
    for piece,tag in ((cloth,'QuayBlind'),(bar,'QuayBar')):
        p.instance(piece.mesh.save(False),0.,ROLLER,2.442,limit=142.,static=False,style=tag)


def accounts(p,q):
    shade(p,q,'Indigo')
    lockup(p)
    table(p,q,0.,2.865,3.964,.513,.889)
    p.box('TideCedar',0.,3.075,-.01,3.989,.069,.737,.007,c=.699,grain=1)
    for x in (-1.796,-.86,0.,.86,1.796):
        p.box('Bronze',x,3.113,.092,.036,.026,.647,.004,c=.711)
    # A balance and tied record rolls sit clear of the closing shutter.
    p.rod('TideCedar',(.421,2.801,.863),(.421,2.801,1.813),.034,n=9)
    p.rod('TideCedar',(.393,2.801,1.784),(1.419,2.801,1.784),.033,n=9)
    p.beam('TideCedar',(.426,2.8,1.493),(.719,2.8,1.786),.051,.051,c=.804)
    scales(p.sub(.994,2.801,1.767))
    for j in range(7):
        x=-1.63+.106*j
        p.rod('Flax',(x,2.739,.943),(x,3.012,.943),.054,n=10,c=.733+.036*j)
        p.rod('RedCord',(x,2.861,.943),(x,2.896,.943),.056,n=10)
        p.rod('ReefBand',(x,3.012,.943),(x,3.021,.943),.029,n=9)
    bowl(p.sub(-.024,2.863,.89))
    for j in range(12):
        p.drum('DullGold',.071*j-.77,2.876+.087*sin(3*j),.89,.039,.009*(1+j%5),n=10)
    box(p,q,3.311,2.021,1.223,.803,.542)
    box(p,q,3.381,2.002,.892,.606,.363,.583)
    for x in (-3.447,-2.94):
        for y in (1.918,2.43):
            jar(p.sub(x,y,a=43.*x+18*y),1.053,.719+.028*int(4*y))
    q.box('Collision',-3.19,2.16,-.013,.853,.911,.778)


def hoopbench(p,q):
    """The mallet drives a loose hoop down around a former on a pedestal."""
    x,y=0.,2.89-BARREL_Y
    p.drum('TideOldDoor',x,y,-.009,.183,RIM-.055,n=12,top=.114)
    p.drum('TideCedar',x,y,RIM-.112,.328,.075,n=16,b=.011)
    p.drum('Wood',x,y,RIM-.038,.22,.033,n=18,b=.005)
    p.ring('Iron',x,y,RIM-.018,.243,.018,n=24,sides=8)
    q.drum('Collision',x,y,-.02,.125,RIM-.045,n=10)
    q.drum('Collision',x,y,RIM-.117,.316,.117,n=14)
    for i in range(4):
        p.ring('Iron',-1.09,2.684,.022+.043*i,.253,.021,n=20,sides=6)
    for i,(a,b,k) in enumerate(((1.624,2.19,1.),(2.468,2.648,.898),(2.546,1.953,.959),
                                (-1.177,1.891,.824),(-1.968,2.272,1.089))):
        cask(p,p,q,a,b,k,i==0)
    box(p,q,-3.282,2.173,1.031,.736,.497)
    for i in range(7):
        a=-3.666+.134*i
        p.beam('TideCedar',(a,1.836,.527),(a+.026,2.489,.55),.112,.039,
               c=.688+.024*i)
    coil(p,3.433,2.56,.014,.302,4,128.)


def provisions(p,q):
    # A water stand at one end and the stores of the on-duty guard at
    # the other. Match the copper jug and packet to the porters' loads.
    cask(p,p,q,-1.482,2.284,1.111,False)
    cask(p,p,q,-2.301,2.054,.89,False)
    table(p,q,0.,2.091,1.731,.694,.743)
    for i in (-1,1):
        vessel(p.sub(i*.461,2.091,.743,i*13.,1.36),'UmberBronze',2)
    bowl(p.sub(.056,2.247,.743))
    for j in range(3):
        jar(p.sub(1.418+.481*j,2.189,a=j*31),.927,.713+.051*j)
    q.box('Collision',1.882,2.189,-.011,1.379,.433,.717)


def wait(p,q):
    shade(p,q,'ReefBand')
    # The hips of the two passengers stay at the height of the seat,
    # even when the shade empties for the evening watch.
    p.slab('TideCedar',0.,2.137,DECK,2.834,.413,.071,.011,c=.795,grain=1)
    for x in (-1.191,1.191):
        p.box('TideOldDoor',x,2.112,-.007,.129,.326,DECK-.062,.008,c=.691,grain=3)
        p.box('Iron',x,2.112,.298,.143,.339,.048,.004,c=.717)
    # The rail carries the hips 5 cm behind the figure's root. Leave
    # the floor directly under the legs at the unbroken walking datum.
    q.box('Collision',0.,2.112,-.014,2.832,.33,DECK+.014)
    fishing.basket(p.sub(1.661,2.569,k=.931),loaded='goods',light=True)
    box(p,q,-3.426,2.347,1.214,.882,.681)
    box(p,q,-3.568,2.32,.81,.737,.483,.72)
    bale(p,q,3.069,2.24,k=3)
    bale(p,q,4.099,2.17,k=5)
    bale(p,q,3.643,2.15,z=.582,k=4)


def loft(p,q):
    shade(p,q,'WardMarmaraCloth')
    table(p,q,-.561,1.952,2.327,.77,.842)
    for j in range(3):
        for k in range(2):
            pack(p.sub(-1.268+.561*j,2.064,.957+.231*k,12.-j*8))
    # Several dyed sailcloth bolts, one opened for a closer inspection.
    for i,m in enumerate(('Indigo','Flax','Saffron','WardMarmaraCloth','Mulberry','MilkCloth')):
        x=.984+(i%3)*.308
        y=1.916+(i//3)*.398
        h=1.443+.181*sin(9.4*i)
        p.drum('TideCedar',x,y,.011,.059,h+.094,n=10)
        p.drum(m,x,y,.042,.132,h,n=14,c=.876,b=.014)
        for z in (.33,h-.237):
            p.ring('Hawser01',x,y,z,.131,.014,n=13,sides=5)
    q.box('Collision',1.293,2.103,-.018,.869,.673,1.552)
    bale(p,q,3.283,2.336,k=1)
    bale(p,q,4.351,2.389,k=2)
    bale(p,q,3.838,2.374,z=.586,k=3)
    box(p,q,-3.395,2.18,1.342,.831,.65)
    for j in range(2):
        pack(p.sub(-3.69+j*.589,2.241,.822,14-24*j))


def spars(p,q):
    # Lash the spare lateen yard to two oak trestles for the level check.
    table(p,q,-.61,1.989,3.83,.724,.662)
    for i in range(3):
        y=1.78+.203*i
        p.rod('TideCedar',(-3.014,y,.734),(1.657+i*.329,y,.734),.079,
              n=10,c=.861-.078*i,end=.76)
        for x in (-2.21,.991):
            p.rod('Hawser01',(x,y,.734),(x+.051,y,.734),.081,n=9)
    box(p,q,3.069,2.477,1.341,.769,.639)
    coil(p,3.118,2.404,.665,.202,4,-11.)
    coil(p,2.041,2.964,.003,.193,5,173.)
    cask(p,p,q,-3.731,2.357,1.,True)
    for i in range(5):
        a=cos(i*tau/5.)
        b=sin(i*tau/5.)
        p.rod('TideWood',(-3.731+.093*a,2.357+.092*b,.643),
              (-3.731+.352*a,2.357+.31*b,1.753+.171*a),.041,n=8)


def stacks(p,q):
    """Leave the open stretch of coping in front of the launch free."""
    for x,y,k in ((-59.622,7.347,1.),(-58.678,7.487,.78),(-41.821,7.418,.956),
                  (-18.093,7.15,.842),(24.313,7.371,1.048),(23.48,7.512,.887),
                  (47.171,7.23,1.03),(65.457,7.31,.921),(94.089,7.662,.762)):
        cask(p,p,q,x,y,k,False)
    for x,y in ((-57.772,7.369),(-42.851,7.328),(28.126,7.352),
                (48.272,7.349),(64.462,7.422),(93.031,7.252)):
        box(p,q,x,y,.945,.786,.471)
        if x<0 or x>60:
            pack(p.sub(x-.166,y+.054,.618,a=15.))
        else:
            coil(p,x,y,.503,.237,4,-34.)
    for i in range(3):
        bale(p,q,89.44+i*1.126,7.34,k=i)
    bale(p,q,90.023,7.332,z=.576,k=3)
    box(p,q,-95.148,7.394,1.261,.851,.418)
    for i in range(4):
        fishing.fish(p.sub(-95.68+i*.248,7.358,.503,a=84.+i*5),.457,88.,detail=False)
    for i in range(3):
        fishing.basket(p.sub(-94.053+i*.532,7.317,a=i*17.),light=True)
    q.box('Collision',-93.512,7.321,-.009,1.456,.433,.317)


def build(city):
    from marmara_site import station
    if 'FH_Cured' not in sw.surfaces:
        fishing.materials()
    for key in ('FH_Cured','FH_Gill','FH_Brine','FH_Twine'):
        city['materials'].setdefault(key,sw.surfaces[key])
    stages=(('Cure',-94.13,curing),('NetRack',-74.91,mending),
            ('CargoLift',LIFT,gantry),('Tally',TALLY,accounts),
            ('Hoops',HOOPS,hoopbench),('Rations',-18.37,provisions),
            ('Waiting',REST,wait),('Loft',LOFT,loft),
            ('Spars',74.037,spars),('Loads',0.,stacks))
    for label,x,draw in stages:
        with station(label) as (p,q):
            draw(p.sub(x,0.,QUAY),q.sub(x,0.,QUAY))
    return dict(stations=len(stages),lift=world(LIFT,2.369,QUAY+BASE),
                travel=TRAVEL,blind=world(TALLY,ROLLER,QUAY+2.442))


def add(street):
    """Append after the palace cast. Preserve the route indices and lamp list."""
    first=len(street.records)

    def post(key,name,x,y,a,talk=False,day=True,job=0,seated=False,z=0.):
        street.add(WARD,key,name,[world(x,y,QUAY+z)],facing=ANGLE+a,sun=day,
                   talk=talk,clearance=.299)
        row=street.visits.visits[-1]
        # The height of the seat, grip or mallet must not be randomised.
        struct.pack_into('<ff',row,32,1.,0.)
        if seated:
            assert not talk and not job
            struct.pack_into('<i',row,8,int(day)|2)
        if job:
            role(street.visits,job)
            struct.pack_into('<f',row,20,1.)

    def run(key,name,points,dwell,pace,torch=False):
        out=[(*world(x,y,QUAY),dwell[0] if i==0 else dwell[1] if i==len(points)-1 else 0.)
             for i,(x,y) in enumerate(points)]
        # Leave and return by the same route so the last leg cannot take a
        # shortcut through a counter. At either stop keep facing the load.
        street.add(WARD,key,name,out+out[-2:0:-1],sun=not torch,torch=torch,clearance=.32)
        row=street.visits.visits[-1]
        struct.pack_into('<f',row,20,pace)
        struct.pack_into('<ff',row,32,1.,dwell[0])

    post('inspect curing fish','Widow',-95.11,2.949,-6.,True)
    post('haggle over a share','Seller',-93.81,2.95,187.,True)
    post('keep the west moorings','GardenGuard',-97.453,7.317,31.,day=False)
    post('offer fresh catch','Potter',-91.572,7.24,171.)
    post('clear scales from nets','YardSweep',-76.686,2.669,-3.,job=WORK)
    post('haul oil above the stores','CrewHauler',LIFT+2.158,2.369,180.,job=HOIST)
    post('take the upper delivery','Attendant',LIFT-1.564,2.369,4.,True,z=LOADING)
    post('enter the landing dues','CrewForeman',TALLY-.56,1.937,90.,job=WORK)
    post('inspect the returned jars','CourierClerk',TALLY-4.657,2.711,-14.)
    post('shape a loose hoop','DockCooper',HOOPS,2.89,-90.,job=WORK)
    run('bring wool from the launch','BalePorter',
        [(-56.251,7.41),(-53.47,7.209),(-49.331,7.1),(-46.14,7.241),(-44.169,7.378)],
        (6.31,8.219),.943)
    run('fill the copper jugs','WaterCarrier',
        [(-30.28,2.497),(-27.842,2.383),(-24.092,2.258),(-21.809,2.176)],(7.14,10.37),.934)
    run('light the west landing','Wayfarer',
        [(-37.217,7.122),(-32.06,7.329),(-25.646,7.487),(-19.378,7.124)],(6.32,4.083),.874,True)

    post('receive the packet','WatchCaptain',38.58,7.171,96.,day=False)
    post('request an audience','SilkPetitioner',40.043,7.233,166.,True)
    post('wait under the red shade','CourtyardElder',REST-.509,2.294,90.,seated=True)
    post('keep a place for the family','CourtyardGuest',REST+.527,2.294,90.,seated=True)
    post('assess the awning cloth','Dyer',LOFT-.372,2.958,163.,True)
    post('count the rolled canvas','Spinner',LOFT-1.392,2.977,-14.)
    post('level a spare yard','CrewSurveyor',73.49,2.973,-90.,job=WORK)
    post('check the outer bales','Cloth',88.092,7.104,8.,True)
    post('guard the east stores','PalaceGuard',96.115,7.153,146.,day=False)
    run('fetch a sealed warrant','Courier',
        [(17.423,2.177),(21.018,2.356),(27.284,2.721),(32.002,2.479)],(3.45,6.72),1.08)
    run('fetch baskets for the dyer','FH_StoreCarrier',
        [(49.581,7.346),(54.162,7.104),(57.046,7.048),(63.032,7.328)],(4.31,8.27),.966)
    run('set the east watch','Clerk',
        [(66.935,7.299),(71.442,7.421),(75.381,7.193),(78.393,7.116)],(3.583,6.281),.912,True)
    return [r['task'] for r in street.records[first:]]
