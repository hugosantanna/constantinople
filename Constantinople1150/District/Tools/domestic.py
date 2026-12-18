"""A second dwelling at the well south of the colonnades.
Two floors, a timber stair at the back, a real shaded gallery. All sizes
and contents are one reversible interpretation of a better-off home.
Local +Y looks out through the front door. All dimensions in metres.
"""
from fireside import *
from house import door,wood_window,hipped_roof,hardware,drape
from neighbours import balustrade,feet,stone_trim,canopy_roof
from lanes import yardframe
from fixtures import hang
from marble import paired
from street import view
W=7.304; D=6.96; TH=.421
G=.103; RISE=3.176; H=G+RISE; EAVE=H+3.286
L=-1.894; RIGHT=1.988; RUN=RIGHT-L; SY=-5.694; CLEAR=1.47
def home_frame():
    return streetFrame(None).sub(a=180.).sub(56.244,-36.835,0.,-.3526)
def chamber(key):
    p=home_frame()
    return point_pair(key,p.x,p.y,p.z,p.a)
def shell(p,q):
    # Return walls are built over an uncoursed plinth and tied to the
    # front with long beams projecting through the face at joist level.
    for side in [-1,1]:
        x=(W-TH)*side*.5
        for z,h,m in [(-.673,G+.834,'Rubble'),(G,H-G,'OldBrick'),(H,EAVE-H,'HoneyLime')]:
            p.box(m,x,-D*.5,z,TH,D-.034,h+.013,.015,c=.883,offset=True)
        q.box('Collision',x,-D*.5,-.774,TH,D,EAVE+.804)
    p.box('Battered',0,-D+TH*.5,-.673,W-.043,TH,EAVE+.701,.012,c=.897)
    q.box('Collision',0,-D+TH*.5,-.673,W,TH,EAVE+.789)
    q.slab('Collision',0,-D*.5,G,W,D,.381)
    p.slab('Flags',0,-D*.5,G-.026,W,D,.46,c=.757)
    # Rectangular coursed floor repairs, a foot track and a stone doorstep.
    for i in range(11):
        length=(D-.58)/11.;y=-.233-length*(i+.5)
        for j in range(9):
            x=(j-4.5+.49*(i%2))*.831
            if abs(x)>3.61:continue
            p.slab('Steps' if (i+j*4)%11==3 else 'Flags',x,y,G+(-.003 if j%2 else .0),.827,length-.004,.13,.009,
                c=p.rng.uniform(.635,.853),offset=True,chip=.918)
    for k in range(31):
        x=p.rng.uniform(-2.93,2.97);y=p.rng.uniform(-6.13,-.813)
        mark(p,'SootTrack' if k%7==0 else 'ShoeDust',x,y,G+.0023+.0001*k,.542,.319,2.61*k,.731)
    # Front openings through the wall. The windows have no false back.
    strips=[(-W*.5,-2.82),(-1.621,-.744),(.744,1.621),(2.82,W*.5)]
    for a,b in strips:
        p.box('OldBrick',(a+b)*.5,-TH*.5,-.738,b-a,TH,H+.752,.012,c=.941,offset=True)
    for s in (-1,1):
        q.box('Collision',(W*.25+.363)*s,-TH*.5,-.511,W*.5-.726,TH,H+.518)
        x=s*2.22
        p.box('OldBrick',x,-TH*.5,-.731,1.216,TH,G+1.811,.01,c=.891)
        p.box('OldBrick',x,-TH*.5,G+2.301,1.217,TH,H-G-2.274,.008,c=.899)
        wood_window(p,x,.012,G+1.048,1.217,1.273,0 if s<0 else 1,2,False,True)
        feet(p.sub(s*2.197,0),2.851,43+int(s),'Bedrock')
        p.slab('Limestone',x,-.207,G+1.093,1.612,.87,.101,.011,c=.791,chip=1.1)
        p.box('Cedar',x,-TH-.025,G+2.304,1.683,.181,.166,.011,c=.765,grain=1)
        for z in (G+.478,G+.574,G+2.692,G+2.792):
            p.box('Mortar',s*2.346,-.014,z,2.563,.082,.038,.005,c=.871,offset=True)
    stone_trim(p,W,9,H)
    p.box('OldBrick',0,-TH*.5,G+2.291,1.508,TH,H-G-2.399,.01,c=.912)
    q.box('Collision',0,-TH*.5,G+2.29,1.721,TH,H-G-2.116)
    door(p,0,.022,G-.039,1.46,2.302,True,'Shutter',True,fan=.363)
    p.box('Limestone',0,-.279,G-.075,1.878,.86,.112,.019,c=.792,chip=.81)
    p.slab('Steps',0,.487,G+.026,1.876,.454,.286,.019,c=.772,chip=.936,offset=True)
    for i in [-1,1]:p.box('Bedrock',.878*i,.465,G-.095,.133,.517,.133,.013,c=.641,chip=.801)
    q.slab('Collision',0,.107,G+.036,1.879,1.215,.234)
    q.sub(-.73,.117,G,107.).box('Collision',.687,0,0,1.392,.127,2.215)
    for s in [-1,1]:
        p.box('Wood',s*.733,-.296,G+.041,.104,.331,2.294,.01,c=.734)
    p.box('Cedar',0,-.301,G+2.281,1.87,.39,.132,.012,c=.786,grain=1)
    # All wall openings in the storey above start at the joist course.
    for a,b in [(-W*.5,-2.958),(-1.345,-.736),(.736,1.345),(2.958,W*.5)]:
        p.box('Ivory',(a+b)*.5,-TH*.5,H-.08,b-a,TH,EAVE-H+.124,.011,c=.932,offset=True)
    for s in (-1,1):
        q.box('Collision',s*2.187,-TH*.5,H-.061,2.912,TH,EAVE-H+.107)
        bifora(p,s*2.151,H)
    p.box('Wheat',0,-TH*.5,H+2.312,1.499,TH,EAVE-H-2.288,.009,c=.868)
    q.box('Collision',0,-TH*.5,H+2.318,1.554,TH,.991)
    p.box('Limestone',0,-.217,H+2.297,1.913,.647,.207,.019,c=.962,chip=1.02)
    p.slab('FloorBoard',0,-.153,H+.012,1.414,.683,.145,.008,c=.682,grain=1)
    for s in (-1,1):
        for y in (-.421,.127):
            p.drum('Bronze',s*.568,y,H+.011,.011,.002,9,c=.793)
    for s in (-1,1):
        p.box('Pine',s*.734,-TH*.5,H,.113,.509,2.319,.011,c=.793,grain=3)
        # Both leaves fold outward along the gallery wall.
        f=p.sub(.689*s,.091,H+.017,-s*172.)
        hardware(f,-.343*s,.001,.0,.667,2.264,'Shutter',True,True,True)
    for z,h,m in [(H-.334,.169,'Wood'),(H-.166,.131,'Cedar'),(EAVE-.278,.108,'PaleBrick'),(EAVE-.163,.127,'Cream')]:
        p.box(m,0,-.013,z,W+.08,.251,h,.009,c=.782,grain=1)
    for k in range(20):
        x=(k-9.5)*.355
        p.box('PaleBrick',x,.033,EAVE-.357,.135,.223,.122,.007,c=.827)
        p.box('Limestone',x,.054,EAVE-.311,.177,.25,.066,.009,c=.872)
    hipped_roof(p.sub(y=-D*.5),W,D,EAVE,.491,.371,.393,'Tiles',2)
    # Close the eaves and finish the inside ceiling. Dark boards and
    # diagonal cuts in the corner pieces catch light at the door.
    p.slab('FloorBoard',0,-D*.5,EAVE+.054,W-.426,D-.486,.124,c=.674,grain=2)
    for i in range(11):
        x=(i-5)*.621
        p.box('Cedar',x,-D*.5,EAVE-.254,.173,D+.241,.212,.012,c=.783,grain=2,offset=True)
        for s in (-1,1):
            y=-.373 if s>0 else -D+.373
            p.beam('Wood',(x,y,EAVE-.714),(x,y-s*.449,EAVE-.163),.103,.131,c=.725)
    p.mesh.flush()
