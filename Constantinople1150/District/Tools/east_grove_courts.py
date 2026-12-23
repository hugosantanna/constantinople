"""Inhabited transitions between the old gate and the two lower courts."""
from math import sin,pi
from palace_mason import pair, lantern
from east_fabric import coping
from east_grove_site import (DAPHNE,BOWER,PERISTYLE,FIG,SHADE,LOWER,SIGMA,SOUTH,
                             HIT,BLOCK,VEIN,FOSSIL,WHITE,GREEN,OAK,SIDES,ground)
from east_grove_botany import tree,PATCH
from east_grove_arcade import post,hanging,clampblock,trim
from east_grove_spring import figbed,harvest


def herbary(p,q,x,y,z,w,d,trees=(),angle=0):
    """Low bed edged with split stone and occasional reused gutter tiles."""
    f=p.sub(x,y,z,angle)
    b=q.sub(x,y,z,angle)
    f.box('ClayLoam',0,0,-.016,w-.139,d-.139,.334,c=.831,offset=True)
    b.box(HIT,0,0,-.041,w,d,.422)
    for j in (0,1):
        s=f.sub(a=j*90)
        u,v=(w,d) if not j else (d,w)
        for hand in SIDES:
            for i in range(3):
                m=FOSSIL if (j+i)%3 else BLOCK
                s.box(m,(i-1)*(u-.159)/3,(v-.167)*.5*hand,-.032,
                      (u-.168)/3,.167,.458,.016,c=s.rng.uniform(.761,.958),chip=.839)
    nw,nd=max(1,round(w/3.14)),max(1,round(d/2.31))
    for j in range(nw):
        for h in range(nd):
            a=((j+.5)/nw-.5)*w
            e=((h+.5)/nd-.5)*d
            f.instance(PATCH+str((h+j)%2),a,e,.312,7*j-3*h,
                       [w/nw/3.971,d/nd/2.848,.857],limit=65.)
    for u,v,k,sc in trees:tree(f,b,u,v,.314,k,sc,f.rng.uniform(0.,355.))


def thresholds(p,x,y,z,w,angle=0):
    """Three intact stone courses survive at selected openings."""
    f=p.sub(x,y,z,angle)
    for j,mat in enumerate((GREEN,WHITE,BLOCK)):
        f.slab(mat,0,.494+j*.147,.024,w,.137,.071,.007,c=.874)
    for j in range(5):
        t=f.sub((j-2)*w/5,1.142)
        t.slab('Pavonazzetto',0,0,.02,w/5-.013,.521,.074,.009,
               c=t.rng.uniform(.712,.897),offset=True)


def lattice(p,q,x,y,z,d,w,top,angle=0):
    """A low wooden arbour tied into stone footings, open across both axes."""
    a=p.sub(x,y,z,angle)
    b=q.sub(x,y,z,angle)
    for s in SIDES:
        u=s*w*.5
        for v in (-d*.5,0.,d*.5):
            f=a.sub(u,v)
            f.box(BLOCK,0,0,-.023,.702,.737,.334,.021,c=.744)
            f.box(VEIN,0,0,.28,.512,.534,.269,.019,c=.858,chip=.756)
            f.box('Cedar',0,0,.516,.219,.227,top-.47,.016,c=.773,grain=3)
            for level in (.578,top-.33):
                f.box('Iron',0,0,level,.244,.253,.074,c=.781)
            f.beam(OAK,(0,0,top-.796),(-s*.85,0,top-.028),.102,.123,c=.817)
            f.beam(OAK,(0,0,top-.794),(0,(.67 if v<=0 else -.67),top-.079),.116,.147,c=.722)
            b.box(HIT,u,v,-.053,.498,.51,top+.207)
        a.box(OAK,u,0,top-.135,.277,d+.927,.221,.014,c=.912,grain=2)
    for v in (-d*.5,0.,d*.5):
        a.box('Cedar',0,v,top-.053,w+1.291,.224,.236,.019,c=.821)
    for i in range(17):
        yy=((i+.5)/17-.5)*(d+1.)
        n=a.rng.uniform(.424,.633)
        a.beam('Cedar',(-w*.5-n,yy,top+.139),(w*.5+n,yy+.045,top+.148),.097,.112,c=.797)
        if i%4==1:
            for s in SIDES:
                a.box('Iron',s*w*.5,yy,top-.115,.292,.075,.349,c=.697)
    b.box(HIT,0,0,top-.137,w+.853,d+.731,.326)
    lantern(a,0.,0.,top+.054,.216,.951,'Hood',108,564)
    # The canes run above the battens, the leafy tips droop along the edges.
    for v in (-.448,-.261,-.117,.138,.372):
        root=v*w
        u=a.rng.uniform(0.,1.)
        prev=(root,-d*.55,top+.247)
        for j in range(24):
            height=top+.249+.046*sin(.96*j+u)
            yy=(j/23-.5)*(d+.84)
            xx=root+.177*sin(.473*j+u)
            nxt=(xx,yy,height)
            a.rod('Stem',prev,nxt,.018,c=.867,n=5)
            prev=nxt
            for k in (-1,1):
                f=a.sub(*nxt,a=90*k+a.rng.uniform(-31.,42.))
                f.rod('Stem',(0,0,0),(0,.318,.049),.009,.968,4,end=.396)
                for i in (0,1,2):
                    t=f.sub(.032*k,.126*i,.043,a=i*111)
                    tint=a.rng.uniform(.667,1.117)
                    col=(int(124*tint),int(161*tint),int(107*tint),19)
                    t.face('ManganaVine',[(0,0,0),(.177,.082,.04),
                           (.202,.209,.027),(.021,.333,-.038),
                           (-.169,.18,.027),(-.158,.099,.04)],col)
    for s in SIDES:
        hanging(a.sub(a=90*s),0,w*.5+.032,top+.214,.819,7)


