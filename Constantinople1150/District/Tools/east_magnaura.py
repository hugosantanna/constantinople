"""Magnaura, the administrative streets and the eastern galleries.

Campaign-only additive architecture. The chamber, garden sequence and the
less formal way down are a design interpretation. See Docs/EastMagnaura.md.
"""
from math import cos, radians, sin

import east_magnaura_lane as lane
import east_magnaura_hall as hall
import east_magnaura_work as work
import east_magnaura_galleries as galleries
from east_magnaura_galleries import EAST, GALLERY, SOUTH, YARD
from east_magnaura_hall import AUDIENCE, AXIS, BATH
from east_magnaura_work import OFFICE, MIDDLE, LOWER, COURTYARD

WEST=(106.,AXIS,-7.47)
LANE=(106.,246.,-8.47)
STORES=(106.,317.,-9.74)

# The three retained buildings in ShoreStructures, the old street at the
# north boundary and the original tree rows outside the work are untouched.
PARCELS=(
    (113.2,161.,119.,313.71),(119.,168.5,129.62,188.5),
    (119.,188.5,126.6,198.36),(119.,208.21,126.43,219.8),
    (119.,220.473,130.,238.44),(119.,254.19,129.31,280.31),
    (119.,285.57,124.87,307.62),(106.76,267.,113.2,283.21),
    (215.275,161.,219.725,169.),
    (106.,199.7,127.,205.9),(127.,190.54,172.75,215.06),
    (168.72,215.06,172.75,225.),(172.75,181.,212.,225.),
    (169.,225.,172.86,232.4),(106.,242.67,144.,249.33),
    (144.,232.4,193.,257.06),(166.,257.06,193.,275.8),
    (177.69,275.8,184.31,284.5),(193.,242.62,201.,249.38),
    (201.,230.,211.2,281.),(211.2,242.8,217.7,249.2),
    (212.,169.,222.,235.),(222.,199.91,225.6,205.69),
    (225.6,172.,235.37,232.),(217.76,235.,221.85,241.),
    (217.7,241.,234.737,307.),(217.7,307.,225.,313.6),
    (106.,313.7,125.,320.3),(125.,282.53,158.25,334.),
    (158.25,313.64,165.,320.36),(165.,284.5,210.,334.),
    (210.,313.6,236.,320.4),(166.58,334.,173.42,349.),
)


def replace_tree(row,models):
    """Remove an old distant tree only if its actual canopy meets a new parcel."""
    key,x,y,z,a,sx,sy,sz=row[:8]
    if not key.startswith('DistantTree') or not (101<x<242 and 154<y<354):
        return False
    lo,hi=models[key]['bbox']
    c,s=cos(radians(a)),sin(radians(a))
    corners=[(x+u*c*sx-v*s*sy,y+u*s*sx+v*c*sy)
             for u in (lo[0],hi[0]) for v in (lo[1],hi[1])]
    left,right=min(u for u,v in corners),max(u for u,v in corners)
    top,bottom=min(v for u,v in corners),max(v for u,v in corners)
    return any(left<x1 and right>x0 and top<y1 and bottom>y0 for x0,y0,x1,y1 in PARCELS)


def build(world):
    import stonework as sw

    existing=len(world['actors'])
    world['actors'][:]=[row for row in world['actors'] if not replace_tree(row,world['meshes'])]
    start=len(sw.chunks)
    hall.build()
    work.build()
    galleries.build()
    lane.build()
    trees=sum(a[0] in ('FigBark','GroveOakCrook','GroveCypressHigh','GroveCypressLean',
                       'GroveCypressFork') for a in sw.chunks[start:])
    return dict(back=lane.NORTH,upper=WEST,westService=LANE,westStores=STORES,south=SOUTH,east=EAST,
                anadendradion=(149.72,AXIS,AUDIENCE),hall=(187.74,AXIS,AUDIENCE),
                bath=(201.758,AXIS,BATH),galleries=(196.,317.,GALLERY),
                distantTreesReplaced=existing-len(world['actors']),treesPlanted=trees)


