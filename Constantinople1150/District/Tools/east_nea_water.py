"""Two western phialai, following the subjects in Vita Basilii 85.

The count, scale, positions of spouts and flow arcs are interpretations.
Real tubes, droplets, bright collars and spreading ripples are stationary.
"""
from math import cos,sin,pi,tau,sqrt,degrees
from mason import Frame
import stonework as sw

from east_nea_order import site


WATER=.637


def _oval(p,m,x,y,z,a,b,c,tone=.91,n=14):
    # A continuous casting. Use the ellipsoid gradient at the seams.
    def vertex(h,t):
        u,v,w=cos(h)*cos(t),sin(h)*cos(t),sin(t)
        mag=sqrt((u/a)**2+(v/b)**2+(w/c)**2)
        return (x+a*u,y+b*v,z+c*w),(u/(a*mag),v/(b*mag),w/(c*mag))
    band=8 if n>=12 else 6
    for i in range(n):
        u,v=tau*i/n,tau*(i+1)/n
        for j in range(band):
            s,t=pi*(j/band-.5),pi*((j+1)/band-.5)
            ring=[vertex(u,s),vertex(v,s),vertex(v,t),vertex(u,t)]
            if j==0:ring.pop(0)
            if j==band-1:ring.pop()
            xyz,ns=zip(*ring)
            p.face(m,xyz,tone,normal=ns)


def _beast(ram):
    p=Frame(sw.Piece('FH_EastNea'+('Ram' if ram else 'Goat')))
    m='Bronze' if ram else 'UmberBronze'
    _oval(p,m,.032,0,.394,.336,.147,.179 if ram else .149)
    p.rod(m,(-.157,0,.373),(-.296,0,.678),.138,n=11,c=.977,end=.743)
    _oval(p,m,-.293,0,.699,.137,.125,.119)
    p.rod(m,(-.316,0,.715),(-.507,0,.617),.098,n=9,end=.57)
    p.rod('GreenCopper',(-.474,0,.634),(-.541,0,.608),.049,n=9,end=.73)
    for s in (-1,1):
        for i in (-1,1):
            a=(.028+.206*i,.102*s,.391)
            b=(.047+.194*i,.107*s,.207)
            d=(.212*i+.017,.106*s,.041)
            p.rod(m,a,b,.059,n=7,end=.618)
            p.rod(m,b,d,.038,n=7,end=.636)
            p.rod('GreenCopper',d,(d[0]-.034,d[1],.016),.037,n=6,end=1.077)
        p.rod('GreenCopper',(-.427,.049*s,.655),(-.48,.061*s,.64),.018,n=6,end=.669)
        p.rod(m,(-.314,.04*s,.721),(-.195,.19*s,.743),.038,n=7,end=.248)
        p.rod('Gilt',(-.372,.057*s,.727),(-.377,.111*s,.722),.022,n=8,end=.721)
        if ram:
            def horn(t):
                r=.16-.089*t
                a=1.823-5.88*t
                return (-.225+r*cos(a),s*(.079+.104*t),.664+r*sin(a))
            for j in range(13):
                p.rod('Bronze',horn(j/13.),horn((j+1)/13.),
                      .062-.0024*j,n=6,c=1. if j%2 else .746,end=.855)
        else:
            a=(-.31,.062*s,.782)
            for j in range(7):
                b=(a[0]+.013+.005*j,a[1]+.012*s,a[2]+.061-.011*j)
                p.rod('Bronze',a,b,.039-.004*j,n=6,end=.769)
                a=b
    if ram:
        # Overlapping ridges of a fleece and a separate cast ruff.
        for i in range(6):
            x=-.158+i*.072
            r=sqrt(1.-((x-.032)/.336)**2)
            for j in range(7):
                def point(k):
                    a=(k-3.5)*.397
                    return x+.02*cos(a*2.),sin(a)*.146*r,.394+.176*r*cos(a)
                p.rod('Bronze',point(j),point(j+1),.027,n=5,c=.778+.039*(i%4))
    else:p.rod(m,(-.39,0,.615),(-.337,0,.481),.046,n=6,end=.184)
    p.rod(m,(.227,0,.473),(.405,0,.429 if ram else .583),.046,n=7,end=.414)
    p.mesh.save(False)


