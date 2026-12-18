"""Conjectural 12th-century urban fabric. Roads divide the peninsula first.
Built-up insulae follow the street frontages, then leave space for back courts.
No present-day cadastral or road data are used.
"""
from relief import *
from random import Random
from shapely.ops import split,unary_union
from shapely.strtree import STRtree
from shapely.geometry import MultiLineString
import time
rng=Random(1150)
rand,uniform,choice=rng.random,rng.uniform,rng.choice
height=load()
def fixed(value,lo,hi):return max(lo,min(hi,value))
def bearing(p,q):return math.degrees(atan2(q[1]-p[1],q[0]-p[0]))
def fromline(line):return [(round(x,2),round(z,2)) for x,z in line.coords]
def lineparts(g):
    if g.geom_type=='LineString':
        if not g.is_empty:yield g
    elif g.geom_type in ('MultiLineString','GeometryCollection'):
        for p in g.geoms:yield from lineparts(p)
def rounded(g):
    return g.buffer(.15,quad_segs=1,join_style=2).buffer(-.15,quad_segs=1,join_style=2)
def majorlength(p):
    hull=p.minimum_rotated_rectangle
    if hull.geom_type!='Polygon':return None
    q=list(hull.exterior.coords)
    l,w=math.dist(q[0],q[1]),math.dist(q[1],q[2])
    a=bearing(q[0],q[1])
    if w>l:l,w,a=w,l,a+90
    return hull.centroid.x,hull.centroid.y,l,w,a%180
# All ordinary streets and connecting runs are reconstructions.
extra_routes=[
 [milion,(-265,-207),(-380,-345),(-390,-654),(-360,-874)],
 [(-224,-319),(-110,-366),(28,-401),(199,-449),(325,-628),(416,-876)],
 [(-107,-95),(-46,-186),(-106,-358),(-154,-640),(-165,-868)],
 [(93,-30),(163,-134),(286,-203),(428,-313),(488,-530),(472,-721)],
 [(315,-213),(397,-105),(359,49),(271,219),(107,350),(20,522)],
 [(-624,-8),(-686,151),(-750,247),(-794,437),(-800,605)],
 [(-469,-17),(-493,77),(-560,184),(-647,307),(-656,504),(-549,602)],
 [(-533,501),(-671,493),(-814,428),(-1119,318),(-1260,308),(-1626,272),(-1812,388)],
 [(-928,-47),(-963,121),(-1077,303),(-1144,422)],
 [(-1170,-117),(-1258,99),(-1288,242),(-1410,376)],
 [(-1408,-121),(-1413,17),(-1627,253),(-1745,378)],
 [(-773,-57),(-780,-245),(-833,-448),(-784,-562),(-711,-810),(-691,-950)],
 [(-1084,-125),(-1081,-239),(-1039,-437),(-1092,-703),(-1086,-1023),(-1032,-1154)],
 [(-1636,-213),(-1617,-405),(-1543,-609),(-1452,-767),(-1405,-1045),(-1371,-1368)],
 [(-1380,-241),(-1288,-375),(-1300,-613),(-1270,-892),(-1236,-1124)],
 [(-541,-258),(-717,-307),(-1000,-354),(-1263,-389),(-1587,-424),(-1902,-521),(-2112,-451)],
 [(-376,-623),(-691,-744),(-932,-849),(-1044,-925),(-1253,-983),(-1420,-1140),(-1567,-1191),(-1799,-1419)],
 [(-2108,-445),(-2000,-717),(-1820,-895),(-1755,-1039),(-1816,-1393),(-1710,-1630)],
 [(-2041,-762),(-2135,-909),(-2051,-1178),(-2016,-1384),(-1895,-1630),(-2017,-1923)],
 [(-1730,-948),(-1902,-1011),(-2121,-1093),(-2324,-1239),(-2691,-1446),(-2874,-1651),(-2870,-2022),(-3020,-2355),(-3142,-2581),(-3044,-2827),(-3064,-3018)],
 [(-1747,-1456),(-2127,-1645),(-2375,-1840),(-2486,-2097),(-2623,-2291),(-2765,-2473),(-2840,-2712),(-2937,-3077)],
 [(-2251,-660),(-2455,-700),(-2700,-780),(-2981,-729),(-3230,-685),(-3757,-766),(-4244,-660),gates[50]],
 [(-2405,-1003),(-2690,-1056),(-2831,-1034),(-3046,-1068),(-3380,-1067),(-3876,-1160),(-4225,-1342),gates[65]],
 [(-2582,-1161),(-2650,-1415),(-2625,-1663),(-2735,-1920),(-2806,-2210),(-3035,-2370)],
 [(-2659,-1400),(-2439,-1535),(-2230,-1779),(-2161,-2079),(-2181,-2201)],
 [(-2908,-1432),(-2960,-1647),(-2996,-1884),(-3150,-2210),(-3312,-2419),(-3305,-2760),(-3147,-2923)],
 [(-3226,-1812),(-3483,-1719),(-3752,-1770),(-4045,-1999),gates[77]],
 [(-3454,-2076),(-3580,-1840),(-3901,-1603),(-4143,-1310),(-4451,-712),(-4741,-42),(-4822,260),(-4858,642),gates[22]],
 [(-2440,-131),(-2460,-300),(-2575,-556),(-2773,-697),(-2845,-1042),(-2824,-1419)],
 [(-2872,-6),(-3199,-160),(-3401,-207),(-3615,-135),(-3909,-37),(-4240,-144),(-4624,-391),gates[50]],
 [(-3328,204),(-3584,115),(-4079,221),(-4576,218),gates[35]],
 [(-3837,603),(-4173,550),(-4555,559),gates[30]],
 [(-4150,1016),(-4480,877),(-4720,948),gates[22]],
 [(-3123,113),(-3023,278),(-2972,509)],
 [(-2227,-195),(-2042,-75),(-1878,142),(-1620,209),(-1456,221)],
 [(-3203,-163),(-3300,-458),(-3361,-865),(-3475,-1190),(-3531,-1661)],
 [(-3917,-607),(-4150,-1000),(-4451,-1173),gates[59]],
 [(-4150,-1000),(-4151,-528),(-4114,-200),(-4136,239),(-4156,562),(-4430,1388)],
 [(-4195,572),(-4450,929),(-4654,1313),(-4611,1569)],
 [(-4654,1313),(-4837,1450),(-4930,1317)]
]
def density(x,z):
    east=fixed((x+3270)/1760,0,1)
    horn_d=hornline.distance(Point(x,z))
    mse=avenue.distance(Point(x,z))
    # Ridge, market, quay and southwest traffic are local attractors.
    return fixed(.06+.69*east+.43*math.exp(-horn_d/380)+.44*math.exp(-mse/145)
        +.27*math.exp(-hypot(x+3270,z+3050)/285)+.12*sin(z*.011+x*.004)*sin(x*.008-z*.004)
        +.2*math.exp(-hypot(x+4260,z-1290)/432),.025,1)
