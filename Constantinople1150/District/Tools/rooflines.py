"""The sides and back lanes of the Mese. Independent, reversible stage.
The transformed shop mesh supplies the level of the rear eave. Cut an open
clay lip for each run of roof and support it at actual rafter positions.
Keep decoration on the outside of the shell, clear of the passage below.
"""
from occupied import *
from grove import pots,herbs
from neighbours import canopy_roof
from openings import tile,back_window,upper_bays,pans
from street import streetFrame,market_blocks,view

def height(i):
    from avenue import roof_level
    return roof_level(i,1+int(i%5 in (0,3)))

def tiles():
    # Half round cover with a moulded, open end. The lower sheet is the
    # roof itself. At this scale an opaque capped cylinder reads as a log.
    for i in range(3):
        key='CoverTile'+str(i)
        f=Frame(Piece(key,df=False))
        pitch=[.342,.377,.412][i]
        def pt(t,u,inner):
            r=.078-.009*t+.006*sin(min(1.,t*6)*pi)-.014*inner
            return (r*cos(u),.585-.418*t,.079+.418*t*pitch+r*sin(u))
        for k in range(8):
            a=pi*k/8;b=pi*(k+1)/8
            for j in range(2):
                s=.076 if j else 0.
                t=1. if j else .076
                for d in (0,1):
                    pairs=[(s,a),(t,a),(t,b),(s,b)]
                    # top normal at crown must be positive Z
                    if not d:pairs.reverse()
                    f.face('RoofClay',[pt(x,y,d) for x,y in pairs],.82 if not d else .46,
                           uv=[(x*.481,.81*y/pi) for x,y in pairs])
            f.face('RoofClay',[pt(0,a,1),pt(0,a,0),pt(0,b,0),pt(0,b,1)][::-1],.91)
        # short lip so the row holds up from underneath
        f.box('RoofClay',0,.515,.071,.195,.145,.021,.004,c=.701)
        f.mesh.save(False)
    for i in range(2):
        f=Frame(Piece('TailBeam'+str(i),df=False))
        f.box('Cedar',0,.198,-.187,.121,.549,.171,.009,c=.683+.082*i,grain=2,offset=True)
        if i:
            f.profile('Pine',[(-.049,-.181),(.049,-.181),(.036,-.224),(.027,-.25),(-.027,-.25),(-.036,-.224)],.471,.023,.668)
            f.rod('Iron',(0,.45,-.142),(0,.477,-.142),.012,c=.537,n=6)
        f.mesh.save(False)

def cornice(f,w,h,i):
    q=f.sub(z=h);rng=f.rng
    count=round((w-.072)/.194)
    for j in range(count):
        t=((j+.5)/count-.5)*(w-.072)
        q.instance('CoverTile'+str(i%3),t,rng.uniform(-.012,.029),rng.uniform(-.005,.005),rng.uniform(-1.14,1.61),
                   (rng.uniform(.954,1.048),1.,rng.uniform(.885,1.057)),limit=56.)
    q.box('Wood',0,.034,-.251,w+.041,.173,.215,.014,c=.62,grain=1,offset=True)
    q.box('Pine',0,.132,-.241,w+.053,.041,.049,.009,c=.781,grain=1,offset=True)
    step=round(w/.489)
    for j in range(step):
        x=w*((j+.5)/step-.5)
        q.instance('TailBeam'+str(int(i%4 in (1,2))),x,0.,.008,
            rng.uniform(-.7,.7),rng.uniform(.959,1.046),limit=71.)
    if i%3==2:
        q.box('Lime',0,.019,-.365,w-.14,.092,.097,.012,c=.724)
        for j in range(step):
            x=w*((j+.5)/step-.5)
            q.box('RoofClay',x,.073,-.346,.202,.033,.063,.004,c=.817,grain=1)

