"""Fountain court, Mesokepion fragment and two working garden corners."""
from math import hypot
from mason import Frame
from palace_mason import pair
import stonework as sw

from east_nea_order import GRADE,site,location
from east_nea_porticoes import porticoes


def _rose():
    p=Frame(sw.Piece('FH_EastNeaRoses',df=False))
    for i in range(8):
        a=i*137.51
        f=p.sub(a=a)
        h=p.rng.uniform(.248,.642)
        reach=p.rng.uniform(.121,.292)
        f.rod('GreenCopper',(0,0,-.016),(reach,0,h),.012,n=5,end=.572)
        for j in range(3):
            g=f.sub(reach*(j+1)/4,0,h*(j+1)/4,j*132.79)
            g.face('Ivy',[(0,0,0),(.138,-.061,.028),(.225,0,.012),(.119,.043,.051)],.944)
            g.face('Ivy',[(0,0,0),(.119,.043,.051),(.225,0,.012),(.138,-.061,.028)],.729)
        if i%3:
            for j in range(5):
                g=f.sub(reach,0.,h,72*j)
                g.face('Cinnabar',[(0,0,-.005),(.05,-.039,.041),(.077,0,.058),
                                   (.046,.044,.029)],.984)
                g.face('Cinnabar',[(0,0,-.005),(.046,.044,.029),(.077,0,.058),
                                   (.05,-.039,.041)],.754)
            f.round('Ochre',reach,0,h+.031,.024,.052,n=5)
    p.mesh.save(False)


def _bed(p,q,x,y,w,d,fruit=False,phase=0,garden=False):
    f,c=p.sub(x,y),q.sub(x,y)
    f.box('PalatineBlock',0,0,-.043,w,d,.342,.041,c=.89,chip=.837)
    f.slab('ClayLoam',0,0,.366,w-.067,d-.067,.104,c=.897)
    for s in (-1,1):
        f.box('PalatineVein',0,s*(d*.5-.129),.227,w,.28,.266,.038,c=.887,chip=.772)
        f.box('PalatineVein',s*(w*.5-.129),0,.226,.28,d-.556,.263,.034,c=.863,chip=.91)
        f.box('Verde',0,s*(d*.5-.013),.202,w-.127,.039,.074,c=.913)
    c.box('Collision',0,0,-.06,w,d,.566)
    for i in (-1,1):
        if garden and fruit and i==1:
            keys,scale=('FigBark','FigLeaves'),.937
        elif not garden and (i==-1 or fruit):
            # The shorter outer trees leave sightlines across the terrace.
            keys=('DistantTree'+str(2+(phase+i)%3),)
            scale=.706+.038*(phase%3)
        else:
            keys=('GroveCypressLean' if i<0 else 'GroveCypressHigh',)
            scale=.637 if i==1 else .698
        for key in keys:
            f.instance(key,i*w*.229,0,.344,a=73.*phase+i*21.,k=scale,limit=212.)
        c.drum('Collision',i*w*.229,0,.34,.28,2.816,n=9)
    for i in range(6):
        for s in (-1,1):
            a=(i-2.5)*(w-.681)/5
            f.instance('FH_EastNeaRoses',a,s*(d*.5-.532),.338,
                       f.rng.uniform(-174.,180.),f.rng.uniform(.913,1.511),limit=58.)
            if i%2:
                f.instance('Fern0' if garden else 'Fern2',a*.893,s*(d*.5-1.244),
                           .362,17.12*i,k=f.rng.uniform(1.38,1.763)*(1. if garden else 1.34),
                           limit=63.)


def _bench(p,q,x,y,a=0.):
    f,c=p.sub(x,y,0,a),q.sub(x,y,0,a)
    for s in (-1,1):
        f.box('Verde',.813*s,0,.013,.217,.469,.467,.016,c=.873)
    f.slab('PalatineVein',0,0,.534,2.373,.557,.142,.033,c=.854,chip=.923)
    c.box('Collision',0,0,-.011,2.374,.558,.542)


