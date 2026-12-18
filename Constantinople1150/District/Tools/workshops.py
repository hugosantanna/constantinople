"""Illustrative businesses on the Regia. Furnishings in shop-local metres.
The frame origin is at the mid-point of each front wall. Looking in from
the street the left side in plan is negative X. Inner floor at z = 0.
"""
from shopware import *
from house import STOCK
from street import view

def hoop(p,m,O,r,s=.006,n=22,rotation=0.):
    a=p.sub(*O,a=rotation)
    for j in range(n):
        def pt(k):return (r*cos(k*tau/n),0.,r*sin(k*tau/n))
        a.rod(m,pt(j),pt(j+1),s,n=6)
def curtain(f,s,x,y,z,w=1.34,h=2.21):
    # Weave and borders visible at arm's length.
    v=f.sub(x,y,z)
    v.rod('Cedar',(-w*.56,0,0),(w*.56,0,0),.026,n=10)
    for g in [-1,1]:
        v.box('Bronze',g*.51*w,-.083,-.118,.047,.236,.093,.009)
        v.round('Gilt',g*.568*w,0,-.044,.042,.084,n=12)
    rows=31;cols=37
    def pt(i,j):
        u=i/cols;t=j/rows
        a=2.171*u+1.9*t
        return ((u-.5)*w+.025*sin(a*6)*t*t,.043+.055*sin(u*42.+t*1.9)+.021*sin(u*13.1-a)+.036*t*t,-t*h+.023*cos(u*13+2*t)*t)
    for j in range(rows):
        for i in range(cols):
            co=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            key='Samite'+str(s) if i not in [0,1,cols-1,cols-2] and j not in (0,1,rows-3,rows-1) else 'Saffron' if i%2 or j%2 else 'Lapis'
            v.face(key,[pt(*q) for q in co],.958,uv=[(k/cols*2,l/rows*3) for k,l in co])
    for i in range(cols):
        a=pt(i,rows)
        v.rod('Saffron',a,plus(a,(.007,.007,-.077)),.004,n=5)
        if i%5==0:hoop(v,'Bronze',(pt(i,0)[0],0.,-.011),.051,.004,10,90.)
def dado(p,w,low,high,accent,i):
    # The foot of each lime-plastered wall is repeatedly patched up to
    # elbow height. A border separates it from the lighter upper coat.
    a=p.sub(0.,.014,0.)
    a.box(low,0.,0.,.022,w,.033,.734,.006,c=.699,chip=1.41)
    t=.691+.081*(i%4)
    a.box(high,0,0.,.583,w-.005,.039,t-.433,.008,c=.813)
    a.box('Cedar',0,.009,.067,w,.077,.093,.008,c=.658,grain=1)
    a.box(accent,0,.018,t+.109,w,.035,.073,.003,c=.784)
    a.box('Cream',0,.021,t+.145,w,.037,.008,c=.858)
    a.box(accent,0,.01,t+.244,w,.018,.019,.003,c=.713)
    if i%3:
        for k in range(round(w/.274)):
            u=-w*.5+.137+k*.274
            a.profile(accent,[(u-.051,t+.215),(u,t+.191),(u+.051,t+.215),(u,t+.238)],.031,.007,.799)
    for j in range(34):
        u=a.rng.uniform(-1.,1.)*(w*.5-.16)
        sc=a.rng.uniform(.018,.149)
        z=a.rng.uniform(.105,.63) if j%4 else t+.182
        edge=[(u+sc*cos(j+tau*k/9)*a.rng.uniform(.4,1.24),z+sc*sin(j+tau*k/9)*a.rng.uniform(.072,.54)) for k in range(9)]
        a.profile('Ash' if j%2 else 'Rubble',edge,.0215,.003,.591 if j%3 else .838)
    for s in [-1,1]:
        a.box('Wood',s*(w*.5-.033),.04,.087,.116,.106,3.213,.012,c=.721,grain=3,chip=.79)
def stallbench(p,q,x,y,a=0,w=1.86,d=.762,h=.824,mat='Pine'):
    f,g=inset(p,q,x,y,0,a)
    for i,j in product([-1,1],repeat=2):
        u=i*(w*.5-.115)
        v=j*(d*.5-.089)
        f.box('Cedar',u,v,.008,.109,.11,h-.061,.009,c=.736,grain=3,offset=True)
        f.beam('Wood',(u,v,h*.48),(u-.27*i,v,h-.086),.058,.078,.794)
        f.box('Iron',u,v,.036,.117,.117,.052,.004,c=.67)
        for z in [.171,h-.121]:
            f.rod('Iron',(u,v+j*.038,z),(u,v+j*.063,z),.009,n=6)
    for sign in [-1,1]:
        f.box('Wood',0,sign*(d*.5-.093),h-.18,w-.104,.078,.146,.01,c=.771,grain=1)
        f.box('Wood',sign*(w*.5-.106),0,.154,.072,d-.18,.071,.007,c=.754,grain=2)
    f.box('Cedar',0,0,.159,w-.048,.066,.06,.005,grain=1)
    rows=max(2,round(d/.218))
    for j in range(rows):
        f.slab(mat,0,(j+.5)*d/rows-d/2,h,w,d/rows-.003,.061,.006,c=.761+f.rng.random()*.19,chip=1.42,grain=1,offset=True)
    g.box('Collision',0,0,-.045,w*.985,d*.984,h+.061)
    return f.sub(z=h)
