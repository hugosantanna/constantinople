"""Grade D context west of the palace quay, built only for First Hill.

The projected towers, garden precincts and sea wall are a scenic suggestion.
Their line is fitted to the dry edge of the existing campaign terrain.
Everything is beyond the walk, without collision, AI, lights or water edits.
"""
from math import atan2, cos, degrees, hypot, pi, radians, sin
import random

from shapely.geometry import LineString, Point, Polygon

import marmara_site as site
import stonework as sw
from campaign_area import RIM
from coast_ground import Bank
from first_hill_horizon import roof
from mason import Frame


PREFIX='FH_WestCoast'
# Boukoleon metres. Order gives a seaward local +Y face to each reach.
# The far return follows the concavity of the source shore. The near end
# is separated from the playable watch by a small, unbridged shore gap.
WALL=((-1262.,-137.),(-1183.,-115.),(-1119.,-91.),(-1052.,-84.),
      (-981.,-81.),(-919.,-91.),(-855.,-120.),(-806.,-140.),
      (-749.,-145.),(-704.,-122.),(-672.,-79.),(-644.,-24.),
      (-617.,5.),(-565.,16.5),(-510.,34.),(-452.,56.5),
      (-401.,72.3),(-345.,86.),(-291.,104.4),(-248.,90.8),
      (-207.,76.9),(-202.,15.6),(-183.42,12.88))
BOND='PalatineBond'
STONE='PalatineBlock'
LIP='PalatineVein'
WET='BoukoleonPlinth'
OLD='TideRubble'
CLAY='TideOldBrick'
OAK='PalaceOak'
GROUND='FH_OrchardFloor'


def piece(title,cast=False):
    return Frame(sw.Piece(PREFIX+title,cast=cast,df=False))


def finish(p):
    p.mesh.save(at=(site.X,site.Y,site.SEA),yaw=site.ANGLE)


def coping(p,width,z,tier):
    p.box(BOND,0.,0.,z-.14,width,.49,1.09,c=.701,omit=(4,))
    p.box(STONE,0.,0.,z+.898,width+.047,.571,.169,c=.863,omit=(4,))
    n=round(width/(2.27 if tier==2 else 2.53))
    for i in range(n):
        x=(i+.5)*width/n-width*.5
        h=.97 if p.rng.random()>.064 else p.rng.uniform(.2,.75)
        p.box(BOND,x,0.,z+1.038,1.213,.48,h,c=p.rng.uniform(.642,.798),omit=(4,))
        if tier==2:
            p.box(LIP,x,0.,z+1.027+h,1.298,.542,.123,c=.808,omit=(4,))


def closed_arch(p):
    # A walled-up bay, without a doorway or implied interaction prompt.
    p.box(OLD,0.,.043,1.72,2.78,.201,2.74,c=.505)
    p.profile(OLD,[(1.39*cos(i*pi/14.),4.451+1.05*sin(i*pi/14.)) for i in range(15)],
              .037,.214,c=.496)
    for side in (-1.,1.):
        p.box(STONE,1.615*side,.116,1.69,.45,.358,2.83,c=.746)
        p.box(LIP,1.615*side,.181,4.326,.603,.43,.227,c=.805)
    p.voussoirs(CLAY,0.,.175,4.48,1.365,.34,.431,n=13,accent=STONE,
                every=4,rise=1.032,c=.794)
    for z in (2.12,2.318,3.786):
        p.box(CLAY,0.,.149,z,2.693,.064,.147,c=.603)
    for i in (-1.,0.,1.):
        p.box('DullIron',i*.378,.19,2.806,.121,.042,.560,c=.457)