def awning(p,q,x,y,z,length,a=0):
    """Resting seat in the shade of a mended fabric shelter."""
    f=p.sub(x,y,z,a)
    b=q.sub(x,y,z,a)
    w=length*.5
    for j in SIDES:
        f.box(OAK,w*j,0,.003,.158,.18,2.831,.019,c=.776)
        f.box(BLOCK,w*j,0,.017,.419,.437,.491,.022,c=.779)
        f.beam('Cedar',(w*j,-1.35,2.571),(w*j,.891,2.964),.131,.144)
        f.beam(OAK,(w*j,0,1.989),(w*j,-1.231,2.557),.089,.088)
        b.box(HIT,w*j,0,0,.354,.364,2.795)
    coping(f,b,0.,-.073,.039,length-.319,.613)
    f.box('Cedar',0,0,2.71,length+.372,.193,.198,.021,c=.637)
    for y0,y1 in ((-1.341,-.642),(-.642,.135),(.135,.859)):
        def z(u):return 2.923+.179*u-.071*sin((u+1.35)*2.93)
        for j in range(12):
            def sample(i,v):
                return ((i/12-.5)*length,v,z(v)-.121*sin(pi*i/12))
            pts=[sample(j,y0),sample(j+1,y0),sample(j+1,y1),sample(j,y1)]
            f.face('WhiteSilk' if j in (1,10) else 'Lapis',pts,.791)
    lantern(f,w-.441,-.059,2.788,.125,.788,'Hood',71,418)


def daphne(p,q):
    # The threshold is between existing revetment piers. Do not conceal the
    # older brick screen, which remains legible looking up from the descent.
    thresholds(p,-12.5,372.,DAPHNE,3.949)
    herbary(p,q,-19.596,374.239,DAPHNE,5.046,2.375,[(0.,0.,'cypress',.804)])
    herbary(p,q,-5.776,379.577,DAPHNE,4.659,2.183,[(0.,0.,'cypress',.698)])
    coping(p,q,-18.58,380.548,DAPHNE,3.862,.658)
    post(p,q,-9.316,380.449,DAPHNE,129.,.907,111)
    # Two old column bases justify the projecting timber across the threshold.
    for s in SIDES:
        x=-12.5+s*2.713
        p.box(BLOCK,x,373.761,DAPHNE-.019,.736,.773,.417,.018,c=.786)
        p.drum(WHITE,x,373.761,DAPHNE+.339,.289,2.608,12,top=.211,c=.912)
        p.box(VEIN,x,373.761,DAPHNE+2.801,.692,.698,.297,.021,c=.913,chip=.613)
        q.box(HIT,x,373.761,DAPHNE,.611,.617,3.334)
    p.box(OAK,-12.5,373.761,DAPHNE+3.071,6.238,.512,.362,.023,c=.776)
    trim(p,-12.5,374.023,DAPHNE+3.092,5.323,height=.288)
    q.box(HIT,-12.5,373.761,DAPHNE+3.041,6.228,.529,.416)
    lantern(p,-12.5,373.779,DAPHNE+3.102,.131,.812,'Hood',147,642)


