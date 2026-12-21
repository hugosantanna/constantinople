"""A planted hillside returning to shade. Original low-overhead grove models.

The nearest cypresses use the campaign collection. Smaller stand trees,
palmed fig leaves, flowering herbs and low brush share our own local meshes.
"""
from math import sin,cos,pi,tau,sqrt,degrees
from random import Random
import stonework as sw
from mason import Frame, circle, plus, blend, times
from east_grove_site import ground, overlaps, HIT
from east_grove_trails import room, pathbed, trace, TRAILS

FIG='FH_WestGardenFig'
CYPRESS='FH_WestGardenCypress'
PATCH='FH_WestGardenHerbs'


def _grade(base,amt,wind):
    return tuple(max(0,min(255,round(u*amt))) for u in base)+(wind,)


def _branch(p,mat,base,elbow,tip,r):
    p.rod(mat,base,elbow,r,.878,n=6,end=.69)
    p.rod(mat,elbow,tip,r*.718,.925,n=5,end=.352)


def _figleaf(a,rise,k,base):
    """Palmed, lobed silhouette with damped movement at the leaf stalk."""
    for s in (-1,1):
        edge=[(0.,.0,.0),(.263,.46*s,-.001),(.368,.251*s,-.04),
              (.658,.439*s,-.07),(.674,.177*s,.007),(.981,0.,-.087)]
        v=(.475,0.,rise*.49+.094)
        color=_grade(base,.87,11)
        for i,(u,w) in enumerate(zip(edge,edge[1:])):
            def point(pt):
                x,y,z=pt
                return (x*k,y*k,(z+x*rise)*k)
            poly=[times(v,k),point(u),point(w)]
            cols=[color,_grade(base,1.06-.30*u[0],int(u[0]*33)),
                  _grade(base,1.06-.27*w[0],int(w[0]*33))]
            a.face('ManganaVine',poly[::-s],cols[::-s])


def _fig(p,variant):
    r=p.rng
    bark='GroveOakBark'
    for j in range(7):
        f=p.sub(a=j*360/7+r.uniform(-8.,9.))
        _branch(f,bark,(0,.077,.431),(0,.344,.069),(.061,.837,-.059),.084)
    trunk=[(0.,0.,-.155),(.024,-.068,.586),(.113,.023,1.036),(-.19,.156,1.491)]
    for j,(a,b) in enumerate(zip(trunk,trunk[1:])):
        p.rod(bark,a,b,.231-j*.033,c=.91,n=10,end=.859)
    for j in range(8):
        angle=j*2.39991+.29*variant
        lean=r.uniform(-.246,.246)
        reach=(1.754+.31*variant)*sqrt(1.-(j/8.)**3)
        rise=1.998+.26*j+r.uniform(-.127,.238)
        root=trunk[1+j%3]
        tip=circle(.0,.0,reach,angle,rise)
        elbow=circle(.0,.0,reach*.626,angle+lean,rise*.653)
        _branch(p,bark,root,elbow,tip,.115)
        for k in range(6):
            yaw=angle+(k-2.5)*.951
            start=tip if k%2==0 else blend(elbow,tip,.63)
            end=circle(*start[:2],r.uniform(.47,.863),yaw,start[2]+r.uniform(.115,.921))
            bend=blend(start,end,.59)
            _branch(p,'Stem',start,plus(bend,(0.,0.,-.077)),end,.036)
            # Fruit on short wood, a few intact clusters within arm's reach.
            if j<=3 and k%3==0:
                u,v,h=blend(start,end,.681)
                t=p.sub(u,v,h-.133)
                t.lathe('Bark',0.,0.,.0,[(0,.025),(.037,.057),(.075,.051),
                        (.097,.016),(.142,.013)],6,c=(112,47,159))
                t.rod('Stem',(0.,0.,.124),(0.,0.,.159),.01,.98,5)
            for m in range(3):
                rad=yaw+2.147*m
                x,y,z=end
                leafroot=circle(x,y,r.uniform(.266,.529),rad,z+r.uniform(-.103,.393))
                p.rod('Stem',end,leafroot,.013,c=.77,n=4,end=.382)
                for t in range(6):
                    spot=blend(end,leafroot,.328+.129*t)
                    d=degrees(rad)+t*137.507
                    g=p.sub(*spot,a=d)
                    value=r.uniform(.641,1.21)
                    rgb=(157,193,134) if variant else (167,189,106)
                    color=tuple(i*value for i in rgb)
                    _figleaf(g,r.uniform(-.643,.729),r.uniform(.218,.427),color)


