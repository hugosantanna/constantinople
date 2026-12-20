"""On-foot proof and repeatable inspection views for the upper streets."""
from math import atan2,degrees
from stonework import stop,inspection
from headland_plan import LEVEL,PORTAL,WELL,END,grade

# From the north walk, round the two blocks and back. Every coordinate
# after the first is reached on foot. Underscores suppress extra stills.
APPROACH=[
    ('North',14.26,-39.651),('_Steps',23.459,-38.822),
    ('Treasury',39.424,-39.476),('_Chapel',53.461,-39.28),
    ('HighWalk',63.51,-39.88),('Passage',64.59,-57.83),
    ('Orchards',76.059,-57.802),('_Join',77.02,-66.982),
    ('Climb',79.721,-68.394),('_Hill',81.,-72.),('Crest',81.09,-109.6),
    ('Street',80.72,-117.9)]
ROUND=[
    ('WineShop',78.986,-142.3),('Stalls',78.558,-161.),
    ('GardenGate',77.3,-181.),('Lane',77.422,-199.423),
    ('Houses',79.819,-220.45),('Crossing',78.86,-241.614),
    ('StepsAbove',81.4,-250.17),('Headland',*END),
    ('Return',83.5,-253.12),('West',46.9,-251.61),
    ('Enclosure',48.81,-222.),('_Turn',48.46,-206.),
    ('Lodgings',49.69,-178.45),('Water',48.1,-160.),
    ('Work',47.32,-145.),('Below',48.25,-119.2),('_Mouth',80.72,-117.9)]
VIEWS={'Passage':0,'WineShop':13,'Stalls':-4,'GardenGate':184,'Headland':-27,'Return':164,
       'Enclosure':-160,'Lodgings':-143,'Water':-4,'Work':12,'BackPassage':164,'BackNorth':119}

def surface(x,y):
    return float(grade(y))-.012 if x>29. and y<-69. else -.023

def journey(name,path,views=None,dusk=100000):
    camera=[]
    for i,point in enumerate(path):
        label,x,y=point[:3]
        _,u,v=path[min(i+1,len(path)-1)][:3]
        yaw=(views or {}).get(label,degrees(atan2(v-y,u-x)))
        foot=point[3] if len(point)>3 else surface(x,y)
        still=not label.startswith('_')
        camera.append(stop(label,x,y,foot,-3.1,yaw,1.17 if still else .13,i==0,i>=dusk))
    inspection(name,camera)


def routes():
    back=[('_Back'+a.strip('_'),x,y) for a,x,y in reversed(APPROACH[:-1])]
    for j in (0,4,5,10):
        a,x,y=back[j]
        back[j]=a[1:],x,y
    trip=APPROACH+ROUND+back
    journey('HeadlandWalk',trip,VIEWS)
    journey('HeadlandDusk',trip,VIEWS,dusk=0)
    journey('HeadlandTurn',trip,VIEWS,dusk=len(APPROACH)+8)
    journey('WineWalk',[('Approach',78.63,-139.87),('Arch',86.,-140.),
            ('Hall',90.493,-139.971),('Counter',92.689,-137.321),
            ('Tables',92.018,-140.163),('Cups',91.806,-144.522),
            ('Gallery',91.967,-140.02),('Back',80.39,-140.)],
            {'Hall':-48,'Counter':26,'Cups':180,'Gallery':183},4)
    journey('InnWalk',[('Approach',49.79,-182.61),('Court',42.141,-182.61),
            ('Steps',42.588,-186.25),('_Foot',42.59,-187.48),
            ('Landing',42.588,-194.397,LEVEL+3.311),
            ('Gallery',39.37,-194.38,LEVEL+3.311),('Room',39.31,-186.041,LEVEL+3.311),
            ('Beds',35.128,-186.041,LEVEL+3.311),('_Outside',39.244,-186.041,LEVEL+3.311),
            ('Windows',39.39,-194.34,LEVEL+3.311),('_Top',42.585,-194.34,LEVEL+3.311),
            ('Yard',42.585,-186.412),('_Axis',42.555,-182.61),('Street',49.81,-182.61)],
            {'Court':193,'Landing':141,'Gallery':86,'Beds':-141,'Windows':125,'Yard':88},8)
    journey('GardenWalk',[('East',77.,-181.76),('Gate',69.8,-181.76),('Fountain',65.48,-181.76),
            ('Herbs',65.12,-183.91),('Vines',60.54,-183.92),('Arbour',59.1,-181.76),
            ('Inn',49.14,-181.76)],{'Gate':175,'Fountain':180,'Vines':-94,'Arbour':131})
    journey('ChapelYard',[('Road',48.854,-222.19),('Court',40.318,-222.19),
            ('Slabs',33.014,-222.19),('Porch',32.116,-235.98),('Oratory',36.131,-235.98),
            ('Outside',32.261,-235.98),('_Bend',32.283,-222.19),('Back',48.54,-222.19)],
            {'Court':143,'Slabs':-43,'Porch':2,'Oratory':0,'Outside':62})
    cameras=[
        ('Gate',64.59,-57.83,-1,6),('Grade',81.03,-78.47,-90,2),
        ('Upper',81.17,-116.77,-102,1),('Table',91.81,-141.017,-120,-15),
        ('Tavern',78.036,-143.234,16,5),('Street',78.871,-129.568,-121,0),
        ('Water',73.76,-159.17,-174,-4),('Garden',69.63,-181.76,179,-5),
        ('Burials',39.99,-222.41,137,-7),('Lodging',42.183,-181.721,-147,5),
        ('Houses',78.529,-216.273,-134,3),('Headland',*END,-27,-6),
        ('Return',79.251,-109.341,87,3)]
    inspection('HeadlandViews',[stop(label,x,y,surface(x,y),pitch,yaw,2.2,True)+[76.]
               for label,x,y,yaw,pitch in cameras])
    # Matched exposures, including a dark open house next to occupied ones.
    hours=[]
    for key,x,y,yaw,pitch in [('Lime',79.136,-138.691,191.,6.),
                              ('Lane',78.758,-212.916,-118.,5.),
                              ('Empty',76.813,-182.693,2.,5.)]:
        for title,evening,late in [('Day',False,False),('Evening',True,False),
                                  ('Late',True,True),('Morning',False,False)]:
            hours.append(stop(key+title,x,y,surface(x,y),pitch,yaw,3.6,True,evening)+[76.,late])
    inspection('HouseHours',hours)
    inspection('HeadlandShoulder',[stop(label,x,y,surface(x,y),pitch,yaw,1.87,True,
               label in ('Water','Garden','Return')) for label,x,y,yaw,pitch in cameras if
               label in ('Gate','Grade','Street','Headland','Water','Garden','Return')])


if __name__=='__main__':routes()