def cubby(f,x,y,z,w,d,h,accent='Bronze',plank='Wood'):
    # Closed paneled cupboard with worktop, projecting hinges, pegs,
    # recessed stiles and ring pulls. +Y front.
    a=f.sub(x,y,z)
    a.box('Char',0.,-.016,.031,w-.032,d-.059,h-.077,.009,c=.857,grain=1)
    a.slab('Cedar',0.,0.,h,w+.043,d+.042,.064,.009,c=.8,chip=1.,grain=1)
    a.box('Cedar',0.,0.,.057,w+.019,d,.074,.009,c=.761,grain=1)
    count=max(1,round(w/.633))
    for j in range(count):
        step=(w-.067)/count
        b=a.sub((j+.5-count*.5)*step,d*.5-.006,.143)
        for k in range(4):
            b.box(plank,step*((k+.5)/4-.5),-.005,.019,step/4-.004,.061,h-.238,.005,c=.68+a.rng.random()*.195,grain=3,offset=True)
        for s in [-1,1]:
            b.box('Cedar',s*(step*.5-.035),.033,.007,.053,.049,h-.216,.005,c=.872,grain=3)
            zz=(h-.236)*(.5+.31*s)
            b.box(accent,step*.24*(-1)**j,.056,zz,.442*step,.026,.038,.004,c=.841)
            b.box('Wood',0.,.034,(h-.313)*(.5+.5*s),step-.034,.047,.083,.006,c=.769,grain=1)
            for k in range(3):
                u=step*(.095+.136*k)*(-1)**j
                b.rod('Iron',(u,.074,zz+.017),(u,.056,zz+.017),.006,n=6)
        b.instance('RingPull',-step*.313*(-1)**j,.031,(h-.194)*.56,k=.737,limit=28.)
def stock(f,kind,width,row,variant):
    # Individual stocks and unequal spacing preserve the outline of each pot.
    rng=f.rng
    if kind in ('cloth','dyer'):
        n=max(1,int(width/1.06))
        for j in range(n):
            x=(j+.5-n*.5)*width/n
            if row%3==1:
                f.instance('Brocade'+str((variant+j)%4),x,.002,0.,rng.uniform(-2.1,4.1),.793,38.)
                continue
            for k in range(5):
                if rng.random()<.16:continue
                q=f.sub(x+(k-2)*.174,0.,0.,rng.uniform(-8,8))
                m=['Flax','Mulberry','Cinnabar','Ivy','Lapis','Saffron','Indigo'][(j+row+2*k+variant)%7]
                for layer in range(2 if k%2==0 else 1):
                    z=.083+.166*layer
                    q.rod(m,(0,-.199,z),(0,.174,z),.083,n=16)
                    for s in [-1,1]:q.rod('Saffron' if m!='Saffron' else 'Lapis',(0,.127*s,z),(0,.143*s,z),.0845,n=16)
                    q.rod('Pine',(0,.17,z),(0,.199,z),.021,n=9)
                    q.rod('Dark',(0,.19,z),(0,.201,z),.011,n=9)
        return
    sets={
        'potter':['DishUpBird','DishUpCat','Hydria','Jug','DishUpWhorl','CensingDish','Basin'],
        'silversmith':['SilverDish','Goblet0','Goblet1','NestedWeights','Goblet1','SilverDish'],
        'druggist':['Unguent0','Unguent1','Unguent2','Unguent3','Flask','MortarDish','SpiceWhite'],
        'tavern':['Jug','Goblet2','Pitcher','Goblet3','Flask','DishUpBird','Hydria','CensingDish'],
        'grocer':['ReedGrapes','ReedGrain','ReedFruit','RoundLoaf','ReedGreen','Jug','Storage']}
    lot=sets.get(kind,STOCK[kind])
    x=-width*.5+.033;count=0
    while x<width*.5:
        key=lot[(row*3+int(variant)+count)%len(lot)] if row%2==0 else rng.choice(lot)
        b0,b1=mesh_records[key]['bbox']
        s=rng.uniform(.798,1.073)
        if key.startswith('DishUp'):s=1.
        s=min(s,.418/(b1[1]-b0[1]),.446/b1[2])
        span=max(b1[0]-b0[0],b1[1]-b0[1])*s+.043
        x+=span*.5
        if x+span*.5>width*.5:break
        if rng.random()<.057:x+=span*.5+.043;continue
        yaw=rng.uniform(-9,9) if key.startswith(('DishUp','Nested','Unguent')) else rng.uniform(-60,60)
        y=rng.uniform(-.022,.019)
        f.instance(key,x,y,0.,yaw,s,limit=37.)
        if key in ['SilverDish','Bowl','RoundLoaf'] and rng.random()<.38:
            for l in [1,2]:f.instance(key,x+.003*l,y,.044*s*l if key!='RoundLoaf' else .112*s*l,-21*l,s,limit=35.)
        count+=1
        x+=span*.5+rng.uniform(.0,.111)
