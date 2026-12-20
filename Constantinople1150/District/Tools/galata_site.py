"""Survey anchors for the two Galata landmarks, in metres.

See Docs/Galata.md. Keep the geography separate from the cameras and
from the Bosporus walk. The public coordinates are map hints. The
rectangle's azimuth and the height of its platform are interpretations.
"""
from math import cos, sin, radians, hypot, atan2, degrees
from stonework import local, rot, ROOT, inspection, stop, writebytes
from panorama import SEA
from galata_sight import GENOESE, ROAD_VIEW

# Museum footprint and reconstructed rectangle, east and south in
# City/Source/geography.py's AEQD. Derived with © OpenStreetMap
# contributors (ODbL) and Sağlam fig. 1–2, 2024. See Docs/Galata.md.
# The two Wikidata POIs serve as independent cross-checks only.
BYZANTINE = (-293.55, -1565.98)
HILL = local(*GENOESE)
FORT = local(*BYZANTINE)
HILL_LEVEL = 35.
TIP = 62.59
RADIUS = 16.45/2
BEARING = -52.-33.5   # Longest frontage of the mosque, rounded
BANK = -38.-33.5      # Generalised shore, independent of the walls
SUMMIT = rot(HILL[0]-FORT[0],HILL[1]-FORT[1],-BANK)
WIDTH, DEPTH = 40.,50.
LIP = 1.16

def station(u,v,h):
    x,y=rot(u,v,BEARING)
    return (FORT[0]+x,FORT[1]+y,SEA+h)

def bank(u,v,h):
    x,y=rot(u,v,BANK)
    return (FORT[0]+x,FORT[1]+y,SEA+h)

def on_hill(u,v,h):
    x,y=rot(u,v,BEARING)
    return (HILL[0]+x,HILL[1]+y,SEA+HILL_LEVEL+h)

def angle(eye,aim):
    a,b,c=(x-y for x,y in zip(aim,eye))
    return degrees(atan2(c,hypot(a,b))),degrees(atan2(b,a))

def cameras():
    # These are lenses over the unwalkable scenery. The player stays
    # where the map was opened, even when the selected view is at sea.
    from galata_barrier import across
    return (
        ('Both',bank(-126.,256.,13.1),bank(-19.,0.,22.7),41.),
        ('Harbour',bank(-51.,100.,12.7),bank(-.7,5.,9.2),52.),
        ('Chain',station(1.,45.2,3.76),station(-9.55,31.3,1.979),64.),
        ('Hill',on_hill(-60.,133.,18.5),on_hill(0.,0.,30.3),53.),
        ('Passage',across(27.,-49.,6.34),across(19.6,0.,3.61),81.),
    )

def views():
    stops=[]
    data=['// Generated from Tools/galata_site.py. Camera positions in metres.']
    for label,eye,aim,fov in cameras():
        pitch,yaw=angle(eye,aim)
        x,y,z=eye
        stops.append(stop(label,x,y,z-1.699,pitch,yaw,2.1)+[fov])
        data.append('    {%.6f,%.6f,%.6f,%.6f,%.6f,%.3ff},' % (*eye,pitch,yaw,fov))
    inspection('Galata',stops)
    early=[['Early'+s[0],*s[1:]] for s in stops]
    dusk=[['Dusk'+s[0],*s[1:8],True,s[9]] for s in stops]
    inspection('GalataShow',stops+early+dusk)
    trial=[]
    for label,index,wait in [('Open',2,1.7),('Raise',2,3.12),('Raised',2,4.16),
           ('ClosedWide',4,1.8),('Lower',4,2.73),('Reverse',4,1.18),
           ('Release',4,5.76),('OpenAgain',2,1.79)]:
        rec=stops[index].copy()
        rec[0]=label
        rec[6]=wait
        trial.append(rec)
    inspection('GalataChain',trial)
    # Approach on foot. Use the real player's closest lens to check
    # what clears the roofs from this flat landing in Sea Road.
    x,y,z=ROAD_VIEW
    pitch,yaw=angle((x,y,z+1.699),on_hill(0.,0.,44.))
    inspection('GalataRoad',[
        stop('Road',x,y,z,pitch,yaw,1.84),
        stop('Lens',x,y,z,pitch,yaw,2.43)+[10.],
        stop('Evening',x,y,z,pitch,yaw,2.43,True,True)+[10.]])
    writebytes(ROOT/'Source'/'Regia'/'GalataViews.inl',('\n'.join(data)+'\n').encode())
