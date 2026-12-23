"""Reusable fittings for the shaded streets below the palace orchards."""
from math import cos, pi, sin, tau

from east_magnaura_craft import bench, roof, support
from palace_mason import lantern


def frame(p,q,x,y,w,d,h,tile='UmberTiles',post=True,lamps=True,bays=None):
    """An open shed with visible tie beams and cross braces."""
    t=p.sub(x,y)
    b=q.sub(x,y)
    n=bays or max(1,round(w/4.3))
    for v in (-d*.461,d*.461):
        t.box('Cedar',0,v,h-.197,w+.113,.208,.213,.018,c=.809,grain=1)
        for i in range(n+1):
            u=(i/n-.5)*(w-.571)
            if post:
                t.box('PalatineBlock',u,v,-.004,.462,.463,.446,.021,c=.871)
                t.box('Cedar',u,v,.423,.21,.215,h-.476,.012,grain=3)
                t.box('DullIron',u,v,h-.754,.231,.241,.089)
                b.box('Collision',u,v,.004,.315,.329,h)
            else:
                support(t,b,u,v,h-.177,.215,'PalatineBlock')
            for side in (-1,1):
                if i==0 and side<0 or i==n and side>0:continue
                t.beam('Wood',(u,v,h-.998),(u+side*.996,v,h-.175),.103,.147)
            if v>0:t.box('PalaceOak',u,0,h-.245,.174,d+.204,.233,grain=2)
    roof(t,b,0,0,w,d,h,tile,.343,.424)
    if lamps:
        lantern(t,0,0,h-.243,.512,.934,'Flask',143,496)


def counter(p,q,x,y,w=3.77,yaw=0.,cloth=None,h=.914):
    t=p.sub(x,y,0.,yaw)
    for s in (-1,1):
        for side in (-1,1):
            t.box('Cedar',s*w*.434,side*.356,0.,.112,.114,h-.078,.009,grain=3)
        t.box('PalaceOak',0,s*.369,h-.305,w-.233,.12,.218,.012,c=.788,grain=1)
        t.box('Cedar',s*w*.434,0,.149,.118,.802,.13,grain=2)
    t.slab('PalaceOak',0,0,h,w,1.027,.104,.018,c=.817,grain=1)
    t.box('Wood',0,0,.164,w-.28,.088,.092)
    b=q.sub(x,y,0.,yaw)
    b.box('Collision',0,0,.009,w,1.027,h-.01)
    if cloth:
        t.slab(cloth,-.106*w,0,h+.009,w*.574,1.035,.023)
        t.box(cloth,-.106*w,.522,h-.461,w*.574,.024,.47,c=.855)
        t.box('Flax',-.106*w,.537,h-.426,w*.575,.017,.033)
    return t.sub(z=h+.012)


def trough(p,q,x,y,w,d,kind='fig',turn=0.,scale=.971,flowers=True):
    """A low planter with dense flower clumps reusing the garden meshes."""
    t=p.sub(x,y,0.,turn)
    for s in (-1,1):
        t.box('PaleBrick',0,s*d*.5,-.038,w+.189,.193,.424,.018,offset=True)
        t.box('Limestone',0,s*d*.5,.326,w+.211,.257,.128,.014,c=.802)
        t.box('PaleBrick',s*w*.5,0,-.039,.196,d-.089,.466,.012,offset=True)
        t.box('Limestone',s*w*.5,0,.326,.242,d-.192,.128,.014,c=.828)
    t.slab('ClayLoam',0,0,.365,w,d,.392,c=.687)
    b=q.sub(x,y,0.,turn)
    b.box('Collision',0,0,.002,w+.225,d+.225,.453)
    if kind:
        keys={'fig':('FigBark','FigLeaves'),'olive':('ShadeBark','ShadeLeaves'),
              'broad':('DistantTree4',),'tall':('GroveCypressHigh',),
              'fork':('GroveCypressFork',),'lean':('GroveCypressLean',)}[kind]
        angle=t.rng.uniform(0,360)
        for key in keys:
            t.instance(key,0.,0.,.334,angle,k=scale,limit=109. if kind in ('fig','olive') else 175.)
        b.drum('Collision',0,0,.311,.265*scale,3.59*scale,n=8)
    for i in range(max(2,round(w*d*.493))):
        u,v=t.rng.uniform(-.403,.403)*w,t.rng.uniform(-.396,.396)*d
        f=('FH_GeorgeFlower'+str(i%3) if flowers and i%2==0
           else ('GroveRush','GroveGrass','GroveFern')[i%3])
        t.instance(f,u,v,.343,i*89.,k=t.rng.uniform(.811,1.375),limit=47.)


