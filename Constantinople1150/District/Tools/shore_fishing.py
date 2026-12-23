"""Day work at First Hill's fishing landing. Distances in local shore metres.

The campaign colour and geometry overlays stay entirely out of the source city.
Temporary model numbers are internal to this bake, see install().
"""
from math import sin,cos,pi,tau
import json
import struct

from city_cast import NET,CATCH,role
from mason import Frame
from monastery_craft import tube
from shore_plan import GATE,YAW,WHARF,shore
from shore_fishing_crew import MODELS,library
import shore_fishing_gear as gear
import stonework as sw

# Model +Y in the street rig runs towards the boat along shore +U.
# Feet sit on the existing timber and ashlar proxies. Keep the two
# hauling stations either side of the existing skiff review stop.
PIER=-.009
PAVING=-.012
HAUL=(21.642,37.59,PIER)
MEND=(21.642,40.44,PIER)
BOARD=(28.03,25.93,PAVING)
WORKERS=(
    ('FH_FishHauler','haul',HAUL,.166),
    ('FH_FishMender','mend',MEND,.353),
    ('FH_FishSorter','grade',BOARD,.039))
# Stock in, stock out on the inside edge of the pier. Keep the boat
# arrival and the ordinary walking line at U=19.84...20.4 clear.
CIRCUIT=((19.28,37.59,PIER,5.8),(19.25,33.06,PIER,0.),(19.23,29.55,PIER,0.),
         (19.33,27.91,PAVING,0.),(20.23,26.31,PAVING,0.),(22.31,25.31,PAVING,0.),
         (24.39,25.12,PAVING,0.),(26.88,25.17,PAVING,6.3),(25.77,25.51,PAVING,0.),
         (23.71,25.83,PAVING,0.),(21.06,26.14,PAVING,0.),(19.55,27.23,PAVING,0.),
         (19.23,29.55,PIER,0.),(19.25,33.06,PIER,0.))


def point(u,v,h,*dwell):
    return (*shore(u,v),WHARF+h,*dwell)


def sea_net(p):
    # The moving hand line meets this fixed rail exactly at Y=.719
    # and Z=.949. Both lower corners are secured. At night the unused
    # net remains hanging over its own spar when the crew goes home.
    for k,(u,v,h) in enumerate((HAUL,MEND)):
        f=p.sub(u,v,h,-90)
        f.rod('Cedar',(-.569,.719,.949),(.569,.719,.949),.031,n=12,c=.68)
        for s in (-1,1):
            a=s*.468
            f.rod('Wood',(a,.719,-.008),(a,.719,.981),.039,n=10,c=.61)
            for z in (.83,.856,.882):
                f.drum('Rope',a,.719,z,.046,.016,n=10,c=.78)
            f.rod('Iron',(a,.719,.977),(a,.719,.998),.033,n=10,c=.62)
        depth=1.59 if not k else 1.32
        def edge(t,w):
            belly=sin(t*pi)
            return (.72*(t-.5)*(1.+.52*w),
                    .719+.376*w+.073*sin(w*pi)+.018*w*sin(t*tau),
                    .949-depth*w-.176*w*belly-.029*w*sin(3*pi*t))
        gear.net(f,edge,14,26,.0029,.0083,.63)
        for i in range(7):
            gear.sinker(f,edge((i+.5)/7,1.))
        # A curved float line just forward of the edge, hooked up to dry.
        def heading(t):
            a,b,c=edge(t,.15)
            return a,b+.012,c
        tube(f,'Rope',[heading(i/16.) for i in range(17)],.008,6,.72)
        for i in range(5):
            gear.cork(f,heading((i+.5)/5))
        for s in (0,1):
            a,b,c=edge(s,1.)
            tube(f,'Rope',[(a,b,c),(a,.977,c-.216),(a,.735,c-.303)],.007,6,.58)


