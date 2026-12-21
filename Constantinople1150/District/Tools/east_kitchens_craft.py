"""Shared joinery, arcade, work surfaces, equipment and shutters for the food yards."""

from house import hipped_roof
from monastery_front_work import bowl, vessel


def both(p,q,m,x,y,z,w,d,h,c=.876,b=.013):
    p.box(m,x,y,z,w,d,h,b,c=c,offset=True)
    q.box('Collision',x,y,z,w,d,h)


def wall(p,q,w,h,mat,lights=0):
    """Window reveals are cut through the masonry. Narrow timber staves
    and a high sill prevent a player entering the window."""
    run=w/(lights+1)
    apertures=[(-w*.5+(j+1)*run,.986) for j in range(lights)]
    left=-w*.5
    for u,width in apertures:
        edge=u-width*.5
        p.box(mat,(edge+left)*.5,0.,-.042,edge-left,.414,h+.042,c=.889,offset=True)
        p.box(mat,u,0.,-.042,width,.414,1.571,c=.889,offset=True)
        p.box(mat,u,0.,2.843,width,.414,h-2.843,c=.889,offset=True)
        p.slab('PalatineBlock',u,0.,1.542,width+.253,.646,.113,.016,c=.76)
        p.box('Cedar',u,0.,2.794,width+.276,.559,.141,.013,c=.718,grain=1)
        for side in (-1,1):
            p.box('Cedar',u+side*.474,0.,1.541,.062,.448,1.273,.007,c=.773,grain=3)
        for k in (-1,0,1):
            p.rod('Iron',(u+.21*k,.022,1.529),(u+.21*k,.022,2.829),.018,n=6)
        p.box('Wood',u,.046,2.004,.934,.043,.059,.007,c=.614,grain=1)
        # Recess the shutters at different angles, well clear of the floor.
        for s in (-1,1):
            t=p.sub(u+s*.517,.261,1.581,s*(-154.+p.rng.uniform(-12.,18.)))
            for j in range(4):
                t.box('WardEastTimber',-s*(.057+.113*j),0.,0.,.109,.054,1.148,.004,
                      c=p.rng.uniform(.65,.924),grain=3)
            for z in (.126,.954):
                t.box('Iron',-s*.196,.031,z,.387,.016,.046,c=.77)
        left=u+width*.5
    p.box(mat,(w*.5+left)*.5,0.,-.042,w*.5-left,.414,h+.042,c=.92,offset=True)
    for z,h0,m in ((.014,.414,'Rubble'),(.408,.126,'PalatineBlock'),(h-.269,.178,'OldBrick')):
        p.box(m,0.,0.,z,w+.011,.469,h0,.011,c=.78,offset=True)
    q.box('Collision',0.,0.,-.031,w,.416,h+.031)


def shell(p,q,w,d,h,plaster='WardEastPlaster',windows=2,back=0):
    """A U around an accessible room. +Y is the public face."""
    for s in (-1,1):
        side=(s*w*.5,.0,.0,-90.*s)
        wall(p.sub(*side),q.sub(*side),d+.41,h,plaster,windows)
        p.box('PalatineBond',side[0],d*.5,.005,.664,.671,h-.037,.018,c=.767)
        q.box('Collision',side[0],d*.5,.0,.66,.65,h)
    wall(p.sub(y=-d*.5,a=180.),q.sub(y=-d*.5,a=180.),w-.411,h,plaster,back)


def cap(p,q,w,d,h,tiles='WeatheredPans',pitch=.356,over=.559):
    hipped_roof(p,w+.337,d+.277,h,over=over,pitch=pitch,tiles=tiles,detail=1,proxy=q)
    for y in (-d*.5,d*.5):
        p.box('Cedar',0.,y,h-.234,w+.716,.503,.249,.016,c=.817,grain=1)
    n=max(3,round(w/2.933))
    for j in range(n):
        x=(j+.5-n*.5)*w/n
        p.box('Wood',x,.0,h-.227,.153,d+.734,.205,.009,c=.71,grain=2)


