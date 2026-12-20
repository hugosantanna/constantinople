"""The fishing household's trip to market. First Hill only.

The building stays at plot 301. The pack animal follows a measured path
behind the driver, including both turning circles. Keep all distances in
metres here and convert to the native visit format exactly once.
"""
from math import cos, sin, radians, ceil, dist
from itertools import pairwise
import numpy as np

import stonework as sw
from mason import Frame
from district_land import ground_z
from shore_plan import YAW, GATE, WHARF, shore

Z = WHARF-.012
HOME = (449.6,254.2)
R = 2.36
DROP = (-21.56,23.04)
BAY = (-30.7,13.3)
# Follow the land between the sea wall and the tide. Never take a shortcut
# through the survey's surviving plots, or under the coastal wall.
STRAND=((447.24,247.8),(453.81,237.68),(454.11,222.73),(456.24,205.67),
        (458.01,185.34),(464.65,167.14),(469.25,136.23),(477.64,103.45),
        (482.17,80.73),(489.11,51.69),(496.89,11.38),(504.23,-13.87),
        (512.86,-53.08),(522.24,-79.83),(517.66,-106.89),(515.18,-135.06),
        (507.92,-162.6),(497.36,-188.98),(486.12,-220.61),(479.14,-248.35),
        (470.67,-277.18),(469.37,-294.91),(467.24,-311.53))
BEACH=((-90.,22.76),(-80.,23.76),(-75.,24.),(-70.,22.),(-65.,20.),
       (-60.,16.27),(-54.,16.))
DECK=((-54.,16.,-31.11),(-52.,15.52,-30.965),(-50.,15.,-30.953),
      (-48.,14.,-30.934),(-46.,12.7,-31.451),(-44.,11.6,-31.831),
      (-42.,10.4,-32.125),(-40.,10.3,-32.383),(-38.,11.,-32.643),
      (-36.,11.827,-32.906),(-34.,12.65,Z),(-31.02,13.3,Z),(-30.39,13.3,Z))


def rounded(row,soft=4.,spacing=1.45):
    """Shorten long straights and round each bend, preserving endpoints."""
    points=np.array(row,dtype=float)
    out=[points[0]]
    def line(p):
        old=out[-1]
        n=max(1,ceil(dist(old,p)/spacing))
        out.extend(old+(p-old)*j/n for j in range(1,n+1) if dist(old,p)>.00001)
    for a,b,c in zip(points,points[1:],points[2:]):
        l,r=dist(a,b),dist(b,c)
        k=min(soft,.475*l,.475*r)
        x,y=b+(a-b)*(k/l),b+(c-b)*(k/r)
        line(x)
        n=max(4,ceil(2*k/spacing))
        for t in np.arange(1,n+1)/n:
            out.append((1-t)**2*x+2*t*(1-t)*b+t*t*y)
    line(points[-1])
    return [tuple(p) for p in out]


def turn(x,y,start,end,r=R):
    return [(x+r*cos(radians(a)),y+r*sin(radians(a))) for a in np.linspace(start,end,13)]


def route():
    def beach(pts):
        xy=np.asarray(pts)
        return list(zip(*xy.T,ground_z(*xy.T)))
    def pave(line):
        return [(*shore(*uv),Z)for uv in line]
    high=HOME[1]-R
    out=turn(HOME[0],high,90,180)
    back=turn(HOME[0],high,0,90)
    coast=rounded([*STRAND,*(shore(*p) for p in BEACH)])
    deck=[(*shore(u,v),z) for u,v,z in DECK]
    road=beach(coast[:-1])+deck
    stop=turn(DROP[0]-R,DROP[1],-90.,90.)
    first=turn(-30.39,15.36,-90.,0.,2.06)
    there=first+turn(-25.97,DROP[1]-2*R,180,90)+[stop[0]]
    here=turn(-25.97,DROP[1],90,180)+first[::-1]
    loaded=beach(out)+road+pave(there[1:]+stop[1:7])
    # Rejoin the lane with a gentle change of side near the house door.
    split=next(i for i,p in enumerate(road) if p[1]<233.)
    final=rounded([road[split][:2],(453.799,236.67),(452.73,241.799),
                   (451.96,247.94),back[0]],2.52,.548)
    inbound=pave(stop[7:]+here[:-1])+road[split:][::-1]+beach(final[1:]+back[1:])
    return loaded,inbound


