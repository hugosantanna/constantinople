"""The wall works at Blachernai, visible c. 1150 vignette.

Call build() in the district after the landmark meshes. WORKERS is a separate
cast contract in world church metres, at the top surface under the feet.
See Docs/BlachernaiWorks.md for dates and the limits of the reconstruction.
"""
from math import atan2, degrees, hypot

from blachernai_wall import ORIGIN, fortifications
from blachernai_yard import CREW, HOIST, yard
from stonework import inspection, stop


def world(x, y, z):
    return ORIGIN[0]+x, ORIGIN[1]+y, z


WORKERS = tuple((label, activity, *world(x,y,z), yaw)
                for label, activity, x,y,z,yaw in CREW)

# Eyes and focus relative to ORIGIN. Values use true eye Z, then compensate for
# the pawn eye offset once, when serializing to the district inspection route.
VIEWS = (
    ('WallBend', (-8.,67.,32.), (0.,-2.,15.92), 76.),
    ('WallApproach', (-19.24,14.67,11.54), (-22.22,-3.72,11.673), 53.),
    ('WallLift', (22.78,20.02,14.986), (13.31,-.78,17.215), 66.),
    ('WallLanding', (14.58,6.507,13.53), (11.18,3.46,12.72), 59.),
    ('WallHoist', (12.15,.427,20.915), (9.45,-.81,20.233), 53.),
    ('WallDresser', (17.25,-5.20,21.44), (14.15,-1.50,20.04), 47.),
    ('WallLine', (14.67,-4.84,20.93), (17.31,-2.47,20.21), 55.),
    ('WallArcade', (-1.57,-27.19,12.49), (-15.421,-6.66,12.55), 67.),
    ('WallStair', (17.822,-30.18,16.93), (17.181,-7.488,15.09), 70.),
    ('WallHigh', (51.94,33.723,38.419), (2.322,-1.935,17.184), 77.),
)


def views():
    stops = []
    for label, eye, target, fov in VIEWS:
        dx,dy,dz = (a-b for a,b in zip(target,eye))
        pitch = degrees(atan2(dz,hypot(dx,dy)))
        yaw = degrees(atan2(dy,dx))
        x,y,z = world(*eye)
        stops.append(stop(label,x,y,z-1.699,pitch,yaw,1.9,True)+[fov])
    inspection('WallFlight',stops)


def build():
    fortifications()
    yard()
    views()
