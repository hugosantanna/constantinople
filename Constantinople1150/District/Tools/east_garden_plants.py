"""Garden interiors for the East Gardens. Set a mason.Frame at centre grade.

Compositions inferred from garden practice, not a surveyed palace plan.
Local metres. The caller supplies level ground and anything beyond the
one-metre verge. Walls, containers and crops are instanced independently.
"""
from math import cos, sin, pi, tau
from random import Random

import numpy as np

import first_hill_garden as garden
from first_hill_garden_art import stem
from mason import Frame, circle
import stonework as sw


PREFIX='FH_EastGarden_'


def _group(p, name, make, limit=128.):
    """Fit one shared architecture model and its simplified walk proxy."""
    key=PREFIX+name
    if key not in sw.mesh_records:
        f=Frame(sw.Piece(key))
        q=Frame(sw.Piece(key+'Body','Proxy'))
        make(f,q)
        f.mesh.save(False)
        q.mesh.save(False)
    p.instance(key,limit=limit)
    p.instance(key+'Body')


def _plant(p, name, make, limit, *args):
    key=PREFIX+name
    if key not in sw.mesh_records:
        f=Frame(sw.Piece(key,df=False,nanite=False))
        make(f,*args)
        f.mesh.save(False)
    p.instance(key,limit=limit)


def _leaves(f, blades, color):
    """Folded, pointed leaf with a pale midrib and a flexible free end."""
    # Origins are already in this shared model's local coordinates.
    origin,angle,rise,length,width,tone=zip(*blades)
    c,s=np.cos(angle),np.sin(angle)
    a,b=np.cos(rise),np.sin(rise)
    direction=np.column_stack((a*c,a*s,b))
    lateral=np.column_stack((-s,c,c*0.))
    up=np.cross(direction,lateral)
    shape=np.array([[0.,0.,0.],[.50,-1.,.043],[.78,-.61,.036],[1.,0.,-.096],
                    [.78,.61,.036],[.50,1.,.043],[.56,0.,.126]])
    u,v,h=shape.T
    side=np.array(width)[:,None,None]*lateral[:,None,:]
    xyz=np.array(origin)[:,None,:]+v[None,:,None]*side
    xyz+=np.array(length)[:,None,None]*(direction[:,None,:]*u[None,:,None]+up[:,None,:]*h[None,:,None])
    normal=(up[:,None,:]+.61*v[None,:,None]*lateral[:,None,:]
            +.51*(u-.34)[None,:,None]*direction[:,None,:])
    normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
    rgb=(np.array(color)[None,None,:]*np.array(tone)[:,None,None]
         *np.array([.43,.81,1.,1.23,.86,.91,1.25])[None,:,None])
    flex=np.broadcast_to([0,9,19,32,19,9,11],rgb.shape[:2])
    alpha=np.concatenate((rgb,flex[:,:,None]),axis=2)
    fan=np.array([(6,j,(j+1)%6) for j in range(6)])
    faces=fan[None,:,:]+7*np.arange(len(blades))[:,None,None]
    uv=np.broadcast_to(shape[:,:2],xyz.shape[:2]+(2,))
    f.mesh.raw('ManganaVine',xyz.reshape(-1,3),normal.reshape(-1,3),uv.reshape(-1,2),
               faces.reshape(-1,3),np.clip(alpha.reshape(-1,4),0,255))


def _fruit(p,x,y,z,r):
    """Round fruit with a dry, flared calyx at the blossom end."""
    c=p.rng.choice(((231,32,14,255),(193,17,9,255),(214,65,16,255),(227,91,33,255)))
    p.round('Linen',x,y,z-r,r,1.902*r,8,c=c)
    p.drum('Stem',x,y,z-1.23*r,.277*r,.31*r,5,c=.76,top=.132*r)


