"""Fixed First Hill review eyes. Positions and look targets are in metres.

These are photographs, separate from the walking checks in east_paths.
The same cameras can be repeated in the Windows build.
"""
from math import atan2, degrees, hypot

from east_gold import CAMERAS as GOLD
from east_grove import CAMERAS as GROVE
from east_enclosure import CAMERAS as WALL
from east_porphyra import CAMERAS as PURPLE
from east_seawall import CAMERAS as TOWERS
from east_ropeyard import CAMERAS as REPAIRS
from east_hawsers import CAMERAS as LANES
from east_westhill import CAMERAS as HILL
from east_westwood import CAMERAS as WOOD
from east_banquet import CAMERAS as FEAST
from marmara_site import world as coast
import stonework as sw


def select(shots,names):
    for name in names.split():
        yield (name,*shots[name])


def shores():
    # The first exposure follows the western bird's first approach.
    yield 'Post',(9.518,823.356,-31.35),(3.707,819.707,-32.26),36
    for name,eye,aim,angle in (
        ('Net',(-55.66,43.614,2.987),(-62,47.42,1.),63),
        ('Fisher',(-65.437,53.31,1.689),(-62.345,47.417,.971),59),
        ('Launch',(-34.35,13.27,3.252),(-46,11.25,1.587),74),
        ('WestGate',(-66.753,12.83,3.182),(-66.,0.,4.62),81),
        ('HarbourLion',(-66.3,16.8,3.62),(-69.67,7.83,5.026),35),
        ('HarbourColumns',(-65.913,18.74,3.829),(-69.85,7.89,3.85),51),
        ('WestEntry',(-65.779,-3.04,3.059),(-66.,-19.,3.71),77),
        ('Shade',(36.16,6.815,3.03),(36.79,2.184,2.52),63),
        ('West',(-22,13.5,4.3),(-59,0,9),72),
        ('Quay',(-24.41,9.,3.083),(-3.135,5.205,3.58),74),
        ('Harbour',(-38,142,81),(-.5,11,4),78),
        ('Moles',(95,81,47),(-5.5,10,8),73),
        ('Packet',(27.64,9.,3.21),(38,13.6,1.468),68),
        ('Stair',(3.2,12.19,3.28),(0,-5,6.8),71),
        ('East',(24.9,38,4),(58,0,10),78),
        ('Mast',(-2,-17,10),(.5,33,2),69),
        ('Flank',(78,48,3.3),(-11,-14,10.),82),
        ('Sea',(5.1,26.351,4.031),(-37.41,153.55,5.615),73),
        ('Loggias',(-52,46,63),(-8,-70,22),75),
        ('Facade',(-64.5,84.351,10.331),(-14.,-6.521,7.544),63),
    ):
        yield name,coast(*eye),coast(*aim),angle


GARDENS=[
    ('SouthHill',(312.29,745.,170.),(103.,441.,-8.),75),
    ('UpperGardens',(230.,299.,61.),(85.,411.,-4.),72),
    ('OldCourt',(5.,475.,53.),(66.,403.,-4.),77),
    ('NorthDoor',(65.,362.644,-2.392),(64.3,407.,-.4),82),
    ('Aisle',(33.41,405.139,-2.5),(65.,402.,-1.702),77),
    ('Apsed',(71.91,421.918,-2.46),(65.,437.947,-1.78),76),
    ('Pool',(78.,391.39,-2.419),(62.,402.341,-2.99),74),
    *select(GROVE,'Threshold Vines GardenArcade Sledge SpringCourt BronzeBird CypressBend Underpass'),
    ('HalfMoon',(111.,548.,53.),(58.,484.,-5.),69),
    ('Spouts',(76.9,487.5,-6.579),(42.45,484.,-3.325),82),
    ('SigmaAxis',(76.28,484.32,-6.375),(61.28,484.105,-6.158),81),
    ('SigmaLion',(62.675,472.896,-6.644),(52.972,475.315,-7.107),74),
    ('NeaRam',(150.048,522.790,-13.364),(144.323,520.992,-13.731),53),
    ('Sigma',(49.33,482.76,-6.65),(30.51,484.05,-3.77),77),
    ('Ceremony',(71.51,477.914,-6.54),(66.534,483.407,-6.22),72),
    ('WaterGardens',(228.,484.,57.),(156.,413.,-10.813),67),
    ('Bower',(123.48,368.5,-7.69),(122.74,377.383,-8.78),77),
    ('KitchenGarden',(141.,437.53,-11.93),(153.618,449.768,-12.12),76),
    ('Apricots',(148.23,411.,-11.93),(151.447,424.371,-11.27),77),
    ('LowerGallery',(166.,461.17,-11.93),(165.25,425.51,-10.57),77),
    ('Sluice',(170.09,390.92,-11.934),(176.5,387.09,-12.66),70),
    ('Wicket',(213.423,436.43,-11.96),(168.95,435.121,-10.84),77),
]


