"""The marble landing and its two masonry arms, in the palace shore frame.

The landing width, paving rhythm and step up to the galleries follow the
study. The moles, timber work and arrangement of vessels are hypotheses.
"""
from marmara_site import QUAY, station
from palace_mason import floor, flight, rail, lantern
from palatine_dress import tide
from house import hipped_roof


def coping(t, length, level=QUAY, stone='PalatineVein', wet=True):
    # The local edge lies on Y=0 facing the sea. Keep the wet UV stripe at
    # world water level even where the walk steps down onto the harbour arms.
    if wet:
        tide(t, 0., length, .014, 0.)
    n = max(1, round(length/1.44))
    d = length/n
    for i in range(n):
        x = -.5*length + (i+.5)*d
        t.slab(stone, x, -.17, level+.011, d-.008, .448, .21, .022,
               c=t.rng.uniform(.74,.974), chip=.82, offset=True)


def apron(p,q):
    # The quay is nine metres twenty on each side of the wider stair.
    floor(p,q,-10,10,0,12,QUAY,'BoukoleonQuay',-5.12)
    for side in (-1,1):
        a,b = sorted((10.*side,105.*side))
        floor(p,q,a,b,0,9.2,QUAY,'BoukoleonQuay',-5.12)
        coping(p.sub(10*side,10.6,a=-90*side),2.8)
        for x,length in ((45.,70.), (95.5,19.)):
            coping(p.sub(x*side,9.2),length)
        # Low landing stairs and a dry connection with the higher bank.
        flight(p,q,83*side,10.4,1.,180.,6.,1.2,.4,3,'TideSteps',base=-5.12)
        flight(p,q,105*side,4.64,QUAY,-90*side,8.92,6.,2.,12,
               'PalatineBlock',base=-5.12,rails=True)
        lo,hi=sorted((111*side,134*side))
        floor(p,q,lo,hi,0.,9.2,3.4,'TidePaleFlags',-5.12)
        rail(p,q,111.*side,9.,129.*side,9.,3.4,.92)
        for y in (1.1,7.73):
            p.slab('Verde',80.2*side,y,QUAY+.006,48.8,.19,.04,c=.78)
        # A narrow marble causeway flanks the stairs down to the launch.
        lo,hi=sorted((5.6*side,10.*side))
        floor(p,q,lo,hi,12.,14.8,QUAY,'BoukoleonQuay',-5.1)
        coping(p.sub(7.8*side,14.8),4.4)
        coping(p.sub(10*side,13.4,a=-90*side),2.8)
    flight(p,q,0,14.8,.12,180.,11.2,2.8,QUAY-.12,8,'PalatineVein',base=-5.12)
    floor(p,q,-5.6,5.6,14.8,15.66,.12,'TideFlags',-5.12)
    for x in (-5.32,5.32):
        for j in range(2):
            p.slab('Giallo' if j else 'Porphyry',x+(j-.5)*.22,6.,QUAY+.008,.207,11.78,.056,.003)


def armour(p, length):
    """Broken limestone on the outer side of the breakwater."""
    n = max(1, round(length/1.24))
    for i in range(n):
        for j in range(2):
            x = -.5*length + (i+.29+.39*j)*length/n
            b = p.sub(x,p.rng.uniform(-.18,.15)+.82*j,0.,p.rng.uniform(-13.,13.))
            b.box('TideBedrock' if (i+j)%3 else 'TideRubble',0,0,-.98,1.51,1.48,
                  p.rng.uniform(1.61,1.95)-.56*j,.24,c=p.rng.uniform(.65,.95),chip=1.,offset=True)