def vessel(t,x,y,m='Pottery',r=.19,h=.361,lid=False):
    f=t.sub(x,y)
    f.lathe(m,0,0,0.,[(0.,r*.474),(.054*h,r*.481),(.26*h,r*.85),(.54*h,r),
            (.76*h,r*.945),(.89*h,r*.657),(.936*h,r*.701),(h,r*.683)],14)
    f.drum('HoneyDip',0,0,h-.047,r*.604,.017,15,c=.747)
    f.ring('HoneyLime',0,0,h-.011,r*.639,.019,n=16)
    if lid:
        f.drum('Cedar',0,0,h-.02,r*.731,.041,14)
        f.drum('Rope',0,0,h*.901,r*.71,.019,13)


def bouquet(t,x,y,z,pick=0,k=1.):
    """A tied small bunch made from existing leaf and flower heads."""
    f=t.sub(x,y,z)
    for i in range(3):
        a=i*tau/3
        f.instance('Bloom'+str((i+pick)%3),k*.061*cos(a),k*.061*sin(a),
                   .052*k,i*119.,k=1.723*k,limit=29)
    f.drum('VineGreen',0,0,.012,.031*k,.207*k,n=6)
    f.ring('Flax',0,0,.125*k,.037*k,.011*k,n=9)


def canvas(t,w,d,h,base,trim):
    """Two-sided dipped cloth sewn over a ridge pole, with a woven valance."""
    n=17
    for s in (-1,1):
        t.rod('Cedar',(-w*.501,d*s/2,h),(w*.501,d*s/2,h),.063,n=8)
        for j in range(n):
            left,right=w*(j/n-.5),w*((j+1)/n-.5)
            col=trim if j%5 in (0,1) else base
            def at(u,v):
                return (u,s*d*.5*v,h+.085+.651*(1-v)-.13*sin(pi*v)+.022*sin(u*3.8))
            for i in range(4):
                a,b=i/4,(i+1)/4
                pts=[at(left,a),at(right,a),at(right,b),at(left,b)]
                t.face(col,pts,.897)
                t.face(col,pts[::-1],.876)
            a,b=at(left,1),at(right,1)
            level=h-.212-.051*(j%2)
            pts=[a,b,(right,b[1]+s*.038,level),(left,a[1]+s*.038,level)]
            t.face(col,pts,.927)
            t.face(col,pts[::-1],.918)
            t.rod('Flax',pts[-1],pts[-2],.014,n=5)
    t.rod('PalaceOak',(-w*.543,0.,h+.68),(w*.543,0.,h+.68),.066,n=8)


def loft(p,q,w,d,z,wash):
    """A closed storey carried on brackets over the piers beside the arch."""
    t=p.sub(z=z)
    # Set the jetty outside the portal crown. All four struts have solid
    # masonry at their heels, even on the narrow front in the lower lane.
    t.slab('Cedar',0,-d*.5+.117,0,w+.157,d+.481,.179,.015,c=.812,grain=1)
    t.box(wash,0,-d*.5+.083,-.012,w-.112,d+.151,2.826,c=.927,offset=True)
    for side in (-1,1):
        x=side*(w*.5-.108)
        t.box('PalaceOak',x,.171,-.077,.201,.249,2.864,.014,grain=3)
        t.box('Wood',x,-d*.5,.571,.175,d+.142,.147,.009,grain=2,c=.783)
        for u in (.33,.716):
            t.box('Shutter',x,-u*d,.813,.149,min(1.395,d*.291),1.257,c=.694)
        for i in ((1.769 if w<10. else 2.523),w*.5-.692):
            t.beam('PalaceOak',(side*i,.246,-.953),(side*i,.422,-.137),.153,.146,c=.769)
            t.box('Wood',side*i,.229,-1.028,.221,.291,.239,.018,grain=1,c=.704)
            t.box('Cedar',side*i,.074,-.169,.197,.767,.169,.013,grain=2)
    for level in (.101,.486,2.562):
        t.box('Cedar',0,.213,level,w+.05,.123,.138,.009,grain=1,c=.776)
    n=2 if w<10. else 3
    for i in range(n):
        x=w*((i+.5)/n-.5)
        t.box('Blackware',x,.194,.884,1.337,.187,1.318,c=.569)
        for s in (-1,1):
            t.box('PalaceOak',x+s*.715,.247,.739,.096,.164,1.529,.006,grain=3)
            t.box('Shutter',x+s*1.104,.237,.844,.637,.121,1.362,c=.818)
        for j in range(8):
            t.box('Wood',x+(j-3.5)*.173,.329,.886,.056,.064,1.323,c=.782)
        t.box('DullIron',x,.348,1.446,1.417,.064,.055)
        t.slab('PalatineVein',x,.258,.904,1.688,.38,.157,.014,c=.894)
        t.box('PalaceOak',x,.274,2.17,1.718,.294,.142,.017,grain=1)
    q.box('Collision',0,-d*.5+.092,z-.171,w+.146,d+.379,2.993)
