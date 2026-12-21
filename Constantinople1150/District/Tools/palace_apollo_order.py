"""Cut-stone order of the buried Apollo fragment. All lengths in metres.

The columns have no turned bases. Twenty concave flutes travel across six
distinct drums, a narrow neck, annulets, echinus and a square abacus.
"""
from math import cos, sin, pi, tau, sqrt
import stonework as sw
from mason import Frame


FRONT=7.1
NORTH=-7.36
BAYS=(-7.36,-4.52,-1.55,1.55,4.52)
WING=(-1.99,1.04,4.07,FRONT)
ARCH=6.247
COURSES=(.144,1.022,1.938,2.841,3.771,4.637,5.483)
AZURE=(11,61,123,255)
OXIDE=(118,18,11,255)
PALE=(227,205,165,255)


def _radius(z):
    t=(z-COURSES[0])/(COURSES[-1]-COURSES[0])
    return .641-.152*t+.029*sin(pi*t)


def _break(a,phase):
    # A chipped, sloping upper joint for a truncated shaft.
    return .142*cos(a+phase)+.066*sin(3*a-.91)+.033*sin(7*a+phase)+.024*sin(17*a)


def _erosion(rng):
    for _ in range(11):
        z=rng.choice(COURSES[1:])+rng.uniform(-.071,.071)
        yield rng.uniform(0,tau),z,rng.uniform(.12,.44),rng.uniform(.11,.49),rng.uniform(.038,.123)


def _loss(scars,a,z):
    best=0.
    for t,h,w,d,cut in scars:
        if abs(z-h)>d:continue
        dist=abs((a-t+pi)%tau-pi)/w
        best=max(best,cut*(1.-dist*dist-((z-h)/d)**2))
    return best


def _shaft(p,count=6):
    complete=count==6
    scars=tuple(_erosion(p.rng))
    phase=p.rng.uniform(0,tau)
    # Distinct end normals at the arrises keep the sunlit ridges sharp.
    n=20
    du=tau/n
    u0=p.rng.random()
    u,v=sw.matfactors('MarbleCut')
    samples=5
    low=COURSES[0]
    cap=[]
    for order in range(count):
        broken=not complete and order==count-1
        high=COURSES[order+1]
        tone=p.rng.uniform(.82,.964)
        # Inset the lip of each drum, retaining material behind the joint.
        rim=[(0.,.016),(.021,0.),(.51,0.),(.973,.004),(1.,.022)]
        start=u0+order*.183
        for j in range(n):
            def section(k):
                s=k/samples
                q=4.*s*(1.-s)
                a=du*(j+s)
                ca,sa=cos(a),sin(a)
                top=high+(_break(a,phase) if broken else 0.)
                knots=[]
                for h,bevel in rim:
                    z=low+(top-low)*h
                    if order and not h:z+=.005
                    loss=_loss(scars,a,z)
                    fluted=_radius(z)*(1.-.076*q)
                    r=fluted-bevel-loss
                    # The geometric derivative of the hollow, truncated by
                    # the ridge. Use full face normals on larger spalls.
                    dr=-.076*(4.-8.*s)/(du*max(.8,1.-.076*q))
                    dz=(.152-.029*pi*cos(pi*(z-.144)/5.339))/5.339
                    inv=1./sqrt(1.+dr*dr+dz*dz)
                    knots.append(((ca*r,sa*r,z),
                                  ((ca+dr*sa)*inv,(sa-dr*ca)*inv,dz*inv),
                                  (start+a*.596/u,-z/v),loss))
                return knots
            left=section(0)
            for k in range(1,samples+1):
                right=section(k)
                for step in range(4):
                    verts=(left[step],right[step],right[step+1],left[step+1])
                    big=max(a[3] for a in verts)>.023
                    # Use the depth at each vertex rather than changing a
                    # whole quad of stone at a time. A scar can cross a flute.
                    cols=[]
                    for pt,normal,uv,lost in verts:
                        z=pt[2]
                        dirt=max(0.,1.-z/.873)
                        c=tone*(.877 if step in (0,3) else 1.)
                        c*=1.-.32*dirt-.59*min(1.,lost/.104)
                        cols.append((int(255*c),int((239-41*lost)*c),
                                     int((222-97*lost-39*dirt)*c),255))
                    p.face('MarbleCut',[a[0] for a in verts],cols,[a[2] for a in verts],
                           [a[1] for a in verts] if step in (1,2) and not big else None)
                # A very narrow horizontal shoulder closes each drum. The
                # open fracture is triangulated to a recessed inner ring.
                if broken:
                    a=du*(j+(k-1)/samples)
                    b=du*(j+k/samples)
                    outer0,outer1=left[-1][0],right[-1][0]
                    def inner(t):
                        return (.298*cos(t),.298*sin(t),high+.056*cos(t+phase)+.026*sin(4.*t))
                    if k==1:cap.append((outer0,inner(a)))
                    p.face('Battered',[outer0,outer1,inner(b),inner(a)],.956)
                    p.face('StoaFoot',[inner(a),inner(b),(0.,0.,high-.04)],.86)
                else:
                    a,b=left[-1][0],right[-1][0]
                    p.face('StoaFoot',[a,b,(0.,0.,high)],.62)
                if order:
                    a,b=left[0][0],right[0][0]
                    def lip(t):
                        r=_radius(low)*(1.-.076*4.*t*(1.-t))
                        u=du*(j+t)
                        r-=.022+_loss(scars,u,low)
                        return r*cos(u),r*sin(u),low
                    p.face('StoaFoot',[b,a,lip((k-1)/samples),lip(k/samples)],.53)
                left=right
        low=high
    return cap