def bower(p,q):
    thresholds(p,-12.5,394.,BOWER,4.47)
    lattice(p,q,-13.142,400.482,BOWER,8.283,5.429,3.267)
    herbary(p,q,-21.222,400.841,BOWER,4.248,8.164,
            [(-.32,-2.049,'cypress',.888),(.243,1.718,'broad',.956)])
    herbary(p,q,-7.687,400.453,BOWER,2.842,6.442,
            [(.01,-1.154,'cypress',.957)])
    herbary(p,q,-20.796,414.663,BOWER,5.188,2.744,[(0.,0.,'fig',.933)])
    coping(p,q,-17.246,401.723,BOWER,3.477,.631,90)
    coping(p,q,-21.032,412.669,BOWER,3.047,.711)
    # A deliberately incomplete fragment of an older paving strip.
    for j in range(9):
        x=-23.36+j*1.943
        for s in SIDES:
            if s==1 and j in (2,5,6):continue
            y=409.551+1.947*s
            p.slab(GREEN,x,y,BOWER+.026,1.938,.193,.052,c=.734)
            p.slab(WHITE,x,y+.149*s,BOWER+.028,1.926,.091,.049,c=.919)
    post(p,q,-7.756,414.751,BOWER,156.,.882,121)
    # A basket left with the picked fruit in the southern light.
    harvest(p,q,-9.027,415.404,BOWER+.019,11.)


def gate(p,q):
    thresholds(p,25.,410.,PERISTYLE,5.93,90.)
    herbary(p,q,7.896,405.526,PERISTYLE,8.521,3.843,
            [(-2.173,.023,'cypress',.841),(1.874,-.157,'fig',.837)])
    herbary(p,q,5.397,415.378,PERISTYLE,4.283,2.479,
            [(.066,-.111,'cypress',.771)])
    # The canopy frames the peristyle opening, keeping the gate itself open.
    awning(p,q,18.16,415.537,PERISTYLE,7.928)
    post(p,q,22.839,405.692,PERISTYLE,164.,.927,116)
    for s in SIDES:
        x=20.325
        clampblock(p,x,410+s*3.997,PERISTYLE-.012,2.412,.557,.387,0.)
        q.box(HIT,x,410+s*3.997,PERISTYLE,2.394,.571,.397)


def fruit(p,q):
    figbed(p.sub(z=FIG),q.sub(z=FIG),-18.189,436.345,1.048)
    figbed(p.sub(z=FIG),q.sub(z=FIG),-8.911,443.294,.906)
    harvest(p,q,-18.781,444.136,FIG+.018,3.282)
    post(p,q,-7.174,435.122,FIG,112.,.873,104)
    herbary(p,q,-6.583,436.929,FIG,1.422,2.393)
    for x in (-14.914,-11.12):
        p.box(WHITE,x,439.527,FIG+.003,.147,9.94,.018,c=.914)
    # A few dropped fruit near the basket, well away from the route.
    for i in range(7):
        p.round('Linen',p.rng.uniform(-19.398,-17.71),p.rng.uniform(443.33,443.764),
                FIG+.001,.046,.087,7,c=(96,61,88))


