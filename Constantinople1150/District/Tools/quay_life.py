"""Occupations and errands on the two existing inclines. No quest state."""
import struct
from city_cast import role, WORK
from quay_plan import HIGH, LOW, LOTS, COURT, MARKET, HALL, PORTAL, REAR, STAIR
from quay_ground import STAIR_LIP, COURT_RISE
from quay_trades import COOPER

# Keep the actor on the recessed side of the worktop. The face and goods
# read together when approached from either direction. The cooper has his
# own full-size barrel and animation. No two neighbours share a path seed.
STALLS=(
    ('Fisher','Seller',-.541,'sort catch'),
    ('Canvas','Cloth',.363,'sell canvas'),
    ('Cord','Attendant',.30,'rope counter'),
    ('Spices','Spice',-.177,'weigh spices'),
    ('Pottery','Ceramist',.554,'sell pottery'),
    ('Hearth','BreadSeller',-.339,'serve bread'),
    ('Drying','Dyer',.26,'count dyed bolts'),
    ('Tally','Clerk',.423,'record freight'),
)


def stairs_out():
    floor=HIGH.top(STAIR,-STAIR_LIP)+.093
    step=STAIR_LIP+.469
    return [(STAIR,-STAIR_LIP,floor),(STAIR,-step,floor+(COURT-floor)/24.),
            (STAIR,-step-COURT_RISE,COURT),(STAIR,-REAR-.281,COURT)]


def stair_positions():
    return [HIGH.pt(*pt) for pt in stairs_out()]


def water_run():
    # Pause at both ends. The carrier crosses the rider at right angles
    # before taking the short stone stair to the dye tubs.
    path=[HIGH.pt(21.707,6.613),HIGH.pt(22.957,5.261),
          HIGH.pt(STAIR,3.759),HIGH.pt(STAIR,-4.46)]
    path.extend(stair_positions())
    path.extend([HIGH.pt(x,y,COURT) for x,y in ((23.27,-12.89),(22.816,-13.369),
                 (21.109,-13.741),(18.055,-13.677),(17.194,-13.071))])
    return path


def wool_run():
    arch=LOTS['Arch']
    # Wait beside the pottery shop, out of the pedestrian line through
    # the gateway. Occupy only the left half of the arch on the incline.
    return [HIGH.pt(10.093,-3.315),HIGH.pt(11.611,-3.789),
            HIGH.pt(11.973,-4.968,arch.z-.031),HIGH.pt(11.95,-REAR,COURT),
            HIGH.pt(12.652,-12.641,COURT),
            HIGH.pt(13.771,-13.498,COURT),HIGH.pt(14.252,-14.59,COURT)]


def casting(street):
    base=len(street.records)
    def still(task,model,point,face,talk=False):
        street.add('Mangana',task,model,[point],facing=face,sun=True,
                   talk=talk,clearance=.298)
        row=street.visits.visits[-1]
        struct.pack_into('<ff',row,32,1.,0.)
        if model in ('YardSweep','DockCooper'):
            role(street.visits,WORK)
            struct.pack_into('<f',row,20,1.)
    for key,model,x,task in STALLS:
        lot=LOTS[key]
        still(task,model,lot.at(x,-1.017),lot.frame().a+90.,True)
    cooper=LOTS['Cooper']
    still('set barrel hoops','DockCooper',cooper.at(*COOPER),cooper.frame().a+90.)
    still('sweep passage','YardSweep',LOW.pt(16.587,12.066,MARKET),LOW.yaw+156.)
    still('cut wool','Spinner',LOTS['Loom'].at(.44,-3.746),HIGH.yaw-97.)
    still('ask the weaver','SilkBuyer',LOTS['Loom'].at(-.644,-2.583),HIGH.yaw-47.,True)
    still('see the samples','Guest',HIGH.pt(14.202,12.547,HALL),HIGH.yaw+107.,True)
    still('compare salt','Potter',LOW.pt(11.953,14.317,MARKET),LOW.yaw+48.,True)
    still('speak over the ledger','CourierClerk',LOW.pt(13.663,14.773,MARKET),LOW.yaw+122.)
    still('set the jars','Widow',HIGH.pt(20.589,-12.945,COURT),HIGH.yaw+109.)
    still('inspect the drying','LintelDyeworker',HIGH.pt(14.123,-16.16,COURT+2.754),HIGH.yaw+88.)

    def round_trip(task,model,pts,wait,speed,day=True,torch=False):
        lane=[(*point,wait[0] if j==0 else wait[1] if j==len(pts)-1 else 0.)
              for j,point in enumerate(pts)]
        street.add('Mangana',task,model,lane+lane[-2:0:-1],sun=day,torch=torch,clearance=.313)
        row=street.visits.visits[-1]
        struct.pack_into('<f',row,20,speed)
        struct.pack_into('<ff',row,32,1.,wait[0])

    round_trip('water for the vats','WaterCarrier',water_run(),(6.73,8.54),.847)
    round_trip('wool to the loft','BalePorter',wool_run(),(7.36,9.84),.942)
    round_trip('oil and salt','Tavern',[LOW.pt(x,y,MARKET) for x,y in
               ((4.012,12.821),(6.661,13.181),(9.076,13.142),(10.631,12.367),
                (11.855,12.045),(13.817,12.52),(15.814,13.532),(17.559,14.651))],
               (8.979,7.247),.942)
    round_trip('warehouse watch','Clerk',[HIGH.pt(x,y,HALL) for x,y in
               ((24.529,15.279),(24.442,14.63),(24.123,13.761),(23.098,13.595),(22.427,12.391),
                (21.628,11.467),(19.644,11.472),(15.42,11.654))],
               (3.427,7.812),.807,False,True)
    # These customers use the edges of the slopes instead of standing
    # in the through lane. Each pause faces the counter on approach.
    round_trip('bread and pots','GardenMatron',[HIGH.pt(x,y) for x,y in
               ((3.32,2.979),(4.164,1.837),(5.58,.116),(7.186,-1.655),
                (7.626,-2.898))],(10.42,8.92),.834)
    round_trip('rope for the quay','Traveller',[LOW.pt(x,y) for x,y in
               ((22.889,3.169),(22.6,2.105),(20.11,1.976),(15.176,1.948),
                (9.632,2.099),(5.373,2.228),(2.337,2.377),(1.386,3.194))],
               (4.391,7.018),1.031)
    round_trip('collect the weights','Courier',[LOW.pt(x,y) for x,y in
               ((18.198,-3.081),(18.961,-2.128),(19.271,-.996),(19.824,.217),
                (19.136,1.441),(18.584,2.408),(17.861,3.159))],
               (8.14,6.439),.917)
    # The patrol can share the full climb with the rider. Interpolate the
    # crossfall all the way to x=356 and x=371 on the two break lines.
    ledge=-27.232
    patrol=[LOW.pt(x,y) for x,y in ((27.176,-1.687),(24.67,-1.921),
            (19.513,-1.719),(12.57,-1.723),(4.775,-1.947))]
    patrol.extend([(371.,-372.111,ledge),(365.9,-372.019,ledge),
                   (361.777,-371.825,ledge),(356.,-371.918,ledge)])
    patrol.extend(HIGH.pt(x,y) for x,y in ((29.763,-1.982),(21.872,-2.164),
                  (13.758,-2.07),(7.91,-1.569),(5.313,-1.92)))
    round_trip('rounds on the slope','Wayfarer',patrol,(4.019,6.248),.93,False,True)
    return [row['task'] for row in street.records[base:]]