def _capital(p):
    # Three incised necking lines, a damaged painted collar, and a broad,
    # continuously curving echinus. Thin gold survives in recesses only.
    p.lathe('MarbleCut',0,0,0,[(5.448,.441),(5.487,.487),(5.496,.484),
            (5.506,.474),(5.518,.486),(5.542,.484),(5.549,.472),
            (5.557,.484),(5.573,.48),(5.583,.471),(5.59,.481),
            (5.665,.486),(5.677,.519)],40,c=.91)
    for a,b in ((-16,61),(63,155),(188,229),(252,308)):
        p.lathe('Lime',0,0,0,[(5.596,.479),(5.602,.485),
                (5.65,.489),(5.654,.484)],16,c=OXIDE,
                a=a,span=b-a,caps=False)
    for i in range(3):
        z=5.666+i*.038
        r=.502+i*.024
        p.lathe('StoaCap',0,0,0,[(z,r),(z+.007,r+.019),(z+.026,r+.022),
                (z+.038,r+.012)],36,c=.91)
    p.lathe('MarbleCut',0,0,0,[(5.772,.557),(5.803,.612),(5.858,.690),
            (5.905,.742),(5.945,.771),(5.993,.792),(6.013,.785)],
            40,c=PALE)
    for a,b in ((5,82),(107,149),(210,319)):
        p.lathe('Gilt',0,0,0,[(5.744,.553),(5.75,.573),(5.761,.575),(5.766,.568)],13,
                c=.66,a=a,span=b-a,caps=False)
    p.box('StoaCap',0,0,6.002,1.688,1.688,ARCH-6.,.031,c=.979,chip=1.33,offset=True)


def _piece(suffix,count):
    p=Frame(sw.Piece('FH_Apollo'+suffix))
    _shaft(p,count)
    if count==6:_capital(p)
    p.mesh.save(False)
    return p.mesh.name


def _stylobate(p,q,x,y):
    f=p.sub(x,y)
    f.slab('Battered',0,0,.147,1.576,1.576,.206,.032,c=.972,chip=1.194,offset=True)
    q.slab('Collision',x,y,.144,1.546,1.546,.196)


def _fracture(q,count,cap):
    # Keep the same shattered edge as the visible top of the stump.
    base=COURSES[0]-.004
    joint=COURSES[count]-.279
    r=_radius(joint)
    q.drum('Collision',0,0,base,_radius(base),joint-base,len(cap),top=r)
    for i,(outer0,inner0) in enumerate(cap):
        outer1,inner1=cap[(i+1)%len(cap)]
        a,b=tau*i/len(cap),tau*(i+1)/len(cap)
        q.face('Collision',[(r*cos(a),r*sin(a),joint),(r*cos(b),r*sin(b),joint),
                           outer1,outer0])
        q.face('Collision',[outer0,outer1,inner1,inner0])
        q.face('Collision',[inner0,inner1,(0.,0.,COURSES[count]-.04)])


def _proxy(q,x,y):
    # Slight taper on each collision shape follows the entasis closely.
    for first,last in ((0,3),(3,6)):
        a,b=COURSES[first],COURSES[last]
        q.drum('Collision',x,y,a-.004,_radius(a),b-a+.009,20,top=_radius(b))
    q.drum('Collision',x,y,5.455,.484,.605,16,top=.8)
    q.box('Collision',x,y,6.001,1.665,1.665,.245)


def order(p,q):
    shafts=[_piece('FlutesA',6),_piece('FlutesB',6)]
    for i,(x,y) in enumerate([(FRONT,y) for y in BAYS]+[(x,NORTH) for x in WING[:-1]]):
        _stylobate(p,q,x,y)
        p.instance(shafts[i%2],x,y,a=[0,90,180,270,90,0,180,270][i])
        _proxy(q,x,y)
    # The south flank has fallen away. The surviving drums are integral
    # to the order and leave the view from the upper crossing open.
    for x,y,count in ((FRONT,7.36,3),(WING[2],7.36,1),(WING[0]-3.03,NORTH,2)):
        _stylobate(p,q,x,y)
        cap=_shaft(p.sub(x,y),count)
        _fracture(q.sub(x,y),count,cap)