def crossing():
    """A low stone lip levels the loose bank. Timber piles take the last part."""
    p=Frame(sw.Piece('FH_QuayTrack'),*GATE,0.,YAW)
    q=Frame(sw.Piece('FH_QuayTrackBody','Proxy'),*GATE,0.,YAW)
    width=1.517
    for i,(a,b) in enumerate(pairwise(DECK)):
        if i==len(DECK)-2:b=(-29.978,b[1],b[2])
        def edge(t,y,h=.0):
            return (a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])+y,a[2]+t*(b[2]-a[2])+h)
        def quad(f,m,v,w,l,r,z,c=.94):
            f.face(m,[edge(l,v,z),edge(r,v,z),edge(r,w,z),edge(l,w,z)],c)
        length=dist(a,b)
        quad(q,'Collision',-width,width,0.,1.,0.)
        timber=i>=7
        quad(p,'Wood' if timber else 'TideRubble',-width,width,0.,1.,-.061,.745)
        rows=max(1,round(length/(.209 if timber else .598)))
        for j in range(rows):
            l,r=(j+.019)/rows,(j+.981)/rows
            tone=p.rng.uniform(.736,.944)
            m='Cedar' if timber else 'TideSteps'
            for k in range(1 if timber else 3):
                w=2*width if timber else width*2/3
                u=k*w-width
                quad(p,m,u+.005,u+w-.005,l,r,.006,tone)
                for h in (l,r):
                    faces=[edge(h,y,z)for y,z in ((u,.006),(u+w,.006),(u+w,-.062),(u,-.062))]
                    p.face(m,faces if h==l else faces[::-1],tone*.773)
            if timber:
                for s in (-1,1):
                    p.drum('Iron',*edge((j+.5)/rows,s*1.231,-.02),.017,.031,7,c=.693)
        for s in (-1,1):
            side=s*width
            if not timber:
                pts=[edge(t,side,z)for t,z in ((0.,-1.16),(1.,-1.16),(1.,.008),(0.,.008))]
                p.face('TideRubble',pts if s<0 else pts[::-1],.767)
                q.face('Collision',pts if s<0 else pts[::-1])
                continue
            for pos in (s*1.428,s*.632):
                p.beam('Wood',edge(0.,pos,-.174),edge(1.,pos,-.174),.162,.261,c=.675)
            if i>=len(DECK)-2:continue
            start,end=edge(0.,side),edge(1.,side)
            for f,material in ((p,'Wood'),(q,'Collision')):
                f.beam(material,edge(0.,side,.891),edge(1.,side,.891),.11,.133,c=.688)
                f.beam(material,edge(0.,side,.217),edge(1.,side,.217),.105,.167,c=.637)
            pts=[edge(t,side,z)for t,z in ((0.,-.11),(1.,-.11),(1.,.917),(0.,.917))]
            q.face('Collision',pts if s>0 else pts[::-1])
            for pos in ([start,end] if i==len(DECK)-3 else [start]):
                x,y,z=pos
                p.drum('Wood',x,y,-35.466,.126,z+36.487,n=12,c=.775,top=.096)
                q.drum('Collision',x,y,-35.466,.107,z+36.48,n=9)
                for j in range(4):
                    p.ring('Rope',x,y,z+.642+.03*j,.114,.015,n=14,sides=6)
    p.mesh.save()
    q.mesh.save()



def views(a,b):
    from math import atan2,degrees,hypot
    from monastery_site import point
    camera=[]
    def shot(label,eye,target,lens):
        x,y,z=eye
        dx,dy,dz=np.subtract(target,eye)
        camera.append(sw.stop(label,x,y,z-1.699,degrees(atan2(dz,hypot(dx,dy))),
                              degrees(atan2(dy,dx)),2.641,True,False)+[lens])
    def along(seconds):
        # Match the outdoor delivery clock in QuayDay.h, in metres.
        line=np.array(a+b)
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]
        u=(seconds-9.)*d[-1]/693.
        return np.asarray([np.interp(u,d,q)for q in line.T])
    def off(u,v,h):
        return (*shore(u,v),Z+h)
    shot('Loading',(451.12,249.71,-29.691),(450.53,253.641,-29.992),61.)
    path=along(72.)
    shot('Strand',path+[5.27,-1.46,1.56],path+[-.132,1.,.88],55.)
    shot('Mending',off(18.568,38.59,1.84),off(21.641,38.81,1.17),82.)
    shot('Footbridge',off(-25.261,14.213,1.84),along(349.)+[0.,0.,.963],54.)
    shot('Catch',off(-25.697,22.469,1.318),off(-22.17,22.103,.973),71.)
    shot('Unladen',off(-25.697,22.469,1.318),off(-22.17,22.103,.973),71.)
    shot('WineBoat',off(-14.217,34.008,2.683),off(-18.359,37.13,.449),76.)
    shot('Vintner',point(-49.61,44.268,1.768),point(-55.97,42.724,1.),77.)
    shot('Return',(452.412,250.676,-29.01),(450.849,253.61,-29.968),72.)
    shot('Delivery',off(-25.76,23.1,2.416),off(-21.963,22.166,.81),68.)
    shot('DayRest',off(-25.76,23.1,2.416),off(-21.963,22.166,.81),68.)
    sw.inspection('PackViews',camera)

def build(street):
    from city_cast import role, DRIVER
    import struct
    crossing()
    loaded,inbound=route()
    views(loaded,inbound)
    # A stop at house and market, with the baskets emptied during the second.
    path=[(*p,9. if i==0 else 18. if i==len(loaded)-1 else 0.)
          for i,p in enumerate(loaded+inbound)]
    assert dist(path[0][:3],path[-1][:3])<.001
    street.add('Porters','market','FH_FishDriver',path,sun=True,clearance=.325)
    role(street.visits,DRIVER)
    struct.pack_into('<ff',street.visits.visits[-1],32,1.,0.)
    return dict(home=path[0][:3],delivery=loaded[-1],drop=len(loaded)-1,
                metres=round(sum(dist(a[:3],b[:3])for a,b in pairwise(path)),3))
