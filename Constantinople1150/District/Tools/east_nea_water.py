"""Two western phialai, following the subjects in Vita Basilii 85.

The count, scale, positions of spouts and flow arcs are interpretations.
Real tubes, droplets, bright collars and spreading ripples are stationary.
"""
from math import cos,sin,tau,sqrt,degrees
from mason import Frame
import stonework as sw

from east_nea_order import site
from east_spouts import ovoid as _oval, pinecone, socket, stream, sweep


WATER=.637


# A single source of truth for the casting and its stream. Coordinates are
# relative to a rim plinth. The mouths point inward, along negative X.
MOUTHS={'Cock':(-.416,.538,.014),'Ram':(-.558,.607,.021),'Goat':(-.558,.607,.021)}


def _mouth(p,key):
    x,h,r=MOUTHS[key]
    socket(p.sub(x,0,h,180),r,'Bronze')


def _beast(ram):
    p=Frame(sw.Piece('FH_EastNea'+('Ram' if ram else 'Goat')))
    m='Bronze' if ram else 'UmberBronze'
    _oval(p,m,.032,0,.394,.336,.147,.179 if ram else .149)
    sweep(p,m,[(-.121,0,.36,.127),(-.191,0,.427,.137),(-.222,0,.516,.117),
               (-.256,0,.601,.091),(-.296,0,.681,.101)],n=11)
    _oval(p,m,-.293,0,.699,.137,.125,.119)
    p.rod(m,(-.316,0,.715),(-.507,0,.617),.098,n=9,end=.57)
    p.rod('GreenCopper',(-.474,0,.634),(-.532,0,.608),.049,n=9,end=.776)
    _mouth(p,'Ram' if ram else 'Goat')
    for s in (-1,1):
        for i in (-1,1):
            a=(.029+.178*i,.061*s,.443)
            b=(.047+.194*i,.107*s,.207)
            d=(.212*i+.017,.106*s,.041)
            sweep(p,m,[(*a,.039),(.029+.207*i,.094*s,.351,.068),
                       (.032+.212*i,.106*s,.276,.054),
                       (*b,.037),(.01+.213*i,.101*s,.099,.023),(*d,.027)],n=6)
            p.rod('GreenCopper',d,(d[0]-.034,d[1],.016),.037,n=6,end=1.077)
        p.rod('GreenCopper',(-.427,.049*s,.655),(-.48,.061*s,.64),.018,n=6,end=.669)
        sweep(p,m,[(-.308,.045*s,.721,.032),(-.262,.128*s,.743,.036),
                   (-.179,.198*s,.731,.009)],n=6,ref=(0.,0.,1.),aspect=.496)
        # A high brow frames an inlaid eye and a separate incised pupil.
        p.rod(m,(-.417,.053*s,.754),(-.354,.116*s,.765),.022,n=7,end=.783)
        p.rod('Bronze',(-.392,.077*s,.726),(-.392,.107*s,.725),.028,n=9,end=.889)
        p.rod('Giallo',(-.392,.105*s,.725),(-.392,.113*s,.725),.016,n=8)
        p.rod('Niello',(-.394,.111*s,.724),(-.394,.116*s,.724),.008,n=6)
        p.rod('UmberBronze',(-.452,.049*s,.649),(-.373,.074*s,.619),.018,n=7,end=.343)
        if ram:
            # The horn spirals back over the cheek. Slight changes of
            # section suggest the transverse ridges of a cast horn.
            horn=[(-.31,.051*s,.742,.044),(-.285,.07*s,.797,.061)]
            for i in range(23):
                t=i/22.
                a=1.86-5.732*t
                r=.174-.099*t
                horn.append((-.201+r*cos(a),s*(.084+.123*t),.65+r*sin(a),
                             (.064-.051*t)*(1. if i%2 else .917)))
            sweep(p,m,horn,n=7)
            # A few shallow curls follow the curvature of the bronze flank.
            for x in (-.092,.047,.184):
                lock=[]
                for j in range(12):
                    a=j*.459
                    r=.069-.0048*j
                    u=x+r*cos(a)
                    z=.403+r*sin(a)
                    v=.147*sqrt(1.-((u-.032)/.336)**2-((z-.394)/.179)**2)
                    lock.append((u,s*(v+.002),z,.012-.00051*j))
                sweep(p,'Bronze',lock,n=5,tone=.714)
        else:
            horn=[]
            for i in range(11):
                t=i/10.
                horn.append((-.296+.165*t*t+.026*t,s*(.068+.053*t),
                             .764+.34*t-.043*t*t,.042*(1.-.884*t)))
            sweep(p,'Bronze',horn,n=7)
    if not ram:
        sweep(p,m,[(-.39,0,.626,.045),(-.379,0,.535,.036),(-.34,0,.461,.006)])
    sweep(p,m,[(.227,0,.473,.046),(.331,0,.485 if ram else .508,.037),
               (.397,0,.399 if ram else .593,.011)])
    p.mesh.save(False)