def _garden(p,q):
    # A short paired garden beyond the apses, with a straight path from
    # the eastern landing and gaps between the beds and the galleries.
    for s in (-1,1):
        _bed(p,q,17.431,s*5.367,6.876,4.476,True,s,garden=True)
        _bench(p,q,20.16,s*8.212)
        p.box('PalatineBlock',17.434,s*2.981,-.009,6.79,.241,.176,.014,c=.853)
        p.slab('Water',17.434,s*2.981,.169,6.741,.183,.034,c=.95)
        for a in (-1,1):
            p.box('Limestone',17.434,s*2.981+a*.118,.102,6.847,.092,.136,.011,c=.932)
        q.box('Collision',17.434,s*2.981,-.018,6.85,.322,.254)
        p.slab('Verde',19.,s*2.596,.014,11.82,.147,.064,c=.882)
        p.slab('PalatineVein',19.,s*2.454,.014,11.82,.119,.063,c=.93)


def _court(p,q):
    # The western court reads as a single, worn square of paving, with
    # dark bands leading past the two fountains to the three open doors.
    p.slab('BoukoleonQuay',-19.45,0,.006,12.79,19.414,.097,c=.924)
    for s in (-1,1):
        for y in (1.76,8.712):
            p.slab('Verde',-19.425,s*y,.014,12.68,.269,.045,c=.894)
            p.slab('PalatineVein',-19.425,s*(y-.206),.014,12.68,.135,.045,c=.873)
        for x in (-24.284,-14.291):
            p.slab('PalatineVein',x,s*5.254,.015,.321,6.609,.058,c=.891)
        # Cup stands at the church end of the court are dry.
        f=p.sub(-14.95,s*4.581,0,90)
        f.drum('Cipollino',0,0,.012,.324,.196,12,c=.893,top=.293)
        f.drum('PalatineVein',0,0,.164,.199,.628,12,c=.814,top=.182)
        f.box('Cipollino',0,0,.747,.955,.656,.125,.019,c=.951)
        for i in (-1,1):
            f.lathe('Bronze',i*.219,0,.865,[(0,.109),(.038,.055),(.113,.053),
                    (.169,.122),(.228,.137),(.235,.122),(.188,.111),(.148,.037)],13,c=.897,caps=False)
        q.box('Collision',-14.95,s*4.581,0,.686,.955,.923)
    for x in (-21.587,-17.586):
        for s in (-1,1):
            p.slab('PalatineVein',x,s*1.246,.015,.313,.704,.065,c=.92)


def _ribbon(p,points,w,z,mat,trim,closed=False):
    """A stone walk with mitred joints around its corners."""
    joints=[]
    spans=[]
    for a,b in zip(points,points[1:]):
        dx,dy=b[0]-a[0],b[1]-a[1]
        d=hypot(dx,dy)
        spans.append((-dy/d,dx/d))
    for i,(x,y) in enumerate(points):
        ax,ay=spans[i-1] if i or closed else spans[0]
        bx,by=spans[i] if i<len(spans) else spans[0 if closed else -1]
        k=1./(1.+ax*bx+ay*by)
        joints.append((x,y,(ax+bx)*k,(ay+by)*k))
    def vertex(j,t):return j[0]+t*j[2],j[1]+t*j[3],z
    for a,b in zip(joints,joints[1:]):
        for m,s,t in ((mat,-w+.148,w-.148),(trim,-w,-w+.148),(trim,w-.148,w)):
            p.face(m,[vertex(a,s),vertex(b,s),vertex(b,t),vertex(a,t)],.846)


def _bend(points):
    """Round the two turns where the street joins a skewed portico."""
    out=[points[0]]
    for a,b,c in zip(points,points[1:],points[2:]):
        def trim(v):
            dist=hypot(v[0]-b[0],v[1]-b[1])
            amount=min(3.29/dist,.836 if v in (points[0],points[-1]) else .458)
            return tuple(k+(j-k)*amount for k,j in zip(b,v))
        left,right=trim(a),trim(c)
        for i in range(9):
            t=i/8.
            out.append(tuple(x*(1.-t)**2+2.*y*t*(1.-t)+z*t*t
                             for x,y,z in zip(left,b,right)))
    return out+[points[-1]]


