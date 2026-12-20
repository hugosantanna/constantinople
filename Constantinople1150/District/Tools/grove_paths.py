"""Local routes shared by the ground, pedestrians and QA. Metres, +Y uphill."""
from math import sin
from grove_houses import HOMES

def centre(y):
    return 3.1*sin(.098*y)*min(1.,max(0.,-y/15.))


def street(y,lane=0.):
    return centre(y)+lane,y


def branches():
    for s in (-1.,1.):
        close=((-21.,-9.),(-26.,-14.5),(-27.2,-20.)) if s<0 else ((20.,-9.),(22.5,-16.),(24.1,-20.))
        yield ((0.,-5.),(6.7*s,-4.82),(12.56*s,-3.14),(18.6*s,-4.3),
               *close,(26.6*s,-26.),(27.8*s,-32.2))
        yield ((6.7*s,-4.82),(7.8*s,1.7),(7.*s,9.8),(8.26*s,14.2),
               (4.*s,16.62),(0.,17.))
        yield ((7.*s,9.8),(14.*s,8.6),(20.*s,11.0),(24.*s,15.9))


def front(i):
    q=HOMES[i]
    tip=q.local(0.,3.6)
    end=street(tip[1]) if i<12 else ((-27.8,-32.2),(-26.,-14.5),
                                          (27.8,-32.2),(22.5,-16.))[i-12]
    return ((q.x,q.y),tip,end)


def walks():
    from grove_site import LOCAL,UPPER,Y
    # The upper passage runs beneath the cypresses to the western close.
    return (tuple(front(i) for i in range(len(HOMES)))+tuple(branches())+
            (((LOCAL[0],UPPER-Y),(-53.,-80.55),(-47.,-76.3),(-42.,-61.),
              (-46.,-44.),(-44.,-34.),(-39.,-27.),(-32.,-25.),
              (-26.6,-26.)),))


def route_paths():
    return walks()+(tuple(street(y) for y in range(-99,1)),)