def _cock():
    p=Frame(sw.Piece('FH_EastNeaCock'))
    for s in (-1,1):
        x=.021+.038*s
        sweep(p,'Bronze',[(x,.061*s,.027,.019),(x+.024,.064*s,.121,.024),
                          (x-.012,.078*s,.217,.038)],n=6)
        for i in (-1,1):
            p.rod('GreenCopper',(x,.06*s,.032),(x-.082,.064*s+.039*i,.027),
                  .019,n=6,end=.51)
    _oval(p,'Bronze',0,0,.326,.239,.139,.158)
    sweep(p,'Bronze',[(-.105,0,.293,.114),(-.134,0,.391,.131),(-.156,0,.457,.108),
                      (-.161,0,.523,.075),(-.194,0,.579,.077)],n=10)
    _oval(p,'Bronze',-.193,0,.581,.112,.084,.098)
    p.rod('Bronze',(-.254,0,.551),(-.395,0,.524),.04,n=8,end=.375)
    p.rod('Bronze',(-.261,0,.59),(-.407,0,.558),.048,n=8,end=.31)
    _mouth(p,'Cock')
    for i in range(4):
        x=-.264+.049*i
        _oval(p,'UmberBronze',x,0,.663,.039,.031,.051+.018*(i%2),.87,8)
    for s in (-1,1):
        p.rod('Giallo',(-.226,.051*s,.609),(-.234,.089*s,.611),.019,n=7,end=.842)
        p.rod('Niello',(-.234,.087*s,.611),(-.236,.092*s,.611),.009,n=6,end=.826)
        _oval(p,'UmberBronze',-.256,.034*s,.507,.036,.028,.072,.768,8)
        _oval(p,'GreenCopper',.024,.133*s,.357,.163,.037,.081,.82,10)
        for j in range(4):
            sweep(p,'Bronze',[(-.094,.149*s,.321+.018*j,.021),
                              (.051,.166*s,.29+.03*j,.019),
                              (.234,.101*s,.315+.026*j,.006)],n=6,aspect=.718)
    # Several fanned sickle feathers distinguish the cock in silhouette.
    for i in range(5):
        feather=[]
        for j in range(12):
            t=j/11.
            feather.append((.104+t*(.294+i*.037),(.098-.049*i)*t,
                            .337+t*.059+(.224+.034*i)*sin(t*2.878),.036-.032*t*t))
        sweep(p,'Bronze' if i%2 else 'GreenCopper',feather,n=6,aspect=.691)
    p.mesh.save(False)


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
            # Water leaves the hollow white colonnettes just below the
            # annular support. The pipe clears the capital and the soffit.
            socket(f.sub(.591,0,1.302),.019,'PalatineVein')
            stream(f,.587,1.302,1.221,WATER,.239,.019)
        p.drum('PalatineVein',0,0,1.381,.632,.166,n=28,b=.019,c=.911)
        p.ring('Porphyry',0,0,1.454,.629,.027,28,5)
        pinecone(p,1.512,'Porphyry',.956,WATER,.957,.369,.017)
        q.drum('Collision',0,0,.786,.618,1.724,12)
    else:
        p.drum('PalatineVein',0,0,.562,.474,.207,n=19,b=.018)
        pinecone(p,.732,'MarbleCut',1.132,WATER,.788,.288,.016,phase=43.)
        q.drum('Collision',0,0,.659,.426,1.268,13)
        for i,beast in enumerate(('Goat','Cock','Ram')*2):
            a=15+i*60
            f=p.sub(a=a)
            f.box('PalatineVein',1.787,0,.851,.65,.441,.123,.017,c=.839)
            f.instance('FH_EastNea'+beast,1.787,0,.972)
            f.box('GreenCopper',1.787,0,.953,.58,.413,.042,.014,c=.782)
            q.sub(a=a).box('Collision',1.787,0,.847,.674,.392,.862)
            x,h,r=MOUTHS[beast]
            stream(f,1.787+x+.004,.972+h,.641,WATER,.124,r)


def build():
    _beast(True)
    _beast(False)
    _cock()
    with site('Phialai') as (p,q):
        for s in (-1,1):
            _basin(p.sub(-19.3,5.*s),q.sub(-19.3,5.*s),s>0)
