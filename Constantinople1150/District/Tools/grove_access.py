"""The public walking loop from the dyers' bend to the upper market.

The two lanes use preserved cross sections of the city's existing road and
parapet. Heights include the promenade's 12 mm finish allowance. All the
street furniture, gate and retaining works here are invented for play.
"""
from math import atan2, degrees, dist, pi, sin
from itertools import pairwise
import numpy as np

from grove_site import X, Y, Z, FRONT, LEFT, UPPER, TERRACE, junction
from grove_paths import street, walks, branches
from headland_plan import LEVEL
from mason import Frame
from stonework import Piece, lamp, emit, OUT, place, stop

N = 80
WIDTH = 4.24
FLIGHTS, STEPS, RUN = 5, 18, .486
RISE = (LEVEL-Z)/(FLIGHTS*STEPS)
REST = (LEFT-TERRACE)/FLIGHTS-STEPS*RUN


def deck(t,u=0.,h=0.):
    """Signed transverse position, -1..1. Mean line winds inside the rails."""
    a,b = junction()
    mid = tuple((v+w)*.5 for v,w in zip(a,b))
    yaw = max(0.,1.-t*7.)
    x0 = mid[0]+(X+street(FRONT-Y)[0]-mid[0])*t
    x0 += 2.12*sin(t*pi*2)*sin(t*pi)
    half = 2.64+(.5*(b[0]-a[0])-2.64)*yaw-.44*sin(pi*t)**2
    x = x0+u*half
    y = mid[1]+(FRONT-mid[1])*t+u*(b[1]-a[1])*.5*yaw
    z = mid[2]+(Z-mid[2])*t+u*(b[2]-a[2])*.5*yaw
    return x,y,z-.012*(1.-t)+h


def quay_path(p,q):
    def ribbon(f,m,a,b,u,v,h,tone=1.):
        # Split at half width on the first section where crossfall changes.
        f.face(m,[deck(a,u,h),deck(a,v,h),deck(b,v,h),deck(b,u,h)],tone)
    for i in range(N):
        a,b=i/N,(i+1)/N
        for u in (-1.,-.5,0.,.5):
            ribbon(q,'Collision',a,b,u,u+.5,0.)
            ribbon(p,'Rubble',a,b,u,u+.5,-.061,.726)
            ribbon(p,'WardManganaPaving' if abs(u+.25)<.5 else 'Setts',
                   a,b,u,u+.5,-.012,.61+.077*p.rng.random())
        if i%7 in (0,1) or i<7:
            blocks=5+i%2
            for j in range(blocks):
                u=-.85+j*1.7/blocks
                ribbon(p,'Steps' if (i+j)%4 else 'Blocks',a+.0002,b-.0002,
                       u,u+1.7/blocks-.005,-.003,p.rng.uniform(.568,.759))
        for sign in (-1,1):
            u=sign*.914
            ribbon(p,'Bedrock',a,b-.0002,u-.057,u+.057,.015,p.rng.uniform(.67,.83))
            l,r=deck(a,sign),deck(b,sign)
            f=p.sub(*l,degrees(atan2(r[1]-l[1],r[0]-l[0])))
            g=q.sub(*l,f.a)
            w=dist(l[:2],r[:2])
            z=r[2]-l[2]
            height=.85 if i<25 else .72 if i<62 else .52
            if i%13 in (3,4) and i>18:
                height+=.174
            def wall(finish,bt,top,depth,tone,frame=f):
                frame.profile(finish,[(-.021,bt),(w+.021,bt+z),
                    (w+.021,top+z),(-.021,top)],0,depth,tone)
            wall('Rubble',-4.941,height-.187,.477,p.rng.uniform(.583,.832))
            wall('OldBrick',height-.189,height-.053,.5,.731)
            wall('Collision',-.276,height+.058,.482,1.,g)
            f.beam('Limestone',(.003,0,height),(w-.012,0,height+z),.547,.113,
                   p.rng.uniform(.61,.784))
            if i in (2,15,27,42,54,67,78):
                f.box('Rubble',0,0,-.155,.694,.717,height+.36,.022,.737)
                f.slab('Blocks',0,0,height+.329,.787,.824,.172,.021,c=.82)
                if (i%2)==(sign==1):
                    lamp_at(*deck(a,sign,height+.325))
    for i in (17,64):
        entrance(p,q,*deck(i/N),next_point=deck((i+1)/N),wide=i==17)


