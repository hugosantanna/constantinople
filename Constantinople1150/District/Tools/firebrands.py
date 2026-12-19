"""Portable pine and tow light. The origin is the centre of the grasp.

The shaft and the moving flame share a single local transform. Tongue
already supplies emissive colour and the time-dependent vertex offset
for the bakehouse fire. Vertex alpha here measures free length.
"""
from math import cos,sin,tau
from mason import Frame,shade
from stonework import Piece,inspection,stop,OUT
from shore_plan import YAW,ROAD,shore,reference


def build():
    p=Frame(Piece('PineBrand',cast=False,df=False,nanite=False))
    p.lathe('Wood',0.,0.,0.,[(-.205,.013),(-.196,.017),(-.099,.018),
            (-.085,.016),(.089,.016),(.107,.019),(.224,.018),(.289,.014)],
            n=10,c=.72,warp=.036)
    # Leather over the grip, a recessed foot, and the ferrule.
    for base,height,r in [(-.19,.027,.0186),(-.089,.012,.019),
                          (.082,.012,.019),(.201,.033,.023)]:
        p.drum('Iron',0.,0.,base,r,height,12,c=.59,b=.0012)
    p.drum('LeatherUmber',0.,0.,-.078,.017,.16,14,c=.86,b=.001)
    for j in range(11):
        a=tau*j/11
        u,v=cos(a),sin(a)
        p.rod('Cedar',(.014*u,.014*v,.209),(.032*u,.032*v,.352+.018*sin(4*a)),
              .005,c=.317+.14*cos(3*a),n=6,end=.014)
    p.lathe('Sackcloth',0.,0.,0.,[(.221,.024),(.238,.031),(.27,.036),
            (.295,.042),(.328,.044),(.352,.038)],n=13,c=.39,warp=.086)
    for j in range(6):
        r=.029+j*.00327
        p.drum('Rope',0.,0.,.233+j*.0173,r,.014,13,c=.53-.067*j,b=.0018)
    p.drum('Coal',0.,0.,.323,.045,.033,15,c=.57,b=.004)
    # Split tongues have distinct offsets at their tips. Keep a dark
    # contour around the glowing fuel and expose embers between fibres.
    for i in range(14):
        theta=i*tau/14.
        x,y=(.031*cos(theta),.031*sin(theta)) if i>2 else (0.,0.)
        h=(.241-.021*i) if i<3 else .086+.066*(1.+cos(3*theta))
        wide=.025 if i<3 else .011+.008*sin(theta*5)**2
        last=None
        for t,r in [(0.,.29),(.16,.82),(.32,1.),(.61,.49),(.84,.21),(1.,.016)]:
            row=[]
            for j in range(7):
                a=j/7*tau
                pos=(x*(1.-t*.74)+wide*r*cos(a)+t*.027*cos(6*t+theta),
                     y*(1.-t*.68)+wide*r*sin(a)-.038*t+.024*t*sin(5*t+theta),
                     .336+t*h+.01*sin(theta))
                glow=(1.-t*.92)**(1.74 if i<3 else 2.34)
                row.append((pos,shade(glow,.002,t*.88)))
            if last:
                for j in range(7):
                    pts,col=zip(last[j-1],last[j],row[j],row[j-1])
                    p.face('Tongue',pts,c=col)
            last=row
    p.mesh.save(False)


def views():
    # Same gate, same light sources, several viewing distances. The
    # straight jetty crosses the former distance cutoff at about 25 m.
    def berth(label,u,v,pitch,yaw,duration=3.6,dark=True):
        x,y=shore(u,v)
        return stop(label,x,y,float(reference(x,y))-.012,pitch,YAW+yaw,duration,True,dark)+[77.]
    inspection('LampRange',[berth('Gate'+str(d),0.,float(d),4. if d>11 else 2.,-90.)
              for d in (54,42,32,26,22,12,8)])
    views=[berth('Jetty',0.,52.73,-5.,-90.),berth('Pier',0.,41.,-14.,-86.),
           berth('Apron',-4.26,8.51,-6.,76.),berth('Threshold',.22,-10.92,4.,91.),
           berth('Yard',.3,-6.2,-8.,172.),berth('Off',.22,-10.92,4.,91.),
           berth('Relit',.22,-10.92,4.,91.)]
    for i in (11,7,3):
        x,y,z=ROAD[i]
        views.append(stop('Lane'+str(i),x,y,z-.012,-6.,-31.,4.1,True,True)+[77.])
    views+=[berth('Morning',0.,52.73,-5.,-90.,3.6,False),
            berth('Manual',0.,52.73,-5.,-90.,3.6,False)]
    inspection('WatchLight',views)


if __name__=='__main__':
    views()


def watch(visits):
    # Match surveyed people, not numeric positions in a particular bake.
    # They keep their own errands, pauses and solid passing distances.
    posts={'Mese 2','Mese 6','Mese 10','Houses north','Houses south',
           'North well','West crossing','Entry','Stoa East','Stoa west',
           'Palace','Writers','Bazaar','Stone','North homes','Treasury',
           'Dye house','On the last hill'}
    lookup={row['label']:i for i,row in enumerate(visits)}
    assert posts<=lookup.keys(),posts-lookup.keys()
    chosen=[i for i,row in enumerate(visits) if row['label'] in posts or row['label'].startswith('Watch ')]
    assert all(visits[i]['count']>1 and not visits[i]['day'] for i in chosen)
    return chosen
