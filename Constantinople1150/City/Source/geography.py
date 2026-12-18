"""Evidence and choices for the second city study. Horizontal plane is x east, z south.
All lengths are metres. Site records are coordinate hints, never precision surveys.
"""
import json, math, sys, re, gzip, csv
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SRC, BUILD, RESEARCH, OUT, QA = [ROOT / part for part in ('Source','Build','Research','Study','QA')]
sys.path.insert(0, str(BUILD/'lib'))
import numpy as np
import shapely as shp
from shapely.geometry import Polygon, LineString, Point
from shapely import affinity
import cv2
from scipy import ndimage as ndi
from math import sin,cos,hypot,atan2,radians,pi
from pyproj import Transformer
for folder in (QA,OUT,BUILD): folder.mkdir(exist_ok=True)
ORIGIN = (28.98,41.008333)
proj = Transformer.from_crs(4326,'+proj=aeqd +lat_0=41.008333 +lon_0=28.98 +ellps=WGS84 +units=m',always_xy=True)
def xy(lon,lat):
    x,n=proj.transform(lon,lat)
    return round(x,1),round(-n,1)
def rect(x,z,w,d,a=0):
    """a is degrees clockwise from east, positive x turns towards positive z."""
    u,v=cos(radians(a)),sin(radians(a))
    return Polygon([(x+i*u-j*v,z+i*v+j*u) for i,j in [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]])
def pos(x,z,a,u,v):
    c,s=cos(radians(a)),sin(radians(a))
    return (x+c*u-s*v,z+s*u+c*v)
sites={}
for item in json.loads((RESEARCH/'sites-wikidata.json').read_text(encoding='utf8'))['results']['bindings']:
    qid=item['item']['value'].split('/')[-1]
    lon,lat=map(float,item['coord']['value'][6:-1].split())
    sites[qid]=(item['itemLabel']['value'],lon,lat,*xy(lon,lat))
used=set()
def site(qid):
    used.add(qid)
    return sites[qid][3:]
def towers(pattern):
    result={}
    for qid,(name,lon,lat,x,z) in sites.items():
        m=re.fullmatch(pattern,name)
        if m: result[int(m.group(1))]=site(qid)
    return dict(sorted(result.items()))
t=towers(r'Kara Surları(?: No\. T|, Ana Sur, T)(\d+)')
b=towers(r'Theodosian Walls Tower No\. (\d+)')
g=towers(r'Haliç Surları, (\d+)\. Kule')
m=towers(r'Marmara Tower No\. (\d+)')
assert set(range(1,100))-set(t)=={72}
t[72]=tuple((a+b)/2 for a,b in zip(t[71],t[73]))
landwall=[t[k] for k in range(1,100)]
# Extent of Manuel's enclosure at 1150 is speculative.
blach=[t[99]]+list(b.values())+[g[1]]
def part(data,i,j):
    return [pt for k,pt in data.items() if i<=k<=j]
# Intermediate points fill gaps where neither gates nor towers have a usable fix.
horn=part(g,1,56)+[(-1724,-1827),(-1656,-1688),(-1566,-1593),
    (-1380,-1458),(-1178,-1314),(-955,-1122),(-802,-1023),(-683,-957),
    (-567,-939),(-446,-897),(-335,-879),(-204,-902),(-107,-869),(-48,-863)]+part(g,106,107)+[(308,-920),(426,-941),(501,-929),(542,-901),(556,-833),m[4]]
marmara=part(m,4,9)+[(593,-191)]+part(m,15,32)+[(-392,663),(-512,662)]+part(m,36,40)+[
    # Harbour of Julian. Western breakwater and water edge are conjectural.
    (-983,606),(-984,535),(-1059,465),(-1161,437)]+part(m,45,57)+[
    (-1920,452),(-1982,393),(-2066,331),(-2180,261),(-2311,227)]+part(m,65,98)+[(-4772,2003),(-4933,2146),(-5050,2163),t[1]]
coast=horn+marmara[1:]
city=Polygon(landwall+blach[1:]+coast[1:])
if not city.is_valid: raise ValueError(shp.is_valid_reason(city))
west=LineString(landwall)
waterfront=LineString(coast)
# The lower basin forms are hypotheses, not a surviving cadastral map.
# Coordinates of water edge and the strip of quays outside the walls.
quay_points=[(-5100,2230),(-4950,2187),(-4590,1945),(-4370,1750),(-4050,1440),(-3970,1040),(-3710,861),
    (-3330,775),(-2790,613),(-2430,570),(-2200,520),(-1990,501),(-1780,496),(-1690,476),(-1450,555),(-1300,555),(-1220,510),(-1110,481),(-1030,548),(-996,632),(-653,750),
    (-582,720),(-498,710),(-361,701),(-306,703),(-98,709),(64,644),(351,355),(519,195),(609,-143),
    (656,-342),(668,-430),(645,-566),(620,-735),(580,-908),(513,-965),(400,-977),(180,-945),(64,-923),
    (-88,-916),(-175,-960),(-351,-949),(-493,-977),(-737,-1049),(-874,-1130),(-1100,-1334),(-1416,-1511),
    (-1653,-1759),(-1720,-1938),(-1850,-2063),(-2144,-2286),(-2298,-2312),(-2550,-2565),(-2760,-2791),
    (-2821,-3090),(-3096,-3520),(-3270,-3550)]