def bench(p,q):
    # A short, split-level sorting bench. The board and basket bottom
    # share a support while the catch clears both rims during transfer.
    f=p.sub(*BOARD,-90)
    g=q.sub(*BOARD,-90)
    for x in (-.713,.713):
        for y in (.382,.861):
            f.box('Cedar',x,y,-.018,.091,.091,.758,.008,c=.646,grain=3)
            g.box('Collision',x,y,-.02,.1,.1,.757)
        f.box('Wood',x,.62,.171,.082,.542,.075,.008,c=.694,grain=2)
        f.beam('Cedar',(x,.366,.186),(x,.855,.73),.067,.054,c=.64)
    for y in (.382,.861):
        f.box('Cedar',0,y,.678,1.49,.071,.051,.007,c=.74,grain=1)
    for j in range(4):
        f.slab('Wood',0,.375+j*.165,.79,1.612,.162,.069,.007,c=.62+.054*(j%3),grain=1)
    g.box('Collision',0,.622,.676,1.592,.63,.118)
    f.slab('Cedar',-.337,.554,.868,.718,.477,.077,.012,c=.71,grain=1)
    g.box('Collision',-.337,.554,.79,.718,.477,.078)
    f.box('Wood',-.676,.57,.863,.042,.464,.032,.004,c=.81)
    for i in range(3):
        gear.fish(f.sub(-.516,.419+.105*i,.89-i*.001,3+176*(i%2)),.232,89,detail=i!=1)
    # Secondary load under the table and a receiving basket in reach.
    gear.basket(f.sub(.258,.545,.79,88))
    gear.basket(f.sub(.185,.703,.009,-9),loaded=None)
    gear.basket(f.sub(-.321,.634,.009,12),light=True)
    # The returning porter faces two spare creels, clear of the arrival line.
    for y,a in ((38.64,18.),(39.15,-26.)):
        gear.basket(p.sub(19.06,y,PIER,a,.97))
        q.drum('Collision',19.06,y,PIER-.02,.203,.268,n=12)
    f.rod('Cedar',(-.59,.893,.817),(-.32,.892,.817),.022,c=.82,n=9)
    f.rod('Iron',(-.32,.892,.817),(-.041,.891,.819),.009,c=.63,n=7)
    for x in (-.713,.713):
        for y in (.382,.861):
            f.drum('Iron',x,y,.789,.012,.004,8,c=.62)


def cameras():
    rows=(('FishingLanding',19.86,41.81,PIER,-13.,-69.,72.),
          ('FishingHeave',20.38,36.24,PIER,-16.,43.,62.),
          ('FishingNeedle',21.825,42.1,PIER,-15.,-83.,65.),
          ('FishingCreel',20.73,30.24,PIER,-9.,111.,63.),
          ('FishingBoard',29.99,24.68,PAVING,-16.,145.,65.))
    return [sw.stop(label,*point(x,y,z),pitch,YAW+yaw,3.4)+[fov]
            for label,x,y,z,pitch,yaw,fov in rows]


def build(street):
    """Run at the end of generic casting. The vineyard can add its own route."""
    gear.materials()
    old=len(street.world['people'])
    for idx,name in enumerate(MODELS):
        assert name not in street.models
        street.models[name]=old+idx
    for name,job,pos,phase in WORKERS:
        street.add('Porters',job,name,[point(*pos)],facing=YAW,sun=True,clearance=.31)
        route=street.visits.visits[-1]
        struct.pack_into('<ff',route,20,1.,phase)
        struct.pack_into('<ff',route,32,1.,0.)
        role(street.visits,NET)
    street.add('Porters','catch','FH_FishCarrier',[point(*p) for p in CIRCUIT],sun=True,clearance=.323)
    role(street.visits,CATCH)
    struct.pack_into('<f',street.visits.visits[-1],36,CIRCUIT[0][3])
    for name,make in (('Net',sea_net),('Board',None)):
        p=Frame(sw.Piece('FH_Fishing'+name,df=False))
        if make:
            make(p)
        else:
            q=Frame(sw.Piece('FH_FishingBoardBody','Proxy'))
            bench(p,q)
            q.mesh.save(at=(*GATE,WHARF),yaw=YAW)
        p.mesh.save(at=(*GATE,WHARF),yaw=YAW,limit=88.)
    views=cameras()
    sw.inspection('FisherViews',views)
    markers={job:point(*loc) for _,job,loc,_ in WORKERS}
    markers.update(load=point(*CIRCUIT[0][:3]),deliver=point(*CIRCUIT[7][:3]))
    result=dict(workers=4,area='Mangana east timber pier and sorting board',
                markers=markers,cameras=views)
    import shore_fishing_hut
    result['household']=shore_fishing_hut.build(street)
    street.world['fishing']=result
    return result


def cast_boundary(raw,people):
    # Ordinary residents have 3 clips, the visitor has 6 and every
    # household at the end has 5. APassers verifies the contiguous suffix.
    magic,n,first=struct.unpack_from('<3i',raw)
    if magic!=115078 or n!=len(people) or not 0<first<n:
        raise ValueError('Recheck the street animation format')
    end=12
    for row in people[:first]:
        bones,stride=struct.unpack_from('<if',raw,end)
        assert bones==row['bones'] and stride>0
        end+=8
        for _ in range(6 if row['key']=='Wayfarer' else 3):
            frames,duration=struct.unpack_from('<if',raw,end)
            assert 2<=frames<=1024 and duration>0
            end+=8+frames*bones*28
    assert end<len(raw)
    return first,end


