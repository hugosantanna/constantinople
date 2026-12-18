"""Imperial precincts on the sloping terraces east of the racecourse,
at the Propontis and at Blachernai. Conjectural plans, not surveyed footprints.
The domestic floors, lodges and court furniture share a construction kit.
"""
from imperial import *
from shapely.ops import unary_union
BLOOD=0x81333a
OLIVE=0x747742
VELVET=0xb54d36
PINK=0xca9269
PARCHMENT=0xe7ca98
MAROON=0x7b3a31
HONEY=0xc59762
PEARL=0xe7d8c0
PALE=0xc8b694
def terrace(p,w,d,faces=(180,),color=0xd5c2a5,surf='pave',coping=True):
    bottom=min([p.h(x,z) for x in (-w*.5,0,w*.5) for z in (-d*.5,0,d*.5)]+[-.64])-1.12
    p.box(0,bottom,0,w,-bottom-.39,d,0xc29974,'band')
    p.box(0,-.39,0,w+.33,.39,d+.33,color,surf)
    # Retaining walls are thick buttressed stretches of brick with vault heads.
    for a in faces:
        q=p.sub(0,0,0,a)
        l,b=(w,d) if a%180==0 else (d,w)
        n=round(l/7.26)
        for j in range(n):
            x=((j+.5)/n-.5)*l
            delta=-q.h(x,b*.5)
            if delta<2:continue
            height=max(3.8,min(delta+1.,8))
            q.put(arch(.36,8),x,-height,b*.5,l*.72/n,height-1.03,.18,0x76503d,'rubble',lod=1)
            q.put(frame(.155,8),x,-1.12-(height-1.03)*.36,b*.5+.09,l*.85/n,(height-1.03)*.36+.42,.31,0xce9971,'brick',lod=1)
            q.box(x-l*.46/n,-delta-.54,b*.5+.1,.78,delta+.1,.9,0xb88463,'ashlar',lod=1)
        q.box(0,-.75,b*.5,l+.22,.27,.79,CHALK,'slab',lod=1)
        if coping:
            q.box(0,-.04,b*.5-.42,l,.92,.66,PALE,'ashlar',lod=1)
            q.box(0,.85,b*.5-.42,l+.16,.12,.85,CHALK,'slab',lod=2)
    return p
def steps(p,width,rise,depth=None):
    n=math.ceil(rise/.195)
    depth=depth or n*.32
    p.put(SLOPE,0,-rise,depth/2,depth,rise,width,PALE,'marble',90,1)
    for i in range(n):
        p.box(0,-rise,(i+.5)*depth/n,width,(n-i)*rise/n,depth/n+.01,STONE,'marble',lod=2)
    for k in [-1,1]:
        p.put(tilt(-round(rise*.66,1)),k*width*.5,-.46,depth*.5,depth,1.51,.71,PALE,'ashlar',90,1)
def banner(p,x,y,z,width,height,c=BLOOD):
    p.box(x,y,z,width,height,.12,c,'cloth',lod=1)
    p.box(x,y+height,z,width+.58,.087,.21,GOLD,'bronze',lod=2)
    for s in (-1,1):
        p.box(x+width*.44*s,y+.04,z+.077,.058,height,.038,0xd9a95e,'gilt',lod=2)
        p.box(x,y+height*(.07 if s<0 else .94),z+.086,width,.078,.035,GOLD,'gilt',lod=2)
    p.box(x,y+height*.38,z+.087,width*.14,width,.036,GOLD,'gilt',lod=2)
    p.box(x,y+height*.38+width*.47,z+.085,width*.77,width*.12,.05,GOLD,'gilt',lod=2)