def lower(p,q):
    herbary(p,q,-16.598,466.322,SHADE,2.837,2.325,[(0.,0.,'cypress',.707)])
    herbary(p,q,-6.668,466.461,SHADE,5.437,2.747,
            [(-1.038,.029,'broad',.795)])
    awning(p,q,-10.064,474.329,SHADE,7.093)
    post(p,q,-3.654,468.549,SHADE,126.,.888,85)
    # A short aisle of mature trees opens the view toward the Sigma.
    herbary(p,q,18.312,472.036,LOWER,3.741,8.759,
            [(-.342,-2.893,'cypress',.941),(.291,1.03,'broad',.839)])
    herbary(p,q,8.553,467.732,LOWER,2.684,2.361,[(0.,0.,'cypress',.787)])
    coping(p,q,15.046,474.725,LOWER,3.367,.662,90.)
    post(p,q,12.706,478.723,LOWER,169.,.951,93)
    # The angular court follows the existing Sigma gate and level change.
    thresholds(p,22.,504.,SIGMA,4.921,90.)
    thresholds(p,0.,511.5,SOUTH,5.039,180.)
    herbary(p,q,-.171,492.199,SIGMA,6.663,2.251,
            [(-1.523,0.,'cypress',.793),(1.561,-.03,'cypress',.881)])
    herbary(p,q,17.716,495.078,SIGMA,5.165,5.814,
            [(-1.118,-1.098,'fig',.918),(1.319,1.487,'cypress',.87)])
    herbary(p,q,17.591,509.434,SIGMA,5.424,2.107,[(.69,.163,'cypress',.746)])
    coping(p,q,13.499,495.976,SIGMA,3.752,.682,90)
    post(p,q,12.71,508.34,SIGMA,-126.,.911,126)
    post(p,q,-3.361,498.693,SIGMA,-49.,.856,102)
    # Edge markers frame the last exit without another triumphal arch.
    for u in (500.678,507.32):
        p.box(BLOCK,19.592,u,SIGMA-.01,.757,.839,.707,.021,c=.86)
        p.drum(VEIN,19.592,u,SIGMA+.671,.344,1.359,14,top=.268,c=.837)
        p.box(WHITE,19.592,u,SIGMA+1.973,.688,.684,.193,.019,c=.878)
        p.drum(GREEN,19.592,u,SIGMA+2.163,.262,.097,n=10)
        p.round(WHITE,19.592,u,SIGMA+2.224,.219,.419,11)
        q.box(HIT,19.592,u,SIGMA,.774,.827,2.488)


def runnel(p,q):
    """A working trough at the bottom of the short garden recovery stair."""
    x,y=19.938,481.26
    z=ground(x,y)
    f=p.sub(x,y,z)
    b=q.sub(x,y,z)
    f.box(BLOCK,0,0,-.232,2.729,1.163,.477,.022,c=.697,chip=.788)
    f.box(FOSSIL,0,0,.214,2.604,1.018,.166,.013,c=.779)
    for s in SIDES:
        f.box(FOSSIL,s*1.188,0,.363,.201,1.039,.418,.027,c=.739)
        f.box(VEIN,0,s*.428,.365,2.224,.189,.414,.021,c=.67,chip=.664)
    f.drum('GroveVerdigris',-.744,.413,.723,.088,.081,9,c=.828)
    f.box('GroveRainPool',0,0,.361,2.219,.866,.317,c=.794)
    f.rod('GreenCopper',(-.711,-1.17,1.233),(-.711,-.179,1.101),.057,n=8,end=.888)
    f.rod('GreenCopper',(-.711,-.193,1.113),(-.711,-.113,.954),.064,n=8,end=1.279)
    f.drum('Black',-.711,-.111,.931,.052,.054,8)
    # The feed pipe enters the retaining wall beneath the terrace.
    f.box(BLOCK,-.71,-1.123,.739,.537,.297,.752,.032,c=.719)
    f.box(VEIN,-.71,-1.098,1.399,.623,.337,.156,.017,c=.87)
    b.box(HIT,0,0,-.113,2.708,1.173,.893)
    b.box(HIT,-.71,-1.098,.61,.562,.331,.877)
    for j in range(3):
        u=1.074-.147*j
        f.instance('GroveRush',u,-.417,.657,a=71*j,k=.672,limit=44.)
    for s in SIDES:
        f.instance('GroveFern',s*1.431,.253,-.061,a=17*s,k=1.065,limit=55.)
    for j,(u,v) in enumerate(((1.347,1.221),(1.003,1.41),(-.662,1.268),(-.203,1.296))):
        f.drum(BLOCK,u,v,-.174,.247,.208,6,c=.777,top=.186)
    # Only a narrow trace of dampness under the spout and broken lip.
    f.ring('Water',-.726,-.115,.679,.137,.008,18,4)


def build_courts():
    with pair('WesternVines') as (p,q):
        daphne(p,q)
        bower(p,q)
        gate(p,q)
    with pair('WesternFigSteps') as (p,q):
        fruit(p,q)
        lower(p,q)
        runnel(p,q)