def _walks(p):
    # The ring marks all four terrace mouths. A paler run bends west into
    # the fountain court, a narrower one goes through the work shelter.
    _ribbon(p,[(130.56,476.55),(195.79,476.55),(195.79,542.5),(130.56,542.5),
               (130.56,476.55)],1.783,.006,'PaleFlags','PalatineVein',True)
    _ribbon(p,_bend([(127.018,514.),(133.1,514.),(135.4,522.77),location(-30.,0.)[:2],
               location(-25.844,0.)[:2]]),1.825,.014,'BoukoleonQuay','Verde')
    _ribbon(p,_bend([(198.982,492.),(194.6,492.),(188.98,498.8),location(23.65,0.)[:2],
               location(13.079,0.)[:2]]),1.834,.015,'BoukoleonQuay','Verde')
    _ribbon(p,[(130.56,491.03),(166.,491.03),(166.,476.55)],
            .931,.016,'PalatineBlock','Verde')
    for x,start,stop in ((166.,473.018,476.55),(157.,545.982,542.5)):
        _ribbon(p,[(x,start),(x,stop)],1.764,.012,'BoukoleonQuay','Verde')


def _outer(p,q):
    # Orchard plots remain inside the perimeter routes. A neighbouring
    # shade frame shows where service vessels can be set down.
    for x,y,w,d,fruit in ((140.189,485.26,7.25,6.47,True),(151.3,485.26,7.25,6.47,False),
                          (140.189,496.83,7.25,6.47,False),(151.3,496.83,7.25,6.47,True),
                          (178.95,535.53,6.44,5.82,True),(188.53,535.53,6.44,5.82,False),
                          (139.61,535.86,7.19,5.11,True),(139.95,507.71,6.7,5.32,False),
                          (177.16,483.88,6.34,6.24,True),(186.46,483.88,6.34,6.24,False),
                          (186.62,525.5,6.9,5.64,True)):
        _bed(p,q,x,y,w,d,fruit,phase=int(x+2.*y)%11)
        if y<502 or x>170:_bench(p,q,x,y+d*.5+.526)
    f,c=p.sub(145.996,491.019),q.sub(145.996,491.019)
    for s in (-1,1):
        for t in (-1,1):
            f.box('PalatineBlock',s*2.872,t*1.672,0,.352,.351,.437,.015,c=.861)
            f.box('Cedar',s*2.872,t*1.672,.324,.197,.197,2.731,.013,c=.784,grain=3)
            c.box('Collision',s*2.872,t*1.672,0,.339,.339,3.21)
        f.box('Cedar',0,s*1.672,2.841,6.4,.208,.179,c=.826,grain=1)
        c.box('Collision',0,s*1.672,2.837,6.38,.21,.224)
    for j in range(14):
        f.box('Cedar',(j-6.5)*.465,0,2.997,.133,3.988,.137,.009,
              c=f.rng.uniform(.709,.911),grain=2)
    for s in (-1,1):
        f.box('Linen',s*2.178,0,3.123,1.884,3.74,.041,c=.881)
    f.box('PalaceOak',0,1.476,.866,3.18,.724,.149,.013,c=.846)
    for s in (-1,1):
        f.box('Cedar',s*1.176,1.476,0,.126,.585,.912,.013,c=.882)
    c.box('Collision',0,1.476,0,3.172,.699,1.032)
    for i,m in enumerate(('ClayLoam','Earthenware','Bronze','RedLime')):
        x=-1.114+i*.662
        f.lathe(m,x,1.506,1.011,[(0,.111),(.072,.152),(.241,.191),
                 (.385,.099),(.437,.08),(.46,.109),(.47,.071),
                 (.348,.064),(.211,.144)],14,c=.861,caps=False)
        f.instance('FH_EastNeaRoses',x,1.506,1.452,34.5*i,k=.547,limit=45.)


def build():
    _rose()
    with site('Porticoes') as (p,q):porticoes(p,q)
    with site('Parterres') as (p,q):
        _court(p,q)
        _garden(p,q)
    with pair('EastNeaOrchard',GRADE) as (p,q):
        _walks(p)
        _outer(p,q)