def _tree(f, alternate):
    """Low multi-stem pomegranate with forked arms and fruit on outer wood."""
    rng=f.rng
    blades=[]
    for i in range(7):
        a=i*tau/7.+.104
        stem(f,[circle(0.,0.,.127,a,.32),circle(0.,0.,.241,a+.17,.064),
                circle(0.,0.,.452,a-.04,-.044)],.077,'Bark',.82,7)
    trunk=[(0.,0.,-.062),(.057,.003,.362),(-.034,.07,.78),(.015,.061,1.179)]
    stem(f,trunk,.178,'Bark',.926,11)
    for i in range(9):
        angle=i*2.4+alternate*.72
        base=trunk[1+i%3]
        h=(1.959+.219*i+rng.uniform(-.118,.21))*(.901 if alternate else 1.)
        spread=rng.uniform(1.05,1.3)*(1.063 if alternate else 1.)*(1.-.41*(i/9)**3)
        arm=[base,circle(0.,0.,.359,angle+.36,base[2]+.417),
             circle(0.,0.,spread*.621,angle-.071,h*.715),
             circle(0.,0.,spread,angle,h)]
        stem(f,arm,.089 if i%3==0 else .072,'Bark',.84,8)
        for j in range(9):
            start=arm[2+j%2]
            a=angle+j*2.4
            reach=rng.uniform(.22,.481)
            tip=circle(*start[:2],reach,a,start[2]+rng.uniform(.3,.818))
            fork=circle(*start[:2],reach*.64,a+.23,.5*(tip[2]+start[2]))
            stem(f,[start,fork,tip],.023,'Bark',.902)
            for k in range(4):
                b=a+k*1.63
                origin=tip if k%2 else fork
                reach=rng.uniform(.17,.387)
                twig=circle(*origin[:2],reach,b,origin[2]+rng.uniform(-.19,.279))
                f.rod('Stem',origin,twig,.009,.68,4,end=.44)
                if k==1 and rng.random()<.47:
                    x,y,z=twig
                    f.rod('Stem',twig,(x,y,z-.084),.007,n=4)
                    _fruit(f,x,y,z-.128,rng.uniform(.047,.076))
                for n in range(12):
                    ratio=(n+2)/13.
                    root=tuple(u+ratio*(v-u) for u,v in zip(origin,twig))
                    blades.append((root,b+n*2.39,rng.uniform(-.81,.995),rng.uniform(.128,.271),
                                   rng.uniform(.039,.079),rng.uniform(.571,1.163)*(.74+twig[2]*.095)))
    _leaves(f,blades,(99,149,91) if alternate else (85,138,147))


def _shrub(p, flowers):
    """Fine-leaved spreading shrubs, with small white blossom on some tips."""
    r=p.rng
    blades=[]
    for i in range(24):
        a=i*2.39996
        radius=.557*(1.-(i/24.)**2)**.5
        height=.41+i*.026+r.uniform(-.072,.14)
        start=(.059*cos(a),.059*sin(a),-.023)
        end=circle(0.,0.,radius,a,height)
        middle=circle(.0,.0,radius*.586,a+.12,height*.619)
        stem(p,[start,middle,end],.016,'Stem',.736,5)
        for k in range(4):
            b=a+k*2.4
            t=.48+.17*k
            root=tuple(q+t*(v-q) for q,v in zip(middle,end))
            tip=circle(*root[:2],r.uniform(.052,.143),b,root[2]+r.uniform(.02,.167))
            p.rod('Stem',root,tip,.006,n=3)
            if flowers and k==3 and i%3:
                f=p.sub(*tip)
                for j in range(5):
                    t=f.sub(a=72.*j)
                    t.face('Linen',[(0.,0.,.0),(.024,-.015,.003),(.039,0.,.021),(.023,.017,.006)])
                f.drum('Saffron',0.,0.,-.009,.012,.025,6)
            for j in range(10):
                u=.1*(j+1)
                pos=tuple(q+u*(v-q) for q,v in zip(root,tip))
                blades.append((pos,b+j*2.4,r.uniform(-.78,1.22),r.uniform(.091,.166),
                               r.uniform(.021,.054),r.uniform(.61,1.15)))
    _leaves(p,blades,(96,151,135) if flowers else (77,121,153))


def _edging(p,q,w,d,h,stone='Limestone',facing='OldBrick'):
    # Earth finishes just below the stone caps. A single proxy closes the
    # retaining wall and footing without per-slab collision.
    p.box(facing,0.,0.,-.051,w,d,h-.031,.013,c=.817,offset=True)
    p.slab('ClayLoam',0.,0.,h-.039,w-.254,d-.254,.055,c=.573)
    q.box('Collision',0.,0.,-.05,w+.034,d+.034,h+.05)
    for j,size in enumerate((w,d,w,d)):
        width=size if j%2==0 else size-.295
        n=max(1,round(width/1.316))
        t=p.sub(a=90.*j)
        for k in range(n):
            t.slab(stone,(k+.5-n*.5)*width/n,((d if j%2==0 else w)-.126)*.5,h,
                   width/n-.006,.172,.106,.012,c=p.rng.uniform(.755,.913),chip=.55,offset=True)


