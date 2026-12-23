"""Sailing marks in the local harbour frame. Export the game table with --write.

Times are real seconds at daytime speed. Hermite tangents are m/s. Repeated
positions with zero tangents are genuine stops at the quay. Headings derive
from the curve, so crossing the last mark never resets a visible journey.
"""
from dataclasses import dataclass
from math import atan2, degrees, pi
from pathlib import Path
import sys

from marmara_site import X, Y, ANGLE, SEA


@dataclass(frozen=True)
class Vessel:
    key: str
    length: float
    beam: float
    deck: float
    course: str
    offset: float
    lamp: tuple  # lamp centre in hull space
    crew: tuple  # model, feet X/Y, yaw in hull space (+Y faces forward), cycle offset


# The two small oared boats enter east of the centreline, turn parallel to
# the quay, lie to with blades feathered and leave through the western lane.
PACKET = ((0.,5.,66.,0.,-2.5), (11.,5.5,38.,.1,-2.25), (21.,14.,19.,1.68,-1.15),
          (33.,31.,13.6,1.13,0.), (43.,38.,13.6,0.,0.), (60.,38.,13.6,0.,0.),
          (72.,49.,13.6,1.91,0.), (84.,61.,31.,-.4,1.92),
          (96.,42.6,43.,-2.42,.15), (111.,10.,43.,-1.93,.45),
          (124.,-5.,61.,0.,2.37), (144.,-5.,109.,0.,2.45),
          (162.,23.,136.,2.62,0.), (178.,52.,113.,0.,-2.5),
          (193.,23.,91.,-2.1,-.4), (204.,5.,66.,0.,-2.5))


def reach(x,y,r,v):
    """A beam reach along the coast. Turn outside the harbour approaches."""
    leg=x/v
    turn=.5*pi*r/v
    h=leg*2+turn*2
    return ((0.,0.,y,v,0.), (leg,x,y,v,0.), (leg+turn,x+r,y+r,0.,v),
            (h-leg,x,y+2*r,-v,0.), (h,0.,y+2*r,-v,0.),
            (h+leg,-x,y+2*r,-v,0.), (h+leg+turn,-x-r,y+r,0.,-v),
            (2*h-leg,-x,y,v,0.), (2*h,0.,y,v,0.))


COURSES = dict(Packet=PACKET, Coaster=reach(186.,153.,43.,3.78),
               Merchant=reach(293.,268.,64.,4.31))

# The crew faces +Y in its own frame. The oarsmen sit facing aft.
def bank(x,offset,fore=False):
    port,starboard=('FH_OarPortBow','FH_OarStarBow') if fore else ('FH_OarLarboard','FH_OarStarboard')
    return ((port,x,-.39,90.,offset),(starboard,x,.39,90.,round(offset+.006,3)))


VESSELS = (
    Vessel('Launch',10.8,3.,.679,'Fixed',0.,(-2.53,.785,2.36),
           (('FH_StoreCarrier',-.78,-.29,180.,.31),)),
    Vessel('Net',7.24,2.39,.238,'Drift',0.,(-1.79,.355,1.99),
           (('FH_FishHauler',.66,.355,0.,.13), ('FH_FishMender',-.57,.355,0.,.64))),
    Vessel('Packet',10.68,2.35,.226,'Packet',0.,(-2.71,-.536,2.27),
           bank(-.734,0.)+bank(.734,.014,True)+
           (('Steward',-1.968,.016,-94.,.32), ('GardenGuard',1.964,-.107,-74.,.18))),
    Vessel('Pilot',8.85,2.35,.226,'Packet',80.,(-1.81,-.66,1.91),
           bank(0.,.23)+(('Potter',-1.457,.024,-83.,.41),)),
    Vessel('Coaster',11.83,3.57,.83,'Coaster',15.,(-2.86,-.67,2.49),
           (('Latomos',-2.29,.18,-89.,.67),)),
    Vessel('Merchant',15.66,5.2,1.36,'Merchant',0.,(-4.26,-1.31,3.24),
           (('Clerk',-3.89,.63,-81.,.12),)),
)
LAUNCH = (-46.,11.25)
NET = (-62.,47.42)


def position(v,seconds):
    """Return X,Y,yaw and speed. The anchored net boat swings on a short lead."""
    from math import hypot, cos, sin
    if v.course=='Fixed':
        return *LAUNCH,0.,0.
    if v.course=='Drift':
        t=seconds/17.
        return NET[0]+1.37*sin(t), NET[1]+.62*cos(.61*t), 4.+6.*sin(t),0.
    route=COURSES[v.course]
    at=(seconds+v.offset)%route[-1][0]
    for p,q in zip(route,route[1:]):
        if at>=q[0]:
            continue
        duration=q[0]-p[0]
        t=(at-p[0])/duration
        def interpolate(i):
            a,b=p[i],q[i]
            m,n=p[i+2]*duration,q[i+2]*duration
            c=3.*(b-a)-2.*m-n
            d=2.*(a-b)+m+n
            return a+t*(m+t*(c+d*t)),(m+t*(2.*c+3.*d*t))/duration
        x,dx=interpolate(1)
        y,dy=interpolate(2)
        speed=hypot(dx,dy)
        return x,y,degrees(atan2(dy,dx)) if speed>.005 else 0.,speed
    raise ValueError(at)


def table():
    out=['// Written by boukoleon_ships_routes.py --write. Metres in the harbour frame.',
         f'constexpr double OriginX={X:.10f},OriginY={Y:.10f},Sea={SEA},Yaw={ANGLE};',
         f'constexpr double LaunchX={LAUNCH[0]},LaunchY={LAUNCH[1]},NetX={NET[0]},NetY={NET[1]};']
    for name,marks in COURSES.items():
        out += ['constexpr FMark '+name+'Course[]={']
        for row in marks:
            out += ['    {'+', '.join(map(str,row))+'},']
        out += ['};']
    out.append('constexpr FPassage Boats[]={')
    for v in VESSELS:
        course=(v.course+'Course' if v.course in COURSES else 'nullptr')
        count='UE_ARRAY_COUNT('+course+')' if course!='nullptr' else '0'
        out += ['    {TEXT("Boukoleon'+v.key+'"), '+course+', '+count+', '+str(v.offset)
                +', '+str(v.deck)+', '+', '.join(map(str,v.lamp))+', '
                +('true' if v.course=='Drift' else 'false')+'},']
    out += ['};','constexpr FSeat Seats[]={']
    for i,v in enumerate(VESSELS):
        for actor,x,y,a,offset in v.crew:
            out += ['    {'+str(i)+', TEXT("P_'+actor+'_"), '+', '.join(map(str,(x,y,a,offset)))
                    +', '+('true' if actor.startswith('FH_Oar') else 'false')+'},']
    return '\n'.join(out+['};',''])


HEADER = Path(__file__).resolve().parents[1]/'Source/Regia/BoukoleonSailing.inl'
if __name__=='__main__':
    if sys.argv[1:]==['--write']:
        HEADER.write_text(table(),encoding='utf8',newline='\n')
    assert HEADER.read_text(encoding='utf8')==table(), 'Refresh the shared navigation marks'