def arcade(p,q,w,n,h,head,rise,mat='PalatineBond',outer='ArchBrick',both_faces=False):
    span=w/n
    radius=span*.5-.341
    assert h>head+rise+.344
    for j in range(n+1):
        x=(j-n*.5)*span
        both(p,q,mat,x,0.,-.021,.689,.686,head+.042,c=.876)
        for z,size,thick,stone in ((-.028,.884,.329,'PalatineBlock'),(.295,.783,.118,'PaleBrick'),
                                  (head-.216,.858,.222,'PalatineVein')):
            p.box(stone,x,0.,z,size,size,thick,.018,c=.81)
        if j==n:continue
        u=x+span*.5
        p.spandrel(mat,u,0.,head,radius,.617,h+.025,n=22,rise=rise)
        q.spandrel('Collision',u,0.,head,radius,.612,h,n=16,rise=rise)
        for s in ((1,-1) if both_faces else (1,)):
            p.voussoirs(outer,u,.324*s,head,radius,.167,.255,17,
                        'PalatineBlock',4,c=.915,rise=rise)
            p.arch('PaleBrick',u,.332*s,head,radius+.274,.173,.078,
                   c=.768,n=25,rise=rise+.274)
    p.box('PalatineBlock',0.,0.,h-.149,w+.785,.776,.133,.016,c=.853)


def tiles(p,w,d,m='HearthFlag'):
    nx,ny=round(w/1.42),round(d/1.511)
    for i in range(nx):
        for j in range(ny):
            x=(i+.5-nx*.5)*w/nx
            y=(j+.5-ny*.5)*d/ny
            p.slab(m,x,y,.009,w/nx-.012,d/ny-.012,.039,.005,c=p.rng.uniform(.677,.961),
                   offset=True,chip=.687)


def vinegar(p,scale=1.):
    t=p.sub(k=scale)
    t.lathe('Amphora',0.,0.,0.,[(0.,.173),(.061,.184),(.436,.307),(.643,.331),
            (.76,.288),(.812,.156),(.912,.108),(.954,.129),(.981,.126),
            (.981,.091),(.872,.107),(.773,.141)],19,c=.951,warp=.004)
    for z,r in ((.486,.318),(.546,.325),(.609,.333)):
        t.ring('CreamSlip',0.,0.,z,r,.008,18,4,c=.936)
    t.drum('Wood',0.,0.,.929,.103,.056,9,c=.551)
    for s in (-1,1):
        t.rod('Rope',(.126*s,0.,.917),(.278*s,0.,.931),.021,n=6)
        t.rod('Amphora',(.274*s,0.,.931),(.319*s,0.,.636),.022,n=6)


def cask(p,q,x,y,k=1.,opened=False):
    f=p.sub(x,y,.003,k=k)
    for i in range(18):
        f.lathe('Cedar',0.,0.,0.,[(0.,.363),(.111,.369),(.463,.424),(.664,.424),
                (1.045,.369),(1.132,.368),(1.132,.334),(.866,.324)],
                2,c=f.rng.uniform(.562,.832),a=20.*i,span=19.6,caps=False)
    for z,r in ((.083,.374),(.263,.407),(.897,.402),(1.053,.375)):
        f.lathe('Iron',0.,0.,z,[(0.,r-.022),(0.,r),(.052,r),(.052,r-.021)],22,c=.714,caps=False)
    f.drum('GeorgeWine' if opened else 'Wood',0.,0.,1.074,.349,.021,n=20,c=.652)
    q.drum('Collision',x,y,-.012,.419*k,1.136*k,n=12)