def cupboard(p,q,x,y,angle,width,kind,i,rows=3,carcass=True,plank='Cedar'):
    f,g=inset(p,q,x,y,0.,angle)
    high=.79 if carcass else .161
    H=high+.056+rows*.527
    if carcass:
        cubby(f,0,.302,0,width,.563,high,'Bronze' if i%3 else 'Iron',plank)
        stock(f.sub(0,.309,high),kind,width-.242,2,i)
    for j in range(2+int(width>3.4)):
        u=[-1,1,0][j]*(width*.5-.079)
        f.box('Wood',u,.132,high-.026,.091,.188,H-high+.134,.008,c=.77,grain=3)
        for k in range(rows):
            f.beam('Cedar',(u,.107,high+.527*k+.22),(u,.433,high+.527*(k+1)-.029),.048,.071,c=.723)
    for k in range(rows):
        z=high+(k+1)*.527 if carcass else high+k*.527
        f.slab(plank,0,.249,z,width,.453,.061,.006,c=.751+.055*sin(k),chip=.93,grain=1)
        f.box('Cedar',0,.476,z-.06,width+.023,.032,.052,.004,c=.851,grain=1)
        stock(f.sub(0,.276,z),kind,width-.285,k,i)
    f.box('Cedar',0,.194,H-.025,width+.131,.328,.07,.008,c=.79,grain=1)
    g.box('Collision',0,.292,-.059,width,.581 if carcass else .455,H+.14)
    return f


def bench_tools(a,kind='Metal'):
    # Five differently sized tongs, chasing tools and pin punches in slots.
    a.box('Cedar',0,.059,1.286,1.646,.103,.084,.007,c=.791,grain=1)
    a.box('Wood',0,.047,1.659,1.584,.086,.151,.008,c=.79,grain=1)
    a.box('Bronze',0.,.114,1.309,1.739,.009,.017,.002,c=.866)
    for j in range(9):
        f=a.sub(.171*(j-4),.113,1.417)
        f.rod('Iron',(0,-.083,.302),(0,.088,.302),.013,n=7)
        hoop(f,'Bronze',(0,.044,.281),.031,.005,13)
        m=['Cedar','Pine','Walnut'][j%3]
        if j%4<2:
            for s in [-1,1]:
                u=f.sub(a=180 if s<0 else 0)
                u.rod('IronTools',(-.054,.03*s,-.21),(.017,.03*s,.141),.011,n=7,end=.61)
                u.rod('IronTools',(.017,.03*s,.141),(.035,.03*s,.239),.008,n=7)
                u.rod('IronTools',(.035,.03*s,.239),(.009,.03*s,.279),.008,n=7)
                u.rod(m,(-.066,.03*s,-.266),(-.036,.03*s,-.129),.017,n=9)
            f.rod('Gilt',(0,.001,.057),(0,.054,.057),.013,n=8)
        elif j%4==2:
            f.rod('Wood',(0,.041,-.299),(0,.042,.28),.022,n=9)
            f.box('IronTools',0,.044,.177,.142,.063,.071,.01,c=.89)
            f.rod('Bronze',(.069,.043,.213),(.124,.043,.213),.026,n=8,end=.437)
        else:
            f.drum('Pine',0,.039,.031,.029,.224,n=11,b=.006)
            f.drum('Iron',0,.039,.037,.031,.016,n=11)
            f.drum('IronTools',0,.039,-.181,.014,.242,n=8)
            f.box('Pewter',0,.038,-.22,.054,.008,.066,.003)
def smithwork(a,b,i,w,d):
    t=stallbench(a,b,-w*.5+1.074,-d*.562,-90.,2.707,.89,.924)
    f=a.sub(-w*.5+.49,-d*.562,0,-90)
    bench_tools(f)
    t.instance('TrayBalance',-.274,.018,.002,-2.,1.,31.)
    t.instance('NestedWeights',.463,.24,.002,4.,1.02,24.)
    implements(t,.651,-.135,.003,-23)
    t.instance('Goblet0',1.067,-.114,.0,16.,1.04,33.)
    t.instance('Goblet1',1.138,.172,.0,22.,1.01,34.)
    for j in range(7):
        t.ring('Gilt' if j%2 else 'SilverScales',.893+sin(j)*.016,.083+cos(j)*.013,.005+.008*j,.036,.0032,n=26,sides=7)
    t.drum('Wood',-1.047,-.071,0,.203,.143,22,b=.018)
    t.drum('IronTools',-1.047,-.071,.136,.184,.028,29,b=.009)
    t.drum('SilverScales',-1.047,-.071,.164,.098,.003,27,b=.0008)
    t.ring('Gilt',-1.047,-.071,.168,.079,.0022,n=27,sides=5)
    t.rod('Pine',(-1.178,.251,.027),(-.768,.194,.027),.019,n=9)
    t.rod('IronTools',(-.801,.105,.037),(-.768,.284,.037),.037,n=12)
    for j in range(14):
        f=t.sub(.483+.174*sin(9.*j),.033*cos(j*3.1),.002+j*.0002,j*47)
        f.lathe('Gilt' if j%4==1 else 'Pewter',0.,.0,0,[(0,.006),(.001,.016),(.003,.016),(.002,.007)],17,c=.904)
    chest(a,b,w*.5-1.187,-1.34,103.)
    cupboard(a,b,w*.5-.438,-d*.541,90,d*.459,'silversmith',i,2,True,'Bark')
    # A low chest and a narrow display wall give small silver a dark ground.
    u,v=inset(a,b,-.42,-d+.484)
    curtain(u,2 if i==1 else 0,.0,.179,2.991,2.688,2.03)
    cubby(u,0,.459,0.,3.247,.811,.856,'Bronze','Bark')
    v.box('Collision',0,.46,-.091,3.243,.824,.982)
    t=u.sub(0.,.519,.859)
    for j in range(5):
        h=[.07,.181,.272,.181,.07][j]
        x=(j-2)*.607
        t.box('LeatherRed',x,.01,0,.458,.432,h,.008,c=.762)
        t.box('Gilt',x,.227,h-.046,.384,.004,.008)
        t.instance('SilverDish',x,0,h,0.,1.18,39.)
        t.instance('Goblet'+str(j%2),x,0.,h+.043,27*j,1.314,43.)
    for sign in [-1,1]:
        f=u.sub(sign*2.71,.16,0)
        f.box('Bark',0.,0.,.64,1.44,.123,1.911,.006,c=.648)
        for k in range(5):
            zz=1.73 if k==0 else 1.71+.477*sin(k*pi/2.+.51)
            x=0 if k==0 else .4*cos(k*pi/2.+.51)
            hoop(f,'BronzeScales',(x,.117,zz),.218 if k==0 else .137,.009,26)
            hoop(f,'Gilt',(x,.11,zz),.19 if k==0 else .114,.004,26)
            f.rod('Bronze',(x,.01,zz+.137),(x,.148,zz+.137),.009,n=7)
            f.round('Lentil' if k%2 else 'RubyDrop',x,.112,zz-.141,.019,.053,n=8)
        for x in [-.731,.731]:f.box('Wood',x,.031,.54,.082,.203,2.104,.007,c=.8)
