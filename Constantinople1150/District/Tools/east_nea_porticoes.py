"""An open court, two garden walks, and an accessible upper sea gallery."""
from math import pi,cos,sin
from mason import Frame
import stonework as sw
from palace_mason import flight
from east_nea_order import LEVEL,shaft,band
from east_nea_images import icon

START=-25.5
END=19.5
INNER=9.82
OUTER=13.21
HEIGHT=2.939
FIRST=-12.211
LAST=-2.767
STAIR=12.018
STAIR_WIDTH=1.539


def _arch(f,c,span):
    half=span*.5
    r=half-.174
    rise=min(r*.849,1.281)
    for s in (-1,1):
        f.box('PalatineBlock',s*(r+.087),0,HEIGHT-.007,.174,.459,4.353-HEIGHT,c=.895)
        c.box('Collision',s*(r+.087),0,HEIGHT,.174,.457,4.357-HEIGHT)
    f.spandrel('PalatineBond',0,0,HEIGHT,r,.461,4.356,n=12,c=.85,rise=rise)
    c.spandrel('Collision',0,0,HEIGHT,r,.46,4.354,n=9,rise=rise)
    for s,m in ((1,'PalatineVein'),(-1,'OldBrick')):
        f.arch(m,0,s*.222,HEIGHT,r,.134,.122,n=14,c=.888,rise=rise)
        f.arch('Limestone',0,s*.241,HEIGHT,r+.119,.124,.043,n=13,c=.84,rise=rise+.119)


def _bay():
    p=Frame(sw.Piece('FH_EastNeaBay'))
    q=Frame(sw.Piece('FH_EastNeaBayBody','Proxy'))
    _arch(p,q,3.)
    p.mesh.save(False)
    q.mesh.save(False)


def _curve(f):
    a,b=-.5*(OUTER-INNER),.5*(OUTER-INNER)
    return [(b*cos(pi*j/14),3.979+.394*sin(pi*j/14)) for j in range(15)]


def _ridge(p,q,span,half):
    """Tiled saddles on low masonry gables. Pan courses follow the fall."""
    end=span*.5
    soffit,eave,peak=4.534,4.597,5.043
    core=[(-half,soffit),(half,soffit),(half,eave),(0.,peak),(-half,eave)]
    t=p.sub(a=90)
    t.profile('OldBrick',core,0.,span,c=.716)
    q.sub(a=90).profile('Collision',core,0.,span)
    for side in (-1,1):
        y=side*half
        points=[(-end,0.,peak+.012),(end,0.,peak+.012),
                (end,y,eave+.012),(-end,y,eave+.012)]
        u,v=span/4.2,(half**2+(eave-peak)**2)**.5/4.2
        uv=[(0,0),(u,0),(u,v),(0,v)]
        p.face('WeatheredPans',points[::side],.818,uv[::side])
        p.box('Lead',0,y,4.463,span+.107,.154,.157,.022,c=.653)
        p.box('PalatineVein',0,y*.987,4.424,span+.09,.18,.071,.009,c=.863)
        for x in (-end,end):
            p.rod('RussetTiles',(x,0,peak),(x,y,eave),.079,n=8,c=.802)
        # Discrete mouths belong to a continuous lead gutter.
        count=max(2,round(span/6.))
        for i in range(count):
            x=-end+span*(i+.5)/count
            p.rod('GreenCopper',(x,y,4.523),(x,y+side*.249,4.463),
                  .068,n=8,c=.746,end=.759)
    count=round(span/.688)
    for i in range(count):
        a,b=-end+i*span/count,-end+(i+1)*span/count
        p.rod('RussetTiles',(a-.021,0,peak+.041),(b+.017,0,peak+.041),
              .104,n=8,c=p.rng.uniform(.73,.892),end=.867)


def _lamp(p,x,y,lit=False):
    # A chain and three supports hold a small bronze oil dish. Only a
    # few lamps along the route are burning.
    f=p.sub(x,y,2.967)
    f.rod('UmberBronze',(0,0,.492),(0,0,1.471),.017,n=6)
    f.lathe('Bronze',0,0,0,[(0,.043),(.061,.071),(.121,.207),(.173,.218),
            (.191,.198),(.159,.181),(.082,.039)],16,c=.88)
    f.ring('Gilt',0,0,.119,.204,.012,16,5,c=.849)
    for a in (0,120,240):
        g=f.sub(a=a)
        g.rod('Bronze',(0.,0.,.543),(.202,0.,.16),.012,n=5)
    if lit:
        f.drum('OilInAmber',0,0,.134,.146,.041,13)
        f.lathe('CourtWick',0,0,.173,[(0,.017),(.038,.031),(.107,.009),(.145,.002)],7)
        sw.lamp(f.pt(0,0,.314),'Oil',108.,423.,2350)


