"""Repeatable First Hill art cameras and independent support checks.

These are stills. In particular, the top of the stable roof, the quay wall
and the helicopter-height district views are not pedestrian route evidence.
"""
from collections import Counter
from math import cos, radians, sin
import json
import re

import numpy as np
import stonework as sw
from campaign_mesh import load
from quarters_plan import DOORS


SURVEY = (
    ('MilionEntry','Mese Augustaion'),
    ('HouseViews','Mese Market Porters Weave Dyers Cypress'),
    ('MarketLight','Approach Street Inside Walkup'),
    ('ShoreViews','FromWater Quay Passage Apron Merchant'),
    ('ShopViews','Rope Ledger TheCatch SpiceShop DyeYard'),
    ('WardViews','Lane Colour Dyers'),
    ('StableViews','Arrival Shed Apron Lane'),
    ('HomeViews','Street Open Bakery Counter Oven Room'),
    ('FigViews','FromTheBakery TheWell CrossLane'),
    ('GeorgeViews','West Portal'),
    ('EastHouseViews','StaffRoad FlowerSellers Pergola OrchardDescent LowerStreets EasternWay Ridgeway'),
    ('EastViews','SouthHill UpperGardens GardenArcade SigmaAxis WaterGardens KitchenGarden'),
    ('EastHarbourViews','Post HarbourColumns Shade Quay Harbour Loggias Facade'),
    ('HomeViews','Evening ByFire'),
    ('HouseViews','MeseDark'),
    ('WardViews','Lamps'),
)


# Fixed 1.699 m eye level. Repeat the gate, well and two Cypress approaches
# at dusk to catch clipped washes, bright moss and badly placed lamps.
DETAILS = (
    ('G00Salt', 444.706486, -417.660966, -32.936, -18.6807, 69.9567, 4.8, True, False, 68),
    ('G01Ramp', 442.476398, -409.873366, -32.687818, -10.7123, 155.8342, 2.75, True, False, 78),
    ('G02Gate', 429.698768, -400.079108, -30.986, -18.6771, -177.8539, 2.75, True, False, 76),
    ('G03Bridge', 290.16543, -372.79429, -19.04288, -15.1328, -127.8422, 2.75, True, False, 78),
    ('G04Verge', 417.147732, -303.295465, -30.839764, -22.6921, 81.9577, 2.75, True, False, 78),
    ('G05Trample', 415.680872, -300.24994, -30.831029, -21.0898, 82.2957, 2.75, True, False, 78),
    ('G06Vat', 343.3, -176.65, -23.351476, -24.0278, -51.538, 2.75, True, False, 68),
    ('G07Repair', 335.65, -175.65, -22.645215, -15.2852, -161.7686, 2.75, True, False, 74),
    ('G08Stair', 318.76, -172.54, -21.355255, -20.1531, -178.2786, 2.75, True, False, 78),
    ('G09Bread', 292.829352, -403.4633, -18.4, -31.3691, 157.5563, 2.75, True, False, 78),
    ('G10Moss', 287.26785, -404.335251, -18.4, -22.5012, 135.1542, 2.75, True, False, 72),
    ('G11Well', 247.48, -375.1, -17.170004, -17.9757, 174.1418, 2.75, True, False, 72),
    ('G12Soil', 246.95, -381.2, -17.181409, -22.9689, 75.1017, 2.75, True, False, 81),
    ('G13Reeds', 220.19, -382.43, -13.916799, -26.985, -1.9142, 2.75, True, False, 68),
    ('G14Drain', -174.817212, 133.221982, -0.46, -23.9717, 7.8976, 2.75, True, False, 68),
    ('G15Arcade', -210.083783, 136.188555, -0.46, -22.0341, -39.3329, 2.75, True, False, 68),
    ('G16Mole', 0.177979, 818.931882, -33.2, -14.4722, -141.1211, 2.75, True, False, 79),
    ('C00Down', 239.4385, 12.8988, -14.6579, 3., 10., 4.6, True, False, 76),
    ('C01Turn', 252.5982, 9.8620, -16.0281, 3., 30., 2.75, True, False, 77),
    ('C02Door', 260.0005, 8.1537, -16.7973, -3., 83., 2.75, True, False, 85),
    ('C03Cross', 269.8932, 5.9806, -17.8389, 4., 20., 2.75, True, False, 83),
    ('C04Lamp', 273.1986, 5.2920, -18.1906, -1., 74., 2.75, True, False, 82),
    ('C05End', 284.7675, 2.8818, -19.4040, -1., 80., 2.75, True, False, 85),
    ('C06Up', 298.8930, .3706, -20.7770, 10., 147., 2.75, True, False, 80),
    ('C07Return', 305.5560, -.7269, -21.3930, 9., 158., 2.75, True, False, 76),
    ('G17DuskGate', 429.698768, -400.079108, -30.986, -18.6771, -177.8539, 2.75, True, True, 76),
    ('G18DuskWell', 247.48, -375.1, -17.170004, -17.9757, 174.1418, 2.75, True, True, 72),
    ('C08Dusk', 239.4385, 12.8988, -14.6579, 3., 10., 4.6, True, True, 76),
    ('C09Dusk', 298.8930, .3706, -20.7770, 10., 147., 2.75, True, True, 80),
)