def walks():
    """Walkable joins and repeatable approaches. The named roads share landings."""
    return dict(
        MagnauraBackLane=lane.path(),
        MagnauraHall=[WEST,(127.,AXIS,AUDIENCE),(149.72,AXIS),(166.14,AXIS),(177.84,AXIS),
                       (187.74,AXIS),(196.161,AXIS),(187.11,AXIS),(179.,AXIS),
                       (179.,195.012),(180.918,195.012),(180.918,188.65),
                       (180.918,195.012),(179.,195.012),(179.,209.333),(171.94,209.333)],
        MagnauraStreets=[(171.94,209.333,AUDIENCE),(171.94,218.37),(170.93,220.41),
                          (170.93,225.),(170.93,232.4,OFFICE),(170.93,246.),(181.,246.),
                          (181.,265.1),(181.,275.8),(181.,284.5,GALLERY),(181.,298.04),
                          (181.,317.),(170.,317.),(170.,334.),(170.,337.68,SOUTH[2]),SOUTH],
        EasternGalleries=[STORES,(125.,317.,YARD),(141.96,317.),(158.25,317.),
                           (165.,317.,GALLERY),(170.,317.),(181.,317.),(196.,317.),(210.,317.),
                           (216.,317.,LOWER),(219.,317.),(222.,317.),(229.4,317.,EAST[2]),EAST],
        MagnauraBath=[LANE,(144.,246.,OFFICE),(170.93,246.),(181.,246.),(193.,246.),
                      (201.,246.,MIDDLE),(211.2,246.),(217.7,246.,LOWER),(219.807,246.),
                      (219.807,241.),(219.807,235.,COURTYARD),(217.6,228.),(217.6,AXIS),
                      (215.,AXIS),(212.,AXIS,BATH),(204.662,AXIS),(199.71,AXIS)],
        EastCouriers=[(219.807,246.,LOWER),(222.091,251.),(222.091,274.),(222.091,307.),
                      (221.976,309.72),(219.,310.89),(219.,317.)],
    )


def add(world,street):
    """Append all eastern jobs through the campaign's existing roster service."""
    start=len(street.records)
    first=len(street.visits.visits)
    torches=len(street.torches)

    def post(area,job,model,x,y,z,angle,day=True):
        street.add(area,job,model,[(x,y,z,0.)],angle,sun=day,clearance=.36)

    def walk(area,job,model,a,b,z,day=True,torch=False):
        street.add(area,job,model,[(*a,z,4.87),(*b,z,7.54)],sun=day,torch=torch,clearance=.38)

    post('West lane','count linen bundles','Cloth',110.201,270.404,-9.011,180.)
    post('West lane','issue a receipt','Clerk',124.514,178.598,-7.406,0.)
    post('Magnaura','receive a delegation','PalaceGuard',171.978,201.127,AUDIENCE,180.,False)
    walk('Magnaura','walk the audience carpet','Clerk',(179.72,201.164),(195.65,201.164),AUDIENCE)
    walk('Magnaura','tend the courtyard basins','WaterCarrier',(132.01,199.498),(165.17,199.498),AUDIENCE)
    post('Magnaura','arrange the despatches','Reader',193.254,191.127,AUDIENCE,-90.)
    post('Magnaura','wait below the peacocks','Guest',188.42,205.464,AUDIENCE,0.)
    walk('Magnaura','inspect the south colonnade','Wayfarer',(134.59,212.82),(164.694,212.82),
         AUDIENCE,False,True)
    post('Magnaura baths','bring the linen','Cloth',206.541,210.242,BATH,90.)
    walk('Magnaura baths','make the lower rounds','Wayfarer',(216.903,177.822),
         (216.903,197.312),COURTYARD,False,True)
    post('Secretariat','sort petitions','Clerk',149.99,236.881,OFFICE,-90.)
    post('Secretariat','count wax tablets','Reader',177.772,236.899,OFFICE,-90.)
    post('Secretariat','wait for the courier','Guest',171.863,248.344,OFFICE,167.)
    walk('Secretariat','deliver letters','Courier',(146.414,244.771),(191.715,244.771),OFFICE)
    walk('Secretariat','carry the office lamp','Clerk',(146.861,247.593),(190.818,247.593),OFFICE,False,True)
    walk('Service street','reach the wash court','Wayfarer',(222.483,252.224),(222.483,299.467),LOWER)
    post('Eastern galleries','price a stone repair','Clerk',194.026,302.093,GALLERY,-90.)
    post('Eastern galleries','tend the open lodge','Gardener',201.548,290.869,GALLERY,-90.)
    walk('Eastern galleries','watch the broken arcade','GardenGuard',(167.378,318.656),
         (207.55,318.656),GALLERY,False)
    post('Eastern stores','check the delivery','Seller',150.801,328.607,YARD,20.)
    walk('Eastern stores','walk the supply court','Wayfarer',(128.938,313.838),(155.872,313.838),YARD)
    records=street.records[start:]
    assert len(street.visits.visits)-first==len(records)
    return dict(count=len(records),day=sum(r['day'] for r in records),
                walking=sum(len(r['points'])>1 for r in records),torches=street.torches[torches:])
