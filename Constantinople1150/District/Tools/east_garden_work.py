"""Bench trades in the East Gardens. Dimensions in metres, local +Y towards the door.

These are invented household arrangements. The centre shelf, bowls and central
herb hooks are omitted for these eight trades. Keep the overhead tie and scales.
"""

from math import cos, sin, tau

from mason import circle


def _peg(p,x,reach=.287):
    # The existing cedar tie is centred on y=-.44 with its underside at 1.848.
    p.rod('Iron',(x,-.425,1.91),(x,-.425+reach,1.91),.018,n=6)
    p.rod('Bronze',(x,-.443+reach,1.91),(x,-.411+reach,1.91),.026,n=7)


def _bin(p,x,w,h=.19,y=0.,d=.49,fill=None):
    p.box('Wood',x,y,0.,w,d,.049,c=.773,grain=1)
    for s in (-1,1):
        p.box('Cedar',x+s*(w*.5-.021),y,.048,.042,d,h-.048,c=.843,grain=3)
        p.box('Pine',x,y+s*(d*.5-.018),.049,w-.084,.036,h-.061,c=.832,grain=1)
        p.rod('Iron',(x+s*(w*.5-.055),y+d*.5-.008,.069),
              (x+s*(w*.5-.055),y+d*.5+.006,.069),.012,n=5)
    if fill:p.box(fill,x,y,.049,w-.087,d-.075,h-.092,c=.674)


def _leaf(p,a,x,y,z,r,lobed=False):
    pitch=.79*sin(2.57*a)-.126
    roll=.733*cos(3.58*a)
    def knot(u,v,h):
        return (x+r*(u*cos(a)-v*sin(a)),y+r*(v*cos(a)+u*sin(a)),
                z+r*(h+u*pitch+v*roll))
    base=(x,y,z)
    tip=knot(1.,0.,.036)
    vein=knot(.51,0.,.245)
    mat='MossTip' if sin(4.6*a)>.12 else 'GreenRush'
    for s in (-1,1):
        line=[base]
        if lobed:
            for u,v in ((.13,.263),(.231,.202),(.324,.463),(.553,.298),(.738,.344),(.69,.119)):
                line.append(knot(u,v*s,.132))
        else:
            line.append(knot(.52,.27*s,.136))
        line.append(tip)
        for u,v in zip(line,line[1:]):
            p.face(mat,[u,v,vein],.863+.114*s)