def reach(p,span,tier,z):
    a=p.sub(span*.5,0.)
    # Bond, spray-stained toe, and a paler string course at the head.
    a.box(BOND,0.,0.,-3.8,span+.42,3.376,z+3.8,c=.715,omit=(4,))
    a.box(WET,0.,1.706,-2.28,span,.346,4.07,c=.702,omit=(4,))
    a.box(STONE,0.,1.706,1.756,span,.423,.234,c=.758,omit=(4,))
    a.box(STONE,0.,1.721,z-.563,span,.367,.218,c=.818,omit=(4,))
    if tier:
        a.box(CLAY,0.,1.699,z-2.25,span,.231,.36,c=.841,omit=(4,))
        a.box(OLD,0.,-1.654,z-.022,span,.427,1.023,c=.661,omit=(4,))
        for i in range(1,round(span/6.13)):
            x=span*i/round(span/6.13)
            p.box(OLD,x,1.697,-.85,1.054,.846,4.66,c=.802)
            p.box(STONE,x,1.72,3.756,1.157,.843,.221,c=.769)
            if tier==2:
                p.box('DullIron',x,1.722,z-1.78,.198,.122,.63,c=.422)
                p.box(STONE,x,1.749,z-1.219,.576,.204,.15,c=.76)
    coping(a.sub(y=1.498),span,z,tier)
    if tier==2 and span>46.:
        for x in (.35*span,.65*span):
            closed_arch(p.sub(x,1.694))


def watch(p,size,z,tier,shelter):
    # One family of projecting squares, stepping down along the shore.
    p.box(OLD,0.,0.,-4.,size+.27,size+.23,6.51,c=.745,omit=(4,))
    p.box(BOND,0.,0.,2.39,size,size,z-2.39,c=.776,omit=(4,))
    for h in (2.46,z*.60,z-.666):
        p.box(STONE,0.,0.,h,size+.271,size+.271,.257,c=.81)
    p.box(LIP,0.,0.,z-.153,size+.302,size+.302,.22,c=.749)
    for j in range(4):
        a=p.sub(a=j*90.).sub(y=size*.5)
        for x in (-size*.236,0.,size*.236):
            a.box('DullIron',x,.027,z-3.472,.317,.094,1.542,c=.354)
            if tier:
                a.box(STONE,x,.065,z-1.951,.756,.181,.178,c=.82)
                a.box(STONE,x,.071,z-3.539,.641,.191,.141,c=.74)
        if tier==2:
            for s in (-1.,1.):
                for k in range(7):
                    a.box(STONE,s*(size*.5-.317),.046,2.93+.619*k,
                          .621+.188*(k%2),.16,.43,c=.686+.035*(k%4))
        if shelter:
            a.box(BOND,0.,-.202,z,size,.458,.998,c=.664,omit=(4,))
            a.box(STONE,0.,-.202,z+.968,size+.064,.529,.196,c=.789,omit=(4,))
            for i in range(3):
                a.box(OAK,(i-1)*.449*size,-.345,z+1.02,.384,.439,2.21,c=.719)
            a.box(OAK,0.,-.334,z+3.157,size,.518,.276,c=.618)
        else:
            coping(a.sub(y=-.21),size-.021,z,tier)
    if shelter:
        roof(p,size+1.087,size+1.087,z+3.427,z+5.417,'BurntTiles')


def curtain():
    groups=[piece('WesternReturns'),piece('Shore'),piece('Watch',True)]
    for i,((x,y),(u,v)) in enumerate(zip(WALL,WALL[1:])):
        tier=2 if x>=-345. else int(x>=-644.)
        frame=groups[tier]
        angle=degrees(atan2(v-y,u-x))
        span=hypot(u-x,v-y)
        z=8.47 if tier==2 else (7.85 if tier else 7.35)
        reach(frame.sub(x,y,a=angle),span,tier,z)
        dx,dy=WALL[i-1] if i else (2*x-u,2*y-v)
        facing=.5*(angle+degrees(atan2(y-dy,x-dx)))
        width=7.26+.54*(i%3)
        top=z+1.68+.64*(i%3)
        watch(frame.sub(x,y,a=facing),width,top,tier,i in (16,20))
    for p in groups:
        finish(p)


def riprap(bank):
    # Irregular boulders break up the old
    # uniform waterline. No new water or terrain triangles.
    p=piece('Rocks',True)
    rng=p.rng
    n=0
    for x in stations(-637.,-201.,1.987):
        v=bank.shore(x)
        for j in range(1+(rng.random()<.39)):
            u=x+rng.uniform(-.73,.73)
            y=v+rng.uniform(-1.63,.76)
            level=bank(u,y)
            if level<-.73 or level>1.44:
                continue
            width=rng.uniform(.71,2.54)
            rock(p,u,y,level,width)
            n+=1
    for y in stations(16.,77.,1.12):
        for u in (-198.7,-197.26):
            z=bank(u,y)
            if -.7<z<1.69 and rng.random()<.81:
                rock(p,u,y,z,rng.uniform(.81,1.64))
                n+=1
    finish(p)
    return n


