"""No-build zones for ordinary infill in the Unreal district.

All arguments use the church frame, in horizontal metres. Boundaries include
planning margins. They do not claim the exact form of a lost building.
See Docs/Landmarks.md for evidence, dates, rights and limitations.
"""
from functools import lru_cache
from importlib.util import module_from_spec, spec_from_file_location
from math import cos, sin, radians, isfinite
from pathlib import Path

from shapely import STRtree
from shapely.geometry import LineString, Point, Polygon

from shore_plan import ROAD, GATE, YAW
from landmark_evidence import evidence


@lru_cache(maxsize=1)
def geography():
    # Reuse the city study's AEQD projection, CC0 gazetteer and hand-drawn
    # routes. Avoid importing the city terrain sculpt or building its assets.
    file = Path(__file__).resolve().parents[2] / 'City' / 'Source' / 'geography.py'
    spec = spec_from_file_location('_landmark_geography', file)
    geo = module_from_spec(spec)
    spec.loader.exec_module(geo)
    return geo


def _rotate(x, y, degrees):
    u, v = cos(radians(degrees)), sin(radians(degrees))
    return x*u-y*v, x*v+y*u


def local(east, south):
    """Same transformation as stonework.local, without loading art output."""
    return _rotate(east, south, -33.5)


def _rect(x, y, width, depth, angle):
    return Polygon([(x+u, y+v) for a, b in ((-1,-1), (1,-1), (1,1), (-1,1))
                    for u, v in [_rotate(a*width/2, b*depth/2, angle)]])


