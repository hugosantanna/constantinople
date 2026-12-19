"""Mangana shore. Original sea gate, retaining walls and load ramps.

The position follows the city's gate control. Masonry repairs, the guard
posts and the landing are interpretive. See Docs/Mangana.md.
"""

from courts import *
from eastern import lowwall
from headland import lantern
from shore_plan import GATE,YAW,HIGH,WHARF,INLAND,APRON,TOE,RADIUS,RAMP
from searoad import edge
from tidewear import exposed_pair,joint,weed

SOUTH,NORTH=-30.7,32.8
COPING=29.5


def crenel(p,length,high):
    # Stone caps and a continuous wall below the alternating merlons.
    n=max(1,round(length/2.362))
    step=length/n
    p.box('Limestone',0,0,high-.204,length+.04,.92,.222,.019,c=.769,chip=1.04)
    for j in range(n):
        x=step*(j+.5)-length*.5
        h=.919+.073*sin(2.216*j)
        p.box('PaleBrick',x,0,high,step*.598,.717,h,.014,c=.782,offset=True)
        p.slab('SeaAsh',x,0,high+h+.048,step*.616,.756,.139,.02,
               c=p.rng.uniform(.729,.908),chip=1.177,offset=True)


def ashlar(p,length,y,level,n,stone='SeaCut'):
    step=length/n
    for i in range(n):
        x=(i+.5)*step-length*.5
        m=stone if p.rng.random()>.33 else 'SeaAsh'
        p.box(m,x,y,level,step-.016,.225,.419,.017,c=p.rng.uniform(.657,.904),
              offset=True,chip=1.243)


def facing(p,w,top):
    # Local Y faces out. Dark bedding, irregular ashlar at the toe and
    # bands of fired brick. Keep breakup coarse enough to read in silhouette.
    for i in range(3):
        ashlar(p,w,.046-.026*i,-.163+.423*i,round(w/(1.073+.239*(i%2))))
    for j in range(2):
        u=p.rng.uniform(-.4,.33)*w
        joint(p,u,.162,.257 if j else .046,2+p.rng.randrange(4))
    # Broken, damp bedding under the lowest courses carries ground cover
    # in patches. A separate seed keeps the authored brick repairs intact.
    for j in (0,1,2,3):
        x=(.163+.167*j-.5)*w
        t=.5+.5*sin(.719*p.x+1.362*p.y+3.182*j)
        if t<.391:continue
        u=p.sub(x,.157,-.017,j*67.)
        u.instance('Fern'+str(j),0.,0.,.017,13*j,k=.537+.744*t,limit=45.)
        if t>.786:
            u.instance('ReedTuft'+str(j),.03,.04,.036,k=.611*t,limit=63.)
    for h in (1.223,3.672,5.821,8.712,10.422):
        if h+.53>top:break
        p.box('OldBrick',0,.004,h,w,.096,.449,.012,c=.804,offset=True)
        p.box('Limestone',0,.036,h+.441,w,.093,.091,.008,c=.775,offset=True)
        if p.rng.random()<.50:
            ashlar(p,w,.0,h+.548,round(w/1.456),'PaleBrick')
    p.box('Rubble',0,.068,-.8,w,.257,.854,.021,c=.592,offset=True)


def curtain(p,q,start,end,top=7.72):
    x,y=start
    u,v=end
    length=hypot(u-x,v-y)
    angle=degrees(atan2(v-y,u-x))
    f,g=inset(p,q,(x+u)*.5,(y+v)*.5,0,angle)
    f.box('Rubble',0,0,-6.2,length+.02,2.66,top+6.2,.014,c=.788,chip=1.13)
    g.box('Collision',0,0,-.843,length+.018,2.79,top+.887)
    crenel(f.sub(y=.873),length,top)
    f.slab('Blocks',0,-.39,top+.071,length,1.907,.163,.016,c=.78)
    faces=max(1,round(length/6.374))
    span=length/faces
    for i in range(faces):
        x=(i+.5)*span-length*.5
        for s in (-1,1):
            r=f.sub(x,s*1.33,0.,0. if s>0 else 180.)
            facing(r,span,top)
            if s<0:
                r.box('OldBrick',0,.082,-.216,.853,.485,top-.33,.019,
                      c=.816,chip=.889)
                r.slab('Blocks',0,.089,top-.468,.986,.646,.261,.026,c=.712)
                g.box('Collision',x,-1.417,-.39,.916,.547,top)
            elif i%2==0:
                # Stone shafts laid across the footing as spolia.
                for j in (-1,0,1):
                    a=j*.647
                    r.rod('Proconnesian',(a,-.1,.491),(a,.248,.491),.258,c=.642,n=15)


