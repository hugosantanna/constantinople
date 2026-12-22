"""Marble, brick and travertine structures for the porticoes, atrium and
the courtyard south of the church. Local arcades run along X. The front is +Y.
"""
from house import *
import numpy as np
def cross_finial(p,x,y,z,h,mat='Gilt',a=0,arms=.61):
    q=p.sub(x,y,z,a=a,k=h)
    q.drum('Bronze',0,0,0,.119,.127,n=10,top=.074)
    q.box(mat,0,0,.082,.081,.072,.889,.006)
    q.box(mat,0,0,.615,arms,.078,.076,.007)
    for s in (-1,1):
        q.box(mat,arms*.49*s,0,.573,.049,.089,.157,.006)
        q.rod('Bronze',(0,.041,.181),(s*.07,.073,.115),.012,n=6)
    q.box(mat,0,0,.967,.151,.088,.049,.006)
    q.rod('Gilt',(0,0,.65),(0,.057,.65),.065,n=16)
def acanthus(p,rad,h,rings=2,n=9,stone='MarbleCut',base=.14):
    # Broad veins and curled stone tips in alternating rows.
    for level in range(rings):
        for i in range(n):
            q=p.sub(0,0,base+h*level*.315,360/n*(i+level*.5))
            u=rad*(.955+.074*level)
            w=rad*.259
            previous=None
            for j in range(8):
                f=j/7.
                r=u+rad*(.13*f+.172*f*f-.18*sin(f*pi))
                z=h*(.397*f+.142*sin(.88*f*pi)+.034*sin(1.29*pi*f))
                halfwidth=w*sqrt(max(.003,sin(f*pi*.96)))*(.76+.21*(j%2))
                if j==7:r+=.027
                row=[(r,-halfwidth,z),(r+.071*rad,0,z+.016*f),(r,halfwidth,z)]
                if previous is not None:
                    for k in range(2):
                        # Vertical ridged leaf, tapering to the top.
                        pts=[previous[k],previous[k+1],row[k+1],row[k]]
                        q.face(stone,pts,c=.94-.11*(k%2))
                previous=row
            if level==rings-1:
                q.round(stone,u+.186*rad,0,h*.434,rad*.09,.083*h,n=8)
def capital(p,r,h,stone='MarbleCut',deep=True):
    q=p.sub(k=r)
    m=h/r
    q.lathe(stone,0,0,0,[(0,1.035),(.077*m,1.162),(.126*m,1.116),(.217*m,1.),(.57*m,1.124),(.737*m,1.363),(.832*m,1.477),(.914*m,1.42)],24,c=.93)
    if deep:
        acanthus(q,1.035,.867*m,2,11,stone,.105*m)
        for a in (0,90,180,270):
            b=q.sub(a=a)
            for s in [-1,1]:
                pts=[]
                for j in range(12):
                    f=j/11;t=f*pi*2.18+.17;rr=.246-f*.192
                    pts.append((s*(.897+cos(t)*rr),1.096,.715*m+sin(t)*rr))
                for A,B in zip(pts,pts[1:]):b.rod(stone,A,B,.056,n=6)
            b.rod(stone,(0,1.22,.559*m),(0,1.377,.559*m),.303,n=16)
            b.box('Giallo',0,1.387,.559*m-.19,.087,.053,.383,.015)
            b.box('Giallo',0,1.38,.559*m+.017,.293,.057,.073)
    for i in range(4):
        q.box(stone,0,0,m*(.797+i*.044),2.49+i*.164,2.49+i*.164,.065*m,.038,c=.98-i*.039)
    q.box(stone,0,0,.967*m,3.19,3.19,.081*m,.04,chip=.73)
