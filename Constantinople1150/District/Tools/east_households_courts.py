"""Shaded returns and work shared between neighbouring East gardens lots."""
from collections import defaultdict
from math import sin

from campaign_connections import oil
from east_households_gardens import (beams, bed, fruitwood, grade, orchard,
                                     private, well)
from east_households_plan import datum, SITES
from east_households_detail import scroll
from east_households_rooms import kit, save, inset, fruit
from mason import Frame
from monastery_front_work import bench, hanging, vessel, herb, bowl
from quarters_yards import crown, pannier
from quay_trades import bolt, tablet
import stonework as sw

# Shade at resting points, clear of the gates and official road connections.
TREES = (
    (342.5,304.,4.38),(320.5,308.,6.13),(373.5,316.5,5.23),
    (304.5,327.,6.88),(312.5,330.5,4.59),(364.5,354.5,5.58),
    (306.5,365.,4.5),(333.5,370.5,4.12),(359.,372.5,7.01),
    (338.5,394.,4.56),(337.,398.5,6.49),(296.,423.,5.46),
    (310.5,428.5,3.81),(332.5,446.5,5.02),(340.,449.,4.49),
    (288.,472.5,6.76),(307.5,475.,4.63),(271.5,481.5,4.37),
    (325.5,484.,4.44),(329.5,485.,6.99),(290.5,490.,4.72),
    (279.,503.,5.26),(296.5,522.5,6.35),(279.,568.,4.26),
    (241.5,572.,5.13),(248.,577.,4.36),
    (218.,586.,4.05),(234.5,598.5,5.37),(202.5,600.5,5.17),
    (192.,607.,6.16),(213.,609.,4.14),(223.,611.,4.37),
    (184.5,618.5,5.94),
)
POSTS = (
    (329.7,300.3,96.2),(358.,324.6,96.4),(297.1,352.3,-106.2),
    (362.4,373.1,5.6),(302.3,380.1,152.),(320.8,424.3,104.1),
    (353.8,443.5,154.6),(292.,452.6,8.7),(259.6,467.1,127.6),
    (285.7,478.4,5.6),(325.4,489.6,-67.5),(264.4,509.5,25.6),
    (299.9,513.1,-150.3),(279.7,546.3,-63.1),(244.,546.9,39.4),
    (210.,551.,-63.7),(232.1,589.4,-149.9),(226.4,615.2,-108.),
    (183.4,629.9,-148.4),
)


def yard(name, mesh=None):
    x,y,a = SITES[name]
    return Frame(mesh,x,y,datum(x,y),a)


def station(p,q,b,x,y,n):
    z = grade(p,x,y)+.074
    f,g,c = (t.sub(x,y,z) for t in (p,q,b))
    f.slab('Blocks',0.,0.,0.,2.233,1.03,.554,.017,c=.74)
    c.slab('Collision',0.,0.,0.,2.216,1.01,.551)
    bench(f,g,c,0.,2.117,.848,.773,.0,trestle=True)
    s = g.sub(z=.848)
    if n=='studio':
        inset(s,-.268,.0,.0)
        for j,m in enumerate(('Olive','RedSmalt','HoneyLime')):
            x,y = .576+.118*j,.167-.177*j
            bowl(s.sub(x,y,k=.621))
            s.drum(m,x,y,.041,.064,.015,n=10,c=.758)
        for u in (-.812,.912):
            s.rod('Iron',(u,.292,.032),(u+.129,.291,.026),.008,n=6)
    elif n=='fruit':
        for j in range(3):
            fruit(s,.617*(j-1),.119*sin(j),k=1.25,ripe=j%2)
    elif n=='dockets':
        tablet(s.sub(-.437,.018,.04,7.))
        for j in range(3):
            x=.079+.279*j
            s.rod('Flax',(x,-.243,.065),(x,.243,.065),.065,n=10)
            s.rod('RedCord',(x,-.034,.065),(x,-.009,.065),.07,n=10)
    elif n=='bundles':
        for j in range(3):
            g=s.sub((j-1)*.627,.044*sin(j),a=j*13.)
            bowl(g)
            herb(g.sub(z=.088,k=1.181))
    else:
        for j in range(2):
            bolt(s.sub((j-.5)*.877,.121),('Saffron','Indigo')[j],.701)
            vessel(s.sub((j-.5)*.771,-.184,k=.687))


