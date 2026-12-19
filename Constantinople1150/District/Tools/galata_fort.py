"""Kastellion. Surviving undercroft and a conjectural upper enclosure.
The brick and single course stone bands of the first 3.5 m are based on
the evidence published by Sağlam (2024). See Docs/Galata.md for limits.
"""
from mason import *
from house import hipped_roof
from tidewear import Exposed
from ships import pennant
from galata_site import FORT,BEARING,SEA,WIDTH,DEPTH,LIP

FAIRLEAD=-9.55
SILL=LIP+3.5

def walls(p,w=WIDTH,d=DEPTH):
    for j in range(4):
        span,depth=(w,d) if j%2==0 else (d,w)
        yield p.sub(a=j*90).sub(y=.5*depth),span,j

def ashlar(p,span,z,h,m='Limestone',depth=.237,tint=.852):
    # A single bed of rectangular blocks, breaking joints between lifts.
    rng=p.rng
    x=-.5*span
    while x<span*.5-.011:
        w=min(rng.uniform(.823,1.782),span*.5-x)
        if span*.5-x-w<.511:w=span*.5-x
        p.box(m,x+w*.5,-.5*depth+.073+rng.uniform(0,.03),z,w-.009,
              depth,h,.01,c=tint*rng.uniform(.828,1.081),chip=.711)
        x+=w

def vault(p,width,depth,centre,spring,r,h,material='OldBrick'):
    # Split the elevation for a barrel reveal. The interior wall at the
    # end of the passage is left in shade, including in the morning view.
    for s in (-1,1):
        a=centre+r*s
        b=width*.5*s
        p.box(material,(a+b)/2,-.5*depth,0,abs(b-a),depth,h,c=.813)
    p.spandrel(material,centre,-.5*depth,spring,r,depth,h,n=20,c=.793)
    p.voussoirs('ArchBrick',centre,.033,spring,r,.314,.348,n=21,c=.938)
    p.arch('Limestone',centre,.041,spring,r+.343,.189,.083,n=30,c=.786)
    for s in (-1,1):
        for i in range(6):
            p.box('Limestone',centre+s*(r+.193),.014,i*spring/6.,.386,.292,
                  spring/6.-.012,.019,c=p.rng.uniform(.692,.906))
    p.box('Char',centre,-depth-.039,.01,2*r+.15,.11,spring+r+.121,c=.41)

def base(p):
    # The lower brick banding is documented on one side. Carrying the
    # pattern round the other faces is an extrapolation.
    p.box('Rubble',0,0,-3.6,WIDTH-.05,DEPTH-.05,LIP+3.631,c=.617)
    p.box('OldBrick',0,-1.99,LIP,WIDTH,DEPTH-3.98,3.501,c=.817)
    for f,span,j in walls(p):
        if j==0:vault(f.sub(z=LIP),span,4.,FAIRLEAD,1.739,1.183,3.5)
        ashlar(f,span,-.073,.471,'Bedrock',.55,.664)
        ashlar(f,span,.421,.376,'Limestone',.55,.643)
        ashlar(f,span,.812,LIP-.807,'Bedrock',.61,.788)
        # WallPlateD has 44 brick courses over 4.52 m. Leave eleven
        # courses between each pair of single dressed-stone bands.
        pitch=.342+11.*4.52/44.
        for z in (.163,.163+pitch,.163+2.*pitch):
            if j:
                ashlar(f,span,LIP+z,.342,'Limestone')
            else:
                for lo,hi in ((-20.,FAIRLEAD-1.636),(FAIRLEAD+1.636,20.)):
                    ashlar(f.sub(x=(lo+hi)/2),hi-lo,LIP+z,.342,'Limestone')
        if j==3:
            # Reused column shafts in the fill under the southeast end
            # of the northeast wall. Only a little shows at water level.
            for a in (-20.3,-11.57,-6.87):
                for i in range(4):
                    x=a+.619*i+f.rng.uniform(-.042,.042)
                    f.rod('MarbleCut',(x,-1.391,.018),(x,.216,.018),
                          f.rng.uniform(.237,.304),c=.647,n=12)
        # Slight batter at the north corner, where walls meet in fig. 1.
        if j in (2,3):
            s=-1 if j==2 else 1
            b=f.sub(x=s*(span*.5-1.51))
            b.profile('Rubble',[(-1.509,-.39),(1.509,-.39),
                       (1.509,3.707),(-1.509,3.707)],.025,.216,c=.714)
            for i in range(10):
                d=.44-.027*i
                b.box('Bedrock',0,.023,i*.379,3.19-i*.063,d,.37,c=.742)
        p.mesh.flush()
    p.slab('Rubble',0,0,SILL+.175,WIDTH+.311,DEPTH+.311,.226,.048,c=.779)

def slit(f,x,z,w=.203,h=1.075):
    f.box('Char',x,.023,z,w,.092,h,c=.281)
    f.box('Bedrock',x,.021,z+h,w+.429,.179,.147,c=.641)
    f.box('Limestone',x,.044,z-.123,w+.49,.201,.143,c=.757)
    for s in (-1,1):
        f.box('Limestone',x+s*(w*.5+.088),.015,z,.153,.136,h,c=.686)