def crack(f,x,z,length,right):
    # Branches run from the corner of a window and stop in the lime.
    rng=f.rng
    y=.0071
    def down(a,reach,n,strength,s,fork):
        for i in range(n):
            dx=rng.uniform(-.423,.813)*reach/n
            b=(a[0]+dx*s,y,a[2]-reach/n)
            edge=(strength*(1.-.87*i/n),0,0)
            f.face('Smoke',[a,plus(a,edge),plus(b,edge),b],.506)
            if fork and i in (2,5):down(a,reach*.338,5,.52*strength,-s,False)
            a=b
    down((x,y,z),length,8,.0134,right,True)
def rubbed(f,x,z,w,h,seed):
    # Follow the edge of a lost lime coat. An irregular outline clips both
    # the long ceramic courses and mortar into one continuous chipped area.
    r=random.Random(seed+237);a=f.sub(x,.01,z)
    size=24
    for i in range(size):
        l=i/size;u=(i+1)/size
        def edge(t,s):
            radius=(max(.002,sin(t*pi))**.651)*(.411+.101*sin(t*11+seed)+.06*sin(t*21+seed*1.7+s*2)+.087*sin(t*59+seed*s))
            return ((t-.5)*w,.0,(radius*s+.16*(t-.5))*h)
        points=[edge(l,-1.),edge(l,1.),edge(u,1.),edge(u,-1.)]
        a.face('Scuffed',points,.89,uv=[((v[0]+seed*.37)/1.82,(v[2]+seed*.481)/1.76) for v in points])
    for j in range(6):
        mark(f,'ClayHole' if j%3 else 'Shroud',x+r.uniform(-.501,.501)*w,.0113+j*.00031,
             z+r.uniform(-.416,.416)*h,w*r.uniform(.211,.683),h*r.uniform(.13,.391),color=.914,wall=True)

def framework(f,w,h,i):
    # Irregular timber ties, bridle shoulders, short braces and repairs.
    rng=f.rng
    if i in (2,4,9,11):
        for s in (-1,1):
            n=int((h-3.76)/.327)
            for j in range(n):
                if j>6 and rng.random()<.34:continue
                b=rng.uniform(.22,.296) if j%2 else rng.uniform(.337,.521)
                f.box('Bedrock' if i!=4 else 'Limestone',s*(w*.5-b*.5-.06),.012,3.697+.312*j,
                      b,.135,.298,.018,c=rng.uniform(.673,.843),chip=.92,offset=True)
            f.box('RoofClay',s*(w*.5-.27),.041,3.99,.43,.104,.074,.007,c=.808)
    else:
        for s in (-1,1):
            t=s*(w*.5-.197)
            f.box('Cedar' if i%2 else 'Wood',t,.003,3.512,.171,.186,h-3.714,.012,c=.739,grain=3,offset=True)
            f.box('Char',t,.018,3.638,.206,.203,.138,.013,c=.71)
            f.box('Wood',t,.016,h-.443,.215,.211,.171,.013,c=.739)
            f.beam('Wood',(t-s*.032,.019,h-1.127),(t-s*.814,.022,h-.207),.118,.147,.744)
            for k in [3.543,h-.33]:
                f.rod('Iron',(t,.088,k),(t,.127,k),.023,c=.76,n=7)
        if i in (1,6,10):
            for side in (-1,1):
                xx=side*w*.135
                f.box('Wood',xx,-.012,3.647,.122,.147,h-3.839,.009,c=.727,grain=3)
                for z in range(4,int(h)):
                    f.rod('Bronze',(xx,.056,z+.25),(xx,.071,z+.25),.014,n=6,c=.534)
                if i==10:
                    f.beam('Pine',(xx,.024,6.633),(xx-side*.72,.018,5.988),.095,.088,.752)
    if i%3==1:
        rubbed(f,(1 if i%2 else -1)*w*.388,4.16,.997,.502,i)
    elif i in (3,5,8):
        rubbed(f,w*.116,h-1.364,.95,.564,i)
    for j in range(round(w*1.74)):
        x=rng.uniform(-.418,.418)*w
        z=rng.choice([h-.539,3.981,rng.uniform(4.,h-.486)])+rng.uniform(-.135,.107)
        mw,mh,c=rng.uniform(.21,.873),rng.uniform(.198,.609),rng.uniform(.842,1.)
        if any(abs(x-u)<mw*.5+.59 and z+mh*.5>v and z-mh*.5<v+t
               for k in range(1+int(i%5 in (0,3))) for u,v,b,t,_ in upper_bays(i,w,k)):continue
        if i in (6,10) and abs(x)<.61+.5*mw and z<6.25:continue
        mark(f,'PlasterPatch' if j%4 else 'ClayHole',x,.0031+j*.000071,z,mw,mh,color=c,wall=True)
    for s in (-1,1):
        if (i+s)%3==0:crack(f,s*.282*w+.445*s,4.407,.58,s)
        for j in range(3):
            mark(f,'OldWash',s*(w*.282+rng.choice([-.506,.471]))+rng.uniform(-.095,.095),.0053+j*.00021,
                 4.149,rng.uniform(.131,.267),rng.uniform(.366,.713),color=.858,wall=True)
    for k in range(1+int(i%5 in (0,3))):
        z=3.736+2.96*k
        for j in range(3):
            if j==1 and (i%3==1 or w<9.753):continue
            if j==1 and i==6 and not k:continue
            x=(j-1)*w*.282
            a=f.sub(x,0,z+.724)
            for s in (-1,1):
                a.beam('Cedar',(.421*s,.016,-.317),(.421*s,.251,-.095),.096,.077,.733)
                a.box('Cedar',s*.548,.134,0.,.076,.134,1.307,.006,c=.636,grain=3,offset=True)
                for r in (.167,1.044):
                    a.rod('Iron',(s*.542,.21,r),(s*.542,.21,r+.093),.019,n=7,c=.619)
                    a.rod('Iron',(s*.542,.19,r+.011),(s*.542,.253,r+.011),.013,n=7,c=.771)
            if (i+k)%3==2 and h>z+2.738:
                a.arch('Mortar',0,.043,1.457,.722,.124,.125,n=16,rise=.285)
                a.voussoirs('RoofClay',0,.114,1.457,.722,.063,.121,13,'Bedrock',6,.797,rise=.286,gap=.011)
            if i in (1,3,5,10) and (i+k+j)%2 and (i+k)%3!=2:
                a.box('Pine',0,.115,1.436,1.697,.45,.106,.012,c=.69,grain=1,offset=True)
                for t in [-1,1]:a.box('RoofClay',t*.766,.147,1.354,.097,.304,.117,.009,c=.773)