def column(key,r,h,mat,capstone='MarbleCut',deep=True,k=0):
    if key in mesh_records:return key
    p=Frame(Piece(key))
    b=max(.12,.64*r)
    sh=h-r*3.03-b
    p.box('MarbleCut',0,0,0,r*3.23,r*3.23,b,.044,c=.98,chip=1.3,offset=True)
    p.lathe(capstone,0,0,b,[(0,1.46*r),(.126*r,1.49*r),(.222*r,1.42*r),(.285*r,1.317*r),(.31*r,1.394*r),(.41*r,1.395*r),(.474*r,1.175*r),(.611*r,1.111*r),(.717*r,1.261*r),(.83*r,1.232*r),(.91*r,1.047*r)],28)
    y0=b+.907*r
    p.lathe(mat,0,0,y0,[(u*sh,r*(1.-.13*u+.035*sin(pi*u))) for u in [0,.142,.32,.54,.74,.91,1.]],56 if key in ('AisleThessaly','AisleJasper','GalleryPlain','GalleryMint','GalleryAisle') else 28,c=.984,phase=.17+k*.233)
    p.lathe('Bronze',0,0,y0-.043,[(0,1.03*r),(.047,1.111*r),(.074,1.058*r),(.122,1.022*r)],28)
    top=y0+sh
    for i in (-.051,.023,.087):p.ring('Gilt' if i<0 else 'Bronze',0,0,top+i*r,r*.919,.049*r,28)
    p.drum(capstone,0,0,top-.004,.94*r,.39*r,n=24,top=r*1.08)
    capital(p.sub(0,0,top+.28*r),r*.945,h-(top+.28*r),capstone,deep)
    p.mesh.save(False)
    return key
def plinth(p,extent,r,h,base='Limestone'):
    p.box(base,0,0,-.12,extent,extent,h+.12,.021,chip=.64)
    p.box('MarbleCut',0,0,h-.067,extent+.21,extent+.21,.114,.018,chip=.66)
    p.drum('MarbleCut',0,0,h+.038,r*1.52,.102,n=20,b=.031)
def roundroof(p,r,d,z,wall='RedBrick',top=.619,n=16,cover='Lead',ribs=True):
    """A hollow low-profile cap with rolled seams and a radially mapped lining."""
    height=r*top
    p.drum('Limestone',0,0,z-.09,r*1.033,.154,n)
    prof=[(z+.03+height*sin(i*pi/24),max(r*1.041*cos(i*pi/24),.01)) for i in range(13)]
    p.lathe(cover,0,0,0,prof,n,c=.97,caps=True)
    if ribs:
        for j in range(n):
            a=tau*(j/n)
            for (h,r0),(v,r1) in zip(prof,prof[1:]):
                p.rod('Lead',circle(0,0,r0,a,h+.02),circle(0,0,r1,a,v+.02),.03+.002*r,n=6)
    return z+height+.04
def stock_columns():
    specs=[
        ('CivicPale',.331,5.473,'Proconnesian'),('CivicGreen',.331,5.473,'Verde'),
        ('CourtLight',.354,6.362,'Chalk'),('CourtVeins',.354,6.362,'Pavonazzetto'),
        ('OldArcade',.248,3.556,'Proconnesian'),('Lodge',.248,3.556,'Giallo'),
        ('MarkerRose',.331,5.316,'Porphyry'),('MarkerWhite',.331,5.316,'Proconnesian')]
    for i,(key,r,h,mat) in enumerate(specs):column(key,r,h,mat,k=i)
def supports(proxy,x,y,z,r,h):
    proxy.drum('Collision',x,y,z,r*1.066,h,n=10,smooth=False)
    proxy.box('Collision',x,y,z,r*2.99,r*2.99,.291)
def tiled_slope(p,m,x,y,w,d,h,dz,thick=.145):
    # Single lean-to descending toward positive Y.
    q=p.sub(x,y,h)
    a,b=(-w*.5,-d*.5,dz),(w*.5,-d*.5,dz)
    c,d=(w*.5,d*.5,0),(-w*.5,d*.5,0)
    pts=[a,b,c,d]
    base=[plus(u,(0,0,-thick)) for u in pts]
    q.face(m,pts)
    q.face('Cedar',base[::-1],c=.73)
    for j in range(4):
        q.face('Wood',[base[j-1],base[j],pts[j],pts[j-1]],.73)