def lamp_at(x,y,z):
    place('GroveBeacon',(x,y,z),0.,.732,limit=200.)
    place('GroveLantern',(x,y,z),0.,.732,limit=126.,style='Wick')
    lamp((x,y+.631,z+1.536),'Vesper',111.,643.,2240.)


def entrance(p,q,x,y,z,next_point,wide):
    """Ruined garden portal. Alternating bricks and compact ashlar imposts."""
    yaw=degrees(atan2(next_point[1]-y,next_point[0]-x))-90
    f=p.sub(x,y,z,yaw)
    g=q.sub(x,y,z,yaw)
    r=1.96 if wide else 1.755
    top=2.87 if wide else 2.59
    for sign in (-1,1):
        a=sign*(r+.414)
        f.box('Rubble',a,0,-1.48,.825,1.276,top+1.474,.026,.701)
        g.box('Collision',a,0,-.147,.908,1.311,top+.243)
        for j in range(7):
            for side in (-1,1):
                f.box('OldBrick' if j in (1,4,5) else 'Bedrock',
                      a,side*.641,j*top/7.,.805,.168,top/7.-.016,.012,
                      p.rng.uniform(.591,.886))
        for h in (.131,top-.297,top-.112):
            f.slab('Limestone',a,0,h+.121,.974,1.593,.165,.022,c=.784)
    f.arch('Rubble',0,0,top,r,1.286,.713,n=31,c=.643)
    g.arch('Collision',0,0,top,r,1.287,.786,n=20)
    for side in (-1,1):
        f.voussoirs('OldBrick',0.,side*.649,top,r-.033,.229,.514,n=29,
                    accent='Blocks',every=5,c=.85)
        f.arch('Bedrock',0.,side*.651,top,r+.52,.206,.129,n=32,c=.77)
    for k in range(-2,3):
        high=top+r+.70-k*k*.076
        f.slab('Bedrock',k*.51,0.,high,.502,1.45,.172,.019,c=.632)


def terraces():
    for i in range(FLIGHTS+1):
        start=TERRACE+((RUN*STEPS+REST)*i)
        yield max(start-REST*.5,TERRACE),min(start+REST*.5,LEFT),LEVEL-i*RISE*STEPS