def leaves():
    # The lobes are folded about the midrib. One connected piece per leaf
    # group. Facing both sides lets the sun pick them out from below.
    clone('VineGreen','Olive',0x72913e,both=True,foliage=True)
    for n in range(4):
        p=Frame(Piece('VineSprig'+str(n),df=False))
        r=p.rng
        fork=(.006,.011,.022)
        for k in range(9):
            phi=k*2.389+1.674*n
            a=r.uniform(.064,.217)
            s=(cos(phi)*a,r.uniform(.018,.181),a*sin(phi)*.729)
            b=plus(s,(0,.011,-.049))
            p.rod('Stem',fork,s,.0031,c=.616,n=4,end=.38)
            y=p.sub(*s,phi*33,r.uniform(.468,.936))
            # Heart shaped palmate margin with a sinus at the stalk.
            edge=[(0,.007),(.019,-.013),(.036,-.036),(.078,-.009),(.109,.021),
                  (.079,.043),(.131,.081),(.107,.085),(.101,.109),(.062,.093),
                  (.067,.129),(.035,.124),(.047,.157),(0,.202)]
            tint=shade(r.uniform(.548,1.),r.uniform(-.099,.162))
            for side in (-1,1):
                def corner(t):
                    x,v=t
                    return (x*side,.654*v-.244*x+.096*abs(x)*sin(v*112),-v+.277*x)
                base=(0,.061,-.087)
                for j,(u,v) in enumerate(zip(edge,edge[1:])):
                    pts=[base,corner(u),corner(v)]
                    if side<0:pts.reverse()
                    y.face('VineGreen',pts,[shade(.681),tint,tint])
                y.rod('VineGreen',(0,0,.004),base,.00174,n=4,c=.96)
                for j in (4,6,10):
                    y.rod('VineGreen',(0,.012,-.017),corner(edge[j]),.00132,n=4,c=.913,end=.166)
            fork=b if k%2 else s
        p.mesh.save(False)
    for i in range(2):
        f=Frame(Piece('Cluster'+str(i),df=False))
        f.rod('Stem',(0,0,0),(.018,.002,-.193),.006,n=5)
        for k in range(5):
            n=9-k
            for j in range(n):
                x,y,z=circle(.013,0.,.044-.008*k,2*pi*j/n+.791*k,-.074-.024*k+f.rng.uniform(-.013,.013))
                f.round('Olive' if i else 'Grape',x,y,z,.017,.023,6,c=f.rng.uniform(.661,1.))
        f.mesh.save(False)