hornline=LineString(horn)
avenue=MultiLineString([r for name,r in main_routes])
hip_ground=rect(*pos(*hip_c,hip_angle,-32,0),369,131,hip_angle).union(Point(*pos(*hip_c,hip_angle,151,0)).buffer(65.5))
monuments=[hip_ground,Polygon(palace_ring),rect(*aug,131,90,hs_axis),rect(*milion,35,34,hs_axis),
            rect(-84,-9,148,98,hs_axis),rect(-310,586,232,66,1)]
for name,x,z,a,kind,s in sacred:
    wd={'sophia':(134,103),'apostles':(150,131),'pantokrator':(116,116),'eirene':(123,87),
        'octagon':(74,59),'basilica':(78,68)}.get(kind,(64,53))
    monuments.append(rect(*pos(x,z,a,-15*s if kind in ('sophia','eirene','basilica') else -4,0),wd[0]*s,wd[1]*s,a))
for name,x,z,w,d,a in forums+reservoirs+palaces:monuments.append(rect(x,z,w+14,d+14,a))
monuments+=[rect(425,-580,166,174,-10),rect(302,-674,125,150,-9),rect(*site('Q2887370'),48,46,6),
            rect(498,-340,157,238,12),rect(-2288,-715,76,94,23),rect(-1528,-931,110,129,13)]
# Remove infill from the racecourse service strip, the Augustaion approaches
# and the narrow gap between the patriarchate and church forecourt.
monuments.extend([Polygon([(-580,423),(-279,17),(-152,38),(-71,145),(-409,541)]),
                  rect(-88,63,190,83,hs_axis),rect(24,65,98,61,hs_axis)])
monument=unary_union(monuments)
# Roads also dictate where the earth under foot shows wear in the city ground atlas.
street_pois=[]
road_surfaces=[]
def addroad(line,width,category):
    if line.is_empty:return
    for l in lineparts(line):
        if l.length>1.7:
            street_pois.append([category,round(width,2),fromline(l)])
            road_surfaces.append(l.buffer(width*.5,quad_segs=2))
