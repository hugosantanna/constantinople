"""Domestic details on both sides of the stair. All positions are local."""
from math import pi,sin,cos,tau
from palace_mason import pair,lantern
from east_porphyra_fabric import (
    ENTRY,UP,SIDES,R,origin,ROSE,GOLD,GREEN,WHITE,CLOUD,BRASS,
    BRONZE,EDGE,OAK,HIT)
from east_porphyra_silks import gathered,swag,cloth,cushion

GREY='PalaceSilver'
BRIGHT='WhiteSilk'
BONE='Ivory'
DARK='Indigo'
WOOD='Cedar'


def lip(p,x,y,z,k=1.):
    """Shallow bowl on a flared foot, fluted below its rolled rim."""
    f=p.sub(x,y,z,k=k)
    f.lathe(GREY,0,0,0,[(0,.174),(.019,.179),(.062,.117),(.093,.121),
          (.107,.195),(.161,.303),(.223,.356),(.271,.389),
          (.303,.392),(.319,.374),(.289,.362),(.212,.326),
          (.152,.241),(.129,.146)],24,c=.996)
    f.ring(BRASS,0,0,.293,.383,.016,24,5)
    for j in range(18):
        a=f.sub(a=j*20)
        a.rod(GREY,(.173,0,.102),(.366,.019,.222),.013,n=5,end=.37)
    for s in SIDES:
        a=f.sub(x=.364*s,z=.23)
        a.ring(BRASS,.042*s,0,0,.091,.015,13,5)
    f.drum('Water',0,0,.212,.328,.016,n=24,c=.829)


def ewer(p,x,y,z,turn=0,k=1.):
    f=p.sub(x,y,z,turn,k)
    f.lathe('Bronze',0,0,0.,[(0.,.094),(.033,.111),(.062,.087),
            (.137,.157),(.243,.187),(.318,.165),(.383,.091),
            (.437,.059),(.566,.064),(.582,.091),(.616,.095),
            (.631,.073),(.61,.067),(.573,.051),(.472,.047)],17,c=.913)
    for h,r in ((.023,.107),(.241,.182),(.392,.081),(.522,.067),(.603,.092)):
        f.ring(BRASS,0,0,h,r,.009,17,4)
    path=[(.067,.56),(.151,.613),(.221,.571),(.253,.488),(.197,.389),(.124,.317)]
    for (u,v),(w,h) in zip(path,path[1:]):
        f.rod(BRASS,(u,0,v),(w,0,h),.017,.856,n=7)
    f.rod(BRONZE,(-.064,0,.534),(-.161,0,.63),.032,n=8,end=.763)


def stools(p,q,x,y,z,w,d,a=0.,plush=False):
    f=p.sub(x,y,z,a)
    b=q.sub(x,y,z,a)
    for i in SIDES:
        for j in SIDES:
            t=f.sub((w/2-.123)*i,(d/2-.092)*j)
            t.lathe(WOOD,0.,0.,.012,[(0,.066),(.041,.062),(.068,.044),
                    (.128,.073),(.173,.064),(.249,.038),(.413,.067)],7,c=.872)
            t.drum(BRASS,0.,0.,.147,.069,.034,7,c=.796)
        f.box(OAK,0.,(d/2-.08)*i,.329,w-.214,.076,.071,.008,c=.821)
    f.box(OAK,0.,0.,.379,w,d,.091,.019,c=.926)
    f.box(BONE,0.,0.,.411,w+.011,d+.006,.026,.005,c=.851)
    if plush:
        cushion(f,DARK,0.,0.,.514,w-.06,d-.067,.171,c=.883)
    b.box(HIT,.0,.0,.014,w,d,.536 if plush else .457)


def linen(p,x,y,z,k=1.,turn=0.):
    """A sleeve of folded linen, with the edges split into separate layers."""
    f=p.sub(x,y,z,turn,k)
    for j in range(4):
        a=f.sub(.019*sin(j*12),.016*cos(j*3),.046*j,a=2.17*j)
        a.box(BRIGHT,.0,.0,0.,.721,.429,.055,.023,c=.975-.052*(j%2))
        a.box('Flax',.217,.0,.001,.037,.436,.056,.009,c=.899)