PALACE=[
    ('MagnauraCourt',(134.12,202.8,-6.54),(175.,202.8,-4.61),69),
    ('MagnauraHall',(176.75,201.873,-6.54),(199.,202.814,-4.296),83),
    ('Reception',(193.88,202.97,-6.54),(201.2,202.637,-5.74),66),
    *select(WALL,'GuardGate LowerWall GuardRoom FromTheWall DownTheStair GardenPostern'),
    ('NeaAbove',(153.574,548.07,2.),(166.,515.,-8.),73),
    ('Nea',(160.762,518.417,-13.35),(171.,511.37,-11.068),73),
    ('Crossing',(164.331,515.059,-13.1),(166.511,514.056,-3.012),88),
    *select(GOLD,'Terrace Tripeton ThroneHall Crown Throne Timekeeper Roses Reservoir Atrium Chapel Shrine Pharos Apse'),
    ('Arms',(142.882,559.01,-13.33),(140.197,548.623,-13.28),69),
    ('Silks',(8.,605.,-10.889),(8.,622.44,-8.672),74),
    ('Pillars',(9.638,615.909,-10.88),(34.92,618.48,-9.361),75),
    ('Reading',(52.282,652.38,-16.525),(58.331,664.874,-15.664),78),
    ('MarbleGuide',(48.258,668.52,-16.529),(35.67,616.88,-11.72),79),
    ('Seaward',(8.,658.,-16.53),(11.594,678.881,-16.775),79),
    ('LoggiaRoofs',(-74.645,694.,56.),(39.57,649.6,-16.141),64),
    *(('Purple'+name,*entry) for name,entry in PURPLE.items()),
]


SERVICES=[
    ('FoodYards',(26.,355.,37.),(57.,289.,-1.),76),
    ('Ovens',(38.,274.9,1.865),(38.,256.187,2.427),77),
    ('Bread',(39.,259.,1.861),(39.76,253.5,1.534),76),
    ('StaffRoad',(54.,274.02,1.85),(24.,274.9,2.149),74),
    ('Delivery',(98.29,260.2,-6.127),(78.,260.2,1.861),78),
    ('Herbs',(49.6,291.2,1.862),(65.,291.2,1.984),76),
    ('Casks',(32.475,342.547,.929),(33.99,348.,.358),73),
    ('Stores',(99.78,315.9,-7.289),(78.,317.,-2.12),77),
    ('FlowerSellers',(263.22,317.141,-18.60),(258.355,310.13,-18.697),76),
    ('Tapers',(259.607,296.63,-18.60),(254.821,291.822,-18.749),78),
    ('Pergola',(241.263,381.706,-19.25),(241.127,399.646,-18.77),71),
    ('OrchardDescent',(216.51,364.,-11.926),(254.,364.,-20.38),72),
    ('LoadingAlley',(287.008,315.407,-23.36),(284.195,334.84,-22.81),76),
    ('Matting',(286.641,321.343,-23.543),(291.01,324.199,-23.453),78),
    ('Wax',(261.168,303.741,-18.60),(258.71,297.97,-17.937),74),
    ('LowerStreets',(277.584,395.64,-23.998),(255.802,394.279,-21.97),69),
    ('EasternWay',(206.838,530.365,-24.668),(208.467,504.94,-21.72),79),
    ('FountainHouse',(209.075,507.003,-22.89),(201.888,505.298,-22.725),79),
    ('Ridgeway',(164.32,599.,-25.219),(119.,609.187,-14.83),77),
]


def write():
    groups={'EastViews':GARDENS,'EastCourtViews':PALACE,'EastHouseViews':SERVICES,
            'EastHarbourViews':list(shores()),
            'WestHillViews':[(name,*pose) for part in (HILL,WOOD) for name,pose in part.items()],
            'BanquetViews':[(name,*pose) for name,pose in FEAST.items()],
            'MarmaraViews':[(name,*pose) for part in (TOWERS,REPAIRS,LANES) for name,pose in part.items()]}
    table={name:(eye,aim,angle) for group in groups.values() for name,eye,aim,angle in group}
    assert len(table)==sum(map(len,groups.values()))
    groups['EastNight']=list(select(table,
        'SouthHill Pool Vines GardenArcade SpringCourt Sigma Spouts LowerGallery Ovens '
        'Casks FlowerSellers Reception GuardGate GuardRoom Nea ThroneHall Chapel Arms Silks Reading '
        'BanquetEntry BanquetHoist '
        'PurpleOuterCourt PurpleBedchamber PurpleSea Stair Harbour HarbourLion Flank Sea '
        'RiggingLoft TowerBench WesternHoist HillWheelwright HillLongStair HillSailmakers WestwoodGrapes'))
    for route,shots in groups.items():
        stops=[]
        for name,(x,y,z),(tx,ty,tz),angle in shots:
            yaw=degrees(atan2(ty-y,tx-x))
            pitch=degrees(atan2(tz-z,hypot(tx-x,ty-y)))
            # Allow a few seconds at cuts between distant terraces, particularly
            # across the bright street and the shaded work rooms.
            hold=5.2 if not stops else 3.35
            if route=='EastHarbourViews':
                # Preserve the first bird's landing and the passing boats.
                hold=2.92 if name=='Post' else 2.05
            stops.append(sw.stop(name,x,y,z-1.699,pitch,yaw,hold,True,route=='EastNight')+[angle])
        sw.inspection(route,stops)
    return {name:len(group) for name,group in groups.items()}