def _wall(p,q,span,gate):
    """North and south get arches. The garden cross-path opens between piers."""
    for s in (-1,1):
        end=span+.014
        width=end-2.421
        x=(end+2.421)*.5*s
        p.box('Rubble',x,0.,-.064,width,.369,1.784,.014,c=.819)
        for z in (.39,1.24):
            p.box('OldBrick',x,0.,z,width+.004,.396,.186,c=.851)
        q.box('Collision',x,0.,-.056,width,.425,1.911)
        n=round(width/1.382)
        for k in range(n):
            u=x+(k+.5-.5*n)*width/n
            p.slab('Limestone',u,0.,1.841,width/n-.006,.492,.139,.017,c=p.rng.uniform(.739,.933),chip=.88)
        h=2.529 if gate else 1.96
        u=s*2.242
        p.box('OldBrick',u,0.,-.034,.534,.618,h,.015,c=.884)
        p.box('Blocks',u,0.,-.041,.63,.697,.382,.022,c=.89)
        p.slab('MarbleCut',u,0.,h,.694,.751,.153,.019,c=.914)
        p.box('Verde',u,0.,h-.268,.559,.63,.074,.008,c=.834)
        q.box('Collision',u,0.,-.042,.648,.692,h+.042)
        if not gate:
            p.drum('Limestone',u,0.,h,.194,.081,12,c=.77,top=.157)
            p.round('Giallo',u,0.,h+.043,.158,.274,n=12,c=.93)
    if gate:
        p.arch('Battered',0.,0.,2.521,1.994,.455,.48,.772,n=34,rise=1.17)
        p.voussoirs('OldBrick',0.,0.,2.529,1.948,.571,.315,25,'MarbleCut',5,rise=1.126)
        p.arch('Limestone',0.,0.,2.528,2.295,.634,.126,.883,n=31,rise=1.476)
        q.arch('Collision',0.,0.,2.522,1.934,.588,.501,n=14,rise=1.11)


def _basket(p):
    """Split cane staves, woven bands, two handles and a mound of fruit."""
    p.lathe('Wood',0.,0.,0.,[(0.,.211),(.031,.226),(.29,.31),(.291,.289),(.077,.196)],20,c=.832)
    for j in range(21):
        a=j*tau/21
        p.rod('Rope',circle(0.,0.,.216,a,.02),circle(0.,0.,.311,a,.303),.012,n=4)
    for i in range(7):
        p.ring('Rope',0.,0.,.055+i*.04,.236+i*.0128,.017 if i==6 else .012,22,4,c=.864)
    for s in (-1,1):
        p.arch('Rope',0.,s*.299,.292,.079,.026,.02,n=9,rise=.133)
    for n,radius,z in ((11,.223,.285),(6,.121,.316),(3,.067,.391)):
        for j in range(n):
            _fruit(p,*circle(0.,0.,radius,j*tau/n+n,z+p.rng.uniform(-.01,.02)),.061)


def _ladder(p,q):
    """A three-footed picking ladder, high rungs narrowing towards the seat."""
    for s in (-1,1):
        p.beam('Cedar',(.452*s,-.573,-.021),(.196*s,.364,1.991),.062,.084,c=.737)
        p.rod('Rope',(.374*s,-.295,.547),(0.,.747,.547),.009,n=5,c=.834)
    p.beam('Wood',(.0,.877,-.032),(.0,.335,1.942),.081,.077,c=.829)
    for i in range(7):
        t=(i+1)*.121
        y=-.573+.937*t
        p.box('Wood',0.,y,2.012*t-.05,.957-t*.512,.125,.055,.006,c=.71,grain=1)
    p.box('Wood',0.,.342,1.943,.506,.261,.071,.009,c=.764,grain=1)
    p.rod('Iron',(-.267,.311,1.918),(.267,.311,1.918),.015,n=6)
    q.box('Collision',0.,.109,-.037,.906,1.451,.858)
    q.box('Collision',0.,.345,.801,.712,.965,1.201)


