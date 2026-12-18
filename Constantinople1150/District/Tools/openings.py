"""Openings in the timber and masonry shop shells. Sizes are in metres.
Frames face +Y. The carcase and the visible workshop lining share cuts.
Keep this module independent of the outdoor decoration and shop stock.
"""
from mason import *
from finishes import clone

def back_window(i,w):
    # Avoid the back panels carrying the silversmith's samples and the side
    # posts of the cupboards. The outer frame faces away from the shop.
    x={1:3.681,4:3.249,6:2.587,9:2.549,10:3.081,12:3.523}.get(i,.296*w)
    return -x,1.432,.944,.866

def upper_bays(i,w,level):
    for j in range(3):
        if level==0 and j==1 and i in (6,10):continue
        if j==1 and (i%3==1 or w<9.753):continue
        yield (j-1)*w*.282,4.46+2.96*level,1.129,1.287,j

def gallery_door(q,i):
    # q is the outside face of a cut 1.16 m wide by 2.054 high.
    # Both half leaves fold inward, clear of the narrow projecting platform.
    for s in (-1,1):
        t=q.sub(s*.579,0.)
        t.box('Cedar',0,-.136,-.048,.113,.487,2.164,.011,c=.872,grain=3)
        t.box('Wood',s*.054,.098,.003,.064,.068,2.044,.006,c=.716,grain=3)
        opening=(103 if s<0 else (31 if i in (5,6) else 75))
        panel=t.sub(-s*.027,-.331,.018,s*opening)
        for j in range(4):
            panel.box('OldDoor' if i%2 else 'Shutter',-s*(.066+j*.13),0.,0.,.127,.057,1.985,.005,
                      c=.866,grain=3,offset=(.193*j,.401*s))
        for a in (.14,.907,1.785):
            panel.box('Wood',-.26*s,-.037,a,.517,.046,.088,.006,c=.726,grain=1)
            panel.box('Iron',-.195*s,.031,a+.014,.376,.012,.046,.003,c=.791)
            for j in range(3):
                x=-s*(.05+j*.139)
                panel.rod('Bronze',(x,.034,a+.037),(x,.048,a+.037),.011,.841,n=7)
            t.drum('Iron',0.,-.348,a,.017,.189,8,c=.761)
        for at in (.14,1.878):
            t.box('Cedar',s*.088,.058,at,.133,.18,.133,.009,c=.751,grain=1)
    q.box('Bedrock',0,-.115,-.076,1.421,.573,.092,.011,c=.806)
    q.box('Pine',0,-.094,2.026,1.677,.557,.155,.013,c=.792,grain=1)
    q.box('Wood',0,.143,2.181,1.772,.135,.067,.009,c=.721,grain=1)
    if i%2==0:veil(q.sub(z=.043),1.101,1.998,2,-.728,.664,True,True)

def wall_course(f,m,w,base,height,depth,openings,c,offset=0.):
    # A continuous plaster coat. Share the edge positions and material
    # coordinates across each pier. Leave the inner returns visible.
    end=base+height;left=-.5*w
    def block(a,b,z,top):
        if b-a<1.e-5 or top-z<1.e-5:return
        f.box(m,(a+b)*.5,offset-depth*.5,z,b-a,depth,top-z,c=c)
    for x,z,width,h in sorted(openings):
        a=x-width*.5;b=x+width*.5
        if a<left-.00001 or b>w*.5 or z<base or z+h>end:raise ValueError((f.mesh.name,m,'invalid opening',a,b,z,z+h,left,end))
        block(left,a,base,end)
        block(a,b,base,z);block(a,b,z+h,end)
        left=b
    block(left,.5*w,base,end)

def back_wall(wall,w,d,m,i):
    f=wall.sub(0,-d,0,180.)
    openings=[] if i%3==2 else [back_window(i,w)]
    wall_course(f,m,w-.13,-.55,4.24,.432,openings,.83,.001)
    wall_course(f,'Lime',w-.607,.42,3.19,.052,openings,.67,-.406)
    if openings:
        x,z,b,h=openings[0]
        a=f.sub(x,0,z)
        for sign in (-1,1):
            a.box('Pine',sign*(.5*b-.011),-.222,-.046,.061,.497,h+.092,.006,c=.672,grain=3)
            a.box('Wood',sign*(.5*b+.019),-.479,-.048,.098,.074,h+.095,.009,c=.674,grain=3)
        for at in (-.052,h-.011):
            a.box('Cedar',0,-.232,at,b+.171,.525,.065,.006,c=.774,grain=1)
        a.box('Bedrock',0,-.432,-.101,b+.237,.212,.085,.008,c=.846)
        a.box('Cedar',0,-.478,h+.029,b+.258,.118,.108,.009,c=.717,grain=1)