def wheel(cnt,proxy,i):
    a=cnt;b=proxy
    # Upright spindle, flywheel, leather seat, foot rests and thrower's tools.
    a.drum('Bedrock',0,0,.007,.399,.084,n=26,b=.021)
    a.drum('Pine',0,0,.085,.116,.177,n=17,b=.014)
    a.drum('Wood',0,0,.173,.538,.08,n=33,b=.011)
    a.ring('IronTools',0,0,.211,.533,.013,34,6)
    for k in range(11):
        t=a.sub(a=360*k/11)
        t.box('Wood',.277,0.,.252,.449,.092,.032,.004,c=.739,grain=1)
        t.drum('Iron',.441,0.,.279,.014,.013,8)
    a.lathe('Cedar',0,0,.18,[(0,.076),(.142,.096),(.211,.056),(.481,.053),(.533,.071),(.563,.142),(.59,.15)],21,c=.764)
    a.drum('Pine',0.,0.,.734,.306,.069,29,c=.819,b=.012)
    a.drum('ClayLoam',0,0,.793,.274,.022,27,b=.003)
    a.lathe('Pottery' if i==3 else 'HoneyDip',0.,0.,.814,[(0,.115),(.016,.125),(.027,.095),(.069,.102),(.154,.166),(.205,.181),(.246,.14),(.271,.092),(.322,.057),(.361,.063),(.369,.078),(.38,.062),(.329,.044),(.26,.071),(.205,.162),(.14,.128),(.083,.092),(.033,.062)],32,warp=.016,c=.769)
    for j in range(7):
        z=.968+.014*j;r=.173+.012*sin(j*.59)-max(j-4,0)*.01
        a.ring('Earthenware',0.,0.,z,r,.0024,n=29,sides=5,c=.731)
    b.drum('Collision',0,0,-.052,.505,.967,n=12)
    stallbench(a,b,-.029,.827,0.,.657,.355,.486)
    a.instance('Tub',-.766,.309,.006,-71.,.963,38.)
    a.drum('ClayLoam',-.766,.309,.342,.232,.016,n=17)
    a.rod('Cedar',(-.869,.365,.287),(-.649,.464,.664),.017,n=9)
    b.drum('Collision',-.769,.304,-.02,.235,.443,n=9)