def _orchard(f,q):
    for a in (0.,90.,180.,270.):
        axial=a%180.==0.
        v=13.482 if axial else 10.524
        _wall(f.sub(a=a).sub(y=v),q.sub(a=a).sub(y=v),10.434 if axial else 13.392,axial)
    for sx in (-1,1):
        for sy in (-1,1):
            x,y=sx*10.524,sy*13.482
            f.box('Blocks',x,y,-.041,.529,.544,1.917,.019,c=.74)
            f.slab('Limestone',x,y,1.969,.661,.656,.142,.015,c=.844)
            q.box('Collision',x,y,-.041,.571,.581,2.01)
            t=f.sub(sx*5.947,sy*6.804)
            b=q.sub(sx*5.947,sy*6.804)
            _edging(t,b,6.712,8.999,.297)
            # Small open watercourse on the inner side of each fruit bed.
            for s in (-1,1):
                t.slab('Bedrock',-sx*3.013+s*.092,0.,.311,.089,8.673,.071,.011,c=.792)
            t.slab('Water',-sx*3.013,0.,.283,.101,8.655,.026,c=.681)
            for y0 in (-3.442,.913,3.97):
                t.slab('OldBrick',-sx*3.013,y0,.351,.332,.19,.052,.007,c=.874)
            if sx!=sy:
                _basket(t.sub(sx*.82,sy*1.042,.255))
                for k in range(4):
                    _fruit(t,*circle(sx*.82,sy*1.042,.438+.09*k,k*2.23,.317),.061)
            if sx==1 and sy==-1:
                _ladder(t.sub(-.817,.266,.256),b.sub(-.817,.266,.256))
            for j in (0,1):
                b.drum('Collision',sx*(j-.5)*1.642,sy*(j-.5)*4.392,.22,.206,1.497,n=8)
                # Shallow watering bowls around the roots, dark inside the
                # lip. Their diameter varies with the age of the tree.
                u=sx*(j-.5)*1.642
                v=sy*(j-.5)*4.392
                radius=.708 if j else .556
                t.drum('ClayLoam',u,v,.252,radius,.029,18,c=.313)
                t.ring('ClayLoam',u,v,.249,radius,.063,20,5,c=.652)


def orchard(p):
    """24 by 30 metres. Through paths on both axes, archways at +/- Y."""
    _group(p,'Orchard',_orchard)
    r=Random(24030)
    for side in (-1,1):
        garden.overgrown(p,side*10.272,side*8.312,1.842,side*90.,.411,1+int(side>0))
    for sx in (-1,1):
        for sy in (-1,1):
            t=p.sub(sx*5.947,sy*6.804)
            for j in (0,1):
                x,y=sx*(j-.5)*1.642,sy*(j-.5)*4.392
                angle=r.uniform(0.,360.)
                alt=(j==0)==(sx==sy)
                _plant(t.sub(x,y,.245,angle,r.uniform(.838,1.014)),
                       'FruitTree'+str(int(alt)),_tree,119.,alt)
            for j in range(8):
                k=('GroveGrass','Fern1','GroveFern','GroveGrass')[j%4]
                t.instance(k,sx*(2.514+r.uniform(-.18,.18)),j*1.051-3.592,.251,
                           r.uniform(0.,360.),r.uniform(.742,1.258),limit=49.)
            for j in range(5):
                t.instance('FH_GeorgeFlower'+str((j+sy)%3),-sx*(2.414+r.uniform(-.095,.125)),
                           j*1.639-3.309,.254,r.uniform(0.,360.),r.uniform(.863,1.095),limit=54.)
            for y in (-1,1):
                _plant(t.sub(sx*(1.297+y*.682),-sy*3.769,.25,79.*(sx+y),.883),
                       'Myrtle',_shrub,71.,True)
            for k in (-1,1):
                t.instance('GroveGrass',-sx*1.687,sy*1.246*k,.251,81.*k+64.*sx,.938,limit=41.)
                t.instance('GroveFern',sx*1.734,-sy*(.413+1.52*k),.245,94.*k+36.*sy,.779,limit=48.)
            garden.pot(p,2.769*sx,12.688*sy,-.003,'rose' if sx==sy else 'iris',r.uniform(0.,360.),.97)