def coffer(p,q,x,y,z,angle):
    """Low pegged cabinet with bronze straps and a handled sliding tablet."""
    f=p.sub(x,y,z,angle)
    b=q.sub(x,y,z,angle)
    for i in SIDES:
        for j in SIDES:
            f.box(WOOD,.989*i,.241*j,.018,.118,.111,.224,.016,c=.902,grain=3)
        f.box(OAK,.0,.0,.169+int(i>0)*.54,2.237,.799,.102,.027,c=.896,grain=1)
    f.box(WOOD,.0,.0,.231,2.122,.726,.528,.016,c=.897,grain=1)
    for j in (-1,0,1):
        a=f.sub(j*.662,.368,.502)
        a.box(OAK,0.,0.,-.192,.594,.042,.378,.012,c=.901)
        for i in SIDES:
            a.box(BONE,i*.226,.027,-.157,.017,.032,.306,c=.751)
            a.box(BONE,.0,.026,i*.138,.469,.034,.02,c=.897)
        a.rod(BRASS,(0.,.018,0.),(0.,.067,0.),.095,c=.876,n=10)
        a.rod('Black',(0.,.05,0.),(0.,.071,0.),.061,c=.823,n=10)
        a.round(BRASS,.0,.084,-.029,.039,.075,n=7)
    for s in SIDES:
        f.box(BRONZE,s*.898,0.,.156,.071,.802,.656,.006,c=.78)
        for z in (.227,.327,.622,.79):
            f.round(BRASS,.898*s,.401,z-.01,.012,.024,6)
    b.box(HIT,.0,.0,.033,2.219,.811,.796)


def entry(p,q):
    # Two leaves stand folded inwards. Thin tall panels sit between rebates.
    for s in SIDES:
        f=p.sub(ENTRY+.983*s,-R+.693)
        b=q.sub(ENTRY+.983*s,-R+.693)
        f.box(OAK,0,0,.046,.084,1.001,2.333,.014,c=.836,grain=3)
        b.box(HIT,0,0,.021,.121,1.007,2.382)
        for z,h in ((.193,.534),(.798,.694),(1.566,.633)):
            f.box(WOOD,-.044*s,0,z,.031,.799,h,.011,c=.928)
            f.box('PalaceOak',-.061*s,0,z+.083,.026,.62,h-.155,.012,c=.783)
            for j in SIDES:
                f.box(BRASS,-.076*s,.339*j,z+.073,.012,.025,h-.146,c=.938)
        for z in (.131,.757,1.519,2.243):
            f.box(BRONZE,-.057*s,-.043,z,.044,.922,.053,c=.927)
        f.rod(BRASS,(-.052*s,.278,1.245),(-.103*s,.278,1.245),.092,n=13)
        f.rod(BRONZE,(-.111*s,.278,1.202),(-.123*s,.278,1.225),.03,n=6)
        def ring(a):return (-.119*s,.278+.081*sin(a),1.126+.081*cos(a))
        for j in range(12):
            f.rod(BRASS,ring(tau*j/12),ring(tau*(j+1)/12),.012,n=5)
    # The arch above the door admits light through a radial bronze grille.
    t=p.sub(ENTRY,-R,a=180.)
    t.box(CLOUD,.0,-.224,2.391,2.493,.718,.142,.013,c=.951)
    t.box(GREEN,.0,.124,2.418,2.47,.112,.063,.007,c=.883)
    q.box(HIT,ENTRY,-R+.208,2.365,2.399,.718,.178)
    for i in range(11):
        a=(i+1)*pi/12
        t.rod(BRONZE,(.126*cos(a),-.172,2.49+.131*sin(a)),
              (1.039*cos(a),-.172,2.498+.868*sin(a)),.021,n=6)
    t.rod(ROSE,(0,-.228,2.552),(0,-.126,2.552),.139,n=14)
    t.arch(BRASS,0,-.175,2.504,.66,.067,.032,n=20,rise=.578)
    for s in SIDES:
        x=1.305*s
        a=t.sub(x)
        a.box(CLOUD,.0,.082,.018,.449,.289,.291,.021,c=.892)
        a.box(ROSE,.0,.083,.289,.298,.269,1.953,.014,c=.917)
        for j in SIDES:
            a.box(CLOUD,j*.143,.196,.238,.056,.122,1.991,.011,c=.898)
        a.box(WHITE,.0,.087,2.219,.431,.287,.134,.013,c=.92)
        q.box(HIT,ENTRY-x,-R-.067,.017,.411,.283,2.379)
    # The bracket is fastened at the side clear of the opening.
    t.box(OAK,1.711,.073,2.48,.177,.174,.876,.011,c=.82)
    t.beam(BRONZE,(1.711,.015,3.238),(1.711,.451,3.238),.06,.062)
    t.beam(BRONZE,(1.711,.077,2.907),(1.711,.409,3.24),.042,.042)
    lantern(t,1.711,.401,3.227,.19,.74,'Hood',128,613)