def _register():
    geo = geography()
    records, shapes = {}, []

    def add(key, name, centre, polygon, kind, grade, source, status='reserve'):
        if key in records or polygon.geom_type != 'Polygon' or not polygon.is_valid or polygon.interiors:
            raise ValueError('Check landmark geometry for '+key)
        if not polygon.covers(Point(centre)):
            raise ValueError('Anchor outside reservation for '+key)
        records[key] = dict(id=key, name=name, centre=tuple(centre), extent=polygon.bounds,
                            shape=kind, polygon=tuple(polygon.exterior.coords), grade=grade,
                            source=source, status=status, **evidence(key,status,source))
        shapes.append(polygon)

    def rect(key, name, centre, w, d, angle, grade, source, status='reserve'):
        add(key, name, centre, _rect(*centre, w, d, angle), 'rectangle', grade, source, status)

    def path(key, name, points, radius, grade, source, status='reserve'):
        line = LineString(points)
        middle = line.interpolate(.5, normalized=True)
        add(key, name, (middle.x, middle.y), line.buffer(radius, quad_segs=5), 'corridor',
            grade, source, status)

    def region(key, name, centre, points, grade, source, status='reserve'):
        add(key, name, centre, Polygon(points), 'polygon', grade, source, status)

    # Protect the existing playable geometry even if it departs from the
    # schematic city study. This API controls new infill only.
    for key, name, x, y, w, d, angle in [
        ('augustaion','Augustaion',-39,110,132,84,0),
        ('church-courts','Clerical courts and north lane',-42,-53,189,77,0),
        ('patriarchate','Church precinct and south gardens',-19,54,175,45,0),
        ('senate','Senate House',55,94,51,35,0),
        ('chalke','Chalke and porters',48,159,58,57,0),
        ('imperial-court','Imperial reception court',53,214,107,76,0),
        ('zeuxippos','Zeuxippos workshops',-39,165,126,45,0),
        ('milion','Milion',-128,116,31,27,0),
        ('crafts','Craft lanes and market approaches',-121,60,64,242,0),
        ('atrium','Atrium and west vestibule',-76,-2,56,75,0),
        ('east-terrace','Eastern stair and terrace',66,-1,40,143,0),
        ('east-court','Chalke approach',53,106,61,83,0),
        ('mese-market','Market and South Lane',-191,130,149,110,-16.15),
        ('upper-ward','Upper Ward',66,-189,79,171,0),
        ('orchards','Orchard approach',78,-87,48,65,0),
        ('mangana-gate','Mangana gate and landing',*GATE,111,150,YAW),
    ]:
        rect(key, name, (x,y), w, d, angle, 'D', 'District', 'existing')
    path('sea-road','Road to the landing',[p[:2] for p in ROAD],31,'D','shore_plan','existing')
    # Generalise Galata's render positions to reserve the two slopes.
    # No footprint from a modern building is used to draw either rectangle.
    fort = local(-294,-1566)
    rect('kastellion','Kastellion at Galata',fort,103,103,-85.5,'C','Galata','existing')
    rect('galata-tower','Genoese tower, later comparison',local(-487,-1921),80,80,-85.5,
         'B','Galata','comparison')
    path('chain','Golden Horn chain',[fort,local(61,-938)],39,'D','Galata','existing')

    # The track follows the line between the two obelisks. The map
    # point for the Sphendone lies beyond the aerial model's return. Include
    # both until survey control is available for the surviving lower walls.
    hip = local(*geo.hip_c)
    angle = geo.hip_angle-33.5
    def course(x, y):
        a,b = _rotate(x,y,angle)
        return hip[0]+a,hip[1]+b
    track = _rect(*course(0,0),440,150,angle)
    turn = Point(course(219,0)).buffer(75,quad_segs=16)
    end = Point(local(*geo.site('Q139437125'))).buffer(18,quad_segs=8)
    add('hippodrome','Hippodrome and Sphendone',hip,track.union(turn).union(end).convex_hull,
        'polygon','B','Q763854 Q742474 Q139437125')
    region('palace','Great Palace archaeological zone',local(*geo.site('Q475338')),
           [local(*p) for p in geo.palace_ring],'C','palace_ring')
    for key, name, route, radius, grade in [
        ('land-wall','Theodosian walls, ditch and roads',geo.landwall,52,'B'),
        ('blachernae-wall','Blachernae defences',geo.blach,35,'C'),
        ('horn-wall','Golden Horn sea wall',geo.horn,23,'C'),
        ('marmara-wall','Marmara sea wall',geo.marmara,23,'C'),
        ('valens','Aqueduct of Valens',geo.water_bridge,22,'B'),
        ('lykos','Lykos valley and outflow',geo.lycus,24,'D'),
    ]:
        path(key,name,[local(*p) for p in route],radius,grade,'geography')
    for i, (name, route) in enumerate(geo.main_routes):
        path(('regia','mese','golden-branch','northwest-branch')[i],name,
             [local(*p) for p in route],(13,14,11,11)[i],'C','main_routes')
    for k,p in geo.gates.items():
        rect('wall-gate-'+str(k),'Land wall passage '+str(k),local(*p),102,96,-33.5,
             'C','gate_indices')

    # Keys follow the city study names, with explicit labels for ambiguous
    # identifications. The grades concern location, never an exact boundary.
    sacred = {
        'Hagia Sophia': ('sophia','A','Q12506'),
        'Hagia Eirene': ('eirene','A','Q736676'),
        'Holy Apostles': ('apostles','B','Q586568'),
        'Pantokrator': ('pantokrator','A','Q197094'),
        'Sergios and Bakchos': ('sergios','A','Q1144576'),
        'Stoudios': ('stoudios','A','Q1551419'),
        'Chora': ('chora','A','Q849489'),
        'Pammakaristos': ('pammakaristos','B','Q1420984'),
        'Myrelaion': ('myrelaion','A','Q2305473'),
        'Church of the Lips monastery': ('lips','A','Q2424612'),
        'Pantepoptes?': ('pantepoptes','C','Q2410449'),
        'Theotokos at Blachernae': ('blachernae-church','B','Q1069807'),
        'St George at Mangana': ('george','C','Q3320332'),
        'Gül site': ('gul','C','Q2334536'),
        'Kalenderhane site': ('kalenderhane','C','Q1758501'),
        'Orphanage of St Paul': ('orphanage','C','Q135430422'),
    }
    for name,x,y,a,kind,s in geo.sacred:
        key,grade,qid = sacred[name]
        w,d = {'sophia':(146,108),'apostles':(158,135),'pantokrator':(119,119),
               'eirene':(123,87),'octagon':(81,64),'basilica':(85,73)}.get(kind,(70,61))
        p = local(*geo.pos(x,y,a,-15*s if kind in ('sophia','eirene','basilica') else -4,0))
        add(key,name,local(x,y),_rect(*p,w*s,d*s,a-33.5),'rectangle',grade,qid,
            'existing' if key=='sophia' else 'reserve')
    for name,x,y,w,d,a in geo.reservoirs + geo.forums + geo.palaces:
        group = 'Cistern of ' if name in ('Aetius','Aspar','Mocius') else (
            'Palace of ' if name in ('Blachernae','Boukoleon') else 'Forum of ')
        grade = 'C' if name in ('Bous','Blachernae') else 'B'
        rect(name.lower(),group+name,local(x,y),w+24,d+24,a-33.5,grade,'geography')

    for key, name, qid, w, d, yaw, grade in [
        ('golden-gate','Golden Gate','Q592270',139,119,0,'A'),
        ('goths','Column of the Goths','Q2887370',55,55,-27,'A'),
        ('leo','Column of Leo area','Q24934913',88,76,-13,'C'),
        ('mangana-palace','Mangana palace remains','Q135429917',103,88,-13,'C'),
        ('sampson','Hospice of Sampson','Q138527863',58,53,-4,'C'),
        ('magnaura','Magnaura area','Q2630180',82,56,-4,'C'),
        ('basilica','Basilica and cistern','Q216511',164,94,-15,'B'),
        ('philoxenos','Binbirdirek cistern','Q2728644',88,83,-21,'B'),
        ('theodosius-cistern','Theodosius cistern','Q3150393',66,55,-21,'B'),
        ('antiochos','Antiochos and St Euphemia','Q1997570',83,82,5,'B'),
        ('lausos','Lausos attribution','Q1997580',89,93,5,'C'),
        ('theodosius-column','Column of Theodosius','Q139420810',52,52,-21,'C'),
        ('peribleptos','Peribleptos monastery','Q118581407',93,93,-21,'B'),
        ('polyeuktos','St Polyeuktos remains','Q135429973',101,95,-12,'B'),
        ('boukoleon-harbour','Boukoleon harbour','Q133467995',218,84,-33,'C'),
        ('eleutherios','Theodosian harbour basin','Q3288771',493,244,-33,'C'),
        ('prosphorion','Prosphorion harbour area','Q18210845',188,124,-39,'C'),
        ('neorion','Neorion harbour area','Q18123476',226,120,-18,'C'),
    ]:
        rect(key,name,local(*geo.site(qid)),w,d,yaw,grade,qid)
    # Independently flagged archaeological buffers. The metres below
    # protect potential work areas, including uncertain underground sites.
    for key,name,qid,side,grade in [
        ('seyh-suleyman','Şeyh Süleyman site','Q8082507',52,'B'),
        ('krisei','St Andrew in Krisei area','Q608787',90,'C'),
        ('vefa','Vefa Kilise Camii','Q246275',64,'B'),
        ('zeyrek-cistern','Zeyrek cistern','Q116142628',94,'B'),
        ('hirami','Hirami Ahmet Paşa site','Q1572506',46,'B'),
        ('sancaktar','Sancaktar Hayrettin site','Q514563',50,'B'),
        ('gulhane-ruins','Botanical garden ruins','Q135429361',66,'E'),
        ('hodegon','Possible Hodegon site','Q3407358',92,'E'),
        ('mangana-east','Mangana eastern ruins','Q135429377',92,'C'),
        ('mangana-cistern','Mangana cistern area','Q135430023',92,'C'),
    ]:
        rect(key,name,local(*geo.site(qid)),side,side,0,grade,qid)
    region('julian','Harbour of Julian',local(-1132,540),
           [local(*p) for p in [(-1275,437),(-1161,418),(-1045,443),(-957,516),(-951,659),
                                (-1120,657),(-1275,558)]],'D','marmara')
    return tuple(records.values()), STRtree(shapes)


