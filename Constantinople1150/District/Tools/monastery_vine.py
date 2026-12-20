"""Six rows of trellised vines between the upper garden and the press.

A working vineyard is an interpretation. No particular cultivars or row
spacing have been identified for this location. See Docs/StGeorge.md.
"""
from math import pi,tau,cos,sin
from random import Random

import stonework as sw
from mason import plus
from monastery_craft import tube, solid, BRICK
from monastery_site import pair, frame, at, finish, point
from shore_fishing_gear import basket

ROWS=(-65.,-62.,-59.,-51.,-48.,-45.)
BASE=18.68
PITCH=3.44
RUN=7
END=BASE+PITCH*RUN
AISLE=((-75.,20.5,0.),(-75.,25.6,0.),(-69.,25.6,0.),(-69.,16.21,0.),
       (-55.,16.21,0.),(-55.,30.,0.),(-55.,44.69,0.),(-55.,47.91,0.))
PICK=((-57.14,26.94,0.,6.8),(-57.14,43.68,0.,0.),(-54.19,45.41,0.,0.),
      (-51.06,45.58,0.,0.),(-49.55,47.22,0.,0.),(-49.49,50.29,0.,8.1))
LEAF='ManganaVine'
SKIN='ManganaSkin'
MUST='ManganaMust'


def register(world):
    sw.finish(LEAF,0x809646,.701,both=True,foliage=True,wind=True)
    sw.finish(SKIN,0x664570,.365)
    sw.finish(MUST,0x81243a,.142,metal=.084,both=True)
    for key in (LEAF,SKIN,MUST,'FH_VineLeaf','FH_Bloom'):
        world['materials'][key]=sw.surfaces[key]


def leaf(p,origin,yaw,scale,slope,age):
    """A folded five-lobed blade. The petiole stays fixed in the wind."""
    g=p.sub(*origin,yaw,scale)
    # Work counterclockwise along each serrated half, from petiole to tip.
    edge=((.087,-.111),(.28,-.178),(.319,-.113),(.426,-.143),(.391,.022),
          (.455,.024),(.411,.107),(.303,.148),(.464,.199),(.453,.235),
          (.558,.32),(.479,.372),(.525,.456),(.283,.432),(.332,.514),
          (.173,.525),(.199,.629),(.082,.631),(.096,.72),(0.,.846))
    def pos(x,y):
        return x,y,slope*y+.129*sin(pi*y)-.141*abs(x)+.042*sin(x*11.+y*3.6)
    def tint(x,y):
        return (int(181+57*age+16*sin(x*16.)), int(179+50*(1.-age)+17*cos(y*17.)),
                int(116+62*(1.-age)),int(42*max(0.,y+.35*abs(x))))
    for s in (-1,1):
        ring=[(0.,0.),*((x*s,y) for x,y in edge)]
        hub=(.093*s,.249)
        for j in range(len(ring)):
            a,b=ring[j-1],ring[j]
            line=[hub,a,b] if s>0 else [hub,b,a]
            g.face(LEAF,[pos(*u) for u in line],[tint(*u) for u in line],[(x*.5+.5,y) for x,y in line])
    # Primary veins sit just above the fold, with the same flex weights.
    for x,y in ((0.,.797),(.407,.357),(-.407,.357),(.327,-.034),(-.327,-.034)):
        last=None
        for i in range(4):
            t=i/3
            d=.009*(1.-.87*t)
            pts=[plus(pos(x*t+r*d*y,y*t-r*d*x),(0.,0.,.004)) for r in (-1,1)]
            shade=(248,230,137,int(42*max(0.,y*t+.35*abs(x*t))))
            if last:
                g.face(LEAF,[*last[0],*pts[::-1]],[last[1],last[1],shade,shade])
            last=(pts,shade)


def cluster(p,q,scale=1.,pale=False):
    g=p.sub(*q,k=scale)
    tube(g,'Stem',[(0.,0.,0.),(.009,.023,-.028),(.003,.013,-.077),(.006,.01,-.186)],
         (.005,.004,.003,.002),6,.827)
    rng=p.rng
    for j,(n,r) in enumerate(((5,.023),(9,.036),(9,.036),(7,.026),(6,.023),(4,.013),(1,0.))):
        for i in range(n):
            t=tau*(i+.5*j)/n
            x=r*cos(t)+.004*sin(j*.7)
            y=r*sin(t)+.013+.002*sin(j)
            z=-.078-.022*j+.007*sin(t+2*j)
            fruit=rng.uniform(.0116,.0148)
            c=(rng.randint(151,227),rng.randint(137,194),rng.randint(164,249))
            if pale:c=(211,219,171)
            g.round(SKIN,x,y,z,fruit,fruit*2.21,n=6,c=c)
        if j<5:
            g.round(SKIN,0,.01,-.076-.022*j,r*.86,.031,n=6,c=.49)


