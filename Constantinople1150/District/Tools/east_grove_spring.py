"""One covered source. Cool marble, a bronze bird and a frequently used sill.

The bronze heron is an original design for this garden. The exedra has
its own curved marble lining, crown and worn plaster vault.
"""
from math import cos,sin,pi,tan,tau,sqrt
from palace_mason import pair, lantern
from east_fabric import coping
from east_grove_site import BOND,VEIN,FOSSIL,WHITE,DARK,GREEN,HIT,SIDES,POOL
from east_grove_arcade import hanging,trim,leaf_cap,post
from east_grove_botany import tree,PATCH

R=3.611
H=3.273
RISE=2.721
CENTRE=(-61.493,455.477,POOL)
COPPER='GreenCopper'
PATINA='GroveVerdigris'


def oval(f,mat,x,y,z,u,v,w,n=12,tilt=0.,tint=.928):
    """An ellipsoid with a pitch along the local Y axis."""
    def point(i,j):
        a=j*tau/n
        t=pi*(i/6-.5)
        du,dv,dw=u*cos(t)*cos(a),v*cos(t)*sin(a),w*sin(t)
        return (x+du,y+dv*cos(tilt)-dw*sin(tilt),z+dv*sin(tilt)+dw*cos(tilt))
    for j in range(n):
        for i in range(6):
            vs=[point(i,j),point(i,j+1),point(i+1,j+1),point(i+1,j)]
            if i==0:vs.pop(0)
            if i==5:vs.pop(-1)
            f.face(mat,vs,tint)


def heron(p):
    """A single folded-wing bronze on a small plinth above the water."""
    p.lathe(FOSSIL,0,0,.388,[(0,.435),(.114,.421),(.268,.361),
              (.324,.358),(.396,.442),(.507,.437)],14,c=.829)
    for h in (.713,.879):p.drum(GREEN,0,0,h,.436,.044,n=14)
    # An unobtrusive branch supports the bronze and houses the supply.
    p.rod(PATINA,(0,-.162,.877),(0,-.291,1.602),.071,c=.812,n=8,end=.641)
    for s in SIDES:
        heel=(s*.124,-.118*s,.926)
        knee=(s*.106,-.089-.054*s,1.246)
        p.rod('Bronze',heel,knee,.024,n=8,end=.801)
        p.rod(COPPER,knee,(s*.095,.024,1.581),.027,n=8,end=1.404)
        oval(p,PATINA,*knee,.035,.043,.064,7)
        for d in (-1,0,1):p.rod('Bronze',heel,(heel[0]+d*.086,heel[1]+.192,.915),.017,n=5,end=.391)
    oval(p,COPPER,0.,-.141,1.667,.197,.427,.217,18,tilt=.206)
    oval(p,'Bronze',0.,.064,1.705,.156,.212,.245,14,tilt=.252)
    for s in SIDES:
        oval(p,PATINA,s*.143,-.19,1.699,.083,.353,.164,14,tilt=.271)
        for j in range(7):
            x=s*(.148-.012*j)
            y=-.361-.037*j
            z=1.715-.029*j
            p.rod('Bronze' if j in (0,6) else COPPER,(x,y+.326,z+.101),
                  (s*.061,y-.223,z-.168),.047,c=.937,n=7,end=.279)
        for j in range(9):
            k=j%3
            a=j//3
            x=s*(.194+.026*sin(k*pi/3))
            y=-.291+.088*a+.031*k
            z=1.641+.061*k+.024*a
            p.rod(COPPER,(x,y,z+.055),(x*.92,y-.181,z-.027),.027,c=.975,n=6,end=.081)
    # The crook is one continuous hollow casting. Vary its radius strongly.
    line=[(.115,1.726,.121),(.211,1.84,.107),(.248,1.946,.086),
          (.209,2.031,.076),(.144,2.136,.063),(.134,2.207,.062),
          (.186,2.262,.059),(.281,2.304,.063),(.394,2.312,.072)]
    for j,((v,h,w),(y,z,r)) in enumerate(zip(line,line[1:])):
        p.rod(COPPER,(0,v,h),(0,y,z),w,c=.962,n=12,end=r/w)
        p.round(COPPER,0,v,h-w,w,2*w,10)
    oval(p,COPPER,0,.444,2.313,.089,.153,.096,14,tilt=-.233)
    for s in SIDES:
        p.rod(PATINA,(s*.061,.467,2.352),(s*.042,.154,2.389),.031,n=6,end=.127)
        p.round('DullGold',s*.086,.467,2.304,.019,.044,9)
        p.round(DARK,s*.099,.477,2.312,.011,.026,7)
    for s in SIDES:
        p.rod('Bronze',(0,.549,2.27+s*.019),(0,.927,2.104+s*.008),
              .043,n=7,end=.163)
    # The stream runs forward from the bill then drops into the basin.
    def at(t):return (0.,.916+.235*t,2.112-.193*t-1.391*t*t)
    for i in range(12):
        p.rod('Water',at(i/12),at((i+1)/12),.023-.0008*i,n=7,end=.973)
    for i in range(4):p.ring('GroveRainPool',0.,1.146,.566,.086+.104*i,.008,21,4)
    for j in range(16):
        a=tau*j/16
        p.round('Water',.079*cos(a),1.146+.079*sin(a),.547,.022,p.rng.uniform(.059,.139),6)


