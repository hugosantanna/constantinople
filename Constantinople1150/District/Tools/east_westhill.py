"""Service yards below the Hippodrome in the First Hill surface overlay.

The street and the western grove are inherited survey connections. All bays,
their trades and the foot traffic here are interpretive. See EastWestHill.md.
"""
import stonework as sw
from east_westhill_trade import fit
from east_westhill_yards import display,court
from palace_mason import pair
from east_westhill_site import UPPER, PRESS, BREAD, COOPER, CLOTH, STAIRS, pave, trail_line
from east_westhill_houses import BAYS, BY_NAME, shell


CAMERAS = {
    'HillFromSea': ((-16.,679.,14.),(-80.74,557.,-4.37),63),
    'HillFromStands': ((-126.5,493.,15.12),(-63.3,562.7,-5.23),68),
    'HillEaves': ((-97.63,485.39,UPPER+1.671),(-103.85,503.42,UPPER+2.06),74),
    'HillWheelwright': ((-100.72,504.17,UPPER+1.621),(-105.3,500.675,UPPER+1.247),71),
    'HillLoom': ((-100.354,530.636,UPPER+1.682),(-106.215,530.176,UPPER+1.367),73),
    'HillHoops': ((-98.156,546.237,UPPER+1.666),(-101.411,551.07,UPPER+1.053),62),
    'HillReedShade': ((-98.491,518.317,UPPER+1.687),(-94.875,523.044,UPPER+1.226),67),
    'HillLongStair': ((-96.64,563.0,UPPER+1.689),(-93.74,598.33,-7.16),73),
    'HillPress': ((-73.271,541.827,PRESS+1.681),(-68.501,532.129,PRESS+2.38),78),
    'HillFruit': ((-45.413,538.621,BREAD+1.617),(-47.884,532.31,BREAD+1.077),62),
    'HillGarden': ((-40.472,566.11,-9.218),(-41.86,550.71,-4.867),71),
    'HillTwine': ((-95.293,618.23,COOPER+1.649),(-89.77,611.347,COOPER+1.759),71),
    'HillSailmakers': ((-72.86,619.41,CLOTH+1.666),(-57.292,610.291,CLOTH+2.367),78),
    'HillSailcloth': ((-53.2,618.33,CLOTH+1.671),(-58.417,622.329,CLOTH+2.113),73),
    'HillCartRoad': ((-78.318,652.,-13.68),(-70.547,616.937,-8.241),71),
}


def arbour():
    """One shared turn into the vineyard aisle and actual picking position."""
    from math import ceil,dist
    from district_land import ground_z
    from east_westwood_vines import PICKING

    path = [(-45.772,539.746,BREAD),(-43.463,543.372,BREAD),*STAIRS['vineyard']]
    path.extend(t for t in trail_line('vines')[1:] if t[1]<570.7)
    points = []
    for a,b in zip(PICKING,PICKING[1:]):
        n = ceil(dist(a,b)/1.24)
        points.extend(((1.-j/n)*a[0]+(j/n)*b[0],(1.-j/n)*a[1]+(j/n)*b[1]) for j in range(n))
    points.append(PICKING[-1])
    heights = ground_z(*zip(*points))
    return path+[(x,y,float(z)) for (x,y),z in zip(points,heights)]


def walks():
    """Two survey ties and a continuous circuit with a branch into each row."""
    a = (-96.6,541.,UPPER)
    b = (-96.6,617.,COOPER)
    c = (-73.5,617.,CLOTH)
    f = STAIRS
    loom,oil,canvas = (BY_NAME[key] for key in ('Loom','Oil','Canvas'))
    return {
        'HillCartRoad':[
            *trail_line('grove'),*f['gate'][1:],(-98.5,529.,UPPER),
            (-96.6,536.,UPPER),a,*f['long'],b,*f['rope'],c,
            *f['towardsSea'],*trail_line('road')[1:]],
        'HillWorkshopCircuit':[
            a,*f['press'],*f['bread'],(-43.,541.,BREAD),*f['vineyard'],
            *trail_line('vines')[1:-1],*f['returnSteps'],(-44.,617.,CLOTH),
            c,*reversed(f['rope']),b,*reversed(f['long']),a],
        'HillWeaver':[
            (-98.5,516.12,UPPER),(-108.32,516.12,UPPER),
            (-113.76,516.12,UPPER),(-99.35,516.12,UPPER),
            (-99.35,530.65-loom.aisle,UPPER),loom.point(loom.aisle,1.16),
            loom.point(loom.aisle,-2.19)],
        'HillGrapeArbour':arbour(),
        'HillOil':[
            (-67.32,541.,PRESS),oil.point(oil.aisle,7.27),
            oil.point(oil.aisle,1.),oil.point(oil.aisle,-2.167)],
        'HillSailmaker':[
            c,canvas.point(canvas.aisle,5.93),canvas.point(canvas.aisle,.825),
            canvas.point(canvas.aisle,-2.14)],
    }