def workshops():
    """Compare job-sized details with the conventional block and route views."""
    from math import atan2,degrees,hypot
    from district_land import ground_z
    from marmara_site import world
    points=[]
    def look(name,p,q,fov=75):
        x,y,z=p
        a,b,c=q
        dx,dy=a-x,b-y
        points.append(sw.stop(name,x,y,z,degrees(atan2(c-z-1.699,hypot(dx,dy))),
                              degrees(atan2(dy,dx)),4.2 if not points else 2.6)+[fov])
    def lane(name,x,y,a,b,h,fov=75):
        look(name,(x,y,float(ground_z(x,y))+.019),(a,b,float(ground_z(a,b))+h),fov)
    lane('W00Hampers',415.56,-299.83,418.84,-298.64,.38,70)
    lane('W01Lines',415.92,-296.34,418.96,-294.61,.87,79)
    lane('W02Sail',413.41,-290.1,416.61,-288.74,1.17)
    lane('W03Dyes',333.08,-178.04,332.,-181.65,1.32)
    lane('W04Skeins',339.36,-178.96,340.8,-181.53,1.1,68)
    lane('W05Loom',332.81,-169.63,331.96,-166.94,.91,71)
    lane('W06Trees',253.21,-372.46,248.35,-358.35,2.58,82)
    look('W07Tackle',world(-81.17,30.85,1.),world(-84.67,30.,1.52),80)
    look('W08Wharf',world(-83.49,34.46,1.),world(-80.88,35.11,1.27),65)
    return points


def views():
    stops=[]
    for name, selected in SURVEY:
        points=json.loads((sw.TESTS/(name+'.json')).read_text('utf-8-sig'))['stops']
        for label in selected.split():
            p,=[r for r in points if r[0]==label]
            if not p[7] and name!='MilionEntry':
                raise ValueError('Expected fixed camera '+name+'/'+label)
            p[0]=f'A{len(stops):02d}'+label
            p[6]=2.25 if stops else 4.8
            p[7]=True
            stops.append(p)
    sw.inspection('FirstHillArt',stops)
    sw.inspection('LaneDetails',DETAILS)
    sw.inspection('WorkyardViews',workshops())
    return stops


def components(scene,world):
    """Read the actual game buffers. Recheck finite data and material policy."""
    for name,rec in world['meshes'].items():
        if not name.startswith('FH_Lane_'):
            continue
        assert not rec['collision'] and not rec['proxy'] and rec['nanite'],name
        assert all(k in world['materials'] and not world['materials'][k].get('person')
                   for k in rec['materials']),name
        v,f=load(scene/(name+'.regia'))
        assert len(f)==rec['triangles'] and f[:,:3].min()>=0 and f[:,:3].max()<len(v),name
        for col in ('pos','normal','uv','detail'):
            assert np.isfinite(v[col]).all(),(name,col)
        p=v['pos']
        assert np.allclose([p.min(0),p.max(0)],rec['bbox'],atol=.00006),name
        yield name,p


