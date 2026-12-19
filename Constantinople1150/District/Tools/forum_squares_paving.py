"""Joined paving fields. Weathered courses, patched lanes and reused marble."""
from math import cos, exp, sin, tau
import numpy as np
import shapely as sp

from district_land import ground_z
from forum_squares_site import flat_face, rounded
from mason import shade


def octagon(x0,y0,x1,y1,cut):
    return sp.Polygon([(x0+cut,y0),(x1-cut,y0),(x1,y0+cut),(x1,y1-cut),
                       (x1-cut,y1),(x0+cut,y1),(x0,y1-cut),(x0,y0+cut)])


def sides(p,shape,z0,z1,finish):
    ring = list(shape.exterior.coords)
    if not shape.exterior.is_ccw:
        ring.reverse()
    for (a,b),(c,d) in zip(ring,ring[1:]):
        p.face(finish,[(a,b,z0),(c,d,z0),(c,d,z1),(a,b,z1)],.805)


def coursing(p,field,key,road=False):
    # Setts in the margins. Broad courses of salvaged flags change in tone
    # with repairs, rain streaks and two worn tracks along the main passage.
    rng = p.rng
    x0,y0,x1,y1 = field.bounds
    runs = []
    y = y0
    while y<y1:
        b = y+rng.uniform(.93,1.37)*(1. if road else 1.46)
        x = x0
        while x<x1:
            a = x+rng.uniform(1.53,3.01)*(1. if road else 1.37)
            runs.append((x,y,a,b))
            x = a
        y = b
    stone = sp.box(*np.array(runs).T)
    cuts = sp.intersection(stone,field)
    for (x,y,a,b),shape in zip(runs,cuts):
        if shape.area<.005:
            if shape.area>1.e-7:
                flat_face(p,'Flags',shape)
            continue
        u,v = (x+a)*.5,(y+b)*.5
        if key=='theodosius':
            v += .059*max(u,0.)
        elif key=='arcadius':
            v += .284*min(u,0.)
        traffic = abs(v + .49*cos(u*.21))
        damp = .72+.066*sin(.24*u+.46*v)+.031*sin(.64*u-.34*v)
        wear = .15*exp(-((traffic-2.04)/1.84)**2)-.082*exp(-((traffic-6.72)/2.39)**2)
        if not road:
            material = 'Setts' if rng.random()>.104 else 'PaleFlags'
            tint = shade(damp+rng.uniform(.048,.171),rng.uniform(-.214,-.062))
        elif key=='bous':
            material = 'Causeway'
            tint = shade(damp+wear+rng.uniform(-.133,-.031),rng.uniform(-.048,.087))
        else:
            material = rng.choice(('MarbleCut','Limestone','MarbleCut','Limestone','Proconnesian'))
            tint = shade(.61*damp+.61*wear+rng.uniform(-.067,.05),rng.uniform(-.049,.025))
        flat_face(p,material,shape,c=tint)


def course_stones(q,field):
    # Keep a worn throughway on the Atlas centre line with a softened turn
    # round the standing column bases, and smaller side passages to market.
    key,p = q.key,q.bed
    (d,left,right) = {'theodosius':(6.15,-.82,-6.9),
                      'arcadius':(5.52,29.8,3.4),'bous':(4.28,-1.7,-2.35)}[key]
    lane = sp.LineString([(-100.,left),(0.,0.),(100.,right)]).buffer(d)
    if not q.marker.is_empty:
        lane = lane.union(q.marker.buffer(d+1.91,quad_segs=8))
    if key=='theodosius':
        lane = lane.union(sp.LineString([(32.,-55.),(31.,-.5),(22.,55.)]).buffer(2.8))
    elif key=='arcadius':
        lane = lane.union(sp.LineString([(-14.,-41.),(-2.,6.),(-5.,41.)]).buffer(1.81))
    coursing(p,field.intersection(lane),key,True)
    for delta,finish,tint in ((.15,'Steps',.54),(.39,'Limestone',.743),
                              (.114,'RedMarble',.73),(.29,'MarbleCut',.619)):
        outer = lane.buffer(delta,quad_segs=2)
        flat_face(p,finish,field.intersection(outer.difference(lane)),c=tint)
        lane = outer
    coursing(p,field.difference(lane),key)