_grid = lru_cache(maxsize=1)(_register)


def reservations():
    """Independent records with a closed polygon and xmin,ymin,xmax,ymax extent."""
    return tuple(dict(record) for record in _grid()[0])


def site(key):
    """Return a copy of just one record, indexed by its stable id."""
    for record in _grid()[0]:
        if record['id'] == key:
            return dict(record)
    raise KeyError(key)


def _hits(geom, distance):
    if not isfinite(distance) or distance < 0. or geom.is_empty or not geom.is_valid:
        raise ValueError('Expected a valid footprint and a finite, nonnegative margin')
    return _grid()[1].query(geom, predicate='dwithin', distance=distance)


def clear(x, y, radius=0.):
    """True if no reserve touches this point or its circular footprint."""
    return len(_hits(Point(x,y),radius)) == 0


def clear_polygon(points, padding=0.):
    """Check an entire building, yard or lot, including overhanging corners."""
    return len(_hits(Polygon(points),padding)) == 0


def clear_path(points, radius=0.):
    """Check a whole street, with radius equal to the street's half-width."""
    return len(_hits(LineString(points),radius)) == 0


def conflicts(points, padding=0.):
    """Identify protected sites touching a proposed polygon for QA."""
    rows = _grid()[0]
    return tuple(rows[j]['id'] for j in sorted(_hits(Polygon(points),padding)))
