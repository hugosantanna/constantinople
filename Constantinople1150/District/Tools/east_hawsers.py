"""Two landings between the inhabited Marmara backstreets and the rope lane.

The lane at the foot of the wall is set above the beach. Stonework turns
with each of the existing streets, with shade off the line of travel.
"""
from math import atan2, cos, degrees, hypot, sin, tau
from random import Random

from east_grove_botany import PATCH,tree
from east_grove_canopy import CROWN
from east_seawall import Reach,YARD
from marmara_site import station,world
from palace_mason import floor
from boukoleon_supplies import cask,table,coil


LEVEL=3.361
LINKS=(((209.579,.36),(212.591,5.116),3.037),
       ((257.077,-4.648),(268.159,11.844),2.688))
TREES=(
    (161.668,-1.991,'broad',1.181),(168.721,-2.779,'cypress',1.031),
    (180.222,-1.772,'fig',.977),(184.276,-2.526,'cypress',1.14),
    (217.018,.196,'cypress',1.118),(222.163,.091,'fig',.861),
    (226.286,5.137,CROWN,1.064),(235.955,-1.617,'broad',1.09),
    (240.229,4.443,'cypress',1.13),(247.591,1.275,CROWN,.825),
    (253.481,2.036,'fig',.959),(257.143,5.746,'cypress',1.078),
    (269.953,2.087,'cypress',.94),(272.237,5.627,'cypress',1.043),
    (276.677,3.002,'fig',1.18),(283.021,1.424,CROWN,.938),
    (292.623,4.412,'broad',1.1),(301.772,1.616,'cypress',.866),
    (305.387,-.988,'fig',1.015),(314.475,1.964,CROWN,1.074),
    (322.384,2.996,'cypress',1.009),(328.842,.889,'broad',.987),
    (334.742,-2.986,'cypress',.905),(346.028,-3.719,'fig',1.021)
)


def seat(p,q):
    p.box('TideCedar',0,0,.426,3.102,.588,.097,.015,c=.806,grain=1)
    for s in (-1,1):
        p.box('PalatineBlock',s*1.106,0,-.298,.357,.516,.723,.017,c=.781)
    q.box('Collision',0,0,-.18,3.11,.595,.69)


def build(world):
    rng=Random(411524)
    with station('GardenLane') as (p,q):
        for (u,v),(x,y),w in LINKS:
            length=hypot(x-u,y-v)
            a=degrees(atan2(u-x,y-v))
            t,b=p.sub(u,v,a=a),q.sub(u,v,a=a)
            floor(t,b,-w*.5,w*.5,-.061,length,LEVEL,'TideSetts',2.63)
            for s in (-1,1):
                t.slab('BoukoleonQuay',(w/2-.131)*s,length/2,LEVEL+.007,.258,length,.126,c=.773)
        for j,(x,y,k,scale) in enumerate(TREES):
            tree(p,q,x,y,3.132,k,scale,j*72.52)
            for i in range(11):
                a=rng.uniform(0,tau)
                r=rng.uniform(.41,1.468)
                p.instance(PATCH+str(i%2),x+r*cos(a),y+r*sin(a),3.243,
                           rng.uniform(-90.,90.),rng.uniform(.48,.839),limit=55.)
        for x,y,a in ((177.312,-.459,0.),(224.582,-.649,29.),(245.827,4.497,2.),
                      (275.288,6.397,9.),(294.748,1.732,-13.),(324.712,.527,29.)):
            seat(p.sub(x,y,3.298,a),q.sub(x,y,3.298,a))
        t,b=p.sub(288.021,3.568,3.293,a=-4.),q.sub(288.021,3.568,3.293,a=-4.)
        table(t,b,0.,0.,3.042,.806)
        for i in range(3):
            coil(t,(-1+i)*.916,-.001,.826,.284,4,86.)
        cask(t,t,b,2.108,.167,1.06,True)
        cask(t,t,b,1.978,-.623,.99,False)
    return dict(trees=len(TREES),lanes=LINKS)


def walks():
    one=Reach(1,1)
    two=Reach(1,2)
    return dict(MarmaraCloth=[world(202.433,-11.,3.17),world(205.575,-5.86,3.212),
                              world(208.971,-.513,3.287),world(209.937,.997,LEVEL),
                              world(212.42,4.84,YARD),one.at(20.,-7.512,YARD)],
                MarmaraRigging=[world(251.429,-13.,3.228),world(255.525,-7.,3.282),
                                 world(256.792,-5.114,3.315),world(257.43,-4.114,LEVEL),
                                 world(267.189,10.472,YARD),two.at(7.,-8.562,YARD)])


def programme(post,go):
    ward='Rope makers'
    post(ward,'take a turn at selling the cord','Cloth',*world(287.297,2.321,3.298),-114.,talk=True)
    go(ward,'collect line for the next watch','CrewSetter',
       [world(u,v,3.298) for u,v in ((308.618,5.891),(299.973,7.251),(292.619,7.578),(288.221,5.369))])
    go(ward,'rest beside the rope walk','CourtyardElder',
       [world(u,v,3.297) for u,v in ((251.161,6.311),(248.417,6.243),(245.067,5.528))])


CAMERAS={
    'LandwardGate':(world(204.863,-7.439,4.891),world(211.124,3.73,5.816),81),
    'SeawardGarden':(world(272.031,7.817,4.979),world(286.37,3.291,5.061),77)
}
