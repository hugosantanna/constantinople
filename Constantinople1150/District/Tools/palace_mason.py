"""Construction details for the First Hill palace terraces, in metres.

Local Y is the depth of a passage. Every step has a separate smooth proxy.
Heights are relative to the level of the local Frame.
"""
from contextlib import contextmanager
from math import ceil, cos, sin, pi, hypot, radians, degrees, atan2

import stonework as sw
from mason import Frame


@contextmanager
def pair(name,z=0.):
    p=Frame(sw.Piece('FH_'+name),0,0,z)
    q=Frame(sw.Piece('FH_'+name+'Body','Proxy'),0,0,z)
    yield p,q
    p.mesh.save()
    q.mesh.save()


def floor(p,q,left,right,start,end,z=0.,material='PaleFlags',base=-.72):
    w,d=right-left,end-start
    x,y=(left+right)/2,(start+end)/2
    assert w>0 and d>0 and base<z-.15
    p.slab(material,x,y,z,w,d,.15,c=.86)
    p.box('Rubble',x,y,base,w-.016,d-.016,z-base-.15,c=.79)
    q.slab('Collision',x,y,z,w,d,z-base)


def tiles(p,x0,x1,y0,y1,w,d,z=.009,m='MarbleCut',tint=.84):
    """Varied joints on a continuous supporting slab."""
    nx,ny=max(1,round((x1-x0)/w)),max(1,round((y1-y0)/d))
    w,d=(x1-x0)/nx,(y1-y0)/ny
    for i in range(nx):
        for j in range(ny):
            x,y=x0+(i+.5)*w,y0+(j+.5)*d
            p.slab(m,x,y,z,w-.012,d-.012,.052,.009,
                   c=tint*p.rng.uniform(.81,1.095),chip=.91,offset=True)


def flight(p,q,x,y,z,yaw,width,length,rise,steps,stone='MarbleCut',base=None,rails=False,*,toe=.42):
    """Ascend from x,y,z. At yaw zero the upper landing is south."""
    t,b=p.sub(x,y,z,yaw),q.sub(x,y,z,yaw)
    depth=length/steps
    dy=rise/steps
    assert .08<=dy<=.195 and depth>=.259 and width>1.02,(dy,depth,width)
    low=-.43 if base is None else base-z
    for i in range(steps):
        a=t.sub(0,depth*i,dy*(i+1))
        a.slab(stone,0,depth*.5,0,width,depth+.004,.133,.009,c=t.rng.uniform(.80,.993),chip=.86)
        a.box('Limestone',0,depth*.5,low-dy*(i+1),width-.032,depth,dy*(i+1)-low-.123,c=.794)
        a.box('Giallo',0,-.002,-.041,width-.048,.03,.021,.006,c=.85)
    ramp=b.sub(a=90.)
    assert .0<=toe<=.5
    ramp.profile('Collision',[(0,low),(length,low),(length,rise),(0,dy*toe)],0,width)
    for s in (-1,1):
        edge=width*.5*s
        t.beam('Limestone',(edge,0,dy),(edge,length,rise+dy*.38),.18,.138,c=.848)
        if rails:
            t.beam('PalaceOak',(edge,0,.96),(edge,length,rise+.96),.12,.116)
            for j in range(0,steps+1):
                top=j in (0,steps)
                r=.171 if top else .073
                t.box('Cedar',edge,j*depth,j*dy-.015,r,r,1.05,.009,c=.758,grain=3)
                if top:t.drum('Bronze',edge,j*depth,j*dy+.94,.133,.17,8,top=.071)
            ramp.profile('Collision',[(0,-.07),(length,rise-.07),(length,rise+1.),(0,1.)],-edge,.145)


def wall(p,q,x,y,length,depth,h,z=0.,m='OldBrick',a=0.,base=-.43):
    f,b=p.sub(x,y,z,a),q.sub(x,y,z,a)
    f.box(m,0,0,base,length,depth,h-base,.012,c=.897,chip=.94)
    b.box('Collision',0,0,base,length,depth,h-base)
    facing=m=='PalatineBond'
    for level,t,finish in ((-.12,.47,'PalatineBlock' if facing else 'Blocks'),
                           (.32,.13,'PalatineVein' if facing else 'Limestone'),
                           (h-.18,.20,'PalatineVein' if facing else 'Cream')):
        f.box(finish,0,0,level,length+.006,depth+.094,t,.015,c=.871)
    if h>=3.85 and not facing:
        for level in [1.98,h-.89]:
            f.box('PaleBrick',0,0,level,length+.004,depth+.023,.142,.009,c=.88)