def _cock():
    p=Frame(sw.Piece('FH_EastNeaCock'))
    for s in (-1,1):
        p.rod('Bronze',(.013,.061*s,.009),(.098,.078*s,.276),.022,n=6,end=1.269)
        p.rod('GreenCopper',(-.084,.063*s,.011),(.105,.06*s,.013),.023,n=5)
    _oval(p,'Bronze',0,0,.326,.239,.139,.158)
    p.rod('Bronze',(-.116,0,.326),(-.192,0,.579),.151,n=10,end=.591)
    _oval(p,'Bronze',-.193,0,.581,.112,.084,.098)
    p.rod('Gilt',(-.261,0,.585),(-.407,0,.539),.048,n=6,end=.162)
    for i in range(4):
        x=-.264+.049*i
        _oval(p,'UmberBronze',x,0,.663,.039,.031,.051+.018*(i%2),.87,8)
    for s in (-1,1):
        p.rod('Gilt',(-.226,.051*s,.609),(-.234,.089*s,.611),.019,n=7,end=.842)
        p.rod('Bronze',(-.274,.023*s,.54),(-.251,.034*s,.448),.026,n=7,end=1.21)
        _oval(p,'GreenCopper',.024,.133*s,.357,.163,.037,.081,.82,10)
        for j in range(4):
            a=(-.104,.157*s,.324+.018*j)
            p.rod('Bronze',a,(.234,.13*s,.288+.037*j),.023,n=6,end=.132)
    # Several fanned sickle feathers distinguish the cock in silhouette.
    for i in range(5):
        def pt(t):
            return (.135+t*(.23+.035*i),(.085-.041*i)*t,
                    .357+t*.108+(.183+.026*i)*sin(t*2.84))
        for j in range(6):
            p.rod('Bronze' if i%2 else 'GreenCopper',pt(j/6.),pt((j+1)/6.),
                  .031-.0028*j,n=5,c=.92,end=.819)
    p.mesh.save(False)


def _jet(f,x,z,target,arch,width=.021):
    """Sample a falling jet from the actual outlet to the surface below."""
    dx=target-x
    def ring(t):
        z0=z+(WATER-z)*t*t+arch*t*(1.-t)
        dz=2.*(WATER-z)*t+arch*(1.-2.*t)
        speed=sqrt(dx*dx+dz*dz)
        r=width*sqrt(abs(dx)/speed)
        for i in range(8):
            a=tau*i/8.
            nx,ny,nz=dz*sin(a)/speed,cos(a),-dx*sin(a)/speed
            yield (x+dx*t+nx*r,ny*r,z0+nz*r),(nx,ny,nz)
    prev=list(ring(0.))
    for j in range(12):
        curr=list(ring((j+1)/12.))
        for i in range(8):
            xyz,ns=zip(prev[i-1],curr[i-1],curr[i],prev[i])
            f.face('Water',xyz,.963,normal=ns)
        prev=curr
    for d in (.043,.139):
        f.ring('Water',target,0,WATER+.003,d,.009,11,4,c=1.)
    for j in range(4):
        f.round('Water',target+f.rng.uniform(-.093,.094),f.rng.uniform(-.071,.071),
                WATER+f.rng.uniform(.027,.167),.012,.035,n=5,c=.966)


def _cone(p,z,m,scale):
    f=p.sub(z=z,k=scale)
    core=[(0,.139),(.134,.211),(.347,.273),(.547,.279),
          (.766,.212),(.997,.061),(1.043,.01)]
    f.lathe(m,0,0,0,core,28,c=.667)
    def width(h):
        for (a,x),(b,y) in zip(core,core[1:]):
            if h<=b:return x+(y-x)*(h-a)/(b-a)
        return .012
    # Each raised scale breaks out of the rounded core, widens to either
    # side of the central rib and returns into the stone at its tip.
    for j,n in enumerate((10,11,12,12,12,11,10,8)):
        h=.041+j*.108
        for i in range(n):
            t=f.sub(a=360*(i+.5*(j%2))/n)
            def row(d,reach,relief):
                r=width(h+d)
                u=reach*tau/n
                return [((r+k)*cos(a),(r+k)*sin(a),h+d)
                        for a,k in ((-u,-.013),(0.,relief),(u,-.013))]
            prev=row(0.,.062,-.007)
            for d,reach,relief,tone in ((.057,.409,.027,.78),(.106,.521,.041,.897),
                                        (.143,.364,.032,.953),(.196,.037,-.006,.89)):
                curr=row(d,reach,relief)
                for k in range(2):
                    t.face(m,[prev[k],prev[k+1],curr[k+1],curr[k]],tone-.036*k)
                prev=curr
            if j==3 and i%2==0:
                r=width(h+.106)
                t.rod('Niello',(r,0,h+.106),(r+.046,0,h+.106),.019,n=8)
    f.drum('Niello',0,0,.989,.041,.041,n=10)


