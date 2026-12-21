"""Authored daytime appointments and night walks in the East gardens.

Only ordinary ambient people are added. The court and household supplies
here are staged deliveries with pauses, without quest or inventory state.
"""
from itertools import pairwise
from math import atan2, ceil, degrees, dist
from random import Random
import struct

import numpy as np
import shapely as sh

from city_cast import role, WORK
from district_land import ground_z
from east_households_courts import yard
from east_households_plan import ZONE

COUNTERS = (
    (36,'Spice',-.231,'sell tied garden herbs'),
    (42,'CourierClerk',.385,'keep the garden measure'),
    (20,'Potter',.394,'offer seed pots'),
    (15,'Dyer',-.271,'show the pattern cloth'),
    (29,'Baker',.089,'sell flat loaves'),
    (32,'Widow',.422,'portion kitchen spices'),
    (89,'Seller',-.193,'untie the vine cord'),
    (84,'Clerk',.134,'enter the fruit tally'),
    (64,'Cook',-.286,'wrap the field meal'),
    (56,'Ceramist',.337,'sell the fired water jugs'),
    (66,'Traveller',-.144,'show lengths of basket fibre'),
)
MAKERS = (
    (45,'Spinner','inspect a length for the summer canopy'),
    (11,'Cloth','turn the wick cloth'),
    (19,'LintelDyeworker','inspect the slip colour'),
    (1,'Latomos','choose stones at the sample bench'),
    (2,'Reader','look over the pigment weights'),
    (22,'Ceramist','sort lamps on the filling bench'),
    (33,'Spice','sort dried fruit'),
    (72,'Spinner','lay out the sacks'),
    (61,'Seller','check the dried fig weights'),
    (70,'Gardener','check root cuttings'),
)


def along(lanes, turns):
    """Preserve every bend and its reverse including the terrain breaklines."""
    xy = []
    for a,b in pairwise(turns):
        if dist(a,b)<.04:
            raise ValueError('Duplicate East waypoint '+str((a,b)))
        for i in range(n := ceil(dist(a,b)/.859)):
            xy.append((a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n))
    xy.append(turns[-1])
    x,y = np.array(xy).T
    h = ground_z(x,y)+np.where(sh.contains_xy(lanes.added,x,y),.042,
                                 np.where(sh.contains_xy(lanes.old,x,y),.027,0.))
    return [(*p,float(z)) for p,z in zip(xy,h,strict=True)]


