"""The stepped roofs and windowed drums of the Mangana church.

The coving follows the circle on a square. The line of the upper building,
its dimensions in Z and all details above the support plan are conjectural.
"""
from math import cos, degrees, pi, sin, sqrt, tan, tau
from mason import unit
from monastery_craft import BRICK, STONE, WALL, hoop, star
from george_mosaic import COBALT, STARS as GOLD
from monastery_site import at, frame

LEAD='Lead'
GILT='Gilt'


def architrave(p,x,y,z,r,t,depth,m=STONE,segments=18):
    """Dressed alternating voussoirs with a second narrow settling course."""
    p.arch(m,x,y,z,r,depth,t,.93,n=segments)
    p.arch(BRICK,x,y+.013,z,r+t+.012,depth+.034,.057,.82,n=segments)
    for k in range(11):
        p.arch(m if k%3==2 else BRICK,x,y+.009,z,r+.009,depth+.037,
               t*.89,.85+.05*(k%3),2,k*180/11+.37,180/11-.74)


def grille(p,g,w,h,high=True):
    """An actual arched reveal with clear gaps between small glass roundels.

    The glass belongs to a separate, non-shadowing piece. Horizontal iron
    rails anchor the smaller vertical members to the jamb on either side.
    """
    r=.5*w
    n=3 if w>=.84 else 2
    lines=max(3,round(h/(w*.48)))
    thick=.023 if high else .019
    p.rod('Iron',(-r,0,.016),(r,0,.016),thick)
    for j in range(1,lines+1):
        z=j*h/lines
        p.rod('Bronze' if j in (lines,lines//2) else 'Iron',(-r,0,z),(r,0,z),thick*.81, n=6)
    for i in range(n):
        dx=w/n
        x0=-r+i*dx
        x1=x0+dx
        if i:
            p.rod('Iron',(x0,0,0),(x0,0,h+sqrt(max(0,r*r-x0*x0))),thick,n=6)
        for j in range(lines):
            z0=h*j/lines
            z1=h*(j+1)/lines
            val=.66+.065*((j*5+i*2)%6)
            plate=[(x0,0,z0),(x0,0,z1),(x1,0,z1),(x1,0,z0)]
            g.face('HighGlass',plate,val)
            g.face('HighGlass',plate[::-1],val)
            if j%3==1 or i==(n-1)//2:
                hoop(p,'Bronze',(x0+x1)*.5,0,(z0+z1)*.5,.46*min(dx,z1-z0),.008,n=10,minor=4)
    for i in range(16):
        a,b=pi*i/16,pi*(i+1)/16
        pts=[(0,0,h),(r*cos(a),0,h+r*sin(a)),(r*cos(b),0,h+r*sin(b))]
        g.face('HighGlass',pts,.82)
        g.face('HighGlass',pts[::-1],.82)
        if i in (4,8,12):
            p.rod('Bronze',pts[0],pts[1],thick*.63,n=6)


def light(p,g,w,h,d,top,outer=BRICK,high=True,trim=True):
    """Cut a glazed light from sill to top. Positive Y is outside."""
    r=w*.5
    p.spandrel(outer,0,0,h,r,d,top,20,c=.94)
    grille(p,g,w,h,high)
    if trim:
        for s in (-1,1):
            t=p.sub(0,s*d*.5,0,0 if s==1 else 180)
            t.slab(STONE,0,.028,.02,w+.28,.21,.12,.016,c=.91)
            if s==1:
                architrave(t,0,.029,h,r,.121,.11,segments=14)
            else:
                t.arch(STONE,0,.019,h,r,.117,.127,n=15)
            for k in (-1,1):
                t.box(STONE,k*(r+.051),.013,0,.102,.087,h,.009,c=.89)


def roof_coving(f,r,spring,steps=32,rows=10,finish=GOLD):
    """Spherical pendentives on four half-circle arches.

    r is half the clear side. The intersection with the plane X = r is
    a semicircle. At spring+r the top boundary is the inscribed circle.
    """
    def pos(a,t):
        l=r/max(abs(cos(a)),abs(sin(a)))
        d=r+(l-r)*(1.-(1.-t)**2)
        h=sqrt(max(0.,2*r*r-d*d))
        return d*cos(a),d*sin(a),spring+h
    def normal(p):
        return unit((-p[0],-p[1],spring-p[2]))
    for i in range(steps):
        a=tau*i/steps
        b=tau*(i+1)/steps
        for j in range(rows):
            lo,hi=j/rows,(j+1)/rows
            pts=[pos(a,lo),pos(b,lo),pos(b,hi),pos(a,hi)]
            if i%(steps//4)==0:
                pts.pop(3)
            elif (i+1)%(steps//4)==0:
                pts.pop(2)
            f.face(finish,pts,.96,[(x/1.66,y/1.66) for x,y,z in pts],[normal(p) for p in pts])


def cap(p,r,z,h,m,inward=False,steps=64,rows=14,c=.96,span=tau,band=0):
    """Oblate half ellipsoid with independent inner and outer shells."""
    def vertex(theta,a):
        return r*cos(theta)*cos(a),r*cos(theta)*sin(a),z+h*sin(theta)
    def normal(theta,a):
        s=-1 if inward else 1
        return unit((s*h*cos(theta)*cos(a),s*h*cos(theta)*sin(a),s*r*sin(theta)))
    vscale=1.65 if inward else 1.
    for j in range(rows):
        l=j*.5*pi/rows
        u=(j+1)*.5*pi/rows
        for i in range(steps):
            a,b=span*i/steps,span*(i+1)/steps
            uv=[(l,a),(l,b),(u,b),(u,a)]
            if j==rows-1:
                uv.pop()
            if inward:
                uv.reverse()
            pts=[vertex(t,a) for t,a in uv]
            # Equidistant from the crown, so the crown mosaic is continuous.
            scale=r/vscale
            if j<band:
                # One panel per upper light, or one per facet of the main apse.
                tile=[(.5+(16 if span==tau else 18)*a/tau,2.*t*rows/(band*pi)) for t,a in uv]
                finish=COBALT
            else:
                tile=[(.5+cos(a)*scale*(pi*.5-t),.5+sin(a)*scale*(pi*.5-t)) for t,a in uv]
                finish=m
            p.face(finish,pts,c,tile,[normal(t,a) for t,a in uv])


def main_cross(p,q,z):
    # A flared cross and a low gilt hollow ball on a bronze shank.
    p.lathe('Bronze',0,0,z,[(0,.31),(.13,.26),(.18,.15),(.41,.08)],24)
    p.round(GILT,0,0,z+.26,.178,n=18)
    p.ring('Bronze',0,0,z+.438,.182,.008)
    p.sub(0,0,z+.47).profile(GILT,[(-.089,0),(.089,0),(.054,.69),(.484,.657),(.484,.878),(.053,.828),
                        (.10,1.24),(-.10,1.24),(-.053,.828),(-.484,.878),(-.484,.657),(-.054,.69)],0,.086)
    for a in (0,180):
        f=p.sub(0,0,z+.47,a)
        hoop(f,'Bronze',0,.05,.757,.156,.021,n=28)
        f.round(GILT,0,.051,.717,.052,n=12)
    q.box('Collision',0,0,z,.24,.24,1.70)


def crown(f,q,r,z,h,n,main):
    """Lead sheets with standing seams, a drip edge and ridge cap."""
    outer=r+.51 if main else r+.435
    roof=z+.133
    height=h+.235
    cap(f,r,z,h,GOLD,True,n*4,17 if main else 11,band=4 if main else 0)
    cap(f,outer,roof,height,LEAD,False,n*4,19 if main else 12)
    cap(q,outer,roof,height,'Collision',False,n*2,7)
    f.lathe(LEAD,0,0,z,[(-.08,r-.08),(-.061,outer+.08),(.028,outer+.14),
                         (.130,outer+.14),(.138,outer-.09)],n*4,c=.9,caps=False,smooth=False)
    # A continuous shadowed throat closes the joint behind the drip.
    f.lathe(BRICK,0,0,z,[(-.19,r-.035),(.035,r-.035),(.075,r+.18),
                            (-.23,r+.23),(-.19,r-.035)][::-1],n*4,c=.86,caps=False)
    for k in range(n*2):
        t=tau*k/(n*2)
        g=f.sub(a=degrees(t))
        end=None
        for j in range(19 if main else 13):
            v=.5*pi*j/(19 if main else 13)
            atp=((outer+.018)*cos(v),0,roof+(height+.015)*sin(v))
            if j:
                g.rod('LeadStone',end,atp,.028 if main else .022,c=.86,n=5)
            end=atp
    for v in ((.25,.49,.74,.98,1.24) if main else (.33,.69,1.13)):
        f.ring('LeadStone',0,0,roof+height*sin(v),outer*cos(v),.012,n=n*4,sides=4,c=.88)
    top=roof+height
    f.lathe(LEAD,0,0,top,[(-.06,.619 if main else .453),(.06,.28),(.095,.17)],n*2)
    if main:
        main_cross(f,q,top+.045)
    else:
        f.lathe('Bronze',0,0,top,[(.045,.19),(.132,.118),(.21,.069),(.26,.055)],15)
        f.round(GILT,0,0,top+.20,.111,n=13)


def drum_piece(major):
    """One interpolated facet with splayed returns, inset arch and glazing."""
    label='High' if major else 'Small'
    p=frame('Drum'+label)
    g=frame('DrumLight'+label,cast=False,df=False)
    r,n,rise,opening=(5.,16,4.75,1.07) if major else (2.32,10,2.37,.645)
    d=.46 if major else .355
    a=pi/n
    inner=r-.018
    outer=r+d
    # Non-overlapping tapered abutments. The end cuts meet along radii.
    x0,x1=inner*tan(a),outer*tan(a)
    h1=.78 if major else .378
    h2=rise-(.57 if major else .393)
    top=h2-opening*.5-.112
    r0=.5*opening
    for s in (-1,1):
        t=p.sub(a=0.)
        t.floorpoly(BRICK,[(s*r0,inner),(s*x0,inner),(s*x1,outer),(s*r0,outer)],rise,rise,.96)
    p.box(BRICK,0,(inner+outer)/2,0,opening,outer-inner,h1,c=.88)
    light(p.sub(0,(inner+outer)*.5,h1),g.sub(0,(inner+outer)*.5,h1),
          opening,top-h1,outer-inner,rise-h1,high=major)
    # The engaged shafts and the arch above the recessed opening share
    # a binder. Pilasters are on the corner rays, not in front of a light.
    column=p.sub(0,0,0,-degrees(a))
    c=outer/cos(a)
    column.box(WALL,0,c+.021,.08,.333 if major else .242,.20,rise-.31,.021)
    column.drum(STONE,0,c+.14,h1-.068,.106 if major else .084,top-h1+.181,12,c=.84)
    for b in (h1-.087,top-.056):
        column.box(STONE,0,c+.136,b,.36 if major else .24,.294,.165,.014,c=.86)
    p.arch(WALL,0,outer+.045,top,r0+.25,.23,.113,n=18)
    for b,h,material in ((.13,.108,STONE),(h1-.169,.061,STONE),(rise-.29,.078,STONE),(rise-.117,.12,LEAD)):
        y=outer+.113
        p.box(material,0,y-.066,b,y*tan(a)*2+.02,.21,h,c=.91)
    for j in range(7 if major else 5):
        dx=(j-(3 if major else 2))*(outer*tan(a)*2/(7 if major else 5))
        p.sub(dx,outer+.115,rise-.203,45).box(BRICK,0,0,0,.13,.13,.114)
    if major:
        column.box(STONE,0,c+.079,top+.465,.207,.138,.54,.012)
        column.box(STONE,0,c+.079,top+.693,.45,.147,.098,.012)
        star(p,0,outer+.126,h1-.395,.177)
    p.mesh.save(False)
    g.mesh.save(False)


def drum(f,q,spring,major=True,instances=((0.,0.),)):
    """The top of each pendentive is tangent to the window ring."""
    label='High' if major else 'Small'
    n,r,bay,h,cap_h=(16,5.,5.,4.75,4.16) if major else (10,2.32,2.65,2.37,1.86)
    d=.46 if major else .355
    # Separate vaulted support, cornice bearing and drum.
    roof_coving(f,bay,spring,48 if major else 24,12 if major else 7)
    z=spring+bay
    sill=z+.23
    corner=(r+d)/cos(pi/n)
    f.lathe(STONE,0,0,z,[(-.178,r+.117),(-.124,r-.084),(-.062,r-.148),
                           (.054,r-.14),(.089,r-.022),(.146,r-.022),
                           (.212,r-.101),(.285,r-.076),(.302,corner+.107),
                           (-.148,corner+.107),(-.178,r+.117)][::-1],n*4,caps=False)
    for level,radius,t in ((.045,r-.145,.023),(.15,r-.03,.019),(.212,r-.101,.019)):
        f.ring(GILT,0,0,z+level,radius,t,n=n*4,sides=5)
    for i in range(n):
        for stem in ('Drum','DrumLight'):
            for x,y in instances:
                at(f,'FH_George'+stem+label,x,y,sill,360.*i/n)
    # A contact annulus closes the little gaps between a polygon and circle.
    f.lathe(STONE,0,0,sill+h,[(-.093,r-.047),(-.065,r-.119),(.046,r-.092),
                              (.068,corner+.173),(-.146,corner+.173),
                              (-.183,corner+.021),(-.093,r-.047)][::-1],n*4,caps=False)
    # Cylinder shell for climbing and camera clearance. Never cap the shaft.
    q.lathe('Collision',0,0,z,[(-.1,r),(h+.32,r),(h+.32,corner),(-.1,corner),(-.1,r)][::-1],
            n*2,caps=False,smooth=False)
    crown(f,q,r,sill+h+.098,cap_h,n,major)


def square_terrace(p,q,x,y,width,z,r,depth=.29):
    """Lead and mortar shoulder supporting the free-standing drum."""
    f=p.sub(x,y,z)
    b=q.sub(x,y,z)
    for k in range(4):
        lf,lb=f.sub(a=k*90),b.sub(a=k*90)
        inner=13
        for j in range(inner):
            a,beta=pi*.25+j*.5*pi/inner,pi*.25+(j+1)*.5*pi/inner
            pts=[(r*cos(a),r*sin(a)),(r*cos(beta),r*sin(beta)),
                 (width*.5/tan(beta),width*.5),(width*.5/tan(a),width*.5)]
            lf.floorpoly(LEAD,pts,.0,depth,c=.93)
            lb.face('Collision',[(x,y,0.)for x,y in pts[::-1]])
        lf.box(LEAD,0,width*.5,-.17,width+.145,.18,.185,.027,c=.9)
        for j in range(9):
            dx=width*(j-4)/9
            a0=sqrt(max(0.,r*r-dx*dx))
            y0=max(a0,abs(dx))
            if y0<width*.5-.10:
                lf.rod('LeadStone',(dx,y0,.015),(dx,width*.5,.015),.014,n=5)
