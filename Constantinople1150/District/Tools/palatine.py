"""Palace ranges and galleries. See Docs/EasternWalk.md for the analogies.

Local +Y faces out. The front and both long sides are pierced. Shutters
open into the garden, and a deep balcony shades the lower architraves.
No part of this elevation is a survey of a palace standing in 1150.
"""
from math import ceil, floor, sin, cos, pi
from courtlight import hang
from courtcloth import hanging
from house import hipped_roof
from finishes import clone

T=1.12
HALF=13.34
STOREY=9.572
EAVE=15.324
WIDTH=2*HALF+T
STONE='Limestone'
JAMB='Proconnesian'

def prepare():
    # Only the palatine roofs receive this deeper, variegated fired cover.
    clone('HallPans','Tiles',(.477,.713,.998))
    clone('CourtOak','Wood',(.75,.82,.794))

def knot(p,x,y,z,d,band='RedBrick',m='MarbleCut'):
    """A laid diamond of four brick fillets enclosing a square on point."""
    for i in range(4):
        a=i*pi*.5
        b=(i+1)*pi*.5
        p.beam(band,(x+d*cos(a),y,z+d*sin(a)),(x+d*cos(b),y,z+d*sin(b)),d*.21,d*.25,c=.833)
    p.profile(m,[(x-d*.54,z),(x,z-d*.54),(x+d*.54,z),(x,z+d*.54)],y+.003,.105,c=.872)
    p.box('Porphyry',x,y+.063,z-d*.147,d*.294,.037,d*.294,.005,c=.817)

def handrail(p,length,z,count,m=JAMB):
    # Paired posts with deep rectangular sockets and a crossed screen.
    space=length/count
    p.box(m,0,0,z,length+.177,.247,.141,.017,c=.929)
    p.box(m,0,0,z+.931,length+.198,.262,.172,.023,c=.883)
    p.box('Giallo',0,0,z+.915,length+.147,.229,.046,.007,c=.853)
    for j in range(count+1):
        x=-length*.5+j*space
        p.box(m,x,0,z+.119,.146,.18,.852,.012,c=.881)
        p.box(m,x,0,z+.177,.202,.205,.106,.012,c=.893)
        p.box(m,x,0,z+.795,.203,.215,.1,.011,c=.893)
        if j==count:continue
        for k in range(2):
            left=x+.072+k*(space-.144)*.5
            right=left+(space-.144)*.5
            p.beam(m,(left,0,z+.138),(right,0,z+.933),.074,.083,c=.901)
            p.beam(m,(left,.014,z+.933),(right,.014,z+.138),.074,.085,c=.844)

def balcony(p,span,depth,project=False,rich=False):
    """Front terrace sits on the porch. Side loggias stand on stone consoles."""
    n=max(3,round(span/1.903))
    p.box('CourtOak',0,depth*.5,STOREY-.513,span,depth+.113,.335,.022,grain=1)
    p.slab('MarbleCut',0,depth*.5,STOREY,span+.176,depth+.25,.218,.024,c=.871)
    p.box('Giallo',0,depth+.085,STOREY-.237,span+.143,.121,.068,.011)
    if project:
        for i in range(n+1):
            a=p.sub(-span*.5+span*i/n,0,STOREY)
            for y,h in ((.33,-1.312),(.621,-1.072),(.912,-.824)):
                a.box(STONE,0,y*.84,h,.388,y*1.53,.289,.027,c=.842)
            a.beam('MarbleCut',(0,.156,-1.416),(0,depth-.033,-.493),.241,.31)
            a.box('Porphyry',0,depth-.082,-.705,.263,.264,.215,.017)
    handrail(p.sub(y=depth-.039),span-.28,STOREY,n)
    for s in (-1,1):
        handrail(p.sub(s*(span*.5-.14),depth*.5,a=90),depth-.113,STOREY,max(1,round(depth/1.772)))
    if rich:
        for j in (-1,0,1):
            x=j*5.765
            w=2.419 if not j else 1.371
            p.rod('Bronze',(x-w*.618,depth+.175,STOREY+1.067),
                  (x+w*.618,depth+.175,STOREY+1.067),.044,n=9)
            hanging(p,x,depth+.235,STOREY+1.072,w,2.122 if not j else 1.663,
                    2 if not j else 1,folds=7,seed=j+6)
            for s in (-1,1):
                p.round('Gilt',x+s*w*.607,depth+.177,STOREY+1.071,.087,.111,n=9)