def long_arcade(p,proxy,n,bay=4.75,height=5.473,r=.331,depth=5.5,body='CivicPale',other='CivicGreen',cover='Tiles',back='Rubble',gaps=(),arches=True,m=0,posts=None,lamps=True,lamp_top=None):
    # Front row at Y=0. Rear wall at Y=-depth. Each opening has a physical arch
    # ring, alternating wedge voussoirs and a return to its back wall.
    width=bay*n;edge=width*.5
    spring=height
    peak=spring+(.5*bay+.491 if arches else .681)
    for i in range(n+1):
        x=i*bay-edge
        # A partial schedule leaves the regular order in the other bays.
        if posts is not None and posts[i] is not None:
            from yard import use
            choice=posts[i]
            if choice=='Wall':
                # Housed beam end in the existing return or gate pier.
                p.box('Bedrock',x,-.064,spring-.241,.462,.565,.237,.016,c=.661,chip=1.17)
                p.beam('Cedar',(x,.036,spring-.504),(x,-.617,spring+.011),.152,.143,c=.732)
            elif choice=='Shared':
                # The other run owns both post and stone foot.
                p.box('Wood',x+.031,-.066,spring-.146,.896,.514,.146,.012,c=.693,grain=1)
            else:
                name,dx,dy=choice if isinstance(choice,tuple) else (choice,0.,0.)
                use(p,proxy,x+dx,dy,0,name,height/3.556)
        else:
            p.instance(other if other and (i+m)%5 in (1,4) else body,x,0,0)
            supports(proxy,x,0,0,r,height)
        p.box('Cedar',x,-depth*.5,peak-.34,.223,depth+.41,.307,.015,c=.73,grain=2)
    for j in range(n):
        x=(j+.5)*bay-edge
        if arches:
            p.spandrel('OldBrick',x,0,spring,bay*.5,.765,peak,22)
            for sign in [-1,1]:
                p.arch('Mortar',x,.398*sign,spring,bay*.5-.089,.088,.34,n=22)
                p.voussoirs('RedBrick',x,.454*sign,spring,bay*.5-.087,.128,.312,25,'Limestone',4,gap=.016)
            p.box('MarbleCut',x,0,peak-.408,bay+.015,.934,.125,.012,c=.87)
            p.box('Limestone',x,0,peak-.218,bay+.03,1.062,.142,.014,c=.92)
            p.rod('Iron',(x-bay*.48,0,spring-.217),(x+bay*.48,0,spring-.217),.035,n=8)
        else:
            p.box('Wood',x,0,spring-.015,bay+.017,.447,.403,.015,c=.73,grain=1)
            p.box('Cedar',x,0,spring+.343,bay+.04,.661,.206,.014,grain=1)
        if back:
            if j in gaps:
                p.spandrel('OldBrick',x,-depth,3.962,bay*.5,.81,peak+.983)
                p.voussoirs('Cream',x,-depth+.41,3.962,bay*.5,.143,.338,21,'RedBrick',4)
                for k in (-1,1):
                    p.box('Limestone',x+k*(bay*.5-.025),-depth,-.066,.366,1.061,4.132,.024,chip=1.)
                    proxy.box('Collision',x+k*bay*.5,-depth,-.16,.411,1.057,4.182)
            else:
                p.box(back,x,-depth,-.58,bay+.014,.798,peak+1.543,c=.9)
                proxy.box('Collision',x,-depth,-.371,bay,.771,peak+.98)
                p.box('Limestone',x,-depth+.419,.018,bay-.032,.202,.743,.013,chip=.58,c=.93)
                p.box('Proconnesian',x,-depth+.53,.761,bay+.007,.212,.124,.011,c=.89)
                if arches:
                    for s,mat in [(-1,'Giallo'),(0,'Proconnesian'),(1,'RedMarble')]:
                        p.box(mat,x+s*bay*.306,-depth+.406,.887,bay*.3,.083,2.284,.017,c=.87,offset=True)
                    for z in [3.2,3.436]:
                        p.box('Black',x,-depth+.433,z,bay+.018,.134,.086,.011,c=.75,offset=True)
                    p.box('Pavonazzetto',x,-depth+.45,3.291,bay-.019,.154,.152,.007)
                    p.box('Mortar',x,-depth+.44,3.531,bay-.016,.155,.108,.012)
        for i in (-1,1):
            p.box('Wood',x+bay*.29*i,-depth*.5,peak-.208,.115,depth+.344,.219,.008,c=.68,grain=2)
        if lamps and (j+m)%4==0:
            p.instance('SpindleLamp',x,-.93,3.399,limit=60.)
            p.rod('Iron',(x,-.93,3.76),(x,-.93,peak+.42 if lamp_top is None else lamp_top),.009,n=6)
            lamp(p.pt(x,-.93,3.647),'Oil',65.,479,2350)
    if cover:
        tiled_slope(p,cover,0,-depth*.5,width+.22,depth+1.422,peak+.08,1.311)
        p.box('Cedar',0,.535,peak-.154,width+.36,.193,.212,.012,c=.86,grain=1)
        p.box('Cedar',0,-depth*.5,peak-.059,width+.072,depth+.719,.114,.007,c=.72,grain=2)
