"""Residential architecture for the immediate approaches to Hagia Sophia.
The smaller front and gate modules are used for hand-placed groups of houses.
Local Y=0 is always the principal facade, and the house lies behind it (Y<0).
"""
from precinct import *
from grove import tree,herbs,naturalised,pots
from street import market_blocks,view
from fixtures import hang
from openings import upper_bays,back_window,shutter_return,veil,tile,pans
from functools import lru_cache
# width, depth, upper floors, lower and upper finishes, cantilever,
# main front type (arcaded, screened, gallery, or open shutters).
HOMES=[
    (8.66,7.82,1,'Rubble','HoneyLime',.431,'wood'),
    (7.23,6.32,1,'OldBrick','Lime',.176,'arch'),
    (10.62,8.14,2,'Battered','Ash',.612,'gallery'),
    (9.42,6.73,1,'Blocks','DryRose',.279,'screen'),
    (6.79,6.29,2,'Smoke','Wheat',.304,'wood'),
    (8.01,8.77,1,'OldBrick','Ivory',.13,'gallery'),
    (11.84,8.124,2,'Rubble','HoneyLime',.235,'arch'),
    (10.53,6.92,1,'Blocks','Ash',.529,'wood'),
    (7.61,8.10,1,'Battered','RedLime',.28,'screen'),
    (6.84,6.28,0,'Battered','Ash',.092,'low'),
    (12.38,8.07,1,'PaleBrick','Ivory',.144,'arch'),
    (8.66,7.23,1,'Battered','Milk',.607,'gallery'),
    (11.61,7.31,2,'OldBrick','PaleBrick',.192,'screen'),
    (7.11,7.93,1,'Rubble','Wheat',.114,'wood')]
def shutter_light(p,x,y,z,w,h,style=0,through=False):
    q=p.sub(x,y,z)
    brightness=q.rng.uniform(.54,.981)
    if through:shutter_return(q,w,h,style)
    else:
        q.box('Dark',0,.028,.0,w,.039,h)
        for side in [-1,1]:
            q.box('Wood',side*(w*.5-.005),.042,-.042,.105,.218,h+.084,.009,c=.764,grain=3)
        veil(q,w,h,style,.098,brightness,style%5 in (0,2))
    for k in range(4):
        a=q.sub((k-1.5)*w*.249,.199)
        a.box('Wood',0,0,0,.039,.051,h,.005,c=.713)
    for j in range(3):q.box('Pine',0,.222,h*(.226+.267*j),w,.042,.029,.004,c=.7,grain=1)
    q.box('Cedar',0,.132,-.119,w+.279,.41,.119,.013,c=.71,grain=1)
    q.box('Pine',0,.109,h,w+.194,.334,.146,.012,c=.682,grain=1)
    if style%4:
        for s in (-1,1):
            rot=q.rng.uniform(131.,153.) if style%7!=6 else 15.3
            panel=q.sub(s*(w*.5-.008),.246,.013,-s*rot)
            m=['Shutter','Char','Pine','Cedar','OldDoor'][style%5]
            # A solid plank on secondary openings. Individual planks and
            # metal fastenings remain on the visitor-facing front shutters.
            panel.box(m,-s*w*.249,0,0,w*.494,.067,h-.019,.01,c=.887,grain=3,offset=True)
            for k in [-1,1]:
                panel.box('Pine',-s*w*.241,-.045,h*(.496+.336*k),w*.455,.054,.083,.005,c=.71,grain=1)
                panel.box('Iron',-s*w*.171,.041,h*(.496+.336*k)+.015,w*.341,.023,.031,.004,c=.68)