def bifora(p,x,h):
    # Paired round-headed openings with a common sill, a slender turned
    # shaft and perforated fanlights held by radial metal ties.
    a=p.sub(x,-TH*.5,h)
    spring=1.973
    a.box('Ivory',0,0,-.075,1.635,TH,.893,.014,c=.843)
    a.box('Cream',0,0,.786,1.921,.687,.112,.011,c=.897,chip=.731)
    a.box('Bedrock',0,.033,.749,1.761,.571,.059,.007,c=.771)
    for s in (-1,1):
        a.spandrel('Ivory',s*.406,0,spring,.406,TH,EAVE-H+.019,16,c=.861)
        for side in (-1,1):
            a.voussoirs('PaleBrick',s*.406,.223*side,spring,.409,.128,.129,13,'Cream',4,c=.967,gap=.009)
            a.box('Limestone',s*.872,.206*side,.871,.143,.171,1.099,.013,c=.868,chip=.747)
            a.box('Cream',s*.882,.212*side,1.871,.236,.222,.126,.011,c=.907)
        a.rod('Iron',(s*.069,-.081,1.966),(s*.793,-.081,1.966),.014,n=7)
        for k in range(1,6):
            u=k*pi/6
            a.rod('Iron',(s*.406,-.084,spring),(s*.406+.412*cos(u),-.084,spring+.412*sin(u)),.009,n=6)
        for k in range(1,4):
            u=s*(.089+.159*k)
            a.rod('Bronze',(u,-.079,.875),(u,-.079,1.965),.012,n=7)
        a.rod('Iron',(s*.071,-.064,1.452),(s*.843,-.064,1.452),.01,n=6)
    a.lathe('Proconnesian',0,0,.876,[(0,.091),(.062,.093),(.092,.074),(.123,.071),(.911,.054),(.935,.073),
             (.952,.059),(1.001,.117),(1.028,.129)],18,c=.915)
    a.box('Cream',0,0,1.889,.279,.523,.112,.013,c=.892)
    a.box('Cream',0,0,.893,.239,.452,.058,.011,c=.859)