def lampshades():
    # The original textured linen scan supplies the weave and the relief.
    # Each fold modulates both colour and the small amount of transmitted light.
    for j,v in enumerate([[.029,.019,.012],[.112,.068,.033],[.33,.174,.063]]):
        clone('Shade'+str(j),'Linen',[.367,.259,.17],glow=v,litWeave=True)
    clone('LampWall','Lime',[.424,.273,.156],glow=[.19,.085,.031],litWeave=True)
    clone('RedCord','Linen',0x9c5545)
    clone('DullGold','Linen',0xb99358)

def veil(q,w,h,style,plane=.071,strength=.74,drawn=False,through=False):
    # Small pleats cast real shadows behind the lattice. A pulled corner
    # or a parted pair of curtains leaves the deep space visible at an angle.
    rng=random.Random(seedfor(f'{style}:{round(q.x,1)}:{round(q.z,1)}:{q.mesh.name}'))
    phase=rng.uniform(0.,tau);pattern=style%3
    tint='Shade'+str(pattern)
    width=w-.073;top=h+.009
    frac=(.164+.283*rng.random()) if drawn else .001
    mirror=1 if rng.random()>.5 else -1
    n=10 if through else 7
    steps=[0.,.12,.441,.769,.826,.852,.924,.94,1.] if through else [0.,.28,.622,.907,.941,1.]
    for side in [-1,1]:
        if through and drawn and side==mirror and style%4==3:continue
        obscurity=1. if side==mirror else .62
        def pt(i,t):
            a=i/n
            retreat=frac*obscurity*(.25+.71*sin(t*pi*.83)**2+.043*sin(t*8))*2.
            x=side*width*(.49*(1.-a)+.019+a*retreat*.48)
            x+=side*.014*t*t*sin(phase+a*3.325)
            u=phase+side*13.736*a+.641*t
            y=plane+.019*sin(u)+.006*cos(u*1.62)+.008*sin(t*4+a)
            z=top-(h+.009)*t+.012*sin(a*6+phase)*t+.013*sin(a*11)*t*t
            intensity=(.429+.183*sin(u)+.316*sin(t*pi))*(.434+.66*sin(pi*(a*.37+.025)))
            if pattern==2:
                intensity*=.47+1.7*exp(-6.1*((a*.5-.41)**2+(t-.671)**2))
            return (x,y,z),shade(max(.047,min(.982,intensity*strength))),((.5*a*width*side)/.42,t*h/.42)
        for j,(z,v) in enumerate(zip(steps,steps[1:])):
            for i in range(n):
                coords=[(i,z),(i+1,z),(i+1,v),(i,v)]
                if side>0:coords.reverse()
                p,c,u=zip(*(pt(*a) for a in coords))
                m=('RedCord' if style%2 else 'DullGold') if v-z<.041 and (through or style%2) else tint
                q.face(m,p,c,uv=u)
    if through:
        q.rod('Cedar',(-.5*w-.1,plane,h+.027),(.5*w+.1,plane,h+.027),.018,c=.81,n=7)
        for side in (-1,1):
            q.box('Wood',side*(w*.5+.074),plane+.036,h-.042,.069,.149,.119,.009,c=.77)

def shutter_return(q,w,h,style,depth=.321):
    for s in (-1,1):
        q.box('Pine',s*(w*.5-.018),-.133,-.011,.083,depth+.112,h+.036,.009,c=.783,grain=3)
        q.box('Wood',s*(w*.5-.027),.079,-.027,.078,.157,h+.056,.008,c=.81,grain=3)
    for z in (-.028,h-.027):
        q.box('Cedar',0,-.041,z,w+.135,depth+.228,.066,.01,c=.783,grain=1)
    if style%5 in (0,1,4):veil(q,w,h,style,-depth-.036,.972,True,True)