def check(world,scene):
    # This check deliberately does not import the placement generator.
    # Work back from exported actors to support in unscaled house coordinates.
    actors=world['actors']
    homes=[a for a in actors if re.match('FH_(Quarter)?Joinery',a[0])]
    hinges=[a for a in actors if a[-1] in ('HillShutterL','HillShutterR')]
    # Spot-check the two opposing turns at Cypress Close from the saved
    # poses. An unrotated shell or missing joinery would spoil the bend.
    for suffix,target in (('11_Cypress',(260.191,16.48776,-16.62062,161.13146)),
                          ('East17_Cypress',(286.40327,9.92943,-19.53267,177.05443))):
        for prefix in ('FH_House','FH_Joinery'):
            match,=[a for a in actors if a[0]==prefix+suffix and abs(a[1]-target[0])<.1]
            assert np.allclose(match[1:5],target,rtol=0.,atol=.0001),match
    kit=dict(components(scene,world))
    seen=set()
    counts=Counter()
    occupied=Counter()
    for a in actors:
        if a[0] not in kit:
            continue
        key,x,y,z,angle,sx,sy,sz,limit,static,_=a
        assert static and 0<limit<=75 and sz==1
        kind=re.match('FH_Lane_(Counter|End|Border|Rail|Pot)',key)[1]
        # All placements inherit the door frame transform including its
        # independent breadth and depth factors. Match the physical house.
        nearby=[h for h in homes if h[4:8]==a[4:8] and (h[1]-x)**2+(h[2]-y)**2<52]
        h,=nearby
        seen.add((h[1],h[2],kind))
        counts[kind]+=1
        family=h[0].split('_')[-1]
        occupied[family]+=1
        levels,k=map(int,h[0].split('_')[-2][-2:])
        c,s=cos(radians(angle)),sin(radians(angle))
        def local(u,v):
            return (((u-h[1])*c+(v-h[2])*s)/sx,((v-h[2])*c-(u-h[1])*s)/sy)
        u,v=local(x,y)
        height=z-h[3]
        p=kit[key]+np.array((u,v,height))
        lo=p.min(0)
        hi=p.max(0)
        assert 3.49<lo[1]<hi[1]<4.39 and max(abs(lo[0]),abs(hi[0]))<4.43,(key,lo,hi)
        side=1 if DOORS[k]<0 else -1
        if kind in ('Counter','End','Border'):
            assert abs(u-side*2.624)<1.06 and k%2==(kind!='Border')
            assert max(abs(lo[0]-side*2.624),abs(hi[0]-side*2.624))<1.275
            assert abs(height-(.59 if kind=='Border' else 1.151))<.0001
            assert lo[2]>.495 and hi[2]<2.06
            # Reject anything occupying a shutter's full swept disc above
            # its lower edge. This covers opening as well as parked leaves.
            above=p[:,2]>1.215
            for b in hinges:
                if abs(b[3]-h[3]-1.261)>.001 or b[4]!=angle:
                    continue
                bx,by=local(b[1],b[2])
                if abs(bx-u)>2.:
                    continue
                r=np.hypot((p[above,0]-bx)*sx,(p[above,1]-by)*sy)
                assert (r > np.hypot(.609*b[5],.065)+.015).all(),(key,b)
        elif kind=='Rail':
            assert k in (0,3,5) and levels>1 and abs(v-4.241)<.0001
            assert abs(height-4.255)<.0001 and lo[2]>3. and hi[2]<4.28
        else:
            assert k in (0,3,5) and levels>1 and abs(height-3.387)<.0001
            assert abs(lo[2]-3.387)<.0001 and hi[2]<4.14
    assert len(seen)==sum(counts.values())
    assert set(occupied)=={'Cypress','Dyers','Porters','Market','Mese','Gardens'}
    assert set(counts)=={'Counter','End','Rail','Pot','Border'}
    assert len(kit)==len({a[0] for a in actors if a[0] in kit})
    return dict(models=len(kit),parts=dict(counts),areas=dict(occupied),hinges=len(hinges))


if __name__=='__main__':
    scene=sw.OUT/'Campaign'/'Scene'
    district=json.loads((scene/'world.json').read_text('utf8'))
    print('Street survey',len(views()))
    print(json.dumps(check(district,scene),indent=2))