def wall(f,b):
    """Faceted outer wall, curved brick and plaster inside, separate lead shell."""
    steps=11
    d=.361
    u=tan(pi/(2*steps))
    for j in range(steps):
        k=90+(j+.5)*180/steps
        a=f.sub(a=k)
        q=b.sub(a=k)
        loop=[(-R*u,R),(R*u,R),((R+d)*u,R+d),(-(R+d)*u,R+d)]
        a.floorpoly(BOND,loop,H,H+.033,c=.82)
        q.floorpoly(HIT,loop,H,H+.033)
        # A green marble wainscot has survived under the protruding coping.
        a.box('BoukoleonPlinth',0,R-.011,.0,2*R*u,.11,.877,c=.823)
        a.box(VEIN,0,R-.035,.827,2*R*u,.131,.126,.011,c=.926)
        a.box(GREEN if j%2==0 else 'Cipollino',0,R-.044,.942,2*R*u-.037,.069,1.254,c=.742)
        a.box(WHITE,0,R-.057,2.161,2*R*u,.13,.124,.013,c=.847)
        a.box(FOSSIL,0,R-.024,2.274,2*R*u,.106,.873,c=.712)
        a.box(VEIN,0,R-.053,3.116,2*R*u,.154,.179,.016,c=.978)
        trim(a,0,R-.082,2.461,2*R*u,side=-1,height=.247)
        a.box('PaleBrick',0,R+d,.571,2*(R+d)*u,.081,.138,c=.859)
        a.box(VEIN,0,R+d,H-.177,2*(R+d)*u,.187,.208,.015,c=.817)
    # Rest the lower rim over the full thickness of the wall.
    for upper in (False,True):
        w,h=(R+.532,RISE+.361) if upper else (R-.086,RISE)
        profile=[(h*sin(j*pi/28),w*cos(j*pi/28)) for j in range(15)]
        if not upper:profile.reverse()
        f.lathe('Lead' if upper else 'DaphnePlaster',0,0,H,profile,36,
                c=.846 if upper else .762,caps=False,a=180,span=180)
        if upper:b.lathe(HIT,0,0,H,profile,24,caps=False,a=180,span=180)
    # The open, stone-ribbed face is a true arch, not an opaque panel.
    f.arch(BOND,0,0,H,R-.141,.67,.559,c=.823,n=32,rise=RISE-.102)
    f.voussoirs(FOSSIL,0,.362,H,R-.121,.189,.423,25,WHITE,5,.87,RISE-.098)
    f.arch(GREEN,0,.361,H,R-.038,.229,.062,c=.762,n=26,rise=RISE-.039)
    b.arch(HIT,0,0,H,R-.143,.679,.567,n=21,rise=RISE-.104)
    for j in range(1,8):
        a=f.sub(z=H,a=j*22.5)
        track=[((R+.534)*-cos(i*pi/20),0.,(RISE+.367)*sin(i*pi/20)) for i in range(11)]
        for u,v in zip(track,track[1:]):a.beam('Lead',u,v,.061,.052,c=.949)
    for hand in SIDES:
        a=f.sub(hand*(R+.072),0)
        a.box(VEIN,0.,0.,-.056,.892,.867,.411,.029,c=.918)
        a.lathe('Cipollino',0,0,.312,[(0,.377),(.078,.383),(.117,.312),
                (.211,.287),(H-.789,.241)],18,c=.894)
        leaf_cap(a,0,H,.263)
        b.box(HIT,hand*(R+.072),0,.001,.854,.832,H)
        lantern(f,hand*2.316,-1.106,5.236,1.938,.959,'Hood',113,626)
        # Tie the chain to the masonry at the outer ring of the canopy.
        f.rod('Bronze',(hand*2.316,-1.106,5.21),(hand*2.316,-1.106,5.583),.016,n=7)
    hanging(f,-2.799,.398,4.911,.783,6)
    hanging(f,3.048,.381,4.743,1.096,5)