def side_room(p,w,d,front,h,height,colour,i,level,n,arched):
    # Open two leaves of the building so a visitor can see through the
    # upper chamber and its linen. The side walls stay closed between lots.
    q=p.sub(0,front,h);back=p.sub(0,-d,0,180.)
    wide=1.36 if i in (1,3,4,6,10,11) else .931
    H=1.237 if level==0 else 1.434
    upper=[(w*((k+.5)/n-.5)*.921,.742 if level else .608,wide,H) for k in range(n)]
    low=h-.07;high=height+.11
    width=w-.081;D=d+front
    wall_course(q,colour,width,-.07,high,.321,upper,.96)
    lower=[a[:4] for a in upper_bays(i,w,level)]
    if i in (6,10) and level==0:
        lower.append((0,3.865,1.16,2.054))
        gallery_door(back.sub(z=3.865),i)
    wall_course(back,colour,width,low,high,.325,lower,.96)
    mid=p.sub(0,(front-d)*.5,h)
    for s in (-1,1):
        mid.box(colour,s*(width*.5-.165),0,-.07,.33,D-.646,high,c=.96)
    mid.box('Panel',0,0,-.083,width-.51,D-.436,.197,c=.709)
    mid.box('Wood',0,0,height-.109,width-.442,D-.405,.156,c=.684)
    # A line of ceiling timbers, a half partition offset from the central
    # opening and a group of bowls and jugs on each side of the room.
    for j in range(1,7):
        mid.box('Cedar',0,(j/7.-.5)*(D-.422),height-.225,width-.519,.141,.151,.012,c=.741,grain=1)
    S=(-1)**(i+level)
    part=w*(.281 if i%3 else .19)
    mid.box('LampWall' if i%4==0 else 'Ochre',S*(w*.5-.287-part*.5),-.146,.095,part,.133,height-.165,c=.868)
    mid.box('Wood',S*(w*.5-.246-part),-.146,.096,.164,.171,height-.119,.013,c=.713,grain=3)
    for j in (-1,1):
        at=j*(.5*width-.721)
        mid.box('Wood',at,0.,.12,.836,D-.735,.803,.014,c=.766)
        mid.box('Pine',at,0.,.887,.911,D-.658,.096,.007,c=.837)
        for k in [-1,1]:
            mid.instance('Jug' if j>0 else 'Jar',at,k*(D*.5-1.283),.985,i*117.,.84,limit=39.)
    if (i+level)%4==1:
        mid.rod('Iron',(.291,.153,height-.116),(.291,.153,1.964),.009,c=.681,n=6)
        mid.instance('LampDish',.291,.153,1.577,i*97,.876,limit=43.)
        mid.instance('EveningWick',.291,.153,1.577,i*97,.876,limit=39.,style='Wick')
    return upper

def tile(q,edge,top,r=.072,c=.8,sides=7):
    # Half-round terracotta. From the low open mouth to the covered end.
    # Form the thickness of the under-surface and a returned rim. Keep
    # hand-worn edges visible in silhouette, including from below.
    axis=unit(minus(top,edge));side=unit(cross(axis,(0.,0.,1.)));up=cross(side,axis)
    length=dist(edge,top)
    def normal(i):return plus(times(side,cos(i*pi/sides)),times(up,sin(i*pi/sides)))
    def pt(i,t,d):
        return plus(blend(edge,top,t),times(normal(i),r*(1.-t*.14-.193*d)))
    for i in range(sides):
        for d in (0,1):
            pairs=[(i,0),(i,1),(i+1,1),(i+1,0)]
            if d:pairs.reverse()
            q.face('RoofClay',[pt(j,u,d) for j,u in pairs],c*(.589 if d else 1.),
                   uv=[(r*j*pi/(sides*.63),length*u/.72) for j,u in pairs],
                   normal=[times(normal(j),-1. if d else 1.) for j,u in pairs])
        q.face('RoofClay',[pt(i,0,0),pt(i+1,0,0),pt(i+1,0,1),pt(i,0,1)],min(1.,1.153*c),normal=times(axis,-1.))
    for s in [0,sides]:
        pairs=[(0,0),(0,1),(1,1),(1,0)]
        if s:pairs.reverse()
        q.face('RoofClay',[pt(s,t,d) for t,d in pairs],c*.723,normal=times(up,-1.))

def pans(f,width,base,length,drop,count,phase=0.):
    # Flat pans laid with a lap under the half-round covers. Slightly
    # cupped towards their centre, with a fired edge over the lowest batten.
    span=width/count;rows=max(1,round(length/.411))
    for i in range(count):
        x=((i+.5)/count-.5)*width
        for j in range(rows):
            high=length*j/rows
            low=length*(j+1)/rows+.052+.009*sin(i*2.351+j*7.38+phase)
            c=.738+.113*sin(i*3.18+j*1.53+phase)
            def pt(a,b,h=0.):
                u=high if b==0 else low
                return (x+span*.501*a,u,base-drop*u/length+h+.014*abs(a)+b*.012)
            for u,v in ((-1,0),(0,1)):
                f.face('RoofClay',[pt(u,0),pt(v,0),pt(v,1),pt(u,1)],c)
                f.face('RoofClay',[pt(u,1),pt(v,1),pt(v,1,-.023),pt(u,1,-.023)],min(1.,c+.137))
                f.face('RoofClay',[pt(u,1,-.023),pt(v,1,-.023),pt(v,0,-.023),pt(u,0,-.023)],c*.721)
            for s in [-1,1]:
                if i==0 and s<0 or i==count-1 and s>0:
                    edge=[pt(s,0),pt(s,1),pt(s,1,-.023),pt(s,0,-.023)]
                    f.face('RoofClay',edge if s<0 else edge[::-1],c*.853)
