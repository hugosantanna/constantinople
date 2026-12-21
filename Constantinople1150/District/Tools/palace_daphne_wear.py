"""A weathered threshold on the old Daphne walk, above ground only.

Scenic wear around the blocked gallery is interpretive. Each elevation
is laid out looking at a wall, with +Y out from its masonry. The iron
cramps stand clear of the moving gate and the beam belongs to the loft.
"""
from math import sin, cos, ceil, dist
from mason import Frame, blend
import stonework as sw


def loss(p,x,z,w,h,m='OldBrick',d=.260):
    """Exposed masonry, a broken edge of lime and a remnant of old render."""
    r=p.rng
    n=max(8,round(h/.104))
    edge=[]
    for j in range(n+1):
        t=j/n
        b=1.-.43*t-.39*t**4
        a=x+.116*w*sin(7.19*t)+w*(t-.45)*.106
        edge.append((z+t*h,a-w*b*r.uniform(.381,.526),a+w*b*r.uniform(.338,.493)))
    for finish,k,v,c in (('Mortar',1.,d+.006,.799),(m,.901,d+.011,.893)):
        def at(row,s):
            level,l,u=row
            return (x+((l if s<0 else u)-x)*k,v,z+h*.5+(level-z-h*.5)*(.963 if k<1 else 1.))
        for a,b in zip(edge,edge[1:]):
            p.face(finish,[at(a,-1),at(b,-1),at(b,1),at(a,1)],c)


def crack(p,steps,stitches=(),d=.26):
    """A split caught with short, discoloured iron cramps. Heights descend."""
    r=p.rng
    rows=[steps[0]]
    for a,b in zip(steps,steps[1:]):
        n=max(1,ceil(dist(a,b)/.095))
        for i in range(1,n):
            x,z=blend(a,b,i/n)
            rows.append((x+r.uniform(-.029,.029),z))
        rows.append(b)
    for mat,v,c,scale in (('Mortar',d+.014,.641,.018),('Rubble',d+.018,.207,.009)):
        prev=None
        for j,(x,z) in enumerate(rows):
            w=scale*r.uniform(.45,1.39)*(.24 if j in (0,len(rows)-1) else 1.)
            cur=((x-w,v,z),(x+w,v,z))
            if prev:p.face(mat,[prev[0],prev[1],cur[1],cur[0]],c)
            prev=cur
    for i in stitches:
        x,z=steps[i]
        p.box('DullIron',x,d+.035,z-.023,.398,.045,.046,c=.71)
        for s in (-1,1):
            u=x+s*.166
            p.box('DullIron',u,d+.021,z-.051,.068,.089,.102,c=.717)
            p.rod('DullIron',(u,d+.054,z),(u,d+.08,z),.028,.978,n=6)
            p.face('Rubble',[(u-.041,d+.015,z-.017),(u+.032,d+.015,z-.017),
                    (u-.012,d+.015,z-.242-.096*s)],(127,102,67))


