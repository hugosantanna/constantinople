"""Domestic joinery, filled work rooms and the transition from lane to sill."""
from math import ceil, cos, sin, pi
from collections import defaultdict

import stonework as sw
from mason import Frame, cross, minus, dot
from first_hill_garden import vine, pot
from monastery_front_work import bench, bowl, vessel, herb, hanging
from quay_houses import build as house, ridge
from quay_trades import bolt, tablet
from east_households_detail import backs, sales


class EastPiece(sw.Piece):
    """Keep the shared jamb and roof geometry on the East surface family."""
    def slot(self, mat):
        return super().slot(mat.replace('WardMangana','WardEast'))

    def face(self,mat,pts,uv=None,n=None,color=(255,255,255,255),detail=None,rev=False):
        # A deep score on a loaf can bend a quad more than ninety degrees.
        # Give the two halves independent normals only along those creases.
        if mat=='HotCrust' and len(pts)==4 and n is None:
            a,b,c,d=pts
            diag=minus(c,a)
            if dot(cross(minus(b,a),diag),cross(diag,minus(d,a)))<=0.:
                for triangle in ((0,1,2),(0,2,3)):
                    def corners(rows):
                        return None if rows is None else [rows[i] for i in triangle]
                    tint=color if isinstance(color[0],(float,int)) else corners(color)
                    super().face(mat,corners(pts),corners(uv),None,tint,corners(detail),rev)
                return
        super().face(mat,pts,uv,n,color,detail,rev)


def kit(name):
    return (Frame(EastPiece(name)),Frame(EastPiece(name+'Trim',df=False)),
            Frame(EastPiece(name+'Body','Proxy')))


def save(p,q,b):
    p.mesh.save()
    q.mesh.save(limit=98.)
    b.mesh.save()


def porch(p,q,b,a,lanes):
    # At least the whole 110-degree outward sweep is level. A single
    # collision ramp under the nosings makes a forgiving last half step.
    top = -.011
    length = 1.46
    width = 3.03
    end = 2.38
    bottom = min(top-.021, lanes.height(*a.at(0.,end)[:2])-a.z-.009)
    n = max(2,ceil((top-bottom)/.145))
    p.slab('Bedrock',0.,length/2,top-.117,width,length,.743,c=.719)
    for j in range(3):
        p.slab('Blocks' if j!=1 else 'Limestone',(j-1)*width/3,length/2,
               top,width/3-.008,length,.139,.009,c=.737+.067*(j%2))
    for j in range(n):
        yy = length+(j+.5)*(end-length)/n
        z = top+(bottom-top)*(j+1)/(n+1)
        for side in (-1,1):
            w = width*.5+side*.167*(j%2)
            p.slab('Blocks',side*(width-w)*.5,yy,z,w-.006,(end-length)/n,
                   .664,.012,c=.73+.037*((j+side)%3))
    b.sub(a=90.).profile('Collision',[(0.,-.86),(end,-.86),(end,bottom),
                                      (length,top),(0.,top)],0.,width)
    # A visitor can tell these doors apart from private ones before opening.
    # A small green twig is tied to the right-hand jamb, away from the pin.
    q.rod('Iron',(.876,.17,1.878),(.876,.348,1.878),.018,n=6)
    herb(q.sub(.876,.33,1.866,a=a.u*23.,k=.834),hanging=True)


def inset(q, x,y, z, wide=1.):
    """A partly laid vine scroll, with a plain line marking the missing end."""
    g = q.sub(x,y,z,k=wide)
    g.slab('Cedar',0.,0.,.036,1.414,.552,.036,.008,c=.683)
    g.slab('AshWash',0.,0.,.048,1.363,.501,.017,c=.807)
    for j in range(31):
        u = (j-15)*.042
        for k in range(-5,6):
            v = k*.042
            if j>24 + 1.8*sin(k*2.3):
                if abs(k)!=5:
                    continue
                mat = 'Ochre'
            elif abs(k)==5 or j in (0,30):
                mat = 'RedSmalt' if (j+k)%4 else 'CreamSlip'
            elif abs(v-.108*sin(10.4*u))<.026:
                mat = 'Olive'
            elif any((u-x0)**2+(v-y0)**2<.0036 for x0,y0 in
                     ((-.48,-.09),(-.18,.094),(.15,-.095),(.419,.095))):
                mat = 'RedSmalt'
            else:
                mat = 'CreamSlip'
            g.box(mat,u,v,.047,.039,.039,.013+.002*sin(k+j*1.3),c=.74+.12*sin(j+2.07*k))


def fruit(q, x=0., y=0., z=0., k=1., ripe=False):
    """A shallow bowl rather than a solid mass of fruit."""
    g = q.sub(x,y,z,k=k)
    bowl(g.sub(k=1.66),'CreamSlip' if ripe else 'Ware_Clay')
    for j in range(7):
        angle = pi*j/3.
        x,y = (.112*cos(angle),.112*sin(angle)) if j!=6 else (0.,0.)
        h = .116+.074*(j==6)+.008*sin(j*2.1)
        g.round('Apples' if ripe else 'Ochre',x,y,h,.057,.114,n=8,
                c=(.664+.036*(j%4)))
        g.rod('Bark',(x,y,h+.105),(x-.009,y+.006,h+.134),.004,c=.52,n=4)