def shutter(a,w,h,s,angle):
    f=a.sub(s*(w+.027),.628,0,angle*s)
    k=-s*w*.479
    f.box('CourtOak',k,0,.037,.953*w,.076,h-.082,.009,grain=3,c=.901)
    for i in range(4):
        x=-s*w*(.13+.231*i)
        f.box('Cedar',x,.039,.108,w*.211,.067,h-.221,.011,c=.757+.055*(i%2),grain=3)
    for z in (.19,.533*h,h-.231):
        f.box('Iron',k,.085,z,w*.941,.053,.078,.008,c=.861)
        f.box('Wood',k,-.06,z-.073,w*.944,.086,.141,.009,c=.711)
        for i in range(3):f.round('Bronze',-s*w*(.183+.311*i),.114,z+.039,.027,.028,n=6)

def lower(p,q,x,width,tall,seed):
    """Rectangular open bays under massive lintels. Rear ledge is indoors."""
    p=p.sub(x)
    q=q.sub(x)
    w=1.074 if width>4.27 else .931
    h=3.447 if tall else 3.239
    sill=3.369 if tall else 3.717
    top=sill+h
    q.box('Collision',0,0,-1.211,width,T+.028,STOREY+1.23)
    p.box('PaleBrick',0,0,-1.284,width,T,sill+1.284,c=.886)
    p.box('OldBrick',0,0,top,width,T,STOREY-top,c=.836)
    for s in (-1,1):
        u=s*(width+2*w)*.25
        p.box('OldBrick',u,0,sill,width*.5-w,T,h,c=.825)
        p.box(JAMB,s*(w+.148),0,sill-.026,.306,T+.377,h+.077,.028,c=.939)
        p.box('Verde',s*(w+.305),.588,sill,.113,.214,h,.012,c=.866)
        for k in range(5):
            p.box('Chalk',s*(width*.5+w+.365)*.5,.538,sill+.37+k*.621,
                  width*.5-w-.348,.14,.133,c=.769)
        shutter(p.sub(z=sill),w,h,s,(-125.-((seed*53+s*21)%35)))
    p.box(JAMB,0,0,sill-.28,2*w+.966,T+.643,.306,.042,c=.877)
    p.box(JAMB,0,0,top,2*w+.947,T+.626,.382,.031,c=.923)
    p.box('Giallo',0,.856,top+.273,2*w+.982,.087,.091,.012)
    p.box('Pavonazzetto',0,-.611,top+.398,width-.027,.383,.462,.033,c=.845)
    # A removable timber guard across the lower part only.
    p.box('CourtOak',0,.298,sill+1.135,2*w+.06,.141,.145,.013,grain=1)
    for j in range(7):
        p.box('CourtOak',(j-3)*w*.281,.298,sill+.026,.071,.079,1.121,.006,grain=3)
    # The bottom of the hall has a heavy marble dado inside.
    p.box('MarbleCut',0,-.549,.01,width,.262,.622,.022,c=.864)
    p.box('Verde',0,-.541,.638,width-.017,.201,2.284,.017,c=.836)
    p.box('Pavonazzetto',0,-.656,.809,width-.491,.077,1.938,.015,c=.958)
    p.box('Giallo',0,-.652,2.953,width,.163,.117,.011)
    for z,h in ((.46,.361),(1.783,.23),(2.218,.203),(7.71,.217),(8.261,.136)):
        p.box('Limestone',0,.543,z,width,.162,h,c=.873)
    knot(p,0,.601,1.098,.36,'RedBrick','MarbleCut')