def landing(p,q):
    # Joist-and-plank ceiling with opening, not a ramp through a solid floor.
    # The stringers and rail are visual. A smooth support follows the treads.
    hi=SY+CLEAR*.5+.067
    for a,b,c,d in [(-3.37,3.37,hi,-.161),(-3.37,L,-6.682,hi),(RIGHT,3.37,-6.682,hi)]:
        rows=ceil((d-c)/.221)
        x=(a+b)*.5;y=(c+d)*.5
        p.slab('Cedar',x,y,H-.049,b-a,d-c,.083,c=.689,grain=1)
        q.slab('Collision',x,y,H,b-a,d-c,.133)
        for j in range(rows):
            v=c+(d-c)*(j+.5)/rows
            joint=a+.641*(4+j%3) if b-a>4.8 else b
            for u,t in ((a,joint),(joint,b)):
                if t-u<.01:continue
                p.slab('FloorBoard' if j%6 else 'Pine',(u+t)*.5,v,H,t-u-.003,(d-c)/rows-.003,.053,.004,
                    grain=1,offset=True,c=p.rng.uniform(.666,.883),chip=1.13)
                for k in (u+.049,t-.049):
                    p.drum('Wood',k,v,H-.001,.012,.002,7,c=.744)
    for j in range(11):
        x=-3.124+j*.641
        y=-D+.331 if x<L or x>RIGHT else hi+.021
        p.box('Cedar',x,(y+.231)*.5,H-.321,.162,.231-y,.209,.014,c=.691,grain=2,offset=True)
        p.box('Wood',x,.026,H-.377,.196,.441,.072,.008,c=.634)
        p.beam('Cedar',(x,-.388,H-.733),(x,-.856,H-.209),.119,.132,c=.762)
    p.box('Wood',0,hi+.022,H-.333,W-.24,.185,.232,.012,c=.723,grain=1)
    n=17
    f=p.sub(L,SY,G);g=q.sub(L,SY,G)
    z=RISE/n;step=RUN/n
    g.profile('Collision',[(-.085,-.18),(RUN+.033,-.18),(RUN+.033,RISE),(RUN-.109,RISE),(-.085,.023)],0.,CLEAR)
    for i in range(n):
        u=i*step
        f.slab('FloorBoard',u+step*.5-.006,0,(i+1)*z,step+.031,CLEAR+.024,.063,.006,c=f.rng.uniform(.658,.889),grain=2,offset=True)
        f.box('Pine',u+.02,0,i*z-.044,.068,CLEAR-.037,z+.063,.004,c=.766,grain=2)
        f.box('Wood',u-.012,0,(i+1)*z-.057,.025,CLEAR+.018,.029,.005,c=.694,grain=2)
        for s in (-1,1):
            f.drum('IronTools',u+.12,s*.647,(i+1)*z-.002,.009,.003,n=7,c=.662)
    for s in (-1,1):
        t=f.sub(y=s*(CLEAR*.5-.032))
        t.beam('Wood',(0,0,.046),(RUN,0,RISE+.047),.162,.348,c=.716)
        if s<0:continue
        for h,m,w in [(1.067,'Cedar',.091),(1.118,'FloorBoard',.056),(.338,'Pine',.064)]:
            t.beam(m,(-.046,0,h-.036),(RUN+.065,0,RISE+h+.053),w,w,c=.76)
        for k in range(n+1):
            a=t.sub(k*step,0,k*z)
            if k%5==0 or k==n:
                a.box('Cedar',0,0,-.019,.113,.112,1.166,.009,c=.733)
                a.drum('Wood',0,0,1.141,.084,.069,8,top=.041)
                a.round('Pine',0,0,1.206,.052,.093,n=8,c=.733)
            else:
                a.lathe('Pine',0,0,.27,[(0,.031),(.104,.043),(.151,.029),(.459,.022),(.548,.035),(.598,.024),(.838,.038)],n=7,c=.774)
        # Enclose the opening above, with no exposed fall at the low end.
        a=f.sub(RUN*.5,CLEAR*.5+.123,RISE)
        balustrade(a,RUN,.988)
        balustrade(f.sub(0,-.003,RISE,90),CLEAR+.241,.988)
        g.box('Collision',RUN*.5,CLEAR*.5+.059,-.118,RUN+.013,.196,RISE+1.15)
        g.box('Collision',-.023,0.,RISE-.144,.149,CLEAR+.284,1.159)
    # A dark cupboard under the stair. Tall iron straps wrap around it.
    f.profile('Cedar',[(.043,.008),(RUN,.008),(RUN,RISE-.091)],CLEAR*.5-.003,.124,.803)
    for k in range(22):
        x=.153+.168*k
        h=x*RISE/RUN-.231
        if h<.12:continue
        f.box('Wood' if k%4 else 'Cedar',x,CLEAR*.5+.062,.015,.163,.049,h,.004,c=f.rng.uniform(.56,.733),grain=3)
    door(f,RUN-.892,CLEAR*.5+.099,0.,1.136,1.608,False,'OldDoor',False)
    p.mesh.flush()