def _gallery(p,q,north=False,high=False):
    stations=[START+3*i for i in range(16)]
    for y in (INNER,OUTER):
        for i,x in enumerate(stations):
            here=START+END-x if north else x
            middle=here-1.5 if north else here+1.5
            if y==INNER and -13.49<here<10.45:continue
            shaft(p,q,x,y,HEIGHT,angle=(i%4)*90)
            if north and y==OUTER:
                icon(p,x,y-.271,3.753,.369,180,elder=i%2==0)
            if i==15 or (y==INNER and -13.49<middle<10.45):continue
            p.instance('FH_EastNeaBay',x+1.5,y)
            q.instance('FH_EastNeaBayBody',x+1.5,y)
        if high:
            intervals=[(START,END)] if y==OUTER else [(START,-13.161),(9.544,END)]
            for a,b in intervals:_guard(p,q,a,b,y)
    for x in (START,END):
        f=p.sub(x,(INNER+OUTER)*.5,0,90)
        c=q.sub(x,(INNER+OUTER)*.5,0,90)
        _arch(f,c,OUTER-INNER)
        if high:_guard(f,c,-(OUTER-INNER)*.5,(OUTER-INNER)*.5,0.)
    # The upper floor has a real stairwell. A visitor can walk the lower
    # gallery past it, on the church side.
    low,peak=INNER-.321,OUTER+.318
    west,east=START-.319,END+.313
    slot=not high and not north
    ranges=[(west,east)] if not slot else [(west,FIRST),(LAST,east)]
    for a,b in ranges:
        _slab(p,q,a,b,low,peak,high or north)
        f=p.sub((a+b)*.5,(INNER+OUTER)*.5,0,90)
        section=_curve(f)+[(.5*(INNER-OUTER),4.429),(.5*(OUTER-INNER),4.429)]
        f.profile('PalatineVein',section,0,b-a-.082,c=.781)
    if slot:
        _slab(p,q,FIRST,LAST,low,11.149)
        _slab(p,q,FIRST,LAST,12.884,peak)
    for y in (low,peak):
        p.box('PalatineVein',(west+east)*.5,y,4.247,east-west-.039,
              .135,.166,.011,c=.886,offset=True)
    mid=(low+peak)*.5
    for x in (-21.,-15.,-6.,3.,15.):
        if slot and FIRST-.5<x<LAST+.5:continue
        _lamp(p,x,mid,(north and x==3.) or (high and x==15.))
    if high or north:
        axis=(west+east)*.5
        _ridge(p.sub(axis,mid),q.sub(axis,mid),east-west+.169,(peak-low+.187)*.5)
    else:
        band(p,0.,low-.014,4.263,38.832)
        band(p.sub(a=180),3.,-peak-.014,4.263,44.871)


def _guard(p,q,a,b,y):
    x,w=(a+b)*.5,b-a
    p.box('PalatineVein',x,y,-.018,w,.296,.211,.016,c=.854)
    p.box('Cipollino',x,y,.177,w,.209,.694,.012,c=.891,offset=True)
    p.box('PalatineVein',x,y,.843,w,.332,.155,.02,c=.922,chip=.417)
    q.box('Collision',x,y,-.016,w,.298,1.069)


def _slab(p,q,a,b,left,right,roof=False):
    x,y=(a+b)*.5,(left+right)*.5
    z=4.559 if roof else LEVEL
    p.slab('PalatineVein' if roof else 'PalatineBlock',x,y,z,b-a,right-left,z-4.323,c=.839)
    q.slab('Collision',x,y,z,b-a,right-left,z-4.303)


def _stair(p,q):
    flight(p,q,FIRST,STAIR,0,-90,STAIR_WIDTH,LAST-FIRST,LEVEL,27,'PalatineVein',rails=True)
    f,c=p.sub(z=LEVEL),q.sub(z=LEVEL)
    _guard(f,c,FIRST,LAST-.012,11.038)
    _guard(f,c,FIRST,LAST-.021,12.972)
    _guard(f.sub(FIRST-.13,STAIR,0,90),c.sub(FIRST-.13,STAIR,0,90),-.983,.995,0.)


def _west(p,q):
    # Broad central arrival between two narrower pairs of arches.
    joints=(-INNER,-6.53,-3.221,3.221,6.53,INNER)
    for x in (START,START+3.):
        for y in joints[1:-1]:shaft(p,q,x,y,HEIGHT)
        for a,b in zip(joints,joints[1:]):
            f=p.sub(x,(a+b)*.5,0,90)
            c=q.sub(x,(a+b)*.5,0,90)
            _arch(f,c,b-a)
    _slab(p,q,START-.319,START+3.316,-INNER+.321,INNER-.321,True)
    _ridge(p.sub(START+1.5,a=90.),q.sub(START+1.5,a=90.),19.085,1.886)
    _lamp(p,START+1.5,0.,True)


def porticoes(p,q):
    _bay()
    _gallery(p.sub(a=180,x=START+END),q.sub(a=180,x=START+END),north=True)
    _gallery(p,q)
    _gallery(p.sub(z=LEVEL),q.sub(z=LEVEL),high=True)
    _stair(p,q)
    _west(p,q)