def programme(post,go):
    """Daily deliveries, conversation and the two lamp rounds after dusk.

    east_work supplies return paths, waiting times, activity roles and the
    night equipment. Keep these stations in the same frame as their tools.
    """
    ward = 'Workshop row'

    def seller(key,job,model,talk=False):
        stall = BY_NAME[key]
        post(ward,job,model,*stall.point(stall.table,-1.021),stall.at[3]+90.,talk=talk)

    def buyer(key):
        stall = BY_NAME[key]
        return stall.point(stall.table,1.526)

    seller('Reins','sort leather for new reins','Seller')
    seller('Wheel','estimate a replacement hub','CrewForeman',True)
    seller('Oven','offer the last round loaves','BreadSeller',True)
    lot = BY_NAME['Loom']
    post(ward,'check a loose heddle','Spinner',*lot.point(.984,-3.236),-95.)
    seller('Table','portion the stew','Cook')
    lot = BY_NAME['Hoops']
    post(ward,'dress the spare cask rings','DockCooper',*lot.point(lot.table,2.646),0.,work=True)
    post(ward,'sweep away the plane shavings','YardSweep',-99.64,513.683,UPPER,69.,work=True)
    go(ward,'carry the tally between workrooms','Clerk',[
        (-98.069,488.504,UPPER),(-97.813,495.814,UPPER),(-97.187,501.494,UPPER),
        (-97.862,518.181,UPPER),(-97.733,530.814,UPPER),(-97.404,535.093,UPPER)],lamp=True)
    go(ward,'bring bread to the cook','BreadBuyer',[
        buyer('Oven'),(-100.466,523.781,UPPER),(-99.304,526.846,UPPER),
        (-99.635,538.847,UPPER),(-100.721,541.294,UPPER),buyer('Table')])
    go(ward,'collect cut wood for the cart','BalePorter',[
        buyer('Wheel'),(-100.864,498.514,UPPER),(-99.532,500.846,UPPER),
        (-99.485,506.944,UPPER),(-100.803,507.073,UPPER),buyer('Beam')])

    ward = 'Press yards'
    seller('Oil','measure an oil delivery','Steward')
    seller('Press','ask for an empty flask','Guest',True)
    seller('Fruit','sell the orchard windfalls','GardenMatron',True)
    go(ward,'fetch water for the press','WaterCarrier',[
        (-51.247,541.951,BREAD),(-53.,541.697,BREAD),(-58.,541.697,PRESS),
        (-61.578,541.798,PRESS),(-68.016,540.268,PRESS),
        (-69.071,536.402,PRESS),buyer('Press')])
    go(ward,'choose fruit and a bowl','Widow',[
        buyer('Fruit'),(-50.17,536.307,BREAD),(-48.167,537.364,BREAD),
        (-41.387,537.023,BREAD),(-39.041,536.01,BREAD),buyer('Pots')])
    go(ward,'check the fruit above the vines','Gardener',arbour())

    ward = 'Sailmakers'
    seller('Canvas','measure cloth for the long seam','Cloth')
    lot = BY_NAME['Dye']
    post(ward,'watch a dyepot cool','Dyer',*lot.point(1.129,-3.119),-27.)
    seller('Pitch','inspect a broken mallet','CrewSetter')
    seller('Coils','compare rope lengths','CourierClerk',True)
    go(ward,'light the sail loft','Wayfarer',[
        (-94.816,616.689,COOPER),(-83.,616.287,COOPER),(-77.,616.287,CLOTH),
        (-68.673,616.105,CLOTH),(-61.173,615.974,CLOTH),(-50.106,616.561,CLOTH)],lamp=True)
    go(ward,'bring a wool bale up from the lane','BalePorter',[
        *reversed(trail_line('road')[1:10]),*reversed(STAIRS['towardsSea']),
        (-73.197,621.268,CLOTH),(-70.438,618.813,CLOTH)])
    go(ward,'take a measured piece to the mender','Spinner',[
        buyer('Dye'),(-60.624,613.347,CLOTH),(-59.106,614.539,CLOTH),
        (-53.258,614.641,CLOTH),(-51.43,614.227,CLOTH),buyer('Pitch')])


def build(world):
    """Run after east_grove so both local fig models can be instanced."""
    before = set(sw.mesh_records)
    start = len(sw.chunks)
    lamps = len(sw.lights)
    pave(BY_NAME.values())
    for row,lots in BAYS.items():
        with pair('WestHill'+row) as (p,q):
            for lot in lots:
                front,solid = p.sub(*lot.at),q.sub(*lot.at)
                shell(front,solid,lot)
                fit(front,solid,lot)
                display(front,solid,lot)
            court(p,q,row)
    added = set(sw.mesh_records)-before
    return dict(shops=len(BY_NAME),models=len(added),placements=len(sw.chunks)-start,
                lamps=len(sw.lights)-lamps,
                triangles=sum(sw.mesh_records[k]['triangles'] for k in added),
                walks=walks(),cameras=CAMERAS)