def shaft(p,q,x,y,z,h,r=.32,marble='Verde',gold='Giallo'):
    f=p.sub(x,y,z)
    f.box('Proconnesian',0,0,-.021,r*3.06,r*3.06,.227,.024,c=.886,chip=.43)
    f.lathe('MarbleCut',0,0,.171,[(0,1.5*r),(.099,1.52*r),(.143,1.41*r),(.197,1.21*r),
                                  (.255,1.35*r),(.296,1.29*r),(.323,r)],20)
    f.drum(marble,0,0,.487,r,h-1.137,n=20,top=.844*r)
    f.drum('Proconnesian',0,0,h-.689,r*.918,.159,n=20,top=r*1.09)
    f.drum('Ivory',0,0,h-.54,1.087*r,.378,n=12,top=1.537*r)
    f.box('MarbleCut',0,0,h-.18,3.119*r,3.119*r,.186,.032,c=.87)
    for i in range(10):
        a=f.sub(a=i*36)
        a.rod('MarbleCut',(0,.978*r,h-.522),(0,1.478*r,h-.22),.049,n=5,end=1.612)
        a.round(gold,0,1.427*r,h-.285,.048,.072,n=6)
    for zz,k in ((.481,1.102),(h-.695,1.022),(h-.545,1.147)):
        f.drum(gold,0,0,zz,k*r,.047,n=20)
    q.drum('Collision',x,y,z-.04,r+.047,h+.05,n=10)
    q.box('Collision',x,y,z-.04,r*2.98,r*2.98,.391)


def frame(p,x,y,z,w,h,a=0.,m='MarbleCut',inner='Porphyry',thick=.49):
    """Stone jambs frame a clear opening and mask the inner edges of cuts."""
    t=p.sub(x,y,z,a)
    for s in (-1,1):
        t.box(m,s*(w/2+.171),0,-.043,.342,thick,h+.043,.015,chip=.611)
        t.box(inner,s*(w/2+.285),0,.28,.102,thick+.056,h-.512,.009,c=.9)
        for zz in (.003,h-.232):
            t.box('Giallo',s*(w/2+.164),0,zz,.407,thick+.122,.210,.021)
    t.box(m,0,0,h,w+.83,thick+.19,.244,.029)
    t.box('Giallo',0,0,h+.239,w+.992,thick+.213,.115,.011,c=.856)


def lantern(p,x,y,z,hang=1.1,scale=1.,kind='Hood',power=126,reach=647):
    top=sw_lamp_tops()[kind]
    base=z-hang-scale*top
    p.instance('PalaceLamp'+kind,x,y,base,k=scale,limit=68.)
    p.rod('Bronze',(x,y,z+.045),(x,y,base+top*scale-.031),.014,n=7)
    p.drum('DullGold',x,y,z-.049,.102,.077,n=9)
    sw.lamp(p.pt(x,y,base+.18*scale),'Oil',power,reach,2370)


def sw_lamp_tops():
    # Use the baked fixture's own suspension length. Do not emit a second
    # copy into the campaign with the name of a mesh owned by the city.
    from courtlight import DESIGNS
    return {k:v[1] for k,v in DESIGNS.items()}


def rail(p,q,x1,y1,x2,y2,z=0.,h=1.05,base=-.38):
    """Low revetted retaining wall with a salt-stained return."""
    length=hypot(x2-x1,y2-y1)
    x,y,a=(x1+x2)/2,(y1+y2)/2,degrees(atan2(y2-y1,x2-x1))
    t=p.sub(x,y,z,a)
    t.box('OldBrick',0,0,base,length,.38,h+abs(base)-.116,.012,c=.812,offset=True)
    b=q.sub(x,y,z,a)
    b.box('Collision',0,0,base,length,.445,h-base)
    n=max(1,round(length/2.396))
    for i in range(n):
        t.box('Limestone',-length*.5+(i+.5)*length/n,0,h-.134,length/n-.009,.47,.146,.014,
              c=t.rng.uniform(.756,.96),chip=.78,offset=True)
    for x in (-length*.5+.154,length*.5-.154):
        t.box('PaleBrick',x,0,-.071,.39,.42,h+.047,.011)
        t.slab('Chalk',x,0,h+.076,.425,.464,.136,.012,c=.85)


def foliage(p,x,y,z,n=7,k=1.,size=.57):
    rng=p.rng
    for i in range(n):
        a=rng.uniform(-pi,pi)
        r=rng.uniform(.08,size)
        m=rng.choice(('Fern0','Herb1','Herb0','Nettle1','Bloom1','Twig0'))
        p.instance(m,x+r*cos(a),y+r*sin(a),z-.024,rng.random()*360,k=k*rng.uniform(.73,1.63),limit=38.)


def garden(p,q,x,y,r,tree='Fig',z=0.,scale=1.,num=0):
    t=p.sub(x,y,z)
    t.drum('MarbleCut',0,0,-.057,r,.418,n=12,b=.023,c=.876)
    t.drum('Verde',0,0,.148,r+.009,.076,n=12)
    t.drum('ClayLoam',0,0,.36,r-.109,.031,n=16)
    t.ring('Limestone',0,0,.393,r-.06,.084,n=24)
    q.drum('Collision',x,y,z-.058,r+.031,.499,n=12)
    if tree:
        keys=('FigBark','FigLeaves') if tree=='Fig' else (tree,)
        for name in keys:t.instance(name,0,0,.34,17.69+51.71*num,k=scale,limit=168)
        q.drum('Collision',x,y,z+.27,.248*scale,2.63*scale,n=9)
    foliage(t,0,0,.39,9,.9,r-.17)
