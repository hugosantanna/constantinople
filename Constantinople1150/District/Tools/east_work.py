"""Small observable routines in the palace. Use the campaign roster once.

All work assignments are artistic choices. An ordered list of stops is
followed back along its own bends, with a different wait at each end. The
watch and its lights remain when the daytime workers go home.
"""
from math import atan2, degrees
import struct

from city_cast import WORK, role
from east_watch import UP, POST, WASH
from east_orchards import HIGH,Z
from east_loggia import LAND
import marmara_site as sea


def programme(post,go):
    import east_gold, east_grove
    from civic_drill import NAMES, GAP

    ward='Mosaic court'
    floor=-4.15
    post(ward,'check the bedding joint','Latomos',41.884,393.879,floor,-88.)
    post(ward,'wait for a freed slab','CrewForeman',40.843,386.763,floor,136.)
    post(ward,'price a course of marble','Clerk',39.486,386.106,floor,36.,talk=True)
    post(ward,'brush the north pavement','YardSweep',58.163,370.186,floor,-114.,work=True)
    post(ward,'check the cart axle','CrewSetter',88.686,363.871,floor,-22.)
    post(ward,'shelter from the sun','CourtyardElder',49.245,439.115,floor,161.)
    go(ward,'take a basket to the stone yard','BalePorter',
       [(85.823,404.106,floor),(87.409,391.647,floor),(87.826,382.816,floor)])
    go(ward,'take cuttings to the old pool','Gardener',
       [(52.234,393.987,floor),(57.728,393.583,floor),(64.875,393.82,floor)])
    go(ward,'light the gallery','Wayfarer',
       [(43.528,403.662,floor),(43.528,411.181,floor),(43.799,421.971,floor)],lamp=True)
    go(ward,'go to the old kiln','Ceramist',
       [(84.76,437.573,floor),(78.929,437.573,floor),(74.148,437.573,floor)])
    post(ward,'guard the mosaic descent','GardenGuard',74.227,444.139,floor,-18.,watch=True)

    ward='Sigma'
    floor=-8.25
    post(ward,'prepare petitions','Steward',32.568,482.886,floor,0.)
    post(ward,'present accounts','SilkPetitioner',34.282,483.127,floor,-172.,talk=True)
    post(ward,'guard the central conch','PalaceGuard',44.951,485.642,floor,10.,watch=True)
    go(ward,'keep the northern aisle','Attendant',[(33.713,479.152,floor),(40.106,479.594,floor)])
    go(ward,'carry the seal','SealKeeper',[(33.166,488.883,floor),(40.049,489.577,floor)])
    post(ward,'hear the petition','Reader',31.831,484.941,floor,-18.)
    post(ward,'wait on the fountain lip','GardenMatron',68.554,487.459,floor,144.)
    post(ward,'discuss a marriage gift','Guest',69.443,488.091,floor,-142.,talk=True)
    go(ward,'walk the curved arcade','Wayfarer',[(81.938,476.516,floor),(83.488,481.823,floor),
       (83.421,486.559,floor),(82.063,491.34,floor)],lamp=True)
    go(ward,'cross to the fountain','WaterCarrier',[(50.996,482.773,floor),(59.922,482.502,floor)])
    go(ward,'watch the eastern stair','GardenGuard',[(93.722,471.468,floor),(93.731,489.091,floor),
       (93.318,501.006,floor)],watch=True)
    post(ward,'inspect the eastern vines','Gardener',94.986,495.248,floor,8.)
    go(ward,'bring the summons','Courier',[(43.707,513.168,floor),(68.176,512.781,floor)])
    go(ward,'take the lantern to the bridge','Clerk',[(27.096,503.096,floor),
       (48.046,502.952,floor),(58.675,503.661,floor)],lamp=True)

    ward='Water garden'
    post(ward,'finish the rose bed','Gardener',132.051,382.044,HIGH,0.)
    go(ward,'walk the upper bower','Guest',[(112.616,363.147,HIGH),(133.923,362.923,HIGH)])
    post(ward,'rest by the pool','CourtyardGuest',123.713,381.882,HIGH,-88.)
    go(ward,'take pears out by the east gate','BalePorter',
       [(185.939,364.933,Z),(196.,364.759,Z),(211.479,364.552,Z)])
    post(ward,'choose fruit for the table','Steward',196.99,359.638,Z,-22.)
    post(ward,'pick the herb order','Cook',193.579,381.761,Z,-90.)
    go(ward,'take the filled jar south','WaterCarrier',
       [(165.118,400.482,Z),(165.126,426.274,Z),(165.219,455.838,Z)])
    go(ward,'walk the vine lights','Wayfarer',
       [(166.989,413.137,Z),(166.854,434.536,Z),(166.951,458.565,Z)],lamp=True)
    post(ward,'strip herb stems','Gardener',154.11,454.032,Z,90.)
    go(ward,'check the orange trees','GardenOlive',[(147.418,409.103,Z),(147.377,424.019,Z),
       (147.806,435.244,Z)])
    post(ward,'turn the fruit basket','Seller',153.129,420.735,Z,-87.)
    go(ward,'walk up from the flower shops','GardenMatron',
       [(210.183,438.282,Z),(192.121,438.233,Z),(181.092,438.091,Z)])
    post(ward,'sweep below the bushes','YardSweep',191.228,445.842,Z,-32.,work=True)
    post(ward,'watch the church way','GardenGuard',164.291,465.467,Z,2.,watch=True)
    go(ward,'make the turn by the fruit beds','Pilgrim',[(196.215,433.03,Z),(196.236,412.17,Z)])

    ward='Nea'
    for i,(x,y,key) in enumerate(((166.17,516.588,'Pilgrim'),(165.149,513.516,'Widow'),
                                  (169.988,503.819,'FH_Cellarer'),(181.798,506.644,'Gardener'))):
        post(ward,('pray at the screen','keep vigil','tend the candles','collect herbs')[i],
             key,x,y,UP,-33.5,watch=i==1)
    post(ward,'read before the altar','FH_BookBrother',172.266,510.874,-14.732,146.5)
    go(ward,'carry water past the church', 'WaterCarrier',
       [(134.575,543.211,UP),(156.541,543.278,UP),(189.419,543.151,UP)])
    go(ward,'make the north round','Clerk',[(148.13,475.81,UP),(181.186,475.89,UP)],lamp=True)
    post(ward,'receive a request','Reader',133.517,514.941,UP,11.)
    post(ward,'ask the way to the chapel','CourtyardElder',134.936,515.374,UP,-156.,talk=True)

    for role_name,rig,task,after in (
        ('keeper','SealKeeper','retain the palace keys',False),
        ('steward','Steward','count the silver',False),
        ('usher','Attendant','meet the envoy',False),
        ('clockAttendant','Clerk','check the clock',False),
        ('guard','PalaceGuard','keep the gilded entrance',True),
        ('gardeners','Gardener','walk the roses',False),
        ('sacristan','FH_Cellarer','arrange the chapel',False),
        ('attendant','Wayfarer','inspect the Pharos lamp',True)):
        line=east_gold.RESIDENTS[role_name]
        if role_name=='keeper':
            line=(line[0],(-7.147,551.623,-9.4),line[-1])
        go('Lower apartments',task,rig,line,watch=after,
           lamp=role_name=='attendant')

    for role_name,rig,task,after in (
        ('vineTender','Gardener','secure a vine',False),
        ('mason','Latomos','sort fallen capitals',False),
        ('porter','BalePorter','bring a fresh sling',False),
        ('figPicker','GardenOlive','check the fig tree',False),
        ('waterBearer','WaterCarrier','cross the western pool',False),
        ('gardener','Gardener','clear the orchard',False),
        ('gateKeeper','Wayfarer','light the grove passage',True),
        ('westGuard','GardenGuard','guard the west gate',True)):
        go('Western grove',task,rig,east_grove.RESIDENTS[role_name],watch=after,
           lamp=role_name=='gateKeeper')

    ward='Lower gate'
    from east_enclosure import FIRST, SECOND, RAMPART
    post(ward,'receive the arriving escort','PalaceGuard',6.373,521.732,FIRST,-71.,watch=True)
    post(ward,'examine the seal','Clerk',9.799,522.201,FIRST,-133.)
    post(ward,'keep the stair gate','GardenGuard',91.694,528.411,SECOND,-127.,watch=True)
    post(ward,'look to the garden','PalaceGuard',7.524,523.948,RAMPART,-77.)
    go(ward,'patrol above the gate','PalaceGuard',[(12.63,525.38,RAMPART),(26.,525.38,RAMPART),
       (42.45,525.38,RAMPART),(59.,525.38,RAMPART)],watch=True)
    go(ward,'take a light across the rampart','Clerk',[(80.,525.38,RAMPART),
       (90.,525.38,RAMPART),(105.,525.38,RAMPART)],lamp=True)

    ward='Shield yard'
    for i,key in enumerate(NAMES):
        post(ward,'practice from the '+('east' if i else 'west'),key,
             140.41+(i-.5)*GAP,558.12,UP,i*180.,drill=True)
    for j,(x,y,key) in enumerate(((135.293,557.101,'WatchCaptain'),(137.882,553.846,'GardenGuard'),
          (139.56,562.312,'Courier'),(141.906,562.728,'Guest'),(143.205,562.114,'Potter'))):
        post(ward,'watch the drill '+str(j+1),key,x,y,UP,degrees(atan2(558.12-y,140.41-x)))
    go(ward,'check the upper stair','PalaceGuard',[(151.935,570.062,UP),(135.481,569.969,UP)],watch=True)
    go(ward,'keep the watch lodge','Wayfarer',[(150.103,585.371,UP),(150.112,577.028,UP)],lamp=True)
    post(ward,'guard the sea descent','GardenGuard',137.413,618.111,POST,-97.,watch=True)
    post(ward,'fill a jar below the bema','WaterCarrier',202.592,512.867,WASH,-180.)
    post(ward,'wait at the north spout','GardenAsh',202.435,504.229,WASH,176.)
    from east_watch import lane,LANE
    go(ward,'descend from the well','CourtyardGuest',lane(LANE[3:8]))
    go(ward,'inspect the lower trees','Gardener',lane(LANE[9:13]))

    ward='Sea court'
    post(ward,'protect the ceremonial way','PalaceGuard',6.442,622.174,-12.5,11.,watch=True)
    post(ward,'announce a passenger ship','CourierClerk',9.711,621.971,-12.5,152.)
    go(ward,'bring the dues to court','Steward',[(-10.663,614.192,-12.5),(28.631,614.269,-12.5)])
    go(ward,'walk under the green shafts','Attendant',[(74.82,617.171,-13.5),(101.687,617.14,-13.5)])
    go(ward,'light the sea gallery','Clerk',[(66.906,614.106,-13.5),(106.921,614.241,-13.5)],lamp=True)
    post(ward,'deliver the requisition','Courier',45.101,614.113,-12.5,-180.)
    go(ward,'watch returning ships','PalaceGuard',[(7.212,654.779,LAND),(7.38,675.381,LAND)],watch=True)
    go(ward,'visit the court beside the stair','SilkPetitioner',[(24.627,678.627,LAND),(41.276,678.612,LAND)])
    post(ward,'wait on the west side of the rose','Guest',2.358,681.09,LAND,-29.)
    post(ward,'announce the steward','Attendant',3.796,680.021,LAND,132.,talk=True)
    for i in (-1,1):
        post(ward,'keep the '+('cargo' if i==1 else 'passenger')+' ledger','CouncilWriter' if i==1 else 'Clerk',
             56.+i*4.751,665.547,LAND,-90.)
    post(ward,'present a tablet','CourierClerk',60.624,663.066,LAND,86.)
    post(ward,'brush the western landing','YardSweep',-6.258,709.941,LAND,94.,work=True)
    for i in (-1,1):
        go(ward,'walk the '+('eastern' if i==1 else 'western')+' lookout','GardenGuard',
           [sea.world(i*x,-41.28,16.) for x in (15.,43.,77.,111.)],watch=True)
        go(ward,'visit the '+('east' if i==1 else 'west')+' sea windows','Guest' if i>0 else 'Reader',
           [sea.world(i*x,-13.748,11.) for x in (21.,39.,69.)])
        go(ward,'light the '+('east' if i==1 else 'west')+' gallery','Wayfarer',
           [sea.world(i*x,-12.914,11.) for x in (26.,51.,89.)],lamp=True)

    from east_porphyra import RESIDENTS
    go('Porphyra','keep the outer door','PalaceGuard',RESIDENTS['threshold'],watch=True)
    go('Porphyra','bring linen from the rail','Attendant',RESIDENTS['linenKeeper'])

    import east_seawall, east_ropeyard, east_hawsers, east_westhill, east_banquet, east_bread
    east_seawall.programme(post,go)
    east_ropeyard.programme(post,go)
    east_hawsers.programme(post,go)
    east_westhill.programme(post,go)
    east_banquet.programme(post,go)
    east_bread.programme(post,go)