def daymark(p,q):
    # Open watch shelter. The beacon is under an iron hood.
    p.slab('PalatineVein',0,0,1.125,3.65,3.52,.15,.019)
    q.slab('Collision',0,0,1.125,3.65,3.52,.15)
    for x in (-1.46,1.46):
        for y in (-1.41,1.41):
            p.box('PalatineBlock',x,y,1.09,.56,.56,.61,.034,chip=.71)
            p.box('PalaceOak',x,y,1.65,.306,.306,2.79,.023,c=.81,grain=3)
            q.box('Collision',x,y,1.,.46,.46,3.5)
            for z in (1.64,3.86,4.138):
                p.box('Bronze',x,y,z,.356,.356,.092,.01,c=.78)
            p.beam('Cedar',(x,y,3.27),(x*.36,y,4.29),.16,.19)
            p.beam('Cedar',(x,y,3.31),(x,y*.39,4.29),.16,.19)
    for a in (0.,90.,180.,270.):
        t=p.sub(a=a)
        t.box('Cedar',0,1.437,4.229,3.69,.251,.25,.012,grain=1,c=.69)
        t.box('TidePaleBrick',0,1.56,4.25,3.57,.068,.051,c=.72)
    hipped_roof(p,3.55,3.45,4.44,.32,.46,tiles='RussetTiles',detail=1,proxy=q)
    lantern(p,0,0,4.49,.681,1.42,power=216,reach=963)


def moles(p,q):
    # Keep the entrance 32 m wide. Leave the full turning circle clear.
    for side in (-1,1):
        x=83.*side
        floor(p,q,x-3,x+3,10.4,64,1.,'TideSetts',-5.12)
        a,b=sorted((16*side,80*side))
        floor(p,q,a,b,58,64,1.,'TideSetts',-5.12)
        coping(p.sub(x-3*side,34.2,a=90*side),47.6,1.,'TideSteps',False)
        coping(p.sub(48*side,58,a=180.),64.,1.,'TideSteps',False)
        coping(p.sub(side*16,61,a=90*side),6.,1.,'TideSteps',False)
        rail(p,q,x+2.68*side,10.52,x+2.68*side,63.67,1.,1.16)
        rail(p,q,side*16.26,63.67,x+2.54*side,63.67,1.,1.16)
        rail(p,q,side*16.24,58.24,side*16.24,63.49,1.,.89)
        armour(p.sub(86*side,36.89,a=-90*side),53.2)
        armour(p.sub(51.9*side,64.),68.1)
        daymark(p.sub(20.6*side,60.85),q.sub(20.6*side,60.85))
        for step in range(16,55,7):
            b=p.sub(x-2.56*side,step)
            b.drum('TideCedar',0,0,-.35,.132,1.96,10,b=.017)
            b.ring('Iron',0,0,1.49,.14,.021,n=11,sides=5)
            q.drum('Collision',x-2.56*side,step,.8,.155,.82,8)


def lead(p,start,end,sag=.19,r=.023,material='Hawser01'):
    def at(k):
        t=k/12.
        x,y,z=(a+(b-a)*t for a,b in zip(start,end))
        return x,y,z-4.*sag*t*(1.-t)
    for i in range(12):
        p.rod(material,at(i),at(i+1),r,n=6,c=.77,end=False)


def bollard(p,q,x,y,coil=False,z=QUAY):
    a=p.sub(x,y,z)
    a.slab('PalatineBlock',0,0,.116,.52,.52,.16,.018,c=.81,chip=.88)
    a.lathe('PalatineVein',0,0,.093,[(0,.205),(.12,.198),(.26,.144),(.42,.154),
                                    (.468,.207),(.551,.219),(.585,.181)],n=10,c=.91)
    q.drum('Collision',x,y,z-.05,.204,.725,8)
    if coil:
        for j in range(3):
            a.ring('Hawser01',0,0,.353+j*.046,.175,.024,14,6,c=.72)
        for j in range(5):
            a.ring('Hawser01',.565,-.426,.034+.011*j,.145+j*.044,.024,15,6,c=.812)
        lead(a,(.15,0,.41),(.3,-.42,.059),.03)


def build():
    with station('Landing') as (p,q):
        apron(p,q)
        moles(p,q)
        for x in (-97,-74,-60,-52,-40,-29,-14,14,26,38,45,56,72,96):
            bollard(p,q,x,8.58,coil=x in (-52,-40,26,56,96))
    return dict(quay=QUAY, width=9.2, mouth=32., arms=2)