def lower_window(p,x,y,z,w=.84,h=.878,style=0,through=False):
    # Timber and stone grille, wrought bars set back under a projecting cill.
    a=p.sub(x,y,z)
    if not through:
        a.box('Dark',0,.019,-.041,w+.091,.055,h+.064,.011,c=.781)
        veil(a,w,h,style,.092,.884,style%4 in (0,3))
    for s in (-1,1):
        a.box('Limestone' if style%3!=1 else 'Wood',s*(w*.5+.039),.077,-.029,.121,.271,h+.071,.014,c=.799,chip=.91)
        a.box('Iron',0,.197,h*(.5+s*.218),w-.041,.038,.041,.004,c=.761)
    for j in range(5):a.rod('Iron',((j-2)*w*.177,.169,-.011),((j-2)*w*.177,.169,h+.044),.016,n=7,c=.681)
    a.box('Bedrock',0,.119,-.164,w+.397,.433,.149,.018,c=.86,offset=True,chip=.928)
    a.box('Limestone' if style%2 else 'Cedar',0,.101,h-.013,w+.468,.357,.223,.021,c=.791,offset=True,grain=1,chip=.76)
    if style%4==0:
        for s in (-1,1):a.box('Wood',s*w*.269,.138,-.282,.113,.312,.158,.007,c=.853)
        a.box('OldDoor',0,.182,h+.158,w+.647,.551,.081,.008,c=.792,grain=1)
def canopy_roof(p,w,d,z,delta=.39,clay='Tiles'):
    # A lean-to above an exterior stair or a timber porch. The short, round
    # cover tiles overhang the eaves and have their own raised edges.
    q=p.sub(z=z)
    for m,h in [('Panel',-.131),(clay,0.)]:
        pts=[(-w*.5,0,delta+h),(w*.5,0,delta+h),(w*.5,d,h),(-w*.5,d,h)]
        q.face(m,pts,uv=[(0,0),(w/2.64,0),(w/2.64,d/2.64),(0,d/2.64)])
        if h:q.face(m,pts[::-1],.751)
    for sign in [-1,1]:q.beam('Wood',(sign*w*.495,0,delta-.071),(sign*w*.495,d,-.071),.129,.151,c=.736)
    q.box('Cedar',0,d-.032,-.148,w+.099,.134,.167,.014,c=.754,grain=1)
    count=round(w/.212)
    pans(q,w,delta+.024,d,delta,count-1,w)
    for k in range(count):
        x=(k/(count-1)-.5)*w
        shade=q.rng.uniform(.68,1.)
        count_rows=max(1,round(d/.457))
        for j in range(count_rows):
            start=d+.087-j*d/count_rows
            stop=d-(j+1)*d/count_rows
            tile(q,(x,start,(1.-start/d)*delta+.045),(x,stop,(1.-stop/d)*delta+.037),.069,
                 shade*(1.+.073*sin(5.64*k+11.1*j)))
        if k%3==1:q.beam('Pine',(x,-.051,delta-.161),(x,d+.021,-.172),.092,.134,c=.753)
def balustrade(p,w,high=.956):
    n=max(2,round(w/.187))
    for i in range(n+1):
        q=p.sub(w*(i/n-.5),0,0)
        if i%7==0 or i==n:
            q.box('Cedar',0,0,-.052,.124,.137,high+.126,.012,c=.737,grain=3)
            q.drum('Wood',0,0,high+.05,.092,.109,n=8,top=.031)
        else:
            q.lathe('Pine',0,0,.097,[(0,.037),(.079,.049),(.121,.032),(high*.404,.026),(high*.529,.043),(high*.623,.024),(high-.197,.038)],n=6,c=.824)
    p.box('Wood',0,0,.059,w+.113,.115,.113,.013,c=.739,grain=1)
    p.box('Cedar',0,0,high-.104,w+.165,.163,.133,.012,c=.78,grain=1)