def preparatory(p,q):
    floor=.027
    t=p.sub(z=floor)
    b=q.sub(z=floor)
    for i in range(6):
        x=(i-2.5)*1.573
        t.slab(CLOUD,x,.366,.017,1.566,.334,.039,.011,c=.912)
        t.slab(CLOUD,x,4.467,.018,1.566,.342,.037,.009,c=.881)
        t.slab(GREEN,x,4.224,.021,1.564,.089,.038,c=.841)
    # A shallow marble washing shelf, draped linen and a bronze jug.
    f=t.sub(-2.393,4.007)
    for s in SIDES:
        f.box(EDGE,1.188*s,.0,.0,.282,.651,.783,.021,c=.856)
        f.box(GREEN,1.188*s,0.,.647,.334,.694,.097,.014,c=.848)
    f.box(CLOUD,0.,0.,.727,3.637,1.107,.176,.033,c=.917,chip=.514)
    f.box(WHITE,.0,.534,.742,3.369,.289,.787,.019,c=.944)
    f.box(GOLD,.0,.561,1.476,3.482,.316,.055,.013,c=.796)
    lip(f,-.395,-.051,.899,1.326)
    ewer(f,.847,-.019,.901,21.66,1.093)
    linen(f,-1.349,.011,.906,.811,-4.97)
    b.box(HIT,-2.393,4.007,.004,3.589,1.078,.921)
    b.box(HIT,-2.393,4.411,.819,3.393,.453,.719)
    b.box(HIT,-2.769,3.966,.899,1.082,.973,.427)
    # Linen cases are placed where an attendant can turn without entering the stair.
    coffer(t,b,2.994,4.032,.019,180.)
    linen(t,3.468,4.027,.828,1.143,4.)
    linen(t,2.357,4.051,.827,.867,-8.311)
    for j in range(3):
        a=t.sub(2.944+j*.159,4.067,.927)
        a.rod('Flax',(0,-.32,0),(0,.351,0),.083,c=.932,n=10)
        a.rod(WOOD,(0,-.075,0),(0,-.025,0),.091,n=10,c=.911)
    stools(t,b,-4.184,2.417,0.,2.24,.517,90.)
    for k in range(3):
        a=t.sub(-2.252+1.388*k,.414,2.339)
        a.rod(OAK,(-.719,0,0),(.719,0,0),.043,c=.836,n=7)
        a.rod(OAK,(.691,0,0),(.691,-.341,0),.043,c=.793,n=7)
        if k==0:a.rod(OAK,(-.691,0,0),(-.691,-.341,0),.043,c=.793,n=7)
        if k==2:continue
        def veil(u,v):
            return (u-.518,.026+.048*sin(13*u)+.053*sin(v*pi),
                    -.139-1.622*v+.025*sin(17*u)+.149*(1-v)**2)
        cloth(a,'Flax' if k else 'WhiteSilk',16,9,veil,.996,
              lambda u,v:(u*2.36,v*3.48))
        for v in (.656,.691):
            def strip(u,w):
                x,y,z=veil(u,v+.017*w)
                return x,y+.006,z
            cloth(a,'Indigo',16,1,strip,.791)
    # Timbers support the upper floor and give the lamp chains a real fastening.
    for x in (-4.46,-2.119,.01,2.177,4.484):
        t.box(OAK,x,2.459,5.717,.219,4.69,.247,.018,c=.819,grain=2)
    for x in (-2.119,2.177):
        lantern(t,x,2.439,5.769,1.873,.846,'Hood',219,699)
    # Rail ends and shallow brackets sit against the wall under the high lights.
    for y in (.253,4.694):
        t.box(WHITE,0.,y,4.694,9.613,.244,.139,.017,c=.863)
        t.box(GREEN,0.,y,4.799,9.615,.268,.086,c=.784)


def private(p,q):
    t=p.sub(z=UP)
    b=q.sub(z=UP)
    # A bronze and silver wash set on a cedar coffer. The front is kept clear.
    coffer(t,b,.374,-1.525,.014,0.)
    lip(t,.116,-1.544,.826,.808)
    ewer(t,.813,-1.546,.83,-26.,.86)
    linen(t,-.356,-1.516,.838,.592,-4.361)
    b.box(HIT,.319,-1.515,.776,1.679,.627,.552)
    # A narrow cushioned sill seat by the east light.
    stools(t,b,4.241,1.919,.014,2.238,.674,90.,True)
    # A plain privacy hanging can be drawn across the upper entrance.
    a=t.sub(ENTRY,-1.934)
    a.rod(BRONZE,(-1.201,.021,3.638),(1.217,.021,3.638),.034,n=8)
    for s in SIDES:
        a.rod(BRASS,(1.107*s,-.243,3.631),(1.107*s,.064,3.631),.031,n=7)
        gathered(a.sub(x=1.11*s),s,3.466,3.592,.398,DARK,.246)
    swag(a,2.288,3.597,'Flax',.194)


def household():
    with pair('PurpleHousehold') as (p,q):
        a,b=origin(p),origin(q)
        entry(a,b)
        preparatory(a,b)
        private(a,b)
