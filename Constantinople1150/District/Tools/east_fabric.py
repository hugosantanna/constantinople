"""Street connections and retaining work in the gardens, in district metres.

A gate is the midpoint and width of a real opening on that edge. Keep
decorative plates off collision, continuous decks under joints, simple
ramps under treads and set the edge guards back by half their thickness.
"""
from math import atan2, ceil, degrees, hypot
from palace_mason import flight, rail, shaft, lantern, floor
from palatine_dress import frieze, dress
from first_hill_garden import overgrown


def keep(p,q,x0,y0,x1,y1,z,openings=(),h=.94):
    """Place a parapet, skipping specified centres and widths on its long axis."""
    assert x0==x1 or y0==y1
    fixed=x0 if x0==x1 else y0
    start,end=sorted((y0,y1) if x0==x1 else (x0,x1))

    def run(a,b):
        if b-a<.45:return
        if x0==x1:rail(p,q,fixed,a,fixed,b,z,h)
        else:rail(p,q,a,fixed,b,fixed,z,h)

    for x,w in sorted(openings):
        assert w>=1.46 and start-.12<=x<=end+.12,(start,x,w,end)
        run(start,x-w/2)
        start=x+w/2
    run(start,end)


def deck(p,q,x0,x1,y0,y1,z,base=-33.,m='WardEastPaving',*,n=(),s=(),w=(),e=(),
         rail_height=.94,faces='NSEW'):
    """A raised court with revetted brick skin. None suppresses a shared edge."""
    x=(x0+x1)*.5
    y=(y0+y1)*.5
    d=y1-y0
    length=x1-x0
    assert min(d,length)>.49 and z>base+.28
    p.slab(m,x,y,z,length,d,.16,c=.887)
    p.slab('PalatineBond',x,y,z-.154,length-.014,d-.014,z-base-.154,c=.811)
    q.slab('Collision',x,y,z,length,d,z-base)
    for name,u,v,width,a,gates in [('N',x,y0,length,180,n),('S',x,y1,length,0,s),
                                   ('W',x0,y,d,90,w),('E',x1,y,d,-90,e)]:
        if name in faces:
            f=p.sub(u,v,z,a)
            f.box('PalatineVein',0,-.017,-.355,width,.16,.251,.018,c=.882)
            f.box('PalatineBlock',0,-.034,-.793,width,.107,.44,c=.873)
            if z-base>2.8:
                f.box('Proconnesian',0,-.012,-.964,width,.134,.17,.012,c=.896)
            for i in range(1,ceil((z-base-.6)/3.3)):
                f.box('PaleBrick',0,-.024,-i*3.3,width-.05,.113,.144,c=.843)
        if gates is None:continue
        args={'N':(x0,y0+.214,x1,y0+.214),'S':(x0,y1-.214,x1,y1-.214),
              'W':(x0+.214,y0,x0+.214,y1),'E':(x1-.214,y0,x1-.214,y1)}
        keep(p,q,*args[name],z,gates,rail_height)


def travel(p,q,start,end,width=5.,m='PalatineVein',base=-33.,guards=True):
    """Build physical stairs, or trace their exact centreline for walkers."""
    x0,y0,z0=start
    x1,y1,z1=end
    if z1<z0:return list(reversed(travel(p,q,end,start,width,m,base,guards)))
    length=hypot(x1-x0,y1-y0)
    a=degrees(atan2(x0-x1,y1-y0))
    if p is not None:
        t=p.sub(x0,y0,z0,a)
        b=q.sub(x0,y0,z0,a)
    w=width*.5
    rise=z1-z0
    low=base-z0
    assert low<-.25,(low,start,end)
    stops=[start]

    def path(y,z=0.):
        f=y/length
        return [x0+(x1-x0)*f,y0+(y1-y0)*f,z0+z]

    def landing(y,d,h):
        if d<.01:return
        if p is not None:
            floor(t,b,-w,w,y,y+d,h,m,low)
            if guards:
                for s in (-1,1):
                    rail(t,b,s*w,y,s*w,y+d,h,.927)
            t.slab('Verde',0,y+d*.5,h+.004,width,.13,.021,c=.839)
        stops.append(path(y+d,h))
    if rise<.001:
        landing(0,length,0.)
        return stops
    n=ceil(rise/.171)
    count=ceil(n/19)
    gap=min(2.3,max(0.,(length-.312*n)/max(1,count-1)))
    if gap<1.11:count=1
    run=(length-(count-1)*gap)/n
    assert run>=.259,(start,end,length,rise,n,run)
    first=0
    at=0.
    for j in range(count):
        last=round((j+1)*n/count)
        z=rise*first/n
        d=run*(last-first)
        h=rise*(last-first)/n
        if p is not None:
            # A capsule touches the incline before its centre reaches the
            # first tread. Lower the toe on these steep garden flights so
            # feet can settle on the flat landing in both directions.
            flight(t,b,0,at,z,0,width,d,h,last-first,m,low,rails=guards,
                   toe=.18 if h/d>.32 else .42)
        at+=d
        stops.append(path(at,z+h))
        if j+1<count:
            landing(at,gap,z+h)
            at+=gap
        first=last
    return stops