def tower(p,q,x,y,angle=0.,roof=False):
    f,g=inset(p,q,x,y,0.,angle)
    h=11.791
    w=8.413
    f.box('Rubble',0,0,-6.1,w,w,h+6.106,.026,c=.79)
    g.box('Collision',0,0,-.714,w+.367,w+.367,h+.761)
    for i in range(4):
        r=f.sub(a=i*90).sub(y=w*.5)
        facing(r,w,h)
        r.box('Blocks',-w*.5,.018,-.31,.516,.42,h+.207,.017,c=.739,chip=1.128)
        for x in (-1.854,1.854):
            for level in (4.937,9.368):
                r.box('Black',x,.062,level-.447,.211,.07,.862,.014,c=.24)
                for s in (-1,1):
                    r.box('Bedrock',x+s*.213,.063,level-.459,.221,.19,.922,.013,c=.785,chip=.842)
                r.arch('RedBrick',x,.053,level+.382,.122,.156,.206,.729,n=13)
                r.slab('Limestone',x,.089,level-.438,.858,.313,.153,.019,c=.678,chip=.931)
        crenel(r.sub(y=-.268),w,h+.046)
    if roof:
        for i in (-1,1):
            for j in (-1,1):
                f.box('OldDoor',i*2.974,j*2.974,h,.243,.217,1.682,.012,c=.757,grain=3)
        hipped_roof(f,7.634,7.634,h+1.59,.267,.381,.414,'TileShade')


def gate_leaf(p,q,side):
    # Open inward, hinges on the inner threshold. The iron straps wrap
    # both faces and the free edge clears the cart route.
    f,g=inset(p,q,1.802*side,-1.396,0.,-90)
    for j in range(8):
        h=2.874+.113*sin((j+.5)*pi/8)
        f.box('OldDoor',.114+j*.218,0,.071,.212,.193,h,.008,
              c=f.rng.uniform(.728,.894),grain=3,offset=True)
    g.box('Collision',.813,0,-.102,1.973,.293,3.13)
    for t in (.32,1.474,2.618):
        f.drum('Iron',0,0,t-.073,.133,.275,n=12,b=.009,c=.693)
        for s in (-1,1):
            f.box('Iron',.842,s*.11,t,1.768,.046,.124,.009,c=.783,grain=1)
            for i in range(5):
                x=.176+.319*i
                f.rod('Iron',(x,s*.121,t+.061),(x,s*.159,t+.061),.034,n=9,c=.98,end=.559)
    f.box('Cedar',1.684,0,.069,.124,.246,2.893,.012,c=.824,grain=3)


