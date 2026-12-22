"""Matched before/after cameras at street and saddle heights."""
from math import atan2, degrees, hypot

import stonework as sw
from stable_sites import LANDING, MARKET, PALACE


def views():
    from stable_yard import SHED
    from monastery_site import point
    stops=[]

    def shot(label,site,p,q,fov=74.,night=False):
        here=site.at if site else lambda *r:point(*SHED.pt(*r))
        x,y,z=here(*p)
        a,b,c=here(*q)
        yaw=degrees(atan2(b-y,a-x))
        pitch=degrees(atan2(c-z-1.699,hypot(b-y,a-x)))
        code='S%02d%s'%(len(stops),label)
        stops.append(sw.stop(code,x,y,z,pitch,yaw,4.6 if not stops else 2.55,True,night)+[fov])

    shot('PoloGround',PALACE,(4.,-12.45,-.90),(9.,1.,2.41),82.)
    shot('ImperialApproach',PALACE,(-2.75,-8.8,-.57),(6.,.45,1.93),78.)
    shot('Court',PALACE,(8.9,-4.75,-.173),(6.95,1.6,1.71),83.)
    shot('Bay',PALACE,(2.8,-.96,0.),(1.95,2.21,1.24),69.)
    shot('Grey',PALACE,(7.763,.12,0.),(8.93,1.81,1.36),70.)
    shot('Water',PALACE,(4.47,.088,0.),(5.995,1.471,.83),79.)
    shot('TackDoor',PALACE,(15.37,-3.18,-.1),(16.,.7,1.871),72.)
    shot('TackRoom',PALACE,(16.,1.36,0.),(16.11,4.26,1.24),82.)
    shot('Roof',PALACE,(14.,1.08,0.),(10.,2.87,4.15),87.)
    shot('Gable',PALACE,(25.58,1.8,.011),(17.42,2.8,1.87),74.)
    shot('UpperBank',PALACE,(11.,14.,.69),(7.78,4.6,1.87),82.)
    shot('Shed',LANDING,(-1.03,-4.15,0.),(3.3,1.98,1.39),77.)
    shot('Unload',LANDING,(1.56,-1.02,0.),(2.126,2.377,.96),83.)
    shot('Lashings',LANDING,(5.36,.9,0.),(4.853,2.542,.89),71.)
    shot('FromWater',LANDING,(4.,-9.27,-.79),(4.,2.12,1.07),71.)
    shot('LandingWall',LANDING,(11.8,2.72,0.),(5.65,3.69,1.48),77.)
    shot('Shade',MARKET,(-2.631,-2.846,.01),(1.686,1.304,1.321),74.)
    shot('Bowl',MARKET,(2.655,.431,.01),(.74,1.631,.812),76.)
    shot('Cloth',MARKET,(1.79,.49,.01),(1.464,2.66,2.34),85.)
    shot('BakeryRoad',None,(7.13,10.007,-.36),(.04,3.49,2.01),73.)
    shot('Board',None,(.41,6.966,-.11),(0.,3.47,3.11),61.)
    shot('Mural',None,(10.12,2.36,-.21),(6.35,2.1,2.14),67.)
    shot('SaddlesAtDusk',PALACE,(16.15,-2.67,-.055),(16.,1.78,1.22),75.,True)
    shot('WaterfrontAtDusk',LANDING,(6.43,-4.827,-.03),(3.35,1.38,1.276),84.,True)
    return stops


if __name__=='__main__':
    sw.inspection('StableStudies',views())