def station(p,q,b,a):
    """Offset the labourer's second surface from the main walking aisle."""
    # A real dressing bench at the back of each working house, distinct
    # from the front shop's closing counter and the deep storage shelves.
    side = -1 if a.u in (1,11,30,45,52,70,87) else 1
    x = side*max(2.281,a.width*.5-1.805)
    y = -a.depth+.983
    f,g,c = (v.sub(x,y,a=side*-7.) for v in (p,q,b))
    bench(f,g,c,0.,1.486,.766,.662,0.,trestle=True)
    s = g.sub(z=.766)
    if a.service in ('pigment','tesserae','slip painting'):
        inset(s,0.,0.,0.,.85)
        for j in range(3):
            bowl(g.sub(-.54+.19*j,.43,.005,k=.686))
        # Four cups of ground colour under the blocked side opening.
        y = -1.08
        px = .5*a.width-1.5
        p.slab('Cedar',px,y,.789,1.635,.534,.134,.017,c=.738)
        for j,mat in enumerate(('Reddle','Olive','HoneyLime','Char')):
            x = px-.55+.374*j
            bowl(q.sub(x,y,.789))
            q.drum(mat,x,y,.868,.099,.014,n=12,c=.76)
        for j in (-1,1):
            p.box('Cedar',px+.69*j,y,0.,.113,.405,.682,.011,c=.638)
        b.box('Collision',px,y,0.,1.635,.53,.789)
    elif a.work in ('wool','linen','wind'):
        for j,mat in enumerate(('Indigo','Ivy','MilkCloth','Saffron')):
            bolt(s.sub(-.33+.663*(j%2),.132-.26*(j//2)),mat,.571)
        hanging(q.sub(-a.width*.5+.37,-a.depth*.23,2.51,-90.),.947,1.436,
                'Flax','Indigo',a.u*.074,pattern='check')
    elif a.service in ('fig weights','fruit sorting','dried fruit','honey jars'):
        fruit(s,-.41,.034,ripe=a.u%2==1)
        tablet(s.sub(.392,.018,.048,12.))
        vessel(s.sub(-.044,-.038,0.,-17.,k=.733),'HoneyDip')
    elif a.service in ('seed stock','vine nursery','root cuttings','pruning'):
        for j in range(4):
            sprout = s.sub((j-1.5)*.311,.114*sin(j*2.),0.,j*97.,k=.87)
            bowl(sprout,'Ware_Clay')
            herb(sprout.sub(z=.069,k=.712))
    else:
        for j in range(3):
            vessel(s.sub(.443*(j-1),.03*cos(j*2.),0.,j*143.,k=.746+.151*j),
                   'Ware_Clay' if j%2 else 'HoneyDip')
        for x in (-.54,.54):
            s.drum('CreamSlip',x,.223,.004,.116,.036,n=12,c=.754)
    # A short footstool at the outward end of the bench.
    u = max(2.396,a.width*.5-1.44)
    bench(p,q,b,side*u,.675,.39,.391,-a.depth+1.71)


def room(p,q,b,a,lanes):
    from east_crafts import dress
    house(p,q,b,a,{-1:0.,1:0.},dress_room=dress)
    f,g,c = (a.frame(v.mesh) for v in (p,q,b))
    if a.opening == 'room':
        porch(f,g,c,a,lanes)
        station(f,g,c,a)
        backs(f,g,c,a)
        x=a.width*.5-1.233
        if a.u%2==0:
            vine(f,x,.067,lanes.height(*a.at(x,.34)[:2])-a.z,
                 scale=.788,kind='grape' if a.u%4 else 'ivy')
        else:
            z=lanes.height(*a.at(x,.61)[:2])-a.z
            pot(f,x,.61,z,'rose' if a.u%3 else 'iris',a.u*31,.91)
    else:
        sales(f,g,a)
        # One return carries fresh, tied samples. Nothing crosses the front
        # of the retracting blind, the staff's centre or the shopper's feet.
        x = .5*a.width-.923
        y = .471
        z = lanes.height(*a.at(x,y)[:2])-a.z+.045
        f.drum('Rubble',x,y,z-.535,.398,.591,10,.686)
        f.drum('Blocks',x,y,z+.053,.433,.146,10,.817,b=.019)
        c.drum('Collision',x,y,z-.313,.417,.509,8)
        if a.u in (32,36,64,84):
            fruit(g,x,y,z+.198,1.56,a.u!=36)
        elif a.u in (15,42,89):
            for j in range(2):
                bolt(g.sub(x,y+.136-.272*j,z+.201,a=9.),('Indigo','Flax')[j],.553)
        else:
            vessel(g.sub(x,y,z+.199,a=17.,k=1.626),'Ware_Clay',2)
    if a.levels>1 and a.u%3:
        sw.lamp(f.pt(.18*a.width,.108,4.621),'HouseLamp',23,203,2160)


def build(lanes):
    groups = defaultdict(list)
    for a in lanes.homes:
        if a.opening in ('room','counter'):
            groups[int(a.x//39.),int(a.y//42.)].append(a)
    for n,group in enumerate(groups.values()):
        parts = kit('FH_EastHouse'+str(n))
        for a in group:
            room(*parts,a,lanes)
        save(*parts)
    return {a.u:ridge(a) for group in groups.values() for a in group}