# Surrounding land is derived from present-day elevations away from historic shores.
quay=Polygon(quay_points+[(-6000,-3800),(-6300,2280)]).union(city.buffer(16,quad_segs=3))
# Use one common axis through the two obelisks. A third point (Serpent Column)
# is nearby, but not forced onto the line by the original coordinates.
ob=site('Q763854'); ob2=site('Q742474'); serpent=site('Q588892')
hip_angle=math.degrees(atan2(ob2[1]-ob[1],ob2[0]-ob[0]))
hip_c=pos(*ob,hip_angle,-12,0)
sophia=site('Q12506')
hs_axis=33.5
gate_indices=[9,22,30,35,39,50,59,65,77,86]
gates={i:tuple(round((u+v)*.5,2) for u,v in zip(t[i],t[i+1])) for i in gate_indices}
# Central direction of the aqueduct and two surviving locations near its eastern end.
water_bridge=[(-2392,-1088),(-2228,-970),site('Q952924'),(-1890,-742),(-1726,-634),site('Q135429061')]
# A narrow open watercourse, approximate and locally interrupted. The lower marsh
# reflects a hypothetical extent of silting at the Theodosian harbour.
lycus=[(-6270,-2170),(-5490,-2045),(-4845,-1980),(-4577,-1840),(-4375,-1777),(-4190,-1715),(-4097,-1630),
       (-3920,-1444),(-3610,-1306),(-3395,-1162),(-3210,-1010),(-3125,-932),(-3007,-842),(-2932,-692),
       (-2781,-589),(-2665,-454),(-2605,-394),(-2456,-303),(-2335,-213),(-2312,-110),(-2250,-13),
       (-2238,97),(-2176,210),(-2086,321),(-2070,420),(-2030,610)]
reservoirs=[('Aetius',*site('Q17989029'),244,85,32),('Aspar',*site('Q6076508'),152,152,28),
            ('Mocius',*site('Q18210713'),170,147,-10)]
forums=[('Constantine',*site('Q1247287'),114,114,0),('Theodosius',*site('Q1247291'),166,133,11),
        ('Bous',*site('Q4845769'),88,67,7),('Arcadius',*site('Q776353'),100,82,-17),
        ('Marcian',*site('Q285236'),52,52,-16)]
# Building groups to reserve for explicit modelling. Scale and footprints beyond
# surviving elements are working estimates. Shape of the Blachernae palace is D.
sacred=[
    ('Hagia Sophia',*sophia,hs_axis,'sophia',1),
    ('Hagia Eirene',*site('Q736676'),30,'eirene',1),
    ('Holy Apostles',*site('Q586568'),23,'apostles',1),
    ('Pantokrator',*site('Q197094'),19,'pantokrator',1),
    ('Sergios and Bakchos',*site('Q1144576'),3,'octagon',1),
    ('Stoudios',*site('Q1551419'),13,'basilica',1.17),
    ('Chora',*site('Q849489'),14,'cross',1.12),
    ('Pammakaristos',*site('Q1420984'),12,'cross',.88),
    ('Myrelaion',*site('Q2305473'),15,'cross',.79),
    ('Church of the Lips monastery',*site('Q2424612'),9,'cross',.91),
    ('Pantepoptes?',*site('Q2410449'),28,'cross',.84),
    ('Theotokos at Blachernae',*site('Q1069807'),14,'basilica',1.10),
    ('St George at Mangana',*site('Q3320332'),19,'cross',1.38),
    ('Gül site',*site('Q2334536'),5,'cross',.96),
    ('Kalenderhane site',*site('Q1758501'),24,'cross',.95),
    ('Orphanage of St Paul',*site('Q135430422'),8,'basilica',.91)]
palaces=[('Blachernae',-3215,-3089,190,248,-3),('Boukoleon',-368,635,245,55,1)]
palace_ring=[(-226,69),(47,196),(122,312),(44,478),(-166,597),(-366,582),(-429,493),(-368,389),(-252,207)]
aug=(-94,69)
milion=(-171,26)
# Stage unverified locations separately from the control points.
main_routes=[
 ('Regia',[(-31,101),aug,milion,(-251,1),(-335,-20),(-451,-9),(-576,-22),forums[0][1:3]]),
 ('Mese',[forums[0][1:3],(-927,-47),(-1125,-123),forums[1][1:3],(-1574,-194),(-1752,-245),(-1938,-281)]),
 ('Golden Gate branch',[(-1938,-281),(-2108,-237),forums[2][1:3],(-2460,-133),(-2638,-75),(-2860,-7),forums[3][1:3],
                        (-3359,228),(-3645,408),(-3845,611),(-3982,765),(-4147,1024),(-4411,1351),(-4640,1571),gates[9]]),
 ('Northwest branch',[(-1938,-281),(-2112,-451),(-2249,-655),(-2322,-823),(-2405,-1003),(-2530,-1143),
                      (-2728,-1334),(-2968,-1517),(-3140,-1740),(-3331,-1928),(-3579,-2168),gates[86]])]
def log_sites():
    with (OUT/'coordinates.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f)
        out.writerow(['record','modern label','WGS84 longitude','WGS84 latitude','east m','south m'])
        for q in sorted(used):out.writerow(['https://www.wikidata.org/wiki/'+q,*sites[q]])
if __name__=='__main__':
    log_sites()
    print('area km2',city.area/1e6,'urban land m',west.length,'sea m',waterfront.length,'gates',gates)
    print('axis',hip_angle,'obelisks',ob,ob2,hip_c,'aqueduct',LineString(water_bridge).length)
    for name,x,z,*_ in sacred:
        print(name,round(x),round(z),round(Point(x,z).distance(city.exterior)),city.contains(Point(x,z)))