def crenels(f,w,z,n=None):
    n=n or max(2,round(w/2.474))
    step=w/n
    f.box('Limestone',0,-.522,z-.249,w+.044,1.341,.275,.024,c=.731)
    for i in range(n):
        x=(i+.5)*step-w*.5
        d=step*.622
        f.box('Rubble',x,-.5,z,d,1.084,1.244,.036,c=f.rng.uniform(.749,.941))
        f.box('RedBrick',x,-.5,z+1.213,d+.041,1.175,.161,.017,c=.736)
        f.box('Limestone',x,-.5,z+1.351,d+.104,1.171,.188,.033,c=.797,chip=.817)
        if i%3==1:slit(f,x,z+.244,.121,.684)

def curtain(p):
    p.slab('Dust',0,0,SILL+.192,WIDTH-.512,DEPTH-.59,.097,c=.765)
    for f,span,j in walls(p):
        d=1.94 if j==3 else 2.26
        h=10.78 if j in (0,3) else 11.27
        # The landward entry, on a raised path, opens onto the platform.
        if j==2:
            vault(f.sub(z=SILL+.194),span,d,0.,2.798,1.574,h-SILL-.194,'Rubble')
            f.box('OldDoor',0,-d,SILL+.18,3.226,.194,4.519,c=.653)
            for i in range(18):
                f.box('Bedrock',0,.285+.442*i,LIP-.15,4.382,.534,
                      (18-i)*.208,.021,c=.834)
        else:
            a=span if j==0 else span-4.521
            f.box('Rubble',0,-d*.5,SILL,a,d,h-SILL,c=.812)
        for z in (5.131,8.707,9.911):
            if j==2 and z<9.8:
                for s in (-1,1):f.box('OldBrick',10.998*s,-.137,z,18.036,.43,.394,c=.869)
            else:f.box('OldBrick',0,-.137,z,span+.043,.43,.394,c=.869)
        for i in range(round(span/4.068)):
            x=-span*.5+2.122+i*4.068
            if j==2 and abs(x)<2.667:continue
            slit(f,x,6.457)
        f.slab('PaleBrick',0,-1.464,h-.917,span,3.174,.437,.023,c=.731)
        crenels(f,span,h)
        p.mesh.flush()

def watch(p,w,d,height,roofed):
    z=10.614
    p.box('Rubble',0,0,SILL,w,d,height-SILL,c=.836)
    for f,span,j in walls(p,w,d):
        for h in (z+.983,height-3.749,height-.737):
            f.box('RedBrick',0,-.106,h,span+.034,.311,.38,c=.881)
            f.box('Limestone',0,-.093,h+.376,span+.062,.332,.143,c=.787)
        for i in range(3 if span>10 else 2):
            x=(-1+i)*span*.277 if span>10 else (-.22+i*.44)*span
            # Inset lookout openings with separate brick voussoirs.
            spring=height-1.879
            f.box('Char',x,.031,spring-1.079,1.072,.141,1.08,c=.363)
            f.profile('Char',[(x+.535*cos(k*pi/12),spring+.535*sin(k*pi/12))
                      for k in range(13)],.016,.134,c=.249)
            f.voussoirs('ArchBrick',x,.084,spring,.535,.261,.261,n=11,c=.911)
            for s in (-1,1):
                f.box('Limestone',x+.654*s,.026,spring-1.07,.236,.22,1.129,c=.773)
            f.box('Limestone',x,.019,spring-1.226,1.827,.513,.162,c=.628)
            if height>17:slit(f,x,12.341,.193,1.366)
        if not roofed:crenels(f,span,height)
        for i in range(4):
            q=f.sub(x=span*.5-.364,z=height-.802*i-1.361)
            q.box('Bedrock',-.277*(i%2),.021,0,.757+.548*(i%2),.162,.42,c=.868)
    if roofed:
        hipped_roof(p,w,d,height,.613,.529,.469,'Tiles',1)
    else:
        # Inner sentry cover sits below the crowning parapet line.
        hipped_roof(p.sub(y=-1.176),w-3.259,d-4.52,height-.796,.337,.413,.486,'TileShade',1)
    p.mesh.flush()

def stronghold(p):
    curtain(p)
    # Keep the warehouse access inside the lower rectangle. There is
    # no archaeological basis for castle corners added outside that line.
    watch(p.sub(FAIRLEAD,17.31),12.428,14.961,19.733,False)
    watch(p.sub(14.74,-19.61),9.928,10.27,15.638,True)
    # Plain signal streamer. No later imperial arms or Genoese badges.
    mast=p.sub(-5.051,21.923,19.469,-12.,1.53)
    mast.rod('Wood',(0.,0.,-.139),(0.,0.,3.89),.082,n=9,c=.765,end=.63)
    pennant(mast,(0.,0.,3.741))
    for j in range(3):
        mast.ring('Rope',0,0,.825+.087*j,.089,.053,9,5,c=.689)
    for x,y,w,d in ((12.31,1.684,7.51,24.177),(-9.189,-16.452,15.772,9.871)):
        f=p.sub(x,y)
        f.box('OldBrick',0,0,SILL,w,d,6.012,c=.736)
        if w<d:hipped_roof(f.sub(a=90.),d,w,10.531,.437,.425,.487,'BurntTiles',0)
        else:hipped_roof(f,w,d,10.531,.526,.524,.41,'Tiles',0)

def fort():
    for name,kind,build in (('KastellionFoot',Exposed,base),
                           ('Kastellion',Piece,stronghold)):
        p=Frame(kind(name,df=False))
        build(p)
        p.mesh.save(at=(*FORT,SEA),yaw=BEARING)
    from galata_chain import mooring
    mooring(FAIRLEAD)
