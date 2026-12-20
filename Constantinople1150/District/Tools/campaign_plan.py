"""Draw the campaign sheets from the current city bake and ground survey."""
from pathlib import Path
import argparse
import json
import sys
from xml.sax.saxutils import escape

import cv2 as cv
import numpy as np
from shapely.geometry import Point, Polygon, box
from shapely.affinity import rotate
from campaign_area import AREA, RIM, REGION, arena, north

DIST = Path(__file__).resolve().parents[1]
CHECKS = DIST / 'Checks'

def read(name):
    return json.loads((CHECKS/(name+'.json')).read_text(encoding='utf8'))

def path(coords, close=True, local=True):
    p = [north(*xy) for xy in coords] if local else coords
    return 'M'+' '.join('%.1f,%.1f' % (x, y) for x,y in p)+('Z' if close else '')

def floorplan(survey):
    with np.load(survey) as data:
        dx, dy, unit = (float(data[k]) for k in ('x','y','unit'))
        ground = data['reach'].astype('u1')
    contours,_ = cv.findContours(ground, cv.RETR_LIST, cv.CHAIN_APPROX_SIMPLE)
    shape = []
    for c in contours:
        if cv.contourArea(c)*unit*unit < 2:
            continue
        pts = cv.approxPolyDP(c, .55/unit, True)[:,0,:]
        if len(pts)>2:
            shape.append(path(pts*unit+[dx,dy]))
    return ''.join(shape), round(float(ground.sum())*unit**2)

def shoreline():
    """Intersect the actual three terrain grids with the mean sea level."""
    from district_land import ground_z, SEA
    y=np.arange(-1050.,1350.,1.)
    a=np.full_like(y,-940.)
    b=np.full_like(y,605.)
    for _ in range(16):
        mid=.5*(a+b)
        land=ground_z(mid,y)>SEA
        a=np.where(land,mid,a)
        b=np.where(land,b,mid)
    return Polygon([(-1660.,y[0]),*zip(.5*(a+b),y),(-1660.,y[-1])]).simplify(.25)

def geometry():
    sys.path.append(str(DIST.parent/'City'/'Source'))
    import geography
    from grove_site import X,Y
    from grove_houses import HOMES
    land = geography.city
    q = read('Quarters')
    w = json.loads((DIST/'Art/Scene/world.json').read_text('utf8'))
    g = read('GroveLoop')
    ground, size = floorplan(CHECKS/'MapAll.npz')
    region = rotate(REGION,33.5,origin=(0,0))
    nearby = REGION.buffer(315)
    houses = [path(row['footprint']) for row in q['lots'] if row['levels'] and nearby.contains(Point(*row['pose'][:2]))]
    houses.extend(path(row['plan']) for row in w['parcels'])
    homes = [path([(X+x,Y+y) for x,y in (h.local(u,v) for u,v in ((-4.5,0),(4.5,0),(4.5,-7.064),(-4.5,-7.064)))]) for h in HOMES]
    routes = [path(line,False) for road in q['streets'] for line in road['paths'] if len(line)>1 and any(nearby.contains(Point(*v[:2])) for v in line)]
    sky = rotate(shoreline(),33.5,origin=(0,0))
    assert REGION.contains(Polygon(arena()))
    assert all(REGION.contains(Point(x,y)) for _,x,y,z in g['path'])
    return dict(ground=ground,metres=size,land=path(sky.exterior.coords,local=False),
                peninsula=path(land.simplify(7).exterior.coords,local=False),
                dry=round(region.intersection(sky).area),outline=path(RIM),
                houses=''.join(houses),homes=''.join(homes),streets=''.join(routes),
                arena=path(arena()),track=path(arena(36.4)),
                route=path([(x,y) for n,x,y,z in g['path']],False))