def arm(g,root,s,k):
    """One sinuous cordon and several fruiting shoots on the canes."""
    u,v,z=root
    rand=g.rng.uniform
    joints=[]
    for j in range(10):
        t=j/9
        joints.append((u+.04*sin(t*8.+k),v+s*.85*t,z+.113*sin(pi*t)+.052*t))
    tube(g,'Stem',joints,[.028-.00192*i for i in range(10)],8,.8)
    for j in (1,4,7):
        base=joints[j]
        outward=(-1 if (k+j+(s==1))%2 else 1)
        sway=rand(.063,.214)*outward
        reach=rand(.51,.96)
        shoot=[plus(base,(sway*sin(t*pi*.75),s*t*.23,reach*t)) for t in (0.,.24,.52,.81,1.)]
        tube(g,'Stem',shoot,(.012,.009,.008,.006,.003),6,.93)
        # The shoots hang forward and drape over the last rail.
        for i,pos in enumerate(shoot):
            tilt=outward if i%2 else -outward
            for jx in range(1+(i in (1,3,4))):
                a=rand(-.97,.97)+tilt*1.56+jx*2.42
                x,y=.135*sin(a),.135*cos(a)
                petiole=plus(pos,(x,y,rand(.005,.085)))
                g.rod('Stem',pos,petiole,.0044,n=5,end=.62)
                leaf(g,petiole,-a*180/pi,rand(.18,.295),rand(-.94,.17),rand(0.,1.))
        for i in range(2):
            if i and g.rng.random()>.58:continue
            b=shoot[i]
            t=plus(b,(outward*(.173 if not i else .225),s*.049,.026))
            g.rod('Stem',b,t,.005,n=6)
            cluster(g,t,rand(.86,1.31),k==2)
        # Some tendrils have wrapped around the raised canes.
        coil=[plus(shoot[-1],(.023*cos(t),.023*sin(t),-.008*t)) for t in (i*.63 for i in range(17))]
        tube(g,'Stem',coil,.0024,5,.94)


def plant(k):
    p=frame('Vine'+str(k),df=False,nanite=False)
    a=(-1.)**k
    root=(.028*a,.008,.84+.09*(k%3))
    wood=[(0,0,-.09),(.09*a,.04,.14),(.024*a,-.043,.311),(-.063*a,.001,.446),
          (.01,.029,.676),root]
    tube(p,'Stem',wood,(.082,.068,.052,.044,.042,.041),10,.69)
    for i in range(3):
        t=i*tau/3
        tube(p,'Stem',[(.196*cos(t),.178*sin(t),-.04),(.094*cos(t),.118*sin(t),.093),
                       wood[1]],(.012,.034,.056),7,.64)
    for side in (-1,1):
        arm(p,root,side,k)
    return p.mesh.save(False)


def rows(world):
    register(world)
    stems=[plant(k) for k in range(4)]
    p,q=pair('Vineyard')
    r=Random(2651)
    for index,x in enumerate(ROWS):
        a,b=p.sub(x,BASE),q.sub(x,BASE)
        length=PITCH*RUN
        m=length*.5
        solid(a,b,'ClayLoam',0,m,-.047,1.13,length+.963,.14,.036,c=.74)
        for s in (-1,1):
            a.box('Gravel',s*.688,m,-.037,.298,length+1.12,.041,.012,c=.696)
            for i in range(26):
                a.box(BRICK,s*.559,(i+.5)*(length+1.04)/26.-.52,.013,.141,.954,.154,.017,c=r.uniform(.596,.83))
        # Low, wide proxy hugs the woody cordons, not the loose foliage.
        b.box('Collision',0,m,.041,.642,length+.31,1.544)
        for i in range(RUN+1):
            f=a.sub(0,i*PITCH)
            h=r.uniform(1.93,2.25)
            f.rod('Stem',(0.,0.,0.),(.04,0.,h),.073,n=9,end=.74,c=.84)
            f.drum('Cedar',.04,0,h-.013,.054,.018,n=9,c=.83)
            if i==0 or i==RUN:
                f.rod('Stem',(0,.812*(1 if i==0 else -1),.072),(.039,0,1.481),.046,n=8,c=.74)
            for z in (.861,1.366,1.884):
                if i<RUN:
                    f.rod('Cedar',(.086,0,z),(.086,PITCH+.025,z),.026,n=7,c=.744)
                for t in (-1,0,1):
                    f.ring('Rope',.037,0,z+.024*t,.08,.012,n=12,sides=6)
        for j in range(RUN*2):
            shift=r.uniform(-.071,.071)
            at(a,stems[(j+index+r.randrange(4))%4],shift,(j+.5)*PITCH*.5,.075,
               r.choice((0.,180.)),(1.,1.,r.uniform(.927,1.087)),limit=104.)
            for _ in range(3):
                at(a,'Herb'+str(r.randrange(4)),r.choice((-1.,1.))*r.uniform(.22,.411),
                   r.uniform(0.,length),.089,r.random()*360,r.uniform(.8,1.59),limit=38.)
    rack=frame('Picking',df=False)
    basket(rack,'grapes')
    rack.mesh.save(False)
    for x,y,z in ((-58.08,26.56,.0),(-58.01,27.38,.0),(-49.01,43.98,.0),(-51.76,36.21,.0)):
        at(p,'FH_GeorgePicking',x,y,z,r.random()*360.,1.057,limit=69.)
    finish(p,q)
    return dict(stems=RUN*len(ROWS)*2,first=point(ROWS[0],BASE),last=point(ROWS[-1],END))