def orders():
    rows=[]

    def post(ward,task,rig,x,y,z,facing,watch=False,work=False,talk=False,drill=False):
        rows.append(dict(key=ward,kind=task,model=rig,points=[(x,y,z,0.)],facing=facing,
                         sun=not watch,talk=talk,work=work,practice=drill,torch=False))

    def go(ward,task,rig,line,watch=False,lamp=False,clearance=.298):
        assert len(line)>1
        n=len(rows)
        outward=[(*pt[:3],(3.41+(n%5)*.89 if i==0 else 6.83+(n%7)*.499 if i==len(line)-1 else 0.))
                 for i,pt in enumerate(line)]
        points=outward+outward[-2:0:-1]
        assert not lamp or rig in ('Clerk','Wayfarer')
        rows.append(dict(key=ward,kind=task,model=rig,points=points,facing=None,sun=not(watch or lamp),
                         torch=lamp,work=False,talk=False,practice=False,clearance=clearance))

    programme(post,go)
    assert len(rows)==len({r['kind'] for r in rows})
    return rows


def visits():
    return {r['kind']:[pt[:3] for pt in r['points']] for r in orders()}


def add(world,street):
    # Preserve the random stream outside this neighbourhood. Equipment
    # indices refer to the packed roster, including the three bakery actors.
    from random import Random
    old=street.rng
    street.rng=Random(878122)
    start=len(street.records)
    try:
        for item in orders():
            worker=item.pop('work')
            item.setdefault('clearance',.298)
            street.add(**item)
            street.records[-1]['rig']=item['model']
            raw=street.visits.visits[-1]
            if worker:
                role(street.visits,WORK)
            if worker or item['practice']:
                struct.pack_into('<f',raw,20,1.)
                struct.pack_into('<ff',raw,32,1.,0.)
    finally:
        street.rng=old
    placed=street.records[start:]
    return dict(total=len(placed),routes=sum(len(r['points'])>1 for r in placed),
                afterDusk=sum(not r['day'] for r in placed),lights=sum(r['torch'] for r in placed))
