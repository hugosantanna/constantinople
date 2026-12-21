"""Independent working groups for the palace food yards and their back lanes."""
from random import Random

from city_cast import role, WORK
from east_kitchens_levels import HIGH, LOW, WINE, GALLERY, STORES


def add(world,street):
    saved=street.rng
    street.rng=Random(220914)
    first=len(street.records)
    try:
        _people(street)
    finally:
        street.rng=saved
    rows=street.records[first:]
    return dict(residents=len(rows),daytime=sum(r['day'] for r in rows),
                routes=sum(len(r['points'])>1 for r in rows))


def _people(street):
    def work(kind,model,x,y,z,a,talk=False,day=True):
        street.add('KitchenCourts',kind,model,[(x,y,z)],facing=a,talk=talk,
                   sun=day,clearance=.262)
        if model=='YardSweep':
            role(street.visits,WORK)

    def carry(kind,model,stops,dwell=(4.71,7.16),day=True):
        # A return along each bend is important on the half landings.
        route=[(*point,dwell[0] if j==0 else dwell[1] if j==len(stops)-1 else 0.)
               for j,point in enumerate(stops)]
        street.add('KitchenCourts',kind,model,route+route[-2:0:-1],
                   sun=day,clearance=.263)

    work('look into the hearth','Cook',32.31,255.22,HIGH,-91.,day=False)
    work('mix the herbs','Spice',32.38,259.673,HIGH,87.)
    work('count the loaves','Baker',43.915,259.693,HIGH,96.)
    work('receive the bread list','Clerk',49.211,262.149,HIGH,89.,True)
    work('sweep beside the ovens','YardSweep',28.242,256.775,HIGH,163.)
    carry('bring flour to the oven','BalePorter',
          [(37.571,253.525,HIGH),(37.571,266.811,HIGH),(41.485,268.734,HIGH),
           (50.151,268.734,HIGH)],(5.83,4.219))
    carry('collect the dawn list','Attendant',
          [(25.279,269.715,HIGH),(30.192,271.283,HIGH),(47.887,271.283,HIGH),
           (52.481,275.282,HIGH),(58.122,275.282,HIGH)],(5.311,7.913),False)
    carry('take the east delivery','WaterCarrier',
          [(104.517,246.816,-8.2884),(100.61,246.816,GALLERY),(99.117,247.739,GALLERY),
           (98.538,249.431,GALLERY),(98.538,251.041,GALLERY),
           (98.538,259.031,GALLERY),(94.87,259.031,GALLERY),
           (87.084,259.031,-3.817),(85.136,259.031,-3.817),(77.35,259.031,HIGH),
           (72.484,259.031,HIGH),(68.61,255.427,HIGH)],(6.41,3.21))
    carry('carry provisions to the gallery','BalePorter',
          [(104.82,317.184,-9.59545),(99.78,317.184,STORES),(97.945,317.184,STORES),
           (97.945,313.37,STORES),(93.469,303.6,GALLERY),(93.469,293.64,GALLERY),
           (90.631,290.983,GALLERY)],(7.811,6.623))
    carry('check the gallery lamps','Steward',
          [(91.341,289.271,GALLERY),(91.341,270.581,GALLERY),(91.915,267.266,GALLERY),
           (98.184,267.266,GALLERY),(98.184,281.744,GALLERY)],(2.719,7.48),False)
    carry('carry a note through the court','Courier',
          [(66.617,350.616,LOW),(66.617,313.37,LOW),(66.617,309.186,-1.987),
           (66.617,307.784,-1.987),(66.617,303.6,HIGH),(66.617,280.367,HIGH),
           (62.157,275.213,HIGH)],(5.812,9.51))
    carry('bring the wine tally','DockCooper',
          [(92.279,331.732,-8.113),(92.279,327.537,-8.113),(99.276,327.537,-8.113),
           (99.276,328.93,-8.113),(99.276,340.06,LOW),(99.276,345.817,LOW),
           (86.166,345.817,LOW),(86.166,348.721,LOW)],(8.714,5.713))
    work('tend the herb pots','Gardener',43.761,287.668,HIGH,-88.)
    work('sort the amphorae','Ceramist',90.476,278.46,GALLERY,178.)
    work('clear the store stair','YardSweep',96.214,325.997,-8.113,179.)
    work('inspect the porters load','CourierClerk',90.973,331.644,-8.113,92.,True)
    carry('bring the first wine up','Tavern',
          [(27.125,340.622,WINE),(27.125,328.6,WINE),(27.125,325.,HIGH),
           (27.125,314.11,HIGH),(30.816,311.952,HIGH)],(4.916,9.741))
    work('measure garden greens','GardenMatron',78.156,292.613,HIGH,182.)
    work('weigh the morning fruit','Seller',78.091,276.615,HIGH,179.)
    carry('bring a cloth to the table','Spinner',
          [(28.541,295.895,HIGH),(26.517,295.895,HIGH),(26.517,291.264,HIGH),
           (25.162,291.264,HIGH)],(5.176,8.945))
    carry('tend the upper chamber','Attendant',
          [(22.765,290.771,HIGH+3.768),(28.185,290.771,HIGH+3.768),
           (29.488,292.935,HIGH+3.768)],(8.631,13.811),False)
    work('count the wine jars','Steward',23.572,342.869,WINE,94.)
    work('receive the pressed fruit','Cook',37.595,345.785,WINE,92.)
    work('bind the cask hoops','DockCooper',87.619,324.379,-8.113,197.)
    work('check the garden scales','Clerk',87.633,349.723,LOW,89.)
    work('lay out the bread','Widow',56.062,339.177,LOW,1.)
    carry('fetch a flask from the stores','WaterCarrier',
          [(63.431,318.189,LOW),(59.834,318.189,LOW),(53.4,318.189,LOW),
           (40.,318.189,HIGH),(37.324,318.189,HIGH),(37.324,308.546,HIGH)],
          (3.316,6.91))
    carry('inspect the fruit trees','GardenOlive',
          [(87.512,298.891,HIGH),(87.512,270.412,HIGH),(88.421,268.451,HIGH)],
          (11.223,4.839))
    carry('take oil to the lower court','Wayfarer',
          [(69.716,345.211,LOW),(69.716,322.106,LOW),(69.153,314.714,LOW),
           (70.212,313.037,LOW),(75.385,312.677,LOW),(79.942,310.912,LOW)],
          (8.318,7.167),False)
    from east_kitchens_bridge import walk as approach
    carry('send the list to reception','CourierClerk',approach()[1:-1],(8.05,14.41))
