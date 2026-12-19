"""Build the skyline studies and their scripted camera checks, without collision."""
from math import atan2, degrees, hypot

from stonework import inspection, stop
from landmark_arena import hippodrome
from landmark_churches import eirene, sergios, apostles, pantokrator
from landmark_civic import civic


# Eye, focus and horizontal field of view. Points in district metres.
VIEWS = (
    ('EireneEast', (63.,-144.,25.), (-14.,-181.,16.), 66.),
    ('EireneWest', (-101.,-226.,28.), (-27.,-180.,15.5), 65.),
    ('Vaults', (-9.,-119.,20.), (-16.,-177.,18.), 69.),
    ('SouthLane', (-108.69,139.57,64.35), (-182.,321.,9.), 82.),
    ('NorthGate', (-210.5,190.6,3.28), (-214.,206.,4.19), 82.),
    ('Course', (-203.,268.,4.15), (-178.,432.,9.), 72.),
    ('Kathisma', (-215.,358.,16.9), (-139.,401.,11.8), 61.),
    ('Obelisks', (-231.,509.,28.1), (-179.,471.,11.8), 83.),
    ('Sphendone', (-252.,763.,7.4), (-184.,648.,-1.5), 71.),
    ('FromSea', (-343.,763.,136.), (-183.,487.,4.), 70.),
    ('Sergios', (-171.,936.,10.), (-224.,889.,-14.), 54.),
    ('Forum', (-541.,331.,65.), (-641.,387.,27.), 69.),
    ('Porphyry', (-603.,417.,31.), (-641.,387.,35.), 83.),
    ('Valens', (-1957.,251.,52.), (-2150.,425.,13.), 77.),
    ('Arcade', (-2084.,489.,3.7), (-2138.,425.,12.), 68.),
    ('Pantokrator', (-2228.,-42.,29.), (-2296.,2.,7.), 59.),
    ('Apostles', (-2678.,443.,79.), (-2822.,350.,45.), 59.),
    ('Goths', (38.,-837.,10.), (4.,-824.,3.), 59.),
)


def views():
    stops = []
    for name, eye, focus, lens in VIEWS:
        dx,dy,dz = (u-v for u,v in zip(focus,eye))
        pitch = degrees(atan2(dz,hypot(dx,dy)))
        yaw = degrees(atan2(dy,dx))
        x,y,z = eye
        stops.append(stop(name,x,y,z-1.699,pitch,yaw,1.9,True)+[lens])
    inspection('LandmarkFlight',stops)


def build():
    hippodrome()
    eirene()
    sergios()
    pantokrator()
    apostles()
    civic()
    views()