def exedra(t,b,x,y,z,w,a=0.,rise=2.83,h=3.74):
    """The arch at a meeting of two lanes, with a carved rim on both faces."""
    p=t.sub(x,y,z,a)
    q=b.sub(x,y,z,a)
    r=w/2
    for s in (-1,1):
        shaft(p,q,s*r,0,0,h,.337,'Cipollino')
        p.voussoirs('PalatineVein',0,.347*s,h,r,.182,.428,n=21,
                    accent='Giallo',every=5,rise=rise)
    p.arch('ArchBrick',0,0,h,r,.699,.532,n=21,rise=rise)
    q.arch('Collision',0,0,h,r,.748,.558,n=17,rise=rise)
    lantern(p,0.,0.,h+rise+.011,.683,1.001,power=178,reach=673)


def cornice(p,x,y,z,w,a=0.,drop=5.8,seed=0):
    """Stone piers and alternating bands on the exposed side of a high terrace."""
    t=p.sub(x,y,z,a)
    n=max(1,round(w/5.673))
    d=w/n
    for i in range(n):
        u=(i+.5)*d-w*.5
        f=t.sub(u,0,0.)
        f.box('PalatineBond',0,-.152,-drop,d-.011,.361,drop-.467,c=.745+.086*(i%3))
        if drop>4.96:
            f.spandrel('PalatineBond',0,.097,-3.406,d*.431,.164,-.856,n=16,rise=1.86)
            f.voussoirs('PaleBrick',0,.176,-3.406,d*.431,.156,.224,18,
                        'PalatineVein',6,rise=1.856)
        for s in (-1,1):
            f.box('PalatineBond',s*d*.465,.067,-drop,d*.067,.308,drop-.693,c=.835)
        if i%5==(seed%5) and drop>5.1:
            overgrown(f,-.371,.241,-.36,scale=1.09,variant=(i+seed)%3)
    frieze(t,0,.128,-.696,w-.066,.276,.848)


def coping(p,q,x,y,z,w,d,a=0.):
    """An interrupted marble seat course with feet and chased edges."""
    t=p.sub(x,y,z,a)
    b=q.sub(x,y,z,a)
    for s in (-1,1):
        t.box('PalatineBlock',s*(w*.5-.305),0,-.016,.269,d*.799,.403,.021,c=.78)
        t.box('Giallo',s*(w*.5-.305),0,.323,.358,d*.902,.067,.011,c=.856)
    t.slab('PalatineVein',0,0,.497,w,d,.142,.028,c=.907,chip=.79)
    b.box('Collision',0,0,-.013,w,d,.511)



def bed(p,q,x,y,z,w,d,seed,kind='high',a=0.,front=False):
    """Shade, clipped beds and pockets of herbs. Avoid foliage in a doorway."""
    import random
    rng=random.Random(605003+int(seed))
    f=p.sub(x,y,z,a)
    b=q.sub(x,y,z,a)
    h=.247 if kind!='low' else .164
    f.slab('ClayLoam',0.,0.,h,w,d,h+.071,.011,c=.638,offset=True)
    b.box('Collision',0.,0.,-.057,w+.29,d+.29,h+.233)
    for t in (-1,1):
        for u,v,i,j in ((w*.5*t,0,.239,d+.16),(0,d*.5*t,w-.24,.245)):
            f.box('PalatineBlock',u,v,-.074,i,j,h+.238,.017,c=rng.uniform(.76,.87),chip=.697)
            f.slab('Proconnesian',u,v,h+.181,i+.027,j+.028,.066,.009,c=.868)
    n=max(1,round(d/5.1))
    if kind!='low':
        for i in range(n):
            v=((i+.5)/n-.5)*d
            u=rng.uniform(-w*.119,w*.119)
            if kind=='high':
                name=rng.choice(('GroveCypressLean','GroveCypressFork','GroveCypressHigh'))
                if w>4.5 and (seed+i)%3==0:name='GroveOakCrook'
                names=(name,)
                k=rng.uniform(.715,1.057)
            elif kind=='olive':
                names=('ShadeBark','ShadeLeaves')
                k=rng.uniform(.935,1.71)
            else:
                names=('FigBark','FigLeaves')
                k=rng.uniform(.858,1.29)
            turn=rng.uniform(0.,360.)
            for m in names:f.instance(m,u,v,h-.029,turn,k=k,limit=236.)
            b.drum('Collision',u,v,h,.297*k,3.29*k,n=10)
    for i in range(max(3,round(w*d*.451))):
        u=rng.uniform(-.419,.419)*w
        v=rng.uniform(-.439,.439)*d
        k=rng.uniform(.675,1.422)
        pick=rng.choice(('GroveFern','GroveGrass','GroveGrass','GroveRush'))
        f.instance(pick,u,v,h-.021,rng.random()*360.,k=k,limit=67.)
        if front or i%3==0:
            f.instance(rng.choice(('Bloom0','Bloom1','Bloom2','Herb1')),u+.147,v+.15,h,
                       rng.random()*360.,k=k*1.642,limit=58.)
    if front:
        for side in (-1,1):
            for j in range(max(2,round(d/.297))):
                v=(j+.5)*d/max(2,round(d/.297))-d*.5
                f.instance('Bloom'+str(seed%3),side*(w*.5-.267),v,h,
                           rng.uniform(0.,360.),k=rng.uniform(1.61,2.61),limit=52.)
    from east_elysium import underplant
    underplant(f,w,d,h,seed,kind)