def west_steps(p,q):
    """Five flights between planted landings. Each stone has its own tread."""
    f=p.sub(y=UPPER)
    g=q.sub(y=UPPER)
    w=WIDTH
    def parapet(a,b,z1,z2,side):
        u=side*(w*.5+.109)
        h=.86
        for wall,m,base,thick in ((g,'Collision',-.56,.469),(f,'Rubble',-3.65,.461)):
            wall.profile(m,[(a-.01,z1+base),(b+.01,z2+base),
                         (b+.01,z2+h),(a-.01,z1+h)],u,thick,.691)
        parts=max(2,round((b-a)/1.285))
        for j in range(parts):
            def pt(t):
                return a+t*(b-a),u,z1+(z2-z1)*t+h+.043
            f.beam('Blocks',pt((j+.007)/parts),pt((j+.991)/parts),.562,.173,
                   p.rng.uniform(.617,.813))
    for i,(a,b,z) in enumerate(terraces()):
        f.slab('Rubble',.5*(a+b),0,z-.051,b-a,w+.186,.28,c=.753)
        # Give the bottom coping a slight crown above the meeting of the two
        # ground finishes. Below a centimetre of extra rise at the threshold.
        top=z+.008 if i==FLIGHTS else z-.009
        f.slab('PaleFlags',.5*(a+b),0,top,b-a,w,.159,.007,c=.733)
        g.slab('Collision',.5*(a+b),0,z-.005,b-a,w+.07,.23)
        for sign in (-1,1):
            parapet(a,b,z,z,sign)
            if i not in (0,FLIGHTS):
                u=sign*(w*.5+.11)
                f.box('OldBrick',a,u,z-.366,.688,.738,1.527,.025,.767)
                f.slab('Limestone',a,u,z+1.316,.752,.834,.157,.013,c=.744)
                if i%2==(sign==1):
                    lamp_at(a,u+UPPER,z+1.316)
        if i==FLIGHTS:
            break
        # A single stepped section avoids coplanar internal slab walls and
        # any undercuts. The nose is 3 mm forward of the setback joint.
        profile=[(b,z-RISE*STEPS-.38),(b,z-RISE-.005)]
        for j in range(STEPS):
            h=z-RISE*(j+1)
            x=b+RUN*(j+.5)
            end=b+RUN*(j+1)+(.003 if j+1<STEPS else 0.)
            profile.append((end,h-.005))
            if j+1<STEPS:
                profile.append((end,h-.005-RISE))
            f.slab('Rubble',x,0,h-.066,RUN,w+.108,.279,c=.69)
            split=p.rng.uniform(-.747,.747)
            for lo,hi in ((-w*.5,split-.006),(split+.006,w*.5)):
                f.slab('Blocks' if j%5 else 'Steps',x-.005,(lo+hi)*.5,h-.01,
                       RUN-.006,hi-lo,.221,.016,c=p.rng.uniform(.693,.847))
        profile.append((b+RUN*STEPS,z-RISE*STEPS-.38))
        g.profile('Collision',profile,0,w+.084)
        for sign in (-1,1):
            parapet(b,b+STEPS*RUN,z,z-RISE*STEPS,sign)

def enclosure(p,q):
    """Enclose the terrace, with two openings aligned to the public lanes."""
    from grove_site import RIGHT,REAR
    frontage=deck(1.)[0]
    side=((LEFT,FRONT),(frontage-2.58,FRONT)),((frontage+2.58,FRONT),(RIGHT,FRONT))
    edges=(*side,((RIGHT,FRONT),(RIGHT,REAR)),((RIGHT,REAR),(LEFT,REAR)),
           ((LEFT,REAR),(LEFT,UPPER+WIDTH*.5)),((LEFT,UPPER-WIDTH*.5),(LEFT,FRONT)))
    for j,(a,b) in enumerate(edges):
        length=dist(a,b)
        yaw=degrees(atan2(b[1]-a[1],b[0]-a[0]))
        f=p.sub(*a,Z,yaw)
        g=q.sub(*a,Z,yaw)
        count=max(1,round(length/5.8))
        size=length/count
        for i in range(count):
            mid=size*(i+.5)
            h=(1.382 if j<2 else 1.747)+.326*sin(.71*i+j)+.245*sin(1.34*i)
            if i in (0,count-1):
                h=1.58
            h=max(h,1.145)
            g.box('Collision',mid,.217,-.215,size+.014,.495,h+.29)
            f.box('Rubble',mid,.222,-.85,size,.49,h+.715,c=.691)
            f.slab('OldBrick',mid,.22,h-.037,size,.54,.123,c=.775)
            for k in range(4):
                x=size*(i+(k+.5)/4)
                f.slab('Bedrock' if k!=1 else 'Blocks',x,.219,h+.073,size*.25-.011,.646,
                       .122,.016,c=p.rng.uniform(.687,.857))
            end=i*size
            f.box('Rubble',end,.21,-.62,.662,.701,h+.728,.014,.689)
            f.slab('Limestone',end,.211,h+.244,.79,.788,.147,.027,c=.733)