def reserve_roads():
    for i,(name,r) in enumerate(main_routes):addroad(LineString(r),[16,19,13,13][i],0)
    for k,r in enumerate(extra_routes):
        addroad(LineString(r).intersection(city).difference(monument.buffer(.4)),uniform(5.4,8.7),1)
    for path in (LineString(coast).offset_curve(19),LineString(landwall).offset_curve(23)):
        addroad(path.intersection(city).difference(monument),6,1)
# Procedural minor lanes from recursively splitting district polygons.
blocks=[]
def cutblock(p,depth=0,theta=None):
    if p.area<95:return
    if not p.is_valid:p=shp.make_valid(p)
    if p.geom_type!='Polygon':
        for s in bounds(p):cutblock(s,depth+1,theta)
        return
    q=p.centroid;d=density(q.x,q.y)
    target=uniform(.73,1.32)*(2600+13700*(1-d)**2)
    if p.area<target or depth>13:
        blocks.append((p,d));return
    major=majorlength(p)
    if not major:return
    cx,cz,l,w,a=major
    if w<22:
        blocks.append((p,d));return
    if theta is not None:
        dev=(a-theta+45)%90-45
        if abs(dev)<26:a-=dev*.78
    a+=uniform(-5.5,5.5)
    off=l*uniform(-.16,.16)
    x,z=pos(cx,cz,a,off,0)
    if not p.contains(Point(x,z)):
        rp=p.representative_point()
        x=rp.x;z=rp.y
    # Keep perpendicular junctions near large inherited street alignments.
    span=l+w
    mid1=pos(x,z,a,uniform(-.028,.028)*min(l,460),-w*.17)
    mid2=pos(x,z,a,uniform(-.028,.028)*min(l,460),w*.23)
    divider=LineString([pos(x,z,a,0,-span),mid1,mid2,pos(x,z,a,0,span)])
    width=uniform(2.45,3.95)+min(2.2,l/220)
    cut=p.difference(divider.buffer(width/2,quad_segs=1))
    parts=[sub for sub in bounds(cut) if sub.area>92]
    if len(parts)<2:
        blocks.append((p,d));return
    addroad(p.intersection(divider),width,2)
    for sub in parts:cutblock(sub,depth+1,a)
def quarter():
    reserve_roads()
    barriers=road_surfaces+[monument.buffer(3,quad_segs=2),LineString(lycus).buffer(12),
              LineString(water_bridge).buffer(6,quad_segs=2),west.buffer(13,quad_segs=2)]
    area=city.buffer(-10,quad_segs=2).difference(unary_union(barriers))
    for poly in bounds(area):
        if poly.area>200:cutblock(poly.simplify(.32,preserve_topology=True))
def footprint(p):
    return fromline(p.exterior)
houses=[]; roofs=[]; trees=[]; compounds=[]; freeplots=[]; gardens=[]; field_rows=[]
def plant(x,z,radius=None,kind=None):
    if kind is None:kind=choice((0,1,1,1,2,2,3))
    if radius is None:radius=uniform(1.65,4.25) if kind else uniform(.67,1.36)
    y=height.y(x,z)
    if y<.5:return
    trees.append([round(x,2),round(z,2),round(radius,2),round(uniform(.84,1.19),2),kind])