def gallery_light(p,x,span,seed,front=False):
    """True openings and arches, graduated springers and brick mosaics."""
    a=p.sub(x)
    r=1.012 if not front else 1.167
    sill=STOREY+(.068 if front else .797)
    spring=12.884
    top=EAVE
    rise=r+.029
    m='OldBrick' if seed%3 else 'PaleBrick'
    a.box(m,0,0,STOREY-.016,span,T,sill-STOREY+.016,c=.883)
    for s in (-1,1):
        a.box(m,s*(span+2*r)*.25,0,sill,span*.5-r,T,top-sill,c=.834)
        a.box(JAMB,s*(r+.094),.014,sill,.231,T+.27,spring-sill,.015,c=.894)
        a.box('Pavonazzetto',s*(r+.149),.049,spring-.132,.51,T+.412,.176,.022,c=.936)
        for j in range(5):
            z=10.524+.455*j
            a.box(STONE,s*(r+.204+span*.5)*.5,.538,z,
                  span*.5-r-.204,.162,.144,c=.788)
    a.spandrel('OldBrick',0,0,spring,r,T,top,24,c=.85,rise=rise)
    a.arch('MarbleCut',0,-.566,spring,r,.15,.244,n=22,rise=rise)
    a.voussoirs('RedBrick',0,.571,spring,r-.054,.287,.385,19,'MarbleCut',2,rise=rise)
    a.arch('Limestone',0,.569,spring,r+.326,.197,.083,c=.861,n=27,rise=rise+.38)
    a.arch('RedBrick',0,.557,spring,r+.412,.191,.103,c=.878,n=29,rise=rise+.465)
    a.box(JAMB,0,.011,sill-.164,2*r+.675,T+.429,.204,.019,c=.889)
    if not front:
        # Distinct wooden mullions in the upper hall. The air above the
        # coloured strips is open and can actually admit sun and skylight.
        for s in (-1,1):
            a.box('CourtOak',s*(r-.078),-.168,sill,.108,.121,spring-sill,.011,c=.769)
        for z in (sill+.187,spring-.122):a.box('Bronze',0,-.167,z,2*r,.122,.09,.011)
        a.box('CourtOak',0,-.172,sill,.127,.149,spring-sill,.009,c=.767)
        for j in (-1,1):
            # Cobalt and honey accents, painted surfaces on the head rails.
            a.box('BlueSmalt' if seed%3 else 'Giallo',j*r*.482,-.167,spring-.257,
                  .79*r,.082,.122,.011,c=.793)
            a.rod('Bronze',(0,-.17,spring-.074),(j*r*.859,-.17,spring+.505),.029,n=8)
    a.box('Limestone',0,.537,14.619,span,.197,.19,c=.882)
    a.box('MarbleCut',0,-.521,14.377,span,.216,.239,c=.856)

