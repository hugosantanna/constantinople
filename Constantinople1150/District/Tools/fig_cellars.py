"""Houses above open work bays. Local +Y faces the lane.

The open bay is the lower part of a retaining wall. Its foundation, floor,
stairs and props all follow the same survey point. Rooms upstairs are scenic.
"""
from math import ceil,cos,sin,tau

from fig_plan import ground
from monastery_craft import arch_bay,solid,stairs
from monastery_front_work import WOOD,bench,bowl,cask,hanging,herb,vessel
from quay_houses import FACES,LEVEL,balcony,eaves,roof,sash
from quay_trades import oil_dish
from shore_fishing_gear import basket


def fruit(f):
    """A shallow split-cane tray with two colours of sun-drying fruit."""
    f.box('Basket',0.,0.,0.,.854,.459,.034,.006,.83,grain=1)
    for s in (-1,1):
        f.box('Cedar',s*.419,0.,.018,.019,.477,.054,.004,.84,grain=2)
        f.box('Cedar',0.,s*.227,.016,.842,.019,.052,.005,.77,grain=1)
    for j in range(4):
        for i in range(9):
            if f.rng.random()<.156:continue
            x=(i-4)*.087+f.rng.uniform(-.007,.007)
            y=(j-1.5)*.098+f.rng.uniform(-.011,.011)
            m='Grape' if (j+i)%3 else 'SaffronGrain'
            f.lathe(m,x,y,.034,[(0.,.019),(.014,.037),(.042,.036),(.068,.012),
                               (.076,.009)],n=7,c=f.rng.uniform(.61,.93))


