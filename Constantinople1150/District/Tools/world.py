"""Build the connected walking district from metric sources."""
from vaulting import *
from grove import nursery,precinct_gardens
from lanes import residential
from market import west_market
from courts import craftsmen
from college import college
from eastern import eastern
from panorama import panorama
from baptism import baptism
from scholars import secretariat,letter_walks
from verger import southern
from palace import palace
from weaving import silk_trade
from workshops import workshops
from occupied import occupation
from bakehouse import bakery
from bema import bema
from ambo import ambo
from fireside import home
from domestic import residence
from rooflines import skyward
from assembly import population
from street import simple_floor,line,first_shops,routes
from transfer import bay
import time,os
SLABS=OUT/'Stages'
SLABS.mkdir(exist_ok=True)
def savepoint(key):
    # Explicitly hold selected earlier work fixed for quick layout trials.
    from plots import REQUESTS,PARCELS
    emit(SLABS/(key+'.json'),dict(surfaces=surfaces,meshes=mesh_records,actors=chunks,lights=lights,lots=REQUESTS,parcels=PARCELS))
def restore(key):
    cache=json.loads((SLABS/(key+'.json')).read_text('utf-8'))
    changed=[]
    for name,meta in cache['meshes'].items():
        info=meta.copy();sig=info.pop('hash')
        file=DATA/(name+'.regia')
        if not file.exists() or not matches_piece(name,info,file.read_bytes(),sig):
            from joins import restore_raw
            if not file.exists() or not restore_raw(name,sig,info):changed.append(name)
    if changed:raise ValueError('Saved meshes changed for '+str(changed)+'. Rebuild the affected prefix.')
    mesh_records.update(cache['meshes'])
    surfaces.update(cache['surfaces'])
    chunks.extend(cache['actors'])
    lights.extend(cache['lights'])
    from plots import REQUESTS,PARCELS
    if cache.get('villas'):raise ValueError('Rebuild from Gardens for the new parcel system')
    REQUESTS.extend(cache.get('lots',[]))
    PARCELS.extend(cache.get('parcels',[]))
    print('Loaded',key,len(chunks),'placements from',len(mesh_records),'models.',flush=True)
def zone(*tasks):
    for task in tasks:
        t=time.monotonic()
        task()
        print(task.__name__,round(time.monotonic()-t,2),'s',len(mesh_records),'assets',len(chunks),'instances',flush=True)
def street():
    line();first_shops(True);routes()
def mangana_grove():
    from grove_village import build
    build()


def world():
    from dwellings import build_streets
    from headland import headland
    from porter_court import court_walks
    from shore import build as coast
    from galata import galata
    from district_land import build as peninsula
    from landmark_models import build as landmarks
    from landmark_atlas import write as atlas
    from quarters import build as quarters
    from forum_squares import build as forums
    from paving_crew import build as street_repairs
    from mangana_repairs import build as tower_repairs
    from blachernai_works import build as wall_repairs
    from italian_quays import build as quays
    from district_surfaces import register, buildings
    from plots import PARCELS
    stages={
        'Material':(external,make_goods,fixtures,bay,simple_floor),
        'Mese':(street,),
        'Forecourt':(build_forum,precinct),
        'WestFront':(narthex,),
        'Flanks':(lower_plan,galleries),
        'Church':(upper_church,),
        'Gardens':(nursery,precinct_gardens),
        'Lanes':(residential,),
        'Market':(west_market,),
        'Crafts':(craftsmen,),
        'North':(college,),
        'East':(eastern,),
        'Distant':(panorama,),
        'Font':(baptism,),
        'Letters':(secretariat,letter_walks),
        'Southern':(southern,),
        'Palace':(palace,),
        'Silk':(silk_trade,),
        'Workshops':(workshops,),
        'Occupation':(occupation,),
        'Bakehouse':(bakery,),
        'Bema':(bema,),
        'Ambo':(ambo,),
        'Home':(home,),
        'House':(residence,),
        'Rear':(skyward,),
        'Headland':(headland,),
        'Shore':(coast,),
        'Galata':(galata,),
        'Peninsula':(peninsula,),
        'Blocks':(build_streets,),
        'Landmarks':(landmarks,),
        'ForumSquares':(forums,),
        'Finishes':(register,),
        'Worksites':(street_repairs,tower_repairs,wall_repairs),
        'ItalianQuays':(lambda:quays(contacts=True),),
        'Quarters':(quarters,),
        'ManganaGrove':(mangana_grove,),
    }
    atlas(OUT)
    prefix=os.environ.get('REGIA_REUSE','')
    if prefix and prefix not in stages:raise ValueError('Unknown milestone '+prefix)
    for key,tasks in stages.items():
        if prefix:
            if key==prefix:
                restore(key)
                prefix=''
            continue
        zone(*tasks)
        savepoint(key)
    court_walks()
    from square import furniture
    furniture()
    from wearing import street_finish
    zone(street_finish)
    from breeze import weather
    weather()
    from firebrands import build as brands,views as torch_views
    brands()
    torch_views()
    from mosaic import clerestory
    clerestory()
    # Stands read the current walkable surface, including on the very
    # first bake and after moving an architectural support.
    from assembly import survey_before_guides
    survey_before_guides()
    from places import stands
    stands()
    # The four colonnades around the Augustaion meet on shared corner
    # columns. Build a single shaft at each intersection, with one capital.
    # Join classification needs the clay and wicker materials on fixed
    # wares before it inspects the adjacent architectural triangles.
    from wares import library
    book=library()
    from joins import apply
    corners=set()
    def unique_post(row):
        if row[0] not in ('CivicPale','CivicGreen'):return True
        key=tuple(row[1:4]+row[5:8])
        if key in corners:return False
        corners.add(key)
        return True
    chunks[:]=[row for row in chunks if unique_post(row)]
    apply(dict(meshes=mesh_records,actors=chunks,materials=surfaces))
    buildings()
    from courtyard import residents_wares
    from market_sounds import sounds
    residents_wares(book)
    from upper_trade import goods
    goods(book)
    from dockstock import stock as stock_landing
    stock_landing(book)
    from produce import stock
    stock(book)
    sounds()
    from scenic_population import build as scenic_population
    cast=population(os.environ.get('REGIA_RESIDENTS')=='1')
    cast['scenicPopulation']=scenic_population(cast,mesh_records)
    # Daylight from the open fronts of the street's shops. It only adds lamps.
    from shops_light import daylight
    daylight()
    # Light that bounces in the bakery's room by day. It only adds lamps.
    from mese_room_fill import bounce
    bounce()
    # First Hill still uses finishes and goods of the bakery's first version.
    from bakehouse import hand_on
    publish(streetFrame(None).pt(-47.,1.,0.),(4,-14),(-35,-71),
            dict(cast,parcels=PARCELS,wares=book,materials=hand_on(cast['people'])))
if __name__=='__main__':world()