def sheet(d):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1690" height="1490" viewBox="0 0 1690 1490">',
             '<title>First Hill campaign perimeter and original walking survey</title>',
             '<style>text{font-family:Segoe UI,Arial,sans-serif;fill:#f5edda;font-weight:500}.meta{font-size:21px;letter-spacing:2.2px;fill:#b8cdd4}.name{font-size:24px;font-weight:600;paint-order:stroke;stroke:#101e29;stroke-width:6px;stroke-linejoin:round}</style>',
             '<rect width="1690" height="1490" fill="#10232f"/>',
             '<defs><clipPath id="limit"><path d="'+d['outline']+'"/></clipPath><clipPath id="page"><rect x="0" y="113" width="1690" height="1253"/></clipPath></defs>',
             '<g clip-path="url(#page)"><g transform="translate(832,564)">']
    put=parts.append
    def layer(k,fill,stroke='none',width=0,attr=''):
        put(f'<path d="{d[k]}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" {attr}/>')
    layer('land','#24333a','#627c7e',2)
    layer('streets','none','#41494a',4)
    layer('houses','#435056')
    layer('outline','#123f46','none',0,'fill-opacity=".84"')
    put('<g clip-path="url(#limit)">')
    layer('land','#30464a')
    layer('streets','none','#66716b',5)
    layer('houses','#939079')
    layer('ground','#529fc2','none',0,'fill-rule="evenodd"')
    layer('homes','#f0c793')
    layer('arena','#b98b55','#f1c37d',3)
    layer('track','#5d503c','#f1c37d',2)
    layer('route','none','#172833',9)
    layer('route','none','#f6ad59',5,'stroke-linejoin="round"')
    put('</g>')
    layer('outline','none','#70e2cc',4)
    def label(x,y,tx,ty,name,align='start',col='#f5edda'):
        ex=tx+(-9 if align=='start' else 9)
        put(f'<path d="M{x},{y} L{ex},{ty-7}" stroke="#bcc9c8" stroke-width="1.7"/>')
        put(f'<circle cx="{x}" cy="{y}" r="5.6" stroke="#172833" stroke-width="2" fill="{col}"/>')
        put(f'<text class="name" x="{tx}" y="{ty}" text-anchor="{align}">{escape(name)}</text>')
    label(620,-102,693,-160,'Pier')
    label(356.6,-132,356,-251,'Dyers')
    label(255,20,372,84,'Crypt')
    label(195,-115,134,-233,'Upper market','end')
    label(0,0,-58,-159,'Hagia Sophia','end')
    label(-189,29,-485,-96,'Bakery','end')
    label(-229,33,-485,-35,'Well','end')
    label(-93,70,-196,203,'Augustaion')
    label(-47,159,56,228,'Chalke')
    label(-75,210,47,303,'Palace courts')
    label(-381,243,-208,395,'Hippodrome',col='#f1c37d')
    label(-538,465,-373,551,'Sphendone',col='#f1c37d')
    label(-62,612,189,644,'Southern homes')
    label(378,342,490,393,'Waterfront',col='#70e2cc')
    put('<text x="595" y="230" class="meta" style="font-style:italic">BOSPORUS</text>')
    put('<path d="M-747,-292v-77l-12,26m12,-26 12,26" fill="none" stroke="#e5ebdf" stroke-width="3"/><text x="-747" y="-392" text-anchor="middle" font-size="22">N</text>')
    put('<path d="M-753 620v12h200v-12m-100 12v-9" fill="none" stroke="#e5ebdf" stroke-width="3"/><text x="-653" y="607" font-size="22" text-anchor="middle">200 m</text>')
    put('<g transform="translate(431,517)"><rect x="-23" y="-46" width="392" height="292" rx="12" fill="#112631" stroke="#486064"/>')
    put('<text class="meta" x="0" y="-9">FULL CITY STUDY</text>')
    put('<g transform="translate(252 147) scale(.037)">')
    layer('peninsula','#596c69','#92a6a2',16)
    layer('outline','#7ae3cf','#a3f5df',20)
    put('</g></g></g></g>')
    put('<text x="54" y="67" font-size="40" style="font-weight:600">First Hill · Campaign and waterfront</text>')
    put(f'<text x="1630" y="66" font-size="33" text-anchor="end">{AREA:,} m²  /  {AREA / 10_000:g} ha</text>')
    put('<path d="M0 113H1690M0 1366H1690" stroke="#678386" stroke-width="1.5"/>')
    for x,c,s in [(53,'#70e2cc','Campaign boundary'),(401,'#529fc2','Original walking ground'),(831,'#f6ad59','Pier to Hagia Sophia'),(1202,'#939079','Existing building footprints')]:
        put(f'<rect x="{x}" y="1403" width="24" height="13" rx="2" fill="{c}"/><text x="{x+36}" y="1417" font-size="22">{s}</text>')
    put('<text x="53" y="1463" font-size="20" fill="#c7d5d9" style="fill:#c7d5d9">Mean waterline · Original city scale · Blue shows the pre-cut survey. The outline includes buildings, slopes and water.</text>')
    return ''.join(parts)+'</svg>'

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=CHECKS/'Campaign')
    dest=parser.parse_args().output
    dest.mkdir(parents=True,exist_ok=True)
    data=geometry()
    (dest/'First-Hill-Coast.svg').write_text(sheet(data),'utf8')
    (dest/'plan.json').write_text(json.dumps(data,separators=(',',':')),'utf8')
    print('Campaign',AREA,'m2. City outline intersection',data['dry'],'m2. Baseline walking grid',data['metres'],'m2.')