def plot(p,den):
    a=majorlength(p)
    if not a:return
    cx,cz,l,w,t=a
    if w<6:return
    shp.prepare(p)
    # Western agricultural plots, with parcel divisions, aligned trees and trellises.
    if den<.45 and rand()>den*1.67 and p.area>480:
        use=choice((0,1,1,2,3,3,4))
        gardens.append([use,footprint(p),round(t,1)])
        if use in (1,2):
            interval=uniform(6.6,10.) if use==1 else uniform(6.,9.)
            orchard_x=[];orchard_z=[]
            for j in np.arange(-w*.5,w*.5,interval):
                for i in np.arange(-l*.5,l*.5,interval):
                    x,z=pos(cx,cz,t,i+uniform(-1.1,1.1),j+uniform(-1.,1.))
                    orchard_x.append(x);orchard_z.append(z)
            ptsr=p.buffer(-2.35,quad_segs=1)
            ok=shp.contains_xy(ptsr,orchard_x,orchard_z)
            for x,z,valid in zip(orchard_x,orchard_z,ok):
                if valid and rand()<.81:plant(x,z,uniform(1.65,3.17) if use==1 else uniform(.84,1.46),2 if use==1 else 3)
        elif use==3:
            for d in np.arange(-w*.5+4,w*.5-1,6.7):
                row=LineString([pos(cx,cz,t,-l,d),pos(cx,cz,t,l,d)])
                for s in lineparts(p.intersection(row)):
                    if s.length>7:field_rows.append([*map(lambda v:round(v,1),[*s.coords[0],*s.coords[-1]]),round(uniform(.55,1),2)])
        if rand()<.62:
            for x,z in list(p.simplify(4).exterior.coords)[1:]:plant(x,z,kind=choice((0,0,2)))
        return
    if p.area>2000 and w>36 and rand()<(.019 if den>.67 else .047):
        # A walled courtyard compound grows inside a single parcel.
        sw=min(l-8,58);sd=min(w-8,40)
        pr=rect(cx,cz,sw,sd,t)
        if p.contains(pr) and max(abs(height.y(x,z)-height.y(cx,cz)) for x,z in pr.exterior.coords)<3.:
            compounds.append([round(cx,2),round(cz,2),round(sw,2),round(sd,2),round(t,2),int(rand()<.58)])
            return
    blockers=[]
    coords=list(p.simplify(.8).exterior.coords)
    edges=sorted(zip(coords,coords[1:]),key=lambda pq:-math.dist(*pq))
    orient=1 if p.exterior.is_ccw else -1
    # Each lot follows a longer side. Keep the eaves, not only centres, inside.
    prob=fixed(den*.94+.18,.21,1)
    urban=den>.58
    for p1,p2 in edges:
        length=math.dist(p1,p2)
        if length<6.6:continue
        angle=bearing(p1,p2)
        at=uniform(.35,2.1)
        while length-at>=6.1:
            width=round(min(length-at,uniform(6.3,12.8)),2)
            distance=at+width/2
            if rand()>prob:
                at+=width+uniform(.6,2.8)
                continue
            depth=round(uniform(5.7,10.6),2)
            ok=False
            for k in range(2):
                if k:width=round(width*.82,2);depth=round(depth*.83,2)
                setback=uniform(.68,1.85) if urban else uniform(1.3,4.)
                x,z=pos(*p1,angle,distance,orient*(depth/2+setback))
                x,z,a=round(x,2),round(z,2),round(angle,2)
                cap=rect(x,z,width+.85,depth+.85,a)
                if p.contains(cap) and not any(prev.intersects(cap) for prev in blockers):
                    ok=True;break
            if not ok:
                at+=3.9;continue
            h=height.y(x,z)
            if min(h,height.y(*p1))<.5 or max(abs(height.y(xx,zz)-h) for xx,zz in cap.exterior.coords)>2.18:
                at+=width+1;continue
            storeys=choice((1,2,2,2,3,3) if den>.73 else (1,1,2,2,2,3) if den>.43 else (1,1,1,2))
            wallh=round(2.88*storeys+uniform(.48,1.23),2)
            # Last flag stores facade direction, eave style and colour seed independently.
            houses.append([x,z,width,depth,a,wallh,rng.randrange(65536),orient])
            blockers.append(cap);roofs.append(cap)
            at+=width+uniform(.97,2.34) if urban else width+uniform(1.5,5.2)
    # Back garden, breathing space or a few cypresses.
    picks=min(42,1+int(p.area*(.0012+.0015*(1-den))))
    for i in range(picks):
        x,z=pos(cx,cz,t,uniform(-l*.46,l*.46),uniform(-w*.46,w*.46))
        pt=Point(x,z)
        if not p.contains(pt):continue
        if any(prev.distance(pt)<2.1 for prev in blockers):continue
        plant(x,z)
    if den>.43:freeplots.append(footprint(p))
