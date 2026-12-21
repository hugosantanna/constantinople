"""People at the courtyard and playing in the lane east of the well.

Positions in the Mese street frame. Distances in metres. The timber benches,
clothes, people, groups, game and gestures are artistic choices for the
loose-period neighborhood. The game follows a measured clear circuit.
"""
import math
import numpy as np
from stonework import Piece,mesh_records,inspection
from street import streetFrame,view
from squarecast import prepare,join
from squarefolk import DECK,SEATED,PLAYERS

BENCHES=((-58.274,35.54,180.),(-34.20,18.66,0.))
# Small standing conversations at the orchard, the cash shop, the turn
# of the running track and the shaded doors on the walk to the potter.
PAIRS=(
    (('Cloth',-48.93,24.81,-27.),('Clerk',-47.92,24.23,153.)),
    (('Reader',-43.00,18.90,176.),('Spinner',-44.20,18.80,16.)),
    (('Tavern',-22.43,19.06,61.),('Cook',-21.39,20.07,207.)),
    (('Carver',-80.51,18.92,147.),('Gardener',-81.63,18.92,16.)))
def furniture():
    """Two freestanding trestle benches, each backed by existing masonry."""
    if 'LaneBench' in mesh_records:
        assert 'LaneBenchCollision' in mesh_records
        return
    p=streetFrame(Piece('LaneBench'))
    q=streetFrame(Piece('LaneBenchCollision','Proxy'))
    for i,(x,y,angle) in enumerate(BENCHES):
        f=p.sub(x,y,-.053,angle)
        g=q.sub(x,y,-.053,angle)
        # The course underneath is SouthLane paving at -.053, not the
        # central strip of carriage stones or the raised flags at the well.
        length=2.142 if i==0 else 2.017
        wood='Cedar' if i==0 else 'Walnut'
        for j in (-1,1):
            block=length*.5-.209
            # Through-tenons and splayed legs just inside the ends.
            for side in (-1,1):
                a0=(block*j+.046*j,.169*side,-.009)
                a1=(block*j,.123*side,DECK-.046)
                f.beam('Wood',a0,a1,.081,.073,c=.89,end=.065)
                f.box(wood,block*j,.138*side,DECK-.093,.115,.089,.043,.004,c=.797,grain=2)
                f.drum('Walnut',block*j,.125*side,DECK-.004,.013,.005,10,c=.69)
                f.rod('Iron',(block*j,.204*side,DECK-.094),(block*j,.209*side,DECK-.094),.009,n=9)
            f.box('Wood',block*j,0.,DECK-.126,.068,.415,.081,.006,c=.859,grain=2)
            f.beam(wood,(block*j,0.,.151),((block-.281)*j,0.,DECK-.062),.044,.04,c=.789)
            # Matched flush seat boards. Two millimetres of open grain
            # between boards, with no collision ridge at that seam.
            f.slab(wood,0.,j*.114,DECK,length,.226,.057,.007,c=.872+.034*j,grain=1,chip=.276)
            f.box('Wood',0.,.168*j,DECK-.112,length-.341,.031,.059,.004,c=.866,grain=1)
            f.box(wood,block*j,0.,.136,.066,.343,.067,.005,c=.774,grain=2)
            f.rod('Walnut',(block*j,.167*j,.168),((block+.05)*j,.167*j,.168),.015,n=9)
        f.box('Wood',0.,0.,.135,length-.25,.056,.069,.008,c=.846,grain=1)
        g.box('Collision',0.,0.,-.012,length,.451,DECK+.012)
    p.mesh.save()
    q.mesh.save()

def sample_ring():
    # Counter-clockwise high-speed and low-speed bends with a slightly
    # asymmetric route, closed with identical tangents at each end.
    x1,x2,y,r=-29.605,-24.263,20.074,.853
    upper=[]
    for i in range(28):
        t=i/28.
        upper.append((x1+(x2-x1)*t,y-r+.068*math.sin(t*math.pi)**2))
    for i in range(11):
        a=-math.pi*.5+math.pi*i/11.
        upper.append((x2+r*math.cos(a),y+r*math.sin(a)))
    for i in range(28):
        t=i/28.
        upper.append((x2+(x1-x2)*t,y+r+.14*math.sin(t*math.pi)**2))
    for i in range(11):
        a=math.pi*.5+math.pi*i/11.
        upper.append((x1+r*math.cos(a),y+r*math.sin(a)))
    return upper

def lane_height(p):
    # The paved tread rises in front of the row of shop backs. Its border
    # runs through y=19.87. Blend over a step to avoid snapping the ankles.
    x,y=p
    u=np.clip((y-19.651)/.17,0.,1.)
    # Two short patches of gravel under the runners, sampled from
    # SouthLane rather than the walkable collision plane below it.
    gravel=max(np.clip((min(x-a,b-x)+.091)/.182,0.,1.)
               for a,b in ((-27.58,-26.88),(-26.01,-24.81)))
    return -.053+.034*max(gravel,u*u*(3.-2.*u))+.019*max(0.,1.-abs(y-19.871)/.15)