def postern():
    p,q=exposed_pair('ManganaGate',*GATE,HIGH,YAW)
    r=1.826
    spring=2.661
    top=7.72
    width=3.733
    # Counter-ring over a recessed barrel. The central opening stays
    # unobstructed from the court to the head of the staircase.
    p.spandrel('PaleBrick',0,0,spring,r,3.181,top,36,c=.749)
    q.spandrel('Collision',0,0,spring,r,3.182,top,24)
    for s in (-1,1):
        f=p.sub(a=0 if s==1 else 180.)
        u=(width+r)*.5
        f.box('Rubble',u,0,-.581,width-r+.017,3.187,top+.587,.019,c=.821)
        q.box('Collision',s*u,0,-.48,width-r+.093,3.273,top+.52)
        for i in range(6):
            f.box('Limestone' if i%3 else 'Blocks',r+.256,0.,.438*i,
                  .58,3.281,.427,.019,c=f.rng.uniform(.722,.881),chip=.96,offset=True)
        f.slab('Cream',r+.294,0,spring+.036,.745,3.47,.191,.014,c=.821)
        f.arch('Mortar',0,1.597,spring,r,.21,.672,.747,n=38)
        f.voussoirs('RedBrick',0,1.731,spring,r-.032,.259,.513,35,'Bedrock',6,c=.856,gap=.018)
        f.arch('Limestone',0,1.684,spring,r+.485,.198,.104,.779,n=35)
        for offset in (-1,1):
            f.box('OldBrick',offset*2.868,1.577,-.273,.699,.432,5.976,.023,c=.691,chip=1.158)
            f.slab('Blocks',offset*2.868,1.662,5.869,.961,.541,.233,.017,c=.885)
        f.slab('Limestone',0,1.643,5.588,5.893,.386,.211,.015,c=.836)
        # Simple incised-cross panel. No invented dedicatory text.
        f.box('Bedrock',0,1.597,5.793,1.011,.216,1.162,.021,c=.724,chip=.932)
        f.box('Cream',0,1.716,5.983,.12,.018,.812,.003,c=.812)
        f.box('Cream',0,1.711,6.431,.612,.031,.107,.004,c=.816)
        gate_leaf(p,q,s)
    crenel(p.sub(y=1.014),width*2,top)
    for j in range(6):
        for k in range(4):
            p.slab('Steps' if (j+k)%4 else 'PaleFlags',(k-1.5)*.863,(j-2.5)*.682,
                   .013,.852,.673,.172,.017,c=p.rng.uniform(.666,.801),chip=1.416,offset=True)
    q.slab('Collision',0,0,.011,3.565,4.128,.197)
    hang(p,0,0,4.468,3.382,'Lamp_SilverDish',1.172,1.02)
    lamp(p.pt(0,0,3.189),'Vesper',119,496,2170)
    paired(p,q)

    p,q=exposed_pair('ManganaCurtain',*GATE,HIGH,YAW)
    curtain(p,q,(-35.248,0),(-width,0))
    curtain(p,q,(width,0),(37.39,0))
    # Turn back to the previous survey's next retained section.
    curtain(p,q,(37.39,0),(93.46,-15.43))
    tower(p,q,-35.248,0.,roof=True)
    tower(p,q,37.39,0.,-7.)
    tower(p,q,93.46,-15.43,-15.,True)
    paired(p,q)