def balcony(p,w,d,variant,h=2.651):
    rng=p.rng
    n=round(w/.224)
    for i in range(n):
        p.box('Pine',w*((i+.5)/n-.5),d*.5,-.091,w/n-.008,d+.127,.131,.008,c=rng.uniform(.696,.927),grain=2,offset=True)
    p.box('Wood',0,d,-.218,w+.167,.203,.168,.011,c=.793,grain=1)
    for i in range(4):
        x=(w-.124)*(i/3.-.5)
        p.box('Cedar',x,d-.061,0,.139,.156,h,.014,c=.86,grain=3)
        p.beam('Wood',(x,d-.061,h-.681),(x+(.5 if i%2==0 else -.5),d-.061,h-.164),.113,.127,c=.711)
        p.beam('Wood',(x,0,-.974),(x,d-.089,-.291),.138,.169,c=.677)
        p.box('Wood',x,d*.45,-.322,.153,d+.309,.232,.013,c=.681,grain=2)
    p.box('Wood',0,d-.045,h-.18,w+.227,.208,.226,.011,c=.742)
    canopy_roof(p,w+.588,d+.379,h+.168,.331,'TileShade' if variant%3 else 'Tiles')
    balustrade(p.sub(y=d+.072),w)
    for s in [-1,1]:balustrade(p.sub(w*.5*s,d*.5,0,90*s),d)
    if variant%2==0:
        drape(p,.136*w,d+.204,.982,min(w*.328,1.484),1.693,CLOTHS[variant%len(CLOTHS)],variant%3==0)
    pots(p,-w*.392,d-.396,.043,0,'Bloom',.81,variant)
def stone_trim(p,length,seed,h):
    # Horizontal repair bands, quoin patches, weep holes and a spliced jamb.
    for s in [-1,1]:
        for n in range(8):
            if (n+seed)%5==1:continue
            size=p.rng.uniform(.234,.482)
            p.box('Bedrock' if (seed+n)%4 else 'Cream',s*(length*.5-size*.5),.014,.172+.357*n,size+.029,.117,.341,.013,c=p.rng.uniform(.79,.93),chip=.87,offset=True)
    if seed%3==0:
        for k in range(2):
            p.box('OldBrick',0,.014,h-.433+k*.123,length+.019,.104,.109,.007,c=.794)
def feet(p,length,seed,basement='Blocks'):
    # Rough courses at ankle and eye height. Darken to the pavement and
    # leave intermittent accents where stone shows through the render.
    n=max(2,round(length/.721))
    for j in range(n):
        x=((j+.5)/n-.5)*length
        p.box(basement,x,.041,-.33,length/n-.004,.196,.496+p.rng.uniform(-.026,.031),.019,c=p.rng.uniform(.487,.739),chip=.92,offset=True)
    m=p.rng.choice(['Bedrock','Blocks','Mortar'])
    p.box(m,0,.029,.163,length+.026,.145,.134,.01,c=.714)
    lime_wear(p.sub(0,.013,.262),length-.139,.447,seed*.163,False)
def homes():
    # Night intensity is controlled by the runtime material family.
    for j,value in enumerate([[.019,.009,.004],[.071,.031,.011],[.396,.149,.041]]):
        finish('WindowLight'+str(j),0x342b21,.739,0.,glow=value)
def house(p,idx,x,y,z=0.,yaw=0.,width=None,depth=None,k=1.,light=False,stage=False,party=(),row=None):
    from plots import queue
    # The old index selects a nominal family and proportions only.
    # Even perspective houses receive unscaled doors, tiles and windows.
    w,d=HOMES[idx][:2]
    queue(p,idx,x,y,z,yaw,(width or w)*k,(depth or d)*k,k,light,stage,party,row)
def house_line(frame,floor,y,start,finish,indices,seed,disturbance=.613,lights=False,outline=False,omit=(),ends=()):
    # Set out a group of plots along a lane. A frontage may be interrupted
    # by an open courtyard or turn in the street, with some common roof runs.
    rng=random.Random(seed)
    size=[HOMES[i][0]*rng.uniform(.887,1.132) for i in indices]
    step=(finish-start)/sum(size)
    x=start
    row=frame.mesh.name+str(seed)
    wave=rng.uniform(0.,tau)
    for j,i in enumerate(indices):
        w=size[j]*step
        front=y+disturbance*(.729*sin(wave+.972*j)+rng.uniform(-.393,.337))
        if j not in omit:
            common=[s for s in (-1,1) if (0<=j+s<len(indices) and j+s not in omit) or s in ends]
            house(frame,i,x+w*.5,front,floor,0.,width=w,light=lights and j%3==1,stage=outline,party=common,row=row)
        x+=w