def approach(q,x,u,y,v,half):
    # Let the final lengths of road meet the actual slope. The outer edge
    # bites just above the soil. The original forum walls stay intact.
    p = q.bed
    t = np.linspace(-1.,1.,11)
    strip = np.stack((t*0.+u,v+t*(half-.63)),axis=1)
    z = ground_z(*q.frame.pt(*strip.T,0.)[:2])-q.frame.z+.028
    inner = [(x,y+f*half,0.) for f in t]
    outer = [(a,b,c) for (a,b),c in zip(strip,z)]
    q.info.setdefault('approaches',[]).append([rounded(q.frame.pt(*r))
                                               for r in [inner[0],inner[-1],*outer[::-1]]])
    for j in range(10):
        face = [inner[j],outer[j],outer[j+1],inner[j+1]]
        p.face('Steps' if j in (0,9) else 'Causeway',face if u>x else face[::-1],
               shade(.677+abs(4.5-j)*.027,-.018))
    for i in (0,-1):
        a,b = inner[i],outer[i]
        side = [(*a[:2],-.71),(*b[:2],-.71),b,a]
        p.face('Rubble',side if (u>x)==(i==0) else side[::-1],.76)


def court(q,outline):
    # Cut to the saved pedestal, keeping the original coping fully exposed.
    cut = q.marker
    floor = outline.difference(cut)
    q.level(floor)
    p = q.bed
    sides(p,outline,-1.,-.127,'Rubble')
    sides(p,outline,-.127,0.,'Steps')
    # A continuous bedding layer catches hairline cracks where individual
    # pavement cuts meet at kilometre-scale single-precision world positions.
    flat_face(p,'Steps',floor,z=-.006,c=.612)
    inner = outline
    for thickness,stone,tint in ((.88,'Steps',.78),(.22,'RedMarble',.68),
                                 (.53,'Limestone',.86),(.16,'Verde',.77)):
        smaller = inner.buffer(-thickness,join_style='mitre')
        flat_face(p,stone,inner.difference(smaller),c=tint)
        inner = smaller
    if not cut.is_empty:
        for width,material,tint in ((.47,'Limestone',.85),(.17,'RedMarble',.91),
                                     (.62,'Steps',.94)):
            nxt = cut.buffer(width,join_style='mitre')
            flat_face(p,material,nxt.difference(cut),c=tint)
            cut = nxt
    course_stones(q,inner.difference(cut))
    ends = {'arcadius':((-47.,-58.,14.,17.4,6.2),(47.,58.,1.61,1.98,6.2)),
            'theodosius':((-84.,-93.,-.69,-.77,7.1),(84.,93.,-5.8,-6.4,7.1)),
            'bous':((-31.,-34.,-.52,-.59,5.),(41.,47.,-.97,-1.12,5.))}
    for end in ends[q.key]:
        approach(q,*end)


def band(p,start,end,material,n,tone,rosettes=False):
    # Recut the inner paving in a radial field between the two original
    # inlays. All sectors share their exact edges and their floor datum.
    for k in range(n):
        a,b = tau*k/n,tau*(k+1)/n
        pts = [(r*cos(t),r*sin(t),0.) for r,t in ((start,a),(end,a),(end,b),(start,b))]
        tint = shade(tone+p.rng.uniform(-.076,.071),p.rng.uniform(-.038,.074))
        if rosettes:
            centre = tuple(np.mean(pts,axis=0))
            corners = [tuple(np.mean([v,w],axis=0)) for v,w in zip(pts,pts[1:]+pts[:1])]
            stone = 'Verde' if k%2 else 'RedMarble'
            for j in range(4):
                p.face('PaleFlags',[corners[j-1],pts[j],corners[j]],tint)
                p.face(stone,[corners[j-1],corners[j],centre],.79+.061*(j%2))
        else:
            p.face(material,pts,tint)


def roundel(q):
    # Preserve the old seven-drum base and all portico shafts. A thin
    # raised repair field tapers visually into the older, pale flags.
    q.level(q.marker)
    p = q.bed.sub(z=.018)
    sections = [(15.61,'Steps'),(16.37,'Verde'),(16.63,'MarbleCut'),
                (18.01,'Giallo'),(18.34,'Limestone'),(20.77,'MarbleCut'),
                (23.24,'MarbleCut'),(25.73,'Limestone'),(28.35,'Verde'),
                (28.84,'PaleFlags'),(31.65,'Verde'),(32.11,'MarbleCut'),
                (35.04,'Limestone'),(37.52,'Verde'),(37.88,'Steps'),(38.10,'')]
    for (u,material),(v,_) in zip(sections,sections[1:]):
        strength = .44 if material in ('MarbleCut','Limestone') else .81
        band(p,u,v,material,96,strength,u==28.84)
    for radius in (15.61,38.10):
        profile = [(-.022,radius),(0.,radius)]
        p.lathe('Steps',0.,0.,0.,profile if radius>16. else profile[::-1],96,.77,caps=False)
    # Pave the two shallow Mese entries. The original polygon stays intact.
    for s in (-1,1):
        approach = sp.Polygon([(s*46.,-9.6),(s*62.,-8.31),(s*62.,8.31),(s*46.,9.6)])
        apron = approach.difference(q.marker)
        flat_face(q.bed,'Causeway',apron,z=-.027,c=.817)
        sides(q.bed,apron,-.34,-.027,'Steps')