def loggia(p,q):
    depth=1.694;w=6.155
    f,g=inset(p,q,0,0,H)
    for i in range(29):
        x=w*((i+.5)/29.-.5)
        f.slab('Pine' if i%5==1 else 'FloorBoard',x,depth*.5-.068,.0,w/29-.004,depth+.401,.092,.007,
            c=f.rng.uniform(.652,.853),grain=2,chip=1.2,offset=True)
    g.slab('Collision',0,depth*.5-.073,0,w+.064,depth+.411,.207)
    for y in (.103,depth-.123):
        f.box('Wood',0,y,-.251,w+.13,.199,.182,.014,c=.761,grain=1)
    for u in [-2.989,-1.572,1.572,2.989]:
        a=f.sub(u,depth)
        a.box('Cedar',0.,-.054,-.31,.187,.194,2.966,.014,c=.712,grain=3,offset=True)
        for z in (.094,2.236,2.444):
            a.box('Wood',0,-.054,z,.231,.243,.058,.007,c=.668,grain=1)
            a.box('Pine',0,-.054,z+.052,.211,.224,.022,.004,c=.727)
        a.box('Wood',0,-depth*.5,-.421,.201,depth+.416,.203,.017,c=.671,grain=2)
        a.beam('Cedar',(0,-depth+.019,-1.348),(0,-.057,-.311),.173,.212,c=.686)
        a.box('Wood',0,-depth+.055,-1.477,.211,.171,1.191,.012,c=.688)
        a.beam('Pine',(0,-.067,1.926),(0,-.586,2.652),.132,.133,c=.717)
        for t in (-1,1):
            if abs(u+t) > 3.64:continue
            a.beam('Wood',(0,-.046,1.973),(.517*t,-.046,2.467),.111,.146,c=.792)
            for v in (2.142,2.314):a.rod('Iron',(.012*t,-.012,v),(.012*t,.074,v),.018,n=7)
    f.box('Pine',0.,depth-.062,2.419,w+.216,.247,.211,.013,c=.828,grain=1)
    canopy_roof(f,w+.662,depth+.413,2.684,.432)
    balustrade(f.sub(0,depth+.011),w,.97)
    g.box('Collision',0,depth,-.075,w+.081,.191,2.714)
    for s in (-1,1):
        balustrade(f.sub(s*w*.5,depth*.5,.0,s*90.),depth,.97)
        g.box('Collision',s*w*.5,depth*.5,-.071,.178,depth+.118,2.792)
    drape(f,-2.24,depth+.165,1.029,1.168,1.677,'Mulberry',1)
    f.instance('HerbPot2',-2.654,1.201,.003,31.,.929,44.)
    f.instance('HerbPot0',-2.579,.69,.003,31.,.613,34.)
    g.drum('Collision',-2.586,.931,-.057,.327,.638,11)
    f.instance('ReedBasket',2.418,1.226,.006,81.,1.2,44.)
    broadcloth(f,2.435,1.223,.268,.372,.276,1)
    broadcloth(f,2.437,1.229,.321,.418,.311,5)
    g.drum('Collision',2.448,1.233,-.042,.311,.476,11)
    f.box('Iron',1.137,depth+.117,.971,.139,.103,.126,.014,c=.749)
    hang(p,.739,depth-.123,H-.199,2.142,'Lamp_GlassSingle',1.675,.907)
    hang(f,2.129,depth-.099,2.469,1.86,'Lamp_GlassSingle',1.147,.793)
    p.mesh.flush()


def at_well():
    p=home_frame()
    # Expected capsule sole on the smooth flight. The horizontal centre
    # of a sphere sits above the vertical ray intersection on a grade.
    slope=(RISE-.023)/(RUN-.109+.085)
    middle=G+.023+slope*(RUN*.5+.085)+.31*(hypot(1.,slope)-1.)
    def see(k,x,y,z,pitch,turn,wait=1.306,warp=False,night=False):
        return stop(k,*p.pt(x,y,z),pitch,p.a+turn,wait,warp,night)
    inspection('WellHouse',[
        view('Colonnade',-52.74,.72,0.,6,-24,1.491,True),
        view('_Market',-54.244,7.329,.0,0,73,.081,False),
        view('Gap',-54.271,12.295,-.033,9,86,1.23,False),
        view('Turning',-54.218,21.312,-.014,8,112,1.417,False),
        see('Facade',-1.18,10.427,-.022,12,-87),
        see('Gallery',-.416,4.418,-.022,23,-73),
        see('Door',.11,1.344,-.022,1,-86),
        see('Inside',.042,-1.24,G,-8,-68),
        see('Food',-.517,-2.427,G,-17,-5),
        see('Kitchen',-1.735,-3.618,G,-12,44),
        see('_West',-2.572,-3.774,G,-9,-82,.091),
        see('Stair',-2.587,SY,G,27,2),
        see('_Toe',L-.264,SY,G,28,0,.074),
        see('_Mid',(L+RIGHT)*.5,SY,middle,21,0,.093),
        see('_Head',RIGHT-.06,SY,H,14,0,.071),
        see('Landing',2.565,SY,H,4,91),
        see('Upstairs',2.517,-3.954,H,-7,133),
        see('Table',.182,-3.797,H,-23,40),
        see('Alcove',-.49,-3.377,H,-9,149),
        see('Window',-.05,-1.476,H,1,63),
        see('Balcony',-.024,.89,H,-11,89),
        see('Line',1.24,1.06,H,-4,165),
        see('_Turn',-.008,1.029,H,1,-90,.093),
        see('Games',.04,-1.611,H,-15,-51),
        see('_Across',.07,-3.779,H,1,-18,.114),
        see('Down',2.564,-3.959,H,-17,-116),
        see('Steps',2.582,SY,H,-33,-178),
        see('_Top',RIGHT-.06,SY,H,-21,-180,.071),
        see('_Half',(L+RIGHT)*.5,SY,middle,-17,-181,.144),
        see('_ToeAgain',L-.264,SY,G,0,180,.074),
        see('_Foot',-2.543,SY,G,1,143,.098),
        see('Entry',-2.552,-3.735,G,2,53),
        see('_Elbow',-1.154,-3.39,G,1,38,.123),
        see('_Pass',.016,-1.623,G,0,84,.143),
        see('Return',.121,2.258,-.022,3,72),
        see('_Well',-.416,8.913,-.022,5,84,.128),
        see('Out',-1.315,15.549,-.017,5,166)])
    inspection('HousePortrait',[see(k,x,y,z,pitch,turn,3.692 if night else 1.712,True,night)+[fov] for k,x,y,z,pitch,turn,fov,night in [
        ('Yard',-2.527,9.14,-.022,11,-75,78,False),
        ('Doorpost',-.266,2.698,-.022,14,-111,48,False),
        ('Before',-.136,.534,G+.036,-9,-97,76,False),
        ('Dinner',.341,-2.418,G,-33,3,62,False),
        ('Hearth',-.751,-2.437,G,-21,164,69,False),
        ('Timber',-2.643,-5.707,G,21,0,72,False),
        ('Upper',2.551,-3.974,H,-8,139,78,False),
        ('Counters',.471,-2.544,H,-43,7,43,False),
        ('Cushions',-.716,-3.617,H,-26,152,53,False),
        ('View',-1.613,-.994,H,-7,103,78,False),
        ('Lamps',-.754,6.771,-.023,13,-82,71,True),
        ('Level',.026,-1.522,H,-13,-69,77,True)]])