def stations(a,b,step):
    return (a+i*step for i in range(int((b-a)/step)))


def rock(p,x,y,z,size):
    # A low irregular pentagonal outline, with a broken and tilted cap.
    a=p.sub(x,y,min(z,.27)-.94,p.rng.uniform(-180.,180.))
    rim=[]
    base=[]
    mat=OLD if p.rng.random()<.48 else 'TideBedrock'
    H=max(z-a.z+.175,p.rng.uniform(1.11,1.751))
    for i in range(5):
        t=i*2*pi/5
        x,y=.614*size*cos(t),.42*size*sin(t)
        base.append((x,y,0.))
        b=p.rng.uniform(.49,.885)
        rim.append((x*b,y*b,H+p.rng.uniform(-.207,.143)))
    for i in range(5):
        a.face(mat,[base[i-1],base[i],rim[i],rim[i-1]],p.rng.uniform(.441,.764))
    a.face(mat,rim,p.rng.uniform(.531,.748))


def reserve(actors=None,meshes=None,scene=None):
    """Conservative projection of existing roofs, trees and the church."""
    from shapely.strtree import STRtree
    from campaign_mesh import load
    if actors is None:
        actors,meshes,scene=sw.chunks,sw.mesh_records,sw.DATA
    blocked=[]
    for name,x,y,z,yaw,sx,sy,*_ in actors:
        if not name.startswith(('FH_DistanceRoof','FH_DistanceTree','FH_DistanceSergios')):
            continue
        u,v=site.local(x,y)
        if not (-3526.<u<-150. and -453.<v<210.):
            continue
        lo,hi=meshes[name]['bbox']
        a=radians(yaw-site.ANGLE)
        c,s=cos(a),sin(a)
        corners=[(u+i*c*sx-j*s*sy,v+i*s*sx+j*c*sy) for i,j in
                 ((lo[0],lo[1]),(hi[0],lo[1]),(hi[0],hi[1]),(lo[0],hi[1]))]
        p=Polygon(corners)
        blocked.append(p.buffer(4.) if name.endswith('Sergios') else p)
    vertices,triangles=load(scene/'FH_DistanceQuarterLanes.regia')
    u,v=site.local(*vertices['pos'][:,:2].T)
    for a,b,c,_ in triangles:
        if min(u[a],u[b],u[c]) < -175. and max(v[a],v[b],v[c])>-210.:
            blocked.append(Polygon([(u[i],v[i]) for i in (a,b,c)]))
    assert blocked, 'Build the First Hill landscape before the western coast'
    return STRtree(blocked)


def garden_beds(p,bank):
    """Small enclosed plots between the planted walk and sea wall.

    The irregular shore and the unbuilt approach to the church are open.
    Crop rows and stone terraces give scale as the view moves offshore.
    """
    fenced=[]
    for x,y,w,d,angle in ((-232.,29.,24.,18.,7.),(-257.,34.,19.,28.,-6.),
                          (-278.,24.,14.,17.,-7.),(-296.,49.,26.,23.,4.),
                          (-340.,43.,30.,20.,-12.),(-394.,25.,20.,20.,-5.),
                          (-424.,19.,23.,19.,7.),(-462.,16.,29.,16.,-8.)):
        t=p.sub(x,y,a=angle)
        outline=[t.pt(i,j,0.)[:2] for i,j in
                 ((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))]
        heights=[bank(*pt) for pt in outline]+[bank(x,y)]
        z=max(heights)+.08
        assert max(heights)-min(heights)<.75 and min(heights)>2.7
        # Leave an offset break facing the inland service lane.
        t.box(GROUND,0.,0.,min(heights)-.58,w,d,z-min(heights)+.58,c=.676,omit=(4,))
        for j in range(4):
            width,depth=(d,w) if j%2 else (w,d)
            a=t.sub(a=90*j).sub(y=.5*depth)
            for l,h in ([(-width*.5,-.36*width),(-.36*width+1.97,width*.5)]
                        if j==2 else [(-width*.5,width*.5)]):
                a.box(OLD,(l+h)*.5,0.,z-1.46,h-l,.524,2.67,c=.701,omit=(4,))
                a.box(STONE,(l+h)*.5,0.,z+1.18,h-l,.592,.185,c=.741,omit=(4,))
        for i in range(int(d/2.)-2):
            line=-.5*d+2.17+i*2.066
            v=p.rng.uniform(.56,.87)
            for sign in (-1.,1.):
                span=.5*w-p.rng.uniform(1.97,2.863)
                g=t.sub(sign*(span*.5+.85),line,z)
                g.box('GroveLeafVerge',0.,0.,-.09,span,1.37,.257,c=.66,omit=(4,))
                if i%5!=3:
                    g.box('MossTip',0.,0.,.145,span-.47,.82,.316,c=v,omit=(4,))
        fenced.append(Polygon(outline))
    finish(p)
    return fenced