def palace_hall(p,w,d,h,c=PINK,cover=ROOF,loggia=False,back=True,formal=False):
    """Tall upper reception rooms, storage below. Local front faces +z."""
    p.box(0,-1.1,0,w,h+1.1,d,c,'band')
    p.box(0,-1.3,0,w+.25,2.42,d+.25,PALE,'ashlar',lod=1)
    p.box(0,h*.413,0,w+.39,.41,d+.39,STONE,'slab',lod=1)
    mould(p,0,h-.39,0,w,d)
    p.houseRoof(0,h+.09,0,w+1.44,.73+d*.218,d+1.63,cover,surf='lead' if cover==LEAD else 'clay',style=.33)
    # Ridge and capped gables beneath the tiles.
    p.box(0,h+.74+d*.218,0,w*.68,.23,.23,tint(cover,.83),'lead' if cover==LEAD else 'clay',lod=1)
    for a in [0,90,180,270]:
        if a==180 and not back:continue
        q=p.sub(0,0,0,a)
        l,b=(w,d) if a%180==0 else (d,w)
        n=max(2,round(l/4.34));bay=l/n
        if a==0 and loggia:
            rail=h*.442;spring=h*.946
            q.box(0,rail-.47,b*.5+1.87,l+.4,.5,4.47,STONE,'marble')
            for j in range(n+1):
                x=(j/n-.5)*l
                base_column(q,x,rail,b*.5+3.61,.234,spring-rail,1,0x866153,'porphyry',2)
                q.box(x,-.56,b*.5+3.61,.94,rail+.55,.96,WARM,'band',lod=1)
                if j<n:
                    q.put(spandrel(8),x+bay/2,rail-2.32,b*.5+3.61,bay+.02,2.02,.85,0xcd916e,'brick',lod=1)
                    q.box(x+bay*.5,rail,b*.5+3.61,bay,.77,.25,STONE,'marble',lod=1)
                    for k in range(9):
                        q.box(x+bay*(k+1)/10,rail+.66,b*.5+3.61,.064,.336,.15,GOLD,'bronze',lod=2)
            q.box(0,rail+.96,b*.5+3.61,l,.13,.34,HONEY,'bronze',lod=1)
            q.box(0,spring-.13,b*.5+3.31,l+.69,.47,1.66,STONE,'marble',lod=1)
            q.put(SLOPE,0,spring+.26,b*.5+1.98,5.2,h-spring+.78,l+1.04,cover,'lead' if cover==LEAD else 'clay',90)
            if formal:
                for j in range(1,n,2):banner(q,(j/n-.5)*l,rail-1.57,b*.5+4.16,1.12,2.56)
        for j in range(n):
            x=(j+.5)*bay-l/2
            # Cluster the upper lights in twos, keep circulation below the balcony.
            if formal and (a in (0,180)):
                for s in (-1,1):
                    window(q,x+s*.59,h*.516,b*.5+.01,1.,h*.301,0,1,trim=STONE,grille=False)
                q.put(frame(.15,8),x,h*.764,b*.5+.16,3.09,h*.148,.185,0xd9c8a8,'marble',lod=2)
            else:
                window(q,x,h*.515,b*.5+.025,1.59,h*.30,0,1,trim=CHALK,grille=False)
            if j==n//2 and a in (0,180):
                q.put(arch(.23),x,0,b*.5+.05,2.36,h*.384,.18,0x63422f,'oak',lod=1)
                q.box(x,0,b*.5+.14,.11,h*.38,.17,0x926042,'oak',lod=2)
            else:
                window(q,x,1.72,b*.5+.025,1.19,h*.196,0,2,trim=WARM,grille=False)
def flowerbed(p,x,z,w,d,shade=OLIVE):
    p.box(x,-.04,z,w,.26,d,0xbaa489,'rubble',lod=1)
    p.box(x,.19,z,w-.48,.18,d-.48,shade,'earth')
    if min(w,d)<4:return
    for u in range(max(1,round(w/5))):
        for v in range(max(1,round(d/5))):
            r=span(.69,1.27)
            p.put(blob(3),x+w*((u+.5)/round(w/5)-.5),.23,z+d*((v+.5)/round(d/5)-.5),r*3.25,r*1.3,r*3.25,tint(shade,span(.7,1.25)),'leaf',span(0,360),2)