def residence():
    p,q=chamber('GardenHouse')
    shell(p,q);landing(p,q);loggia(p,q)
    paired(p,q)
    contents()
    at_well()
def contents():
    gaming()
    for i in range(3):upholstery(i)
    p,q=chamber('HouseLowerRoom')
    a,b=inset(p,q,0,0,G)
    kitchen(a,b);supper(a,b);plaster(a,False)
    paired(p,q)
    p,q=chamber('HouseUpperRoom')
    a,b=inset(p,q,0,0,H)
    guest(a,b);plaster(a,True);tabula(a,b)
    paired(p,q)

def cube(p,x,y,z,angle,upper):
    # Small bone cubes. Opposite faces sum to seven.
    f=p.sub(x,y,z,angle)
    a=.0224
    f.box('Bone',0.,0.,0.,a,a,a,.00167,c=.911)
    count={1:[(0,0)],2:[(-1,-1),(1,1)],3:[(-1,-1),(0,0),(1,1)],4:[(-1,-1),(1,1),(-1,1),(1,-1)]}
    count[5]=count[4]+[(0,0)]
    count[6]=count[4]+[(-1,0),(1,0)]
    other=1 if upper in [2,5] else 2
    faces=(upper,7-upper,other,7-other,3,4)
    for k,n in enumerate(faces):
        for u,v in count[n]:
            d=.0058*u;e=.0058*v
            pos=[(d,e,a),(d,e,0.),(a*.5,d,e+a*.5),(-a*.5,d,e+a*.5),(d,a*.5,e+a*.5),(d,-a*.5,e+a*.5)][k]
            f.round('BlackInk',*plus(pos,(.0,.0,-.00132)),.00153,.00273,n=7,c=.632)