def _shell(p):
    """A bronze conch pours from each corner. +X faces the water."""
    p.drum('Proconnesian',0.,0.,.324,.291,.193,8,c=.974,b=.017)
    p.drum('Verde',0.,0.,.503,.267,.053,8,c=.944)
    p.lathe('GroveVerdigris',0.,0.,.536,[(0.,.192),(.035,.211),(.079,.137),
             (.181,.119),(.241,.161),(.261,.134),(.269,.084)],18,c=.934)
    p.ring('DullGold',0.,0.,.723,.142,.013,18,5)
    p.rod('GroveVerdigris',(-.09,0.,.782),(.303,0.,.77),.071,n=13)
    p.rod('DullGold',(.285,0.,.771),(.319,0.,.775),.076,n=13)
    # Paired front and back faces fill the fluted fan between the ribs.
    last=None
    for j in range(13):
        theta=(j-6)*.172
        u=(-.156-.076*cos(theta),.347*sin(theta),.72+.376*cos(theta))
        spine=(-.008,0.,.776)
        if last:
            p.face('GroveVerdigris',[spine,last,u],.936)
            p.face('GroveVerdigris',[spine,u,last],.954)
            p.rod('Bronze',last,u,.011,n=5)
        p.rod('DullGold',spine,u,.008 if j%2 else .013,c=.921,n=5)
        last=u
    # Water follows a ballistic arc. Rings meet the water plane at the foot.
    last=(.321,0.,.775)
    for j in range(1,22):
        t=j/21.
        tip=(.321+1.151*t,0.,.775+.557*t-1.007*t*t)
        p.rod('Water',last,tip,.021-.009*t,c=1.19,n=7)
        last=tip
    for j in range(15):
        a=j*2.39996
        r=p.rng.uniform(.019,.139)
        p.round('Water',*circle(1.47,0.,r,a,.341+p.rng.uniform(.0,.101)),p.rng.uniform(.007,.014),
                .021+p.rng.random()*.027,n=5,c=1.184)
    for j,r in enumerate((.042,.103,.228,.341,.551)):
        p.ring('Water',1.471,0.,.351-.001*j,r,.009-.0014*j,29,5,c=1.1-.04*j)


def _pool(p,q):
    p.box('Bedrock',0.,0.,-.057,6.421,6.421,.199,.025,c=.773)
    p.box('Giallo',0.,0.,.128,6.314,6.314,.122,.016,c=.823)
    p.box('Verde',0.,0.,.226,6.267,6.267,.106,.009,c=.812)
    p.box('Water',0.,0.,.331,5.65,5.65,.018,c=1.064)
    q.box('Collision',0.,0.,-.066,6.438,6.438,.541)
    for a in (0.,90.,180.,270.):
        f=p.sub(a=a)
        b=q.sub(a=a)
        f.box('MarbleCut',0.,2.941,.326,5.652,.307,.142,.008,c=.947)
        f.box('Porphyry',0.,3.094,.351,5.61,.047,.042,c=.827)
        f.box('Giallo',0.,3.124,.379,5.629,.024,.019,c=.893)
        # A chain of inset lozenges between two unbroken marble fillets.
        for j in range(9):
            u=(j-4)*.624
            f.slab('MarbleCut',u,2.975,.491,.617,.449,.078,.009,c=p.rng.uniform(.884,1.016))
            f.sub(u,2.99,0.,45.).slab('Verde',0.,0.,.496,.153,.153,.017)
            f.sub(u,2.99,0.,45.).slab('Giallo',0.,0.,.4985,.067,.067,.012)
            for s in (-1,1):
                f.drum('Porphyry',u+.207*s,2.99,.483,.046,.014,8,c=.923)
        f.slab('MarbleCut',2.986,2.986,.503,.473,.473,.117,.019,c=.911)
        _shell(f.sub(2.853,2.853,0.,225.))
        b.drum('Collision',2.853,2.853,.431,.312,.652,n=8)
    for sx in (-1,1):
        for sy in (-1,1):
            f=p.sub(sx*5.831,sy*4.186)
            b=q.sub(sx*5.831,sy*4.186)
            _edging(f,b,1.711,4.315,.426,'MarbleCut','Verde')
            for s in (-1,1):
                f.box('Giallo',s*.843,0.,.176,.048,4.294,.057,.006,c=.834)
            # A resting seat on the north and south axes, facing inward.
            t=p.sub(sx*2.965,sy*5.812)
            for side in (-1,1):
                x=side*.782
                t.box('MarbleCut',x,0.,-.041,.265,.591,.443,.022,c=.929)
                t.box('Porphyry',x,0.,.238,.282,.612,.062,.009,c=.854)
                t.slab('Giallo',x,0.,.393,.364,.665,.083,.011,c=.911)
            t.slab('Proconnesian',0.,0.,.512,2.301,.744,.127,.021,c=.923,chip=.496)
            q.box('Collision',sx*2.965,sy*5.812,-.022,2.29,.739,.538)