def fountain(f,b):
    a=f.sub(0,-1.066)
    b=b.sub(0,-1.066)
    a.drum('BoukoleonPlinth',0,0,.009,2.587,.147,32,b=.038,c=.836)
    a.lathe(WHITE,0,0,.118,[(0,2.425),(.134,2.428),(.338,2.193),
             (.421,2.249),(.544,2.217),(.581,2.147),(.568,1.994),
             (.461,1.978),(.247,1.958)],36,c=.849)
    a.ring(GREEN,0,0,.539,2.212,.042,32,7,c=.847)
    a.drum('Water',0,0,.507,1.989,.056,38)
    heron(a.sub(0,-.709))
    b.drum(HIT,0,0,.002,2.256,.664,n=20)
    b.drum(HIT,0,-.642,.322,.646,2.038,n=9)
    for j in range(5):
        s=a.sub(a=21+j*74)
        s.instance('GroveRush',0,1.704,.477,47*j,.473,limit=49.)
    for j in range(11):
        a.round('GroveRainPool',a.rng.uniform(-1.591,-1.146),
                a.rng.uniform(-.385,.633),.557,.047,.013,6,c=.43)


def build_spring():
    with pair('WesternSpring',POOL) as (p,q):
        f=p.sub(*CENTRE[:2])
        b=q.sub(*CENTRE[:2])
        wall(f,b)
        fountain(f,b)
        for s in SIDES:
            coping(f,b,s*2.779,2.391,.036,1.927,.581,angle(s))
        # Worn light-coloured thresholds are visible even under dense leaves.
        for j in range(8):
            t=f.sub(a=-57.75+16.5*j)
            t.box('BoukoleonQuay',0,3.282,.002,.913,1.347,.041,.011,
                  c=t.rng.uniform(.707,.941),chip=.91)
        post(p,q,-44.821,464.62,.023,136.,.924,97)
        coping(p,q,-46.31,458.96,.019,3.246,.653)
        coping(p,q,-61.15,465.37,.019,3.127,.712,-4.)
        for x,y,scale in ((-46.718,454.482,1.253),(-64.103,466.017,.871)):
            figbed(p,q,x,y,scale)
        harvest(p,q,-57.71,466.121,.017,-4.415)


def angle(s):
    return -s*48.


def figbed(p,q,x,y,k=1.):
    a=p.sub(x,y)
    a.drum('BoukoleonPlinth',0,0,-.042,1.471,.361,14,c=.819)
    a.drum('ClayLoam',0,0,.279,1.366,.109,n=14,c=.834)
    a.ring(VEIN,0,0,.379,1.39,.104,18,6,c=.847)
    q.drum(HIT,x,y,.006,1.457,.456,14)
    tree(a,q.sub(x,y),0,0,.379,'broad',k,a.rng.uniform(0.,360.))
    a.instance(PATCH+'0',0,0,.367,0,.611,limit=57.)


def harvest(p,q,x,y,z,angle=0):
    """A handled pitcher, picking basket and cloth on a rough stone seat."""
    a=p.sub(x,y,z,angle)
    b=q.sub(x,y,z,angle)
    coping(a,b,0,0,.009,2.326,.741)
    a.box('Linen',-.317,.027,.513,1.209,.637,.022,.008,c=.833)
    a.lathe('Basket',-.347,.015,.522,[(0,.241),(.147,.328),(.301,.371),
         (.367,.338),(.349,.309),(.133,.298),(.051,.195)],16,c=.829)
    a.ring('Rope',-.347,.015,.87,.336,.021,15,6,c=.814)
    for i in range(19):
        n=i*2.3998
        r=sqrt(i/19)*.259
        j=a.sub(-.345+cos(n)*r,.017+sin(n)*r,.777+.094*(1-r/.26))
        j.lathe('Linen',0,0,0,[(0,.034),(.039,.066),(.084,.048),
                (.126,.017),(.137,.019)],8,c=a.rng.choice(((95,58,83),(165,139,76),(74,68,84))))
    a.lathe('Pottery',.594,-.059,.509,[(0,.139),(.046,.147),(.229,.218),
            (.403,.149),(.459,.077),(.565,.073),(.611,.095),
            (.634,.087),(.607,.073),(.539,.062)],16,c=.9)
    a.ring('Glaze',.594,-.059,.916,.136,.013,16,5,c=.939)
    path=[(.594,-.053,1.051),(.753,-.057,1.084),(.847,-.058,.992),(.747,-.057,.858)]
    for l,r in zip(path,path[1:]):a.rod('Pottery',l,r,.026,n=6)
    b.box(HIT,0,0,.423,1.717,.677,.655)