def pottery_room(a,b,i,w,d):
    # Public stock of finished vessels ready for sale.
    cupboard(a,b,1.637 if i==10 else 2.,-d+.567,0,w*.414,'potter',i,3,i==3,'Wood')
    for j in range(4):
        t,u=inset(a,b,-w*.5+1.012+j*.736,-d+1.021+.096*sin(j*4.),0,j*35)
        t.instance('Storage',k=.901+.056*(j%3),limit=48.)
        u.drum('Collision',0,0,-.035,.315,.962,n=10)
        t.drum('Cedar',0,0,.938*(.901+.056*(j%3)),.196,.031,21,b=.004)
    a.box('Cedar',-w*.5+2.119,-d+.661,1.361,3.063,.308,.083,.011,c=.841,grain=1)
    for j in range(7):a.instance('DishUp'+SHAPES[j%3],-w*.5+.89+.416*j,-d+.743,1.444,a.rng.uniform(-9,9),1.,29.)
    for k in [0,1,2]:
        x=-w*.5+.893+k*1.22
        a.beam('Wood',(x,-d+.486,1.107),(x,-d+.755,1.362),.047,.071)
        hoop(a,'Cedar',(x,-d+.656,2.246),.29,.025)
        hoop(a,'Basket',(x,-d+.654,2.246),.214,.007)
        for h in range(4):
            t=h*pi/4
            a.rod('Basket',(x-.287*cos(t),-d+.654,2.246-.287*sin(t)),(x+.287*cos(t),-d+.654,2.246+.287*sin(t)),.008,n=5)
    t=stallbench(a,b,w*.5-1.185,-d*.531,90.,d*.478,.917,.894)
    for k in range(3):
        x=(k-1)*.717
        t.instance('DishUp'+SHAPES[k],x,-.244,.0,0.,1.,33.)
        t.instance('Dish'+SHAPES[(k+1)%3],x,.196,.0,27*k,1.,31.)
        t.instance('CensingDish' if k%2 else 'Pitcher',x+.332,-.126,.0,34*k,1.,33.)
        for n in range(3):
            t.instance('Bowl',x+.343,.217,.044*n,-13*n,.744,36.)
    t.instance('Hydria',-1.462,.061,0.,13.,1.01,48.)
    t.instance('Jar',1.465,.114,.0,114.,1.081,46.)
    right=a.sub(w*.5-.52,-d*.513,.0,90)
    right.box('Cedar',0,.021,1.791,d*.401,.349,.068,.009,c=.73,grain=1)
    for k in range(9):
        if k in (1,6):continue
        key=['Hydria','Jug','DishUpWhorl','DishUpBird','DishUpCat','Pitcher','Pitcher','Basin','Flask'][k]
        right.instance(key,(k-4)*.357,.051,1.859,(-8+5*(k%3)) if 'Up' in key else 61*k,.767 if key in ['Hydria','Basin'] else 1.,45.)
    for k in [-1,1]:right.beam('Cedar',(1.288*k,-.018,1.423),(1.288*k,.189,1.838),.091,.074)
    for k in range(3):
        t,u=inset(a,b,-w*.5+.834+(.701 if k==2 else 0.),-1.132-(.704 if k==1 else .0))
        t.instance('Jar' if k==2 else 'Hydria',k=1.573,a=136*k,limit=40.)
        u.drum('Collision',0,0,-.07,.258,.787,9)

def cloth_room(a,b,i,w,d):
    # A compressed drawroom for the ground-floor handloom. All clearances
    # consider the weaver's stool and mounted spool basket.
    if i==12:
        place_loom(a,b,-w*.5+1.963,-d*.58,-90,0)
        cupboard(a,b,1.351,-d+.578,0,w*.457,'cloth',i,3,True)
        rug=a.sub(-w*.5+1.79,-d+.669,.0)
        curtain(rug,i%4,0,.077,2.827,1.67,2.13)
    else:
        f=a.sub(-w*.5+.587,-d*.49,.0,-90.)
        curtain(f,0,-.782,0.,2.986,1.761,2.234)
        curtain(f,1,1.097,0.,2.91,1.518,2.17)
        t,u=inset(a,b,-w*.5+1.452,-d*.521,.0,-90)
        rack_table(t,u,2)
        a.instance('Tub',-w*.5+1.247,-1.67,.0,19.,1.298,47.)
        b.drum('Collision',-w*.5+1.247,-1.67,-.044,.337,.562,n=9)
        for k in range(4):
            a.instance('Thread'+str(k),-w*.5+1.247+.148*cos(k*pi/2),-1.67+.148*sin(k*pi/2),.28,k*37,1.421,31.)
    chest(a,b,w*.5-1.194,-1.291,126.)
    x=-1.246 if i==12 else -.937
    center=1.093 if i==12 else 1.639
    if i==2:
        cupboard(a,b,-1.984,-d+.567,0.,3.491,'cloth',2,3,True,'Pine')
    else:cupboard(a,b,-1.459,-d+.587,0.,2.379,'cloth',1,3,False,'Pine')
    if i==2:
        curtain(a,3,center,-d+.789,3.024,2.461,2.284)
        t,u=inset(a,b,2.023,-d+1.83,0,7.)
    else:t,u=inset(a,b,2.448,-d+2.522,0,84.)
    rack_table(t,u,i)
    for k in range(3):
        t.instance('Thread'+str(k),.718-.16*k,-.199,.875,-11.*k,1.,36.)
    # Tie selvages to a roller and let the last span fall over the front.
    for k in [0,1]:
        m='Samite'+str((i+k)%4)
        q=t.sub(-.236+.48*k,.0,.83)
        for j in range(24):
            def edge(u,v):
                s=v/24;phi=min(pi/2,s*3.)
                return ((u-.5)*.414+.012*s*s*sin(13*u),.198+.194*sin(phi)+.015*sin(u*18+s)*s,.059-.195*(1-cos(phi))-.538*max(0.,s-.52)*1.67+.013*sin(u*13)*s)
            for l in range(15):
                pts=[(l,j),(l+1,j),(l+1,j+1),(l,j+1)]
                q.face(m,[edge(u/15,v) for u,v in pts],uv=[(u/15,-v/12) for u,v in pts])