def gaming():
    # Small narrative reference to Agathias, Greek Anthology 9.482.
    # The board, inferred lines, colours, situation and player are conjecture.
    p=Frame(Piece('ZenoBoard',df=False))
    p.box('Wood',0.,0.,0.,.612,.553,.036,.005,c=.831,grain=1,offset=True)
    p.box('Cedar',0.,0.,.031,.584,.531,.013,.002,c=.923,grain=1)
    w=.0415
    for s in (-1,1):
        p.box('Wood',0,s*.269,.035,.615,.022,.027,.004,c=.724,grain=1)
        p.box('Wood',s*.297,0,.035,.024,.523,.026,.004,c=.786,grain=2)
        p.box('Bone',s*.275,0,.043,.004,.522,.002)
        p.box('Bone',0,s*.249,.043,.561,.004,.002)
        for k in range(26):
            u=(k-12.5)*.02
            p.box('Gilt' if k%6==0 else 'Bone',u,s*.269,.061,.007,.013,.002,c=.914)
        for j in range(12):
            q=p.sub((j-5.5)*w+.012*(-1 if j<6 else 1),.0,.044,s*90.)
            m='Bone' if (j+int(s>0))%2 else 'Black'
            q.floorpoly(m,[(.041,.0),(.206,-.016),(.243,-.016),(.243,.016),(.206,.016)],.0011,.0017,c=.862)
            q.drum('Bronze',.213,0,.0011,.006,.001,n=9,c=.873)
    for i,r in enumerate([.036,.029,.018,.008]):
        p.ring('Gilt' if i%2 else 'Bone',0.,.0,.045,r,.0018,n=16,sides=5,c=.817)
    # Fifteen of each, left as if someone will shortly resume their game.
    for m,k,pieces in [('Bone','Bronze',{6:7,9:1,10:2,23:2,24:2,1:1}),('Black','Giallo',{8:2,11:2,12:2,13:1,14:2,15:2,18:2,20:2})]:
        assert sum(pieces.values())==15
        for line,count in pieces.items():
            j=line-1 if line<=12 else 24-line
            s=1 if line<=12 else -1
            x=(j-5.5)*w+.012*(-1 if j<6 else 1)
            for i in range(count):
                y=(.225-.036*(i%5))*s
                a=p.sub(x+.0017*sin(i),y+.0014*cos(i),.046+(i//5)*.012)
                a.drum(m,0.,0.,0.,.0167,.0113,n=19,c=.875,b=.0011)
                a.ring(k,0.,0.,.011,.011,.00083,n=16,sides=5,c=.818)
                a.drum(k,0.,0.,.0109,.004,.0008,n=11)
    for x,y,turn,n in [(-.084,.007,17.,2),(.136,-.013,32.,6),(.186,.027,-21.,5)]:
        cube(p,x,y,.0446,turn,n)
    p.mesh.save(False)
    f=Frame(Piece('RattleBox',df=False))
    for s in (-1,1):
        f.box('Cedar',s*.065,0,.0,.015,.1,.183,.003,c=.733)
        f.box('IronTools',s*.065,.047,.011,.017,.014,.174,.002,c=.666)
        f.box('Cedar',0,s*.044,.048,.122,.013,.137,.003,c=.837)
        f.box('Bronze',0,s*.05,.143,.139,.009,.021,.002,c=.743)
        f.box('Bronze',0,s*.05,.051,.139,.007,.014,.002,c=.813)
        for i in range(5):
            f.rod('Bone',((i-2)*.026,s*.051,.152),((i-2)*.026,s*.057,.152),.002,n=6)
    for i in range(3):
        s=1 if i%2 else -1
        f.beam('Pine',(.052*s,0,.155-.036*i),(-.018*s,0,.133-.036*i),.079,.008)
    f.box('Cedar',0,.044,.001,.159,.24,.012,.002,c=.667)
    for s in (-1,1):f.box('Wood',s*.074,.053,.008,.013,.221,.019,.003,c=.688)
    f.mesh.save(False)
def upholstery(i):
    f=Frame(Piece('DayCover'+str(i),df=False))
    soft_box(f,['Mulberry','Lapis','Ivy'][i],.682,.581,.177,.178,i*.735,True,1.012,.956)
    for s in (-1,1):
        for t in (-1,1):
            f.rod('Rope',(.297*s,.243*t,.073),(.356*s,.292*t,.063),.006,n=6)
            a=f.sub(.356*s,.292*t,.008)
            a.lathe('Saffron',0,0,0,[(0,.02),(.033,.014),(.05,.006),(.064,.009)],n=11,c=.897)
            a.ring('Cardinal',0,0,.034,.012,.003,n=11)
    f.mesh.save(False)
def tabula(a,b):
    # A small inlaid board between two seats. Table legs and peg heads and
    # a run of bone along the rail distinguish it from the work tables.
    u=stallbench(a,b,1.619,-2.427,-8.,1.436,.891,.626,'Cedar')
    for s in (-1,1):
        u.box('Giallo',0.,s*.445,-.044,1.408,.003,.009,.001,c=.752)
        for k in range(28):
            u.box('Bone',.047*(k-13.5),s*.396,.0,.024,.013,.002,c=.819)
    u.instance('ZenoBoard',-.083,.01,.0,9.,1.,23.)
    u.instance('RattleBox',.358,-.13,.0,91.,1.,24.)
    u.instance('Jug',.534,.102,.0,26.,1.,32.)
    u.instance('Goblet2',-.534,.268,.0,41.,1.,27.)
    u.instance('Goblet1',.382,.239,.0,62.,.921,27.)
    u.instance('DishBird',-.532,-.128,.0,129.,1.,29.)
    for i in range(17):
        u.round('Olive' if i%4 else 'HoneyDip',-.533+.069*sqrt(i/17.)*cos(i*2.397),
            -.128+.069*sqrt(i/17.)*sin(i*2.397),.029,.016,.03,n=7,c=.877)
    saddle(a,b,1.52,-1.459,19,0)
    saddle(a,b,1.868,-3.372,-24.,1)
    a.instance('Weave2',1.664,-2.45,.002,-6.,(1.18,1.14,1.),51.)
    hang(a,1.717,-2.484,3.196,2.241,'Lamp_SilverDish',1.966,.958)


def plaster(p,above):
    # Hand-painted frieze and painted wood strip follow three different
    # runs. Leave the two real windows open and return into the reveals.
    side='DryRose' if above else 'Ash'
    top='Ivory' if above else 'Wheat'
    accent='Lapis' if above else 'Cinnabar'
    for f,w in [(p.sub(-3.221,-3.479,0,-90.),6.159),(p.sub(3.221,-3.479,0,90.),6.159),
                (p.sub(0,-6.547),6.423)]:
        f.box(top,0.,-.018,.0,w,.067,3.142 if above else 2.971,.006,c=.831,offset=True)
        f.box(side,0.,.027,.0,w,.051,.828,.009,c=.722,chip=.71)
        f.box('Wood',0.,.059,.007,w,.059,.131,.008,c=.698,grain=1)
        for z,c,h in [(.799,accent,.069),(.839,'Cream',.009),(.888,'Walnut',.014),
                      (2.486,accent,.031),(2.694,accent,.082),(2.721,'Cream',.016),(2.81,'Wood',.112)]:
            f.box(c,0,.033,z,w,.057,h,.003,c=.749,grain=1)
        count=round(w/.278)
        for j in range(count):
            x=w*((j+.5)/count-.5)
            z=2.603
            f.profile(accent,[(x-.113,z),(x,z-.081),(x+.113,z),(x,z+.081)],.023,.012,c=.731)
            f.profile('Cream',[(x-.084,z),(x,z-.064),(x+.084,z),(x,z+.064)],.031,.009,c=.883)
            f.profile('Cinnabar' if above else 'Walnut',[(x-.051,z),(x,z-.037),(x+.051,z),(x,z+.037)],.038,.008,c=.843)
            f.rod('Cream',(x,.039,z),(x,.044,z),.011,n=7)
        for j in range(32):
            x=p.rng.uniform(-.45*w,.45*w);z=p.rng.uniform(.174,2.416)
            mark(f,'FallenLime' if j%4 else 'Shroud',x,(.057 if z<.84 else .019)+j*.00037,
                 z,.137+.148*abs(cos(j)),.178+.164*sin(j*.63),color=.861,wall=True)
    for s in (-1,1):
        x=s*2.219
        a=p.sub(x,-.434,0.,180)
        a.box(side,0.,.012,0.,2.832,.067,.756,.007,c=.821)
        a.box(accent,0.,.027,.681,2.842,.064,.053,.004,c=.829)
        for k in [-1,1]:
            a.box('Cedar',k*1.339,.011,.0,.16,.174,2.954,.008,c=.681,grain=3)
        a.box('Wood',0.,.059,.007,2.823,.059,.129,.008,c=.754,grain=1)
        a.box('Pine',0.,.035,2.706,2.862,.148,.121,.011,c=.793,grain=1)
        if not above:
            for t in (-1,1):
                a.box('Wheat',t*.997,-.022,.752,.773,.113,2.239,.006,c=.841)
            a.box('Wheat',0,-.02,2.341,1.546,.122,.632,c=.837)
            a.box('Wheat',0,-.02,.753,1.549,.121,.317,c=.827)
    for i in range(2):
        if above:
            x=1.457 if i==0 else -2.53
            hang(p,x,-5.709,3.222,2.194,'Lamp_GlassSingle',2.924,.963)
        else:
            x=-1.546 if i==0 else 1.734
            hang(p,x,-3.661,2.973,2.057,'Lamp_SilverDish',2.785,.983)
def kitchen(a,b):
    # Work at the outer wall facing the eating area. A masonry stand with
    # lower timber doors, ash, two pieces of fuel, pan, jars and food.
    f,g=inset(a,b,-2.681,-1.927,0.,-90.)
    f.box('Battered',0,0,.0,2.341,.866,.547,.017,c=.698)
    f.slab('Bedrock',0,0,.633,2.392,.923,.134,.024,c=.692,chip=.889)
    g.box('Collision',0,0,-.026,2.413,.947,1.129)
    for t in [-1,1]:
        hardware(f,.681*t,.45,.043,.797,.398,'Wood',bar=False,stud=False)
        f.instance('RingPull',.471*t,.501,.239,0.,.717,31.)
    f.box('Steps',0,.417,.004,.359,.208,.497,.017,c=.624,chip=.711)
    f.instance('EmberPan',.56,.047,.633,14.,.97,34.)
    f.instance('IronCauldron',.56,.051,.977,-6.,.982,34.)
    mark(f,'SootTrack',.56,.016,.636,1.098,.803,3.181,.579)
    for i in range(4):
        mark(f,'SootTrack',.409+.139*sin(i*1.714),-.327+i*.001,1.231+.168*i,.923,.981,0.,.691,True)
    f.box('Pine',-.617,.071,.635,.713,.563,.037,.012,c=.772,grain=1)
    f.instance('ReedGreen',-.743,-.21,.683,-9.,.674,29.)
    f.instance('DishWhorl',-.797,.179,.673,29.,1.,27.)
    f.instance('MortarPestle',-.316,-.093,.671,-13.,.876,28.)
    for i in range(17):
        f.round('Grain' if i%4 else 'Paprika',-.484+.073*cos(i*2.391)*i/17.,.163+.083*sin(i*2.391)*i/17.,.671,.013,.018,n=6)
    f.rod('Bone',(-.142,.281,.693),(-.343,.14,.691),.011,n=7)
    f.round('Pine',-.349,.133,.675,.031,.018,n=8)
    # Short shelf with offset brackets and a peg rail.
    f.box('Pine',-.08,-.182,2.071,2.402,.323,.069,.009,c=.824,grain=1)
    for s in (-1,1):
        f.beam('Wood',(.939*s,-.331,1.789),(.939*s,-.04,2.111),.078,.086,c=.742)
    for i in range(8):
        f.instance(('Jar','Unguent1','Jug','Bowl','Pitcher','Bowl','Unguent0','Jug')[i],
            -1.04+i*.268,-.151,2.141,i*57.,.784,29.)
    hanging_herbs(f.sub(-.718,-.144,1.823),.764,2)
    hang(f,-.513,.163,2.897,2.262,'Lamp_GlassSingle',1.765,.741)
    for i in range(2):
        z=1.093
        a.instance('HerbPot'+str(i),-2.551+.692*i,-.355,z,i*121.,.863,32.)
    for x,r,name in [(-1.355,.213,'Hydria'),(-.781,.272,'Cooperage'),(-.105,.331,'Storage')]:
        a.instance(name,x,-4.444,.0,11+x*21.,.916,52.)
        b.drum('Collision',x,-4.431,-.022,r,.916,n=12)
def supper(a,b):
    f=stallbench(a,b,1.968,-2.303,-3.,1.667,1.049,.678,'Pine')
    a.instance('Weave1',1.911,-2.467,.002,-7.,(1.171,1.07,1.),37.)
    f.box('MilkCloth',-.094,0,.001,.588,1.096,.006,.001,c=.913)
    for s in (-1,1):
        f.box('MilkCloth',-.094,s*.543,-.284,.596,.011,.287,.004,c=.876)
        f.box('Lapis',-.094,s*.547,-.251,.596,.012,.029,.003,c=.819)
        f.box('Lapis',s*.237-.094,0,.006,.023,1.095,.003,c=.812)
        for j in range(27):
            x=(j-13)*.021-.094
            f.rod('Flax',(x,s*.547,-.277),(x+.007*cos(j),s*.549,-.324+.014*sin(j*2.1)),.004,n=5)
    for x,y,item,sc in [(-.413,.344,'DishBird',1.),(.491,-.287,'DishCat',1.),(.373,.291,'DishWhorl',1.),
            (-.568,-.267,'RoundLoaf',1.),(-.057,-.069,'CensingDish',1.034),(-.237,-.342,'Goblet3',.926),
            (.594,.315,'Goblet2',.894),(.711,-.247,'Goblet0',1.),(-.686,.177,'Jug',.933),(.477,.021,'Bowl',.913),
            (-.096,.318,'SilverDish',.786)]:
        f.instance(item,x,y,.01 if -.4<x<.21 else .001,21.+113*y,sc,37.)
    for i in range(29):
        f.round('Olive' if i%4 else 'Apples',.471+.104*sqrt(i/29)*cos(i*2.397),.021+.104*sqrt(i/29)*sin(i*2.397),
                .048+.027*sin(i),.019,.029,n=7,c=.914)
    for x,y,r,z,m in [(-.057,-.069,.106,.208,'Lentil'),(.373,.291,.092,.069,'Grain'),(-.413,.344,.073,.031,'HoneyDip')]:
        f.drum(m,x,y,z,r,.013,n=21,c=.783)
        for i in range(49):
            t=i*2.399
            u=(r-.013)*sqrt(i/49.)
            v=z+.007+.011*pow(sin(t*.671),2)
            f.round(m if i%5 else 'Grain' if m!='Grain' else 'Olive',x+u*cos(t),y+u*sin(t),v,.008,.011,n=7,c=.799+.132*sin(t*1.142))
    saddle(a,b,1.487,-1.433,-13.,1)
    saddle(a,b,2.111,-3.279,71.,2)
    f,g=inset(a,b,2.914,-2.326,0.,90.)
    f.box('Cedar',0,0,.043,2.592,.468,.347,.021,c=.756,grain=1)
    f.box('Pine',0,0,.364,2.626,.502,.082,.008,c=.764,grain=1)
    for j in (-1,0,1):
        f.instance('DayCover'+str((j+2)%3),.816*j,0,.444,3*j,.841,31.)
    g.box('Collision',0,0,-.046,2.646,.498,.679)
    for j in range(6):
        f.instance('DishUp'+['Cat','Whorl','Bird'][j%3],(j-2.5)*.403,-.074,1.761,(j%2)*8.-4.,.967,27.)
    f.box('Cedar',0.,-.111,1.694,2.768,.301,.067,.008,c=.793,grain=1)
    for j in (-1,1):
        f.beam('Wood',(j*1.023,-.229,1.38),(j*1.023,-.041,1.716),.094,.089,c=.733)
    a.instance('Pitcher',2.447,-.387,1.096,48.,.904,29.)
    a.instance('Jug',2.174,-.421,1.095,136.,.887,29.)
    hang(a,1.917,-2.081,2.932,1.891,'Lamp_GlassSingle',2.131,1.)


def guest(a,b):
    # Wool-covered day bench. The sleeping roll sits beneath a turned
    # post and a hanging. A separate door on the landing remains clear.
    f,g=inset(a,b,-2.633,-2.124,0.,-90.)
    f.box('PaleBrick',0.,.0,.0,3.047,.907,.253,.017,c=.742)
    f.slab('Pine',0.,.014,.306,3.077,.942,.078,.011,c=.785,grain=1)
    soft_box(f.sub(0,0,.301),'Flax',3.022,.897,.211,.091,.673,False,.564,.791)
    soft_box(f.sub(.293,.0,.488),'Indigo',2.261,.872,.122,.21,.792,True,1.119,.813)
    for k in range(3):
        y=.057-.114*(k%2)
        f.instance('DayCover'+str((k+1)%3),-.991+k*1.04,y,.489 if k==0 else .584,
            16.-17.*k,1.,42.)
    g.box('Collision',0.,.0,-.011,3.078,.942,.773)
    f.box('Pine',1.48,.435,.0,.102,.103,2.974,.01,grain=3)
    f.box('Wood',0.,.423,2.739,3.113,.111,.142,.009,grain=1)
    curtain(f,2,1.028,.458,2.727,.856,2.134)
    curtain(f.sub(1.482,.0,0.,-90.),0,0.,0.,2.671,.913,2.439)
    f.box('Cedar',0.,-.291,1.181,3.099,.179,.083,.007,c=.747,grain=1)
    f.box('Pine',-.039,-.193,1.987,2.996,.392,.079,.007,c=.754,grain=1)
    for s in (-1,1):f.beam('Pine',(1.192*s,-.421,1.561),(1.192*s,-.033,2.026),.093,.11,c=.749)
    for i in range(4):broadcloth(f,-1.233+.683*i,-.191,2.067,.543,.291,i+1)
    f.instance('PlankBox',1.177,-.181,2.143,0.,.746,24.)
    a.instance('Weave3',-1.34,-2.461,.003,0.,(.824,1.237,.985),41.)
    a.instance('CypressCoffer',-2.149,-4.311,.002,1.75,.911,51.)
    b.box('Collision',-2.149,-4.311,-.026,1.52,.683,.743)
    broadcloth(a,-2.489,-4.341,.644,.536,.319,5)
    a.instance('Comb',-1.793,-4.417,.646,-18.,1.017,17.)
    a.instance('Unguent1',-1.902,-4.221,.646,-41.,.869,18.)
    a.instance('Pitcher',2.517,-.201,.904,39.,.973,33.)
    a.instance('Bowl',2.229,-.177,.903,153.,.712,28.)
    a.instance('HerbPot1',-2.453,-.214,.905,94.,.627,31.)
    hang(a,-1.461,-2.403,3.182,2.241,'Lamp_GlassSingle',2.576,.862)
    # Festoon on the warm wall, hung between a timber rail and the rear
    # post. Keep the whole width of the turning at the top of the flight.
    a.instance('CourtHanging1',2.989,-2.559,2.613,90.,(.976,.432,.719),48.)
    a.rod('Pine',(2.989,-3.941,2.621),(2.989,-1.177,2.621),.027,n=9)
    for i in (-1,1):
        y=-2.559+i*1.374
        a.box('Cedar',3.081,y,2.543,.391,.12,.142,.008,grain=1,c=.801)
        a.round('Bronze',3.039,y+.084*i,2.596,.069,.139,n=11,c=.794)
