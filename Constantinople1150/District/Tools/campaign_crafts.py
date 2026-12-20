"""Portable First Hill street furniture. Original designs for the campaign.

Local +Y is the public face. Keep these fully independent of the church
material inventory. Each group is instanced on a stone pad at street grade.
"""
from math import sin,cos,pi
from mason import Frame
from stonework import Piece
from quarters_yards import pannier,jar


def dye_baths(p):
    wood='WardManganaTimber'
    for j,(x,h,finish) in enumerate(((-1.06,.73,'Indigo'),(.0,.94,'DyerRed'),(1.1,.67,'Indigo'))):
        a=p.sub(x,.057*(-1)**j)
        a.lathe(wood,0,0,0,[(-.04,.388),(.423,.466),(h,.436),(h,.391),(h-.167,.4)],20,.769,caps=False)
        for z,r in ((.112,.422),(.411,.474),(h-.076,.453)):
            a.drum('DullIron',0,0,z,r,.046,n=20,c=.717)
        for k in range(18):
            u,v=cos(k*pi/9),sin(k*pi/9)
            a.rod('OldDoor',(.39*u,.39*v,.024),(.461*u,.461*v,.431),.007,n=4)
            a.rod('OldDoor',(.461*u,.461*v,.431),(.436*u,.436*v,h),.007,n=4)
        a.drum(finish,0,0,h-.113,.399,.023,20,.71)
        a.rod('Wood',(-.2,0,h-.144),(.361,0,h+.57),.023,n=7)
        # A damp strip over the near rim. Folds relax below the edge.
        def hem(k,index):
            u=k/12.
            y,z=((.178,h-.093),(.408,h+.034),(.493,h-.029),(.502,h-.448))[index]
            return -.226+.435*u,y+.027*sin(17*u+j),z+.031*cos(15*u+j)+.017*sin(u*3+index)
        for k in range(12):
            for i in range(3):
                a.face(finish,[hem(k,i),hem(k,i+1),hem(k+1,i+1),hem(k+1,i)],.92)
    for s in (-1,1):
        p.box(wood,1.72*s,-.411,-.225,.113,.141,3.25,c=.76)
        p.beam(wood,(1.72*s,-.413,2.17),(1.72*s,.331,2.731),.065)
        p.beam(wood,(1.72*s,-.607,2.99),(1.72*s,.687,2.68),.072)
    p.rod(wood,(-1.79,-.406,2.78),(1.79,-.406,2.78),.066)
    for j in range(6):
        def edge(k,y):
            x=(j+k)*.584-1.752
            return x,y,2.845-.228*y-.089*cos(.922*x)
        a,b,c,d=edge(0,-.51),edge(1,-.51),edge(1,.693),edge(0,.693)
        col=(208,193,150,255) if j%2==0 else (114,142,154,255)
        p.face('WardManganaCloth',[a,b,c,d],col)
        p.face('WardManganaCloth',[d,c,b,a],col)
        p.face('WardManganaCloth',[d,c,(*c[:2],c[2]-.21),(*d[:2],d[2]-.21)],col)


