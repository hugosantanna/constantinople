"""The planted hillside between the eastern galleries and existing houses.

See Docs/EastSlopes.md for the historical reference and the invented trades.
"""
import east_slopes_roads as roads
from east_slopes_roads import (
    MAGNAURA, FRUIT, WALK, MID, MARKET, PERGOLA, BASKETS, THYME, LAUREL, A, B, C,
)


def build(world):
    import stonework as sw
    actors=len(sw.chunks)
    import east_slopes_stalls as stalls
    import east_slopes_orchards as orchards
    import east_slopes_service as service
    import east_slopes_edges as edges
    paving=roads.build()
    stalls.build()
    orchards.build()
    service.build()
    edges.build()
    return dict(galleries=MAGNAURA,orchards=(FRUIT,WALK),households=[h[0] for h in roads.HEADS],
                petals=(260.21,317.,MARKET),newPaving=paving,actors=len(sw.chunks)-actors)


def stair(y):
    return [(216.,y,-13.6),(220.4,y,-13.6),(227.4,y,MID),(230.8,y,MID),
            (237.4,y,MARKET),(241.1,y,MARKET),(244.8,y,MARKET)]


def walks():
    """Four transverse streets linked by two contours and a market return."""
    from east_slopes_service import NURSERY, SHED
    return {
        'SlopeMatStore': [*roads.draped([(285.665,323.669),(288.579,323.669)]),
                          (288.73,323.669,-25.214),(291.217,323.669)],
        'SlopeArbour': [*roads.draped([(286.609,340.241),(289.726,340.241)]),
                        (289.864,340.241,-25.599),(293.175,340.241)],
        'SlopeFruitBooth': [*roads.draped([(282.363,376.129),(287.811,376.129)]),
                            (288.003,376.129,-25.938),(289.823,376.129)],
        'SlopeFootpath': roads.draped(roads.ALLEY),
        'SlopeStore': [*roads.draped([roads.ALLEY[2]]),(284.2,318.8,-24.812),
                       (281.82,318.8,SHED),(278.742,318.8),(278.742,329.3),(281.82,329.3),
                       (284.2,329.3,-25.074),*roads.draped([roads.ALLEY[3]])],
        'SlopeNursery': [*roads.draped([roads.ALLEY[8]]),(280.395,381.4,-25.504),
                         (277.62,381.4,NURSERY),(272.492,381.4)],
        'SlopeFruitShed': [(259.,364.,BASKETS),(267.,364.),(274.31,364.),(274.31,362.526)],
        'SlopeHoney': [MAGNAURA,(239.8,317.),(243.4,317.),(250.55,317.,MARKET),
                       (260.21,317.),(268.415,317.),(268.415,A),(274.55,A),
                       (278.48,A,-22.286),(279.58,A),*roads.street(0)],
        'SlopeFlowers': [*stair(364.),(251.8,364.,BASKETS),(259.,364.),
                         (259.,B),(267.,B),*roads.street(1)],
        'SlopeThyme': [(229.21,C,PERGOLA),(241.1,C),(244.8,C),
                       (251.8,C,THYME),(259.,C),(265.,C),*roads.street(2)],
        'SlopeLaurel': [*stair(437.),(251.8,437.,LAUREL),(254.6,437.),
                        (254.6,441.35),*roads.street(3)],
        'SlopeUpper': [(239.8,317.,-18.30),(239.8,321.42),(239.8,328.8,MARKET),
                       (241.1,331.8),(241.1,349.),(241.1,364.),(241.1,374.),
                       (241.1,378.8,PERGOLA),(241.1,C),(241.1,411.3),
                       (241.1,416.1,MARKET),(241.1,437.)],
        'SlopeLower': [(241.1,331.8,MARKET),(250.55,331.8),(255.4,331.8),
                       (255.4,334.8),(255.4,341.8,BASKETS),(255.4,B),
                       (259.,B),(259.,364.),(259.,371.7),(259.,380.,THYME),(259.,C),
                       (259.,403.1),(255.43,403.1),(255.43,406.),(255.43,427.,LAUREL),
                       (254.6,437.)],
        'SlopeWax': [(268.415,A,MARKET),(267.36,A),(267.36,293.28),(260.34,293.28),
                     (258.616,293.28),(258.616,302.04),(267.36,302.04),
                     (267.36,310.33),(260.241,310.33)],
        'SlopeGraft': [(258.616,302.04,MARKET),(250.55,302.04),(246.94,302.04,-19.66),
                       (241.871,302.04),(241.871,294.89)],
        'SlopeBaskets': [(241.1,C,PERGOLA),(229.21,C),(224.663,C)],
        'SlopeFruitRest': [(229.1,354.69,MID),(229.1,364.),(229.1,373.017)],
        'SlopeLaurelRest': [(229.1,423.74,MID),(229.1,437.),(229.1,446.071)],
        'SlopeCourt': [(260.21,317.,MARKET),(255.4,317.),(255.4,331.8)],
    }


def add(world,street):
    start=len(street.records)
    offset=len(street.visits.visits)
    watch=len(street.torches)

    def stand(where,job,look,point,heading,day=True):
        street.add(where,job,look,[(*point,0.)],heading,sun=day,clearance=.37)

    def turn(where,job,look,steps,day=True,torch=False):
        leg=[(*pt,6.41 if i in (0,len(steps)-1) else .16) for i,pt in enumerate(steps)]
        street.add(where,job,look,leg,sun=day,torch=torch,clearance=.382)

    stand('Flower court','tie fresh garlands','Gardener',(255.193,311.211,MARKET),90.)
    stand('Flower court','weigh the honey','Seller',(261.294,311.236,MARKET),90.)
    stand('Flower court','inspect a jar','GardenMatron',(261.501,314.323,MARKET),-90.)
    stand('Taper workshop','count the delivery','Clerk',(262.566,295.171,MARKET),90.)
    turn('Taper workshop','carry stock in through the service door','BalePorter',
         [(273.104,301.589,MARKET),(267.36,301.589,MARKET),
          (267.36,293.28,MARKET),(261.233,293.28,MARKET)])
    turn('Flower court','secure the stalls','GardenGuard',
         [(252.474,318.582,MARKET),(269.65,318.582,MARKET)],False,True)
    turn('Orchard landings','make an afternoon circuit','GardenOlive',
         [(240.29,333.432,MARKET),(240.29,369.179,MARKET)])
    turn('Rafters','inspect the slatted walk','Wayfarer',
         [(240.347,380.62,PERGOLA),(240.347,408.72,PERGOLA)],False,True)
    stand('Basket room','separate the cane','CourtyardElder',(226.09,390.421,PERGOLA),180.)
    stand('Orchard landings','refill the pitcher','WaterCarrier',(227.057,376.421,MID),16.)
    from east_slopes_service import NURSERY, SHED
    turn('Couriers lane','mark incoming loads','Steward',
         [(280.645,314.77,SHED),(280.645,332.147,SHED)])
    turn('Thyme steps','refill the lower pitchers','WaterCarrier',
         [(256.113,383.641,THYME),(256.113,399.652,THYME)])
    stand('Fruit shed','line the baskets','GardenAsh',(274.1,361.478,BASKETS),-90.)
    stand('Growing beds','pot the cuttings','GardenOchre',(271.871,381.947,NURSERY),180.)
    records=street.records[start:]
    assert len(street.visits.visits)-offset==len(records)
    return dict(count=len(records),day=sum(row['day'] for row in records),
                walking=sum(len(row['points'])>1 for row in records),
                torches=street.torches[watch:])