def support_wall(p,q,x,y,length,a=0,h=2.337,finish='Battered',doors=(),top=True,roots=True,wear=True):
    r=p.sub(x,y,0,a);b=q.sub(x,y,0,a)
    r.box(finish,0,0,-.747,length,.53,h+.747,.026,c=.845,chip=.911)
    b.box('Collision',0,0,-.653,length+.04,.568,h+.694)
    n=max(1,round(length/4.238))
    for j in range(n):
        f=r.sub(((j+.5)/n-.5)*length,.266)
        f.box('Rubble',0,.018,-.146,length/n+.014,.111,.571,.017,c=.643,offset=True)
        f.box('Limestone',0,.043,.358,length/n+.012,.103,.109,.013,c=.78,offset=True)
        if wear:
            lime_wear(f.sub(0,-.002,.442),length/n,.831,j*.814,False)
        else:
            # Keep the later plant and joinery draws in sequence.
            for _ in range(round((length/n)/.326)+1):r.rng.random()
        if j in doors:
            door(f,0,.107,.017,1.309,2.024,False,'OldDoor',False)
            b.slab('Collision',((j+.5)/n-.5)*length,.511,.059,1.524,.663,.287)
        if roots and j not in doors:
            for k in range(f.rng.randint(2,7)):
                herbs(f,f.rng,f.rng.uniform(-1.212,1.212),.171+f.rng.random()*.113,-.035,f.rng.choice(['Herb','Sorrel','Nettle']),f.rng.uniform(.663,1.525))
    for j in range(n+1):
        xx=(j/n-.5)*length
        r.box('OldBrick',xx,0,-.314,.416,.713,h+.398,.018,chip=1.,c=.827)
        r.box('Cream',xx,0,h-.168,.533,.872,.167,.019,c=.783)
    if top:
        r.box('Wood',0,0,h-.091,length+.28,.714,.158,.007,c=.776,grain=1)
        for s in (-1,1):
            a=r.sub(0,0,h+.069,180 if s==1 else 0)
            a.face('TileShade',[(-length*.5-.191,0,.183),(length*.5+.191,0,.183),(length*.5+.191,.474,.0),(-length*.5-.191,.474,0)],uv=[(0,0),(length/2.78,0),(length/2.78,.181),(0,.181)])
        r.rod('RoofClay',(-length*.5-.194,0,h+.272),(length*.5+.194,0,h+.272),.073,n=8)
        for j in range(round(length/.253)):
            xx=length*((j+.5)/round(length/.253)-.5)
            for s in [-1,1]:
                r.rod('RoofClay',(xx,.024*s,h+.244),(xx,.49*s,h+.06),.053,n=7,c=r.rng.uniform(.756,.935))
    else:r.box('Bedrock',0,0,h-.021,length+.21,.64,.134,.014,c=.871)