def studio(p,q,b):
    beams(p,q,b,3.11,1.951,3.16,True)
    station(p,q,b,-1.182,-.784,'studio')
    station(p,q,b,1.273,-.784,'cloth')
    # A lime and tile sample pinned on the sheltered side. Leave one end
    # of the roof open so a porter can get round, even between rain showers.
    for x in (-1.239,1.239):
        f = p.sub(x,-1.866)
        f.box('Battered',0.,0.,-1.,2.496,.147,4.174,.009,c=.672)
        b.box('Collision',x,-1.866,-.787,2.496,.15,3.895)
        scroll(q.sub(x,-1.729,1.327),2.198,x<0.)
        for sign in (-1,1):
            f.box('Cedar',sign*1.152,.115,1.224,.053,.086,1.062,.005,c=.737,grain=3)
        for j in (0,1):
            f.box('Cedar',0.,.082,1.213+1.071*j,2.484,.117,.068,.005,c=.744,grain=1)
    for side in (-1.,1.):
        q.rod('WardEastTimber',(side*3.103,-1.926,2.737),(side*3.103,1.943,2.737),.037,n=8)
        hanging(q.sub(side*3.103,-.773,2.735,90.*side),1.994,1.671,
                'WardEastCloth' if side<0 else 'Ivy','Flax',.743)
    for u in (-2.764,2.764):
        z=grade(p,u,-.714)+.031
        pannier(q.sub(u,-.714,z,k=1.244),False)
        b.drum('Collision',u,-.714,z-.102,.333,.518,n=9)
    sw.lamp(p.pt(0.,-.254,2.476),'ShopDay',66,513,3930)


def portico(p,q,b):
    # A walk beneath a paired band of rectangular shafts. The nave of the
    # footpath stays open at both ends. A side bench holds the fruit tally.
    beams(p,q,b,4.8,2.33,3.473,True)
    for s in (-1,1):
        for x in (-1.58,1.58):
            f=p.sub(x,s*2.33)
            f.box('Rubble',0.,0.,-1.11,.58,.58,1.574,.012,.75)
            f.box('Limestone',0.,0.,.464,.608,.608,.168,.014,.828)
            f.box('EarthGreen',0.,0.,.632,.387,.387,2.48,.017,.879)
            f.box('Blocks',0.,0.,3.112,.557,.557,.351,.016,.761)
            b.box('Collision',x,s*2.33,-.93,.59,.59,1.562)
            b.box('Collision',x,s*2.33,.632,.401,.401,2.87)
            for t in (-1,1):
                f.beam('Cedar',(0.,0.,2.779),(t*.697,0.,3.41),.111,.116,c=.814)
    for x,k in ((-3.119,'fruit'),(.047,'dockets')):
        station(p,q,b,x,-1.851,k)
    for x in (-3.12,.03,3.066):
        z=grade(p,x,2.262)+.114
        p.box('Rubble',x,2.262,z-.814,2.567,.611,1.174,c=.692)
        p.slab('Limestone',x,2.262,z+.44,2.654,.698,.11,.015,c=.815)
        b.box('Collision',x,2.262,z-.663,2.635,.632,1.091)
    for x in (-3.181,.012,3.163):
        q.rod('Cedar',(x-1.284,-2.316,3.172),(x+1.284,-2.316,3.172),.046,n=8)
        hanging(q.sub(x,-2.325,3.152),2.473,1.427,'Flax' if x>0 else 'Ivy',
                'WardEastCloth',1.24+x,pattern='check' if x>2 else 'lozenge')
    for x in (-3.119,.09,3.09):
        shelf=q.sub(x,2.24,2.976)
        for j in (-1.,1.):
            shelf.rod('Rope',(.93*j,0.,.559),(.93*j,0.,-.095),.012,n=6)
        shelf.rod('Cedar',(-1.084,0.,-.095),(1.084,0.,-.095),.038,n=7)
        for j in range(5):
            herb(shelf.sub((j-2)*.391,0.,-.112,61*j,k=.62+.217*(j%2)),hanging=True)
    for j in range(5):
        x=(j-2)*2.644
        for s in (-1,1):
            y = 4.53*s+.572*sin(3.*j)
            fruitwood(*(f.sub(x,y,grade(f,x,y)) for f in (p,q,b)),j+s)
    sw.lamp(p.pt(-.531,-1.429,2.71),'Vesper',95,488,2350)