def upper_front(u,seed,n=7):
    span=2*HALF/n
    for j in range(n):
        x=(j+.5-.5*n)*span
        gallery_light(u,x,span,seed*n+j,not seed and j==n//2)
        if j:
            x-=span*.5
            knot(u,x,.608,13.933,.604,'MarbleCut','OldBrick')
            for s in (-1,1):
                knot(u,x+s*.343,.591,13.106,.192,'Limestone','RedBrick')
    u.mesh.flush()

def outside(p,index):
    # Horizontal pale strings bind the seven bays. Small red brick teeth
    # form a shadow line above the heavily projecting limestone table.
    for z,d,h,m in ((8.712,.424,.181,STONE),(9.181,.494,.234,'MarbleCut'),
                   (9.573,.271,.127,'RedBrick'),(9.794,.311,.173,'Chalk'),
                   (14.961,.487,.221,'Limestone'),(15.176,.579,.139,'RedBrick')):
        if index!=2 or z>14:
            p.box(m,0,.55,z,WIDTH+.134,d,h,.016,c=.857)
    for j in range(62):
        x=(j-30.5)*WIDTH/62.
        p.sub(x,.603,14.818,45.).box('OldBrick',0,0,0,.284,.294,.174,c=.824)
    # Timber soffit and rainwater leaders.
    p.box('CourtOak',0,.932,15.252,WIDTH+1.791,.951,.177,.014,grain=1,c=.775)
    for j in range(43):
        x=(j-21)*.658
        p.box('Cedar',x,.864,15.133,.147,.938,.215,.018,c=.783,grain=2)
    p.box('Bronze',0,1.467,15.282,WIDTH+1.719,.117,.151,.018,c=.791)
    for sign in (-1,1):
        p.rod('Bronze',(sign*12.949,1.433,15.334),(sign*12.949,2.081,15.24),.109,n=12)
        p.drum('Iron',sign*12.949,2.078,15.144,.093,.019,n=11)
    if index in (1,3):
        balcony(p.sub(y=.555),11.87,1.751,True)
        for j in (-1,1):
            hanging(p,j*4.491,2.486,10.621,1.128,1.714,3,folds=5,seed=4*index+j)

def loggia(p,side):
    """A timber-floored side gallery bearing on the square piers."""
    a=p.sub(a=90*side)
    a.box('CourtOak',0,9.488,8.949,25.604,6.794,.473,.021,grain=1,c=.867)
    for i in range(18):
        a.box('Cedar',0,6.237+i*.383,9.414,25.504,.368,.158,.008,c=.682+.048*(i%5),grain=1)
    # Main girder catches both square piers.
    a.box('CourtOak',0,6.38,8.608,26.872,.651,.676,.019,c=.839,grain=1)
    for j in range(23):
        x=(j-11)*1.13
        a.box('Cedar',x,9.398,8.717,.239,7.024,.299,.015,c=.813,grain=2)
        a.box('Giallo',x,5.906,8.744,.237,.093,.224,.011)
    handrail(a.sub(y=6.162),25.246,STOREY,14,'MarbleCut')
    for i in range(7):
        x=(i-3)*4.252
        b=a.sub(x,6.458,STOREY)
        b.box('Chalk',0,0,-.043,.572,.63,.334,.021)
        b.box('CourtOak',0,0,.272,.327,.388,4.672,.019,grain=3)
        for h in (.313,4.453):
            b.box('Bronze',0,0,h,.364,.461,.137,.015)
        b.box('Cedar',0,0,4.62,.749,.683,.261,.027,grain=1)
        for s in (-1,1):
            if i+s<0 or i+s>6:continue
            b.beam('CourtOak',(0,0,3.818),(s*1.174,0,4.803),.213,.262,c=.896)
    a.box('CourtOak',0,6.458,14.367,25.877,.732,.622,.019,grain=1)
    for j in (-1,1):
        # Narrow, pillar-width brocades rather than wall-sized hangings.
        hanging(a.sub(a=180),j*6.379,-5.945,9.462,1.221,2.565,2,folds=7,seed=side*3+j)
    hang(a,0,9.987,8.971,4.986,'Boughs',1.63,1.245)

def roof(p):
    """Nine carved beams. The central chandeliers hang from their ties."""
    hipped_roof(p.sub(a=90.),WIDTH,WIDTH,EAVE+.098,.986,.244,.081,'HallPans',2)
    p.box('Cedar',0,0,15.021,27.267,27.267,.359,.03,c=.763,grain=1)
    for i in range(9):
        y=3.186*(i-4)
        a=p.sub(y=y)
        a.box('CourtOak',0,0,14.42,26.751,.403,.719,.029,c=.85,grain=1)
        a.box('Cedar',0,0,14.354,26.477,.516,.161,.017,c=.859,grain=1)
        a.box('Gilt',0,0,14.347,26.309,.048,.031,c=.752)
        for j in range(9):
            x=3.186*(j-4)
            if i<8:a.box('CourtOak',x,1.593,14.54,.313,2.918,.564,.021,c=.83,grain=2)
            if i==8 or j==8:continue
            u=a.sub(x+1.593,1.593)
            u.box('Cedar',0,0,14.851,2.933,2.849,.221,.03,c=.717,grain=1)
            for k in range(4):
                v=u.sub(a=k*90.)
                v.box('Giallo',0,1.229,14.819,2.539,.121,.117,.011,c=.791)
                v.box('CourtOak',0,1.113,14.762,2.272,.104,.201,.015,grain=1)
            if abs(x+1.593)<6.5:
                u.sub(a=45).box('Gilt',0,0,14.811,1.38,1.38,.106,.016,c=.745)
                u.sub(a=45).box('Cedar',0,0,14.771,1.245,1.245,.103,.017,c=.784)
                u.drum('Gilt',0,0,14.727,.31,.072,n=16)
                u.drum('Porphyry',0,0,14.681,.211,.055,n=12)
                u.drum('Gilt',0,0,14.594,.091,.116,n=10,top=.132)
    for side in (1,3):
        loggia(p,side)
    hang(p,0.,0.,14.462,6.187,'Boughs',3.,2.54)
    for j in (-1,1):
        hang(p,0.,j*9.558,14.391,5.715,'Flask',1.967,1.372)
    p.mesh.flush()