def approach_views(night):
    """Street-level inspection along the parapet and on the fourth rest."""
    prefix = 'Night' if night else 'Day'
    a,b,z = list(terraces())[4]
    return [
        stop(prefix+'Bend',263.,-327.32,-15.692,3.,165.,1.92,True,night)+[68],
        stop(prefix+'Arch',*deck(6./N),1.,85.,2.24,True,night)+[69],
        stop(prefix+'Walk',*deck(38./N),1.,95.,1.96,True,night)+[63],
        stop(prefix+'Rest',(a+b)*.5+1.84,UPPER+.31,z-.005,-9.,-142.,2.38,True,night)+[65],
    ]


def journey():
    from shore_plan import ROAD
    from coastwalk import at
    from headwalk import APPROACH,ROUND,surface
    # The starting mark matches ArrivalVoyage::Landing in the story branch.
    path=[at(*p) for p in [('Pier',19.84,41.54),('_Jetty',20.4,25.386),
          ('Dock',6.777,23.866),('_Foot',6.777,20.834),('Ramp',6.777,8.883),
          ('_Top',0.,5.991),('Postern',0.,0.,.024),('_Court',0.,-9.343)]]
    path.extend(('_Road%02d'%i,x,y,z-.012)
                for i,(x,y,z) in enumerate(reversed(ROAD[6:])))
    x,y,z=deck(0.)
    path.extend([('Fork',x,y-5.,z),('_Dyers',x,y,z)])
    path.extend((('Portal%02d' if i in (12,60) else '_Wall%02d')%i,*deck(i/N))
                for i in range(4,N+1,4))
    path.extend((('Cypress' if i==-50 else '_Lane'+str(-i)),X+street(i)[0],Y+i,Z)
                for i in range(-95,0,5))
    path.append(('Crypt',X,Y-.76,Z))
    path.extend(('_Burial%02d'%i,X+a,Y+b,Z)
                for i,(a,b) in enumerate(list(branches())[0][:8]))
    path.extend((('_Return%02d'%i if i!=4 else 'Grove'),X+a,Y+b,Z)
                for i,(a,b) in enumerate(reversed(walks()[-1][:-1])))
    for i,(a,b,z) in enumerate(reversed(list(terraces()))):
        path.append(('Ascent' if not i else '_Rest%02d'%i,(a+b)*.5,UPPER,z-.005))
    path.extend([('Market',99.5,UPPER,LEVEL-.005),('_LaneTop',92.,UPPER,LEVEL-.005),
                 ('_Cross',85.,-203.13,LEVEL-.005),('_Upper',78.3,-202.5,LEVEL-.005)])
    path.extend(('Hill'+k if k in ('North','HighWalk','Stalls') else '_Hill'+k,
                 x,y,surface(x,y)) for k,x,y in reversed(APPROACH+ROUND[:4]))
    return path


def routes():
    from coastwalk import follow
    path=journey()
    lengths=np.cumsum([0.,*(dist(a[1:],b[1:]) for a,b in pairwise(path))])
    keys={p[0]:round(float(d),2) for p,d in zip(path,lengths)
          if p[0] in ('Pier','Postern','Fork','Portal12','Cypress','Crypt','Market','HillNorth')}
    assert len(set(p[0] for p in path))==len(path)
    print('Mangana loop metres',keys)
    follow('GroveLoop',path,False,{'Crypt':(90.,-7.),'HillNorth':(116.,9.)})
    follow('GroveDusk',path,True,{'Crypt':(90.,-7.),'HillNorth':(116.,9.)})
    emit(OUT/'GroveLoop.json',dict(path=path,metres=keys))


def build():
    # Separate bounds avoid spanning the unbuilt corner between the lanes.
    for key,make in (('Approach',quay_path),('MarketStairs',west_steps),
                     ('GardenWall',enclosure)):
        p=Frame(Piece('Grove'+key,df=False))
        q=Frame(Piece('Grove'+key+'Body','Proxy'))
        make(p,q)
        p.mesh.save()
        q.mesh.save()
    routes()