def reflecting_pool(p):
    """16 by 16 metres. Four open approaches to a square pool with corner jets."""
    _group(p,'Pool',_pool)
    for i,sx in enumerate((-1,1)):
        for j,sy in enumerate((-1,1)):
            f=p.sub(sx*5.831,sy*4.186,.383)
            for k in range(3):
                row=f.sub(0.,(k-1)*1.327,0.,93.*i+127.*j+37.*k,(.911,1.206,.947)[k])
                _plant(row,'Laurel' if k==1 else 'Myrtle',_shrub,73.,k!=1)
            for k,v in enumerate((-.671,.679)):
                f.instance('FH_GeorgeFlower'+str(k+1),-sx*.429,v,0.,81.*j-94.*k,.736,limit=44.)
            garden.pot(p,sx*4.582,sy*5.809,-.006,'iris' if i==j else 'rose',38.+102.*j,.899)


def _crop(p, variety):
    """One row of bulbs, greens, or flowering aromatics. Repeat along the bed."""
    r=p.rng
    blades=[]
    count=(11,8,9)[variety]
    for j in range(count):
        x=(j+.5-.5*count)*(2.84/count)+r.uniform(-.047,.047)
        y=r.uniform(-.049,.049)
        if variety==0:
            # Pale bases and pointed, bending blue-green leaves.
            p.drum('Linen',x,y,-.031,.044,.137,7,c=(153,184,76,255),top=.034)
            for i in range(8):
                a=2.4*i+3*j
                h=r.uniform(.24,.51)
                w=r.uniform(.032,.081)
                u=p.sub(x,y,.05,a*180/pi)
                u.face('ManganaVine',[(0.,-.019,0.),(.027,-.022,h*.513),
                        (w,-.017,h*.868),(.051+w,0.,h),(.028,.012,h*.581),(0.,.018,0.)],
                        [(97,143,88,0),(81,138,167,7),(77,116,119,19),(126,194,215,32),
                         (91,164,193,9),(86,138,92,0)])
        elif variety==1:
            for i in range(19):
                blades.append(((x,y,-.012),i*2.4+j,r.uniform(.21,1.39),
                               r.uniform(.133,.292),r.uniform(.064,.129),r.uniform(.74,1.11)))
        else:
            for i in range(5):
                a=2.4*i+j
                z=r.uniform(.224,.492)
                tip=circle(x,y,r.uniform(.049,.156),a,z)
                p.rod('Stem',(x,y,-.012),tip,.004,n=4,c=.72)
                for k in range(10):
                    t=(k+1)*.081
                    root=(x+t*(tip[0]-x),y+t*(tip[1]-y),z*t)
                    blades.append((root,a+k*2.36,r.uniform(.119,.61),
                                   r.uniform(.09,.135),r.uniform(.014,.028),r.uniform(.76,1.21)))
                if i<3:
                    p.lathe('Linen',*tip, [(-.036,.009),(-.014,.018),(.0,.012),
                            (.014,.016),(.053,.004)],5,c=r.choice(((132,83,179,255),
                            (65,53,141,255),(163,143,196,255))))
    if blades:
        _leaves(p,blades,(136,173,133) if variety==1 else (98,157,201))