def blind_arch(p,x,y,z,w,h,stone='OldBrick',fill='Dark',arches=1,grille=False):
    q=p.sub(x,y,z)
    r=w*.5/arches
    spring=h-r
    q.box('Limestone',0,.012,-.123,w+.584,.458,.167,.017,c=.99,chip=.99)
    for i in range(arches):
        u=(i+.5-arches*.5)*2*r
        q.profile(fill,[(u-r,0),(u+r,0)]+[(u+r*cos(a*pi/16),spring+r*sin(a*pi/16)) for a in range(17)],.033,.118)
        q.arch('Mortar',u,.049,spring,r,.165,.27,n=15)
        q.voussoirs(stone,u,.154,spring,r,.149,.264,15,'Limestone',7,gap=.014)
        if grille:
            n=max(3,round(2*r/.24))
            for j in range(n-1):
                u0=-r+2*r*(j+1)/n
                q.box('Proconnesian',u+u0,.151,.03,.054,.114,spring+sqrt(r*r-u0*u0)-.042,.003,c=.83)
            for j in range(1,int(spring/.304)+1):
                q.box('Proconnesian',u,.149,.305*j,2*r,.126,.056,.004,c=.87)
        if i:
            q.drum('Proconnesian',u-r,.222,.014,.112,spring,12)
            q.box('MarbleCut',u-r,.195,spring-.156,.312,.414,.176,.012)
    for s in [-1,1]:
        q.box(stone,s*(w*.5+.11),.04,-.24,.216,.211,spring+.27,.012,chip=.69)
        q.box('Proconnesian',s*(w*.5+.109),.162,spring-.123,.353,.33,.166,.018,chip=.82)
def banded_floor(p,x,y,z,w,d,inner='Proconnesian',trim='Black',accent='Giallo'):
    p.slab(inner,x,y,z,w,d,.173,.013,c=.89,offset=True)
    for side in [-1,1]:
        for j,(stone,b,lenoff) in enumerate([(trim,.117,.06),(accent,.343,.24),(trim,.055,.45)]):
            p.slab(stone,x,y+(d*.5-lenoff-.07)*side,z+.007,w-2*lenoff,b,.073,.005,c=.92,offset=True)
            p.slab(stone,x+(w*.5-lenoff-.07)*side,y,z+.013,b,d-2*lenoff,.073,.004,c=.92,offset=True)
def market_marker():
    from milion_arch import build
    build()