def landing():
    p,q=exposed_pair('Landing',*GATE,HIGH,YAW)
    mid=(SOUTH+NORTH)*.5
    span=NORTH-SOUTH
    depth=APRON-INLAND
    # The landward yard, sea wall and outside apron share a single slab.
    y=(APRON+INLAND)*.5
    p.slab('Rubble',mid,y,-.069,span,depth,7.7,c=.686)
    p.slab('Shady',mid,y,-.032,span,depth,.184,c=.73)
    q.slab('Collision',mid,y,-.012,span,depth,.441)
    p.slab('Flags',0,y,-.022,6.124,depth,.198,.017,c=.754,chip=.828)
    for x in (SOUTH,NORTH):
        s=-1 if x<0 else 1
        edge(p,q,(x,INLAND),(x,APRON),1.328)
        edge(p,q,(x,INLAND),(RADIUS*s,INLAND),1.434)
        edge(p,q,(x,APRON),(RAMP*s,APRON),1.124)
        for v in (-10.,5.7):
            u=(x+3.023*s)*.5
            p.slab('Setts',u,v,-.021,abs(x)-3.023,3.716,.112,.017,c=.786,offset=True)
        for j in range(5):
            u=(4.631+5.431*j)*s
            p.slab('Blocks',u,7.738,-.009,5.35,.319,.16,.022,c=.776,chip=1.166)
        lantern(p,s*3.347,-1.68,-.129,180)
        lantern(p,s*5.946,1.644,-.168,0)
    # A broad flight of stone treads between the inclined cart tracks.
    # The proxy is the slope under the noses. Retain clear landings above
    # and below each run for feet, wheeled traffic and shoulder cameras.
    drop=HIGH-WHARF
    w=TOE-APRON
    f,g=inset(p,q,0,APRON,0.,90)
    f.profile('Rubble',[(0,-6.9),(w,-6.9),(w,-drop-.116),(0,-.116)],0,2*RAMP,.662)
    g.profile('Collision',[(0,-drop-.621),(w,-drop-.621),(w,-drop-.012),(0,-.012)],0,2*RAMP)
    steps=16
    for i in range(steps):
        u=w*(i+.5)/steps
        z=-drop*i/steps
        for j in range(5):
            f.slab(('SeaCut','SeaCut','Limestone','SeaAsh','SeaCut','SeaCut','SeaAsh')[(j*3+i*i+i)%7],
                   u,(j-2)*1.554,z-.041,
                   w/steps-.007,1.547,.333,.019,c=f.rng.uniform(.653,.807),chip=1.081,offset=True)
        for s in (-1,1):
            f.slab('SeaAsh',u,s*4.161,z+.061,w/steps-.008,.53,.399,.014,
                   c=.794,chip=.941)
    for s in (-1,1):
        def ramp(t,offset,h):
            return w*t,s*offset,-t*drop+h
        for m,a,b in [('Setts',4.34,RAMP),('Flags',5.647,6.072),('Flags',7.869,8.29)]:
            rise=-.031 if m=='Setts' else -.014
            pts=[ramp(t,o,rise) for t,o in ((0,a),(1,a),(1,b),(0,b))]
            f.face(m,pts if s>0 else pts[::-1],.754)
        f.profile('Blocks',[(0,-3.98),(w,-3.98),(w,.973-drop),(0,.973)],s*(RAMP-.206),.431,.693)
        g.profile('Collision',[(0,-3.17),(w,-3.17),(w,1.078-drop),(0,1.078)],s*(RAMP-.206),.507)
        for j in range(9):
            f.beam('Cream',ramp(j/9.,RAMP-.21,1.026),ramp((j+.99)/9.,RAMP-.21,1.026),
                   .519,.143,c=f.rng.uniform(.684,.83))
    paired(p,q)

    p,q=exposed_pair('LowerWharf',*GATE,WHARF,YAW)
    # The space between the raised apron and quay is a lower walkway.
    # Join the two tracks at their toe and retain both flanks.
    for s,x in ((-1,SOUTH),(1,NORTH)):
        u=(x+s*RAMP)*.5
        w=abs(x)-RAMP
        p.slab('Rubble',u,(APRON+TOE)*.5,-.069,w,TOE-APRON,5.819,c=.658)
        p.slab('Shady',u,(APRON+TOE)*.5,-.032,w,TOE-APRON,.194,c=.774)
        q.slab('Collision',u,(APRON+TOE)*.5,-.012,w,TOE-APRON,.523)
        p.box('Blocks',u,APRON,-.226,w,.371,drop+.207,.022,c=.735,chip=1.069)
        q.box('Collision',u,APRON,-.21,w,.412,drop+.275)
        edge(p,q,(x,APRON),(x,COPING),1.191)
        for k in range(4):
            y=12.127+2.342*k
            p.slab('Setts',u,y,-.016,w-.67,2.316,.179,.022,c=p.rng.uniform(.709,.812))
    p.slab('Rubble',mid,(TOE+COPING)*.5,-.119,span,COPING-TOE,5.39,c=.636)
    p.slab('Flags',mid,(TOE+COPING)*.5,-.028,span,COPING-TOE,.233,.014,c=.731,chip=1.092)
    q.slab('Collision',mid,(TOE+COPING)*.5,-.012,span,COPING-TOE,.39)
    # Alternating long ashlars, darkened splash band and wet projecting toe.
    n=round(span/1.466)
    for j in range(n):
        x=SOUTH+span*(j+.5)/n
        f=p.sub(x,COPING)
        f.slab('SeaAsh' if j%4 else 'SeaCut',0,-.382,.002,
               span/n-.017,1.127,.462,.027,c=f.rng.uniform(.597,.783),chip=1.261,offset=True)
        for k in range(3):
            f.box('SeaAsh' if k%2 else 'SeaCut',0,.007,-1.817+.46*k,span/n-.015,.281,.452,
                  .021,c=.412+k*.072,chip=1.202,offset=True)
        if j%3:
            joint(f,-.439,-.977,.01,1+j%4)
            weed(f,-.219,.161,-.937)
        for k in range(2):
            f.instance('ShellBed'+str((j+k)%3),k*.609-.34,.148,-1.183+.121*sin(j+k),
                       0.,f.rng.uniform(.7,1.57),limit=29.)
    paired(p,q)