def courtyard_well(p,q,x,y,z=.002,cover=True):
    # Shallow trough and marble curb around an inaccessible shaft.
    t=p.sub(x,y,z);b=q.sub(x,y,z)
    t.drum('Bedrock',0,0,-.094,1.125,.223,n=16,b=.027,c=.814)
    b.drum('Collision',0,0,-.133,1.121,.258,n=16)
    b.drum('Collision',0,0,.059,.815,.865,n=14)
    for i in range(12):
        t.lathe('Limestone' if i%4 else 'MarbleCut',0,0,0,[(.12,.816),(.181,.832),(.229,.768),(.771,.742),(.793,.812),(.906,.835),(.949,.794),(.948,.517),(.887,.493),(.139,.527),(.13,.816)],6,c=t.rng.uniform(.738,.937),caps=False,a=i*30,span=29.439)
    t.drum('Dark',0,0,.137,.581,.011,26)
    t.drum('Water',0,0,.15,.533,.013,29,c=.611)
    for s in (-1,1):
        t.drum('Bedrock',.946*s,0,.129,.162,.276,n=10)
        t.box('Cedar',.946*s,0,.366,.159,.193,2.29 if cover else 1.886,.011,c=.793,grain=3,offset=True,chip=.835)
        for j in range(2):t.box('Iron',.946*s,0,1.861+.213*j,.187,.211,.067,.008)
        b.box('Collision',.946*s,0,.061,.182,.214,2.192)
    t.rod('Wood',(-1.276,0,2.),(1.427,0,2.),.082,n=14,c=.813)
    t.rod('Iron',(1.371,0,2.022),(1.371,.141,1.691),.025,n=9)
    t.rod('Pine',(1.352,.141,1.691),(1.604,.141,1.691),.039,n=10)
    for k in range(27):
        x=-.181+k*.014
        for j in range(13):
            def arg(f):return x+.014*f/13,.103*cos(f*tau/13.),1.999+.103*sin(f*tau/13.)
            t.rod('Rope',arg(j),arg(j+1),.009,n=5,c=.913)
    t.rod('Rope',(-.172,.103,2.),(-.171,.103,.198),.009,n=7,c=.914)
    if cover:
        for i in [-1,1]:
            u=t.sub(a=90+90*i)
            canopy_roof(u,2.514,1.108,2.551,.593)
            for j in [-1,1]:
                u.beam('Wood',(.946*j,0,2.216),(.946*j,.765,2.546),.081,.108,c=.754)
                u.beam('Cedar',(.946*j,0,2.528),(.946*j,.716,2.528),.109,.098,c=.791)
        t.rod('RoofClay',(-1.317,0,3.223),(1.317,0,3.223),.097,n=8)
    t.instance('Tub',-.981,.953,.003,-27,.867,limit=44.)
    t.instance('Hydria',-1.342,.286,0.,-81,.973,limit=57.)
    t.instance('Jug',-.544,.346,.948,28,.714,limit=32.)
def clothesline(p,a,b,rng,count=4):
    # Separate clamps and a slack cord on each line. The hanging folds run
    # parallel to the line, rather than using free-floating banner planes.
    length=dist(a,b)
    yaw=degrees(atan2(b[1]-a[1],b[0]-a[0]))
    def v(u):
        x,y,z=blend(a,b,u)
        return x,y,z-.066*length*4.*u*(1.-u)
    for i in range(24):p.rod('Rope',v(i/24),v((i+1)/24),.011,n=6,c=.768)
    origin=p.sub(a[0],a[1],a[2],yaw)
    for i in range(count):
        u=.161+(i+.5)*.661/count
        w=length*.553/count*rng.uniform(.76,1.092)
        h=rng.uniform(.673,1.533)
        m=rng.choice(['Flax','MilkCloth','Saffron','Indigo','MilkCloth','Cinnabar','Ivy'])
        amp=rng.uniform(.022,.086);phase=rng.uniform(0,tau);wind=rng.uniform(-.338,.241)
        def pt(t,s):
            pos=u+(t-.5)*w/length
            return (pos*length+.014*sin(13*s+phase),amp*sin(18*t+5*s+phase)*(.48+.52*s)+wind*s**1.3,v(pos)[2]-a[2]-.017-s*h+.033*s*sin(17*t+phase))
        for j in range(16):
            for k in range(10):
                ps=[(j,k),(j+1,k),(j+1,k+1),(j,k+1)]
                origin.face('Walnut' if k in (0,8) and i%3==1 else m,[pt(x/16,y/10) for x,y in ps],.893,uv=[(x*w/6,y*h/4) for x,y in ps])
        for j in range(3):
            x,y,z=pt(j*.449+.05,0)
            origin.box('Cedar',x,0,z-.051,.024,.064,.133,.005,c=.732)