def nursery(p,q,b):
    beams(p,q,b,3.786,2.213,3.065)
    station(p,q,b,.739,-1.748,'bundles')
    for j in range(6):
        x = (j-2.5)*2.749
        for s in (-1,1):
            y = s*(5.108+.134*sin(j))
            bed(*(f.sub(x,y,grade(f,x,y)) for f in (p,q,b)),j+(s>0))
    for j in range(4):
        x = (j-1.5)*3.871
        y = -8.87
        fruitwood(*(f.sub(x,y,grade(f,x,y)) for f in (p,q,b)),j+1)


def rest(p,q,b,water):
    if water:
        well(*(f.sub(0.,2.62,grade(f,0.,2.62)) for f in (p,q,b)))
    else:
        beams(p,q,b,3.173,2.36,2.959)
        station(p,q,b,.015,-1.697,'fruit')
    for x,y in ((-2.688,3.493),(3.162,3.144),(-2.814,-3.848),(2.25,-3.831)):
        fruitwood(*(f.sub(x,y,grade(f,x,y)) for f in (p,q,b)),int(x+2.8))
    x,y=0.,-2.67 if water else 2.497
    z=grade(p,x,y)+.148
    p.box('Rubble',x,y,z-.852,3.794,.491,1.144,c=.716)
    p.slab('Limestone',x,y,z+.418,3.877,.544,.135,.011,c=.833)
    b.box('Collision',x,y,z-.734,3.864,.542,1.146)


def build(lots,lanes,street):
    blocks = defaultdict(list)
    for a in lanes.homes:
        if a.opening in ('court','private') and a.u not in (77,78):
            blocks[int(a.x//82.),int(a.y//68.)].append(a)
    for n,group in enumerate(blocks.values()):
        parts = kit('FH_EastEdges'+str(n))
        for a in group:
            if a.opening=='private':
                private(parts,a,lots[a.u])
            else:
                orchard(parts,a)
        for f in parts:
            if f.mesh.P or f.mesh.vertices:
                f.mesh.save(limit=88. if f is parts[1] else 0.)
    for name in SITES:
        parts = kit('FH_EastCourt'+name.capitalize())
        frames = [yard(name,f.mesh) for f in parts]
        if name=='studio':
            studio(*frames)
        elif name=='portico':
            portico(*frames)
        elif name=='nursery':
            nursery(*frames)
        else:
            rest(*frames,name=='water')
        save(*parts)
    for j in range(0,len(TREES),10):
        p=Frame(sw.Piece('FH_EastCanopy'+str(j//10),df=False))
        b=Frame(sw.Piece(p.mesh.name+'Body','Proxy'))
        for x,y,h in TREES[j:j+10]:
            z=datum(x,y)
            crown(p.sub(x,y,z),h,.785 if h>5.3 else 1.361,h>5.3)
            b.drum('Collision',x,y,z-.22,.139,3.005,n=8)
        p.mesh.save(limit=315.)
        b.mesh.save()
    p=Frame(sw.Piece('FH_EastLights',df=False))
    b=Frame(sw.Piece('FH_EastLightsBody','Proxy'))
    for x,y,ang in POSTS:
        z=lanes.height(x,y)
        p.sub(x,y,z,ang).slab('Bedrock',0.,0.,.139,.497,.487,.63,.014,c=.773)
        b.sub(x,y,z,ang).box('Collision',0.,0.,-.255,.389,.366,3.208)
        oil(x,y,z,ang,False)
        street.flames.append((x,y,z))
    p.mesh.save()
    b.mesh.save()
    return {k:[x,y,datum(x,y),a] for k,(x,y,a) in SITES.items()}