def remap(folder,world,index):
    """Renumber models, never the visit IDs used for home schedules or torches."""
    def patch(raw,offset):
        original=struct.unpack_from('<i',raw,offset)[0]
        struct.pack_into('<i',raw,offset,index(original))
    visits=folder/'Visits.regiapath'
    routes=bytearray(visits.read_bytes())
    assert struct.unpack_from('<ii',routes)==(115081,world['population'])
    cursor=8
    for _ in range(world['population']):
        patch(routes,cursor)
        cursor+=44+20*struct.unpack_from('<i',routes,cursor+12)[0]
    assert struct.unpack_from('<i',routes,cursor)[0]==sum(m['key'].startswith('Lane_') for m in world['people'])
    sw.writebytes(visits,routes)
    meta=world['scenicPopulation']
    path=folder/meta['file']
    scenic=bytearray(path.read_bytes())
    magic,groups=struct.unpack_from('<ii',scenic)
    assert magic==115091 and meta['sha256']==sw.digest(scenic)
    cursor=8
    for _ in range(groups):
        pts,actors=struct.unpack_from('<ii',scenic,cursor)
        cursor+=20+12*pts
        for _ in range(actors):
            patch(scenic,cursor)
            cursor+=20
    assert cursor==len(scenic)
    sw.writebytes(path,scenic)
    meta['sha256']=sw.digest(scenic)
    activity=folder.parent/'Activity.json'
    report=json.loads(activity.read_bytes())
    for visit in report['residents']:
        visit['model']=index(visit['model'])
    sw.emit(activity,report)
    return sw.digest(routes)


def install(world,source):
    """Join the cut after campaign_people.residents() and scenery()."""
    if source.resolve()==sw.DATA.resolve():
        raise ValueError('A campaign overlay is required')
    people=world['people']
    old=len(people)
    raw=(source/world['motions']).read_bytes()
    first,split=cast_boundary(raw,people)
    # Both the vineyard and the market route opt in independently.
    activity=json.loads((sw.DATA.parent/'Activity.json').read_bytes())
    used={r['model'] for r in activity['residents']}
    selected={old+i:name for i,name in enumerate(MODELS) if old+i in used}
    names=tuple(selected.values())
    assert names[:4]==MODELS[:4]
    models,clips=library(sw.DATA,names)
    # Splice the resident brothers at the same boundary. Keep the fishing
    # model index specific to the shore, including the driver's identity.
    crew_count=len(models)
    abbey=world.get('monastery',{}).get('brothers')
    if abbey:
        from monastery_brothers import library as robe, MODELS as BROTHERS
        ids=range(old+len(MODELS),old+len(MODELS)+len(BROTHERS))
        assert set(ids)<=used
        selected.update(zip(ids,BROTHERS,strict=True))
        guests,tracks=robe(sw.DATA)
        assert tuple(row['key'] for row in guests)==BROTHERS
        abbey['models']={name:first+crew_count+i for i,name in enumerate(BROTHERS)}
        models+=guests
        clips+=tracks
    # The boat crew have no land route. The fleet organises its own poses
    # at the thwarts and releases them with the scene. Preserve every
    # permanent household and the existing shore/abbey model indices.
    if 'FH_BoukoleonPacket' in sw.mesh_records:
        from boukoleon_ships_crew import rowers
        sailors,strokes=rowers(sw.DATA)
        models+=sailors
        clips+=strokes
    n=len(models)
    replacements={temp:first+k for k,temp in enumerate(selected)}
    def index(i):
        assert 0<=i and (i<old or i in replacements)
        if i>=old:return replacements[i]
        return i+n if i>=first else i
    result=world['fishing']
    result['visitsSha256']=remap(sw.DATA,world,index)
    people[first:first]=models
    world['motions']='FH_Fishing.regiaanim'
    header=struct.pack('<3i',115078,old+n,first+n)
    merged=b''.join((header,memoryview(raw)[12:split],clips,memoryview(raw)[split:]))
    sw.writebytes(sw.DATA/world['motions'],merged)
    keys={k for rec in models for k in rec['materials']}
    keys.update(k for name,rec in sw.mesh_records.items()
                if name.startswith('FH_Fishing') for k in rec['materials'])
    for k in sorted(keys):
        if k not in world['materials']:
            world['materials'][k]=sw.surfaces[k]
    result.update(models={m['key']:first+j for j,m in enumerate(models[:crew_count])},
                  firstHousehold=first+n,motionSha256=sw.digest(merged))
    return result