def bed(p,q,x,y,w,d,z=0.,plants=True):
    a=p.sub(x,y,z)
    a.slab('Dust',0,0,.226,w,d,.367,.013,c=.377)
    for i in range(4):
        ww,dd=(d,w) if i%2 else (w,d)
        f=a.sub(a=i*90)
        f.box('Blocks',0,dd*.5,-.136,ww+.271,.278,.466,.036,c=.782,chip=.937)
        n=max(2,round(ww/.803))
        for j in range(n):
            f.box('Bedrock',((j+.5)/n-.5)*(ww+.23),dd*.5,.311,(ww+.23)/n-.016,.309,.101,.015,c=f.rng.uniform(.676,.911),chip=1.165,offset=True)
    q.box('Collision',x,y,z-.222,w+.236,d+.241,.634)
    if plants:naturalised(a,a.rng,w,d,.222,1.97)
def workshop_house(p,q):
    # An open storeroom, side stairs, sheltered gallery and upstairs room.
    # The stairs rise 3.06 m over eighteen distinct treads. The walkable
    # ramp proxy has the same rise with solid landing, stairs and wall ends.
    z0=3.06
    x0=-8.712;x1=8.786
    left=-3.16
    for x,w in [(-8.541,.351),(-3.19,.35),(8.665,.353)]:
        p.box('Rubble',x,-3.064,-.61,w,6.391,3.738,.019,c=.837,offset=True)
        q.box('Collision',x,-3.064,-.63,w+.042,6.412,3.731)
        p.box('OldBrick',x,.043,-.071,w+.284,.335,3.227,.027,c=.824)
    for x,w in [(-5.827,5.322),(-1.475,3.476),(6.452,4.589)]:
        p.box('OldBrick' if x<-3 else 'Battered',x,-.169,-.539,w,.523,3.716,.016,c=.837,offset=True)
        q.box('Collision',x,-.179,-.582,w,.56,3.683)
        feet(p.sub(x,.101),w,11)
    p.box('Rubble',0,-6.128,-.517,17.664,.413,6.613,.018,c=.837)
    q.box('Collision',0,-6.128,-.528,17.674,.428,6.737)
    p.slab('Setts',.046,-3.01,.064,17.5,6.311,.251,c=.77)
    q.slab('Collision',.046,-3.01,.061,17.5,6.311,.266)
    p.box('Wood',2.687,-.044,2.547,12.359,.537,.418,.013,c=.739,grain=1)
    p.box('Bedrock',2.211,.015,-.128,3.81,.941,.226,.021,c=.869)
    frame=p.sub(2.197,.246,.07)
    for s in [-1,1]:
        frame.box('Pine',s*1.957,-.143,-.043,.237,.317,2.596,.017,c=.717,grain=3)
        frame.beam('Wood',(s*1.957,-.11,1.88),(s*1.41,-.112,2.519),.143,.148,c=.74)
    lower_window(p,-1.41,.09,1.234,1.154,.861,5)
    door(p,6.963,.108,.021,1.177,2.108,False,'Cedar',False)
    # Stone and timber side stair with rail and no unguarded upper edges.
    first=-8.74;length=left-first
    for j in range(18):
        x=first+length*(j+.5)/18
        z=z0*(j+1)/18.
        p.box('Rubble',x,1.182,-.237,length/18+.007,1.856,z+.171,.004,c=.744)
        p.slab('Limestone',x-.015,1.18,z,length/18+.017,1.968,.109,.014,c=p.rng.uniform(.71,.898),chip=.951,offset=True)
        if j%2==0:
            p.box('Cedar',x,2.055,z-.098,.087,.106,1.036,.008,grain=3,c=.759)
    u=(first,2.071,.992);v=(left,2.071,z0+.987)
    p.beam('Wood',u,v,.137,.112,c=.73)
    # Slope is 28.8 degrees. The collision profile is above the tread centres
    # by about 2 cm to allow capsule sweeps to clear each line of nosings.
    q.profile('Collision',[(first-.084,-.144),(left+.078,-.144),(left+.078,z0),(left-.163,z0),(first-.084,.017)],1.171,1.817)
    q.profile('Collision',[(first,-.171),(left+.108,-.171),(left+.108,z0+.991),(first,.942)],2.069,.107)
    q.box('Collision',-5.855,.061,-.113,5.834,.371,4.124)
    # The arcade under the gallery. Support on stone plinths away from doors.
    for j,x in enumerate([-3.048,.853,4.752,8.653]):
        p.box('Bedrock',x,2.007,-.144,.468,.483,.598,.023,c=.837)
        p.box('Limestone',x,2.007,.361,.531,.536,.184,.02,c=.897)
        p.box('Wood',x,2.007,.512,.214,.247,2.275,.014,grain=3,c=.837)
        q.box('Collision',x,2.007,-.361,.34,.361,3.017)
        for s in [-1,1]:
            if j==0 and s==-1 or j==3 and s==1:continue
            p.beam('Cedar',(x,2.,2.121),(x+s*.79,2.,2.796),.172,.209,c=.714)
        p.box('Cedar',x,2.007,2.58,.716,.293,.204,.013,c=.8,grain=1)
        p.box('Cedar',x,2.071,z0-.056,.159,.172,2.914,.013,c=.821,grain=3)
        q.box('Collision',x,2.06,z0-.09,.174,.191,2.959)
    p.box('Wood',2.816,2.014,2.729,12.197,.294,.269,.012,c=.727,grain=1)
    p.slab('FloorBoard',.011,-3.12,z0,17.592,6.287,.187,.012,c=.801)
    q.slab('Collision',.019,-3.107,z0,17.618,6.286,.211)
    q.slab('Collision',2.794,1.057,z0,12.021,2.277,.239)
    for j in range(54):
        x=left+(8.782-left)*(j+.5)/54
        p.box('Pine',x,1.041,z0-.101,(8.782-left)/54-.006,2.259,.103,.006,c=p.rng.uniform(.671,.881),grain=2,offset=True)
        if j%4==1:p.box('Cedar',x,-1.854,z0-.273,.141,8.35,.178,.01,c=.77,grain=2,offset=True)
    b=p.sub(z=z0)
    b.box('Cedar',2.871,2.064,2.661,12.157,.237,.263,.011,c=.741)
    balustrade(b.sub(2.817,2.141),11.814)
    q.box('Collision',2.811,2.144,z0-.037,11.975,.157,1.027)
    balustrade(b.sub(8.65,1.059,0,90),1.971)
    q.box('Collision',8.631,1.04,z0-.037,.161,2.167,1.027)
    # Recessed balcony room with a clear opening between X=1.4 and 3.22.
    windows=[-7.21,-4.947,-1.761,4.981,7.361]
    for lo,hi in [(-8.685,1.327),(3.252,8.766)]:
        u=lo
        for x in windows+[hi+.564]:
            if x<lo or x>hi+.565:continue
            end=x-.564
            if end>u:b.box('HoneyLime',.5*(end+u),-.133,0,end-u+.012,.355,3.049,.01,c=.898)
            if x<hi:
                b.box('HoneyLime',x,-.133,0,1.134,.355,.748,.012,c=.898)
                b.box('HoneyLime',x,-.133,2.186,1.134,.355,.863,.012,c=.898)
            u=x+.564
        q.box('Collision',.5*(lo+hi),-.122,z0-.054,hi-lo,.359,3.183)
        b.box('Wood',.5*(lo+hi),.016,.101,hi-lo,.123,.149,.012,grain=1,c=.781)
    for x in [-8.578,8.658]:
        b.box('Ash',x,-3.072,-.046,.346,6.389,3.158,.018,c=.894)
        q.box('Collision',x,-3.072,z0-.013,.361,6.389,3.156)
    # Reach the dwelling beside the loom along the low light from the yard.
    for left_,right in [(-6.266,-2.116),(-.784,.127)]:
        length=right-left_
        y=.5*(left_+right)
        b.box('Ash',-3.172,y,-.036,.346,length,3.158,.015,c=.897)
        q.box('Collision',-3.172,y,z0-.009,.354,length,3.134)
    b.box('Ash',-3.172,-1.449,2.247,.346,1.369,.856,.012,c=.89)
    b.box('Pine',-3.172,-1.449,2.123,.419,1.615,.169,.011,c=.839,grain=2)
    b.box('Pine',-3.172,-1.449,.002,.404,1.564,.038,.007,c=.743,grain=2)
    for y in (-.768,-2.131):
        b.box('Cedar',-3.172,y,0.,.407,.129,2.173,.006,c=.773,grain=3)
    for x in windows:wood_window(b,x,.051,.748,1.128,1.438,2+int(x),2,x<-4.,through=True)
    for s in [-1,1]:
        x=2.292+s*1.001
        b.box('Cedar',x,.042,.017,.156,.293,2.417,.014,c=.73,grain=3)
        b.beam('Wood',(x,.039,1.859),(x-.19*s,.044,2.328),.104,.114,c=.762)
    b.box('Pine',2.28,.057,2.323,2.542,.447,.223,.017,c=.781,grain=1)
    b.box('HoneyLime',2.289,-.127,2.54,2.014,.362,.542,.006,c=.91)
    b.box('Wood',2.794,-.105,2.713,12.304,.437,.299,.012,grain=1)
    b.slab('FloorBoard',0,-3.019,3.071,17.939,6.384,.222,.011,c=.663)
    for j in range(19):
        x=-8.484+.941*j
        b.box('Pine',x,-3.061,2.711,.169,6.674,.23,.014,c=.717,grain=2,offset=True)
    hipped_roof(b.sub(0,-3.066),17.603,6.533,3.013,.454,.38,.356,detail=2)
    canopy_roof(b.sub(2.79,-.019),12.217,2.438,2.84,.348,'TileShade')
    # Ground storage and a room for working cloth above.
    for i in range(10):
        x=-2.243+i*1.082
        a=p.sub(x,-5.384,.071,11+i*74)
        a.instance('Storage',k=p.rng.uniform(.881,1.261),limit=68)
        if i%2:p.instance('Hydria',x+.387,-4.824,.067,38,1.19,limit=48)
    q.box('Collision',2.653,-5.281,.059,10.612,.976,1.157)
    for i in range(5):
        p.instance('Cooperage',-2.191+i*.829,-1.124,.07,27*i,1.04,limit=61.)
        p.instance('PlankBox',7.721,-2.172-i*.659,.067,-2-i*3,1.,limit=51.)
    q.box('Collision',-.511,-1.121,.063,4.122,.771,1.034)
    q.box('Collision',7.721,-3.557,.062,.811,3.33,.496)
    for j in range(7):
        a=b.sub(-2.034+j*1.413,-5.816)
        drape(a,0,.124,2.413,1.273,2.048,CLOTHS[(j+2)%len(CLOTHS)],int(j%3==0))
        a.instance('ReedBasket',0,.427,.013,j*24.,.94,limit=41)
    q.box('Collision',2.27,-5.314,z0+.003,10.147,.611,.379)
    for i in range(2):
        counter(b,5.973,-1.494-2.119*i,'cloth',i*7)
        q.box('Collision',5.973,-1.494-2.119*i,z0,1.942,.671,.823)
    for x in [-1.667,5.334]:
        b.instance('ReedBasket',x,1.564,.02,25,.774,limit=41.)
        drape(b,x,2.301,.939,.859,1.578,'Cinnabar' if x<0 else 'Indigo')
    for x in [1.35,6.54]:
        hang(b,x,-3.067,2.87,2.121,'Lamp_GlassSingle',2.573,1.077)
        hang(p,x,-2.623,2.914,2.19,'Lamp_SilverDish',1.87,.852)
    hang(p,2.67,1.84,2.832,2.192,'Lamp_GlassSingle',1.236,.92)