def plant_model(kind):
    """A dark, irregular crown beneath cutout sprays, visible at a few pixels."""
    p=piece(kind,kind!='Scrub')
    rng=p.rng
    cypress=kind=='Cypress'
    shrub=kind=='Scrub'
    p.drum('GroveOakBark',0.,0.,-.91,.21 if not shrub else .08,
           1.38 if shrub else 4.138,n=6,c=.637)
    if cypress:
        p.lathe('MossTip',0.,0.,.95,[(0.,.50),(1.64,1.12),(4.71,.937),
                (7.25,.518),(9.786,.082)],7,c=(53,96,86,255),warp=.143)
        for i in range(13):
            t=p.sub(a=137.5*i).sub(y=.33,z=.965+.496*i)
            width=1.33-.039*i
            t.face('GroveSpray',[(-width,1.,0.),(-.66,.48,3.16),(.66,.48,3.16),(width,1.,0.)],
                   .785,[(0.,1.),(0.,0.),(1.,0.),(1.,1.)])
    else:
        for i in range(3 if shrub else 5):
            a=p.sub(a=i*137.5)
            s=.51 if shrub else 1.
            h=rng.uniform(.23,.59) if shrub else rng.uniform(2.7,4.13)
            x=rng.uniform(.91,1.57)*s
            c=(122,149,108,255) if kind=='Fig' else (89,128,98,255)
            if not shrub:
                a.rod('GroveOakBark',(0.,0.,1.31),(x,0.,h+.547),.12,n=4,c=.76)
            b=a.sub(x,0.,h,k=s)
            b.lathe('MossTip',0.,0.,0.,[(-.666,.776),(.106,1.699),(1.018,1.377),
                    (1.723,.419)],n=6,c=c,warp=.193)
            for j in range(3):
                t=b.sub(a=120*j+19.*i).sub(y=.868)
                t.face('GreenSpray',[(-1.537,.6,-.544),(-1.05,.127,1.933),
                        (1.05,.127,1.938),(1.543,.6,-.544)],.711,
                       [(0.,1.),(0.,0.),(1.,0.),(1.,1.)])
    p.mesh.save(False)
    return p.mesh.name


COPSE=((-7.1,-1.,3.64,6.98),(-2.8,1.6,4.31,8.35),(2.61,-.37,4.18,6.72),
       (6.37,1.42,2.84,5.13),(4.3,-1.8,1.52,12.92),(-6.18,2.13,1.64,10.85))