def rack(p,q,b,h):
    w=h.width
    if h.work in ('reeds','logs','fibre'):
        # Two cradles safely against the back of the bay. Cut ends face
        # the street, with stalks in sheaves and timber split for the fire.
        for j in (-1,1):
            x=(w*.25-.089)*j
            for side in (-1,1):
                p.box(WOOD,x+side*.887,-2.11,.0,.134,1.273,1.081,.007,.77,grain=3)
            b.box('Collision',x,-2.09,0.,1.91,1.224,.966)
            for tier in range(6):
                for i in range(9-tier//2):
                    u=x+(i-4+tier*.25)*.181
                    z=.091+.163*tier
                    front=p.rng.uniform(-1.592,-1.347)
                    if h.work=='logs':
                        p.rod('Bark',(u,-2.717,z),(u+.012,front,z+.007),.092,n=9,c=.73)
                        q.rod('Cedar',(u,front,z),(u,front+.018,z),.077,n=8,c=.836)
                    else:
                        m='Ware_Straw' if h.work=='fibre' else 'Basket'
                        p.rod(m,(u,-2.74,z),(u,front,z),.093,n=9,c=p.rng.uniform(.58,.92))
                        q.rod('Rope',(u,front-.23,z),(u,front-.19,z),.096,n=9,c=.79)
                        for k in range(6):
                            v=u+.058*cos(k*tau/6.)
                            a=z+.058*sin(k*tau/6.)
                            q.rod(m,(v,front-.044,a),(v,front+p.rng.uniform(.01,.091),a),.024,n=5)
        return
    if h.work in ('oil','casks'):
        for s in (-1,1):
            for j in range(3):
                x=s*(w*.5-.995-j*.862)
                if h.work=='casks':
                    cask(p,q,b,x,-2.165,1.093-.09*j,j==2)
                else:
                    # A storage jar on its own stone foot, with a cloth seal.
                    f=p.sub(x,-2.08)
                    f.drum('Rubble',0.,0.,0.,.328,.139,n=12,c=.78)
                    f.lathe('Earthenware',0.,0.,.137,[(0.,.174),(.068,.214),(.497,.353),
                            (.761,.356),(.968,.282),(1.06,.176),(1.119,.197)],n=16,c=.864)
                    f.drum('Flax',0.,0.,1.196,.21,.083,n=18,c=.716,b=.012)
                    q.ring('Rope',x,-2.08,1.213,.21,.011)
                    b.drum('Collision',x,-2.08,0.,.356,1.279,n=10)
                    for z in (.537,.582,.987):
                        q.ring('Ware_ClayPale',x,-2.08,z,.346,.014,n=18)
        return
    bench(p,q,b,0.,w-1.6,.79,.818,-2.178,trestle=True)
    for j in range(-2,3):
        f=q.sub(j*1.086,-2.18,.79,a=5.*j)
        if h.work=='linen':
            for k in range(4):
                m=('Flax','Indigo','MilkCloth','Mulberry')[(j+k)%4]
                f.sub(z=.068*k,a=k*1.51).box(m,0,0,0,.727,.432,.071,.011,.864)
        elif h.work=='pottery':
            for t in (-1,1):
                g=f.sub(t*.223,.04*t,0.,41.*(j+t),k=1.133+.183*t)
                vessel(g,'Ware_ClayPale' if j%2 else 'Earthenware',2)
        elif j%2:
            basket(f,'grapes')
        else:
            fruit(f)
    if h.work=='linen':
        p.rod(WOOD,(-w*.43,-2.22,2.39),(w*.43,-2.22,2.39),.056)
        for j in range(3):
            hanging(q.sub((j-1)*1.44,-2.18,2.42),1.37,1.019,
                    'MilkCloth' if j!=1 else 'Flax','Indigo',.51*j,pattern='linen')
    else:
        p.box('Cedar',0.,-2.594,1.72,w-1.459,.445,.079,.011,.794,grain=1)
        for j in range(-5,6):
            f=q.sub(j*.574,-2.586,1.799,a=71.*j)
            if h.work=='figs' and j%2:herb(f)
            elif abs(j)>2:vessel(f)
            else:bowl(f)


def lower(p,q,b,h):
    w,d=h.width,h.depth
    coat,_,foot,_,paint=FACES[h.finish]
    # A deep base behind the bay takes the bank. No dirt can project
    # through the workplace. The visible floor reaches the stair nosing.
    solid(p,b,foot,0.,-d*.5,-2.11,w,d,1.955,c=.789)
    solid(p,b,'Flags',0.,-1.457,-.155,w,2.914,.155,c=.712)
    solid(p,b,foot,0.,-(d+2.91)*.5,-.156,w,d-2.91,LEVEL+.156,c=.83)
    p.box(coat,0.,-2.902,.48,w-.259,.035,LEVEL-.52,c=.749)
    for s in (-1,1):
        side=s*(w*.5-.134)
        solid(p,b,foot,side,-1.52,0.,.268,2.838,LEVEL,c=.804)
        for z in (.51,1.83,2.397):
            q.box('OldBrick',side+s*.137,-d*.5,z,.041,d-.24,.099,.004,.825)
    span=(w-.514)/(h.bays or 2)
    count=h.bays or 2
    for i in range(count+1):
        x=(i-count*.5)*span
        if h.bays:
            solid(p,b,'Rubble',x,-.218,0.,.513,.476,LEVEL,c=.791)
            p.box('Blocks',x,-.218,1.934,.676,.58,.165,.014,.828)
            for z in (.054,.751,1.361):
                q.box('PaleBrick',x,-.218,z,.533,.498,.101,.007,.751)
        else:
            solid(p,b,'Blocks',x,-.218,0.,.48,.461,.412,.012,.88)
            solid(p,b,WOOD,x,-.201,.41,.187,.197,LEVEL-.41,.014,.728,grain=3)
            for s in (-1,1):
                if not 0<=i+.5*s<count:continue
                p.beam('Cedar',(x,-.169,1.953),(x+.894*s,-.169,2.985),.137,.142,.84)
        if i==count:continue
        center=x+span*.5
        if h.bays:
            arch_bay(p.sub(center,-.218),b.sub(center,-.218),span-.512,.461,
                     2.104,LEVEL,.693,m='OldBrick' if h.finish%2 else 'PaleBrick',
                     rim=.161,trim='Blocks')
    if not h.bays:
        solid(p,b,WOOD,0.,-.203,2.974,w,.259,LEVEL-2.974,.012,.752,grain=1)
    for j in range(6):
        p.box(WOOD,(w-.744)*(j/5.-.5),-1.6,2.945,.158,2.678,.213,.008,.776,grain=2)
    p.slab('Panel',0.,-1.46,LEVEL-.135,w-.26,2.94,.117,c=.74)
    # Walkable steps meet the terrain even if the approach is oblique.
    for x in ([0.] if h.bays==3 else [-span*.5,span*.5]):
        run=1.24
        for _ in range(5):
            drop=p.z-ground(*p.pt(x,run,0.)[:2])
            n=max(2,ceil(drop/.168))
            run=n*.303
        width=min(1.93,span-.893)
        stairs(p.sub(x,run,-drop,180.),b.sub(x,run,-drop,180.),width,drop,run,n,'Blocks')
    rack(p,q,b,h)
    if h.work in ('figs','oil','casks','pottery'):
        oil_dish(q.sub((w*.5-.266)*(-1 if h.finish%2 else 1),.047,2.501))


def upper(p,q,b,h,z,level):
    _,coat,_,_,paint=FACES[h.finish]
    w,d=h.width,h.depth
    start=level*LEVEL
    # A separate screened front with a real cut at each sash.
    if level==1:
        for u,v,a,l in [(0.,-d,180.,w-.005),(-w*.5+.007,-d*.5,90.,d-.028),
                        (w*.5-.007,-d*.5,-90.,d-.028)]:
            f=p.sub(u,v,0.,a)
            r=q.sub(u,v,0.,a)
            s=b.sub(u,v,0.,a)
            solid(f,s,coat,0.,-.149,start,l,.298,z-start,c=.868)
            for floor in range(level,h.levels):
                base=floor*LEVEL
                f.box(WOOD,0.,.032,base-.112,l,.108,.139,.007,.716,grain=1)
                for sign in (-1,1):
                    x=sign*l*.243
                    f.box('Char',x,.029,base+1.017,.836,.077,1.049,c=.398)
                    f.box(WOOD,x,.058,base+2.066,1.08,.154,.113,.008,.82,grain=1)
                    for i in range(6):
                        r.box(WOOD,x+(i-2.5)*.143,.106,base+1.017,.138,
                              .062,1.049,.006,paint,grain=3)
                    for bar in (1.134,1.862):
                        f.box('Cedar',x,.158,base+bar,.874,.051,.079,.007,.741,grain=1)
                    f.box(WOOD,x,.077,base+.896,1.022,.269,.122,.01,.811,grain=1)
            for sign in (-1,1):
                f.box(WOOD,sign*(l*.5-.092),.041,start,.134,.089,z-start,.006,.774,grain=3)
    solid(p,b,'Cedar',0.,-d*.5,start-.144,w,d,.144,c=.617)
    p.box(WOOD,0.,.021,start-.169,w,.199,.191,.009,.795,grain=1)
    count=3 if w<7.5 else 4
    span=w/count
    up=z if level+1==h.levels else start+LEVEL
    sill=start+.873
    for j in range(count):
        x=span*(j-(count-1)*.5)
        size=min(1.071,span*.505)
        head=sill+1.211
        for a in (-1,1):
            solid(p,b,coat,x+a*(span+size)*.25,-.164,start,
                  (span-size)*.5,.328,up-start,c=.907)
        for base,last in ((start,sill),(head,up)):
            solid(p,b,coat,x,-.164,base,size,.328,last-base,c=.907)
        kind=('screen','casement','shut','casement','screen')[(j+h.finish+level)%5]
        sash(p,q,b,h.finish,x,sill,size,head-sill,kind,j)
        if j==0 and h.key in ('Jars','Reeds','Olives') and level==1:
            import stonework as sw
            sw.lamp(p.pt(x,-.104,sill+.309),'HouseLamp',19,209,2190)
    for s in (-1,1):
        x=s*(w*.5-.094)
        p.box(WOOD,x,.038,start,.133,.109,up-start,.005,.793,grain=3)
        p.beam(WOOD,(x,.041,up-.817),(x-.764*s,.041,up-.092),.111,.112,.76)
    p.box(WOOD,0.,.042,up-.158,w,.115,.138,.006,.749,grain=1)
    if h.shape=='gallery':
        balcony(p.sub(z=start),q.sub(z=start),b.sub(z=start),w,h.finish,True)


def build(p,q,b,h):
    p,q,b=(h.frame(f.mesh) for f in (p,q,b))
    lower(p,q,b,h)
    height=eaves(h)
    for level in range(1,h.levels):
        upper(p,q,b,h,height,level)
    roof(p,q,b,h,height)
    return dict(name=h.key,plan=h.plan(),height=height,floor=p.z,work=h.work)