def garden(p,w,d,fountain_size=1.03):
    p.box(0,0,0,w,.07,d,0xbaa67a,'earth')
    for sx in (-1,1):
        for sz in (-1,1):
            x=sx*(w*.25+.8);z=sz*(d*.25+.8)
            flowerbed(p,x,z,w*.44-2,d*.44-2,choose((0x697b45,0x7f8837,0x758146,0x88894a)))
            for t in [-1,1]:
                tree(p,x+w*.092*t,z,span(1.14,2.2),choose((0,1,2,1)),.32)
    fountain(p.sub(0,.08,0),0,0,fountain_size)
def domehall(p,r=11,octagon=True):
    """Hypothetical throne chamber. A ring of eight lower bays carries a raised drum."""
    b=p.sub(0,0,0,0,r/11)
    b.drum(0,-2,0,25.48,12.37,0xcf9b74,'band',8,a=22.5)
    b.drum(0,10.31,0,26.22,.35,IVORY,'marble',8,a=22.5)
    b.put(turn(8,.63),0,10.64,0,26.49,3.66,26.49,0xa7563e,'clay',22.5)
    for k in range(8):
        q=b.sub(0,0,0,k*45)
        if k%2==0:
            q.drum(0,-1,10.55,7.72,9.57,PINK,'brick',10)
            q.drum(0,8.52,10.55,8.08,.29,STONE,'marble',10)
            q.put(dome(12,5),0,8.74,10.55,8.29,3.35,8.29,LEAD,'lead')
            for j in (-42,0,42):
                window(q.sub(0,0,10.55,j),0,2.44,3.84,1.54,4.34,grille=False)
        else:
            for j in (-2.4,0,2.4):window(q,j,2.13,11.81,1.48,5.72)
    cupola(b,0,13.59,0,17.75,5.23,7.07,16,PINK,LEAD)
def precinct_wall(p,points,height=4.61,defensive=False):
    for x,z,a,l in walkline(points,11.):
        q=p.sub(x,p.h(x,z),z,a)
        q.box(0,-1.93,0,l+.24,height+1.93,1.41,0xbd8f6e,'band')
        q.box(0,height-.05,0,l+.31,.29,1.61,CHALK,'ashlar',lod=1)
        q.box(-l*.5,-1.08,0,1.15,height+1.55,2.35,0xc09d7c,'ashlar',lod=1)
        if defensive:
            for j in range(max(1,round(l/2))):
                q.box(-l*.5+(j+.5)*l/max(1,round(l/2)),height+.14,0,1.03,1.14,1.22,PALE,'ashlar',lod=1)
def parade_gate(p,w,h):
    q=p.sub(0,0,0,0,w/24)
    q.put(archbay(.292,.46,16),0,-.3,0,24,h+.3,14,0xb88964,'band')
    q.box(0,h-.45,0,24.91,.66,14.76,CHALK,'ashlar')
    q.houseRoof(0,h+.16,0,25.72,3.14,15.31,LEAD,surf='lead')
    q.drum(0,h+1.24,0,13.76,3.16,0xcb9272,'brick',16)
    q.put(dome(20,7),0,h+4.32,0,14.23,5.14,14.23,0xa6713e,'bronze')
    radial_ribs(q.sub(0,h+4.32,0),7.13,5.14,16,360,GOLD,1,.09)
    cross(q,0,h+9.38,0,2.66)
    for a in (0,180):
        t=q.sub(0,0,0,a)
        t.put(frame(.145),0,h*.45,7.19,11.7,h*.46,.62,IVORY,'marble',lod=1)
        for s in (-1,1):
            base_column(t,s*6.35,0,7.28,.64,h*.76,1,0x8a5450,'porphyry',2)
            banner(t,s*9.68,h*.32,7.14,2.47,6.24)
        t.box(0,h*.78,7.68,14.1,.44,1.41,CHALK,'ashlar',lod=1)