def yarn_rack(a,b,i,w,d):
    f=a.sub(-w*.5+.813,-d*.532,.0,-90)
    f.rod('Cedar',(-2.19,0.,2.613),(2.19,.0,2.613),.046,n=12)
    for s in [-1,0,1]:
        f.beam('Wood',(s*1.95,-.456,2.258),(s*1.95,.039,2.613),.09,.083,c=.74)
        f.rod('Iron',(s*1.95,0,2.613),(s*1.95,0,3.448),.017,n=7)
    for j in range(10):
        t=f.sub((j-4.5)*.349,0.,2.61)
        m=['Mulberry','Turquoise','Ivy','Saffron','Cinnabar','Flax'][(i+j)%6]
        for n in range(7):
            length=f.rng.uniform(.869,1.188)
            prev=None
            for k in range(35):
                a0=tau*k/34
                cur=((n-3)*.028+.025*sin(4*a0+n)*sin(a0),.091*sin(a0)+.033*sin(n+2*a0),.061-length*.5*(1.-cos(a0)))
                if prev:t.rod(m,prev,cur,.016,n=5)
                prev=cur
        t.rod('Rope',(-.125,.123,-.336),(.132,.126,-.331),.009,n=6)
    cupboard(a,b,w*.194,-d+.593,0,w*.388,'dyer',i,2,i==6)
    if i==9:
        chest(a,b,2.92,-1.446,163.)
    t,u=inset(a,b,-w*.212,-d+1.194,0,-5.)
    rack_table(t,u,i)
    for k in range(3):
        x=w*.5-1.254;y=-d*.621+.671*k
        a.instance('ReedBasket',x,y,0.,37*k,1.079,46.)
        b.drum('Collision',x,y,-.071,.262,.411,10)
        for n in range(5):
            a.instance('Thread'+str((k+n)%4),x+.127*cos(n*tau/5),y+.127*sin(n*tau/5),.214,n*136.,.948,31.)
def hanging_herbs(p,length,i):
    p.rod('Cedar',(-length*.5,0,0),(length*.5,0,0),.026,n=10)
    for s in [-1,1]:
        p.rod('Iron',(s*length*.439,0.,.772),(s*length*.439,0.,0.),.009,n=7)
        hoop(p,'Bronze',(s*length*.439,0.,0.),.039,.006,13,90)
    n=round(length/.276)
    for k in range(n):
        if (k+2*i)%11==7:continue
        p.instance('FoliageTie'+str((i+k)%3),(k+.5-n*.5)*length/n,0.,-.021,k*67.,p.rng.uniform(.684,1.06),34.)