def _roots(p):
    # Nursery stock sold with the soil still tied round the roots.
    for i,(x,y,k) in enumerate(((-.96,-.008,1.14),(-.394,.062,.79),(.076,-.048,.978))):
        f=p.sub(x,y,a=31.+i*76.,k=k)
        f.lathe('Flax',0.,0.,0.,[(0.,.105),(.043,.163),(.124,.201),(.203,.196),(.278,.16),
                (.355,.068),(.41,.117),(.389,.063)],n=11,c=.813,warp=.079)
        f.ring('Rope',0.,0.,.352,.078,.016,n=10,sides=4)
        f.ring('Rope',0.,0.,.164,.207,.013,n=10,sides=4,c=.527)
        f.drum('ClayLoam',0.,0.,.363,.069,.032,n=9)
        for j in range(6):
            a=j*tau/6
            previous=circle(0.,0.,.073,a,.355)
            for r,z,shift in ((.179,.271,.078),(.216,.166,.007),(.177,.048,-.062),(.114,.009,-.042)):
                pt=circle(0.,0.,r,a+shift,z)
                f.rod('Rope',previous,pt,.011,c=.54,n=3)
                previous=pt
        joint=(.028,.011,.686)
        f.rod('Stem',(0.,0.,.386),joint,.038,n=6,end=.651)
        for j in range(4):
            a=2.4*j+i
            end=circle(0.,0.,.19,a,.908+j*.174)
            f.rod('Stem',joint,end,.022,n=5,end=.282)
            for n in range(12):
                t=.368+.057*n
                _leaf(f,a+n*1.813,*(u+t*(v-u) for u,v in zip(joint,end)),.155+.023*sin(3.32*n))
    _bin(p,.817,.914,.218,.008,.53,'ClayLoam')
    for j in range(8):
        x=.531+.197*(j%4)
        y=-.107+.207*(j//4)
        h=.421+.109*sin(j*4.64)
        p.rod('Stem',(x,y,.153),(x+.039,y,h),.011,n=4)
        for k in range(5):_leaf(p,k*2.4+j,x+.039,y,h-k*.021,.12)


def _dry(p):
    # Three stacked reed screens on open stiles, with fruit threaded to dry.
    for x in (-1.171,-.117):
        for y in (-.272,.196):
            p.box('WardEastTimber',x,y,0.,.071,.081,1.249,.006,c=.791,grain=3)
        p.box('Cedar',x,-.038,1.197,.086,.594,.069,.005,c=.913,grain=2)
        for h in (.107,.526,.95):
            p.beam('Pine',(x,-.289,h),(x,.21,h),.041,.062,c=.781)
    p.beam('Cedar',(-1.171,-.262,.071),(-.117,-.262,1.162),.056,.033,c=.687)
    for i,h in enumerate((.108,.529,.951)):
        p.box('Ware_Wicker',-.644,-.038,h,.978,.494,.058,c=.903)
        for s in (-1,1):
            p.box('Cedar',-.644,-.038+.251*s,h-.013,.994,.037,.081,c=.794,grain=1)
        for j in range(13):
            x=-1.047+.133*(j%7)
            p.round('DryRose' if (i+j)%3 else 'SaffronGrain',x,.091-.18*(j//7),h+.057,
                    .061,.077+.014*cos(j*3.6),n=5,c=.769+.209*sin(i+j))
    for i,x in enumerate((.229,.451,.675,.901,1.094)):
        _peg(p,x)
        n=(7,10,8,12,9)[i]
        prev=(x,-.174,1.914)
        for j in range(n):
            m=('DryRose','Grain','SaffronGrain')[(j//5+i)%3]
            z=1.793-(j+1)*.101
            u=x+.024*sin(i+j*.921)
            y=-.174+.027*cos(j*.761+i)
            r=.077+.013*cos(j*1.49+i)
            p.rod('Rope',prev,(u,y,z),.007,n=3)
            prev=(u,y,z)
            p.lathe(m,u,y,z,[(0.,.023),(.032,r),(.074,r*.81),(.097,.023)],
                    n=6,c=.768+.137*sin(j*4.1),warp=.152)
    _bin(p,.684,.982,.177,.046,.48,'SaffronGrain')
    for i in range(6):
        p.round('DryRose',.323+.142*i,.091*sin(i*1.4),.126,.072,.109,n=5,c=.811)


def _pruning(p):
    # Long handled billhooks hang by iron pegs. Their metal silhouettes read
    # against the pale plaster, well above the worker and the chopping block.
    for j,(x,k) in enumerate(((-1.01,.907),(-.423,.676),(.547,1.052))):
        _peg(p,x)
        g=p.sub(x,-.201,1.907,a=4.*j,k=k)
        g.arch('LeatherUmber',0.,-.001,-.103,.09,.032,.024,n=8)
        for s in (-1,1):
            g.beam('LeatherUmber',(.098*s,-.001,-.103),(.008*s,-.001,-.219),.024)
        g.rod('Cedar',(0.,0.,-.193),(0.,0.,-1.001),.043,n=8,end=.779)
        for z in (-.206,-.261,-.943):
            g.drum('Bronze',0.,0.,z,.046,.031,n=9)
        if j==0:
            g.profile('Iron',[(-.034,-.968),(.041,-.969),(.171,-1.114),(.312,-1.162),
                              (.362,-1.116),(.28,-1.264),(.156,-1.291),(-.041,-1.179)],
                      0.,.033,c=.93)
            g.profile('SaltGrey',[(.362,-1.116),(.28,-1.264),(.156,-1.291),(-.041,-1.179),
                                  (-.048,-1.201),(.154,-1.322),(.296,-1.28)],0.,.024,c=.737)
        elif j==1:
            # A hooked sickle and the narrower polished cutting edge.
            g.arch('Iron',.229,.0,-1.093,.188,.029,.086,n=13,start=151.,span=205.)
            g.arch('SaltGrey',.229,.0,-1.093,.168,.021,.021,n=13,start=151.,span=205.)
            g.profile('Iron',[(.398,-1.117),(.501,-1.113),(.389,-.923)],0.,.029)
        else:
            g.profile('Iron',[(-.087,-1.054),(-.083,-.918),(.128,-.897),(.29,-.842),
                              (.313,-1.128),(.19,-1.072)],0.,.082)
            g.profile('SaltGrey',[(.29,-.842),(.332,-.829),(.351,-1.136),(.313,-1.128)],0.,.047)
            g.drum('Pine',0.,0.,-1.114,.033,.117,n=8)
    # A worn end-grain block and the cut ends of bound rods of new wood.
    p.drum('GroveOakBark',-.847,.014,0.,.313,.282,n=15,top=.305)
    p.drum('Pine',-.847,.014,.28,.305,.021,n=15,c=.921)
    p.ring('Iron',-.847,.014,.199,.314,.011,n=15,sides=4)
    for i in range(5):
        p.box('Char',-.928+.054*i,.029*sin(i),.301,.009,.221+.098*cos(i),.002,c=.694)
    p.box('Cedar',-.911,.076,.302,.141,.254,.147,.009,c=.867,grain=2)
    p.rod('Pine',(-.853,.076,.376),(-.408,.056,.376),.027,n=8,end=1.25)
    for j in range(13):
        t=j*tau/9.
        r=.131 if j<9 else .057
        x=.026+.112*sin(j*3.181+.754)
        y=.027+r*cos(t)
        z=.188+r*sin(t)
        end=1.136+.12*sin(j*2.721)
        p.rod('Stem',(x,y,z),(end,y,z),.041,.928,n=6,end=.866)
        p.rod('Pine',(end,y,z),(end+.005,y,z),.033,.949,n=6)
    for x in (.243,.881):
        arc=[(x,.027+.176*cos(j*tau/14),.19+.176*sin(j*tau/14)) for j in range(15)]
        for u,v in zip(arc,arc[1:]):p.rod('Rope',u,v,.015,n=4)


def _honey(p):
    # Plaited hive cover. The open neck and long dipper mark the filling jar.
    g=p.sub(-.929,-.019)
    g.lathe('Ware_Wicker',0.,0.,0.,[(0.,.298),(.039,.311),(.423,.304),(.633,.253),
             (.762,.176),(.817,.091),(.833,.023)],n=16,c=.922)
    for z,r in ((.044,.311),(.271,.311),(.416,.307),(.599,.271),(.744,.184)):
        g.ring('Rope',0.,0.,z,r,.019,n=12,sides=4,c=.921)
    g.arch('Ware_Wicker',0.,.0,.818,.097,.051,.032,n=8)
    g.arch('Char',0.,.302,.047,.078,.019,.009,n=7)
    g.profile('Char',[(-.076,.047),(.076,.047),(.076,.093),(.047,.121),
                      (-.047,.121),(-.076,.093)],.305,.013)
    p.box('Indigo',.611,.031,.0,1.322,.523,.118,.009,c=.763)
    p.box('Saffron',.611,.299,.056,1.226,.016,.025,c=.94)
    for i,(x,y,k) in enumerate(((-.33,.021,1.037),(.225,.01,.818),(.692,-.081,1.06),(1.084,.097,.667))):
        f=p.sub(x,y,.118 if i else 0.,k=k)
        f.lathe('CreamSlip' if i in (1,3) else 'HoneyDip',0.,0.,0.,
                [(0.,.103),(.047,.118),(.189,.194),(.309,.186),(.386,.132),
                 (.418,.139),(.443,.141),(.443,.114),(.329,.129)],n=12,c=.921)
        for z,r in ((.17,.19),(.298,.192)):
            f.drum('Mulberry' if i%2 else 'Grain',0.,0.,z,r,.024,n=12)
        if i:
            f.lathe('Flax',0.,0.,.337,[(.0,.176),(.04,.139),(.117,.156),(.126,.104)],
                    n=10,c=.917,warp=.138)
            f.ring('Rope',0.,0.,.395,.146,.015,n=10,sides=4)
        else:
            f.drum('SaffronGrain',0.,0.,.38,.121,.017,n=10)
            f.rod('Pine',(.016,.0,.347),(.203,.038,.918),.019,n=7)
            f.rod('Pine',(.201,.038,.911),(.227,.043,.984),.047,n=7)
    # Small samples of golden comb on a cut plank.
    g=p.sub(.763,-.17,.815)
    _peg(p,.759)
    g.rod('Rope',(0.,0.,1.094),(0.,0.,.607),.009,n=4)
    g.box('WardEastTimber',0.,0.,.227,.581,.052,.431,.007,c=.822)
    for row in range(3):
        for col in range(4):
            x=(col-1.5)*.115+.027*(row%2)
            z=.341+.101*row
            g.profile('Grain' if (col+row)%2 else 'SaffronGrain',
                      [(x+.063*sin(i*tau/6),z+.063*cos(i*tau/6)) for i in range(6)],
                      .045,.047,c=.932)


def _basket(p,r):
    p.lathe('Ware_Wicker',0.,0.,0.,[(0.,r*.731),(.04,r*.764),(.164,r),(.193,r),
            (.193,r-.029),(.158,r-.022),(.055,r*.723)],n=14,c=.847)
    p.ring('Rope',0.,0.,.183,r,.019,n=13,sides=4,c=.862)


def _figs(p):
    # The original scale pans pass over the centre-left of the work surface.
    # Weights descend from a dark step. A scored wax record is on the right.
    p.box('Cedar',-.719,-.115,0.,1.107,.318,.111,.012,c=.752)
    for i in range(6):
        t=p.sub(-1.106+.321*(i%3),-.115 if i<3 else .191,.111 if i<3 else 0.,
                k=1.17-.122*i)
        t.lathe('UmberBronze',0.,0.,0.,[(0.,.099),(.036,.112),(.142,.087),
                (.163,.073),(.183,.033),(.225,.042)],n=9)
        t.drum('Bronze',0.,0.,.077,.107,.023,n=9,top=.103)
        t.arch('Bronze',0.,0.,.213,.042,.023,.023,n=6)
    f=p.sub(.834,-.109)
    f.box('Cedar',0.,-.032,.0,.854,.136,1.172,.009,c=.817,grain=3)
    f.box('Char',0.,.042,.093,.732,.025,1.017,c=.443)
    for x in (-.331,-.029,.277):
        f.box('DryRose',x,.061,.132,.009,.011,.929)
        for j in range(5):
            for i in range(1+(j*3+round(x*10))%4):
                u=x+.062+i*.046
                if u>.342:break
                h=.212+.173*j
                f.beam('Flax',(u-.022,.066,h),(u+.019,.066,h+.079),.012,.01,c=.786)
    # Round figs on the open half of the board.
    g=p.sub(.195,.059)
    _basket(g,.227)
    for i in range(11):
        x,y,z=circle(0.,0.,.149 if i<8 else .063,i*2.399,.12 if i<8 else .213)
        g.lathe('ManganaSkin' if i%3 else 'MossTip',x,y,z,
                [(0.,.024),(.048,.064),(.087,.049),(.13,.017)],n=7,c=.914)
    f.box('Cedar',.024,.115,.0,.477,.327,.035,c=.762)
    for i in range(3):f.box('Flax',.109,.107,.035+i*.013,.316,.221,.011,c=.879)


def _nursery(p):
    for side in (-1,1):
        x=side*.689
        _bin(p,x,1.168,.269,d=.569,fill='ClayLoam')
        for s in (-1,1):
            p.rod('Pine',(x+.436*s,-.087,.187),(x+.425*s,-.112,1.621),.029,n=6,end=.693)
        for j in range(3):
            h=.544+.47*j
            p.rod('Cedar',(x-.513,-.123,h),(x+.513,-.123,h+.013),.024,n=5)
        for j in range(2):
            u=x-.217+.477*j
            prev=(u,.037,.217)
            for i in range(8):
                t=.913*i+j+side*.919
                tip=(u+.145*sin(t),-.049+.048*cos(t),.366+.171*i+.048*j)
                p.rod('Stem',prev,tip,.016,.843,n=5,end=.812)
                for s in (-1,0,1):
                    a=t+1.26*s
                    length=.186+.054*cos(a*3.147)
                    _leaf(p,a,*tip,length,True)
                if i in (1,4,7):
                    h=(.544,1.014,1.484)[i//3]
                    p.rod('Rope',tip,(tip[0],-.129,h),.009,n=4)
                if (i+j)%3==1:
                    twig=(tip[0]-.133*side,tip[1]+.129,tip[2]-.064)
                    p.rod('Stem',tip,twig,.009,n=4)
                    for k in range(3):_leaf(p,k*2.391+i,*twig,.18,True)
                prev=tip


def _seed(p):
    # Bins are shallowest at the crown. Pull two of them clear of the face.
    g=p.sub(-.389,-.096)
    g.box('Wood',0.,-.188,.0,1.751,.053,1.206,c=.472)
    for i in range(5):
        g.box('Cedar',(i-2)*.431,.0,.0,.041,.386,1.214,c=.798,grain=3)
    for j in range(5):
        z=.293*j
        g.box('Pine',0.,.018,z,1.773,.425,.04,c=.723,grain=1)
        if j==4:continue
        for i in range(4):
            u=(i-1.5)*.431
            open_=(i,j) in ((0,2),(3,0))
            y=.214+(.182 if open_ else .0)
            m=('WardEastTimber','Cedar','Pine')[(j*3+i*2+j//2)%3]
            g.box(m,u,y,z+.044,.375,.038,.186,.005,c=.978,grain=1)
            g.rod('Bronze',(u,y+.019,z+.158),(u,y+.079,z+.158),.026,n=6,end=1.32)
            g.box('Flax',u+.104,y+.021,z+.093,.078,.009,.087,c=.919)
            if open_:
                g.box('Wood',u,y-.172,z+.044,.376,.323,.031)
                g.box('Grain',u,y-.112,z+.072,.343,.164,.129)
                for side in (-1,1):
                    g.box('Cedar',u+side*.178,y-.173,z+.044,.023,.333,.178)
    for j,(x,y,k) in enumerate(((.827,-.121,1.169),(1.167,.178,.77),(.686,.225,.661))):
        s=p.sub(x,y,k=k)
        s.lathe('Flax' if j!=1 else 'Ivy',0.,0.,0.,[(0,.143),(.091,.198),
                (.183,.206),(.286,.176),(.418,.146),(.503,.159),(.522,.132),(.437,.119)],
                n=10,c=.875,warp=.126)
        s.ring('Rope',0.,0.,.418,.153,.014,n=9,sides=4)
        s.drum('Grain' if j!=2 else 'Reddle',0.,0.,.471,.133,.09,n=9,top=.041)
        if j==0:
            s.rod('Pine',(.03,.0,.509),(.179,-.016,.932),.014,n=6,end=1.531)
            s.rod('Pine',(.179,-.016,.932),(.216,-.022,1.037),.038,n=6,end=.812)
    for x,mat in ((-.641,'Mulberry'),(-.27,'Flax'),(.426,'Saffron')):
        g.box(mat,x,.01,1.212,.281,.259,.129,.011,c=.902)
        g.box('Rope',x,.01,1.217,.028,.263,.128,c=.956)


def _sort(p):
    # A hand sieve hung on edge. The paired shallow crates catch the two grades.
    _peg(p,-.798)
    p.rod('Rope',(-.798,-.184,1.911),(-.798,-.184,1.639),.012,n=5)
    for side in (-1,1):
        p.rod('Rope',(-.798,-.184,1.863),(-.798+.264*side,-.184,1.551),.008,n=4)
    g=p.sub(-.798,-.184,1.206)
    g.arch('Pine',0.,0.,0.,.413,.088,.039,n=26,span=360.)
    for i in range(-5,6):
        t=i*.074
        h=(.413**2-t*t)**.5
        g.rod('Rope',(-h,.013,t),(h,.013,t),.006,n=3)
        g.rod('Rope',(t,.001,-h),(t,.001,h),.006,n=3)
    for i,x in enumerate((-.758,.761)):
        base=.043 if i==0 else .347
        if i:
            for y in (-.174,.19):
                for k in range(3):
                    p.box('Ware_Wicker',x,y,.111*k,.836,.301,.111,c=.806)
            p.box('Cedar',x,.0,.333,.983,.603,.035,c=.849)
        else:p.box('Ivy',x,.0,.0,1.059,.639,.043)
        g=p.sub(x,.0,base+.021*i)
        _bin(g,0.,.996,.151,.0,.53)
        for j in range(19):
            u=(j%6-2.5)*.141
            v=(j//6-1)*.148
            if j==18:u,v=.041,.013
            z=.045 if j<18 else .161
            g.round('Apples' if i else 'Grain',u,v,z,.073,.147+.012*sin(j*3.43),
                    n=6,c=.801+.169*cos(j*2.289))
            if j%3==0:
                _leaf(g,j*1.944,u,v,z+.142,.131)
    # The split handle reaches towards the hand, clear of the front bench line.
    f=p.sub(-.027,.014)
    _basket(f,.207)
    f.arch('Ware_Wicker',0.,.0,.169,.187,.031,.033,n=10)


_TRADES={
    9:('root cuttings',_roots), 33:('dried fruit',_dry),
    48:('pruning',_pruning), 54:('honey jars',_honey),
    61:('fig weights',_figs), 70:('vine nursery',_nursery),
    76:('seed stock',_seed), 87:('fruit sorting',_sort)
}


def dress(q,lot):
    """Return true if this room gets a task-specific display instead of five jars."""
    entry=_TRADES.get(getattr(lot,'u',None))
    if entry is None or getattr(lot,'service',None)!=entry[0]:return False
    entry[1](q.sub(y=-lot.depth+.802,z=.774))
    return True
