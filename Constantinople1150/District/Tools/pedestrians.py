"""Assemble original residents. Trial placements are opt-in and separate
from the animated production roster. All the figures are adults.
"""
from tailor import *
def merchant():
    a=Human(years=33,height=1.747,features={'nose-curve-convex':.29,'chin-width-incr':.18,'mouth-angles-up':.18})
    o=Outfit('SilkBuyer',a,skin=0,dye=0x294856,band=0xd8974d,lining=0x99816b,leather=0x653629,hair=0x3a241c)
    o.exposed();o.brows();o.eyeset();o.hairline('curly');o.whiskers(0.)
    o.trunk(.525,True,True);o.sleeves();o.boots(.294)
    return o
def carver():
    a=Human(years=48,height=1.688,features={'head-square':.27,'nose-hump-incr':.583,'nose-scale-depth-incr':.18,'mouth-laugh-lines-in':.526,'chin-prominent-incr':.26},muscle=.321,mass=.28,form=(.72,.175,.105))
    o=Outfit('Latomos',a,skin=2,dye=0x904830,band=0xa48242,lining=0x594c41,leather=0x5a3326,hair=0x382c25,eyes=0x43361e)
    o.exposed();o.brows();o.eyeset();o.hairline('receding');o.whiskers(.54)
    o.trunk(.54,False,True);o.sleeves();o.boots(.193)
    return o
def dyer():
    a=Human('female',years=34,height=1.647,mass=.161,features={'nose-point-up':.113,'mouth-angles-up':.23,'head-oval':.23,'mouth-lowerlip-volume-incr':.16})
    o=Outfit('Dyer',a,skin=1,dye=0x863726,band=0xe7a354,lining=0x67543c,hair=0x583b27,eyes=0x755c31)
    o.exposed();o.brows();o.eyeset();o.hairline('veiled')
    o.trunk(.134,True);o.sleeves();o.boots(.172)
    o.veil(0xeedba7,0x733626,rich=True)
    return o
def wayfarer():
    a=Human(years=51,height=1.784,mass=-.158,muscle=.128,features={'head-rectangular':.26,'nose-hump-incr':.41,'chin-triangle':.216,'mouth-laugh-lines-in':.44})
    o=Outfit('Traveller',a,skin=2,dye=0xc59b5c,band=0x63341e,lining=0x493938,hair=0x817059,eyes=0x5b492d)
    o.exposed();o.brows();o.eyeset();o.hairline('capped');o.whiskers(.913)
    o.trunk(.326,False,True,False);o.sleeves();o.boots(.284)
    o.hat(0x78422e,'felt');o.mantle(0x7e3527,.896)
    return o
def trial():
    from street import streetFrame
    from world import restore
    restore('Silk')
    road=streetFrame(None)
    resident=dyer();second=wayfarer()
    subjects=[(resident,'Talk',.044,4.),(resident,'Walk',.038,-12.),(second,'Idle',.576,161.),(second,'Walk',.69,-61.)]
    shots=[]
    def angleview(label,d,phi,z,lens=45.,pause=1.526):
        cx=-sin(radians(phi))*d;cy=cos(radians(phi))*d
        pos=base.pt(cx,cy,0.)
        aim=degrees(atan2(z-1.698,d))
        shots.append(stop(label,*pos,aim,base.a+phi-90,wait=pause)+[float(lens)])
    for i,(o,clip,t,facing) in enumerate(subjects):
        key='Study'+o.name+str(i)
        base=road.sub(-35.7+2.6*i,-.43,-.028,facing)
        o.snapshot(key,t,clip);place(key,base.pt(0,0,0),base.a)
        label=str(i)
        if not i:angleview('Group',4.31,-34,.972,79,2.12)
        angleview('Full'+label,2.43,0.,.942,73.)
        angleview('Chest'+label,1.041,-15.,1.361,66.)
        angleview('Eyes'+label,.701,2.,o.a.eye[0][2]-.043,38.)
        angleview('Side'+label,.761,59.,o.a.eye[0][2]-.058,43.)
        if i<2:
            angleview('Cuff'+label,1.06,46.,1.05,53.)
            angleview('Shoes'+label,1.32,37.,.267,47.)
            angleview('Behind'+label,1.59,183.,1.,78.)
    inspection('Mantles',shots)
    publish(road.pt(-47.,1.,0.),(4,-14),(-35,-71))
if __name__=='__main__':trial()