def _bench(p,q):
    # Four mortised legs and a split plank top, with a working shelf below.
    for s in (-1,1):
        for v in (-1,1):
            p.box('Cedar',s*1.861,v*.41,-.025,.132,.116,.97,.009,c=.745,grain=3)
        p.box('Wood',0.,s*.427,.723,3.862,.111,.159,.007,c=.739,grain=1)
    for j in range(5):
        p.slab('Wood',0.,(j-2)*.219,.952,4.332,.216,.076,.007,c=.769+.054*(j%3),grain=1)
        p.slab('Cedar',0.,(j-2)*.134,.231,3.792,.13,.047,c=.681,grain=1)
    q.box('Collision',0.,0.,-.023,4.323,1.083,.977)
    for i in range(5):
        k=.917+.066*(i%3)
        t=p.sub(.922+.439*(i%3),.268-.427*(i//3),.95,35.*i,k)
        for j in range(1+i%3):
            t.lathe('RoofClay',0.,0.,j*.101,[(0.,.097),(.03,.103),(.226,.161),
                    (.231,.176),(.27,.176),(.276,.143),(.057,.088)],14,c=.712+.064*(i%4))
    # Tray of seedlings with labels and a small iron trowel on the bench.
    t=p.sub(-.273,.024,.951,-4.)
    t.box('Wood',0.,0.,0.,1.367,.654,.166,.011,c=.863)
    t.slab('ClayLoam',0.,0.,.178,1.294,.584,.03,c=.442)
    for j in range(2):
        for i in range(5):
            g=t.sub((i-2)*.251,(j-.5)*.266,.176,73.*i+98.*j)
            for k in range(7):
                g.sub(a=51.*k).face('ManganaVine',[(0.,0.,0.),(.049,-.027,.06),
                            (.092,-.019,.082),(.118,.005,.139),(.05,.037,.079)],
                            [(81,119,84,0),(123,157,83,4),(92,141,123,7),
                             (132,182,144,12),(91,138,103,4)])
            if j and i in (1,3):
                g.box('Wood',-.078,.083,-.01,.057,.016,.204,.003,c=.959)
    p.rod('Wood',(-1.278,-.428,.978),(-1.573,-.28,.978),.022,n=8)
    p.rod('Iron',(-1.556,-.289,.978),(-1.625,-.251,.973),.013,n=7)
    p.sub(-1.744,-.193,.969,153.).floorpoly('Iron',[(-.117,-.032),(-.008,-.067),
              (.132,.0),(-.008,.067),(-.117,.032)],.0,.013)
    for i in range(6):
        p.drum('RoofClay',(i-2.5)*.493,.0,.229,.109,.209,12,c=.831,top=.16)
        p.drum('ClayLoam',(i-2.5)*.493,.0,.432,.131,.018,12,c=.577)


def _shelter(p,q):
    """Reed shade, twine, herbs hung to dry and long-handled tools."""
    for sx in (-1,1):
        for sy in (-1,1):
            t=p.sub(3.328*sx,1.238*sy)
            t.box('Cedar',0.,0.,-.027,.128,.142,2.641,.008,c=.68,grain=3)
            t.slab('Bedrock',0.,0.,.217,.316,.307,.256,.019,c=.797)
            t.beam('Cedar',(0.,0.,1.871),(-.659*sx,0.,2.541),.091,.096,c=.794)
            q.box('Collision',3.328*sx,1.238*sy,-.023,.23,.237,2.67)
        p.box('Cedar',0.,1.238*sx,2.489,7.482,.173,.152,.009,c=.821,grain=1)
    for j in range(12):
        x=(j-5.5)*.638
        p.box('Cedar',x,0.,2.639,.092,3.492,.112,.007,c=.752,grain=2)
        for s in (-1,1):
            for k in (-1,1):
                y=s*1.238+k*.027
                p.rod('Rope',(x-.069,y-.105,2.483),(x+.069,y+.105,2.775),.013,n=5,c=.883)
    for j in range(43):
        y=(j-21)*.079
        p.rod('Wood',(-3.712+p.rng.uniform(-.083,.029),y,2.771),
              (3.715+p.rng.uniform(-.124,.067),y,2.773),.032,c=p.rng.uniform(.681,1.039),n=6)
    q.box('Collision',0.,0.,2.605,7.448,3.434,.167)
    p.rod('Rope',(-3.332,1.237,2.307),(3.331,1.237,2.303),.018,n=6,c=.71)
    for i in range(10):
        x=(i-4.5)*.519
        z=p.rng.uniform(1.947,2.122)
        p.rod('Rope',(x,1.237,2.312),(x,1.237,z),.009,n=5)
        f=p.sub(x,1.237,z)
        for j in range(12):
            t=f.sub(a=137.*j)
            v=p.rng.uniform(-.429,-.218)
            t.rod('Stem',(.006,0.,.084),(.096,0.,v),.005,n=4)
            for k in range(3):
                h=v*(1.-.151*k)
                t.face('ManganaVine',[(.067,.0,h*.74),(.117,-.049,h),(.127,.0,h-.111),
                       (.089,.023,h-.044)],(151,118,85,0) if i%3 else (96,109,64,0))
        f.ring('Rope',0.,0.,-.029,.042,.012,9,4)
    for i in range(2):
        t=p.sub(2.48+i*.427,.731)
        t.rod('Cedar',(0.,-.097,.109),(0.,.512,1.764),.029,n=8,c=.866)
        t.rod('Iron',(0.,-.121,.067),(0.,-.021,.319),.033,n=7)
        if i:
            t.box('Iron',0.,-.12,.113,.354,.053,.054,.007)
            for j in range(6):
                x=(j-2.5)*.062
                t.rod('Iron',(x,-.119,.12),(x,-.193,.003),.009,n=5)
        else:
            t.profile('Iron',[(-.126,.173),(-.109,.058),(0.,.0),
                      (.109,.058),(.126,.173),(.084,.197),(-.084,.197)],-.121,.035)
    q.box('Collision',2.697,.899,-.013,.734,.745,1.774)
    _bench(p.sub(y=.371),q.sub(y=.371))


STEPS=((-1.78,.317),(0.,.464),(1.78,.639))
QUARTERS=((-1,-1),(1,-1),(-1,1))


def _quarter(p,sx,sy):
    return p.sub(sx*6.071,sy*4.967,0.,180. if sy<0 else 0.)


def _terraces(p,q):
    for i,(sx,sy) in enumerate(QUARTERS):
        t,b=_quarter(p,sx,sy),_quarter(q,sx,sy)
        for j,(at,h) in enumerate(STEPS):
            _edging(t.sub(y=at),b.sub(y=at),7.906,1.728,h,'Limestone','Rubble' if i==1 else 'OldBrick')
            # Branch of the irrigation rill, three stepped spills.
            for s in (-1,1):
                t.box('Bedrock',3.45+s*.156,at,h-.064,.091,1.798,.143,.013,c=.822)
            t.slab('Water',3.45,at,h+.031,.233,1.787,.098,c=.723)
            if j:
                t.box('Water',3.45,at-.898,h-.163,.211,.029,.193,c=.838)
        t.box('Limestone',3.45,-2.647,.221,.39,.097,.167,.009,c=.781)
        for side in (-1,1):
            u=2.504*side
            t.box('Cedar',u,2.379,.581,.113,.135,2.543,.008,c=.823,grain=3)
            b.box('Collision',u,2.379,.568,.124,.143,2.546)
        for n in range(4):
            t.box('Wood',0.,2.362,1.037+n*.575,5.227,.079,.086,.008,c=.706,grain=1)
        t.box('Cedar',0.,2.379,3.017,5.492,.141,.135,.014,c=.855,grain=1)
        for side in (-1,1):
            scale=.771+.038*((i+side)%3)
            top=.595+2.887*scale
            for post in (-1,1):
                x=1.149*side+.858*scale*post
                for sign in (-1,1):
                    t.rod('Rope',(x-.017*sign,2.247,top-.043),
                          (x+.04*sign,2.438,3.144),.011,n=5)
        b.box('Collision',0.,2.379,.583,5.089,.147,2.569)
    f=p.sub(6.112,5.893)
    _shelter(f,q.sub(6.112,5.893))
    f.box('Cedar',2.572,1.158,1.371,1.496,.136,.109,.012,c=.667,grain=1)
    f.beam('Cedar',(1.917,.761,.914),(1.917,1.163,1.469),.075,.085,c=.746)
    f.beam('Wood',(1.922,1.153,1.466),(2.32,1.158,1.392),.043,.061,c=.77)
    for j in range(3):
        p.box('Wood',3.188+j*.49,4.017,.0,.477,.392,.127,.007,c=.84,grain=1)
    q.box('Collision',3.679,4.017,.0,1.452,.396,.129)


def herb_beds(p):
    """24 by 18 metres. Three sets of raised beds and a shaded gardener's bench."""
    _group(p,'Terraces',_terraces)
    for j,(sx,sy) in enumerate(QUARTERS):
        t=_quarter(p,sx,sy)
        for i,(y,z) in enumerate(STEPS):
            for k in (-1,1):
                for s in (-1,1):
                    if i==2 and s==1:
                        continue
                    variety=(i+j+(s<0))%3
                    f=t.sub(1.524*k,y+s*.328,z-.043,
                            180. if k==1 else 0.,1.-.011*i)
                    _plant(f,'Crop'+str(variety),_crop,48.,variety)
            if i!=2:
                t.instance('FH_GeorgeFlower'+str((j+i)%3),-3.469,y+.033,z-.047,
                           94.*j+37.*i,.821,limit=39.)
        for k in (-1,1):
            garden.vine(t,1.149*k,2.295,.595,180.,.771+.038*((j+k)%3))
        garden.pot(t,-3.477,1.851,.597,'herbs',73.*j,.849)
    f=p.sub(6.112,5.893)
    for j,key in enumerate(('Pitcher','Jug','Jar')):
        f.instance(key,-1.932+.304*j,.472,.951,67.*j+4.,.947,limit=34.)
    for j,key in enumerate(('iris','herbs','rose')):
        garden.pot(p,3.188+j*.49,4.017,.124,key,81.*j,.697)
    garden.pot(f,3.45,-.568,-.006,'herbs',45.,1.105)
