"""Transfer existing inspection stops to a silent, throttled DX12 stills review.
Never substitute these views for real walking or performance measurements.
"""
import sys,json
from pathlib import Path
dist=Path(__file__).resolve().parents[1]
def line(folder,spec):
    records=[]
    for entry in spec.strip().splitlines():
        name,*labels=entry.split()
        stops={p[0]:p for p in json.loads((folder/(name+'.json')).read_text('utf8'))['stops']}
        for label in labels:
            p=stops[label][:]
            p[0]=name+label
            p[6:8]=[3.5 if len(records)==0 else 2.53,True]
            records.append(p)
    return records
courts="""
Enter WalkUp Inside Merchant
WellHouse Facade Inside Upstairs Balcony
HousePortrait Yard Timber Upper Lamps
Hearth Room Windows
RoomLife Wool Quern
People Weaver Counter Buyer
Details Wheel Loaves
Ambo High
Platform Doorway ThreeQuarters
Sacristy Crossing
Chasing Balance Evening
Joined Arrival Inside
WalkEast Apse
Dome Gold Square
"""
tour="""
Headway Start Mile West Horse
Crowd Atrium Water Narthex Aisle Prayer Plaza Dyers
Passage Front Cup Fountains
Exchange Square Stalls Wagon
Weavers Yard Loom
HouseLoom Room
WellHouse Door Table
HousePortrait Dinner View
Chalke Forum Chalke Icon
Font Western Octagon Niche
Zeuxippos Front Through Loom
Shuttles Fly
Terrace Upper View Sea Dome
Horizon Marmara
Ambulatory Apse Stair
Dome Crown FromWest
"""
def write(folder,title,records):
    assert len(set(p[0] for p in records))==len(records)
    target=folder/(title+'.json')
    target.write_text(json.dumps({'stops':records},indent=1,ensure_ascii=False)+'\n','utf8')
    print(f'{target} has {len(records)} cameras')
if __name__=='__main__':
    source=dist/(sys.argv[1] if len(sys.argv)>1 else 'Saved/DistrictReview')
    write(dist/'Saved'/'DistrictReview','Showcase',line(source,courts))
    write(dist/'Saved'/'DistrictReview','Sightseeing',line(source,tour))