def _serpent(p,second):
    # Each serpent travels just under half the circumference. A single
    # swept skin avoids visible seams on the porphyry body at eye level.
    f=p.sub(a=232. if second else 52.)
    m='Porphyry'
    span=2.973
    def pt(t):
        a=t*span
        r=1.85+.027*t+.009*sin(8*t)
        return r*cos(a),r*sin(a),.736+.054*sin(13*t)+.022*t
    def ring(t):
        a=t*span
        x,y,z=pt(t)
        r=.012+.099*sin(t*2.266)
        for j in range(11):
            b=tau*j/10.
            normal=cos(a)*cos(b),sin(a)*cos(b),sin(b)
            yield (x+r*normal[0],y+r*normal[1],z+r*normal[2]),normal,(t*2.09,b*.041)
    last=list(ring(0.))
    for j in range(70):
        curr=list(ring((j+1)/70.))
        for i in range(10):
            xyz,ns,uv=zip(last[i],curr[i],curr[i+1],last[i+1])
            f.face(m,xyz,.683 if second else .751,uv=uv,normal=ns)
        last=curr
    t=f.sub(*pt(1.),a=degrees(span))
    _oval(t,m,0,.097,.027,.145,.189,.089,.81)
    for s in (-1,1):
        _oval(t,'Giallo',.084*s,.149,.089,.024,.023,.019,.978,8)
        t.rod('Gilt',(.081*s,.14,.09),(.085*s,.143,.109),.009,n=7,end=.785)
        t.rod('Porphyry',(.054*s,.157,.084),(.091*s,.091,.066),.019,n=6,end=.865)


def _basin(p,q,south):
    m='Porphyry' if south else 'PalatineVein'
    p.drum('Proconnesian',0,0,.001,2.285,.116,32,c=.924,b=.027)
    p.lathe(m,0,0,0,[(.103,1.991),(.166,2.046),(.221,2.044),(.258,1.991),
            (.294,1.741),(.448,1.725),(.564,1.81),(.687,1.858),(.829,1.889),
            (.871,1.873),(.889,1.723),(.844,1.698),(.529,1.621),(.464,.202)],
            48,c=.941,caps=False)
    p.ring('PalatineVein' if south else 'Cipollino',0,0,.269,1.921,.062,40,6,c=.813)
    p.drum('Water',0,0,WATER-.062,1.673,.062,52,c=.961)
    q.drum('Collision',0,0,0,2.258,.145,22)
    q.drum('Collision',0,0,.095,1.946,.806,24)
    if south:
        _serpent(p,False)
        _serpent(p,True)
        for i in range(8):
            f=p.sub(a=i*45)
            f.lathe('PalatineVein',.476,0,.608,[(0,.101),(.076,.092),(.11,.066),
                    (.667,.054),(.726,.089),(.791,.111)],12,c=.966)
            _jet(f,.482,1.379,1.221,.228,.021)
        p.drum('PalatineVein',0,0,1.381,.632,.166,n=28,b=.019,c=.911)
        p.ring('Porphyry',0,0,1.454,.629,.027,28,5)
        _cone(p,1.512,'Porphyry',.956)
        q.drum('Collision',0,0,.786,.618,1.724,12)
    else:
        p.drum('PalatineVein',0,0,.562,.474,.207,n=19,b=.018)
        _cone(p,.732,'MarbleCut',1.132)
        q.drum('Collision',0,0,.659,.426,1.268,13)
        for i,beast in enumerate(('Goat','Cock','Ram')*2):
            a=15+i*60
            f=p.sub(a=a)
            f.box('PalatineVein',1.787,0,.851,.65,.441,.123,.017,c=.839)
            f.instance('FH_EastNea'+beast,1.787,0,.972)
            f.box('GreenCopper',1.787,0,.953,.58,.413,.042,.014,c=.782)
            q.sub(a=a).box('Collision',1.787,0,.847,.674,.392,.862)
            x,h=(-.4,.541) if beast=='Cock' else (-.534,.608)
            _jet(f,1.787+x,.972+h,.626,.132,.023)
    for k in range(4):
        _jet(p.sub(a=90*k+22.),.021,2.498 if south else 1.898,
             .933 if south else .766,.739,.016)


def build():
    _beast(True)
    _beast(False)
    _cock()
    with site('Phialai') as (p,q):
        for s in (-1,1):
            _basin(p.sub(-19.3,5.*s),q.sub(-19.3,5.*s),s>0)
