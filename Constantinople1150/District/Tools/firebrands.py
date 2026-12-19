"""Portable pine and tow light. The origin is the centre of the grasp.

The shaft and the moving flame share a single local transform. The
flame is integrated along the view ray inside a compact local volume.
"""
from math import cos,sin,tau
from mason import Frame
from stonework import Piece,inspection,stop
from shore_plan import YAW,ROAD,shore,reference


def build():
    p=Frame(Piece('PineBrand',cast=False,df=False,nanite=False))
    p.lathe('Cedar',0.,0.,0.,[(-.205,.013),(-.196,.017),(-.099,.018),
            (-.085,.016),(.089,.016),(.107,.019),(.224,.018),(.289,.014)],
            n=14,c=.46,warp=.031)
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
    # Small coals below a volume of hot gas. Position of each corner
    # within the local volume is interpolated in RGB for the ray march.
    from stonework import finish
    finish('BrandAsh',0x220e06,.752,glow=[.64,.052,.003])
    finish('BrandFire',0x3c1607,.75,brand=True)
    for j in range(19):
        a=j*tau/19.
        h=.022+.012*sin(j*3.13)
        p.rod('BrandAsh',(.042*cos(a),.042*sin(a),.337),
              (.037*cos(a+.04),.037*sin(a+.04),.337+h),.005,n=7,end=.003)
    for z,r in [(.228,.029),(.277,.0395),(.312,.045)]:
        p.drum('Iron',0.,0.,z,r,.012,17,b=.0013,c=.58)
        for j in range(5):
            a=tau*j/5.+1.4*z
            p.rod('Iron',(r*cos(a),r*sin(a),z+.006),
                  ((r+.002)*cos(a),(r+.002)*sin(a),z+.006),.0037,c=.87,n=7)
    for face in range(3):
        for side in (0,1):
            pts=[];colors=[]
            for u,v in [(0,0),(1,0),(1,1),(0,1)]:
                xyz=[0,0,0]
                xyz[face]=side
                xyz[(face+1)%3]=u if side else 1-u
                xyz[(face+2)%3]=v
                x,y,z=xyz
                pts.append(((x-.5)*.236,(y-.5)*.236,.312+z*.318))
                colors.append((255*x,255*y,255*z,255))
            p.face('BrandFire',pts,c=colors)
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
