"""Assemble a short continuous or multi-site simulation for null RHI checks.
Use distinct labels to keep original rendered evidence intact.
"""
from stonework import *
def combine(label,routes):
    entries=[]
    for part in routes:
        group=json.loads((TESTS/(part+'.json')).read_text('utf8'))['stops']
        for index,waypoint in enumerate(group):
            waypoint[0]='_'+part+'_'+waypoint[0].strip('_')
            if not index:waypoint[7]=True
            waypoint[6]=min(.19,waypoint[6])
            entries.append(waypoint)
    inspection(label,entries)
    print(label,len(entries),'stops')
def routes():
    combine('UpperCheck',['Ambo','EastStair','Lower','Platform','Sacristy','Arcades','Dome','Joined','Coronet','Chasing'])
    combine('HomeCheck',['Hearth','RoomLife','HouseLoom','Weavers','Artisans','Enter'])
    combine('SouthCheck',['WellHouse','HousePortrait','SideWalk','Courts'])
if __name__=='__main__':routes()