def pharmacy(a,b,i,w,d):
    # Low medicine counters below wall racks. Two rows of weighed goods,
    # corded stoppers, grinding bowls and writing equipment.
    width=min(w-2.054,6.61)
    for s in [-1,1]:
        cupboard(a,b,s*width*.254,-d+.544,0,width*.464,'druggist',i+s,3,True,'Wood')
    hanging_herbs(a.sub(-w*.5+.882,-d*.56,2.698,-90),4.256,i)
    t=stallbench(a,b,-w*.5+1.052,-d*.534,-90,d*.484,.94,.808)
    for j in range(4):
        x=(j-1.5)*.539-.78
        t.instance('Spice'+['Yellow','Black','Red','White'][j],x,.164,.002,25*j,1.,42.)
        t.instance('ReedGreen' if j%2 else 'ReedBasket',x,-.196,.0,31*j,.741,37.)
    for j in range(3):
        t.instance('MortarPestle' if j==1 else 'Unguent'+str(j),.779+.413*j,.179,.0,67.*(j%2),1.,34.)
    for j in range(6):t.instance('Unguent'+str(j%4),.703+.192*j,-.163,.0,-18+4*j,1.,37.)
    a.instance('Storage',-w*.5+1.055,-1.365,.0,89.,.942,57.)
    b.drum('Collision',-w*.5+1.055,-1.365,-.038,.336,.946,n=12)
    # A service table projects from the right-hand wall.
    t=stallbench(a,b,w*.5-2.077,-d*.521,-6. if i==5 else 39.,2.63,.962,.901,'Cedar')
    t.instance('TrayBalance',-.413,-.02,.0,-11,1.066,39.)
    t.instance('NestedWeights',-.967,.061,.0,-2,1.071,26.)
    t.instance('WritingKit',.931,-.066,.008,-4.,1.081,27.)
    t.box('Uncut',.396,.036,.002,.419,.302,.015,.003,c=.913,grain=1)
    t.box('Bark',.396,.035,.0,.46,.337,.009,.002,c=.73,grain=1)
    for j in range(17):
        x=.217+.249*(j//11)
        for l in range(4):
            u=x+l*.038
            t.box('BlackInk',u,.108-.023*(j%11),.017,.031-.009*sin(l*j),.0019,.0007,c=.681)
    implements(t,.812,.186,.005,16.)
    for k in range(3):
        t.instance('Unguent'+str(k),.204+k*.192,-.279,0.,33.*k,1.074,37.)
    for j in range(3):
        a.instance('PlankBox',w*.5-.951,-d+2.13,.489*j,4*j,1.,51.)
    b.box('Collision',w*.5-.951,-d+2.13,-.049,.782,.652,1.524)
def grocer(a,b,i,w,d):
    cupboard(a,b,1.453,-d+.599,0.,3.409,'grocer',i,3,False,'Wood')
    cupboard(a,b,w*.5-.489,-d*.529,90.,3.558,'grocer',i+1,2,True)
    hanging_herbs(a.sub(-.882,-d+1.031,2.773),3.479,2)
    t=stallbench(a,b,-w*.5+1.366,-d*.552,-90.,3.821,1.417,.639)
    for j in range(5):
        x=(j-2)*.718
        for k in [-1,1]:
            q=t.sub(x,.354*k,0.,a.rng.uniform(-7.,7.))
            key=['ReedFruit','ReedGrain','ReedGrapes','ReedGreen','ReedBasket'][(j+k)%5]
            q.instance(key,k=1.241,limit=42.)
            if key=='ReedBasket':
                for n in range(4):q.instance('RoundLoaf',0.,.0,.091+.109*n,47.*n,.941,33.)
    t.rod('Iron',(-1.891,-.461,-.063),(-1.891,-.461,1.547),.022,n=8)
    t.rod('Cedar',(-1.891,-.462,1.396),(1.87,-.462,1.396),.041,n=9)
    t.rod('Iron',(1.871,-.461,-.063),(1.871,-.461,1.547),.022,n=8)
    for k in range(12):
        s=t.sub((k-5.5)*.286,-.445,1.396)
        s.rod('Rope',(0.,0.,.03),(0,0,-.613),.006,n=5)
        for j in range(11):
            x=.053*sin(2.17*j);y=.051*cos(2.17*j)
            s.round(['Grain','Basket','Uncut'][k%3],x,y,-.546+j*.037,.043,.073,n=9,c=s.rng.uniform(.79,.98))
    for k in range(4):
        x=-w*.5+1.29+.664*k
        a.instance('Storage' if k%2 else 'Cooperage',x,-d+1.074,.0,47*k,.953,56.)
        b.drum('Collision',x,-d+1.074,-.048,.303,.915,n=10)
    for j in range(2):
        a.instance('PlankBox',-w*.5+.911,-1.536,j*.485,-23*j,1.,51.)
    a.instance('ReedFruit',-w*.5+.909,-1.528,.97,46.,1.123,45.)
    b.box('Collision',-w*.5+.909,-1.528,-.067,.737,.631,1.239)
def tavern(a,b,i,w,d):
    cupboard(a,b,-1.618,-d+.602,0.,3.727,'tavern',i,2,True)
    f=a.sub(-w*.5+.649,-d*.552,0,-90)
    curtain(f,1,.033,.029,2.866,2.53,1.827)
    for j in range(2):
        x=(-1 if not j else 1)*(w*.5-2.124);y=-d*.523
        h=7 if j else -7
        f,g=inset(a,b,x,y,0,h)
        t=stallbench(f,g,.0,.0,90.,2.619,1.083,.761)
        for s in [-1,1]:
            stallbench(f,g,.901*s,.0,90.,2.438,.343,.422)
            for k in range(3):
                seat=t.sub(.828*(k-1),.332*s,.0,0 if s<0 else 180.)
                seat.instance('Dish'+SHAPES[(j+k+s)%3],k=.942,limit=33.)
                seat.instance('Goblet'+str(2+k%2),.259,.086,0.,s*43,.841,33.)
                seat.rod('Bone',(-.172,-.107,.007),(-.172,.031,.007),.007,n=6)
                seat.round('Cedar',-.172,.049,.001,.022,.009,n=9)
        t.instance('CensingDish',0,.0,.0,-5.,1.119,32.)
        t.instance('RoundLoaf',-.637,.0,.0,44.,1.084,34.)
        t.instance('Pitcher',.74,.0,.0,132.,1.041,38.)
        if j==1:hang(a,x,y,3.351,1.859,'Lamp_GlassSingle',.53,.826)
    for j in range(4):
        x=w*.5-.924-.742*j;y=-d+1.019
        a.instance('Cooperage',x,y,0,27.*j,1.194,56.)
        b.drum('Collision',x,y,-.068,.317,1.071,n=11)
        a.instance('Hydria' if j%2 else 'Jug',x,y,.979,j*9.,1.081,42.)
    f=a.sub(w*.5-.601,-d*.527,0,90.)
    f.box('Cedar',0,.008,1.513,3.925,.357,.073,.007,c=.751,grain=1)
    for k in range(7):
        f.instance('Pitcher' if k%2 else 'Goblet2',.538*(k-3),.014,1.586,k*42,1.04,41.)
    hanging_herbs(f.sub(0,.143,2.623),3.781,i)
    for j in [-1,0,1]:f.beam('Wood',(1.496*j,-.172,1.253),(1.496*j,.166,1.553),.058,.081)


def walls(a,w,d,i):
    tone=['HoneyLime','DryRose','Lime','Milk','OldBrick'][i%5]
    color=['Indigo','Cinnabar','Mulberry','Ivy','Lapis'][i%5]
    for s in [-1,1]:
        f=a.sub(s*(w*.5-.391),-d*.504,.0,s*90.)
        dado(f,d-.964,'Rubble' if i%3 else 'OldBrick',tone,color,i)
    f=a.sub(.0,-d+.486,.0)
    dado(f,w-.92,'Bedrock',tone,color,i)
    # Full-width beaded band along the rear beam, partly hidden by stock.
    f.box('Cedar',0,.054,2.717,w-.822,.129,.177,.008,c=.722,grain=1)
    f.box(color,0,.131,2.753,w-.859,.041,.076,.002,c=.873,grain=1)
    f.box('Saffron',0,.156,2.774,w-.866,.016,.017,.002,c=.791,grain=1)
    for j in range(6):
        u=(j-2.5)*(w-.799)/6
        f.box('Cedar',u,.059,2.921,.111,.222,.441,.011,c=.695,grain=3)
        f.beam('Wood',(u,.01,2.791),(u,.438,3.391),.071,.128,c=.823)
def foundry():
    glazed();weigh();goblets();provisions()
def workshops():
    from trades import cashier,wax_shop,jewel_store,stockroom,skeins,currency,work_yards
    foundry()
    currency()
    TRADE={'silversmith':smithwork,'cloth':cloth_room,'druggist':pharmacy,
           'grocer':grocer,'tavern':tavern,'ceramics':stockroom,'jeweller':jewel_store,
           'cashier':cashier,'candles':wax_shop,'skeins':skeins}
    for x,y,yaw,w,d,i,kind in market_blocks():
        p,q=yardframe('Trades'+str(i).zfill(2))
        a,b=inset(p,q,x,y,.065,yaw)
        walls(a,w,d,i)
        TRADE[kind](a,b,i,w,d)
        p.mesh.save(limit=74.)
        q.mesh.save()
    work_yards()
    workshop_views()
def workshop_views():
    rooms=[];shops=[];paths=[[],[]];focus=[]
    for x,y,yaw,w,d,i,kind in market_blocks():
        f=streetFrame(None).sub(x,y,.059,yaw)
        n=kind.title()+str(i)
        def sight(name,x,y,tilt,angle,fov=82.,wait=1.64,warp=True,dark=False,z=.0):
            return stop(name,*f.pt(x,y,z),tilt,f.a+angle,wait,warp,dark)+[float(fov)]
        def near(name,x,y,u,v,h,field=53.,dark=False):
            phi=degrees(atan2(v-y,u-x));pitch=degrees(atan2(h-1.709,hypot(u-x,v-y)))
            focus.append(sight(name,x,y,pitch,phi,field,2.12,True,dark))
        rooms.extend([sight(n+'Work',.548,-3.071,-5.3,-158.,84.),
                      sight(n+'Right',-.513,-3.273,-7.5,-21.,82.)])
        shops.append(sight(n+'Front',.421,2.334,1.,-96.,82.,1.627,True,False,-.059))
        visits=paths[(i-1)//6]
        visits.extend([sight(n+'In',.492,1.833,-1.,-95.,77.,1.05,True,False,-.059),
                       sight('_'+n+'Floor',.119,-1.899,-3.,-105.,82.,.1,False),
                       sight(n+'Back',0.,-4.667,-7.,-91.,85.,1.234,False),
                       sight(n+'Out',.241,1.064,3.,81.,82.,.387,False,False,-.088)])
        if i==1:
            near('Scale',-2.394,-4.576,-w*.5+1.074,-d*.562+.274,1.346,56.)
            near('Chase',-2.977,-5.449,-w*.5+1.074,-d*.562-.927,1.113,53.)
            near('Metal',-.418,-d+2.635,-.397,-d+1.,1.197,58.)
        if i==2:
            near('Folds',.359,-5.297,1.712,-d+.958,1.667,56.)
            near('Wool',-1.341,-4.189,-w*.5+1.452,-d*.521,1.079,65.,True)
        if i==3:
            near('Stacks',-2.828,-4.192,-w*.5+1.432,-d*.526,1.031,49.)
            near('Bird',w*.5-2.136,-d*.531-.708,w*.5-.988,-d*.531-.708,1.123,33.)
            near('Dishes',w*.5-2.573,-d*.531,w*.5-.618,-d*.53,1.791,55.)
        if i==4:near('Loaves',-1.571,-4.63,-w*.5+1.356,-d*.552,.97,75.)
        if i==5:
            near('Mortar',-2.472,-5.715,-w*.5+1.128,-d*.534-1.192,1.,57.)
            near('Leaves',-2.223,-3.759,-w*.5+.882,-d*.56,2.416,55.)
            near('Bottles',1.984,-6.417,1.677,-d+.802,1.48,51.)
        if i==6:
            near('Coin',1.506,-d*.574,w*.5-2.591,-d*.55,.936,33.)
            near('Change',1.279,-d*.529,w*.5-2.277,-d*.55,1.19,66.)
            near('Record',1.749,-d*.477,w*.5-2.581,-d*.55,.918,43.)
        if i==10:near('Tapers',-2.274,-d*.487,-w*.5+1.164,-d*.524,1.196,56.)
        if i==11:near('Gems',-2.87,-d*.428,-w*.5+1.549,-d*.39,1.037,36.)
        if i==7:
            near('Shared',-.146,-4.111,-w*.5+2.124,-d*.523,.877,57.)
            near('Meal',1.817,-2.941,w*.5-2.124,-d*.523,.871,57.,True)
        if i==8:near('List',2.281,-4.46,w*.5-1.971,-d*.511,.988,51.)
        if i==9:near('Skeins',-1.56,-d*.571,-w*.5+1.531,-d*.54,1.25,79.)
        if i==12:near('Harness',-.938,-4.467,-w*.5+1.963,-d*.58,1.399,75.)
    focus.insert(7,view('Wheel',-104.631,-26.716,-.026,-22.1,156.4,2.14)+[48.])
    inspection('Details',focus)
    inspection('Awnings',shops)
    inspection('Work',rooms)
    for name,path in zip(['ShopEast','ShopWest'],paths):inspection(name,path)