def populate(c,first):
    from streetscape import INDEX
    if 'LaneBench' not in mesh_records:raise ValueError('Rebake Blocks to place LaneBench')
    records=prepare()
    frame=streetFrame(None)
    def register(title,model,track,direction,expression,phase,motion,margins=None,voice=0):
        xy=[f[:2] for f in track]
        count=len(track)
        # Seated bodies are on the bench, not on the route network.
        free,note=(0.,'') if title in SEATED else c.inspect(xy,count>1)
        if note:raise ValueError((title,note))
        width=(min(margins) if margins else 0.)
        flags=(3 if title in SEATED else 1)|(voice<<2)  # daytime, seated, conversation ID
        c.add(model,track,direction,expression,flags,motion,phase,.417,1.,0.,width,margins)
        c.records.append(dict(label=title,model=model,xy=xy,minFree=round(free,3),space=round(width,3),
            ground=[min(p[2] for p in track),max(p[2] for p in track)],day=True,
            count=count,speed=round(motion,3),warning=note))
    for j,(x,y,angle) in enumerate(BENCHES):
        front=frame.sub(x,y,-.053,angle)
        for i in range(2):
            index=2*j+i
            pos=front.pt((1 if i else -1)*.446,-.014,0.)
            register(SEATED[index],first+index,[pos],front.a+90.,0,
                     [.131,.573,.057,.684][index], [.934,.816,.891,.935][index],voice=index+1)
    ring=sample_ring()
    for j,offset in enumerate((0,16,47)):
        loop=ring[offset:]+ring[:offset]
        pts=[frame.pt(x,y,lane_height((x,y))) for x,y in loop]
        _,clear=c.terrain(np.array(pts)[:,:2])
        if clear.min()<.767:raise ValueError(('chase must stay on open paving',j,clear.min()))
        register(PLAYERS[j],first+len(SEATED)+j,pts,None,3+j,.17+.26*j,1.,[.57]*len(pts))
    for j,pair in enumerate(PAIRS):
        for i,(model,x,y,heading) in enumerate(pair):
            xyz=frame.pt(x,y,-.026 if j==0 else -.019 if (x,y)==(-21.39,20.07) else -.053)
            register('LaneTalk%d_%s'%(j,model),INDEX[model],[xyz],frame.a+heading,
                int(i==j%2),(.257+j*.384+i*.239)%1.,.839+.038*((i+3*j)%5),voice=5+j*2+i)
    views()
    return records

def views():
    def shot(label,x,y,yaw,pitch=-7.,wait=1.45,fov=69.,night=False):
        return view(label,x,y,-.041,pitch,yaw,wait,True,night)+[fov]
    def bench(wait):return shot('Bench',-56.895,33.064,119.,-21.3,wait,72.)
    def talk(wait):return shot('Talk',-49.967,20.709,68.,-10.5,wait,54.)
    def play(label,wait,night=False):return shot(label,-31.814,21.971,-25.6,-13.9,wait,79.,night)
    def turn(wait):return shot('Turn',-21.428,21.777,-155.,-13.4,wait,79.)
    inspection('GamesByWell',[
        shot('Court',-55.94,31.838,122.,-11.8,1.71,64.),
        bench(1.81),
        talk(1.74),
        shot('East',-36.63,21.473,-11.,-6.3,1.64,78.),
        shot('Spectators',-33.047,21.016,242.,-15.,1.58,69.),
        play('Play',1.41),
        shot('Catch',-30.147,22.546,-43.,-13.,1.73,82.),
        turn(1.73),
        shot('Makers',-81.922,21.988,-75.,-8.16,1.81,52.),
        play('Quiet',2.17,True)])
    inspection('CatchAndRun',[
        play('Warmup',27.2),
        shot('Visitor',-29.223,19.283,5.,-12.,47.5,77.),
        bench(17.9),
        play('Evening',15.,True),
        play('Back',30.)])
    inspection('WellFilm',[bench(4.3),talk(3.8),play('Play',10.8),turn(6.1)])
    # Use the same interaction pass as the walking neighbours. The test
    # looks at each member of a pair in turn from a public walking surface.
    points=[]
    def greet(name,x,y,u,v,seat=False):
        yaw=math.degrees(math.atan2(v-y,u-x))
        pitch=math.degrees(math.atan2(-.55 if seat else -.21,math.hypot(v-y,u-x)))
        return shot(name,x,y,yaw,pitch,1.67,63.)
    for i,(x,y,a) in enumerate(BENCHES):
        sign=1 if a==0 else -1
        for j in range(2):
            u=x+sign*(2*j-1)*.446
            points.append(greet(["Niketas","Irene","Loukas","Damianos"][i*2+j],u,y+sign*1.82,u,y,True))
    points.append(greet('Encore',u,y+sign*1.82,u,y,True))
    # A reply lasts up to 4.6 seconds even after turning away. Leave the
    # 6.5 m conversation radius while the second answer is still live.
    # This mark is 7 m from Damianos on the same paved lane.
    points.append(shot('Away',-40.15,21.473,150.,-6.3,1.64,74.))
    for loc,person in zip([
            ('Anna',-49.146,23.021),
            ('Leontios',-48.005,22.659),
            ('Kosmas',-42.863,20.597),
            ('Thekla',-44.219,20.54),
            ('Andreas',-21.217,18.832),
            ('Kassia',-21.36,21.805),
            ('Stephanos',-80.486,20.598),
            ('Petros',-81.785,20.667)],(p for pair in PAIRS for p in pair)):
        points.append(greet(*loc,*person[1:3]))
    points.append(shot('Dusk',-81.785,20.667,-85.,-8.,1.64,65.,True))
    inspection('WellGreetings',points)