def spray(p,root,tip,angle,w):
    """Old garden atlas, static. Fold around the centre rib."""
    i=p.rng.randrange(4)
    u=.25+.5*(i%2)
    v=.5*(i//2)
    for s in (-1,1):
        dx,dy=s*cos(angle)*w*.5,(s*sin(angle)*.5+.133)*w
        def off(a):return (a[0]+dx,a[1]+dy,a[2])
        b=u+s*.239
        p.face('GroveSpray',[root,off(root),off(tip),tip][::s],(187,216,156),
               [(u,v+.491),(b,v+.491),(b,v+.009),(u,v+.009)][::s])


def vine(p,points,width=.029,k=1.):
    """A woody runner with alternating shoots and folded, lobed ivy leaves."""
    rng=p.rng
    for j,(a,b) in enumerate(zip(points,points[1:])):
        r=width*(1.-.731*j/(len(points)-1))
        p.rod('Stem',a,b,r,c=.721,n=4,end=.823)
        n=max(1,ceil(dist(a,b)/(.168*k)))
        for i in range(n):
            x,y,z=blend(a,b,(i+.47)/n)
            if (i+j)%2==0 and z>.636:
                spray(p,(x,y,z),(x+rng.uniform(-.183,.183)*k,y+.098*k,z-.476*k),
                      rng.uniform(-.73,.73),.564*k)
            for s in (-1,1):
                size=rng.uniform(.078,.197)*k
                tone=rng.choice(((139,194,166),(229,215,119),(172,179,112),(123,174,178)))
                t=p.sub(x,y,z,a=rng.uniform(-29.,27.),k=size)
                # The crease carries a highlight even in the shaded eastern bay.
                def at(u,v,h):
                    return (s*u,v,h)
                tip=at(rng.uniform(.4,1.04),.699,rng.uniform(-1.04,-.641))
                # Keep a little open space under the fuller sprays.
                if (i+j)%2==0 and s==(-1 if j%2 else 1):continue
                middle=at(.398,.423,-.342)
                for side in (-1,1):
                    def lit(n):return tuple(min(255,int(x*n))for x in tone)+(255,)
                    edge=[(0,0,0),at(.206+.436*side,.201,.289*side-.113),
                          at(.293+.277*side,.252,.228*side-.285),
                          at(.441+.521*side,.384,.228*side-.544),tip]
                    for u,v in zip(edge,edge[1:]):
                        t.face('FH_VineLeaf',[middle,u,v][::side],
                               [lit(1.13),lit(.716-.057*side),lit(.898-.073*side)][::side])


def drift(p,x,y,r):
    """Dust in the wet arris, scattered dressed chips and curled brown leaves."""
    rng=p.rng
    f=p.sub(x,y)
    for i in range(13):
        u=rng.uniform(-r,r)
        v=rng.uniform(.003,.247)
        k=rng.uniform(.065,.204)*(1.-.37*abs(u)/r)
        a=f.sub(u,v,.004+rng.random()*.004,a=rng.randrange(360))
        a.face('GroveLeafVerge',[(-k,0,0),(-k*.36,-.56*k,0),(k*.82,-.32*k,0),
               (k,.2*k,0),(-k*.44,.78*k,0)],rng.uniform(.52,.87))
    for j in range(11):
        f1=f.sub(rng.uniform(-r,r),rng.uniform(.01,.319),a=rng.randrange(360))
        m=rng.choice(('Mortar','OldBrick','Rubble'))
        k=rng.uniform(.061,.204)
        v=[(-.76,-.31),(.421,-.337),(1.,.074),(.27,.71),(-.916,.33)]
        h=k*rng.uniform(.23,.644)
        tone=rng.uniform(.615,.941)
        ring=[(x*k,y*k,0.) for x,y in v]
        for a,b in zip(ring,ring[1:]+ring[:1]):
            f1.face(m,[a,b,(-.29*k,.016*k,h)],tone)
    for j in range(14):
        u=rng.uniform(-r,r)
        a=f.sub(u,rng.uniform(.267,.632),.007,rng.randrange(360),rng.uniform(.55,1.11))
        a.face('GroveFallenLeaf',[(-.07,0,0),(.013,-.027,.009),(.073,0,.017),(.016,.027,.008)],
               .858,[(.02,.51),(.52,.03),(.98,.5),(.52,.96)])


def fragment(p,x,y,a):
    """A fallen moulding, with a broken corner and a short surviving lip."""
    f=p.sub(x,y,a=a)
    f.floorpoly('Mortar',[(-.283,-.132),(.264,-.131),(.298,-.037),(.196,.047),
                 (.181,.139),(-.267,.121)],.119,.119,c=.889)
    f.floorpoly('TideLichenFace',[(-.248,-.114),(.204,-.111),(.198,.01),(.086,.086),
                 (-.224,.094)],.156,.043,c=.951)
    f.box('Mortar',-.061,.089,.061,.398,.104,.123,.021,c=.886,chip=.94)


def gate(p):
    east=p.sub(6,342,a=-90)
    west=p.sub(0,342,a=90)
    # A heavy root on the cypress side. The shoot follows the arch but
    # stops well to one side of the bronze disc above the outer lintel.
    vine(east,[(2.78,.301,.141),(2.59,.349,.847),(2.83,.301,1.53),(2.763,.313,2.08),
               (2.28,.294,2.69),(2.34,.31,3.18),(2.039,.35,3.65),
               (1.491,.42,4.153),(.943,.326,4.466),(.827,.258,4.729)],.053,1.236)
    vine(east,[(2.28,.294,2.69),(2.148,.384,2.31),(1.947,.401,1.64),(2.04,.33,1.39)],.019)
    vine(east,[(2.039,.35,3.65),(1.791,.477,3.307),(1.849,.439,2.537)],.021,1.09)
    vine(east,[(1.491,.42,4.153),(1.226,.421,3.886),(.762,.441,3.591)],.017,.79)
    vine(east,[(2.34,.31,3.18),(2.521,.335,3.965),(2.767,.277,4.789),
               (2.26,.24,5.358)],.032)
    vine(east,[(2.763,.313,2.08),(2.434,.342,1.655),(2.255,.371,1.237),
               (1.972,.331,.788)],.024,1.018)
    vine(east,[(2.521,.335,3.965),(2.906,.328,3.563),(2.831,.384,3.004)],.017,.784)
    loss(east,2.352,.454,1.04,1.889,'TideMossFace')
    loss(east,-2.297,.467,1.134,1.847)
    crack(east,[(-2.712,5.372),(-2.519,4.38),(-2.657,4.047),(-2.332,3.697),
         (-2.389,3.284),(-2.177,2.818),(-2.328,2.577),(-2.277,1.812),(-2.451,1.385)],(3,5))
    crack(east,[(-2.177,2.818),(-1.982,2.351),(-1.681,2.206)])
    drift(east,-2.328,.352,.519)
    drift(east,2.435,.392,.414)
    fragment(east,-2.537,.491,-7.1)
    # The reverse elevation is more shaded. A thin spray hangs from the
    # shoulder here, and another broken edge of lime curls above the plinth.
    loss(west,-2.27,.473,1.107,1.414,'TideLichenFace')
    crack(west,[(2.604,4.341),(2.061,3.631),(2.223,3.04),(1.895,2.418)],(2,))
    vine(west,[(-2.886,.227,5.116),(-2.345,.301,4.397),(-1.817,.379,3.887),
               (-1.796,.476,3.301),(-2.296,.326,2.813),(-2.165,.316,1.862)],.036,1.093)
    vine(west,[(-2.345,.301,4.397),(-2.739,.329,3.71),(-2.565,.322,2.457)],.021)
    vine(west,[(-1.817,.379,3.887),(-1.274,.445,3.751),(-.719,.413,3.633)],.017,.818)
    drift(west,-2.344,.329,.476)
    # On the two vault faces only the high shoulders and the short light
    # wells between piers receive any growth. Leave the shafts and frieze.
    for x,a,s in ((0,-90,1),(6,90,-1)):
        f=p.sub(x,342,a=a)
        vine(f,[(1.397*s,.237,4.43),(1.329*s,.418,4.124),
             (1.681*s,.411,3.718),(1.637*s,.506,3.207)],.016,.813)
        vine(f,[(1.329*s,.418,4.124),(.966*s,.426,3.829),
                (.544*s,.467,3.643),(.339*s,.434,3.471)],.016,.792)
        crack(f,[(-1.793*s,4.219),(-1.521*s,3.811),(-1.161*s,3.592)])
    for x,y,a in ((2.463,339,0),(3.792,345,180)):
        f=p.sub(x,y,a=a)
        loss(f,0.,.467,1.453,.938,'TideMossFace',.264)
        drift(f,0.,.361,.796)
    fragment(p,3.364,344.492,11.6)


def arcade(p):
    # Looking down the old gallery, the crumbling oratory wall is on
    # the right. Keep both the side opening at -4 and the case at -16.
    f=p.sub(0,339)
    loss(f,-8.492,.474,3.156,3.349)
    loss(f,-13.018,.461,2.296,2.068,'TideMossFace')
    crack(f,[(-9.513,5.287),(-9.232,4.493),(-9.373,3.887),(-8.627,2.922),
             (-8.747,2.267),(-8.328,1.761),(-8.932,.888)],(1,3,5))
    vine(f,[(-6.461,.244,4.971),(-6.18,.493,4.424),(-6.694,.693,3.492),
            (-6.371,.491,2.264),(-6.819,.242,1.633)],.041,1.17)
    vine(f,[(-6.694,.693,3.492),(-7.406,.544,3.291),(-7.836,.251,2.546)],.024)
    vine(f,[(-6.18,.493,4.424),(-7.688,.436,4.786),(-8.487,.277,4.17)],.035,1.22)
    drift(f,-8.132,.371,1.051)
    drift(f,-12.884,.361,.861)
    fragment(f,-8.088,.512,-13.)
    fragment(f,-12.471,.481,4.236)
    # The old handrail and deep ledge carry a few long runners. The root
    # starts in the masonry. The lowest leaf stays over the arcade edge.
    a=p.sub(0,342.91,a=180)
    for u,k in ((5.811,1.092),(11.71,.923)):
        vine(a,[(u+.661,.039,5.614),(u+.309,.211,5.271),(u,.351,4.574),
             (u-.487,.561,4.191),(u-.311,.647,3.066)],.037,k)
        vine(a,[(u,.351,4.574),(u+.453,.249,4.196),(u+.844,.287,3.739)],.024,k)
    # Cramps bind one split shaft beneath the broken outer bay.
    col=p.sub(-4.,345.)
    for z,r in ((1.317,.27),(1.644,.264)):
        col.drum('DullIron',0,0,z,r+.012,.063,20,c=.747)
        col.box('DullIron',.164,-.169,z-.022,.112,.111,.103,c=.812)
    col.beam('DullIron',(.186,-.181,1.347),(.182,-.177,1.673),.068,.082,c=.783)
    vine(col,[(.103,-.225,2.794),(.198,-.364,2.834),(.333,-.243,2.497),
              (.296,-.135,2.096)],.017,.914)
    # The last few fallen chips end at the base of a shaft.
    drift(p.sub(-12.601,344.651,a=180),0.,.016,.433)
    fragment(p,-4.136,344.348,14.16)


def build(world):
    from palace_daphne import LEVEL
    p=Frame(sw.Piece('FH_DaphneWear',df=False,nanite=False),0.,0.,LEVEL)
    gate(p)
    arcade(p)
    return p.mesh.save(limit=54.)