def distant_strip(bank,fixed):
    # The far, bare contour occupies just a few rows of pixels. A single,
    # unshadowed group of overlapping crowns breaks it up into small groves.
    p=piece('Copse')
    for x,y,r,h in COPSE:
        p.lathe('MossTip',x,y,0.,[(-3.3,.57*r),(.48*h,r),(h,.073*r)],
                n=5,c=(79,118,95,255),warp=.12)
    key=p.mesh.save(False)
    rng=random.Random(21291)
    count=0
    for x in stations(-3380.,-1170.,26.47):
        for i in range(3):
            u=x+rng.uniform(-11.,11.)
            v=rng.uniform(-359.,87.)
            size=rng.uniform(.76,1.34)
            yaw=rng.uniform(-23.,23.)
            z=bank(u,v)
            if z<3. or len(fixed.query(Point(u,v),predicate='dwithin',distance=11.8*size)):
                continue
            a=radians(yaw)
            levels=[bank(u+size*(i*cos(a)-j*sin(a)),v+size*(i*sin(a)+j*cos(a)))
                    for i,j,_,_ in COPSE]
            if min(levels)<1.5 or max(levels)-min(levels)>2.25*size:
                continue
            sw.place(key,site.world(u,v,z-.33),site.ANGLE+yaw,size,limit=4160.)
            count+=1
    return count


def planting(bank):
    from shapely.strtree import STRtree
    fixed=reserve()
    edge=LineString(WALL)
    play=Polygon([site.local(*point) for point in RIM])
    plots=garden_beds(piece('Gardens',True),bank)
    for bed in plots:
        assert not len(fixed.query(bed,predicate='intersects')) and edge.distance(bed)>7.
    beds=STRtree(plots)
    models={k:plant_model(k) for k in ('Cypress','Fig','Scrub')}
    spacing={}
    rng=random.Random(1150214)
    tally={k:0 for k in models}

    def add(x,y,kind,size):
        p=Point(x,y)
        z=bank(x,y)
        r={'Cypress':1.68,'Fig':3.75,'Scrub':1.98}[kind]*size
        if z<(1.3 if kind=='Scrub' else 2.31) or edge.distance(p)<5.45+r or play.distance(p)<r+.45:
            return
        if len(fixed.query(p,predicate='dwithin',distance=r+.43)):
            return
        if len(beds.query(p,predicate='dwithin',distance=r+.61)):
            return
        cell=int(x//10.),int(y//10.)
        for a in range(cell[0]-1,cell[0]+2):
            for b in range(cell[1]-1,cell[1]+2):
                if any(hypot(x-u,y-v)<.8*(r+q) for u,v,q in spacing.get((a,b),())):
                    return
        spacing.setdefault(cell,[]).append((x,y,r))
        sw.place(models[kind],site.world(x,y,z-.22),rng.uniform(-179.,179.),
                 (size,size,size*rng.uniform(.85,1.23)),limit=1890.)
        tally[kind]+=1

    # Keep the dome of Sergios visible between two loose lines of trees.
    for x,y in ((-204.,3.),(-218.,10.),(-249.,7.),(-273.,4.),(-287.,9.),
                (-335.,6.),(-344.,12.),(-367.,14.),(-381.,-7.),(-440.,-16.)):
        add(x,y,'Cypress',rng.uniform(.99,1.36))
    for x in stations(-1134.,-206.,7.4):
        shore=bank.shore(x)
        for j in range(5 if x>-486. else 3):
            u=x+rng.uniform(-3.52,3.52)
            y=shore-rng.uniform(12.,126.)
            if -338.<u<-282. and -18.<y<11.:
                continue
            kind=rng.choice(('Cypress','Fig','Fig','Scrub'))
            add(u,y,kind,rng.uniform(.68,1.41))
    for x in stations(-508.,-211.,5.21):
        add(x,bank.shore(x)-rng.uniform(15.2,22.),'Scrub',rng.uniform(.71,1.57))
    tally['Copse']=distant_strip(bank,fixed)
    return tally


def build(world):
    """Call after first_hill_horizon.build, before publishing the new chunks."""
    start=len(sw.chunks)
    bank=Bank(sw.DATA)
    curtain()
    stones=riprap(bank)
    plants=planting(bank)
    new=sw.chunks[start:]
    names={p[0] for p in new}
    for name in names:
        meta=sw.mesh_records[name]
        assert name.startswith(PREFIX) and not meta['collision'] and not meta['proxy'] and not meta['df']
        assert not set(meta['materials'])-world['materials'].keys()
    assert all(p[-2] and not p[-1] for p in new)
    return dict(models=len(names),placements=len(new),rocks=stones,plants=plants,
                triangles=sum(sw.mesh_records[k]['triangles'] for k in names))