def rural():
    # Low scattered activity in Sykai, suburban plots and hillside roads.
    for geom,regions in [
        (Polygon([(-1070,-2522),(-638,-2394),(-271,-2346),(-94,-1996),(170,-1871),(-95,-1674),(-321,-1704),(-777,-2211)]),
         [(-181,-1777,160),(-403,-1906,220),(-711,-2224,120)]),
        (Polygon([(-5950,1961),(-5190,1760),(-5200,-1157),(-4609,-2233),(-4077,-2906),(-4651,-3364),(-5959,-2626)]),
         [(-5256,828,178),(-5384,-693,165),(-4981,-2131,200),(-4245,-3029,155)])]:
        occ=[]
        for mx,mz,rad in regions:
            for k in range(240):
                x,z=rng.gauss(mx,rad*.48),rng.gauss(mz,rad*.48)
                if not geom.contains(Point(x,z)) or height.y(x,z)<4.:continue
                w=uniform(5.8,10.9);d=uniform(6.,9.3)
                a=uniform(29,46) if z<-1620 else uniform(-14,10)
                p=rect(x,z,w+1,d+1,a)
                if any(e.intersects(p) for e in occ):continue
                if max(abs(height.y(xx,zz)-height.y(x,z)) for xx,zz in p.exterior.coords)>1.95:continue
                houses.append([round(x,2),round(z,2),round(w,2),round(d,2),round(a,2),round(uniform(3.9,7.8),2),rng.randrange(65536),1])
                roofs.append(p);occ.append(p)
    for i in range(19000):
        x=uniform(-5980,1975);z=uniform(-4530,2805)
        if height.y(x,z)<4 or city.distance(Point(x,z))<96:continue
        if sin(x/153+z/311)+cos(z/107-x/391)<-.28:continue
        if height.y(x,z)>10:plant(x,z,uniform(2.6,6.4),choice((1,1,2,2,3)))
def audit():
    arr=np.array(roofs,dtype=object)
    ids=STRtree(arr).query(arr,predicate='intersects')
    overlaps=(ids[0]!=ids[1]).sum()//2
    print('eave collisions',overlaps)
    assert overlaps==0
    shp.prepare(monument)
    home_landmark=int(shp.intersects(monument,arr).sum())
    print('landmark intersections',home_landmark)
    assert home_landmark==0
    print('homes',len(houses),'garden plots',len(gardens),'trees',len(trees),'compounds',len(compounds))
    print('lanes',len(street_pois),'vine rows',len(field_rows))
    print('controls',len(used))
def render_plan():
    px=2.5;ox=-5270;oz=-3730;n=2450
    def align(points):return np.int32((np.array(points)-[ox,oz])/px)
    im=np.zeros((n,n,3),np.uint8)
    im[:]=[49,97,117]
    mask=drawmask(surface,ox,oz,px,(n,n))
    im[mask>0]=[121,142,85]
    for k,pts,angle in gardens:cv2.fillPoly(im,[align(pts)],[(161,132,77),(128,145,61),(154,151,78),(109,124,63),(183,156,86)][k])
    for each in freeplots:cv2.fillPoly(im,[align(each)],(185,153,114))
    for row in field_rows:cv2.line(im,*align([row[:2],row[2:4]]),(83,101,49),1)
    for x,z,r,h,k in trees:cv2.circle(im,tuple(align([x,z])),max(1,int(r/px)),(42,76,54),-1)
    for k,w,pts in street_pois:cv2.polylines(im,[align(pts)],False,(249,218,143) if not k else (206,183,137),max(1,int(w/px)))
    for m in monuments:cv2.fillPoly(im,[align(m.exterior.coords)],(233,214,170))
    for seg in [landwall,coast,blach,water_bridge]:
        cv2.polylines(im,[align(seg)],False,(71,53,37),3)
    for p in roofs:cv2.fillConvexPoly(im,align(p.exterior.coords),(133,66,42))
    for x,z,w,d,a,k in compounds:cv2.fillConvexPoly(im,align(rect(x,z,w,d,a).exterior.coords),(233,214,170))
    cv2.polylines(im,[align(lycus)],False,(66,114,138),2)
    Image.fromarray(im).save(QA/'fabric.png')
    Image.fromarray(im).resize((1000,1000),Image.Resampling.LANCZOS).save(QA/'fabric-small.png')
def build():
    start=time.time()
    quarter()
    print(len(blocks),'blocks in',round(time.time()-start,1),flush=True)
    for i,(p,d) in enumerate(blocks):
        plot(p,d)
    rural()
    audit()
    render_plan()
    data=dict(houses=houses,trees=trees,compounds=compounds,fields=gardens,rows=field_rows,
              roads=street_pois,yards=freeplots,land=landwall,blach=blach,coast=coast,
              gates=gates,bridge=water_bridge,river=lycus,reservoirs=reservoirs,forums=forums,
              churches=sacred,palaces=palaces,hip=[*hip_c,hip_angle],sophia=[*sophia,hs_axis],
              regia=main_routes[0][1],mese=main_routes[1][1])
    (BUILD/'fabric.json').write_text(json.dumps(data,separators=(',',':')),encoding='utf8')
    log_sites()
    print('Total',round(time.time()-start,1),'s')
if __name__=='__main__':build()