def add(lanes,street):
    homes=lanes.homes
    # Keep later streets' random seeds independent of this ward.
    saved = street.rng
    street.rng=Random(105648)
    def still(task,model,point,facing,speak=False):
        street.add(ZONE,task,model,[point],facing=facing,talk=speak,clearance=.232)
        row=street.visits.visits[-1]
        struct.pack_into('<ff',row,32,1.,0.)
        if model=='YardSweep':
            role(street.visits,WORK)
            struct.pack_into('<f',row,20,1.)

    def on(i,x,y):
        return homes[i].at(x,y)[:2]

    def yard_at(name,x,y):
        return yard(name).pt(x,y,0.)[:2]

    def appointment(task,model,p,yaw,speak=False):
        still(task,model,lanes.station(*p),yaw,speak)

    def talk(task,model,other,p,q):
        a = degrees(atan2(q[1]-p[1],q[0]-p[0]))
        appointment(task,model,p,a,True)
        appointment('listen to '+task,other,q,a+180.)

    def run(task,model,turns,pauses,speed,clearance=None,*,watch=False):
        # More room to step aside at broad crossings. On the
        # narrower porches keep the shorter sidestep clear of the posts.
        if clearance is None:
            clearance=.241 if watch else .224
        points=along(lanes,turns)
        path=[(*p,pauses[0] if k==0 else pauses[1] if k==len(points)-1 else 0.)
              for k,p in enumerate(points)]
        # Every turn appears on the return course. Native motion closes the
        # circuit back onto its first point, so neither end is doubled.
        street.add(ZONE,task,model,path+path[-2:0:-1],
                   sun=not watch,torch=watch,clearance=clearance)
        row=street.visits.visits[-1]
        struct.pack_into('<f',row,20,speed)
        struct.pack_into('<ff',row,32,1.,pauses[0])

    for i,model,x,task in COUNTERS:
        a=homes[i]
        still(task,model,a.at(x,-1.041),a.yaw+90.,True)
    for i,model,task in MAKERS:
        a=homes[i]
        still(task,model,a.at(.071,-a.depth+2.032),a.yaw-90.)
    for i,model,task in ((97,'Gardener','pot young shoots'),
                         (98,'Ceramist','sort pots by glaze'),
                         (105,'GardenMatron','sort the first harvest')):
        appointment(task,model,on(i,-1.064,.74),homes[i].yaw+180.)

    for key,x,y,task,model in (
        ('studio',-1.18,.273,'study the unfinished vine scroll','Latomos'),
        ('studio',1.247,.381,'compare the coloured samples','SilkBuyer'),
        ('portico',-.057,-.636,'check the delivered baskets','Steward'),
        ('nursery',.693,-.612,'unbundle the planted herbs','Gardener'),
        ('drying',-.236,-.538,'sort fruit under the vine shade','Widow')):
        appointment(task,model,yard_at(key,x,y),yard(key).a-90.)
    appointment('sweep the water court','YardSweep',on(100,.764,-.781),homes[100].yaw+17.)
    appointment('sweep the southern passage','YardSweep',on(102,.661,.269),homes[102].yaw+79.)
    appointment('receive the wreath cart','Reader',(357.077,463.263),181.,True)
    talk('the canopy order','Reader','Cloth',(322.82,302.26),(321.54,301.81))
    talk('the orchard price','SilkBuyer','Seller',(272.63,478.06),(271.71,477.17))
    talk('the next jug delivery','Potter','CourierClerk',(236.81,603.82),(235.82,603.03))

    # Short excursions on the terraces. The first stop is the source of the
    # errand and the second one is on the public side of the working counter.
    run('thyme for the cook','Cook',[on(35,.09,1.51),(330.1,285.8),
         (329.26,291.7),(329.77,293.9),on(36,.0,1.451)],(5.73,9.17),.899)
    run('an order for the court','Steward',[on(43,-.066,1.364),
         (374.23,334.41),(370.,334.19),(364.6,333.19),(363.49,331.67),
         on(42,-.183,1.502)],(4.91,8.114),1.029)
    run('basket of nursery pots','BalePorter',[on(98,.022,1.64),
         (370.21,365.21),(370.69,356.17),(369.44,350.63),(365.8,352.2),
         (357.8,353.45),(353.91,352.37),(351.4,349.2),(351.65,345.86),(353.43,343.77),
         on(20,.18,1.632)],(8.69,9.254),.863)
    run('wick cloth to the drying garden','Cloth',[on(96,.37,1.732),
         (325.85,339.81),(326.24,338.03),(332.,339.54),
         (335.4,350.21),(340.48,351.81),(342.47,353.92),
         (342.86,364.88),(338.48,364.61),(319.71,360.62),
         on(11,-.19,2.641)],(7.267,6.392),.957)
    # Carry the cuttings up the western side so visitors can turn into
    # Herb Row and follow the upper lane without stepping into the load.
    run('cuttings to the upper landing','GardenMatron',[on(48,-.19,1.571),
         (292.31,301.2),(292.36,304.41),(294.56,315.21),(296.84,329.15),
         (297.9,336.87),on(9,-.02,2.692)],(9.47,10.161),.811)
    # Keep to the inside of the bend. Pause beside the hanging samples
    # so the porter's bale clears the cloth and the porch stays open.
    run('samples to the covered studio','BalePorter',[on(1,.12,2.763),
         (300.91,381.8),(300.93,379.44),(306.26,376.4),(317.4,376.51),
         (318.83,376.57),(322.43,382.13),yard_at('studio',3.82,.17)],
         (6.95,8.86),.923)
    run('thread for the pattern cloth','Spinner',[on(33,.147,2.769),
         (352.21,419.5),(354.59,419.1),on(15,.133,1.459)],(10.21,7.906),.882)
    run('bread for the basket makers','Cook',[on(30,.131,2.674),
         (314.36,441.7),(316.91,432.34),on(29,.719,1.438)],(5.44,10.25),.854)
    run('water to the wash vines','WaterCarrier',[on(99,.047,.823),
         (296.64,437.11),(299.1,437.74),(301.714,428.54),(304.76,424.31),
         (303.73,415.44)],(7.4,8.461),.823)
    # The gardener takes the inside bend. The watch rounds the far
    # side of the wreath cart before crossing back onto the main walk.
    run('roses for the procession','Gardener',[on(100,-.101,1.662),
         (340.51,441.8),(350.164,442.917),(358.723,438.93),
         (359.45,439.16),(359.42,439.93),(354.56,451.922),
         (353.986,456.778),(354.47,461.59)],(8.41,11.611),.875)
    run('a measure of herbs','Guest',[on(82,-.117,2.747),
         (332.98,463.02),(340.6,465.02),(343.23,465.57),
         on(32,.101,1.448)],(4.384,7.153),.907,clearance=.55)
    run('cord for the vines','Gardener',[on(88,.152,1.491),
         (253.7,470.47),(249.8,478.11),(248.31,481.41),
         on(89,.08,1.443)],(9.06,12.292),.873)

    # The long lane opens into the fruit arcade in two directions.
    run('first harvest to the portico','BalePorter',[on(105,.194,1.629),
         (274.,497.18),(276.28,497.91),(282.55,496.15),(286.73,505.07),
         (294.15,510.77),(297.23,506.11),(304.72,510.41),
         yard_at('portico',-3.096,-.265)],(8.133,11.277),.847,clearance=.55)
    run('orchard receipts','Courier',[on(83,-.011,1.619),
         (302.22,534.57),(309.31,538.23),(311.8,538.93),
         on(84,-.164,1.391)],(4.653,6.845),1.094)
    run('delivery from the store orchard','Guest',[on(104,-.143,.948),
         (330.83,499.446),(333.38,500.39),(331.23,508.48),
         (325.94,510.49),(319.18,513.64),yard_at('portico',2.874,.992)],
         (6.218,7.83),.889)
    # Approach the nursery on opposite sides of the dogleg.
    run('seed order to the kitchen plot','CourierClerk',[on(76,.314,2.682),
         (235.65,503.78),(240.2,499.78),(253.396,507.581),(249.626,517.885),
         (249.967,523.79),(248.204,527.82),(250.313,529.686),yard_at('nursery',-1.143,-.11)],(4.1,8.85),1.046)
    run('watering the nursery','WaterCarrier',[yard_at('water',.071,1.179),
         (227.11,561.03),(230.29,552.891),(233.16,543.36),
         (236.34,537.58),(241.42,528.43),(247.927,519.75),
         (248.346,519.777),(248.748,523.436),(246.794,528.221),(249.062,530.775),
         yard_at('nursery',-3.228,.984)],(8.85,9.42),.856)
    run('jug from the potter','GardenMatron',[on(61,-.016,2.682),
         (206.23,561.98),(204.72,565.76),(203.208,572.18),
         (202.14,574.64),(198.38,576.11),(193.01,585.47),on(56,.017,1.539)],(7.349,8.62),.95)
    run('field meals to the garden','Traveller',[on(64,.21,1.565),
         (247.89,595.75),(239.35,591.2),(228.25,584.71),
         (216.1,577.884),(212.08,575.942),(218.23,567.77),
         yard_at('water',-1.734,1.274)],(9.422,7.58),.881)
    # Leave the middle to the basket watch. Both suppliers turn in
    # before the posts, on their own side of the lane.
    run('cloth for the fig baskets','Cloth',[on(102,.175,1.775),
         (218.7,592.631),(221.52,593.017),(228.26,605.19),
         (233.64,620.38),(231.26,628.789),(230.03,630.146),
         (227.383,631.159),(224.187,629.88),(222.524,628.782),
         on(52,-.127,2.704)],(7.55,10.19),.893)
    run('fibre from the end of the lane','Seller',[on(103,.284,1.61),
         (192.92,637.299),(194.16,632.231),(198.273,632.68),
         (205.81,636.928),(208.11,638.98),(220.85,642.92),
         (225.62,638.119),(226.566,636.449),(226.019,634.006),
         (224.917,632.977),(218.651,630.204),on(66,.166,1.429)],
         (9.113,6.37),.973)
    run('the last two doors','Widow',[on(69,.21,1.448),(176.378,629.56),
         (170.46,633.105),(158.28,641.211),on(71,.11,1.446)],(7.92,10.781),.843)

    # Continuous low-key watch. The native street clock lights the brands,
    # rolls the shop covers and closes the shutters independently.
    for course in WATCH:
        run(*course,watch=True)
    street.rng=saved