def trestle(p,q,x,y,a,span):
    t=p.sub(x,y,.01,a)
    b=q.sub(x,y,.01,a)
    for s in (-1,1):
        for j in (-1,1):
            t.box('Cedar',s*(span*.5-.219),j*.387,-.018,.126,.14,.874,.009,c=.792,grain=3)
        t.box('Wood',0.,s*.382,.595,span-.218,.131,.163,.014,c=.698,grain=1)
    for j in range(5):
        t.slab('WardEastTimber',0.,(j-2)*.221,.841,span,.218,.087,.007,c=.756+.04*j,grain=1)
    b.box('Collision',0.,0.,-.018,span-.022,1.086,.866)
    return t.sub(z=.837)


def table(p,q,x,y,a,kind,span=3.84):
    t=trestle(p,q,x,y,a,span)
    if kind=='bread':
        for j in range(9):
            t.instance('BreadBatch'+str(j%4),(j%3-1)*.444-.61,(j//3-1)*.337,.002,57.*j,.991,limit=35.)
        t.instance('ReedGrain',span*.267,.066,.003,38.,1.107,limit=32.)
    elif kind=='wine':
        t.instance('ReedGrapes',-.793,.103,.002,87.,1.193,limit=32.)
        for k in range(3):
            vessel(t.sub(.51+.363*k,.222,0.,71.*k,1.064),'CreamSlip')
            bowl(t.sub(.42+.366*k,-.223,.012),'SmokeDip')
    elif kind=='supper':
        for k in range(4):
            u=(k-1.5)*.659
            bowl(t.sub(u,.259,.001,k=1.241))
            t.instance('Ware_Cup',u,-.283,.002,24.*k,1.491,limit=38.)
        t.instance('BreadBatch0',-.41,.031,.001,38.,.921,limit=34.)
        vessel(t.sub(1.424,.053,.0,170.,1.21),'HoneyDip')
    elif kind=='herbs':
        t.instance('ReedGreen',.771,.148,.002,23.,1.283,limit=33.)
        t.instance('Ware_Mortar',-.391,.018,.002,23.,1.886,limit=33.)
        t.instance('Ware_Pestle',-.418,.013,.238,-26.,1.525,limit=33.)
        vessel(t.sub(-1.066,.226,.003,k=1.412),'CreamSlip',2)
        for j in range(3):
            bowl(t.sub(.294+j*.377,-.279,.0,k=1.19),'HoneyDip')
    elif kind=='weigh':
        t.instance('Ware_Balance',0.,.0,.002,8.,1.506,limit=48.)
        t.instance('ReedFruit',1.,.051,.002,49.,1.11,limit=41.)
        for j in range(4):
            v=t.sub(-.57-.159*j,.061,.0,k=1.+.247*j)
            v.instance('Ware_Weight_Bronze',limit=34.)
    else:raise ValueError(kind)


def bench(p,q,x,y,a):
    p.instance('Ware_Bench',x,y,.01,a,1.236,limit=61.)
    q.sub(x,y,0.,a).box('Collision',0.,0.,0.,1.876,.381,.591)


def backed(p,q,x,y,w,kind='flour'):
    """An open rack with loads on two shelves."""
    t=p.sub(x,y,.007)
    for u in (-1,1):
        t.box('Wood',u*(w*.5-.064),0.,-.012,.124,.624,2.31,.011,c=.708,grain=3)
    for z in (.267,1.294,2.31):
        t.slab('Cedar',0.,0.,z,w+.024,.741,.093,.009,c=.767,grain=1)
    n=max(2,int((w-.247)/.666))
    for i in range(n):
        x0=(i+.5-n*.5)*(w-.273)/n
        if kind=='flour':
            t.instance('FlourStore'+str(i%4),x0,.0,.267,i*61.,.878,limit=42.)
        else:
            vinegar(t.sub(x0,.0,.267,a=27.*i),.912)
        if i%2:
            t.instance('Jar',x0,-.069,1.293,11.*i,1.167,limit=36.)
        else:
            vessel(t.sub(x0,.077,1.292,57.*i,1.641),'SmokeDip' if kind=='flour' else 'CreamSlip',2)
    q.box('Collision',x,y,.0,w,.711,2.316)