def freight(p):
    wood='WardMarmaraTimber'
    for j in range(7):
        p.slab(wood,(j-3)*.426,0.,.217,.418,1.251,.118,.008,c=.676+.039*(j%5))
    for s in (-1.,1.):
        p.box('OldDoor',0.,.383*s,-.14,3.05,.17,.264,c=.714)
    for j,x in enumerate((-1.164,-.502,.23)):
        h=.497+.138*(j%2)
        for n in range((1,2,1)[j]):
            a=p.sub(x,-.087,h*n+.216,a=(n-j)*6.2)
            a.box('WardMarmaraCloth',0,0,0.,.658,.913,h,.096,c=.796)
            for v in (-.217,.217):
                a.box('Rope',v,0.,-.007,.028,.936,h+.017,.004,c=.751)
            for v in (-.298,0.,.298):
                a.box('Rope',0.,v,-.006,.676,.036,h+.012,.004,c=.722)
    q=p.sub(1.027,.013,.212)
    q.lathe(wood,0,0,0.,[(0.,.33),(.559,.393),(1.102,.327),(1.108,.271)],15,.741)
    for z,r in ((.06,.344),(.317,.373),(.811,.379),(1.012,.349)):
        q.drum('Iron',0,0,z,r,.041,n=15,c=.612)
    for i in range(5):
        q.ring('Rope',0.,0.,1.137+.041*i,.227+.015*cos(4*i),.026,19,5,c=.882)
    p.box(wood,-1.46,-.554,-.17,.155,.168,3.551,.009,c=.742)
    p.box(wood,-.647,-.554,3.081,2.15,.171,.16,.01,c=.764)
    p.beam(wood,(-1.46,-.554,2.268),(-.651,-.554,3.153),.126)
    for i in range(4):
        p.ring('Rope',-1.46,-.554,2.855+i*.041,.122,.022,12,5)
    for u in (.138,.244):
        p.rod('Rope',(u,-.554,3.178),(u,-.554,2.128),.019,n=6)
    p.rod('OldDoor',(.192,-.648,2.15),(.192,-.472,2.15),.118,n=10)
    for side in (-1.,1.):
        p.rod('Rope',(.192,-.554,2.11),(.192+.427*side,-.554,1.462),.015,n=5)
    pannier(p.sub(.192,-.554,1.101,k=1.228),False)


def chandler(p):
    wood='WardEastTimber'
    for s in (-1,1):
        for t in (-1,1):
            p.box(wood,s*1.29,t*.329,-.345,.099,.105,1.221,c=.625)
        p.box('Cedar',s*1.29,-.318,.822,.099,.121,1.287,c=.714)
    p.box(wood,0.,0,.782,2.97,.856,.119,.014,c=.72)
    p.box(wood,.0,-.323,1.969,2.87,.111,.104,c=.818)
    # Paired tapers hang by the uncut wick over the bench.
    for j in range(9):
        x=(j-4)*.259
        t=1.364+.105*sin(1.7*j)
        for s in (-1,1):
            u=x+s*.073
            p.lathe('Beeswax',u,-.256,t,[(0.,.037),(.021,.034),(.398,.027),(.421,.015)],8)
            p.rod('Rope',(u,-.256,t+.41),(x,-.252,2.032),.006,n=4)
    for j in range(3):
        for i in range(4-j):
            x,z=-.89+(i+j*.5)*.122,.964+j*.105
            p.rod('WaxIvory',(x,-.093,z),(x,.387,z),.056,n=10)
    jar(p.sub(.93,.151,.932,k=.751),'Amphora')
    p.drum('DullIron',0.,.113,.933,.234,.217,13)
    p.ring('UmberBronze',0.,.113,1.139,.234,.017,13,5)
    p.drum('Beeswax',0.,.113,1.117,.222,.011,13)


def shutters(p,sign,timber='WardEastTimber'):
    for i in range(4):
        p.box(timber,sign*(.078+i*.151),0.,0.,.147,.047,.955,.005,c=.68+i*.042)
    for z in (.168,.778):
        p.box('OldDoor',sign*.299,.03,z,.619,.034,.079,.005,c=.682)
        for x in (.13,.469):
            p.rod('Iron',(sign*x,.038,z+.037),(sign*x,.061,z+.037),.015,n=6)
    p.beam('Cedar',(sign*.091,.035,.246),(sign*.518,.035,.765),.059,.028,c=.747)
    p.drum('Iron',0.,0.,-.034,.031,1.021,n=8)


def make():
    for name,fn,args in (('Baths',dye_baths,()),('Freight',freight,()),('Chandler',chandler,()),
                         ('ShutterL',shutters,(1.,)),('ShutterR',shutters,(-1.,))):
        p=Frame(Piece('FH_'+name,df=False))
        fn(p,*args)
        p.mesh.save(False)