WATCH = (
    ('herb row watch','Clerk',((330.508,282.249),(328.611,299.349),
     (326.83,315.85),(329.547,319.396),(344.72,327.534)),(6.993,4.717),.849),
    ('oil rounds','Wayfarer',((301.91,356.714),(319.791,361.381),
     (337.03,365.179),(342.748,365.812)),(5.038,10.813),.917),
    ('studio keeper','Clerk',((334.11,389.35),(333.28,391.87),
     (326.64,409.113),(324.53,410.61),(321.28,411.32),
     (317.94,424.57),(314.031,444.726),(311.937,455.37)),(7.354,6.142),.796,.55),
    ('watch from the drying loft','Wayfarer',((365.79,423.21),(361.972,437.497),
     (355.95,452.128),(355.93,454.89),(358.613,457.511),
     (358.696,463.761),(356.843,466.031),(353.746,467.19),(351.53,467.88)),(6.74,4.221),.906,.55),
    ('close the fruit walk','Clerk',((267.48,452.73),(282.31,454.88),
     (280.736,467.496),(277.51,478.46),(292.141,480.661),
     (305.825,481.677),(314.766,481.84)),(4.841,8.061),.81),
    ('seed store watch','Wayfarer',((250.228,504.357),(263.894,511.782),
     (287.366,526.37),(297.14,532.711),(317.439,542.127)),(8.324,7.94),.878),
    ('garden water watch','Clerk',((205.071,572.764),(216.132,578.07),
     (243.495,594.01),(264.531,602.991)),(7.711,8.037),.818),
    ('basket lane watch','Wayfarer',((173.163,606.73),(191.38,615.021),
     (219.57,629.358),(228.91,633.2)),(6.293,8.819),.896),
)
