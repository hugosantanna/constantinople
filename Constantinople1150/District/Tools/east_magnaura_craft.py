"""Construction kit for the eastern palace terraces. Positions in district metres.

X runs along an arcade or stair and local positive Y faces the spectator.
Only the ground and architectural collisions are authoritative for movement.
"""
from math import atan2, cos, degrees, hypot, pi, sin, tau

import stonework as sw
from district_land import ground_z
from house import hipped_roof
from palatine_dress import dress
from palace_mason import garden, lantern


def deck(p,q,x0,x1,y0,y1,z,mat='PaleFlags',bottom=None,edging=True):
    """Backing is full-depth, with the heel below the lowest hillside corner."""
    x,y,w,d=(x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0
    if bottom is None:
        bottom=float(ground_z([x0,x0,x1,x1],[y0,y1,y0,y1]).min())-.52
    assert bottom<z-.25 and min(w,d)>.12
    p.slab(mat,x,y,z,w,d,.17,c=.916,offset=True)
    p.box('PalatineBond',x,y,bottom,w-.006,d-.006,z-.167-bottom,c=.842,offset=True)
    if edging:
        p.box('PalatineBlock',x,y,z-.363,w+.034,d+.034,.177,.009,c=.84,offset=True)
    q.slab('Collision',x,y,z,w,d,z-bottom)


def crossing(p,q,a,b,width,steps=0,rails=False,mat='PalatineVein',heel=None):
    """Join at the exact deck levels. Half treads centre risers on the ramp."""
    x,y,z=a
    dx,dy,dz=b[0]-x,b[1]-y,b[2]-z
    run=hypot(dx,dy)
    pose=(x,y,z,degrees(atan2(dy,dx)))
    t,s=p.sub(*pose),q.sub(*pose)
    left,right=t.pt(0,0,0),t.pt(run,0,dz)
    bottom=min(float(ground_z([left[0],right[0]],[left[1],right[1]]).min())-left[2],dz,0.)-1.07
    if heel is not None:
        bottom=heel-z
    profile=[(0,bottom),(run,bottom),(run,dz),(0,0)]
    s.profile('Collision',profile,0,width)
    if steps:
        assert abs(dz/steps)<.195 and run/steps>.26
        for i in range(steps+1):
            l=max(0.,(i-.5)*run/steps)
            r=min(run,(i+.5)*run/steps)
            top=i*dz/steps
            t.slab(mat,(l+r)*.5,0,top,r-l,width,.164,.006,c=t.rng.uniform(.78,.99))
            t.box('PalatineBond',(l+r)*.5,0,bottom,r-l,width-.015,top-.154-bottom,c=.819)
    else:
        t.profile('PalatineBond',[(0,bottom),(run,bottom),(run,dz-.13),(0,-.13)],0,width,c=.82)
        t.profile(mat,[(0,-.145),(run,dz-.145),(run,dz),(0,0)],0,width,c=.849)
        n=max(1,round(run/2.52))
        for i in range(n):
            u=(i+.5)*run/n
            t.beam('PalatineBlock',(u,-width*.5,u*dz/run),(u,width*.5,u*dz/run),
                   .114,.014,c=.87)
    if rails:
        for sign in (-1,1):
            side=(width*.5-.12)*sign
            s.profile('Collision',[(0,-.12),(run,dz-.12),(run,dz+.92),(0,.92)],side,.21)
            for level,w,h,m in ((.072,.317,.174,'PalatineBlock'),(.876,.151,.121,'PalaceOak')):
                t.beam(m,(0,side,level),(run,side,level+dz),w,h,c=.897)
            n=max(1,round(run/1.26))
            for i in range(n+1):
                u,v=i*run/n,i*dz/n
                t.box('PalatineVein',u,side,v-.045,.185,.212,1.022,.015,c=.866)
                t.slab('BurntTiles',u,side,v+1.014,.254,.284,.105,.009)
    return run


def border(p,q,a,b,z,height=1.,width=.32,cap='PalatineVein'):
    dx,dy=b[0]-a[0],b[1]-a[1]
    pose=((a[0]+b[0])/2,(a[1]+b[1])/2,z,degrees(atan2(dy,dx)))
    t,s=p.sub(*pose),q.sub(*pose)
    d=hypot(dx,dy)
    t.box('PalatineBond',0,0,-.13,d,width,height+.045,c=.856)
    t.box(cap,0,0,height-.104,d+.012,width+.091,.123,.012,c=.882,offset=True)
    t.box('ArchBrick',0,0,.118,d,width+.037,.147)
    s.box('Collision',0,0,-.155,d,width+.066,height+.175)
    for i in range(max(1,round(d/4.3))+1):
        u=d*(i/max(1,round(d/4.3))-.5)
        t.box('PalatineBlock',u,0,-.05,width+.13,width+.12,height+.096,.019,offset=True)
        t.slab(cap,u,0,height+.161,width+.19,width+.19,.128,.018,c=.82)


def ribbon(p,x0,x1,y,z,h=.36,mat='PalatineVine',side=1):
    points=[(x0,y,z),(x0,y,z+h),(x1,y,z+h),(x1,y,z)]
    u=(x1-x0)/sw.matfactors(mat)[0]
    uv=[(0,1),(0,0),(u,0),(u,1)]
    if side<0:
        points.reverse()
        uv.reverse()
    p.face(mat,points,.93,uv)


def roundel(p,x,y,z,r,mat='PalaceEagle',n=24):
    """A front-facing medallion with a chased rim."""
    for i in range(n):
        a,b=tau*i/n,tau*(i+1)/n
        xy=((0.,0.),(cos(b),sin(b)),(cos(a),sin(a)))
        p.face(mat,[(x+r*u,y,z+r*v) for u,v in xy],.943,[(.5+u*.5,.5-v*.5) for u,v in xy])
        p.rod('DullGold',(x+r*cos(a),y,z+r*sin(a)),(x+r*cos(b),y,z+r*sin(b)),.021,n=6)


def inlay(p,x,y,r,z=.013,n=12,field='Porphyry'):
    """Geometric opus sectile. Each stone is posed in the pavement plane."""
    p.drum('Verde',x,y,z-.036,r,.031,n*3)
    p.drum('Giallo',x,y,z-.031,r*.948,.031,n*3)
    p.drum(field,x,y,z-.025,r*.875,.027,n*3)
    t=p.sub(x,y,z+.004)
    for i in range(n):
        a=t.sub(a=i*360./n)
        m='Cipollino' if i%2 else 'Pavonazzetto'
        a.face(m,[(.29*r,0,0),(.576*r,-.118*r,0),(.844*r,0,0),(.576*r,.118*r,0)])
        a.face('Giallo',[(.51*r,0,.002),(.604*r,-.047*r,.002),(.703*r,0,.002),(.604*r,.047*r,.002)])
    t.drum('Proconnesian',0,0,-.013,r*.29,.019,32)
    t.drum('Verde',0,0,-.009,r*.245,.017,32)


def support(p,q,x,y,h,r=.269,stone='Cipollino',fine=False):
    """A secular column with a flared basket and polished collar bands."""
    t=p.sub(x,y)
    t.slab('PalatineVein',0,0,.174,3.04*r,3.04*r,.206,.016,c=.846)
    t.lathe('Pavonazzetto',0,0,.133,[(0,1.41*r),(.135,1.45*r),(.182,1.15*r),
                      (.259,1.23*r),(.31,1.036*r)],16)
    t.drum(stone,0,0,.432,r,h-.834,20,top=.858*r,c=t.rng.uniform(.815,.999))
    t.lathe('Proconnesian',0,0,h-.492,[(0,.93*r),(.069,1.076*r),(.115,.945*r),
                    (.32,1.421*r),(.377,1.50*r)],16)
    t.box('PalatineVein',0,0,h-.126,3.06*r,3.06*r,.137,.016,c=.894)
    for v in (.447,h-.47):
        t.drum('DullGold' if fine else 'Giallo',0,0,v,r*1.044,.043,16)
    if fine:
        for i in range(12):
            f=t.sub(a=i*30)
            f.rod('Ivory',(r,0,h-.381),(r*1.451,0,h-.180),.032,n=6,end=.061)
            if not i%3:
                f.round('DullGold',1.454*r,0,h-.2,.056,.071,n=7)
    q.drum('Collision',x,y,.1,r+.035,h,10)
    q.box('Collision',x,y,-.053,3.013*r,3.013*r,.462)


def arcade(p,q,axes,spring,r=.251,depth=.489,rise=1.17,crown=.64,stone='Cipollino',fine=False):
    for x in axes:
        support(p,q,x,0,spring,r,stone,fine)
    for i,(l,u) in enumerate(zip(axes,axes[1:])):
        x,w=(l+u)/2,(u-l)/2
        p.spandrel('PalatineBond',x,0,spring,w,depth,spring+rise+crown,rise=rise)
        p.voussoirs('PalatineBlock',x,0,spring,w,depth+.155,.237,15,'RedBrick',3,rise=rise)
        p.arch('PalatineVein',x,0,spring,w-.071,depth+.179,.082,n=18,rise=rise-.05)
        if fine:
            for a in (0,180):
                roundel(p.sub(x,0,0,a),0,depth*.5+.025,spring+rise+.304,.217,
                        'PalacePeacock' if i%2 else 'PalaceEagle',16)
    x,d=(axes[0]+axes[-1])*.5,axes[-1]-axes[0]+.47
    p.box('PalatineVein',x,0,spring+rise+crown-.116,d,depth+.26,.173,.014)
    q.box('Collision',x,0,spring+.096,d,depth,rise+crown)
    return spring+rise+crown


def grille(p,x,y,bottom,width,h,n=7):
    """Small lozenge vents set behind a slit, open to moving daylight."""
    p.box('PalaceOak',x,y,bottom-.058,width+.163,.139,.116,.008)
    p.box('PalaceOak',x,y,bottom+h-.055,width+.163,.139,.124,.008)
    for i in range(n+1):
        u=x-width*.5+i*width/n
        p.box('Cedar',u,y,bottom,.039,.061,h,c=.88)
    for s in (-1,1):
        p.box('PalaceOak',x+s*(width*.5+.035),y,bottom,.104,.135,h,.01)
    for j in range(1,4):
        p.box('Bronze',x,y+.016,bottom+h*j/4,width,.064,.028,c=.77)


def portal(p,q,span,h,start=2.93,w=2.54,thick=.62,stone='PalatineBond',rise=.786,fine=False):
    """Both jambs, arch, backing and collision. Local X spans the wall."""
    width=(span-w)*.5
    assert width>.17 and h>start+rise+.05
    for s in (-1,1):
        x=(w+width)*.5*s
        p.box(stone,x,0,-.12,width,thick,h+.123,c=.889,offset=True)
        q.box('Collision',x,0,-.131,width,thick,h+.138)
        p.box('PalatineVein',s*(w*.5+.102),0,-.022,.217,thick+.176,start+.081,.022)
        p.box('Giallo',s*(w*.5+.123),0,start-.143,.369,thick+.237,.153,.012)
        p.box('PalatineBlock',s*(w*.5+.142),0,-.044,.336,thick+.23,.41,.016)
    p.spandrel(stone,0,0,start,w*.5,thick,h,rise=rise)
    p.voussoirs('PalatineVein',0,0,start,w*.5,thick+.184,.227,17,'ArchBrick',3,rise=rise)
    p.arch('Giallo',0,0,start,w*.5-.063,thick+.209,.069,n=18,rise=rise-.031)
    q.box('Collision',0,0,start,w,thick,h-start)
    if fine:
        for s in (-1,1):
            # Folded back oak leaves, clear of the moving line.
            t=p.sub(s*(w*.5+.144),-thick*.5-.063)
            t.box('PalaceOak',0,-.575,.019,.128,1.156,start-.055,.012)
            for u in (.245,.654,1.079):
                t.box('Bronze',0,-u,.133,.159,.04,start-.299)
            for z in (.191,1.38,start-.2):
                t.box('DullIron',0,-.575,z,.149,1.165,.058)
            q.box('Collision',s*(w*.5+.144),-thick*.5-.638,.022,.152,1.18,start)


def window(p,q,width,height,sill=1.42,h=1.45,w=1.27,depth=.53,stone='PalatineBond',openwork=True):
    """An actual opening in a load-bearing bay. Both sides are finished."""
    assert height>sill+h+.08 and width>w+.12
    for sign in (-1,1):
        p.box(stone,(width+w)*.25*sign,0,-.049,(width-w)*.5,depth,height+.05,offset=True)
    p.box(stone,0,0,-.046,w,depth,sill+.047,c=.93)
    p.box(stone,0,0,sill+h,w,depth,height-sill-h+.001,offset=True)
    q.box('Collision',0,0,-.053,width,depth,height+.056)
    p.box('PalatineVein',0,0,sill-.145,w+.34,depth+.257,.148,.019,c=.889)
    p.box('PalatineBlock',0,0,sill+h-.008,w+.30,depth+.141,.182,.014,c=.841)
    for sign in (-1,1):
        p.box('PalatineVein',sign*(w*.5+.056),0,sill,.141,depth+.095,h,.011,c=.819)
    if openwork:
        grille(p,0,0,sill,w-.086,h)
    else:
        p.box('Glass',0,0,sill,w,.094,h,c=.543)
    for a in (0,180):
        t=p.sub(a=a)
        t.arch('ArchBrick',0,depth*.5+.041,sill+h+.219,w*.5+.123,.108,.151,rise=.294,n=10)
        t.arch('PalatineVein',0,depth*.5+.066,sill+h+.216,w*.5+.106,.145,.041,rise=.273,n=10)


def roof(p,q,x,y,w,d,h,mat='RussetTiles',pitch=.41,over=.446):
    a=90 if w<d else 0
    if a:w,d=d,w
    t,b=p.sub(x,y,0,a),q.sub(x,y,0,a)
    hipped_roof(t,w,d,h,over,pitch,.433,mat,0,proxy=b)
    for sign in (-1,1):
        t.box('Cedar',0,sign*d*.5,h-.162,w+.3,.191,.164,.01,c=.747,grain=1)
        n=max(2,round(w/.828))
        for i in range(n):
            t.box('Wood',w*((i+.5)/n-.5),sign*(d*.5+over*.37),h-.155,.118,over*1.17,.143,c=.77)


def bench(p,q,x,y,yaw=0,w=1.96):
    t=p.sub(x,y,0,yaw)
    t.slab('Cedar',0,0,.516,w,.442,.093,.012,grain=1,c=.882)
    for s in (-1,1):
        t.box('Wood',s*w*.361,0,0,.113,.373,.462,.011,c=.72)
        t.box('Cedar',s*w*.361,0,.11,.178,.464,.087,.008)
    t.box('PalaceOak',0,0,.236,w*.817,.071,.081)
    q.sub(x,y,0,yaw).box('Collision',0,0,0,w,.446,.51)


def cistern(p,q,x,y,r=1.39):
    t=p.sub(x,y)
    t.drum('PalatineBlock',0,0,-.043,r+.148,.223,16,b=.021)
    t.drum('Verde',0,0,.13,r,.302,16)
    t.drum('GroveRainPool',0,0,.405,r-.064,.031,32)
    t.ring('PalatineVein',0,0,.454,r-.035,.083,n=32)
    t.lathe('PalatineVein',0,0,.431,[(0,.268),(.121,.346),(.199,.15),(.59,.099),
                    (.685,.152),(.824,.484),(.962,.571),(1.,.535)],16)
    t.drum('GroveRainPool',0,0,1.402,.488,.042,24)
    t.round('Bronze',0,0,1.473,.065,.101)
    for i in range(6):
        b=t.sub(a=i*60)
        pts=[(.513+j*.038,0,1.399-.0097*j*j) for j in range(11)]
        for a,c in zip(pts,pts[1:]):
            b.rod('GroveRainPool',a,c,.012,n=5)
    q.drum('Collision',x,y,-.079,r+.117,.603,16)