def bower(f,w,h,i):
    # A few private vines trained up the timber supports of the kitchen.
    # Kept high over the lanes, with the older stems trained to the wall.
    r=f.rng
    for x in (-.426*w,-.231*w,.029*w,.174*w,.445*w):
        f.beam('Cedar',(x,.028,h-.087),(x,.958,h+.051),.074,.068,c=.689)
        f.beam('Wood',(x,.041,h-.641),(x,.651,h-.04),.07,.067,c=.68)
    f.beam('Wood',(-.476*w,.784,h),(.476*w,.758,h+.012),.084,.094,c=.743)
    f.rod('Rope',(-.45*w,.34,h-.018),(.45*w,.332,h-.023),.014,n=6,c=.682)
    for j in range(round(w/.298)):
        x=((j+.5)/round(w/.298)-.5)*.922*w
        f.rod('Cedar',(x,.048,h-.011),(x+r.uniform(-.083,.072),.93,h+.099),r.uniform(.014,.026),n=5,c=.714,end=.767)
    # Irregular wood, branches that double back, tied to the trellis.
    # Root beside the inner jamb. A climbing stem at the old fixed
    # fraction of the frontage cut through the stone sill of the grocer.
    opening=back_window(i,w+.331)[0]
    stem=opening+1.064
    start=(stem,.137,-.023)
    pre=start
    for j in range(1,19):
        t=j/18.
        v=(stem+.066*sin(t*16.1+i)+.115*sin(t*7),
           .137+.068*sin(t*13.4-i)+.56*t**8,h*t)
        f.rod('Bark',pre,v,.058-.017*t,c=.714,n=8)
        if j in (7,11,13):f.ring('Rope',*v,.063,.006,n=13,sides=5)
        if j>=6 and (j%3 or j>13):f.instance('VineSprig'+str(j%4),*v,j*61,.81,limit=54.)
        pre=v
    end=pre
    # The two branches follow the trellis in opposite directions.
    last=end
    for j in range(1,10):
        t=j/9.
        v=(mix(end[0],-w*.431,t),.719+.058*sin(16*t),h+.082+.077*sin(17*t))
        f.rod('Bark',last,v,.034*(1.-.73*t),c=.731,n=6)
        f.instance('VineSprig'+str(j%4),*v,17*j,.936,limit=52.)
        last=v
    for j in range(1,30):
        t=j/29.
        v=(mix(end[0],w*.445,t),.745+.12*sin(15*t+i),h+.104+.091*sin(17*t))
        f.rod('Bark',pre,v,.035*(1.-.838*t),c=.741,n=6)
        s=(-1.)**j
        q=plus(v,(r.uniform(-.216,.262),r.uniform(.145,.331)*s,r.uniform(-.254,.294)))
        f.rod('Stem',v,q,.009,c=.74,n=5,end=.451)
        f.instance('VineSprig'+str(j%4),*v,j*17,r.uniform(1.019,1.617),limit=53.)
        f.instance('VineSprig'+str((j+1)%4),*q,j*71,r.uniform(.761,1.293),limit=54.)
        if j%4==0:
            f.instance('Cluster'+str((i//2)%2),*q,i*11,r.uniform(.81,1.37),limit=25.)
        pre=v

def basket_ledge(f,w,h,i,kind):
    # A narrow cantilever on two upper dwellings. No stairs here.
    # The back door and its opening height remain clear.
    q=f.sub(z=h)
    for j in range(20):
        x=w*((j+.5)/20-.5)
        q.box('Pine',x,.483,-.093,w/20-.009,.941,.098,.006,c=q.rng.uniform(.64,.858),grain=2,offset=True)
    q.box('Wood',0,.945,-.224,w+.094,.154,.158,.011,c=.638,grain=1)
    for j in range(6):
        x=(j/5-.5)*(w-.231)
        q.box('Wood',x,.421,-.262,.139,1.191,.167,.006,c=.689,grain=2)
        q.beam('Cedar',(x,.031,-.841),(x,.831,-.203),.118,.153,.786)
        q.box('Wood',x,.913,-.037,.113,.128,.851,.009,c=.795,grain=3)
        q.rod('Bronze',(x,.971,.036),(x,1.014,.036),.016,c=.622,n=7)
    for t in (.139,.773):
        q.box('Cedar',0,.953,t,w+.047,.087,.077,.008,c=.84,grain=1)
        for s in (-1,1):
            q.box('Cedar',s*(.5*w-.12),.529,t,.092,.843,.079,.008,c=.78,grain=2)
    n=round((w-.23)/.184)
    for j in range(n):
        x=((j+.5)/n-.5)*(w-.23)
        if min(abs((k/5-.5)*(w-.231)-x) for k in range(6))<.109:continue
        q.drum('Wood',x,.934,.173,.021,.621,n=6,c=.779)
        if j%3==0:q.drum('Pine',x,.934,.425,.049,.097,7,c=.686,top=.035)
    if kind=='candles':
        q.instance('ReedBasket',-1.22,.419,0.,18.,1.004,limit=53.)
        for j in range(5):
            q.instance(('Hydria','Jug','Pitcher','Jar','Bowl')[j],-.646+j*.38,.397+.044*sin(j*17),.002,j*69,.93+(j%2)*.128,limit=51.)
        drape(q,-1.216,1.081,.831,1.267,1.953,'Indigo',1)
        pots(q,1.506,.49,0,0,'Bloom',.921,i)
        pots(q,1.098,.422,0,0,'Fern',.687,i-1)
    else:
        q.instance('ReedBasket',1.486,.42,0.,42.,1.02,limit=52.)
        q.instance('Jar',-1.227,.476,0.,31.,1.13,limit=45.)
        for j,m in enumerate(['Ivy','Mulberry','Saffron']):
            drape(q,(j-1)*.99,1.083,.82,.818,1.618+.217*j,m,j%2)
    # Cloth is looped over the rail and the centre crossbar is fixed to it.
    for s in (-1,1):
        for x in ((-1.216+s*.708,) if kind=='candles' else (s*1.476,s*.499)):
            q.box('Cedar',x,1.04,.792,.056,.167,.066,.007,c=.772)
            q.rod('Bronze',(x,1.077,.815),(x,1.077,.903),.012,n=7,c=.788)
    for x in (-w*.467,w*.467):
        for j in range(4):q.drum('Rope',x,.943,.691+j*.021,.076,.018,n=10,c=.677)

def sill(f,x,z,i,index=0):
    q=f.sub(x,.016,z)
    q.slab('Wood',0,.302,-.116,1.221,.531,.066,.01,c=.769,grain=1)
    for s in (-1,1):
        q.box('Pine',s*.408,.28,-.316,.067,.582,.151,.007,c=.74)
        q.beam('Wood',(s*.411,.032,-.596),(s*.411,.517,-.273),.058,.07,c=.768)
    pots(q,-.174,.363,-.116,index,'Bloom' if i%2 else 'Fern',.605,i*13)
    q.instance('Jug' if i%2 else 'Bowl',.235,.368,-.115,31*i,.79,limit=35)
    q.box('Cedar',0,.56,-.067,1.216,.053,.069,.006,c=.75,grain=1)


def bindings(f,w,i):
    # Rear masonry, air holes over the door, key plate and worn threshold.
    rng=f.rng
    for s in (-1,1):
        if i%3==1 and s==1:continue
        q=f.sub(s*(w*.5-.207),0,0)
        for j in range(10):
            if j>2 and rng.random()<.24:continue
            width=rng.uniform(.177,.391)
            q.box('Limestone' if j%3==0 else 'Bedrock',s*(.134-width*.5),.018,.239+j*.302,width,.111,
                  rng.uniform(.246,.286),.015,c=rng.uniform(.589,.913),chip=.953,offset=True)
        # A few small climbing plants on porous stone at the root.
        if s<0 and i in (2,4,6,10,12):
            for j in range(3):q.instance('VineSprig'+str(j),-.047,.16,.254+j*.229,j*23,.772,limit=35.)
    if i%4!=1:
        # Service doors with flattened header stones, stopped hasp and studs.
        q=f.sub(w*.213,.056,.065)
        q.box('Iron',-.267,.071,1.113,.133,.017,.231,.011,c=.787)
        q.box('Char',-.264,.082,1.179,.018,.01,.047,c=.863)
        q.rod('Dark',(-.266,.08,1.204),(-.266,.088,1.204),.018,n=7,c=.844)
        for x in (-.305,-.231):
            for z in (1.141,1.309):q.rod('Bronze',(x,.076,z),(x,.093,z),.009,c=.643,n=6)
        if not i%2:
            q.box('Wood',0,.131,2.267,1.942,.273,.161,.018,c=.789,grain=1)
            if i in (4,10):
                pans(q.sub(0,-.035),1.848,2.677,.832,.237,7,i)
                for j in range(7):
                    t=(j-3)*.264
                    q.beam('Panel',(t,-.081,2.624),(t,.759,2.387),.251,.074,.896)
                    tile(q,(t-.132,.866,2.442),(t-.132,-.03,2.691),.069,.856)
                tile(q,(.924,.866,2.442),(.924,-.03,2.691),.069,.856)
                for s in (-1,1):q.beam('Cedar',(s*.69,.071,2.078),(s*.69,.67,2.38),.083,.071,.661)
            else:
                q.arch('Mortar',0,.03,2.421,.716,.102,.197,n=19,rise=.357)
                q.voussoirs('RedBrick',0,.087,2.421,.716,.077,.196,15,'Cream',7,rise=.355,gap=.012)
        for delta in (-.849,.839):
            q.box('Wood',delta,.031,1.422,.09,.207,.088,.009,c=.749)
            q.rod('Iron',(delta,.099,1.47),(delta,.234,1.571),.012,n=7,c=.713)
        for s in (-1,1):
            t=q.sub(s*.696,0,.017)
            for j in range(3):
                t.box('Bedrock',s*rng.uniform(.031,.071),.06,j*.263,.227,.243,.244,.016,c=rng.uniform(.61,.84),chip=.81,offset=True)
    elif i in (1,5):
        # Vents and a timber grille under the projecting roof of the canopy.
        for j in range(3):
            x=.172*w+j*.428
            f.box('Dark',x,.027,2.392,.188,.069,.361,.005,c=.471)
            f.box('RoofClay',x,.036,2.298,.302,.19,.089,.006,c=.744)
            f.box('Bedrock',x,.014,2.748,.321,.163,.112,.006,c=.787)
            f.rod('Iron',(x,.09,2.39),(x,.09,2.748),.011,n=6,c=.728)
    if i in (2,6,8,10,12):
        x=w*(.012 if i in (10,6,12) else .381)
        rubbed(f,x,2.549,1.141,.459,i+3)
    for j in range(8):
        x=rng.uniform(-.428,.462)*w
        if abs(x-w*.213)<.8:continue
        mark(f,'OldWash' if j%4==1 else 'PlasterPatch',x,.005+.00086*j,
             rng.choice([.531,3.059]),rng.uniform(.18,.664),rng.uniform(.243,.641),color=.81,wall=True)

def appointments(f,w,h,i,kind):
    # Each household uses its back wall differently. Keep the open lane
    # below the ledges. No collision geometry or route coordinates change.
    if i in (10,6):
        basket_ledge(f.sub(-w*.134,0,0),w*.465,3.812,i,kind)
    if i in (3,4,7):
        z=3.098 if i in (3,7) else 3.349
        bower(f,w-.331,z,i)
    if i in (1,2,4,8,9,12):sill(f,w*.282,4.46,i)
    if i in (3,5,8,10):sill(f,-w*.282,7.42,i)
    if i in (11,12):
        # Dye cloth off the back rail. The two braces are fixed to timber.
        q=f.sub((.109 if i==11 else -.098)*w,0,3.57)
        for k in (-1,1):
            q.beam('Wood',(k*.741,.032,-.243),(k*.741,.569,.066),.063,.052,.74)
            q.box('Wood',k*.741,.286,.05,.073,.619,.069,.006,c=.786,grain=2)
        drape(q,0,.551,.049,1.33,1.129 if i==11 else 1.41,'Ivy' if i==11 else 'Cinnabar',i==11)
    if i in (2,5,8,11):
        # Two drying bundles beneath the shallow tiled porch.
        q=f.sub(-.217*w,.569,2.625)
        for k in (0,1,2):
            x=(-.986+k*.61)
            q.rod('Rope',(x,0,.078),(x,0,-.316),.0055,c=.846,n=5)
            for j in range(8):
                r=q.rng.uniform(.049,.143)
                tip=circle(x,0,r,2.*pi*j/8,q.rng.uniform(-.448,-.251))
                q.rod('Stem',(x,0,-.141),tip,.006,n=5,c=.783)
                q.rod('Olive' if j%3 else 'Grain',plus(tip,(.016,-.009,.074)),tip,.014,c=.67,n=6,end=.54)
            for j in range(2):q.ring('Rope',x,0,-.177+j*.011,.025,.006,n=11,sides=4)
    if i in (1,9):
        # On the blind section, the winding end of a timber crane.
        q=f.sub(w*.408,0,4.33)
        q.box('Cedar',0,.173,-.726,.156,.287,1.051,.012,c=.77,grain=3)
        q.box('Wood',0,.734,.172,.161,1.615,.167,.011,c=.86,grain=2)
        q.beam('Wood',(0,.168,-.672),(0,1.119,.22),.129,.111,.719)
        q.rod('Iron',(-.121,1.429,.172),(.121,1.429,.172),.029,c=.763,n=8)
        q.rod('Rope',(.092,1.429,.172),(.092,1.429,-.614),.009,c=.871,n=7)
        for j in range(6):
            q.rod('Rope',(-.106+j*.036,.151,-.29),(-.106+j*.036,1.348,.274),.013,n=5)
        for j in range(5):
            q.arch('Rope',.077,1.412+j*.021,-.773,.112,.019,.016,n=13,span=359.4,rise=.192,c=.78)
def route():
    # Each point is on the existing back road or a tested upper gallery.
    def copy(key,label,title,fov):
        entry=next(a for a in json.loads((TESTS/(key+'.json')).read_text('utf8'))['stops'] if a[0]==label)
        return [title]+entry[1:6]+[1.42,True,False,fov]
    records=[copy('WellHouse','Balcony','Gallery',72),copy('Hearth','Windows','Table',66)]
    for key,x,y,tilt,yaw,lens in [
        ('Jugs',-62.223,22.361,34,-92,58),
        ('Vessels',-62.814,22.286,39,-76,53),
        ('FrontDoor',-36.591,-3.16,27,-90,55),
        ('FrontTurn',-72.685,-4.729,34,-93,56),
        ('UpperStore',-72.1,2.05,25,90,46),
        ('Mercer',-36.162,3.863,30,89,49),
        ('Dyehouse',-47.479,23.162,31,-81,68),
        ('Join',-57.389,21.384,14,-121,78),
        ('Through',-54.778,25.09,13,-88,76),
        ('Lintel',-59.676,20.946,13,-90,62),
        ('Awning',-72.337,22.623,13,-94,77),
        ('Spice',-74.591,22.159,14,-90,66),
        ('Verge',-39.342,22.477,28,-69,61),
        ('Porch',-23.976,22.667,9,-88,78),
        ('Vine',-47.212,-23.611,18,84,54),
        ('LowSun',-62.251,-23.143,16,82,75),
        ('Joint',-29.335,-22.108,11,82,61),
        ('Clay',-47.515,-25.016,51,86,49),
        ('Oils',-62.221,22.443,22,-81,68),
        ('Window',-46.156,-22.909,24,92,61)]:
        records.append(view(key,x,y,-.036,tilt,yaw,1.41,True,key in ('Oils','Window'))+[lens])
    inspection('Rears',records)
    # Test the actual view past the iron grilles from opposite directions.
    shots=[]
    for x,y,yaw,w,d,i,kind in market_blocks():
        if i%3==2:continue
        q=streetFrame(None).sub(x,y,0,yaw).sub(0,-d,0,180.)
        a,_,_,_=back_window(i,w)
        shots.append(stop('Outer'+str(i),*q.pt(a-.1,1.44,-.052),5.,q.a-85.7,1.6,True,False)+[61])
        # A second viewpoint at the counter turned back toward the lane.
        t=streetFrame(None).sub(x,y,.059,yaw)
        shots.append(stop('Inner'+str(i),*t.pt(.0,-4.667,0.),3.,t.a+degrees(atan2(-d+4.667,-a)),1.8,True,False)+[68])
    inspection('Lattice',shots)
def home_light():
    # Local bounce from each group of openings. Keep floor light separate
    # from the lamp wicks. Natural falloff and short ranges prevent spill.
    from domestic import home_frame,H
    from fireside import ORIGIN,STOREY
    court=home_frame();loom=streetFrame(None).sub(*ORIGIN)
    def inside(row,t,x,y):
        u,v=rot(row[0]-t.x,row[1]-t.y,-t.a)
        return abs(u)<x and y<v<1.71
    for r in lights:
        if r[3]!='Oil':continue
        if inside(r,court,3.818,-6.779) or inside(r,loom,8.569,-6.194):
            r[4]*=.537;r[6]=2377
    for s in (-1,1):
        lamp(court.pt(2.213*s,-.912,1.897),'SkyFill',3.7,456,6290)
        lamp(court.pt(2.129*s,-.94,H+1.774),'SkyFill',3.4,471,6320)
    lamp(court.pt(.081,-.76,1.524),'SkyFill',2.58,358,5720)
    for x in (-7.15,-4.942,-1.813,4.963,7.153):
        lamp(loom.pt(x,-.732,STOREY+1.557),'SkyFill',3.62,446,6270)
    for x in (-2.23,4.127):
        lamp(loom.pt(x,-1.041,1.653),'SkyFill',3.711,484,6140)
    for x,y,yaw,w,d,i,kind in market_blocks():
        if i%3!=2:
            xx,z,_,_=back_window(i,w)
            f=streetFrame(None).sub(x,y,0.,yaw)
            lamp(f.pt(-xx,-d+.964,z+.488),'SkyFill',1.782,342,6390)
def skyward():
    clone('OldWash','Shroud',0xcbbe9d)
    clone('Scuffed','OldBrick',[1.263,.967,.854])
    tiles();leaves()
    for x,y,yaw,w,d,i,kind in market_blocks():
        name='Eaves%02d'%i
        # Local +Y faces out to the back lane.
        root=streetFrame(None).sub(x,y,0.,yaw).sub(0.,-d,0.,180.)
        f=Frame(Piece(name,df=False))
        h=height(i)
        begin=len(chunks)
        cornice(f,w,h,i);framework(f,w,h,i);bindings(f,w,i);appointments(f,w,h,i,kind)
        # Keep world positions for the props separate from the large mesh.
        for r in chunks[begin:]:
            r[1:4]=[round(z,5) for z in root.pt(*r[1:4])]
            r[4]=round(root.a+r[4],5)
        f.mesh.save(False)
        root.instance(name,limit=94.)
    route();home_light()