def _spray(p,mat,root,tip,angle,w,slot,tone,wind=0):
    """Fold a branch across two halves of an existing campaign foliage card."""
    dx,dy=cos(angle)*w*.5,sin(angle)*w*.5
    sx,sy=-dy*.29,dx*.29
    u0=.5*(slot%2)
    v0=.5*(slot//2)
    a=_grade(tone,.664,0)
    b=_grade(tone,1.113,wind)
    for j in (-1,1):
        dv=plus(root,(j*dx+sx,j*dy+sy,0.))
        dt=plus(tip,(j*dx+sx,j*dy+sy,.023))
        u=u0+.25+j*.239
        uv=[(u0+.25,v0+.491),(u,v0+.491),(u,v0+.009),(u0+.25,v0+.009)]
        p.face(mat,[root,dv,dt,tip][::j],[a,a,b,b][::j],uv[::j])


def _cypress(p):
    rng=p.rng
    top=8.88
    def stem(h):return (.342*(h/top)**2,.181*sin(h*.737),h)
    for j in range(9):
        h=j*.93
        p.rod('GroveFibre',stem(h-.11),stem(h+.964),.167-.014*j,.92,n=8,end=.861)
    for j in range(48):
        t=(j+.274)/48.
        a=j*2.399817
        h=.846+t*7.236
        width=(1.131-.871*t**1.256)*rng.uniform(.652,1.)
        base=stem(h)
        x,y=base[:2]
        off=circle(x,y,width*.669,a,h+.376)
        bud=circle(x,y,width*.847,a,h+.829)
        _branch(p,'GroveFibre',base,off,bud,.019)
        for k in range(4):
            u=a+(k-1.5)*1.495
            root=blend(base,bud,.21+k*.205)
            tip=circle(*root[:2],width*(.573-.047*k),u,
                       root[2]+rng.uniform(.711,1.208))
            _spray(p,'GroveSpray',root,tip,u+pi*.5,.492+width*.509,(k+j)%4,(227,250,240))
    for j in range(6):
        _spray(p,'GroveSpray',stem(8.02),stem(9.38),j*.526,.514,j%4,(241,243,251))


def _herbs(p,variant):
    """Five metre-wide patches allow density without many placement records."""
    rng=p.rng
    for j in range(41):
        a=2.399633*j
        u=1.865*sqrt((j+.47)/41.)
        x,y=u*cos(a),.691*u*sin(a)
        h=rng.uniform(.193,.539)
        r=rng.uniform(.278,.64)
        for k in range(3):
            d=a+k*2.105
            top=circle(x,y,rng.uniform(.163,.428),d,h*.931)
            _spray(p,'GroveHerbage',(x,y,-.123),top,d+pi*.5,r,
                  0 if j%4==0 else 2+variant,(249,239,201),18)
    for j in range(9):
        x,y=rng.uniform(-1.27,1.27),rng.uniform(-.86,.86)
        f=p.sub(x,y)
        h=rng.uniform(.226,.604)
        f.rod('Stem',(0.,0.,-.04),(.066,.058,h),.006,.907,4)
        for k in range(5):
            a=f.sub(.066,.058,h,a=72*k)
            tone=(199,139,217,27) if variant else (224,198,111,29)
            a.face('Linen',[(0,0,0),(.018,.042,.023),(0,.059,.012),
                   (-.017,.041,.026)],tone)
        f.round('Giallo',.066,.058,h-.012,.014,.034,5)


def nursery():
    for name,make,args in ((FIG+'0',_fig,(0,)),(FIG+'1',_fig,(1,)),
                            (CYPRESS,_cypress,()),(PATCH+'0',_herbs,(0,)),(PATCH+'1',_herbs,(1,))):
        f=Frame(sw.Piece(name,df=False,nanite=False))
        make(f,*args)
        f.mesh.save(False)


def tree(p,q,x,y,z,kind,scale=1.,ang=0.):
    fig=kind in ('fig','broad')
    if fig:
        name=FIG+str(int(kind=='broad'))
    elif kind=='cypress':
        name=CYPRESS
    else:name=kind
    # Keep the two light silhouettes from the Loggias overlook (315–455 m).
    # Detailed figs and the more expensive grove stock stay close.
    limit=465. if name in (CYPRESS,'FH_WestGardenCanopy') else (169. if fig else 207.)
    p.instance(name,x,y,z,ang,k=scale,limit=limit)
    r=.264 if fig else (.207 if kind=='cypress' else .331)
    q.drum(HIT,x,y,z-.039,r*scale,2.942*scale,n=8,top=r*.871*scale)


# A sheltered valley and a row of cypresses broken by an old passage.
# The close trees alternate with much smaller specimens away from the terrace.
STANDS=(
    (-87.42,381.68,7.,4.),(-69.43,378.04,6.,3.7),(-48.5,390.54,4.,4.1),
    (-73.21,397.26,4.,2.7),(-61.67,395.19,4.,3.24),(-92.33,408.06,4.9,7.1),
    (-78.49,403.31,4.,3.48),(-75.93,420.51,4.,5.43),(-92.331,419.621,4.,3.56),
    (-66.821,428.064,3.7,3.4),(-81.98,445.23,4.64,6.72),
    (-70.621,443.986,5.973,4.917),(-40.152,448.391,4.81,3.96),
    (-48.121,426.637,6.3,4.481),(-77.612,455.31,4.12,4.52),
    (-93.21,465.84,4.451,7.623),(-72.431,474.627,4.29,5.018),
    (-59.681,474.246,4.36,2.97),(-89.593,484.61,6.1,7.2),
    (-73.925,495.715,7.62,6.24),(-56.382,492.469,6.418,6.04),
    (-40.927,502.617,7.314,5.012),(-37.285,479.346,4.242,6.641),
    (-36.315,468.171,3.937,2.686),(-22.072,455.837,5.371,5.347),
    (-30.16,426.38,5.3,4.44),(-31.821,391.881,4.852,5.474),
    (-15.656,483.426,5.938,4.282),(1.361,482.689,2.769,3.531),
    (-.128,427.178,4.27,5.735),(16.421,426.734,3.531,5.672),
    (2.787,452.976,4.246,6.68),(3.816,390.138,5.846,6.121),
    (17.82,439.31,2.51,4.23),(-16.638,505.432,5.611,3.329)
)


def woodland(p,q):
    nursery()
    occupied=[]
    def allowed(x,y,dist):
        if not (-96<x<19.32 and 374.812<y<508.815):return False
        if overlaps(x,y,dist) or room(x,y)<dist:return False
        return all((x-i)**2+(y-j)**2>(r+dist)**2 for i,j,r in occupied)
    for i,(x,y,w,d) in enumerate(STANDS):
        rng=Random(230601+i)
        pathbed(p,x,y,w,d,i)
        for k in range(10):
            u,v=x+rng.uniform(-.684,.684)*w,y+rng.uniform(-.63,.63)*d
            fig=(i+k)%4==0
            margin=1.361 if fig else .933
            if not allowed(u,v,margin):continue
            occupied.append((u,v,margin))
            kind='fig' if fig and i%2 else ('broad' if fig else 'cypress')
            if i in (4,10,21) and k==0:kind='GroveCypressLean'
            scale=rng.uniform(.747,1.158)
            tree(p,q,u,v,ground(u,v)+.009,kind,scale,rng.random()*360.)
            if k>=1:break
        for j in range(9):
            u,v=x+rng.uniform(-.825,.825)*w,y+rng.uniform(-.772,.772)*d
            if overlaps(u,v,.45) or room(u,v)<(.933 if j<4 else .457):continue
            if not (-96.499<u<19.15 and 375.<v<508.4):continue
            if j<4:
                name=PATCH+str((i+j)%2)
                k=rng.uniform(.654,1.158)
            else:
                name=('GroveRush','GroveFern','GroveGrass')[j%3]
                k=rng.uniform(.984,1.659)
            p.instance(name,u,v,ground(u,v)+.012,rng.random()*360.,k,limit=61.)
    return occupied


def roadside(p):
    """Scatter broken hems of grass and dry seed heads along the wood walk."""
    name='FH_WestGardenVerge'
    f=Frame(sw.Piece(name,df=False,nanite=False),38.,-438.,4.)
    r=Random(73417)
    for k,(w,_) in TRAILS.items():
        row=trace(k)
        for j in range(3,len(row)-3):
            x,y,_=row[j]
            dx,dy,_=row[j+1]-row[j-1]
            d=sqrt(dx*dx+dy*dy)
            for side in (-1.,1.):
                h=sin(.562*j+side*1.927)+.44*cos(.237*j)+r.uniform(-.586,.764)
                if h<-.243:continue
                count=3+int(max(0.,h)*3)
                for n in range(count):
                    dist=side*r.uniform(w*.465,w*.683+.426)
                    along=r.uniform(-.376,.369)
                    u=x+(-dy*dist+dx*along)/d
                    v=y+(dx*dist+dy*along)/d
                    if not (-98.26<u<21.089 and 372.86<v<510.76):continue
                    if overlaps(u,v,.097) or room(u,v)<-.161:continue
                    z=ground(u,v)-.039
                    rise=r.uniform(.117,.309)*(.817+.14*h)
                    width=rise*r.uniform(1.18,2.37)
                    a=r.uniform(0.,tau)
                    tip=circle(u,v,rise*.361,a,z+rise)
                    tint=(248,219,156) if n%4==0 else (174,192,128)
                    _spray(f,'GroveHerbage',(u,v,z),tip,a+pi*.5,width,
                           3 if n%4==0 else 2,tint,12)
                    if n%3==1:
                        _spray(f,'GroveHerbage',(u,v,z),tip,a,width*.891,2,(162,178,109),12)
    f.mesh.save(False)
    p.instance(name,-38.,438.,-4.,limit=154.)
